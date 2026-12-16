"""Événements v2.

Document : docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 5 et 13 ; niveau 1, §6.
Leur forme de stockage, les segments Parquet, une table par type : docs/designs/
niveau-2-m2-observabilite.md, Technical Plan, point 2 (`event_columns`, `event_row`,
`event_from_row`). Version 1 : le marché de J1 (docs/designs/niveau-2-j1-commerce.md). Version 2 :
le marché à files d'ordres de l'amendement 1 de J1 (« Interfaces (amendement 1) »).
"""

import functools
from collections.abc import Sequence
from typing import Any

import msgspec
import msgspec.inspect
import msgspec.json

from fourx.schema.actors import ActorKind
from fourx.schema.ids import OrderId
from fourx.schema.ledger import LedgerEntry
from fourx.schema.market import Holder
from fourx.schema.orders import Direction, Side
from fourx.schema.results import RefusalCode
from fourx.schema.types import Id, Int64
from fourx.schema.visibility import Visibility

EVENT_SCHEMA_VERSION = 2


class CharacterCreated(msgspec.Struct, frozen=True, tag="character_created"):
    actor_id: Id
    actor_kind: ActorKind
    ship_id: Id


class OrderRefused(msgspec.Struct, frozen=True, tag="order_refused"):
    order_id: OrderId
    refusal: RefusalCode


class Departed(msgspec.Struct, frozen=True, tag="departed"):
    ship_id: Id
    system_id: Id


class Arrived(msgspec.Struct, frozen=True, tag="arrived"):
    ship_id: Id
    system_id: Id


class MiningStarted(msgspec.Struct, frozen=True, tag="mining_started"):
    ship_id: Id
    ore_id: Id
    rate: Int64


class MiningEnded(msgspec.Struct, frozen=True, tag="mining_ended"):
    ship_id: Id
    quantity: Int64


class Trade(msgspec.Struct, frozen=True, tag="trade"):
    """Une exécution, publique ; `price` en centièmes par unité."""

    station_id: Id
    item_id: Id
    quantity: Int64
    price: Int64
    buyer_kind: Holder
    seller_kind: Holder


class OrderFilled(msgspec.Struct, frozen=True, tag="order_filled"):
    """Les exécutions d'un ordre dans un tick, contre un même type de contrepartie, vues par son
    acteur. `open_order_id` vaut None pour la part exécutée tout de suite ; `payment` est payé par
    l'acheteur, `tax` par le vendeur (0 côté acheteur)."""

    ship_id: Id
    open_order_id: Id | None
    station_id: Id
    item_id: Id
    side: Side
    quantity: Int64
    payment: Int64
    tax: Int64
    counterparty: Holder


class OrderPlaced(msgspec.Struct, frozen=True, tag="order_placed"):
    open_order_id: Id
    station_id: Id
    item_id: Id
    side: Side
    quantity: Int64
    limit_price: Int64
    expiry_tick: Int64
    fee: Int64


class OrderCancelled(msgspec.Struct, frozen=True, tag="order_cancelled"):
    open_order_id: Id
    returned_quantity: Int64
    returned_money: Int64


class OrderExpired(msgspec.Struct, frozen=True, tag="order_expired"):
    open_order_id: Id
    returned_quantity: Int64
    returned_money: Int64


class Transferred(msgspec.Struct, frozen=True, tag="transferred"):
    ship_id: Id
    station_id: Id
    item_id: Id
    quantity: Int64
    direction: Direction


class Docked(msgspec.Struct, frozen=True, tag="docked"):
    ship_id: Id
    system_id: Id
    station_id: Id


class Undocked(msgspec.Struct, frozen=True, tag="undocked"):
    ship_id: Id
    system_id: Id
    station_id: Id


class StationConsumed(msgspec.Struct, frozen=True, tag="station_consumed"):
    station_id: Id
    item_id: Id
    quantity: Int64


class DepositRegenerated(msgspec.Struct, frozen=True, tag="deposit_regenerated"):
    deposit_id: Id
    stock: Int64


class LedgerEntryRecorded(msgspec.Struct, frozen=True, tag="ledger_entry_recorded"):
    entry: LedgerEntry


Payload = (
    CharacterCreated
    | OrderRefused
    | Departed
    | Arrived
    | MiningStarted
    | MiningEnded
    | Trade
    | OrderFilled
    | OrderPlaced
    | OrderCancelled
    | OrderExpired
    | Transferred
    | Docked
    | Undocked
    | StationConsumed
    | DepositRegenerated
    | LedgerEntryRecorded
)

# Une seule classe de visibilité par type d'événement (Technical Plan, point 5).
CLASSES: dict[type[Any], Visibility] = {
    CharacterCreated: Visibility.PUBLIC,
    OrderRefused: Visibility.PRIVATE,
    Departed: Visibility.NEARBY,
    Arrived: Visibility.NEARBY,
    MiningStarted: Visibility.PRIVATE,
    MiningEnded: Visibility.PRIVATE,
    Trade: Visibility.PUBLIC,
    OrderFilled: Visibility.PRIVATE,
    OrderPlaced: Visibility.PRIVATE,
    OrderCancelled: Visibility.PRIVATE,
    OrderExpired: Visibility.PRIVATE,
    Transferred: Visibility.PRIVATE,
    Docked: Visibility.NEARBY,
    Undocked: Visibility.NEARBY,
    StationConsumed: Visibility.PUBLIC,
    DepositRegenerated: Visibility.NEARBY,
    LedgerEntryRecorded: Visibility.ADMIN,
}


class Event(msgspec.Struct, frozen=True):
    tick: Int64
    seq: Int64
    event_schema_version: Int64
    rules_version: str
    actor_id: Id | None
    actor_kind: ActorKind | None
    policy_id: str | None
    policy_version: Int64 | None
    causation_id: OrderId | None
    visibility: Visibility
    payload: Payload


