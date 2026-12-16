"""Aucun prix ne reste au plus bas (docs/designs/niveau-2-j1-commerce.md, objectif 9 ; Technical
Plan, point 8) : sur la partie de référence, le stock d'un objet est plein au plus 25 % du temps,
dans chaque station. Les stocks sont recalculés à partir des événements, depuis 0.

Depuis l'amendement 1 de J1 (plan détaillé, point 8 quinquies), le stock d'une station change aussi
par les exécutions : un `Trade` dont la station est l'acheteur l'augmente, un `Trade` dont elle est
le vendeur le diminue. La mesure de l'objectif 9 ne change pas.
"""

import enum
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


def variation(charge: Any) -> int | None:
    """La variation du stock de la station de l'événement, ou `None` s'il ne le change pas."""
    nom = type(charge).__name__
    if nom == "Trade":
        if charge.buyer_kind.name == "STATION":
            return int(charge.quantity)
        if charge.seller_kind.name == "STATION":
            return -int(charge.quantity)
        return None
    sens = SENS.get(nom)
    return None if sens is None else sens * charge.quantity


def ticks_pleins(
    charges: Iterable[tuple[int, Any]], full_stock: int, ticks: int
) -> dict[tuple[int, int], int]:
    """Par (station, objet) : le nombre de ticks, sur `ticks`, finis avec un stock plein.
    `charges` : des couples (tick, charge utile d'un événement)."""
    variations: dict[tuple[int, int], dict[int, int]] = {}
    for tick, charge in charges:
        ecart = variation(charge)
        if ecart is not None:
            par_tick = variations.setdefault((charge.station_id, charge.item_id), {})
            par_tick[tick] = par_tick.get(tick, 0) + ecart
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


class Holder(enum.Enum):
    """Reconnu par le nom de ses membres (amendement 1 de J1)."""

    STATION = "station"
    NPC = "npc"


@dataclass
class Trade:
    """Une exécution, reconnue par son nom (amendement 1 de J1)."""

    station_id: int
    item_id: int
    quantity: int
    buyer_kind: Holder
    seller_kind: Holder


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


def test_ticks_pleins_par_les_executions() -> None:
    """La station achète 100 au tick 2 (plein aux ticks 2 et 3), vend 1 au tick 4 ; un échange
    entre deux PNJ ne change pas son stock."""
    charges = [
        (2, Trade(1, 1, 100, Holder.STATION, Holder.NPC)),
        (3, Trade(1, 1, 50, Holder.NPC, Holder.NPC)),
        (4, Trade(1, 1, 1, Holder.NPC, Holder.STATION)),
        (6, Trade(1, 1, 1, Holder.STATION, Holder.NPC)),  # plein à nouveau, ticks 6 à 10
    ]
    assert ticks_pleins(charges, 100, 10) == {(1, 1): 7}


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
