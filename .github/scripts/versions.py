"""Lecteur des cinq versions du panneau de métriques (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 7 et 13 ; plan détaillé, point 12).

Chemin protégé, bibliothèque standard seulement. Les constantes sont lues dans le texte du code,
sans l'exécuter. Seul lecteur : il sert au script de comparaison du panneau et au contrôle de
garde.

    versions.py --chemins    affiche les cinq chemins, un par ligne

Une constante s'écrit `NOM = <entier>` ou `NOM: int = <entier>`, seule sur sa ligne, l'entier en
chiffres ASCII (18 au plus : il tient dans un entier signé de 64 bits). `lire_version` rend `None`
si elle est absente ou écrite deux fois, ou si le texte est vide ; chaque appelant décide quoi en
faire. Un octet qui n'est pas de l'UTF-8 est lu comme un caractère de remplacement : le lecteur
ne lève jamais d'exception sur le contenu d'un fichier.
"""

import argparse
import re
import sys
from pathlib import Path

VERSIONS = (
    ("src/fourx/core/version.py", "RULES_REVISION"),
    ("src/fourx/policies/scripted_miner.py", "POLICY_VERSION"),
    ("src/fourx/schema/events.py", "EVENT_SCHEMA_VERSION"),
    ("src/fourx/tools/generated_game.py", "PANEL_REVISION"),
    ("src/fourx/policies/hauler.py", "HAULER_POLICY_VERSION"),
)


def lire_version(texte: str, nom: str) -> int | None:
    """La valeur entière de la constante `nom` dans `texte`, ou `None`."""
    motif = re.compile(
        rf"^{re.escape(nom)}(?:[ \t]*:[ \t]*int)?[ \t]*=[ \t]*([0-9]{{1,18}})[ \t]*$", re.MULTILINE
    )
    trouvees = motif.findall(texte)
    return int(trouvees[0]) if len(trouvees) == 1 else None


def lire_textes(racine: Path) -> dict[str, str]:
    """Le texte des cinq fichiers sous `racine`, par chemin ; vide si un fichier manque."""
    return {
        chemin: (racine / chemin).read_bytes().decode("utf-8", errors="replace")
        if (racine / chemin).is_file()
        else ""
        for chemin, _ in VERSIONS
    }


def lire_versions(textes: dict[str, str]) -> dict[str, int | None]:
    """Les cinq versions, par nom de constante, lues dans les textes par chemin."""
    return {nom: lire_version(textes.get(chemin, ""), nom) for chemin, nom in VERSIONS}


def principal(arguments: list[str]) -> int:
    analyseur = argparse.ArgumentParser(description="Lecteur des versions du panneau")
    analyseur.add_argument("--chemins", action="store_true", required=True)
    analyseur.parse_args(arguments)
    for chemin, _ in VERSIONS:
        print(chemin)
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
