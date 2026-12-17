"""Le rapprochement des ordres (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 3,
amendement 1 ; plan détaillé, point 8 sexies). Réglages de test : prix fixes, ore_a à 10 dans
la station 1, soit 1000 centièmes ; échelle de 5 offres de 1000 unités ; taxe de 10 %."""

import msgspec

from fourx.core.market.ladder import ladder
from fourx.core.market.matching import Fill, Incoming, match
from fourx.core.state import State
from fourx.schema.events import OrderFilled, Trade
from fourx.schema.ledger import Reason
from fourx.schema.market import Holder
from fourx.schema.orders import Side
from tests.aide_monde import (
    PRIX_VARIABLES,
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
from tests.core.aide_marche import de_type, ecritures, en_file


def marche(stock: int, *ordres_en_file: object) -> State:
    etat = monde()
    return msgspec.structs.replace(
        etat, stations=(station(1, 1, (stock, 0)),), open_orders=tuple(ordres_en_file)
    )


def arrive(side: Side, quantite: int, limite: int, acteur: int = 9) -> Incoming:
    return Incoming(
        actor_id=acteur,
        ship_id=acteur,
        station_id=1,
        item_id=1,
        side=side,
        quantity=quantite,
        limit_price=limite,
    )


def test_un_achat_prend_l_echelle_jusqu_a_sa_limite() -> None:
    """1500 unités en stock : une offre de 1000, puis une de 500 ; le reste attend."""
    executions, reste = match(marche(1500), arrive(Side.BUY, 2000, 1000), REGLAGES)
    assert executions == (Fill(None, 1000, 1000), Fill(None, 500, 1000))
    assert reste == 500
    assert match(marche(1500), arrive(Side.BUY, 2000, 999), REGLAGES) == ((), 2000)


def test_priorite_prix_puis_station_puis_arrivee_puis_rang_puis_identifiant() -> None:
    file = (
        en_file(1, 2, Side.SELL, 1000, 10, arrivee=2),
        en_file(2, 3, Side.SELL, 900, 10, arrivee=5),
        en_file(3, 4, Side.SELL, 1000, 10, arrivee=1, rang=1),
        en_file(4, 5, Side.SELL, 1000, 10, arrivee=1, rang=0),
        en_file(5, 6, Side.SELL, 1000, 10, arrivee=1, rang=0),
    )
    executions, reste = match(marche(100, *file), arrive(Side.BUY, 1000, 1000), REGLAGES)
    assert [(f.open_order_id, f.quantity, f.price) for f in executions] == [
        (2, 10, 900),  # le meilleur prix
        (None, 100, 1000),  # à prix égal, l'échelle de la station
        (4, 10, 1000),  # puis l'arrivée la plus ancienne, le rang, l'identifiant
        (5, 10, 1000),
        (3, 10, 1000),
        (1, 10, 1000),
    ]
    assert reste == 1000 - 150


def test_un_ordre_ne_rencontre_pas_ceux_de_son_acteur() -> None:
    etat = marche(0, en_file(1, 9, Side.SELL, 500, 10), en_file(2, 2, Side.SELL, 800, 10))
    executions, reste = match(etat, arrive(Side.BUY, 30, 1000, acteur=9), REGLAGES)
    assert executions == (Fill(2, 10, 800),) and reste == 20


def test_une_vente_rencontre_les_achats_au_prix_au_moins_egal() -> None:
    etat = marche(0, en_file(1, 2, Side.BUY, 1200, 5), en_file(2, 3, Side.BUY, 1000, 5))
    executions, reste = match(etat, arrive(Side.SELL, 20, 1100), REGLAGES)
    assert executions == (Fill(1, 5, 1200),) and reste == 15


def test_la_station_presente_son_echelle_aux_ordres_qu_elle_atteint() -> None:
    """Au règlement, la station vend à 1000 : l'achat à 1200 est servi à son prix, celui à 900
    ne l'atteint pas."""
    etat = marche(5000, en_file(1, 2, Side.BUY, 1200, 300), en_file(2, 3, Side.BUY, 900, 300))
    station_vend = Incoming(
        actor_id=None,
        ship_id=None,
        station_id=1,
        item_id=1,
        side=Side.SELL,
        quantity=5000,
        limit_price=0,
    )
    assert match(etat, station_vend, REGLAGES) == ((Fill(1, 300, 1200),), 4700)


def test_rapprochement_de_la_station_apres_sa_consommation() -> None:
    """Prix selon le stock : la consommation du tick 200 fait monter l'offre d'achat de la
    station jusqu'au prix limite d'une vente déjà en file, servie au règlement."""
    reglages = msgspec.structs.replace(REGLAGES, **PRIX_VARIABLES)
    avant = station(1, 1, (12_000, 0), reglages)
    meilleure_avant = ladder(avant, 1, reglages)[0][0].price
    etat = monde((vaisseau(2, 2, 1),), reglages=reglages)
    etat = msgspec.structs.replace(etat, tick=199, stations=(avant,))
    apres_conso, _ = avancer(etat, reglages=reglages)
    meilleure_apres = ladder(apres_conso.stations[0], 1, reglages)[0][0].price
    assert meilleure_apres > meilleure_avant
    file = en_file(1, 2, Side.SELL, meilleure_apres, 10, arrivee=1)
    etat = msgspec.structs.replace(etat, open_orders=(file,))
    apres, evenements = avancer(etat, reglages=reglages)
    assert apres.open_orders == ()
    (rempli,) = de_type(evenements, OrderFilled)
    assert (rempli.open_order_id, rempli.quantity, rempli.side) == (1, 10, Side.SELL)
    assert rempli.payment == 10 * meilleure_apres // 100
    assert [e[0] for e in ecritures(evenements)] == [Reason.ITEM_SALE, Reason.SALE_TAX]


def test_echange_entre_deux_acteurs_et_ses_ecritures() -> None:
    """Station sans stock. Tick 1 : l'acteur 1 achète 10 à 11, au-dessus de l'offre d'achat de la
    station (10), et son ordre attend (séquestre de 110). Tick 2 : l'acteur 2 vend 10 à 10 ; il
    rencontre d'abord le meilleur prix, l'achat à 11 : le séquestre revient, puis paie le
    vendeur, qui paie la taxe de 11."""
    etat = avec_argent(
        monde((vaisseau(1, 1, 1, docked=1), vaisseau(2, 2, 1, cargo=(10, 0), docked=1))),
        {1: 500},
    )
    etat, evenements = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 10, 1100)),))
    sequestre = etat.ledger.accounts[-1]
    assert ecritures(evenements) == [(Reason.ORDER_ESCROW, 3, sequestre.id, 110)]
    etat, evenements = avancer(etat, (ordre(etat, 2, 1, vente(2, 1, 10, prix=1000)),))
    assert ecritures(evenements) == [
        (Reason.ESCROW_RELEASE, sequestre.id, 3, 110),
        (Reason.TRADE_PAYMENT, 3, 4, 110),
        (Reason.SALE_TAX, 4, 2, 11),
    ]
    assert de_type(evenements, Trade) == [
        Trade(
            station_id=1,
            item_id=1,
            quantity=10,
            price=1100,
            buyer_kind=Holder.HUMAN,
            seller_kind=Holder.HUMAN,
        )
    ]
    assert [(h.actor_id, h.quantities) for h in etat.hangars] == [(1, (10, 0))]
    assert etat.open_orders == () and etat.ships[1].cargo == (0, 0)
