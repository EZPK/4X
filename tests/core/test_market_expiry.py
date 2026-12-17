"""L'expiration des ordres en file (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 3,
amendement 1) : un ordre de 100 ticks arrivé au tick 1 expire au règlement du tick 101."""

import msgspec

from fourx.core.market.expiry import expired
from fourx.schema.events import OrderExpired
from fourx.schema.ledger import Reason
from fourx.schema.orders import Side
from tests.aide_monde import REGLAGES, achat, avancer, avec_argent, monde, ordre, vaisseau, vente
from tests.core.aide_marche import de_type, ecritures, en_file


def test_expired_rend_les_ordres_du_tick_par_identifiant() -> None:
    a, b, c = (en_file(i, 2, Side.SELL, 1000, 5) for i in (1, 2, 3))
    file = (
        msgspec.structs.replace(a, expiry_tick=7),
        msgspec.structs.replace(b, expiry_tick=8),
        msgspec.structs.replace(c, expiry_tick=7),
    )
    etat = msgspec.structs.replace(monde(), open_orders=file)
    assert [o.id for o in expired(etat, 7)] == [1, 3]
    assert expired(etat, 9) == ()


def test_une_vente_expiree_rend_ses_objets_au_hangar() -> None:
    """Vente à 20 alors que la station achète à 10 : rien ne s'exécute, l'ordre attend."""
    etat = monde((vaisseau(1, 1, 1, cargo=(10, 0), docked=1),))
    etat, _ = avancer(etat, (ordre(etat, 1, 1, vente(1, 1, 10, prix=2000)),))
    (file,) = etat.open_orders
    assert (file.arrival_tick, file.expiry_tick) == (1, 101)
    etat, evenements = avancer(etat, n=99)
    assert etat.tick == 100 and etat.open_orders == (file,)
    etat, evenements = avancer(etat)
    assert etat.open_orders == ()
    assert de_type(evenements, OrderExpired) == [
        OrderExpired(open_order_id=file.id, returned_quantity=10, returned_money=0)
    ]
    assert [(h.actor_id, h.station_id, h.quantities) for h in etat.hangars] == [(1, 1, (10, 0))]


def test_un_achat_expire_rend_son_sequestre() -> None:
    """Station sans stock : l'achat de 10 à 10 attend, avec un séquestre de 100."""
    etat = avec_argent(monde((vaisseau(1, 1, 1, docked=1),)), {1: 500})
    etat, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 10, 1000)),))
    sequestre = etat.ledger.accounts[-1].id
    etat, evenements = avancer(etat, n=100)
    assert etat.open_orders == ()
    assert ecritures(evenements) == [(Reason.ESCROW_RELEASE, sequestre, 3, 100)]
    (expire,) = de_type(evenements, OrderExpired)
    assert (expire.returned_quantity, expire.returned_money) == (0, 100)
    assert [c.balance for c in etat.ledger.accounts if c.owner_id == 1] == [500, 0]
    assert REGLAGES.order_durations[0] == 100
