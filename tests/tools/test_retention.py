"""Tests de la conservation des parties générées (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, point 11 ; plan détaillé, point 11). Sur des dossiers de test."""

from pathlib import Path

import pytest

from fourx.tools.retention import Refus, a_supprimer, conserver, principal

NOMS = [f"20261201-0300{i:02d}-000000" for i in range(10)]


def parties(racine: Path, noms: list[str]) -> list[Path]:
    chemins = []
    for nom in noms:
        chemin = racine / nom
        (chemin / "events").mkdir(parents=True)
        (chemin / "orders.sqlite").write_bytes(b"journal")
        (chemin / "events" / "segment.parquet").write_bytes(b"segment")
        chemins.append(chemin)
    return chemins


def test_garde_les_sept_dernieres_entieres(tmp_path: Path) -> None:
    racine = tmp_path / "parties-generees"
    chemins = parties(racine, list(reversed(NOMS)))
    supprimees = conserver(racine, 7)
    assert supprimees == [racine / n for n in NOMS[:3]]
    assert sorted(p.name for p in racine.iterdir()) == NOMS[3:]
    for chemin in chemins:
        if chemin.name in NOMS[3:]:
            assert (chemin / "orders.sqlite").read_bytes() == b"journal"
            assert (chemin / "events" / "segment.parquet").read_bytes() == b"segment"


def test_rien_a_supprimer(tmp_path: Path) -> None:
    racine = tmp_path / "parties-generees"
    parties(racine, NOMS[:7])
    assert conserver(racine, 7) == []
    assert len(list(racine.iterdir())) == 7


def test_racine_absente(tmp_path: Path) -> None:
    assert conserver(tmp_path / "parties-generees", 7) == []


def test_fichiers_de_la_racine_laisses_en_place(tmp_path: Path) -> None:
    racine = tmp_path / "parties-generees"
    parties(racine, NOMS[:8])
    (racine / "0-note.txt").write_text("note", encoding="utf-8")
    assert conserver(racine, 7) == [racine / NOMS[0]]
    assert (racine / "0-note.txt").exists()


def test_refuse_la_racine_des_parties_jouees(tmp_path: Path) -> None:
    racine = tmp_path / "runs"
    parties(racine, NOMS)
    with pytest.raises(Refus, match="parties-generees"):
        conserver(racine, 7)
    assert len(list(racine.iterdir())) == 10


@pytest.mark.parametrize("garder", [0, -1])
def test_refuse_de_tout_supprimer(tmp_path: Path, garder: int) -> None:
    racine = tmp_path / "parties-generees"
    parties(racine, NOMS[:2])
    with pytest.raises(Refus, match="au moins 1"):
        conserver(racine, garder)
    assert len(list(racine.iterdir())) == 2


def test_refuse_un_lien_vers_l_exterieur_avant_toute_suppression(tmp_path: Path) -> None:
    racine = tmp_path / "parties-generees"
    exterieur = parties(tmp_path / "runs", ["partie_jouee"])[0]
    parties(racine, NOMS[1:9])
    (racine / NOMS[0]).symlink_to(exterieur, target_is_directory=True)
    with pytest.raises(Refus, match="lien symbolique"):
        conserver(racine, 7)
    assert (exterieur / "orders.sqlite").exists()
    assert len(list(racine.iterdir())) == 9


def test_accepte_une_racine_qui_est_un_lien(tmp_path: Path) -> None:
    """Les parties d'une racine qui est un lien sont des enfants directs de sa cible : elles
    restent dans la racine une fois les liens résolus."""
    cible = tmp_path / "ailleurs" / "parties-generees"
    parties(cible, NOMS[:8])
    racine = tmp_path / "parties-generees"
    racine.symlink_to(cible, target_is_directory=True)
    assert a_supprimer(racine, 7) == [racine / NOMS[0]]


def test_commande(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    racine = tmp_path / "parties-generees"
    parties(racine, NOMS[:9])
    assert principal([str(racine), "--garder", "7"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        f"supprimée : {racine / NOMS[0]}",
        f"supprimée : {racine / NOMS[1]}",
    ]


def test_commande_refus(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    racine = tmp_path / "runs"
    parties(racine, NOMS)
    assert principal([str(racine)]) == 2
    assert "parties-generees" in capsys.readouterr().err
    assert len(list(racine.iterdir())) == 10


def test_garder_une_seule_partie(tmp_path: Path) -> None:
    racine = tmp_path / "parties-generees"
    parties(racine, NOMS[:3])
    assert conserver(racine, 1) == [racine / NOMS[0], racine / NOMS[1]]
    assert [p.name for p in racine.iterdir()] == [NOMS[2]]


def test_commande_garde_sept_par_defaut(tmp_path: Path) -> None:
    racine = tmp_path / "parties-generees"
    parties(racine, NOMS[:9])
    assert principal([str(racine)]) == 0
    assert sorted(p.name for p in racine.iterdir()) == NOMS[2:9]
