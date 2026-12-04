"""Aucun prix ne reste au plus bas (docs/designs/niveau-2-j1-commerce.md, objectif 9 ; Technical
Plan, point 8) : sur la partie de référence, le stock d'un objet est plein au plus 25 % du temps,
dans chaque station. Les stocks sont recalculés à partir des événements, depuis 0.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

import pytest

from fourx.core.world import generate
from fourx.schema import events
from fourx.server.order_log import import_jsonl
from fourx.server.tunables_loader import load_tunables
from fourx.tools.replay import replay_orders
from tests.rejeu.partie_reference import GRAINE, TICKS, dossier_de_revision

SENS = {"Sale": 1, "Purchase": -1, "StationConsumed": -1}


def ticks_pleins(
    charges: Iterable[tuple[int, Any]], full_stock: int, ticks: int
) -> dict[tuple[int, int], int]:
    """Par (station, objet) : le nombre de ticks, sur `ticks`, finis avec un stock plein.
    `charges` : des couples (tick, charge utile d'un événement)."""
    variations: dict[tuple[int, int], dict[int, int]] = {}
    for tick, charge in charges:
        sens = SENS.get(type(charge).__name__)
        if sens is not None:
            par_tick = variations.setdefault((charge.station_id, charge.item_id), {})
            par_tick[tick] = par_tick.get(tick, 0) + sens * charge.quantity
    resultat: dict[tuple[int, int], int] = {}
    for cle, par_tick in variations.items():
        stock = plein = 0
        dates = sorted(par_tick)
        for tick, suivant in zip(dates, [*dates[1:], ticks + 1], strict=True):
            stock += par_tick[tick]
            plein += suivant - tick if stock >= full_stock else 0
        resultat[cle] = plein
    return resultat


@dataclass
class Sale:
    station_id: int
    item_id: int
    quantity: int


class Purchase(Sale):
    pass


class StationConsumed(Sale):
    pass


def test_ticks_pleins() -> None:
    charges = [
        (3, Sale(1, 1, 60)),
        (5, Sale(1, 1, 40)),  # plein du tick 5 au tick 7
        (8, StationConsumed(1, 1, 1)),
        (9, Sale(1, 1, 1)),  # plein aux ticks 9 et 10
        (4, Sale(2, 1, 100)),
        (4, Purchase(2, 1, 1)),  # jamais plein en fin de tick
    ]
    assert ticks_pleins(charges, 100, 10) == {(1, 1): 5, (2, 1): 0}


@pytest.mark.lent
@pytest.mark.skipif(
    not hasattr(events, "StationConsumed"), reason="les stations n'ont pas encore de stock"
)
def test_aucun_prix_ne_reste_au_plus_bas() -> None:
    tunables: Any = load_tunables()
    _, ordres = import_jsonl(dossier_de_revision() / "orders.jsonl")
    initial: Any = generate(GRAINE, tunables)
    assert not any(any(s.stocks) for s in initial.stations), "le calcul part de stocks nuls"
    _, evenements = replay_orders(initial, ordres, GRAINE, tunables)
    charges = ((e.tick, e.payload) for e in evenements)
    pleins = ticks_pleins(charges, tunables.full_stock, TICKS)
    assert pleins, "aucun échange dans la partie de référence"
    trop = {cle: n for cle, n in pleins.items() if 4 * n > TICKS}
    assert not trop, f"stock plein plus de 25 % du temps (station, objet) : {trop}"
