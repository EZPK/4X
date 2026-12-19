"""Point de départ du jeu : `python -m fourx [--graine N] [--periode S] [--runs DOSSIER] [--dev]
[--symboles-simples]`, ou `python -m fourx --essai [NOM] [--symboles-simples]`.

Document : docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 1 et 6 ; plan détaillé,
points 22, 23 quater et 23 quinquies. Ce module, à la racine du paquet, est le seul qui relie
le serveur en mémoire et le client. La graine et le dossier de la partie s'affichent au
lancement, et de nouveau à la fermeture du client, puisque Textual efface l'affichage du
lancement. Seule l'option `--dev` donne au client la fonction de rappel de vitesse.

L'option `--essai NOM` lance la situation d'essai NOM (docs/designs/niveau-2-j1-commerce.md, plan
détaillé, point 9 bis ; ADR 0017) : sa graine, le mode développement, les parties dans
`runs-essais/`. Le pilote de la situation joue la préparation sans horloge, puis le client reprend
son modèle et la partie continue avec l'horloge. Sans nom, l'option liste les situations.
"""

import argparse
import asyncio
import contextlib
import secrets
import sys
from collections.abc import Callable
from pathlib import Path

from fourx.clients.npc_host import NpcHost
from fourx.clients.textual_app import FourxApp
from fourx.policies.roles import decide_for
from fourx.schema.actors import ActorKind
from fourx.schema.protocol import NOMINAL_TICK_PERIOD_S, Connection
from fourx.server.game import Game
from fourx.server.tunables_loader import load_tunables
from fourx.tools.essai import SITUATIONS, Situation, SituationNotReached, listing, prepare
from fourx.tools.generated_game import creer_pnj as creer_pnj

RUNS_ESSAIS = Path("runs-essais")


async def relayer(connexion: Connection, hote: NpcHost) -> None:
    """Transmet chaque mise à jour du tick à l'hôte des PNJ, et ses ordres au serveur."""
    while True:
        reponse = hote.on_update(await connexion.next_update())
        if reponse is not None:
            connexion.submit(reponse)


def fonction_de_vitesse(game: Game, periode: float) -> Callable[[int | None], None]:
    """La fonction de rappel du mode développement : un facteur (1, 10 ou 100) donne la période
    de lancement divisée par ce facteur ; None met en pause (Technical Plan, point 6)."""

    def set_speed(facteur: int | None) -> None:
        game.set_period(None if facteur is None else periode / facteur)

    return set_speed


def annoncer(graine: int, dossier: Path) -> None:
    print(f"Graine du monde : {graine}")
    print(f"Dossier de la partie : {dossier}")


async def jouer(
    graine: int, periode: float, runs_dir: Path, dev: bool, symboles_simples: bool
) -> None:
    tunables = load_tunables()
    game = Game(runs_dir, graine, tunables, period_s=periode)
    annoncer(graine, game.run_dir)
    humain = game.create_character(ActorKind.HUMAN)
    pnj = creer_pnj(game, graine, tunables)
    taches = [asyncio.create_task(game.run())]
    politiques = decide_for(pnj, tunables.hauler_count)
    taches += [
        asyncio.create_task(relayer(game.connect(ident), NpcHost(ident, politiques[ident])))
        for ident in pnj
    ]
    try:
        set_speed = fonction_de_vitesse(game, periode) if dev else None
        await FourxApp(game.connect(humain), humain, set_speed, symboles_simples).run_async()
    finally:
        for tache in taches:
            tache.cancel()
        for tache in taches:
            with contextlib.suppress(asyncio.CancelledError):
                await tache
        game.close()
        annoncer(graine, game.run_dir)


async def essayer(situation: Situation, symboles_simples: bool) -> int:
    """Joue la préparation de la situation, puis la partie avec l'horloge ; rend le code de
    sortie : 0, ou 1 si la situation n'est pas atteinte. Les PNJ sont des clients synchrones,
    pour la préparation puis pour la partie."""
    tunables = load_tunables()
    game = Game(RUNS_ESSAIS, situation.seed, tunables)
    annoncer(situation.seed, game.run_dir)
    taches: list[asyncio.Task[None]] = []
    try:
        humain = game.create_character(ActorKind.HUMAN)
        pnj = creer_pnj(game, situation.seed, tunables)
        politiques = decide_for(pnj, tunables.hauler_count)
        for ident in pnj:
            game.attach(ident, NpcHost(ident, politiques[ident]))
        print(f"Préparation de l'essai « {situation.name} »…", flush=True)
        try:
            modele = prepare(game, humain, situation)
        except SituationNotReached as erreur:
            print(erreur, file=sys.stderr)
            return 1
        connexion = game.connect(humain)
        taches.append(asyncio.create_task(game.run()))
        await FourxApp(
            connexion,
            humain,
            fonction_de_vitesse(game, NOMINAL_TICK_PERIOD_S),
            symboles_simples,
            model=modele,
            try_text=f"essai {situation.name} : {situation.try_text}",
        ).run_async()
        return 0
    finally:
        for tache in taches:
            tache.cancel()
        for tache in taches:
            with contextlib.suppress(asyncio.CancelledError):
                await tache
        game.close()
        annoncer(situation.seed, game.run_dir)


def analyser(arguments: list[str] | None = None) -> argparse.Namespace:
    analyseur = argparse.ArgumentParser(prog="python -m fourx", description="4X — tranche 0")
    analyseur.add_argument("--graine", type=int, default=None, help="graine du monde")
    analyseur.add_argument(
        "--periode",
        type=float,
        default=NOMINAL_TICK_PERIOD_S,
        help="durée d'un tick, en secondes, au lancement",
    )
    analyseur.add_argument("--runs", type=Path, default=None, help="dossier des parties")
    analyseur.add_argument(
        "--dev",
        action="store_true",
        help="mode développement : pause, accélération, avance jusqu'à la prochaine alerte",
    )
    analyseur.add_argument(
        "--symboles-simples",
        action="store_true",
        help="remplace les icônes, qui demandent une police Nerd Font, par des symboles ordinaires",
    )
    analyseur.add_argument(
        "--essai",
        nargs="?",
        const="",
        default=None,
        metavar="NOM",
        help="lance la situation d'essai NOM ; sans nom, liste les situations",
    )
    options = analyseur.parse_args(arguments)
    if options.essai is not None:
        for option, valeur in (("--graine", options.graine), ("--runs", options.runs)):
            if valeur is not None:
                analyseur.error(f"{option} est sans objet avec --essai")
    if options.runs is None:
        options.runs = Path("runs")
    return options


def principal() -> None:
    options = analyser()
    if options.essai is not None:
        situation = SITUATIONS.get(options.essai)
        if situation is None:
            sortie = sys.stdout if options.essai == "" else sys.stderr
            print(listing(), file=sortie)
            sys.exit(0 if options.essai == "" else 2)
        sys.exit(asyncio.run(essayer(situation, options.symboles_simples)))
    graine = options.graine if options.graine is not None else secrets.randbelow(2**31)
    asyncio.run(jouer(graine, options.periode, options.runs, options.dev, options.symboles_simples))


if __name__ == "__main__":
    principal()
