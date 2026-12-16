"""Tests des fourchettes des métriques (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 6 et 8 ; plan détaillé, point 8)."""

import ast
from pathlib import Path

import msgspec
import pytest

from fourx.core.world import generate, npc_count
from fourx.server.tunables_loader import load_tunables
from fourx.tools import ranges
from fourx.tools.ranges import (
    Ranges,
    bornes_de_l_indice,
    cycles_d_un_transporteur,
    emission_max,
    idle_threshold_ticks,
    metric_ranges,
    vitesse_max,
)
from tests.aide_monde import REGLAGES, monde, station
from tests.economie.bornes import bornes

REGLAGES_REELS = load_tunables()
SOURCE = Path(ranges.__file__)


def test_seuil_d_inactivite() -> None:
    assert idle_threshold_ticks == 10_000


def test_fourchettes_de_la_graine_1_avec_les_reglages_actuels() -> None:
    initial = generate(1, REGLAGES_REELS)
    resultat = metric_ranges(initial, npc_count(1, REGLAGES_REELS), REGLAGES_REELS)
    plafond = bornes(initial, npc_count(1, REGLAGES_REELS), REGLAGES_REELS).emission_max
    assert resultat == Ranges(
        money_supply_growth=(0, plafond),
        issued_by_reason=(1, plafond),
        destruction_tax_gap=(0, 0),
        price_index=(271, 3681),
        velocity=(0, 3780),
        idle_share=(0, 100),
        inequality=(0, 350),
        freshness=(0, 172_800),
    )


@pytest.mark.parametrize("graine", [1, 2, 3, 7, 11, 23])
@pytest.mark.parametrize(
    "changements", [{}, {"jump_ticks": 7}, {"mining_rate": 3}, {"cargo_capacity": 333}]
)
def test_emission_max_egale_a_celle_de_m1(graine: int, changements: dict[str, int]) -> None:
    """Même méthode que `tests/economie/bornes.py`, y compris quand W ÷ C_min ne tombe pas
    juste (arrondi vers le haut)."""
    reglages = msgspec.structs.replace(REGLAGES_REELS, **changements)
    initial = generate(graine, reglages)
    n = npc_count(graine, reglages)
    assert emission_max(initial, n, reglages) == bornes(initial, n, reglages).emission_max


def test_emission_max_arrondit_le_nombre_de_cycles_vers_le_haut() -> None:
    """Monde de test : station dans system_1, gisement à 1 saut ; J = 5, M = 100 ÷ 10 = 10,
    C_min = 2 × 1 × 5 + 10 = 20 ; avec J = 7 : C_min = 24, ⌈10 000 ÷ 24⌉ = 417."""
    initial = monde()
    assert emission_max(initial, 2, REGLAGES) == 2 * (500 + 1) * 100 * 15
    autres = msgspec.structs.replace(REGLAGES, jump_ticks=7)
    assert emission_max(initial, 2, autres) == 2 * (417 + 1) * 100 * 15


def test_emission_max_refuse_un_cycle_nul() -> None:
    nuls = msgspec.structs.replace(REGLAGES, jump_ticks=0, cargo_capacity=5)
    with pytest.raises(ValueError, match="^un cycle dure au moins un tick$"):
        emission_max(monde(reglages=nuls), 1, nuls)


def test_bornes_de_l_indice_et_vitesse_sur_un_monde_de_test() -> None:
    """Une seule station, aux prix (10, 15) : l'indice ne peut pas bouger ; vente la plus taxée
    en proportion : une unité à 15, taxe ⌈1,5⌉ = 2, net 13 (à 10 : taxe 1, net 9, 111 ‰)."""
    initial = monde()
    assert bornes_de_l_indice(initial, REGLAGES) == (1000, 1000)
    assert vitesse_max(initial, 2, REGLAGES) == 1000 * 2 // 13
    sans_taxe = msgspec.structs.replace(REGLAGES, tax_rate_bp=0)
    assert vitesse_max(initial, 2, sans_taxe) == 0


def test_plafond_de_la_vitesse_avec_frais_et_transporteur() -> None:
    """Une station : pas de voyage du transporteur (b'_h = 0), donc B = 0. V = 2 × 501 × 100 × 15
    = 1 503 000 ; frais de 100 et taxe de 1000 : O = ⌈1100 × V ÷ 10 000⌉ = 165 330 ; un mineur
    sur deux PNJ, dotation 60 000 : ⌈1000 × 165 330 ÷ 60 000⌉ = 2756."""
    reglages = msgspec.structs.replace(
        REGLAGES, order_fee_bp=100, hauler_count=1, npc_start_money=60_000
    )
    assert vitesse_max(monde(), 2, reglages) == 2756
    sans_dotation = msgspec.structs.replace(reglages, npc_start_money=0)
    with pytest.raises(
        ValueError, match="^plafond de la vitesse non calculable : aucune dotation de mineur$"
    ):
        vitesse_max(monde(), 2, sans_dotation)


def test_imports_de_ranges_limites() -> None:
    autorises = {"fourx.core.state", "fourx.core.tunables", "fourx.core.arith", "fourx.schema"}
    arbre = ast.parse(SOURCE.read_text(encoding="utf-8"))
    modules = set()
    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.ImportFrom) and noeud.module:
            modules.add(noeud.module)
        elif isinstance(noeud, ast.Import):
            modules.update(alias.name for alias in noeud.names)
    du_projet = {m for m in modules if m.startswith("fourx")}
    assert du_projet
    assert all(m in autorises or m.startswith("fourx.schema.") for m in du_projet), du_projet


def test_cycles_d_un_transporteur_sur_la_paire_de_stations_la_plus_proche() -> None:
    """Stations dans system_1 et system_2 (1 saut) : avec J = 1, C_h = 1, ⌈10 000 ÷ 1⌉ + 1 ;
    dans system_1 et system_3 (2 sauts) : C_h = 2. Avec J = 0, le voyage est refusé."""
    voisines = msgspec.structs.replace(monde(), stations=(station(1, 1), station(2, 2)))
    assert cycles_d_un_transporteur(voisines, 1) == 10_001
    eloignees = msgspec.structs.replace(monde(), stations=(station(1, 1), station(2, 3)))
    assert cycles_d_un_transporteur(eloignees, 1) == 5001
    with pytest.raises(ValueError, match="^un voyage du transporteur dure au moins un tick$"):
        cycles_d_un_transporteur(eloignees, 0)


def test_plafond_de_la_vitesse_avec_frais_sans_transporteur() -> None:
    """Frais de 100 sans transporteur : la borne de M2 ne suffit plus. V = 1 503 000,
    O = 165 330 ; deux mineurs dotés de 60 000 : ⌈1000 × 165 330 ÷ 120 000⌉ = 1378. Avec une
    dotation de 1 et un seul mineur, la masse minimale est encore positive : V = 751 500,
    O = 82 665, plafond 82 665 000."""
    reglages = msgspec.structs.replace(REGLAGES, order_fee_bp=100, npc_start_money=60_000)
    assert vitesse_max(monde(), 2, reglages) == 1378
    minimale = msgspec.structs.replace(reglages, npc_start_money=1)
    assert vitesse_max(monde(), 1, minimale) == 82_665_000
