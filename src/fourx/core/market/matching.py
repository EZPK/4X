"""Le rapprochement d'un ordre de marché (Technical Plan, point 3, amendement 1).

L'ordre rencontre la file opposée de sa station et de son objet, échelle de la station comprise.
Priorité : le meilleur prix ; à prix égal, l'échelle de la station, puis le tick d'arrivée le
plus ancien, puis le rang de départage, puis l'identifiant. Chaque exécution se fait au prix de
l'offre déjà présente. Un ordre ne rencontre jamais un ordre du même acteur.

Au règlement, une station présente son échelle comme un ordre nouveau (`Incoming` sans acteur) :
chaque offre de l'échelle, dans l'ordre, rencontre les ordres d'acteurs qu'elle atteint, au prix
de ces ordres ; le reste de l'échelle n'entre pas en file.
"""

import msgspec

from fourx.core.market.ladder import Offer, ladder
from fourx.core.state import OpenOrder, State, Station
from fourx.core.tunables import Tunables
from fourx.schema.orders import Side
from fourx.schema.types import Id, Int64


class Incoming(msgspec.Struct, frozen=True):
    """Un ordre qui arrive : celui d'un acteur et de son vaisseau, ou l'échelle d'une station
    (`actor_id` et `ship_id` à None ; `quantity` borne alors le total, `limit_price` n'est pas
    lu : chaque offre a son prix)."""

    actor_id: Id | None
    ship_id: Id | None
    station_id: Id
    item_id: Id
    side: Side
    quantity: Int64
    limit_price: Int64


class Fill(msgspec.Struct, frozen=True):
    """Une exécution : la contrepartie (un ordre en file, ou la station si `open_order_id` vaut
    None), la quantité, et le prix en centièmes par unité."""

    open_order_id: Id | None
    quantity: Int64
    price: Int64


def _station(state: State, station_id: int) -> Station:
    for s in state.stations:
        if s.id == station_id:
            return s
    raise KeyError(station_id)


def _file_opposee(state: State, incoming: Incoming) -> list[OpenOrder]:
    """Les ordres en file que l'ordre peut rencontrer, triés par priorité, hors l'échelle."""
    oppose = Side.SELL if incoming.side is Side.BUY else Side.BUY
    ordres = [
        o
        for o in state.open_orders
        if o.station_id == incoming.station_id
        and o.item_id == incoming.item_id
        and o.side is oppose
        and o.actor_id != incoming.actor_id
    ]
    if oppose is Side.SELL:
        return sorted(ordres, key=lambda o: (o.limit_price, o.arrival_tick, o.rank, o.id))
    return sorted(ordres, key=lambda o: (-o.limit_price, o.arrival_tick, o.rank, o.id))


def _atteint(side: Side, limite: int, prix: int) -> bool:
    """Un achat atteint une offre de prix au plus égal ; une vente, de prix au moins égal."""
    return prix <= limite if side is Side.BUY else prix >= limite


def match(state: State, incoming: Incoming, tunables: Tunables) -> tuple[tuple[Fill, ...], int]:
    """Les exécutions de l'ordre, dans l'ordre où elles se font, et la quantité qui reste.
    Ne modifie pas l'état."""
    if incoming.actor_id is None:
        return _match_station(state, incoming, tunables)
    achats, ventes = ladder(_station(state, incoming.station_id), incoming.item_id, tunables)
    echelle: tuple[Offer, ...] = ventes if incoming.side is Side.BUY else achats
    # Chaque candidat : (clé de priorité, identifiant d'ordre ou None, prix, quantité).
    signe = 1 if incoming.side is Side.BUY else -1
    candidats: list[tuple[tuple[int, int, int, int, int], int | None, int, int]] = [
        ((signe * o.price, 0, 0, 0, 0), None, o.price, o.quantity) for o in echelle
    ]
    candidats += [
        ((signe * o.limit_price, 1, o.arrival_tick, o.rank, o.id), o.id, o.limit_price, o.remaining)
        for o in _file_opposee(state, incoming)
    ]
    reste = incoming.quantity
    executions: list[Fill] = []
    for _, ordre_id, prix, quantite in sorted(candidats, key=lambda c: c[0]):
        if reste == 0 or not _atteint(incoming.side, incoming.limit_price, prix):
            break
        pris = min(reste, quantite)
        executions.append(Fill(open_order_id=ordre_id, quantity=pris, price=prix))
        reste -= pris
    return tuple(executions), reste


def _match_station(
    state: State, incoming: Incoming, tunables: Tunables
) -> tuple[tuple[Fill, ...], int]:
    """L'échelle de la station, côté `incoming.side`, contre les ordres d'acteurs en file."""
    achats, ventes = ladder(_station(state, incoming.station_id), incoming.item_id, tunables)
    echelle = ventes if incoming.side is Side.SELL else achats
    file = _file_opposee(state, incoming)
    restants = [o.remaining for o in file]
    reste = incoming.quantity
    executions: list[Fill] = []
    for offre in echelle:
        disponible = min(offre.quantity, reste)
        for rang, ordre in enumerate(file):
            if disponible == 0:
                break
            if restants[rang] == 0:
                continue
            # La station vend : l'ordre d'achat doit atteindre son offre ; elle achète : l'ordre de
            # vente doit être au plus à son offre.
            if not _atteint(ordre.side, ordre.limit_price, offre.price):
                break
            pris = min(disponible, restants[rang])
            executions.append(Fill(open_order_id=ordre.id, quantity=pris, price=ordre.limit_price))
            restants[rang] -= pris
            disponible -= pris
            reste -= pris
    return tuple(executions), reste
