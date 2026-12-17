"""Les refus restants et les écritures de chaque cas du registre, sur le marché à files
(docs/designs/niveau-2-j1-commerce.md, « Interfaces (amendement 1) » : moment des contrôles et
registre ; plan détaillé, point 8 sexies). Réglages de test : prix fixes, ore_a à 10 dans la
station 1 (1000 centièmes), taxe de 10 %. Compte 3 : portefeuille de l'acteur 1 ; compte 4 :
celui de l'acteur 2 ; compte 2 : destruction."""

import msgspec
import pytest

from fourx.core.state import State
from fourx.schema.actors import ActorKind
from fourx.schema.events import OrderCancelled
from fourx.schema.ledger import Reason
from fourx.schema.orders import (
    CancelOrder,
    Command,
    CreateCharacter,
    Direction,
    Dock,
    OrderCategory,
    PlaceOrder,
    Side,
    Source,
    Transfer,
    Undock,
)
from fourx.schema.results import RefusalCode
from tests.aide_monde import (
    REGLAGES,
    achat,
    avancer,
    avec_argent,
    monde,
    ordre,
    station,
    vaisseau,
    vente,
)
from tests.core.aide_marche import de_type, ecritures, en_file, refus


def deux_acteurs(cargo_2: tuple[int, int] = (0, 0), solde_1: int = 1000) -> State:
    """Les vaisseaux 1 et 2, amarrés à la station 1, sans stock."""
    return avec_argent(
        monde((vaisseau(1, 1, 1, docked=1), vaisseau(2, 2, 1, cargo=cargo_2, docked=1))),
        {1: solde_1},
    )


def test_trop_d_ordres_seulement_si_une_part_entre_en_file() -> None:
    """Un ordre en file au plus : un achat qui attendrait est refusé, un achat entièrement
    exécuté passe."""
    un_seul = msgspec.structs.replace(REGLAGES, max_open_orders=1)
    etat = avec_argent(monde((vaisseau(1, 1, 1, docked=1),), reglages=un_seul), {1: 1000})
    etat = msgspec.structs.replace(
        etat,
        stations=(station(1, 1, (10, 0)),),
        open_orders=(en_file(1, 1, Side.SELL, 5000, 1),),
    )
    apres, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 11, 1000)),), reglages=un_seul)
    assert refus(apres, 1) is RefusalCode.TOO_MANY_ORDERS
    apres, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 10, 1000)),), reglages=un_seul)
    assert refus(apres, 1) is None


def test_vendre_plus_que_le_hangar_est_refuse() -> None:
    etat = monde((vaisseau(1, 1, 1, cargo=(50, 0), docked=1),))
    depuis_le_hangar = PlaceOrder(
        ship_id=1,
        side=Side.SELL,
        item_id=1,
        quantity=1,
        limit_price=1,
        duration_ticks=100,
        source=Source.HANGAR,
    )
    apres, _ = avancer(etat, (ordre(etat, 1, 1, depuis_le_hangar),))
    assert refus(apres, 1) is RefusalCode.QUANTITY_EXCEEDS_HANGAR


@pytest.mark.parametrize(
    ("ordre_id", "amarre", "code"),
    [
        (99, 1, RefusalCode.UNKNOWN_ORDER),
        (2, 1, RefusalCode.NOT_ORDER_OWNER),
        (1, None, RefusalCode.NOT_AT_STATION),
    ],
)
def test_refus_d_une_annulation(ordre_id: int, amarre: int | None, code: RefusalCode) -> None:
    etat = monde((vaisseau(1, 1, 1, docked=amarre), vaisseau(2, 2, 1, docked=1)))
    etat = msgspec.structs.replace(
        etat,
        open_orders=(en_file(1, 1, Side.SELL, 5000, 3), en_file(2, 2, Side.SELL, 5000, 3)),
    )
    commande = CancelOrder(ship_id=1, open_order_id=ordre_id)
    apres, _ = avancer(etat, (ordre(etat, 1, 1, commande),))
    assert refus(apres, 1) is code
    assert apres.open_orders == etat.open_orders


@pytest.mark.parametrize(
    ("amarre", "commande"),
    [
        (None, Dock(ship_id=1, station_id=1)),
        (1, Undock(ship_id=1)),
        (1, CancelOrder(ship_id=1, open_order_id=1)),
        (1, Transfer(ship_id=1, item_id=1, quantity=1, direction=Direction.UNLOAD)),
    ],
)
def test_sans_budget_les_ordres_de_quai_sont_refuses(amarre: int | None, commande: Command) -> None:
    etat = monde((vaisseau(1, 1, 1, cargo=(5, 0), docked=amarre),), budgets={1: 0})
    etat = msgspec.structs.replace(etat, open_orders=(en_file(1, 1, Side.SELL, 5000, 3),))
    apres, _ = avancer(etat, (ordre(etat, 1, 1, commande),))
    assert refus(apres, 1) is RefusalCode.NO_ACTION_LEFT


