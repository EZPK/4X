"""Tests de la lecture et de la régénération des segments d'une partie
(docs/designs/niveau-2-m2-observabilite.md, Technical Plan, points 2, 3 et 13 ; plan détaillé,
point 7)."""

import contextlib
import fcntl
import os
import shutil
import sqlite3
import stat
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import duckdb
import msgspec
import pytest

from fourx.clients.npc_host import NpcHost
from fourx.core.version import rules_version
from fourx.policies.scripted_miner import decide
from fourx.schema.actors import ActorKind
from fourx.schema.events import event_columns
from fourx.server.events_writer import ecrire_segments, litteral
from fourx.server.game import Game
from fourx.server.tunables_loader import load_tunables
from fourx.tools import segments
from fourx.tools.replay import replay_orders
from fourx.tools.segments import (
    IncompleteRun,
    RunInfo,
    RunState,
    code_rules_version,
    complete,
    connect,
    locked,
    principal,
    read_events,
    run_info,
    run_state,
)
from tests.aide_evenements import evenements_varies

RACINE = Path(__file__).resolve().parents[2]
VRAI_CONNECT = sqlite3.connect
NOMS = [t.name for t in event_columns()]

PARTIE_PLANTEE = """
import os, sys
from pathlib import Path
from fourx.clients.npc_host import NpcHost
from fourx.policies.scripted_miner import decide
from fourx.schema.actors import ActorKind
from fourx.server.game import Game
from fourx.server.tunables_loader import load_tunables
jeu = Game(Path(sys.argv[1]), 3, load_tunables())
pnj = jeu.create_character(ActorKind.NPC)
jeu.attach(pnj, NpcHost(pnj, decide))
jeu.create_character(ActorKind.HUMAN)
jeu.advance(int(sys.argv[2]))
print(jeu.run_dir, flush=True)
if sys.argv[3] == "attendre":
    sys.stdin.readline()
    jeu.close()
    sys.exit(0)
os._exit(3)
"""


def partie(tmp_path: Path, ticks: int = 60, tunables: Any = None) -> Game:
    """Une partie avec un PNJ ; deux personnages créés au tick 1, un troisième au dernier tick."""
    jeu = Game(tmp_path / "runs", world_seed=3, tunables=tunables or load_tunables())
    pnj = jeu.create_character(ActorKind.NPC)
    jeu.attach(pnj, NpcHost(pnj, decide))
    jeu.create_character(ActorKind.HUMAN)
    jeu.advance(ticks - 1)
    jeu.create_character(ActorKind.HUMAN)
    jeu.advance(1)
    return jeu


def fermee(tmp_path: Path, ticks: int = 60, tunables: Any = None) -> tuple[Path, tuple[Any, ...]]:
    jeu = partie(tmp_path, ticks, tunables)
    jeu.close()
    return jeu.run_dir, jeu.events()


