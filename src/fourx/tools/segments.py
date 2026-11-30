"""Lecture et régénération des segments d'événements d'une partie.

Document : docs/designs/niveau-2-m2-observabilite.md, Technical Plan, points 2, 3 et 13 ; plan
détaillé, point 7. Seul module qui lit les événements d'un dossier de partie : les neuf segments
`events/<type>.parquet`, jamais les `.tmp`.

- `read_events` ne lit qu'une partie non verrouillée dont les neuf segments sont présents et
  lisibles, à la version des événements du code ; sinon il lève `IncompleteRun`, qui porte
  l'état de la partie. Il ne compare pas la `rules_version` : les métriques le font (`same_rules`).
- `run_state` décide de l'état d'une partie dans l'ordre du Technical Plan, point 3.
- `run_info` lit les métadonnées hors des événements, dans un dossier où il ne peut pas écrire.
- `python -m fourx.tools.segments regenerer <dossier>` régénère les segments en rejouant le
  journal ; il refuse une partie verrouillée, et un journal d'une autre `rules_version`.
"""

import argparse
import contextlib
import enum
import fcntl
import sqlite3
import sys
from collections.abc import Sequence
from pathlib import Path

import duckdb
import msgspec

from fourx.core import snapshot
from fourx.core.version import rules_version
from fourx.schema.events import EVENT_SCHEMA_VERSION, Event, event_columns, event_from_row
from fourx.server.events_writer import SUFFIXE_TEMPORAIRE, ecrire_segments, litteral, segment
from fourx.server.game import EVENTS_DIR, RUN_LOCK
from fourx.server.order_log import OrderLog
from fourx.server.tunables_loader import load_tunables
from fourx.tools.replay import replay_orders

PROG = "python -m fourx.tools.segments"
REQUETE_DERNIER_TICK = "SELECT MAX(tick) FROM ticks"
INSTANTANE = "snapshot.msgpack"
JOURNAL = "orders.sqlite"


class RunState(enum.Enum):
    COMPLETE = "complete"
    IN_PROGRESS = "in_progress"
    NO_SEGMENTS = "no_segments"
    UNREADABLE = "unreadable"
    OTHER_RULES = "other_rules"


class IncompleteRun(Exception):
    """Partie qui ne peut pas être lue ; `state` dit pourquoi."""

    def __init__(self, state: RunState) -> None:
        super().__init__(f"partie non lisible : {state.value}")
        self.state = state


class RunInfo(msgspec.Struct, frozen=True):
    """Métadonnées d'une partie ; chaque champ vaut `None` s'il ne peut pas être lu."""

    seed: int | None
    last_tick: int | None
    rules_version: str | None


class _Illisible(Exception):
    pass


def code_rules_version() -> str:
    """La `rules_version` du code : celle des réglages de `tunables.toml`."""
    return rules_version(load_tunables())


def complete(run_dir: Path) -> bool:
    """Les neuf segments sont présents."""
    return all(segment(run_dir / EVENTS_DIR, t).is_file() for t in event_columns())


