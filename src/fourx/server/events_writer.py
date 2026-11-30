"""Enregistrement des événements en segments Parquet.

Document : docs/designs/niveau-2-m2-observabilite.md, Technical Plan, points 2 et 3 ; plan
détaillé, point 7. Les événements v0 de M1 (docs/designs/niveau-2-m1-noyau.md, Technical Plan,
point 5) gardent leur forme ; seul le stockage change.

Les événements sont gardés en mémoire pendant la partie. À la fermeture, chaque type est écrit
dans son segment, `<dossier events>/<type>.parquet`, par DuckDB : sous un nom temporaire
(`<type>.parquet.tmp`), forcé sur le disque (`fsync`), puis renommé (`os.replace`, atomique sur
un même disque), et le dossier est forcé sur le disque à son tour. Un type sans événement donne
un segment sans ligne, avec ses colonnes.
"""

import os
from collections.abc import Iterable
from pathlib import Path

import duckdb

from fourx.schema.events import Event, EventTable, event_columns, event_row, event_table

SUFFIXE = ".parquet"
SUFFIXE_TEMPORAIRE = ".parquet.tmp"


def segment(events_dir: Path, table: EventTable) -> Path:
    return events_dir / f"{table.name}{SUFFIXE}"


def litteral(chemin: Path) -> str:
    """Un chemin en littéral SQL entre apostrophes."""
    return "'" + str(chemin).replace("'", "''") + "'"


def forcer_sur_le_disque(chemin: Path) -> None:
    """`fsync` d'un fichier ou d'un dossier."""
    descripteur = os.open(chemin, os.O_RDONLY)
    try:
        os.fsync(descripteur)
    finally:
        os.close(descripteur)


def ecrire_segments(events_dir: Path, events: Iterable[Event]) -> None:
    """Écrit les neuf segments des événements dans `events_dir`, un renommage par type."""
    lignes: dict[str, list[tuple[int | str | None, ...]]] = {t.name: [] for t in event_columns()}
    for event in events:
        lignes[event_table(event).name].append(event_row(event))
    events_dir.mkdir(parents=True, exist_ok=True)
    with duckdb.connect() as connexion:
        for table in event_columns():
            colonnes = ", ".join(f'"{c.name}" {c.duckdb_type}' for c in table.columns)
            connexion.execute(f'CREATE TABLE "{table.name}" ({colonnes})')
            if lignes[table.name]:
                marques = ", ".join("?" for _ in table.columns)
                connexion.executemany(
                    f'INSERT INTO "{table.name}" VALUES ({marques})', lignes[table.name]
                )
            final = segment(events_dir, table)
            temporaire = events_dir / f"{table.name}{SUFFIXE_TEMPORAIRE}"
            connexion.execute(f'COPY "{table.name}" TO {litteral(temporaire)} (FORMAT PARQUET)')
            forcer_sur_le_disque(temporaire)
            os.replace(temporaire, final)
            forcer_sur_le_disque(events_dir)


class EventsWriter:
    """Garde les événements d'une partie ; les écrit en segments à la fermeture."""

    def __init__(self, events_dir: Path) -> None:
        self._dossier = events_dir
        self._evenements: list[Event] = []

    def write(self, events: tuple[Event, ...]) -> None:
        self._evenements.extend(events)

    def events(self) -> tuple[Event, ...]:
        """Les événements écrits, dans l'ordre d'écriture, pendant la partie et après."""
        return tuple(self._evenements)

    def close(self) -> None:
        ecrire_segments(self._dossier, self._evenements)
