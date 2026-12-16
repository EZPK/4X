"""Tests du paquet schema (docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 5 et 13)."""

import msgspec
import msgspec.inspect
import msgspec.json
import pytest

from fourx.schema import events, ids, observation, orders, protocol, types, visibility
from fourx.schema.actors import Activity, ActorKind
from fourx.schema.ledger import AccountKind, LedgerEntry, Reason
from fourx.schema.orders import (
    ORDER_QUOTA_PER_TICK,
    CreateCharacter,
    Mine,
    Move,
    Order,
    OrderCategory,
    PlaceOrder,
    Side,
    Source,
    SubmittedOrder,
    identite,
    validate_orders,
)
from fourx.schema.results import RefusalCode
from tests.aide_evenements import evenements_varies
from tests.aide_observation import publics


def soumis(
    actor: int,
    number: int,
    sender: int | None = None,
    category: OrderCategory = OrderCategory.PLAYER,
    policy_id: str | None = None,
) -> SubmittedOrder:
    return SubmittedOrder(
        tick=3,
        sender_actor_id=actor if sender is None else sender,
        order=Order(
            actor_id=actor,
            number=number,
            category=category,
            policy_id=policy_id,
            policy_version=None,
            command=Mine(ship_id=1, ore_id=1),
        ),
        reception_refusal=None,
    )


def test_bornes_64_bits() -> None:
    assert types.MIN_INT64 == -(2**63) and types.MAX_INT64 == 2**63 - 1
    with pytest.raises(msgspec.ValidationError):
        msgspec.convert({"actor_id": 0, "tick": 1, "number": 1}, ids.OrderId)
    with pytest.raises(msgspec.ValidationError):
        msgspec.convert({"actor_id": 1, "tick": 2**63, "number": 1}, ids.OrderId)
    assert msgspec.convert({"actor_id": 1, "tick": -(2**63), "number": 0}, ids.OrderId).tick == -(
        2**63
    )


def test_valeurs_des_enumerations() -> None:
    assert [k.value for k in ActorKind] == ["human", "ai_player", "npc"]
    assert [a.value for a in Activity] == ["idle", "en_route", "mining"]
    assert [c.value for c in OrderCategory] == ["player", "system", "admin"]
    assert [r.value for r in Reason] == [
        "item_sale",
        "sale_tax",
        "item_purchase",
        "order_escrow",
        "escrow_release",
        "trade_payment",
        "order_fee",
        "starting_grant",
    ]
    assert [k.value for k in AccountKind] == [
        "issuance",
        "destruction",
        "escrow",
        "personal_wallet",
        "corporation_wallet",
    ]
    assert [v.value for v in visibility.Visibility] == [
        "public",
        "corporation",
        "private",
        "admin",
        "nearby",
    ]
    assert len(RefusalCode) == 28
    assert all(code.value == code.name.lower() for code in RefusalCode)


def test_visible_et_classe_de() -> None:
    meta = visibility.visible(visibility.Visibility.PRIVATE)
    assert meta.extra == {"visibility": "private"}
    assert visibility.classe_de(meta.extra) is visibility.Visibility.PRIVATE
    assert visibility.classe_de(None) is None
    assert visibility.classe_de({}) is None
    assert visibility.classe_de({"autre": 1}) is None


def test_commandes_et_identite() -> None:
    assert (
        msgspec.json.encode(Move(ship_id=1, target_system_id=3))
        == b'{"type":"move","ship_id":1,"target_system_id":3}'
    )
    assert (
        msgspec.json.encode(CreateCharacter(actor_kind=ActorKind.NPC))
        == b'{"type":"create_character","actor_kind":"npc"}'
    )
    ordre = Order(
        actor_id=2,
        number=5,
        category=OrderCategory.PLAYER,
        policy_id=None,
        policy_version=None,
        command=PlaceOrder(
            ship_id=1,
            side=Side.SELL,
            item_id=2,
            quantity=3,
            limit_price=1000,
            duration_ticks=100,
            source=Source.CARGO,
        ),
    )
    decode = msgspec.json.decode(msgspec.json.encode(ordre), type=Order)
    assert decode == ordre and isinstance(decode.command, PlaceOrder)
    s = SubmittedOrder(
        tick=4, sender_actor_id=2, order=ordre, reception_refusal=RefusalCode.QUOTA_EXCEEDED
    )
    assert identite(s) == ids.OrderId(actor_id=2, tick=4, number=5)
    assert orders.OrderId is ids.OrderId


def test_validation_ordre_valide() -> None:
    assert validate_orders((soumis(1, 1),)) == (None,)
    assert validate_orders(()) == ()


