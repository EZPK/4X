"""Aide aux tests des segments : des événements de chaque type, construits à la main, avec et
sans leurs champs facultatifs (docs/designs/niveau-2-m2-observabilite.md, Technical Plan,
point 2 ; plan détaillé, point 7)."""

from fourx.schema.actors import ActorKind
from fourx.schema.events import (
    EVENT_SCHEMA_VERSION,
    Arrived,
    CharacterCreated,
    Departed,
    DepositRegenerated,
    Event,
    LedgerEntryRecorded,
    MiningEnded,
    MiningStarted,
    OrderRefused,
    Payload,
    Purchase,
    Sale,
    StationConsumed,
)
from fourx.schema.ids import OrderId
from fourx.schema.ledger import LedgerEntry, Reason
from fourx.schema.results import RefusalCode
from fourx.schema.visibility import Visibility

REGLES = "rules-1+test"


def evenement(
    tick: int,
    seq: int,
    payload: Payload,
    *,
    acteur: bool = True,
    cause: bool = True,
    regles: str = REGLES,
) -> Event:
    """Un événement ; sans acteur, les quatre champs de l'acteur sont absents ; sans cause,
    `causation_id` est absent."""
    return Event(
        tick=tick,
        seq=seq,
        event_schema_version=EVENT_SCHEMA_VERSION,
        rules_version=regles,
        actor_id=7 if acteur else None,
        actor_kind=ActorKind.NPC if acteur else None,
        policy_id="scripted_miner" if acteur else None,
        policy_version=2 if acteur else None,
        causation_id=OrderId(actor_id=7, tick=tick, number=3) if cause else None,
        visibility=Visibility.PRIVATE,
        payload=payload,
    )


def charges() -> list[Payload]:
    """Une charge utile de chaque type, et une seconde écriture du registre sans cause."""
    return [
        CharacterCreated(actor_id=9, actor_kind=ActorKind.HUMAN, ship_id=4),
        OrderRefused(
            order_id=OrderId(actor_id=7, tick=2, number=5), refusal=RefusalCode.ALREADY_THERE
        ),
        Departed(ship_id=4, system_id=2),
        Arrived(ship_id=4, system_id=3),
        MiningStarted(ship_id=4, ore_id=1, rate=10),
        MiningEnded(ship_id=4, quantity=100),
        Sale(ship_id=4, station_id=1, item_id=2, quantity=100, payment=1500, tax=150),
        Purchase(ship_id=4, station_id=1, item_id=2, quantity=10, payment=150),
        StationConsumed(station_id=1, item_id=2, quantity=3),
        DepositRegenerated(deposit_id=2, stock=20000),
        LedgerEntryRecorded(
            entry=LedgerEntry(
                debit_account_id=1,
                credit_account_id=3,
                amount=1500,
                reason=Reason.ITEM_SALE,
                cause=OrderId(actor_id=7, tick=6, number=1),
            )
        ),
        LedgerEntryRecorded(
            entry=LedgerEntry(
                debit_account_id=3,
                credit_account_id=2,
                amount=150,
                reason=Reason.SALE_TAX,
                cause=None,
            )
        ),
    ]


def evenements_varies(regles: str = REGLES) -> list[Event]:
    """Chaque charge utile deux fois : avec acteur et cause, puis sans ; triés par (tick, seq),
    avec plusieurs événements par tick ; des valeurs extrêmes d'entiers sur 64 bits."""
    sortie: list[Event] = []
    for rang, charge in enumerate(charges()):
        sortie.append(evenement(rang + 1, 0, charge, regles=regles))
        sortie.append(evenement(rang + 1, 1, charge, acteur=False, cause=False, regles=regles))
    sortie.append(
        evenement(
            2**62,
            2**63 - 1,
            MiningEnded(ship_id=2**63 - 1, quantity=-(2**63)),
            regles=regles,
        )
    )
    return sortie