def test_un_achat_en_file_execute_par_la_station() -> None:
    """Tick 1 : l'acteur 1 achète 10 à 10, son ordre attend (séquestre de 100). Tick 2 :
    l'acteur 2 vend 20 ; à prix égal, l'échelle de la station passe d'abord : il vend à la
    station. Au règlement, la station présente son échelle et sert l'achat en file."""
    etat = deux_acteurs(cargo_2=(20, 0))
    etat, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 10, 1000)),))
    sequestre = etat.ledger.accounts[-1].id
    etat, evenements = avancer(etat, (ordre(etat, 2, 1, vente(2, 1, 20, prix=1000)),))
    assert ecritures(evenements) == [
        (Reason.ITEM_SALE, 1, 4, 200),
        (Reason.SALE_TAX, 4, 2, 20),
        (Reason.ESCROW_RELEASE, sequestre, 3, 100),
        (Reason.ITEM_PURCHASE, 3, 2, 100),
    ]
    assert etat.open_orders == ()
    assert etat.stations[0].stocks == (10, 0)
    assert [(h.actor_id, h.quantities) for h in etat.hangars] == [(1, (10, 0))]


def test_un_achat_entrant_contre_une_vente_en_file() -> None:
    """L'acteur 2 vend 10 à 11, au-dessus de l'offre d'achat de la station : la vente attend.
    L'acteur 1 achète à 12 : il paie le prix de la vente en file, 110, et le vendeur paie la
    taxe de 11."""
    etat = deux_acteurs(cargo_2=(10, 0))
    etat, _ = avancer(etat, (ordre(etat, 2, 1, vente(2, 1, 10, prix=1100)),))
    assert [o.remaining for o in etat.open_orders] == [10]
    etat, evenements = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 10, 1200)),))
    assert ecritures(evenements) == [
        (Reason.TRADE_PAYMENT, 3, 4, 110),
        (Reason.SALE_TAX, 4, 2, 11),
    ]
    assert etat.open_orders == ()
    assert [(h.actor_id, h.quantities) for h in etat.hangars] == [(1, (10, 0))]


def test_le_sequestre_suit_la_quantite_restante() -> None:
    """L'achat de 10 à 11 attend (séquestre de 110). L'acteur 2 vend 4 : servi au prix de
    l'achat, 44, que le séquestre libère ; il en reste 66 pour 6 unités."""
    etat = deux_acteurs(cargo_2=(4, 0))
    etat, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 10, 1100)),))
    sequestre = etat.ledger.accounts[-1].id
    etat, evenements = avancer(etat, (ordre(etat, 2, 1, vente(2, 1, 4, prix=1000)),))
    assert ecritures(evenements) == [
        (Reason.ESCROW_RELEASE, sequestre, 3, 44),
        (Reason.TRADE_PAYMENT, 3, 4, 44),
        (Reason.SALE_TAX, 4, 2, 5),
    ]
    (reste,) = etat.open_orders
    assert (reste.remaining, reste.escrow) == (6, 66)
    assert etat.ledger.accounts[-1].balance == 66


def test_annuler_un_achat_rend_son_sequestre() -> None:
    etat = deux_acteurs()
    etat, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 10, 1000)),))
    sequestre = etat.ledger.accounts[-1].id
    (en_attente,) = etat.open_orders
    annulation = CancelOrder(ship_id=1, open_order_id=en_attente.id)
    etat, evenements = avancer(etat, (ordre(etat, 1, 2, annulation),))
    assert refus(etat, 2) is None
    assert ecritures(evenements) == [(Reason.ESCROW_RELEASE, sequestre, 3, 100)]
    assert de_type(evenements, OrderCancelled) == [
        OrderCancelled(open_order_id=en_attente.id, returned_quantity=0, returned_money=100)
    ]
    assert etat.open_orders == () and etat.hangars == ()


def test_un_pnj_cree_recoit_sa_dotation() -> None:
    dotation = msgspec.structs.replace(REGLAGES, npc_start_money=500)
    etat = monde(reglages=dotation)
    for kind, attendu in (
        (ActorKind.NPC, [(Reason.STARTING_GRANT, 1, 3, 500)]),
        (ActorKind.HUMAN, []),
    ):
        creation = ordre(
            etat, 1, 1, CreateCharacter(actor_kind=kind), sender=None, category=OrderCategory.ADMIN
        )
        apres, evenements = avancer(etat, (creation,), reglages=dotation)
        assert ecritures(evenements) == attendu