def event_json_schema() -> dict[str, object]:
    """Le JSON Schema des événements."""
    return msgspec.json.schema(Event)


# --- Segments Parquet : une table par type (niveau 2 de M2, Technical Plan, point 2)

PREFIXE_HOMONYME = "payload_"
TYPES_DUCKDB: dict[type[Any], str] = {
    msgspec.inspect.IntType: "BIGINT",
    msgspec.inspect.StrType: "VARCHAR",
    msgspec.inspect.EnumType: "VARCHAR",
}

Valeur = int | str | None


class EventColumn(msgspec.Struct, frozen=True):
    """Une colonne d'une table d'événements : son nom, son type DuckDB, et le chemin de sa valeur
    dans `msgspec.to_builtins(event)` (la charge utile est sous `payload`)."""

    name: str
    duckdb_type: str
    path: tuple[str, ...]


class EventTable(msgspec.Struct, frozen=True):
    """La table d'un type d'événement : son nom (le tag du type), le type de sa charge utile, ses
    colonnes ordonnées, et les chemins de ses champs composés facultatifs (vides sur toutes leurs
    colonnes quand ils sont absents)."""

    name: str
    payload: Any
    columns: tuple[EventColumn, ...]
    optional: tuple[tuple[str, ...], ...]


def _deplier(
    info: msgspec.inspect.Type,
    chemin: tuple[str, ...],
    nom: str,
    colonnes: list[EventColumn],
    facultatifs: list[tuple[str, ...]],
) -> None:
    """Ajoute les colonnes d'un champ : un champ composé est remplacé par ses champs, préfixés par
    son nom ; un champ facultatif l'est sur toutes ses colonnes."""
    if isinstance(info, msgspec.inspect.UnionType):
        presents = [t for t in info.types if not isinstance(t, msgspec.inspect.NoneType)]
        if len(presents) != 1 or len(info.types) != 2:
            raise TypeError(f"champ {nom} : seule l'union avec None est prise en charge")
        info = presents[0]
        if isinstance(info, msgspec.inspect.StructType):
            facultatifs.append(chemin)
    if isinstance(info, msgspec.inspect.StructType):
        for champ in info.fields:
            _deplier(
                champ.type, (*chemin, champ.name), f"{nom}_{champ.name}", colonnes, facultatifs
            )
        return
    type_duckdb = TYPES_DUCKDB.get(type(info))
    if type_duckdb is None:
        raise TypeError(f"champ {nom} : type sans colonne DuckDB : {info}")
    colonnes.append(EventColumn(name=nom, duckdb_type=type_duckdb, path=chemin))


@functools.cache
def event_columns() -> tuple[EventTable, ...]:
    """Les tables des événements, une par type de charge utile, dans l'ordre de `Payload` ;
    calculées une fois par processus."""
    return construire_tables()


def construire_tables() -> tuple[EventTable, ...]:
    """Les tables des événements, déduites des types `msgspec` (sans mémoire)."""
    info_evenement = msgspec.inspect.type_info(Event)
    assert isinstance(info_evenement, msgspec.inspect.StructType)
    enveloppe = [c for c in info_evenement.fields if c.name != "payload"]
    noms_enveloppe = {c.name for c in enveloppe}
    tables = []
    for type_charge in Payload.__args__:
        info = msgspec.inspect.type_info(type_charge)
        assert isinstance(info, msgspec.inspect.StructType)
        colonnes: list[EventColumn] = []
        facultatifs: list[tuple[str, ...]] = []
        for champ in enveloppe:
            _deplier(champ.type, (champ.name,), champ.name, colonnes, facultatifs)
        for champ in info.fields:
            nom = PREFIXE_HOMONYME + champ.name if champ.name in noms_enveloppe else champ.name
            _deplier(champ.type, ("payload", champ.name), nom, colonnes, facultatifs)
        assert isinstance(info.tag, str)
        tables.append(
            EventTable(
                name=info.tag,
                payload=type_charge,
                columns=tuple(colonnes),
                optional=tuple(facultatifs),
            )
        )
    return tuple(tables)


def event_table(event: Event) -> EventTable:
    """La table du type de l'événement."""
    for table in event_columns():
        if type(event.payload) is table.payload:
            return table
    raise TypeError(f"charge utile sans table : {type(event.payload).__name__}")


def event_row(event: Event) -> tuple[Valeur, ...]:
    """La ligne de l'événement dans sa table, dans l'ordre des colonnes."""
    brut = msgspec.to_builtins(event)
    ligne: list[Valeur] = []
    for colonne in event_table(event).columns:
        valeur: Any = brut
        for cle in colonne.path:
            valeur = None if valeur is None else valeur[cle]
        ligne.append(valeur)
    return tuple(ligne)


def event_from_row(table: EventTable, row: Sequence[Valeur]) -> Event:
    """L'événement d'une ligne de sa table : l'inverse exact de `event_row`."""
    if len(row) != len(table.columns):
        raise ValueError(f"{table.name} : {len(row)} valeurs pour {len(table.columns)} colonnes")
    brut: dict[str, Any] = {"payload": {"type": table.name}}
    for colonne, valeur in zip(table.columns, row, strict=True):
        parent = brut
        for cle in colonne.path[:-1]:
            parent = parent.setdefault(cle, {})
        parent[colonne.path[-1]] = valeur
    for chemin in sorted(table.optional, key=len, reverse=True):
        parent = brut
        for cle in chemin[:-1]:
            parent = parent[cle]
        valeurs = parent[chemin[-1]]
        if all(v is None for v in valeurs.values()):
            parent[chemin[-1]] = None
    return msgspec.convert(brut, Event)