def test_validation_format() -> None:
    assert validate_orders((soumis(1, -1),)) == (RefusalCode.INVALID_FORMAT,)
    assert validate_orders((soumis(1, 0, policy_id="p" * 64),)) == (None,)
    assert validate_orders((soumis(1, 0, policy_id="p" * 65),)) == (RefusalCode.INVALID_FORMAT,)


def test_validation_numero_repete() -> None:
    assert validate_orders((soumis(1, 2), soumis(1, 2), soumis(1, 2))) == (
        None,
        RefusalCode.DUPLICATE_NUMBER,
        RefusalCode.DUPLICATE_NUMBER,
    )
    assert validate_orders((soumis(1, 2), soumis(2, 2))) == (None, None)


def test_validation_quota_garde_les_plus_petits_numeros() -> None:
    assert ORDER_QUOTA_PER_TICK == 5
    lot = tuple(soumis(1, n) for n in (7, 1, 2, 3, 4, 5, 6))
    assert validate_orders(lot) == (
        RefusalCode.QUOTA_EXCEEDED,
        None,
        None,
        None,
        None,
        None,
        RefusalCode.QUOTA_EXCEEDED,
    )
    autres = tuple(soumis(1, n) for n in range(5)) + (soumis(2, 9),)
    assert validate_orders(autres)[-1] is None


def test_validation_acteur_et_categorie() -> None:
    assert validate_orders((soumis(2, 1, sender=1),)) == (RefusalCode.ACTOR_MISMATCH,)
    assert validate_orders((soumis(1, 1, category=OrderCategory.ADMIN),)) == (
        RefusalCode.FORBIDDEN_CATEGORY,
    )
    assert validate_orders((soumis(1, 1, category=OrderCategory.SYSTEM),)) == (
        RefusalCode.FORBIDDEN_CATEGORY,
    )
    assert validate_orders((soumis(2, -1, sender=1, category=OrderCategory.ADMIN),)) == (
        RefusalCode.INVALID_FORMAT,
    )


def test_evenements_classes_et_schema() -> None:
    assert len(events.CLASSES) == 17
    assert events.CLASSES[events.OrderFilled] is visibility.Visibility.PRIVATE
    assert events.CLASSES[events.LedgerEntryRecorded] is visibility.Visibility.ADMIN
    assert events.CLASSES[events.Departed] is visibility.Visibility.NEARBY
    publics = {t.__name__ for t, c in events.CLASSES.items() if c is visibility.Visibility.PUBLIC}
    assert publics == {"CharacterCreated", "StationConsumed", "Trade"}
    proches = {t.__name__ for t, c in events.CLASSES.items() if c is visibility.Visibility.NEARBY}
    assert proches == {"Departed", "Arrived", "DepositRegenerated", "Docked", "Undocked"}
    schema = events.event_json_schema()
    assert schema["$ref"] == "#/$defs/Event"
    definitions = schema["$defs"]
    assert isinstance(definitions, dict)
    assert {
        "OrderFilled",
        "Trade",
        "MiningEnded",
        "LedgerEntryRecorded",
        "LedgerEntry",
        "OrderId",
    } <= set(definitions)
    assert events.EVENT_SCHEMA_VERSION == 2


def test_evenement_aller_retour() -> None:
    e = events.Event(
        tick=1,
        seq=0,
        event_schema_version=0,
        rules_version="rules-0+x",
        actor_id=None,
        actor_kind=None,
        policy_id=None,
        policy_version=None,
        causation_id=None,
        visibility=visibility.Visibility.ADMIN,
        payload=events.LedgerEntryRecorded(
            entry=LedgerEntry(
                debit_account_id=1,
                credit_account_id=3,
                amount=5,
                reason=Reason.ITEM_SALE,
                cause=None,
            )
        ),
    )
    assert msgspec.json.decode(msgspec.json.encode(e), type=events.Event) == e


def test_protocole() -> None:
    assert protocol.PROTOCOL_VERSION == 4
    message = protocol.SubmitOrders(protocol_version=4, orders=())
    assert msgspec.json.decode(msgspec.json.encode(message), type=protocol.SubmitOrders) == message
    obs = observation.Observation(
        tick=0,
        actor_id=1,
        systems=(),
        deposits=(),
        stations=(),
        actors=(),
        own_ships=(),
        other_ships=(),
        wallet_balance=0,
        action_budget=0,
        events=(),
        results=(),
        books=(),
        own_orders=(),
        hangars=(),
        public_tunables=publics((10, 15)),
    )
    assert observation.Observation.__struct_fields__[-1] == "public_tunables"
    maj = protocol.TickUpdate(protocol_version=4, observation=obs)
    assert msgspec.json.decode(msgspec.json.encode(maj), type=protocol.TickUpdate) == maj


# --- Segments Parquet (docs/designs/niveau-2-m2-observabilite.md, Technical Plan, point 2)

