"""Les grandeurs du panneau d'une partie générée (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 7 et 13 ; plan détaillé, point 9).

Les cinq grandeurs comparées entre la branche et `main` : masse monétaire, émission totale,
destruction totale, inégalité et vitesse de circulation, par fenêtre et sur la partie entière.

`python -m fourx.tools.panel jouer <dossier des parties> [--ticks N]` joue la partie générée dans
un nouveau dossier de partie, lit ses segments, calcule les grandeurs, écrit `grandeurs.json`
dans le dossier de la partie (un objet à plat, clés triées, des entiers, `null` pour une valeur
non mesurable) et affiche le chemin de ce dossier. Elle refuse de tourner (code 2) si
`PYTHONHASHSEED` n'est pas fixé : sans lui, la partie ne serait pas reproductible.
"""

import argparse
import json
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from fourx.server.tunables_loader import load_tunables
from fourx.tools.generated_game import TICKS, play
from fourx.tools.metrics import Metrics, WindowMetrics, compute
from fourx.tools.segments import code_rules_version, read_events

FICHIER = "grandeurs.json"
PARTIE = "partie"


def _grandeurs_de(fenetre: WindowMetrics) -> dict[str, int | None]:
    return {
        "money_supply": fenetre.money_supply,
        "issued": sum(fenetre.issued_by_reason),
        "destroyed": sum(fenetre.destroyed_by_reason),
        "inequality": fenetre.inequality,
        "velocity": fenetre.velocity,
    }


def grandeurs(metrics: Metrics) -> dict[str, int | None]:
    """Les grandeurs sous les clés de `grandeurs.json` : `<premier tick>/<grandeur>` par fenêtre
    et `partie/<grandeur>` sur la partie entière, triées."""
    plates: dict[str, int | None] = {}
    for fenetre in metrics.windows:
        for nom, valeur in _grandeurs_de(fenetre).items():
            plates[f"{fenetre.first_tick}/{nom}"] = valeur
    for nom, valeur in _grandeurs_de(metrics.whole).items():
        plates[f"{PARTIE}/{nom}"] = valeur
    return dict(sorted(plates.items()))


def jouer(parties: Path, ticks: int) -> Path:
    """Joue la partie générée, écrit son `grandeurs.json` ; rend son dossier."""
    tunables = load_tunables()
    run_dir = play(parties, tunables, ticks=ticks)
    evenements = read_events(run_dir)
    code = code_rules_version()
    metriques = compute(evenements, tunables, all(e.rules_version == code for e in evenements))
    contenu = json.dumps(grandeurs(metriques), sort_keys=True, indent=1) + "\n"
    (run_dir / FICHIER).write_text(contenu, encoding="utf-8")
    return run_dir


def principal(arguments: Sequence[str]) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m fourx.tools.panel")
    commandes = analyseur.add_subparsers(required=True)
    commande = commandes.add_parser("jouer")
    commande.add_argument("parties", type=Path)
    commande.add_argument("--ticks", type=int, default=TICKS)
    options = analyseur.parse_args(arguments)
    if os.environ.get("PYTHONHASHSEED") is None:
        print("PYTHONHASHSEED doit être fixé (par exemple à 0)", file=sys.stderr)
        return 2
    print(jouer(options.parties, options.ticks))
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
