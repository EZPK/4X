"""Objectif 3 : chaque métrique de jeu ou d'économie de la page se recalcule à partir des seuls
événements (docs/designs/niveau-2-m2-observabilite.md, Goals, objectif 3 ; plan détaillé,
point 10). Ce dossier sera protégé au plan détaillé, point 12 bis."""

import shutil
from pathlib import Path

import pytest

from fourx.server.tunables_loader import load_tunables
from fourx.tools.generated_game import play
from fourx.tools.homepage import page_values
from tests.observabilite.aide_page import (
    NOM,
    construction_de_test,
    github_de_test,
    partie_a_la_main,
)

SECTIONS = ("economie", "parties")


def recalculees(generee: Path, jouees: Path) -> dict[str, int | None]:
    valeurs = page_values(generee, jouees, github_de_test(), construction_de_test())
    return {c: v for c, v in valeurs.items() if c.split("/", 1)[0] in SECTIONS}


def reduire(source: Path, cible: Path) -> Path:
    cible.mkdir(parents=True)
    shutil.copytree(source / "events", cible / "events")
    return cible


@pytest.mark.lent
def test_partie_generee_de_10000_ticks_dossier_events_seul(tmp_path: Path) -> None:
    complete = play(tmp_path / "generees", load_tunables(), ticks=10_000)
    jouees = tmp_path / "jouees"
    shutil.copytree(complete, jouees / complete.name)
    seule = reduire(complete, tmp_path / "seule" / complete.name)
    jouees_seules = tmp_path / "jouees-seules"
    reduire(complete, jouees_seules / complete.name)
    attendu = recalculees(complete, jouees)
    assert recalculees(seule, jouees_seules) == attendu
    for section in SECTIONS:
        assert any(v is not None for c, v in attendu.items() if c.startswith(section + "/"))


def test_evenements_construits_a_la_main(tmp_path: Path) -> None:
    """Valeurs attendues écrites à la main : fenêtre 1, ventes de 1500 (taxe 150) et de 100
    (taxe 10), destruction de trop de 5 ; fenêtre 2, vente de 240 (taxe 24). Le portefeuille 4
    (90) n'a plus d'écriture depuis le tick 7 : inactif à la fin de la fenêtre 2 (tick 20 000)."""
    generee = partie_a_la_main(tmp_path / "generees")
    jouees = tmp_path / "jouees"
    shutil.copytree(generee, jouees / NOM)
    valeurs = recalculees(generee, jouees)
    attendues = {
        "money_supply": 1500 - 150 + 100 - 10 - 5 + 240 - 24,
        "issued": 1500 + 100 + 240,
        "destroyed": 150 + 10 + 5 + 24,
        "destruction_tax_gap": 5,
        "price_index": 1000 * (10 + 12) // (10 + 15),
        "velocity": (150 + 10 + 5 + 24) * 1000 // 1651,
        "idle_share": 90 * 1000 // 1651,
        "inequality": abs(1561 - 90) * 2 * 1000 // (2 * 2 * 1651),
    }
    for section in SECTIONS:
        assert {
            c.rsplit("/", 1)[1]: v for c, v in valeurs.items() if c.startswith(section + "/")
        } == attendues, section