ENVELOPPE = [
    ("tick", "BIGINT"),
    ("seq", "BIGINT"),
    ("event_schema_version", "BIGINT"),
    ("rules_version", "VARCHAR"),
    ("actor_id", "BIGINT"),
    ("actor_kind", "VARCHAR"),
    ("policy_id", "VARCHAR"),
    ("policy_version", "BIGINT"),
    ("causation_id_actor_id", "BIGINT"),
    ("causation_id_tick", "BIGINT"),
    ("causation_id_number", "BIGINT"),
    ("visibility", "VARCHAR"),
]
CHARGES = {
    "character_created": [
        ("payload_actor_id", "BIGINT"),
        ("payload_actor_kind", "VARCHAR"),
        ("ship_id", "BIGINT"),
    ],
    "order_refused": [
        ("order_id_actor_id", "BIGINT"),
        ("order_id_tick", "BIGINT"),
        ("order_id_number", "BIGINT"),
        ("refusal", "VARCHAR"),
    ],
    "departed": [("ship_id", "BIGINT"), ("system_id", "BIGINT")],
    "arrived": [("ship_id", "BIGINT"), ("system_id", "BIGINT")],
    "mining_started": [("ship_id", "BIGINT"), ("ore_id", "BIGINT"), ("rate", "BIGINT")],
    "mining_ended": [("ship_id", "BIGINT"), ("quantity", "BIGINT")],
    "trade": [
        ("station_id", "BIGINT"),
        ("item_id", "BIGINT"),
        ("quantity", "BIGINT"),
        ("price", "BIGINT"),
        ("buyer_kind", "VARCHAR"),
        ("seller_kind", "VARCHAR"),
    ],
    "order_filled": [
        ("ship_id", "BIGINT"),
        ("open_order_id", "BIGINT"),
        ("station_id", "BIGINT"),
        ("item_id", "BIGINT"),
        ("side", "VARCHAR"),
        ("quantity", "BIGINT"),
        ("payment", "BIGINT"),
        ("tax", "BIGINT"),
        ("counterparty", "VARCHAR"),
    ],
    "order_placed": [
        ("open_order_id", "BIGINT"),
        ("station_id", "BIGINT"),
        ("item_id", "BIGINT"),
        ("side", "VARCHAR"),
        ("quantity", "BIGINT"),
        ("limit_price", "BIGINT"),
        ("expiry_tick", "BIGINT"),
        ("fee", "BIGINT"),
    ],
    "order_cancelled": [
        ("open_order_id", "BIGINT"),
        ("returned_quantity", "BIGINT"),
        ("returned_money", "BIGINT"),
    ],
    "order_expired": [
        ("open_order_id", "BIGINT"),
        ("returned_quantity", "BIGINT"),
        ("returned_money", "BIGINT"),
    ],
    "transferred": [
        ("ship_id", "BIGINT"),
        ("station_id", "BIGINT"),
        ("item_id", "BIGINT"),
        ("quantity", "BIGINT"),
        ("direction", "VARCHAR"),
    ],
    "docked": [("ship_id", "BIGINT"), ("system_id", "BIGINT"), ("station_id", "BIGINT")],
    "undocked": [("ship_id", "BIGINT"), ("system_id", "BIGINT"), ("station_id", "BIGINT")],
    "station_consumed": [
        ("station_id", "BIGINT"),
        ("item_id", "BIGINT"),
        ("quantity", "BIGINT"),
    ],
    "deposit_regenerated": [("deposit_id", "BIGINT"), ("stock", "BIGINT")],
    "ledger_entry_recorded": [
        ("entry_debit_account_id", "BIGINT"),
        ("entry_credit_account_id", "BIGINT"),
        ("entry_amount", "BIGINT"),
        ("entry_reason", "VARCHAR"),
        ("entry_cause_actor_id", "BIGINT"),
        ("entry_cause_tick", "BIGINT"),
        ("entry_cause_number", "BIGINT"),
    ],
}


def test_event_columns_une_table_par_type_dans_l_ordre_de_payload() -> None:
    tables = events.construire_tables()
    assert [t.name for t in tables] == list(CHARGES)
    assert [t.payload for t in tables] == list(events.Payload.__args__)
    assert events.event_columns() == tables
    assert events.event_columns() is events.event_columns()


def test_event_columns_colonnes_et_types() -> None:
    for table in events.construire_tables():
        attendu = ENVELOPPE + CHARGES[table.name]
        assert [(c.name, c.duckdb_type) for c in table.columns] == attendu, table.name


def test_event_columns_noms_uniques_dans_chaque_table() -> None:
    for table in events.construire_tables():
        noms = [c.name for c in table.columns]
        assert len(noms) == len(set(noms)), table.name


