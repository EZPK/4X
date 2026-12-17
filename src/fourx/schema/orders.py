"""Ordres et validation sans état.

Document : docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 2, 5 et 13 ; le marché à
files d'ordres : docs/designs/niveau-2-j1-commerce.md, « Interfaces (amendement 1) ».
"""

import enum

import msgspec

from fourx.schema.actors import ActorKind
from fourx.schema.ids import OrderId
from fourx.schema.results import RefusalCode
from fourx.schema.types import Id, Int64

__all__ = [
    "ORDER_QUOTA_PER_TICK",
    "CancelOrder",
    "Command",
    "CreateCharacter",
    "Direction",
    "Dock",
    "Mine",
    "Move",
    "Order",
    "OrderCategory",
    "OrderId",
    "PlaceOrder",
    "Side",
    "Source",
    "SubmittedOrder",
    "Transfer",
    "Undock",
    "identite",
    "validate_orders",
]

ORDER_QUOTA_PER_TICK = 5
POLICY_ID_MAX = 64


class OrderCategory(enum.Enum):
    PLAYER = "player"
    SYSTEM = "system"
    ADMIN = "admin"


class Move(msgspec.Struct, frozen=True, tag="move"):
    ship_id: Id
    target_system_id: Id


class Mine(msgspec.Struct, frozen=True, tag="mine"):
    ship_id: Id
    ore_id: Id


class Side(enum.Enum):
    BUY = "buy"
    SELL = "sell"


class Source(enum.Enum):
    """D'où vient la marchandise d'un ordre de vente."""

    CARGO = "cargo"
    HANGAR = "hangar"


class Direction(enum.Enum):
    LOAD = "load"  # du hangar vers la soute
    UNLOAD = "unload"  # de la soute vers le hangar


class Dock(msgspec.Struct, frozen=True, tag="dock"):
    ship_id: Id
    station_id: Id


class Undock(msgspec.Struct, frozen=True, tag="undock"):
    ship_id: Id


class PlaceOrder(msgspec.Struct, frozen=True, tag="place_order"):
    """Un ordre de marché ; `source` n'est lu que pour une vente. Le prix limite est en
    centièmes par unité."""

    ship_id: Id
    side: Side
    item_id: Id
    quantity: Int64
    limit_price: Int64
    duration_ticks: Int64
    source: Source


class CancelOrder(msgspec.Struct, frozen=True, tag="cancel_order"):
    ship_id: Id
    open_order_id: Id


class Transfer(msgspec.Struct, frozen=True, tag="transfer"):
    ship_id: Id
    item_id: Id
    quantity: Int64
    direction: Direction


class CreateCharacter(msgspec.Struct, frozen=True, tag="create_character"):
    actor_kind: ActorKind


Command = Move | Mine | Dock | Undock | PlaceOrder | CancelOrder | Transfer | CreateCharacter


class Order(msgspec.Struct, frozen=True):
    actor_id: Id
    number: Int64
    category: OrderCategory
    policy_id: str | None
    policy_version: Int64 | None
    command: Command


class SubmittedOrder(msgspec.Struct, frozen=True):
    """Un ordre tel que le journal et `step` le reçoivent ; sender_actor_id None : le serveur."""

    tick: Int64
    sender_actor_id: Id | None
    order: Order
    reception_refusal: RefusalCode | None


def identite(soumis: SubmittedOrder) -> OrderId:
    return OrderId(actor_id=soumis.order.actor_id, tick=soumis.tick, number=soumis.order.number)


def validate_orders(orders: tuple[SubmittedOrder, ...]) -> tuple[RefusalCode | None, ...]:
    """Validation sans état des ordres d'un point de connexion pour un tick.

    Contrôles, dans cet ordre (le premier qui s'applique donne le code) : format, numéro
    répété, quota, ordre au nom d'un autre acteur, catégorie autre que « joueur ».
    Les numéros répétés et le quota se comptent par acteur du point de connexion.
    """
    vus: dict[tuple[Id | None, int], int] = {}
    rangs: dict[int, int] = {}
    par_emetteur: dict[Id | None, list[tuple[int, int]]] = {}
    for indice, soumis in enumerate(orders):
        par_emetteur.setdefault(soumis.sender_actor_id, []).append((soumis.order.number, indice))
    for liste in par_emetteur.values():
        for rang, (_, indice) in enumerate(sorted(liste)):
            rangs[indice] = rang
    codes: list[RefusalCode | None] = []
    for indice, soumis in enumerate(orders):
        ordre = soumis.order
        cle = (soumis.sender_actor_id, ordre.number)
        if ordre.number < 0 or (
            ordre.policy_id is not None and len(ordre.policy_id) > POLICY_ID_MAX
        ):
            codes.append(RefusalCode.INVALID_FORMAT)
        elif cle in vus:
            codes.append(RefusalCode.DUPLICATE_NUMBER)
        elif rangs[indice] >= ORDER_QUOTA_PER_TICK:
            codes.append(RefusalCode.QUOTA_EXCEEDED)
        elif ordre.actor_id != soumis.sender_actor_id:
            codes.append(RefusalCode.ACTOR_MISMATCH)
        elif ordre.category is not OrderCategory.PLAYER:
            codes.append(RefusalCode.FORBIDDEN_CATEGORY)
        else:
            codes.append(None)
        vus.setdefault(cle, indice)
    return tuple(codes)
