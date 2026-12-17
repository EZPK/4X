"""Tests des grandeurs du panneau (docs/designs/niveau-2-m2-observabilite.md, Technical Plan,
points 7 et 13 ; plan détaillé, point 9)."""

import json
from pathlib import Path

import pytest

from fourx.schema.ledger import Reason
from fourx.server.tunables_loader import load_tunables
from fourx.tools.metrics import compute
from fourx.tools.panel import grandeurs, principal
from tests.tools.test_metrics import Fabrique


def test_grandeurs_cles_et_valeurs_exactes() -> None:
    f = Fabrique()
    f.vente(2, 3, minerai=2, quantite=10, prix=12)
    f.ecriture(3, 3, 2, 5, Reason.SALE_TAX)
    f.vente(10_002, 4, minerai=2, quantite=20, prix=15)
    resultat = grandeurs(compute(f.evenements, load_tunables(), True))
    assert resultat == {
        "1/destroyed": 17,
        "1/inequality": 0,
        "1/issued": 120,
        "1/money_supply": 103,
        "1/velocity": 17 * 1000 // 103,
        "10001/destroyed": 30,
        "10001/inequality": abs(103 - 270) * 2 * 1000 // (2 * 2 * 373),
        "10001/issued": 300,
        "10001/money_supply": 373,
        "10001/velocity": 30 * 1000 // 373,
        "partie/destroyed": 47,
        "partie/inequality": abs(103 - 270) * 2 * 1000 // (2 * 2 * 373),
        "partie/issued": 420,
        "partie/money_supply": 373,
        "partie/velocity": 47 * 1000 // 373,
    }
    assert list(resultat) == sorted(resultat)


def test_grandeurs_non_mesurables() -> None:
    f = Fabrique()
    f.autre(5)
    assert grandeurs(compute(f.evenements, load_tunables(), True)) == {
        "1/destroyed": 0,
        "1/inequality": None,
        "1/issued": 0,
        "1/money_supply": 0,
        "1/velocity": None,
        "partie/destroyed": 0,
        "partie/inequality": None,
        "partie/issued": 0,
        "partie/money_supply": 0,
        "partie/velocity": None,
    }


def test_refus_sans_pythonhashseed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("PYTHONHASHSEED", raising=False)
    assert principal(["jouer", str(tmp_path)]) == 2
    assert capsys.readouterr().err == "PYTHONHASHSEED doit être fixé (par exemple à 0)\n"
    assert not list(tmp_path.iterdir())


def test_jouer_ecrit_grandeurs_json_et_affiche_le_dossier(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("PYTHONHASHSEED", "0")
    assert principal(["jouer", str(tmp_path), "--ticks", "60"]) == 0
    (run_dir,) = tmp_path.iterdir()
    assert capsys.readouterr().out == f"{run_dir}\n"
    contenu = json.loads((run_dir / "grandeurs.json").read_text(encoding="utf-8"))
    assert list(contenu) == sorted(contenu)
    # Les dotations des PNJ : 5 PNJ de la graine 1, 60 000 chacun.
    assert contenu["partie/money_supply"] == 300_000
    assert set(contenu) == {
        f"{p}/{g}"
        for p in ("1", "partie")
        for g in ("money_supply", "issued", "destroyed", "inequality", "velocity")
    }
    assert (run_dir / "invariants.jsonl").read_bytes() == b""


def test_commande_sans_sous_commande() -> None:
    with pytest.raises(SystemExit) as fin:
        principal([])
    assert fin.value.code == 2
