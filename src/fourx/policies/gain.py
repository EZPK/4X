"""Le gain d'une vente et d'un minage, lu dans l'observation.

Documents : docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 5 (les PNJ), et Technical
Plan, point 6, amendement 1 (version 4). Le montant net est celui d'une vente immédiate, taxe
déduite, calculé sur les offres d'achat du carnet observé. Les gains par tick se comparent en
fractions exactes ; à égalité, la durée la plus courte l'emporte, puis le plus petit identifiant.
"""

from dataclasses import dataclass
from fractions import Fraction

from fourx.policies.geometry import distances
from fourx.schema.market import room_for, sale_tax
from fourx.schema.observation import (
    BookView,
    DepositView,
    LevelView,
    Observation,
    OwnShipView,
    StationView,
)


@dataclass(frozen=True)
class Destination:
    """Une station ou un gisement, son système, le montant net attendu et la durée pour l'avoir."""

    id: int
    system_id: int
    net: int
    ticks: int


def plafond(a: int, b: int) -> int:
    return -(-a // b)


def book(observation: Observation, station_id: int, item_id: int) -> BookView | None:
    """Le carnet observé d'un objet dans une station."""
    for b in observation.books:
        if (b.station_id, b.item_id) == (station_id, item_id):
            return b
    return None


def walk(levels: tuple[LevelView, ...], quantity: int) -> tuple[int, int, int | None]:
    """Parcourt les niveaux, du meilleur au moins bon, pour `quantity` unités : la quantité
    couverte, sa valeur en centièmes, et le prix du dernier niveau atteint (None sans niveau)."""
    couverte, valeur, dernier = 0, 0, None
    for niveau in levels:
        if couverte >= quantity:
            break
        pris = min(quantity - couverte, niveau.quantity)
        couverte += pris
        valeur += pris * niveau.price
        dernier = niveau.price
    return couverte, valeur, dernier


def net_amount(observation: Observation, station: StationView, item_id: int, quantity: int) -> int:
    """Le montant d'une vente immédiate dans la station, taxe déduite : les offres d'achat du
    carnet observé, de la meilleure à la moins bonne."""
    carnet = book(observation, station.id, item_id)
    if carnet is None:
        return 0
    _, valeur, _ = walk(carnet.bids, quantity)
    montant = valeur // 100
    return montant - sale_tax(montant, observation.public_tunables.tax_rate_bp)


def best_station(
    observation: Observation, navire: OwnShipView, system_id: int, item_id: int, quantity: int
) -> Destination | None:
    """La meilleure station où vendre depuis le système : le plus grand montant net ÷ (trajet +
    durée pour remplir une soute vide). `ticks` est la durée du trajet."""
    publics = observation.public_tunables
    vide = (0,) * len(publics.items)
    remplissage = plafond(
        room_for(navire.capacity, vide, publics.items, item_id), publics.mining_rate
    )
    dist = distances(observation.systems, system_id)
    stations = [
        Destination(
            s.id,
            s.system_id,
            net_amount(observation, s, item_id, quantity),
            dist[s.system_id] * publics.jump_ticks,
        )
        for s in observation.stations
        if s.system_id in dist
    ]
    return min(
        stations,
        key=lambda s: (-Fraction(s.net, s.ticks + remplissage), s.ticks, s.id),
        default=None,
    )


def best_deposit(
    observation: Observation, navire: OwnShipView, seen_empty: frozenset[int]
) -> tuple[DepositView, Destination] | None:
    """Le gisement au plus grand montant net par tick : y aller, miner, aller à sa meilleure
    station et vendre. Seul le minerai à extraire compte, pas le reste de la soute. Le stock d'un
    gisement non vide ne compte pas : visible de près seulement, il ferait changer d'avis le
    vaisseau à chaque arrivée, et il tournerait en rond."""
    publics = observation.public_tunables
    dist = distances(observation.systems, navire.system_id)
    candidats: list[tuple[DepositView, Destination]] = []
    for d in observation.deposits:
        if d.system_id not in dist or d.id in seen_empty:
            continue
        quantite = room_for(navire.capacity, navire.cargo, publics.items, d.ore_id)
        if quantite == 0 or d.stock == 0:
            continue
        station = best_station(observation, navire, d.system_id, d.ore_id, quantite)
        if station is None:
            continue
        duree = (
            dist[d.system_id] * publics.jump_ticks
            + plafond(quantite, publics.mining_rate)
            + station.ticks
            + 1
        )
        candidats.append((d, Destination(d.id, d.system_id, station.net, duree)))
    return min(
        candidats,
        key=lambda c: (-Fraction(c[1].net, c[1].ticks), c[1].ticks, c[1].id),
        default=None,
    )
