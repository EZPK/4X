"""État du monde (docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 2, 4, 5 et 13 ; le
marché à files d'ordres : docs/designs/niveau-2-j1-commerce.md, « Interfaces (amendement 1) »).

Chaque champ de données d'une entité déclare sa classe de visibilité. Les tables sont des
tuples triés par identifiant croissant ; aucun dictionnaire ni ensemble n'apparaît dans l'état.
Les champs de l'amendement 1 ont une valeur par défaut, pour que les états construits avant lui
restent valables.
"""

from typing import Annotated

import msgspec

from fourx.core.ledger import Ledger
from fourx.schema.actors import Activity, ActorKind
from fourx.schema.events import Event
from fourx.schema.orders import Side
from fourx.schema.results import OrderResult
from fourx.schema.types import Id, Int64
from fourx.schema.visibility import Visibility, visible

PUBLIC = visible(Visibility.PUBLIC)
PRIVATE = visible(Visibility.PRIVATE)
NEARBY = visible(Visibility.NEARBY)


class System(msgspec.Struct, frozen=True):
    id: Annotated[Id, PUBLIC]
    neighbors: Annotated[tuple[Id, ...], PUBLIC]


class Deposit(msgspec.Struct, frozen=True):
    id: Annotated[Id, PUBLIC]
    system_id: Annotated[Id, PUBLIC]
    ore_id: Annotated[Id, PUBLIC]
    stock: Annotated[Int64, NEARBY]


class Station(msgspec.Struct, frozen=True):
    id: Annotated[Id, PUBLIC]
    system_id: Annotated[Id, PUBLIC]
    stocks: Annotated[tuple[Int64, ...], PUBLIC]  # par identifiant d'objet moins un


class Actor(msgspec.Struct, frozen=True):
    id: Annotated[Id, PUBLIC]
    kind: Annotated[ActorKind, PUBLIC]
    action_budget: Annotated[Int64, PRIVATE]


class Ship(msgspec.Struct, frozen=True):
    id: Annotated[Id, NEARBY]
    owner_id: Annotated[Id, NEARBY]
    system_id: Annotated[Id, NEARBY]
    capacity: Annotated[Int64, NEARBY]
    activity: Annotated[Activity, PRIVATE]
    route: Annotated[tuple[Id, ...], PRIVATE]
    ticks_to_next_jump: Annotated[Int64, PRIVATE]
    cargo: Annotated[tuple[Int64, ...], PRIVATE]
    mining_ore_id: Annotated[Id | None, PRIVATE]
    mined_since_start: Annotated[Int64, PRIVATE]
    docked_station_id: Annotated[Id | None, NEARBY] = None


class OpenOrder(msgspec.Struct, frozen=True):
    """Un ordre de marché en file. Prix limite en centièmes par unité ; `escrow`, le séquestre
    bloqué pour sa quantité restante (achat ; 0 pour une vente)."""

    id: Annotated[Id, PUBLIC]
    actor_kind: Annotated[ActorKind, PUBLIC]
    station_id: Annotated[Id, PUBLIC]
    item_id: Annotated[Id, PUBLIC]
    side: Annotated[Side, PUBLIC]
    limit_price: Annotated[Int64, PUBLIC]
    remaining: Annotated[Int64, PUBLIC]
    arrival_tick: Annotated[Int64, PUBLIC]
    rank: Annotated[Int64, PUBLIC]
    actor_id: Annotated[Id, PRIVATE]
    ship_id: Annotated[Id, PRIVATE]
    expiry_tick: Annotated[Int64, PRIVATE]
    escrow: Annotated[Int64, PRIVATE]


class Hangar(msgspec.Struct, frozen=True):
    """Le hangar d'un acteur dans une station ; seuls les hangars non vides sont gardés."""

    actor_id: Annotated[Id, PRIVATE]
    station_id: Annotated[Id, PRIVATE]
    quantities: Annotated[tuple[Int64, ...], PRIVATE]  # par identifiant d'objet moins un


class LastTick(msgspec.Struct, frozen=True):
    events: tuple[Event, ...]
    results: tuple[OrderResult, ...]


class State(msgspec.Struct, frozen=True):
    tick: Int64
    systems: tuple[System, ...]
    deposits: tuple[Deposit, ...]
    stations: tuple[Station, ...]
    actors: tuple[Actor, ...]
    ships: tuple[Ship, ...]
    ledger: Ledger
    last_tick: LastTick
    open_orders: tuple[OpenOrder, ...] = ()  # triés par identifiant
    hangars: tuple[Hangar, ...] = ()  # triés par acteur, puis par station
    next_order_id: Int64 = 1
