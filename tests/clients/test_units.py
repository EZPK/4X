"""Tests des grandeurs affichées et des icônes de la carte (docs/designs/niveau-2-j1-commerce.md,
objectif 11 ; plan détaillé, points 6 et 8 septies)."""

from pathlib import Path

import pytest

from fourx.clients.palette import PALETTE
from fourx.clients.units import (
    ICONES,
    SYMBOLES_SIMPLES,
    THINGS,
    amount,
    choisir_symboles,
    duration,
    duration_text,
    thing,
)

CLIENTS = Path(__file__).resolve().parents[2] / "src" / "fourx" / "clients"


def test_une_icone_deux_espaces_la_valeur() -> None:
    attendus = {"argent": "¤", "distance": "↦", "durée": "◔", "volume": "◫", "poids": "▼"}
    assert {nom: amount(nom, "12").plain for nom in ICONES} == {
        nom: f"{symbole}  12" for nom, symbole in attendus.items()
    }
    choisir_symboles(False)
    codes = {nom: ord(amount(nom, "12").plain[0]) for nom in ICONES}
    assert codes == {
        "argent": 0xEDE8,
        "distance": 0xEDA6,
        "durée": 0xF017,
        "volume": 0xF1B2,
        "poids": 0xEE94,
    }


def test_les_icones_des_choses_de_la_carte() -> None:
    assert {nom: thing(nom) for nom in THINGS} == {
        "système": "◆",
        "vaisseau": "▲",
        "station": "⌂",
        "gisement": "∴",
    }
    choisir_symboles(False)
    codes = {nom: ord(thing(nom)) for nom in THINGS}
    assert codes == {
        "système": 0x25C6,
        "vaisseau": 0xF0463,
        "station": 0xF0471,
        "gisement": 0xF0629,
    }


def test_l_argent_a_sa_couleur() -> None:
    couleurs = {nom: str(amount(nom, "1").spans[0].style) for nom in ICONES}
    assert couleurs.pop("argent") == PALETTE["vaisseau"]
    assert set(couleurs.values()) == {PALETTE["accent"]}


@pytest.mark.parametrize(
    ("ticks", "attendu"),
    [
        (0, "0 min"),
        (1, "1 min"),
        (20, "1 min"),
        (21, "2 min"),
        (400, "20 min"),
        (1180, "59 min"),
        (1181, "1 h"),
        (1200, "1 h"),
        (1220, "1 h 1 min"),
        (100_000, "83 h 20 min"),
    ],
)
def test_durees_en_heures_et_minutes(ticks: int, attendu: str) -> None:
    assert duration_text(ticks) == attendu
    assert duration(ticks).plain == f"◔  {attendu}"


def test_aucune_icone_ailleurs_dans_le_client() -> None:
    """Une icône se change à un seul endroit (ADR 0012)."""
    symboles = [*ICONES.values(), *SYMBOLES_SIMPLES.values()]
    symboles += [glyphe for paire in THINGS.values() for glyphe in paire]
    for chemin in sorted(CLIENTS.glob("*.py")):
        if chemin.name != "units.py":
            source = chemin.read_text(encoding="utf-8")
            assert [s for s in symboles if s in source] == [], chemin.name
