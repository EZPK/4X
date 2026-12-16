"""Aide aux tests du marché à files (docs/designs/niveau-2-j1-commerce.md, amendement 1)."""

from fourx.core.state import OpenOrder, State
from fourx.schema.actors import ActorKind
from fourx.schema.events import Event, LedgerEntryRecorded
from fourx.schema.ledger import Reason
from fourx.schema.market import escrow_amount
from fourx.schema.orders import Side
from fourx.schema.results import RefusalCode


def refus(state: State, numero: int, acteur: int = 1) -> RefusalCode | None:
    """Le code de refus du seul résultat de cet ordre, ou None s'il est accepté."""
    resultats = [
        r
        for r in state.last_tick.results
        if (r.order_id.number, r.order_id.actor_id) == (numero, acteur)
    ]
    assert len(resultats) == 1
    return resultats[0].refusal


def ecritures(evenements: list[Event]) -> list[tuple[Reason, int, int, int]]:
    """Les écritures des événements : (motif, débit, crédit, montant), dans l'ordre."""
    return [
        (
            e.payload.entry.reason,
            e.payload.entry.debit_account_id,
            e.payload.entry.credit_account_id,
            e.payload.entry.amount,
        )
        for e in evenements
        if isinstance(e.payload, LedgerEntryRecorded)
    ]


def de_type[T](evenements: list[Event], classe: type[T]) -> list[T]:
    """Les charges des événements de cette classe, dans l'ordre."""
    return [e.payload for e in evenements if isinstance(e.payload, classe)]


def en_file(
    ident: int,
    acteur: int,
    side: Side,
    prix: int,
    reste: int,
    arrivee: int = 1,
    rang: int = 0,
    item_id: int = 1,
) -> OpenOrder:
    """Un ordre en file dans la station 1, du vaisseau de même identifiant que l'acteur."""
    return OpenOrder(
        id=ident,
        actor_kind=ActorKind.HUMAN,
        station_id=1,
        item_id=item_id,
        side=side,
        limit_price=prix,
        remaining=reste,
        arrival_tick=arrivee,
        rank=rang,
        actor_id=acteur,
        ship_id=acteur,
        expiry_tick=1000,
        escrow=escrow_amount(reste, prix) if side is Side.BUY else 0,
    )
