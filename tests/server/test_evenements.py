"""Tests de l'écriture des événements en segments Parquet
(docs/designs/niveau-2-m2-observabilite.md, Technical Plan, points 2 et 3 ; plan détaillé,
point 7)."""

import os
from pathlib import Path

import duckdb
import pytest

from fourx.schema.events import event_columns, event_row, event_table
from fourx.schema.orders import Move
from fourx.server.events_writer import EventsWriter, ecrire_segments, litteral
from fourx.tools.segments import IncompleteRun, RunState, complete, read_events
from tests.aide_evenements import evenements_varies
from tests.aide_monde import avancer, monde, ordre, vaisseau

NOMS = [t.name for t in event_columns()]


def lignes(chemin: Path) -> tuple[list[str], list[tuple[object, ...]]]:
    resultat = duckdb.execute(f"SELECT * FROM read_parquet({litteral(chemin)})")
    return [d[0] for d in resultat.description or ()], resultat.fetchall()


def partie(dossier: Path) -> Path:
    """Un dossier de partie sans verrou : seuls les segments comptent pour la lecture."""
    (dossier / "events").mkdir(parents=True)
    return dossier


def test_garde_les_evenements_en_memoire_et_n_ecrit_qu_a_la_fermeture(tmp_path: Path) -> None:
    state = monde((vaisseau(1, 1, system=1), vaisseau(2, 2, system=1)))
    commandes = (
        ordre(state, 1, 1, Move(ship_id=1, target_system_id=2)),
        ordre(state, 2, 1, Move(ship_id=2, target_system_id=3)),
    )
    _, premiers = avancer(state, commandes, n=5)
    dossier = partie(tmp_path / "partie")
    sortie = EventsWriter(dossier / "events")
    assert sortie.events() == ()
    sortie.write(tuple(premiers))
    sortie.write(())
    assert sortie.events() == tuple(premiers)
    assert list((dossier / "events").iterdir()) == []
    sortie.close()
    assert sorted(p.name for p in (dossier / "events").iterdir()) == sorted(
        f"{n}.parquet" for n in NOMS
    )
    assert sortie.events() == tuple(premiers)
    assert read_events(dossier) == tuple(premiers)


def test_chaque_segment_contient_les_lignes_de_son_type(tmp_path: Path) -> None:
    evenements = evenements_varies()
    ecrire_segments(tmp_path / "events", evenements)
    for table in event_columns():
        noms, contenu = lignes(tmp_path / "events" / f"{table.name}.parquet")
        assert noms == [c.name for c in table.columns]
        attendues = [event_row(e) for e in evenements if event_table(e) is table]
        assert sorted(contenu, key=lambda r: (r[0], r[1])) == attendues, table.name


def test_aller_retour_exact_pour_chaque_type(tmp_path: Path) -> None:
    evenements = evenements_varies()
    ecrire_segments(partie(tmp_path / "partie") / "events", evenements)
    assert read_events(tmp_path / "partie") == tuple(evenements)


def test_un_type_sans_evenement_donne_un_segment_sans_ligne_avec_ses_colonnes(
    tmp_path: Path,
) -> None:
    ecrire_segments(tmp_path / "events", ())
    for table in event_columns():
        noms, contenu = lignes(tmp_path / "events" / f"{table.name}.parquet")
        assert noms == [c.name for c in table.columns]
        assert contenu == []
    resultat = duckdb.execute(
        "SELECT column_name, column_type FROM (DESCRIBE SELECT * FROM read_parquet("
        + litteral(tmp_path / "events" / "trade.parquet")
        + "))"
    ).fetchall()
    assert resultat[:4] == [
        ("tick", "BIGINT"),
        ("seq", "BIGINT"),
        ("event_schema_version", "BIGINT"),
        ("rules_version", "VARCHAR"),
    ]


def test_aucun_fichier_temporaire_ne_reste(tmp_path: Path) -> None:
    ecrire_segments(tmp_path / "events", evenements_varies())
    assert not list(tmp_path.rglob("*.tmp"))


def test_cree_le_dossier_des_segments(tmp_path: Path) -> None:
    ecrire_segments(tmp_path / "a" / "events", ())
    assert len(list((tmp_path / "a" / "events").glob("*.parquet"))) == len(NOMS)


def test_chemin_avec_apostrophe(tmp_path: Path) -> None:
    dossier = partie(tmp_path / "l'autre partie")
    ecrire_segments(dossier / "events", evenements_varies())
    assert read_events(dossier) == tuple(evenements_varies())
    assert litteral(Path("/a/l'b")) == "'/a/l''b'"


def test_fsync_du_fichier_puis_renommage_puis_fsync_du_dossier(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    journal: list[tuple[str, str]] = []
    vrai_fsync, vrai_replace = os.fsync, os.replace
    ouverts: dict[int, str] = {}
    vrai_open = os.open

    def ouvrir(chemin: object, drapeaux: int, *args: object) -> int:
        descripteur = vrai_open(chemin, drapeaux, *args)  # type: ignore[arg-type]
        ouverts[descripteur] = Path(str(chemin)).name
        return descripteur

    def fsync(descripteur: int) -> None:
        journal.append(("fsync", ouverts[descripteur]))
        vrai_fsync(descripteur)

    def replace(source: object, cible: object) -> None:
        journal.append(("replace", Path(str(source)).name))
        vrai_replace(source, cible)  # type: ignore[arg-type]

    monkeypatch.setattr(os, "open", ouvrir)
    monkeypatch.setattr(os, "fsync", fsync)
    monkeypatch.setattr(os, "replace", replace)
    ecrire_segments(tmp_path / "events", evenements_varies())
    attendu = []
    for nom in NOMS:
        attendu += [
            ("fsync", f"{nom}.parquet.tmp"),
            ("replace", f"{nom}.parquet.tmp"),
            ("fsync", "events"),
        ]
    assert journal == attendu


@pytest.mark.parametrize("rang", range(len(NOMS)))
def test_interruption_avant_un_renommage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rang: int
) -> None:
    """Une coupure avant le renommage du segment `rang` : les segments déjà renommés sont
    complets, les autres invisibles, et la partie n'est pas lue."""
    vrai_replace = os.replace
    appels: list[object] = []

    def replace(source: object, cible: object) -> None:
        if len(appels) == rang:
            raise OSError("coupure simulée")
        appels.append(source)
        vrai_replace(source, cible)  # type: ignore[arg-type]

    monkeypatch.setattr(os, "replace", replace)
    dossier = partie(tmp_path / "partie")
    with pytest.raises(OSError, match="coupure simulée"):
        ecrire_segments(dossier / "events", evenements_varies())
    presents = sorted(p.name for p in (dossier / "events").glob("*.parquet"))
    assert presents == sorted(f"{n}.parquet" for n in NOMS[:rang])
    assert [p.name for p in (dossier / "events").glob("*.tmp")] == [f"{NOMS[rang]}.parquet.tmp"]
    assert not complete(dossier)
    with pytest.raises(IncompleteRun) as erreur:
        read_events(dossier)
    assert erreur.value.state is RunState.NO_SEGMENTS


def test_aucun_descripteur_ne_reste_ouvert(tmp_path: Path) -> None:
    avant = len(os.listdir("/proc/self/fd"))
    ecrire_segments(tmp_path / "events", evenements_varies())
    assert len(os.listdir("/proc/self/fd")) == avant
