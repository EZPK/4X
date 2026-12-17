"""La partie générée (docs/designs/niveau-2-m2-observabilite.md, Technical Plan, points 5, 7 et
12 ; plan détaillé, point 9 ; ADR 0008).

La partie de référence de M1, rejouée par ses PNJ : la graine 1, le monde qu'elle génère et les
réglages donnés, les `npc_count` PNJ de ce monde, chacun piloté par l'hôte des PNJ avec la
politique que lui donne `roles.decide_for` (docs/designs/niveau-2-j1-commerce.md, amendement 1 :
`scripted_miner`, ou `hauler` pour les `hauler_count` de plus grands identifiants), à travers
le serveur sans horloge, pendant 100 000 ticks. Le vérificateur d'invariants est appelé à chaque
tick ; ses violations sont écrites dans `invariants.jsonl` à la fin de la partie. Les appelants
(tâche `panneau`, construction quotidienne, partie de référence) la jouent avec `PYTHONHASHSEED`
fixé.
"""

from pathlib import Path

from fourx.clients.npc_host import NpcHost
from fourx.core.state import State
from fourx.core.tunables import Tunables
from fourx.core.world import npc_count
from fourx.policies.roles import decide_for
from fourx.schema.actors import ActorKind
from fourx.schema.events import Event
from fourx.server.game import Game
from fourx.tools.invariants import InvariantChecker, Violation, write_violations

# Augmente de un quand un changement voulu modifie les grandeurs du panneau sans qu'une autre
# version le couvre (Technical Plan, point 7).
PANEL_REVISION = 1
GRAINE = 1
TICKS = 100_000


def creer_pnj(game: Game, graine: int, tunables: Tunables) -> tuple[int, ...]:
    """Crée les `npc_count(graine, réglages)` PNJ de la partie ; rend leurs identifiants."""
    return tuple(game.create_character(ActorKind.NPC) for _ in range(npc_count(graine, tunables)))


def play(runs_dir: Path, tunables: Tunables, seed: int = GRAINE, ticks: int = TICKS) -> Path:
    """Joue la partie générée dans un nouveau dossier de partie de `runs_dir` ; rend ce dossier,
    avec ses segments et son `invariants.jsonl`."""
    violations: list[Violation] = []
    verificateurs: list[InvariantChecker] = []

    def verifier(avant: State, apres: State, evenements: tuple[Event, ...]) -> None:
        violations.extend(verificateurs[0].check(avant, apres, evenements))

    jeu = Game(runs_dir, seed, tunables, on_tick=verifier)
    verificateurs.append(InvariantChecker(jeu.state))
    pnj = creer_pnj(jeu, seed, tunables)
    politiques = decide_for(pnj, tunables.hauler_count)
    for ident in pnj:
        jeu.attach(ident, NpcHost(ident, politiques[ident]))
    jeu.advance(ticks)
    jeu.close()
    write_violations(jeu.run_dir, violations)
    return jeu.run_dir
