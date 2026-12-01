"""La conservation des parties générées (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 9, 11 et 13 ; plan détaillé, point 11).

    python -m fourx.tools.retention <racine> --garder 7

Garde les `garder` dernières parties générées de la racine, entières, et supprime les plus
anciennes. Une partie est un dossier enfant direct de la racine ; l'ordre est celui des noms,
horodatés, comme pour la dernière partie générée de la page. Les fichiers de la racine qui ne
sont pas des dossiers sont laissés en place.

Garde-fous, contre une erreur d'appel ou de code (pas contre un code malveillant) :
- la racine doit s'appeler `parties-generees` : la conservation ne s'applique jamais aux parties
  jouées (`.worktrees/stable/runs/`) ;
- un chemin à supprimer doit être un dossier, pas un lien symbolique, enfant direct de la racine
  une fois les liens résolus ; sinon la commande refuse, avant toute suppression ;
- `garder` vaut au moins 1 : la partie que la construction vient de jouer n'est jamais supprimée.
"""

import argparse
import shutil
import sys
from collections.abc import Sequence
from pathlib import Path

NOM_DE_LA_RACINE = "parties-generees"
GARDER = 7


class Refus(Exception):
    """La conservation refuse de tourner ou de supprimer un chemin."""


def a_supprimer(racine: Path, garder: int) -> list[Path]:
    """Les parties à supprimer, de la plus ancienne à la plus récente ; lève `Refus` si l'une
    d'elles sort de la racine, ou si l'appel ne vise pas une racine de parties générées."""
    if garder < 1:
        raise Refus(f"--garder doit valoir au moins 1, pas {garder}")
    if racine.name != NOM_DE_LA_RACINE:
        raise Refus(f"la racine doit s'appeler {NOM_DE_LA_RACINE} : {racine}")
    if not racine.is_dir():
        return []
    reelle = racine.resolve()
    enfants = sorted(p for p in racine.iterdir() if p.is_dir() or p.is_symlink())
    anciennes = enfants[: max(0, len(enfants) - garder)]
    for chemin in anciennes:
        if chemin.is_symlink():
            raise Refus(f"lien symbolique refusé : {chemin}")
        if chemin.resolve().parent != reelle:
            raise Refus(f"chemin hors de la racine refusé : {chemin}")
    return anciennes


def conserver(racine: Path, garder: int) -> list[Path]:
    """Supprime les parties générées au-delà des `garder` dernières ; rend les chemins
    supprimés. Tous les chemins sont vérifiés avant la première suppression."""
    anciennes = a_supprimer(racine, garder)
    for chemin in anciennes:
        shutil.rmtree(chemin)
    return anciennes


def principal(arguments: Sequence[str]) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m fourx.tools.retention")
    analyseur.add_argument("racine", type=Path)
    analyseur.add_argument("--garder", type=int, default=GARDER)
    options = analyseur.parse_args(arguments)
    try:
        supprimees = conserver(options.racine, options.garder)
    except Refus as refus:
        print(refus, file=sys.stderr)
        return 2
    for chemin in supprimees:
        print(f"supprimée : {chemin}")
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
