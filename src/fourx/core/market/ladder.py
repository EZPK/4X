"""L'échelle d'une station (Technical Plan, point 2 bis, amendement 1)."""

import msgspec

from fourx.core.state import Station
from fourx.core.tunables import Tunables
from fourx.schema.market import station_asks, station_bids
from fourx.schema.types import Int64


class Offer(msgspec.Struct, frozen=True):
    """Une offre de l'échelle : prix en centièmes par unité, et quantité."""

    price: Int64
    quantity: Int64


def ladder(
    station: Station, item_id: int, tunables: Tunables
) -> tuple[tuple[Offer, ...], tuple[Offer, ...]]:
    """L'échelle d'achat (du plus cher au moins cher) et de vente (du moins cher au plus cher)
    de la station pour cet objet, calculées sur son stock."""
    base = tunables.items[item_id - 1].base_prices[station.id - 1]
    stock = station.stocks[item_id - 1]
    regles = tunables.price_rules
    pas, bloc = tunables.ladder_steps, tunables.ladder_block
    achats = station_bids(base, stock, regles, pas, bloc)
    ventes = station_asks(base, stock, regles, pas, bloc)
    return (
        tuple(Offer(price=p, quantity=q) for p, q in achats),
        tuple(Offer(price=p, quantity=q) for p, q in ventes),
    )