def plantee(tmp_path: Path, ticks: int = 60) -> Path:
    racine = tmp_path / "plantees"
    sortie = subprocess.run(
        [sys.executable, "-c", PARTIE_PLANTEE, str(racine), str(ticks), "planter"],
        cwd=RACINE,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert sortie.returncode == 3, sortie.stderr
    return Path(sortie.stdout.strip())


@contextlib.contextmanager
def en_cours_ailleurs(tmp_path: Path, ticks: int = 60) -> Iterator[Path]:
    """Une partie en cours dans un autre processus, qui la ferme à la sortie du bloc."""
    processus = subprocess.Popen(
        [sys.executable, "-c", PARTIE_PLANTEE, str(tmp_path / "ailleurs"), str(ticks), "attendre"],
        cwd=RACINE,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )
    assert processus.stdout is not None and processus.stdin is not None
    try:
        yield Path(processus.stdout.readline().strip())
    finally:
        processus.stdin.write("\n")
        processus.stdin.close()
        assert processus.wait(timeout=60) == 0


@contextlib.contextmanager
def lecture_seule(dossier: Path) -> Iterator[None]:
    """Retire les droits d'écriture au dossier et à ses fichiers, le temps du bloc."""
    chemins = [dossier, *dossier.iterdir()]
    modes = {c: c.stat().st_mode for c in chemins}
    retire = stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH
    for chemin in chemins:
        chemin.chmod(modes[chemin] & ~retire)
    try:
        yield
    finally:
        for chemin in chemins:
            chemin.chmod(modes[chemin])


def etat_leve(run_dir: Path) -> IncompleteRun:
    with pytest.raises(IncompleteRun) as erreur:
        read_events(run_dir)
    return erreur.value


def reduit_a_events(source: Path, cible: Path) -> Path:
    cible.mkdir(parents=True)
    shutil.copytree(source / "events", cible / "events")
    return cible


def reecrire(segment: Path, requete: str) -> None:
    """Remplace un segment par le résultat d'une requête DuckDB sur lui-même."""
    temporaire = segment.with_suffix(".autre")
    duckdb.execute(
        f"COPY ({requete.format(litteral(segment))}) TO {litteral(temporaire)} (FORMAT PARQUET)"
    )
    temporaire.replace(segment)


# --- Énumération, exception, métadonnées


def test_valeurs_de_run_state_et_message_de_incomplete_run() -> None:
    assert [e.value for e in RunState] == [
        "complete",
        "in_progress",
        "no_segments",
        "unreadable",
        "other_rules",
    ]
    erreur = IncompleteRun(RunState.UNREADABLE)
    assert erreur.state is RunState.UNREADABLE
    assert str(erreur) == "partie non lisible : unreadable"


def test_code_rules_version_est_celle_de_tunables_toml() -> None:
    assert code_rules_version() == rules_version(load_tunables())


# --- Lecture


def test_read_events_rend_les_evenements_de_la_partie(tmp_path: Path) -> None:
    run_dir, attendus = fermee(tmp_path)
    lus = read_events(run_dir)
    assert isinstance(lus, tuple)
    assert len({e.tick for e in lus}) > 1
    assert lus == attendus


def test_read_events_trie_par_tick_puis_seq(tmp_path: Path) -> None:
    run_dir = tmp_path / "partie"
    ecrire_segments(run_dir / "events", list(reversed(evenements_varies())))
    assert read_events(run_dir) == tuple(evenements_varies())


def test_read_events_refuse_une_partie_en_cours(tmp_path: Path) -> None:
    jeu = partie(tmp_path)
    try:
        assert etat_leve(jeu.run_dir).state is RunState.IN_PROGRESS
    finally:
        jeu.close()


def test_read_events_refuse_une_partie_verrouillee_meme_complete(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    with (run_dir / "run.lock").open() as verrou:
        fcntl.flock(verrou, fcntl.LOCK_EX)
        assert etat_leve(run_dir).state is RunState.IN_PROGRESS


def test_read_events_refuse_une_partie_incomplete(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    (run_dir / "events" / "trade.parquet").unlink()
    assert etat_leve(run_dir).state is RunState.NO_SEGMENTS
    assert etat_leve(tmp_path / "rien").state is RunState.NO_SEGMENTS


def test_read_events_partie_de_m1_sans_segments(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    shutil.rmtree(run_dir / "events")
    (run_dir / "events.jsonl").write_bytes(b"")
    assert etat_leve(run_dir).state is RunState.NO_SEGMENTS
    assert run_state(run_dir) is RunState.NO_SEGMENTS


def test_read_events_segment_illisible(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    (run_dir / "events" / "departed.parquet").write_bytes(b"pas du parquet")
    erreur = etat_leve(run_dir)
    assert erreur.state is RunState.UNREADABLE
    assert isinstance(erreur.__cause__, segments._Illisible)


def test_read_events_colonnes_inattendues(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    reecrire(run_dir / "events" / "arrived.parquet", "SELECT * EXCLUDE (system_id) FROM {}")
    erreur = etat_leve(run_dir)
    assert erreur.state is RunState.UNREADABLE
    assert str(erreur.__cause__).startswith("arrived : colonnes ['tick', 'seq', ")
    assert str(erreur.__cause__).endswith("'visibility', 'ship_id']")


def test_read_events_valeur_invalide(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    reecrire(
        run_dir / "events" / "character_created.parquet",
        "SELECT * REPLACE ('inconnu' AS visibility) FROM {}",
    )
    assert etat_leve(run_dir).state is RunState.UNREADABLE


def test_read_events_autre_version_des_evenements(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    reecrire(
        run_dir / "events" / "character_created.parquet",
        "SELECT * REPLACE (1 AS event_schema_version) FROM {}",
    )
    erreur = etat_leve(run_dir)
    assert erreur.state is RunState.UNREADABLE
    assert str(erreur.__cause__) == "autre version des événements"
    assert run_state(run_dir) is RunState.UNREADABLE


def test_read_events_ignore_les_fichiers_temporaires(tmp_path: Path) -> None:
    run_dir, attendus = fermee(tmp_path)
    (run_dir / "events" / "trade.parquet.tmp").write_bytes(b"incomplet")
    assert read_events(run_dir) == attendus


def test_read_events_ne_compare_pas_la_rules_version(tmp_path: Path) -> None:
    autres = msgspec.structs.replace(load_tunables(), jump_ticks=5)
    run_dir, attendus = fermee(tmp_path, tunables=autres)
    assert run_state(run_dir) is RunState.OTHER_RULES
    assert read_events(run_dir) == attendus


# --- complete, locked, connect


def test_complete(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    assert complete(run_dir)
    (run_dir / "events" / NOMS[-1]).with_suffix(".parquet").unlink()
    assert not complete(run_dir)
    assert not complete(tmp_path / "rien")


def test_locked_sans_run_lock_ne_cree_rien(tmp_path: Path) -> None:
    assert not locked(tmp_path)
    assert not (tmp_path / "run.lock").exists()


def test_locked_libre_puis_pris(tmp_path: Path) -> None:
    (tmp_path / "run.lock").write_bytes(b"")
    assert not locked(tmp_path)
    with (tmp_path / "run.lock").open() as verrou:
        fcntl.flock(verrou, fcntl.LOCK_EX)
        assert locked(tmp_path)
        assert locked(tmp_path)
    assert not locked(tmp_path)
    with (tmp_path / "run.lock").open() as autre:
        fcntl.flock(autre, fcntl.LOCK_EX | fcntl.LOCK_NB)


def test_locked_dans_un_dossier_en_lecture_seule(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    with lecture_seule(run_dir):
        assert not locked(run_dir)


def test_connect_une_vue_par_type(tmp_path: Path) -> None:
    run_dir, attendus = fermee(tmp_path)
    with connect(run_dir) as connexion:
        for nom in NOMS:
            (nombre,) = connexion.execute(f'SELECT count(*) FROM "{nom}"').fetchone() or (None,)
            assert nombre == sum(1 for e in attendus if e.payload.__struct_config__.tag == nom)


def test_connect_refuse_une_partie_incomplete(tmp_path: Path) -> None:
    with pytest.raises(IncompleteRun) as erreur:
        connect(tmp_path)
    assert erreur.value.state is RunState.NO_SEGMENTS


# --- run_state : une ligne par règle, dans l'ordre de décision


def test_run_state_complete(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    assert run_state(run_dir) is RunState.COMPLETE


def test_run_state_en_cours_avant_toute_autre_regle(tmp_path: Path) -> None:
    autres = msgspec.structs.replace(load_tunables(), jump_ticks=5)
    jeu = partie(tmp_path, tunables=autres)
    try:
        assert run_state(jeu.run_dir) is RunState.IN_PROGRESS
    finally:
        jeu.close()


def test_run_state_autres_regles_avant_les_segments(tmp_path: Path) -> None:
    autres = msgspec.structs.replace(load_tunables(), jump_ticks=5)
    run_dir, _ = fermee(tmp_path, tunables=autres)
    assert run_state(run_dir) is RunState.OTHER_RULES
    shutil.rmtree(run_dir / "events")
    assert run_state(run_dir) is RunState.OTHER_RULES


def test_run_state_instantane_illisible(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    (run_dir / "snapshot.msgpack").write_bytes(b"\x00illisible")
    assert run_state(run_dir) is RunState.OTHER_RULES


def test_run_state_sans_segments(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    (run_dir / "events" / "arrived.parquet").unlink()
    assert run_state(run_dir) is RunState.NO_SEGMENTS


def test_run_state_segments_illisibles(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    (run_dir / "events" / "trade.parquet").write_bytes(b"x")
    assert run_state(run_dir) is RunState.UNREADABLE


def test_run_state_dossier_reduit_a_events(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path / "a")
    assert run_state(reduit_a_events(run_dir, tmp_path / "copie")) is RunState.COMPLETE
    autres = msgspec.structs.replace(load_tunables(), jump_ticks=5)
    autre_dir, _ = fermee(tmp_path / "b", tunables=autres)
    assert run_state(reduit_a_events(autre_dir, tmp_path / "copie-autre")) is RunState.OTHER_RULES


def test_run_state_dossier_reduit_a_events_vides_ou_illisibles(tmp_path: Path) -> None:
    vide = tmp_path / "vide"
    ecrire_segments(vide / "events", ())
    assert run_state(vide) is RunState.COMPLETE
    illisible = tmp_path / "illisible"
    ecrire_segments(illisible / "events", ())
    (illisible / "events" / "trade.parquet").write_bytes(b"x")
    assert run_state(illisible) is RunState.UNREADABLE
    incomplet = tmp_path / "incomplet"
    ecrire_segments(incomplet / "events", ())
    (incomplet / "events" / "trade.parquet").unlink()
    assert run_state(incomplet) is RunState.NO_SEGMENTS


def test_run_state_dossier_reduit_a_events_d_une_seule_regle_differente(tmp_path: Path) -> None:
    melange = tmp_path / "melange"
    code = code_rules_version()
    evenements = evenements_varies(regles=code)[:-1] + evenements_varies(regles="autre")[-1:]
    ecrire_segments(melange / "events", evenements)
    assert run_state(melange) is RunState.OTHER_RULES


# --- run_info


def test_run_info_partie_fermee(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path, ticks=42)
    assert run_info(run_dir) == RunInfo(seed=3, last_tick=42, rules_version=code_rules_version())


def test_run_info_dossier_reduit_a_events(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path / "a")
    copie = reduit_a_events(run_dir, tmp_path / "copie")
    assert run_info(copie) == RunInfo(seed=None, last_tick=None, rules_version=None)


def test_run_info_partie_sans_tick(tmp_path: Path) -> None:
    jeu = Game(tmp_path / "runs", world_seed=5, tunables=load_tunables())
    jeu.close()
    assert run_info(jeu.run_dir) == RunInfo(
        seed=5, last_tick=None, rules_version=code_rules_version()
    )


def test_run_info_instantane_et_journal_illisibles(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    (run_dir / "snapshot.msgpack").write_bytes(b"\x00")
    (run_dir / "orders.sqlite").write_bytes(b"pas une base")
    assert run_info(run_dir) == RunInfo(seed=None, last_tick=None, rules_version=None)


def test_run_info_partie_fermee_en_lecture_seule(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path, ticks=42)
    with lecture_seule(run_dir):
        assert run_info(run_dir).last_tick == 42
    assert not (run_dir / "orders.sqlite-wal").exists()


def test_run_info_partie_plantee_en_lecture_seule(tmp_path: Path) -> None:
    run_dir = plantee(tmp_path, ticks=37)
    assert (run_dir / "orders.sqlite-wal").is_file()
    assert (run_dir / "orders.sqlite-shm").is_file()
    with lecture_seule(run_dir):
        assert run_info(run_dir) == RunInfo(
            seed=3, last_tick=37, rules_version=code_rules_version()
        )


def test_run_info_partie_en_cours_dans_un_autre_processus(tmp_path: Path) -> None:
    with en_cours_ailleurs(tmp_path, ticks=33) as run_dir:
        with lecture_seule(run_dir):
            assert run_info(run_dir).last_tick == 33
        assert locked(run_dir)
        assert run_state(run_dir) is RunState.IN_PROGRESS


class Espion:
    """Remplace `sqlite3.connect` dans `segments` : note les modes essayés ; peut faire échouer
    le premier essai."""

    def __init__(self, echouer_d_abord: bool = False) -> None:
        self.modes: list[str] = []
        self.echouer_d_abord = echouer_d_abord

    def __call__(self, adresse: str, **options: Any) -> sqlite3.Connection:
        self.modes.append(adresse.split("?", 1)[1])
        if self.echouer_d_abord and len(self.modes) == 1:
            raise sqlite3.OperationalError("premier essai")
        return VRAI_CONNECT(adresse, uri=True)


def journal_ferme_avec(tmp_path: Path, wal: bool, shm: bool) -> Path:
    run_dir, _ = fermee(tmp_path, ticks=12)
    if wal:
        (run_dir / "orders.sqlite-wal").write_bytes(b"")
    if shm:
        (run_dir / "orders.sqlite-shm").write_bytes(b"")
    return run_dir


@pytest.mark.parametrize(
    ("wal", "shm", "premier"),
    [
        (True, True, "mode=ro"),
        (True, False, "mode=ro&immutable=1"),
        (False, True, "mode=ro&immutable=1"),
        (False, False, "mode=ro&immutable=1"),
    ],
)
def test_run_info_choix_du_mode(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, wal: bool, shm: bool, premier: str
) -> None:
    run_dir = journal_ferme_avec(tmp_path, wal, shm)
    espion = Espion()
    monkeypatch.setattr("fourx.tools.segments.sqlite3.connect", espion)
    with lecture_seule(run_dir):
        assert run_info(run_dir).last_tick == 12
    assert espion.modes == [premier]


@pytest.mark.parametrize(
    ("wal", "attendus"),
    [(True, ["mode=ro", "mode=ro&immutable=1"]), (False, ["mode=ro&immutable=1", "mode=ro"])],
)
def test_run_info_second_essai(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, wal: bool, attendus: list[str]
) -> None:
    run_dir = journal_ferme_avec(tmp_path, wal, wal)
    espion = Espion(echouer_d_abord=True)
    monkeypatch.setattr("fourx.tools.segments.sqlite3.connect", espion)
    assert run_info(run_dir).last_tick == 12
    assert espion.modes == attendus


def test_run_info_deux_essais_puis_none(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    run_dir, _ = fermee(tmp_path)
    modes: list[str] = []

    def echoue(adresse: str, **options: Any) -> sqlite3.Connection:
        modes.append(adresse)
        raise sqlite3.OperationalError("toujours")

    monkeypatch.setattr("fourx.tools.segments.sqlite3.connect", echoue)
    assert run_info(run_dir).last_tick is None
    assert len(modes) == 2


def test_run_info_wal_sans_shm_dans_un_dossier_en_lecture_seule(tmp_path: Path) -> None:
    run_dir = journal_ferme_avec(tmp_path, wal=True, shm=False)
    with lecture_seule(run_dir):
        assert run_info(run_dir).last_tick == 12


# --- Régénération


def test_regeneration_d_une_partie_plantee(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    run_dir = plantee(tmp_path, ticks=80)
    assert run_state(run_dir) is RunState.NO_SEGMENTS
    assert principal(["regenerer", str(run_dir)]) == 0
    assert capsys.readouterr().out == f"segments régénérés : {run_dir / 'events'}\n"
    assert run_state(run_dir) is RunState.COMPLETE
    assert not locked(run_dir)
    assert not list(run_dir.rglob("*.tmp"))
    from fourx.core import snapshot
    from fourx.server.order_log import OrderLog

    initial = snapshot.decode((run_dir / "snapshot.msgpack").read_bytes())
    journal = OrderLog(run_dir / "orders.sqlite")
    ordres = journal.orders_by_tick()
    journal.close()
    _, attendus = replay_orders(initial.state, ordres, initial.world_seed, load_tunables())
    assert attendus
    assert read_events(run_dir) == tuple(attendus)


def test_regeneration_identique_aux_segments_d_origine(tmp_path: Path) -> None:
    run_dir, attendus = fermee(tmp_path, ticks=120)
    (run_dir / "events" / "trade.parquet").write_bytes(b"illisible")
    (run_dir / "events" / "departed.parquet").unlink()
    assert principal(["regenerer", str(run_dir)]) == 0
    assert read_events(run_dir) == attendus


def test_regeneration_d_une_partie_de_m1(tmp_path: Path) -> None:
    run_dir, attendus = fermee(tmp_path, ticks=50)
    shutil.rmtree(run_dir / "events")
    (run_dir / "run.lock").unlink()
    (run_dir / "events.jsonl").write_bytes(b"")
    assert principal(["regenerer", str(run_dir)]) == 0
    assert read_events(run_dir) == attendus
    assert (run_dir / "events.jsonl").read_bytes() == b""


def test_regeneration_supprime_les_temporaires_de_ce_seul_dossier(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    (run_dir / "events" / "trade.parquet.tmp").write_bytes(b"x")
    (run_dir / "events" / "autre.tmp").write_bytes(b"y")
    voisin = run_dir.parent / "voisin" / "events"
    voisin.mkdir(parents=True)
    (voisin / "trade.parquet.tmp").write_bytes(b"z")
    assert principal(["regenerer", str(run_dir)]) == 0
    assert not (run_dir / "events" / "trade.parquet.tmp").exists()
    assert (run_dir / "events" / "autre.tmp").exists()
    assert (voisin / "trade.parquet.tmp").exists()


def refus(capsys: pytest.CaptureFixture[str], arguments: list[str], message: str) -> None:
    assert principal(arguments) == 1
    sortie = capsys.readouterr()
    assert sortie.out == ""
    assert sortie.err == f"régénération refusée : {message}\n"


def test_regeneration_refuse_une_autre_rules_version(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    autres = msgspec.structs.replace(load_tunables(), jump_ticks=5)
    run_dir, _ = fermee(tmp_path, tunables=autres)
    shutil.rmtree(run_dir / "events")
    refus(
        capsys,
        ["regenerer", str(run_dir)],
        f"rules_version de la partie ({rules_version(autres)}) différente de celle du code "
        f"({code_rules_version()}) : régénération impossible",
    )
    assert not segments.complete(run_dir)
    assert not list((run_dir).rglob("*.parquet"))


def test_regeneration_refuse_un_dossier_verrouille(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    jeu = partie(tmp_path)
    try:
        refus(
            capsys,
            ["regenerer", str(jeu.run_dir)],
            "partie verrouillée : en cours, ou déjà en régénération",
        )
        assert not list(jeu.run_dir.rglob("*.parquet"))
    finally:
        jeu.close()


@pytest.mark.parametrize("retire", ["snapshot.msgpack", "orders.sqlite"])
def test_regeneration_refuse_sans_instantane_ou_sans_journal(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], retire: str
) -> None:
    run_dir, _ = fermee(tmp_path)
    shutil.rmtree(run_dir / "events")
    (run_dir / retire).unlink()
    refus(
        capsys,
        ["regenerer", str(run_dir)],
        "pas d'instantané ou pas de journal des ordres : rien à rejouer",
    )


def test_regeneration_libere_le_verrou_apres_un_refus(tmp_path: Path) -> None:
    run_dir, _ = fermee(tmp_path)
    (run_dir / "snapshot.msgpack").unlink()
    assert principal(["regenerer", str(run_dir)]) == 1
    assert not locked(run_dir)


def test_regeneration_dossier_introuvable(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert principal(["regenerer", str(tmp_path / "rien")]) == 1
    sortie = capsys.readouterr()
    assert sortie.err == f"dossier de partie introuvable : {tmp_path / 'rien'}\n"
    assert sortie.out == ""


def test_commande_sans_sous_commande(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as fin:
        principal([])
    assert fin.value.code == 2
    assert capsys.readouterr().err.startswith("usage: python -m fourx.tools.segments [-h]")


def test_regeneration_rejoue_avec_la_graine_de_l_instantane(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run_dir, _ = fermee(tmp_path)
    graines = []
    vrai = replay_orders

    def espion(etat: Any, ordres: Any, graine: int, reglages: Any) -> Any:
        graines.append(graine)
        return vrai(etat, ordres, graine, reglages)

    monkeypatch.setattr("fourx.tools.segments.replay_orders", espion)
    assert principal(["regenerer", str(run_dir)]) == 0
    assert graines == [3]


def test_commande_en_sous_processus(tmp_path: Path) -> None:
    run_dir = plantee(tmp_path, ticks=20)
    sortie = subprocess.run(
        [sys.executable, "-m", "fourx.tools.segments", "regenerer", str(run_dir)],
        cwd=RACINE,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert sortie.returncode == 0, sortie.stderr
    assert "Traceback" not in sortie.stderr
    assert run_state(run_dir) is RunState.COMPLETE
    assert os.path.isdir(run_dir / "events")
