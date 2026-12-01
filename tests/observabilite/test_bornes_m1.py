"""Les fourchettes de la croissance de la masse et de l'émission restent celles de M1
(docs/designs/niveau-2-m2-observabilite.md, Technical Plan, point 6 ; plan détaillé, point 10).
Ce dossier sera protégé au plan détaillé, point 12 bis."""

from fourx.core.world import generate, npc_count
from fourx.server.tunables_loader import load_tunables
from fourx.tools.ranges import metric_ranges
from tests.economie.bornes import bornes


def test_croissance_et_emission_egales_aux_bornes_de_m1_sur_la_graine_1() -> None:
    reglages = load_tunables()
    initial = generate(1, reglages)
    n = npc_count(1, reglages)
    plafond = bornes(initial, n, reglages).emission_max
    fourchettes = metric_ranges(initial, n, reglages)
    assert fourchettes.money_supply_growth == (0, plafond)
    assert fourchettes.issued_by_reason == (1, plafond)