def test_event_columns_chemins_et_champs_facultatifs() -> None:
    par_nom = {t.name: t for t in events.construire_tables()}
    cree = {c.name: c.path for c in par_nom["character_created"].columns}
    assert cree["payload_actor_id"] == ("payload", "actor_id")
    assert cree["actor_id"] == ("actor_id",)
    assert cree["causation_id_number"] == ("causation_id", "number")
    registre = {c.name: c.path for c in par_nom["ledger_entry_recorded"].columns}
    assert registre["entry_cause_tick"] == ("payload", "entry", "cause", "tick")
    assert par_nom["ledger_entry_recorded"].optional == (
        ("causation_id",),
        ("payload", "entry", "cause"),
    )
    assert par_nom["order_refused"].optional == (("causation_id",),)


def test_event_row_et_event_from_row_aller_retour_exact() -> None:
    vus = set()
    for evenement in evenements_varies():
        table = events.event_table(evenement)
        ligne = events.event_row(evenement)
        assert len(ligne) == len(table.columns)
        assert all(v is None or type(v) in (int, str) for v in ligne)
        assert events.event_from_row(table, ligne) == evenement
        vus.add(table.name)
    assert vus == set(CHARGES)


def test_event_row_valeurs_a_plat_et_champs_absents_vides() -> None:
    varies = evenements_varies()
    rang = next(
        i for i, e in enumerate(varies) if isinstance(e.payload, events.LedgerEntryRecorded)
    )
    avec, sans = varies[rang : rang + 2]
    assert isinstance(avec.payload, events.LedgerEntryRecorded)
    table = events.event_table(avec)
    noms = [c.name for c in table.columns]
    ligne = dict(zip(noms, events.event_row(avec), strict=True))
    assert ligne["actor_kind"] == "npc"
    assert ligne["visibility"] == "private"
    assert ligne["entry_reason"] == "item_sale"
    assert (ligne["entry_cause_actor_id"], ligne["entry_cause_tick"]) == (7, 6)
    assert ligne["causation_id_number"] == 3
    vide = dict(zip(noms, events.event_row(sans), strict=True))
    assert [vide[n] for n in ("actor_id", "actor_kind", "policy_id", "policy_version")] == [
        None
    ] * 4
    assert [vide[n] for n in noms if n.startswith("causation_id_")] == [None] * 3
    derniere = varies[rang + 2]
    assert isinstance(derniere.payload, events.LedgerEntryRecorded)
    sans_cause = dict(zip(noms, events.event_row(derniere), strict=True))
    assert [sans_cause[n] for n in noms if n.startswith("entry_cause_")] == [None] * 3
    relu = events.event_from_row(table, events.event_row(derniere)).payload
    assert isinstance(relu, events.LedgerEntryRecorded)
    assert relu.entry.cause is None


def test_event_from_row_refuse_une_ligne_de_mauvaise_longueur() -> None:
    table = events.event_columns()[2]
    ligne = events.event_row(evenements_varies()[4])
    with pytest.raises(ValueError, match="departed : 18 valeurs pour 14 colonnes"):
        events.event_from_row(table, (*ligne, *ligne[:4]))


def test_event_from_row_valide_les_valeurs() -> None:
    evenement = evenements_varies()[0]
    table = events.event_table(evenement)
    ligne = list(events.event_row(evenement))
    ligne[0] = "pas un entier"
    with pytest.raises(msgspec.ValidationError):
        events.event_from_row(table, ligne)


def test_event_table_refuse_une_charge_sans_table() -> None:
    class Inconnue(msgspec.Struct, frozen=True, tag="inconnue"):
        x: int

    faux = msgspec.structs.replace(evenements_varies()[0], payload=Inconnue(x=1))
    with pytest.raises(TypeError, match="charge utile sans table : Inconnue"):
        events.event_table(faux)


def test_deplier_refuse_les_types_sans_colonne() -> None:
    colonnes: list[events.EventColumn] = []
    with pytest.raises(TypeError, match="champ x : seule l'union avec None"):
        events._deplier(msgspec.inspect.type_info(int | str), ("x",), "x", colonnes, [])
    with pytest.raises(TypeError, match="champ x : seule l'union avec None"):
        events._deplier(msgspec.inspect.type_info(int | str | None), ("x",), "x", colonnes, [])
    with pytest.raises(TypeError, match="champ y : type sans colonne DuckDB"):
        events._deplier(msgspec.inspect.type_info(float), ("y",), "y", colonnes, [])
    assert colonnes == []


def test_deplier_un_scalaire_facultatif_n_est_pas_un_groupe() -> None:
    colonnes: list[events.EventColumn] = []
    facultatifs: list[tuple[str, ...]] = []
    events._deplier(msgspec.inspect.type_info(int | None), ("z",), "z", colonnes, facultatifs)
    assert colonnes == [events.EventColumn(name="z", duckdb_type="BIGINT", path=("z",))]
    assert facultatifs == []
