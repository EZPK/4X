"""Observation d'un acteur (docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 5 et 13).

Les vues reprennent les noms des champs de données de l'état. `wallet_balance` reprend le
solde (`balance`) du portefeuille personnel de l'acteur, `action_budget` celui de l'acteur.
"""

import msgspec

from fourx.schema.actors import Activity, ActorKind
from fourx.schema.events import Event
from fourx.schema.market import Holder, Item, PriceRules
from fourx.schema.orders import Side
from fourx.schema.results import OrderResult
from fourx.schema.types import Id, Int64


class SystemView(msgspec.Struct, frozen=True):
    id: Id
    neighbors: tuple[Id, ...]


class DepositView(msgspec.Struct, frozen=True):
    id: Id
    system_id: Id
    ore_id: Id
    stock: Int64 | None  # None hors de portée (ADR 0005)


class StationView(msgspec.Struct, frozen=True):
    id: Id
    system_id: Id
    stocks: tuple[Int64, ...]


class ActorView(msgspec.Struct, frozen=True):
    id: Id
    kind: ActorKind


class OwnShipView(msgspec.Struct, frozen=True):
    id: Id
    owner_id: Id
    system_id: Id
    capacity: Int64
    activity: Activity
    route: tuple[Id, ...]
    ticks_to_next_jump: Int64
    cargo: tuple[Int64, ...]
    mining_ore_id: Id | None
    mined_since_start: Int64
    docked_station_id: Id | None = None


class OtherShipView(msgspec.Struct, frozen=True):
    id: Id
    owner_id: Id
    system_id: Id
    capacity: Int64
    docked_station_id: Id | None = None


class LevelView(msgspec.Struct, frozen=True):
    """Un niveau de prix d'un carnet : prix en centièmes, quantité totale, et les détenteurs
    présents, dans l'ordre de déclaration de `Holder`, sans doublon."""

    price: Int64
    quantity: Int64
    holders: tuple[Holder, ...]


class BookView(msgspec.Struct, frozen=True):
    """Le carnet d'un objet dans une station : au plus 10 niveaux de chaque côté, du meilleur au
    moins bon (achat : du plus cher ; vente : du moins cher), échelle de la station comprise."""

    station_id: Id
    item_id: Id
    bids: tuple[LevelView, ...]
    asks: tuple[LevelView, ...]


class OwnOrderView(msgspec.Struct, frozen=True):
    """Un ordre en file de l'acteur : les champs de `OpenOrder`."""

    id: Id
    actor_kind: ActorKind
    station_id: Id
    item_id: Id
    side: Side
    limit_price: Int64
    remaining: Int64
    arrival_tick: Int64
    rank: Int64
    actor_id: Id
    ship_id: Id
    expiry_tick: Int64
    escrow: Int64


class HangarView(msgspec.Struct, frozen=True):
    station_id: Id
    quantities: tuple[Int64, ...]


class PublicTunablesView(msgspec.Struct, frozen=True):
    """Les réglages publics (ADR 0003) : la capacité est dans OwnShipView."""

    jump_ticks: Int64
    mining_rate: Int64
    tax_rate_bp: Int64
    price_rules: PriceRules
    items: tuple[Item, ...]
    ladder_steps: Int64
    ladder_block: Int64
    order_fee_bp: Int64
    order_durations: tuple[Int64, ...]
    max_open_orders: Int64


class Observation(msgspec.Struct, frozen=True):
    tick: Int64
    actor_id: Id
    systems: tuple[SystemView, ...]
    deposits: tuple[DepositView, ...]
    stations: tuple[StationView, ...]
    actors: tuple[ActorView, ...]
    own_ships: tuple[OwnShipView, ...]
    other_ships: tuple[OtherShipView, ...]
    wallet_balance: Int64
    action_budget: Int64
    events: tuple[Event, ...]
    results: tuple[OrderResult, ...]
    books: tuple[BookView, ...]
    own_orders: tuple[OwnOrderView, ...]
    hangars: tuple[HangarView, ...]
    public_tunables: PublicTunablesView  # dernier champ, pour l'ordre d'encodage (ADR 0003)
