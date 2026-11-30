"""Lecture des événements d'une partie (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 3 et 13 ; plan détaillé, point 5).

Seul module qui lit les événements d'un dossier de partie. Au point 5 du plan, il lit encore
`events.jsonl`, une ligne JSON msgspec par `Event` ; il lira les segments Parquet au point 7.
"""

from pathlib import Path

import msgspec.json

from fourx.schema.events import Event

FICHIER_JSONL = "events.jsonl"


def read_events(run_dir: Path) -> tuple[Event, ...]:
    """Les événements d'un dossier de partie, triés par (`tick`, `seq`)."""
    decodeur = msgspec.json.Decoder(Event)
    lignes = (run_dir / FICHIER_JSONL).read_bytes().splitlines()
    evenements = [decodeur.decode(ligne) for ligne in lignes if ligne.strip()]
    return tuple(sorted(evenements, key=lambda e: (e.tick, e.seq)))