def locked(run_dir: Path) -> bool:
    """La partie est verrouillée (en cours, ou en régénération). Ouvre `run.lock` en lecture
    seule, sans jamais le créer ; un fichier absent (partie de M1) veut dire « non verrouillée »."""
    chemin = run_dir / RUN_LOCK
    if not chemin.is_file():
        return False
    with chemin.open("rb") as fichier:
        try:
            fcntl.flock(fichier, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def _lire_segments(run_dir: Path) -> tuple[Event, ...]:
    """Les événements des neuf segments, triés par (`tick`, `seq`) ; `_Illisible` si un segment
    ne peut pas être lu, n'a pas les colonnes attendues ou porte une autre version d'événements."""
    evenements: list[Event] = []
    try:
        with duckdb.connect() as connexion:
            for table in event_columns():
                chemin = segment(run_dir / EVENTS_DIR, table)
                resultat = connexion.execute(f"SELECT * FROM read_parquet({litteral(chemin)})")
                noms = [d[0] for d in resultat.description or ()]
                if noms != [c.name for c in table.columns]:
                    raise _Illisible(f"{table.name} : colonnes {noms}")
                evenements += [event_from_row(table, ligne) for ligne in resultat.fetchall()]
    except (duckdb.Error, msgspec.ValidationError, ValueError) as erreur:
        raise _Illisible(str(erreur)) from erreur
    if any(e.event_schema_version != EVENT_SCHEMA_VERSION for e in evenements):
        raise _Illisible("autre version des événements")
    return tuple(sorted(evenements, key=lambda e: (e.tick, e.seq)))


def read_events(run_dir: Path) -> tuple[Event, ...]:
    """Les événements d'une partie lisible, triés par (`tick`, `seq`)."""
    if locked(run_dir):
        raise IncompleteRun(RunState.IN_PROGRESS)
    if not complete(run_dir):
        raise IncompleteRun(RunState.NO_SEGMENTS)
    try:
        return _lire_segments(run_dir)
    except _Illisible as erreur:
        raise IncompleteRun(RunState.UNREADABLE) from erreur


def _rules_version_de_l_instantane(run_dir: Path) -> str | None:
    chemin = run_dir / INSTANTANE
    if not chemin.is_file():
        return None
    try:
        return snapshot.decode(chemin.read_bytes()).rules_version
    except msgspec.DecodeError, msgspec.ValidationError:
        return None


def run_state(run_dir: Path) -> RunState:
    """L'état de la partie, décidé dans l'ordre du Technical Plan, point 3."""
    if locked(run_dir):
        return RunState.IN_PROGRESS
    code = code_rules_version()
    if (run_dir / INSTANTANE).is_file():
        if _rules_version_de_l_instantane(run_dir) != code:
            return RunState.OTHER_RULES
    elif complete(run_dir):
        # Sans instantané (dossier réduit à events/, objectif 3) : la rules_version des segments.
        try:
            versions = {e.rules_version for e in _lire_segments(run_dir)}
        except _Illisible:
            versions = set()
        if versions - {code}:
            return RunState.OTHER_RULES
    if not complete(run_dir):
        return RunState.NO_SEGMENTS
    try:
        _lire_segments(run_dir)
    except _Illisible:
        return RunState.UNREADABLE
    return RunState.COMPLETE


def _dernier_tick(journal: Path) -> int | None:
    """Le dernier tick du journal, ouvert sans jamais écrire (Technical Plan, point 3) :
    `mode=ro` si `-wal` et `-shm` existent (partie en cours ou plantée), `immutable=1` sinon
    (partie fermée) ; un second essai avec l'autre mode, puis `None`."""
    if not journal.is_file():
        return None
    wal = journal.with_name(journal.name + "-wal").is_file()
    shm = journal.with_name(journal.name + "-shm").is_file()
    modes = ["mode=ro", "mode=ro&immutable=1"]
    if not (wal and shm):
        modes.reverse()
    for mode in modes:
        try:
            with contextlib.closing(sqlite3.connect(f"file:{journal}?{mode}", uri=True)) as base:
                dernier = base.execute(REQUETE_DERNIER_TICK).fetchone()[0]
        except sqlite3.Error:
            continue
        return None if dernier is None else int(dernier)
    return None


def run_info(run_dir: Path) -> RunInfo:
    """Graine et `rules_version` (instantané), dernier tick (journal)."""
    seed: int | None = None
    version: str | None = None
    chemin = run_dir / INSTANTANE
    if chemin.is_file():
        try:
            instantane = snapshot.decode(chemin.read_bytes())
        except msgspec.DecodeError, msgspec.ValidationError:
            pass
        else:
            seed, version = instantane.world_seed, instantane.rules_version
    return RunInfo(seed=seed, last_tick=_dernier_tick(run_dir / JOURNAL), rules_version=version)


def connect(run_dir: Path) -> duckdb.DuckDBPyConnection:
    """Une connexion DuckDB, en mémoire, avec une vue par type sur les segments d'une partie
    complète, pour explorer dans un notebook."""
    if not complete(run_dir):
        raise IncompleteRun(RunState.NO_SEGMENTS)
    connexion = duckdb.connect()
    for table in event_columns():
        chemin = segment(run_dir / EVENTS_DIR, table)
        connexion.execute(
            f'CREATE VIEW "{table.name}" AS SELECT * FROM read_parquet({litteral(chemin)})'
        )
    return connexion


class Refus(Exception):
    pass


def regenerer(run_dir: Path) -> None:
    """Régénère les segments d'une partie en rejouant son journal ; `Refus` sinon."""
    with (run_dir / RUN_LOCK).open("a") as verrou:
        try:
            fcntl.flock(verrou, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Refus("partie verrouillée : en cours, ou déjà en régénération") from None
        dossier = run_dir / EVENTS_DIR
        for temporaire in dossier.glob(f"*{SUFFIXE_TEMPORAIRE}"):
            temporaire.unlink()
        info = run_info(run_dir)
        if info.rules_version is None or not (run_dir / JOURNAL).is_file():
            raise Refus("pas d'instantané ou pas de journal des ordres : rien à rejouer")
        tunables = load_tunables()
        code = rules_version(tunables)
        if info.rules_version != code:
            raise Refus(
                f"rules_version de la partie ({info.rules_version}) différente de celle du code "
                f"({code}) : régénération impossible"
            )
        initial = snapshot.decode((run_dir / INSTANTANE).read_bytes())
        with contextlib.closing(OrderLog(run_dir / JOURNAL)) as journal:
            ordres = journal.orders_by_tick()
        _, evenements = replay_orders(initial.state, ordres, initial.world_seed, tunables)
        ecrire_segments(dossier, evenements)


def principal(arguments: Sequence[str]) -> int:
    analyseur = argparse.ArgumentParser(prog=PROG)
    commandes = analyseur.add_subparsers(required=True)
    regeneration = commandes.add_parser("regenerer")
    regeneration.add_argument("dossier", type=Path)
    options = analyseur.parse_args(arguments)
    dossier: Path = options.dossier
    if not dossier.is_dir():
        print(f"dossier de partie introuvable : {dossier}", file=sys.stderr)
        return 1
    try:
        regenerer(dossier)
    except Refus as refus:
        print(f"régénération refusée : {refus}", file=sys.stderr)
        return 1
    print(f"segments régénérés : {dossier / EVENTS_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
