"""Les contrôles refaits au passage, l'enveloppe des événements du marché, les rangs des ordres
en file et les totaux des exécutions (docs/designs/niveau-2-j1-commerce.md, « Interfaces
(amendement 1) » : moment des contrôles, registre et événements ; plan détaillé, point 8 sexies).
Réglages de test : prix fixes, ore_a à 10 dans la station 1 (1000 centièmes), taxe de 10 %.
Compte 2 : destruction ; comptes 3, 4, 5 : portefeuilles des acteurs 1, 2, 3."""

import msgspec

from fourx.core.state import Hangar, OpenOrder, State
from fourx.schema.actors import ActorKind
from fourx.schema.events import (
    Docked,
    Event,
    LedgerEntryRecorded,
    OrderCancelled,
    OrderExpired,
    OrderFilled,
    OrderPlaced,
    Transferred,
    Undocked,
)
from fourx.schema.ids import OrderId
from fourx.schema.ledger import Reason
from fourx.schema.market import Holder
from fourx.schema.orders import (
    CancelOrder,
    CreateCharacter,
    Direction,
    Dock,
    PlaceOrder,
    Side,
    Source,
    SubmittedOrder,
    Transfer,
    Undock,
    identite,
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

AVEC_FRAIS = msgspec.structs.replace(REGLAGES, order_fee_bp=100)


def enveloppe(evenements: list[Event], classe: type) -> list[tuple[int | None, OrderId | None]]:
    """(acteur, ordre cause) de chaque événement de cette classe, dans l'ordre."""
    return [(e.actor_id, e.causation_id) for e in evenements if isinstance(e.payload, classe)]


def ecritures_detaillees(
    evenements: list[Event],
) -> list[tuple[Reason, int, OrderId | None, int | None, OrderId | None]]:
    """Chaque écriture : (motif, montant, ordre cause de l'écriture, acteur et ordre cause de
    l'enveloppe)."""
    return [
        (
            e.payload.entry.reason,
            e.payload.entry.amount,
            e.payload.entry.cause,
            e.actor_id,
            e.causation_id,
        )
        for e in evenements
        if isinstance(e.payload, LedgerEntryRecorded)
    ]


def depuis_le_hangar(ship_id: int, quantite: int, prix: int) -> PlaceOrder:
    return PlaceOrder(
        ship_id=ship_id,
        side=Side.SELL,
        item_id=1,
        quantity=quantite,
        limit_price=prix,
        duration_ticks=100,
        source=Source.HANGAR,
    )


def un_acteur_deux_vaisseaux(solde: int = 0, hangar: tuple[int, int] | None = None) -> State:
    """Les vaisseaux 1 et 2 de l'acteur 1, amarrés à la station 1, sans stock."""
    etat = avec_argent(
        monde((vaisseau(1, 1, 1, docked=1), vaisseau(2, 1, 1, docked=1))), {1: solde}
    )
    if hangar is None:
        return etat
    return msgspec.structs.replace(
        etat, hangars=(Hangar(actor_id=1, station_id=1, quantities=hangar),)
    )


def trois_acteurs(cargo_3: tuple[int, int] = (0, 0)) -> State:
    """Les vaisseaux 1, 2 et 3 des acteurs 1, 2 et 3, amarrés à la station 1, sans stock ; les
    acteurs 1 et 2 ont 1000."""
    return avec_argent(
        monde(
            (
                vaisseau(1, 1, 1, docked=1),
                vaisseau(2, 2, 1, docked=1),
                vaisseau(3, 3, 1, cargo=cargo_3, docked=1),
            )
        ),
        {1: 1000, 2: 1000},
    )


# --- Enveloppes


def test_enveloppes_d_un_achat_mis_en_file() -> None:
    """Achat de 10 à 10 qui attend : frais de ⌈10 × 1000 × 100 ÷ 1 000 000⌉ = 1, séquestre de
    100 ; chaque écriture et l'ordre placé portent l'acteur et l'ordre cause."""
    etat = avec_argent(monde((vaisseau(1, 1, 1, docked=1),), reglages=AVEC_FRAIS), {1: 1000})
    soumis = ordre(etat, 1, 1, achat(1, 1, 10, 1000))
    apres, evenements = avancer(etat, (soumis,), reglages=AVEC_FRAIS)
    cause = identite(soumis)
    assert ecritures_detaillees(evenements) == [
        (Reason.ORDER_FEE, 1, cause, 1, cause),
        (Reason.ORDER_ESCROW, 100, cause, 1, cause),
    ]
    assert enveloppe(evenements, OrderPlaced) == [(1, cause)]
    assert de_type(evenements, OrderPlaced)[0].fee == 1


def test_une_vente_en_file_n_ouvre_pas_de_sequestre() -> None:
    etat = monde((vaisseau(1, 1, 1, cargo=(10, 0), docked=1),))
    apres, evenements = avancer(etat, (ordre(etat, 1, 1, vente(1, 1, 10, prix=1100)),))
    assert [o.escrow for o in apres.open_orders] == [0]
    assert apres.ledger.accounts == etat.ledger.accounts
    assert ecritures(evenements) == []


def test_un_sequestre_d_une_unite() -> None:
    """Achat d'une unité à 0,01 : séquestre de 1, rendu à l'annulation."""
    etat = avec_argent(monde((vaisseau(1, 1, 1, docked=1),)), {1: 1000})
    etat, evenements = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 1, 1)),))
    assert ecritures(evenements)[-1][::3] == (Reason.ORDER_ESCROW, 1)
    (en_attente,) = etat.open_orders
    annulation = ordre(etat, 1, 2, CancelOrder(ship_id=1, open_order_id=en_attente.id))
    etat, evenements = avancer(etat, (annulation,))
    cause = identite(annulation)
    assert ecritures_detaillees(evenements) == [(Reason.ESCROW_RELEASE, 1, cause, 1, cause)]
    assert de_type(evenements, OrderCancelled) == [
        OrderCancelled(open_order_id=en_attente.id, returned_quantity=0, returned_money=1)
    ]
    assert enveloppe(evenements, OrderCancelled) == [(1, cause)]


def test_annuler_une_vente_d_une_unite_la_rend_au_hangar() -> None:
    etat = monde((vaisseau(1, 1, 1, docked=1),))
    etat = msgspec.structs.replace(etat, open_orders=(en_file(7, 1, Side.SELL, 5000, 1),))
    annulation = ordre(etat, 1, 1, CancelOrder(ship_id=1, open_order_id=7))
    apres, evenements = avancer(etat, (annulation,))
    assert de_type(evenements, OrderCancelled) == [
        OrderCancelled(open_order_id=7, returned_quantity=1, returned_money=0)
    ]
    assert enveloppe(evenements, OrderCancelled) == [(1, identite(annulation))]
    assert [(h.actor_id, h.quantities) for h in apres.hangars] == [(1, (1, 0))]
    assert apres.ledger.accounts == etat.ledger.accounts


def test_enveloppe_d_un_ordre_expire() -> None:
    etat = monde((vaisseau(1, 1, 1, docked=1),))
    expire = msgspec.structs.replace(en_file(7, 1, Side.SELL, 5000, 3), expiry_tick=1)
    apres, evenements = avancer(etat_avec(etat, expire))
    assert de_type(evenements, OrderExpired) == [
        OrderExpired(open_order_id=7, returned_quantity=3, returned_money=0)
    ]
    assert enveloppe(evenements, OrderExpired) == [(1, None)]


def etat_avec(etat: State, *ordres_en_file: OpenOrder) -> State:
    return msgspec.structs.replace(etat, open_orders=ordres_en_file)


def test_enveloppes_de_l_amarrage_du_desamarrage_et_du_transfert() -> None:
    etat = monde((vaisseau(1, 1, 1, docked=1, cargo=(5, 0)), vaisseau(2, 2, 1)))
    desamarrage = ordre(etat, 1, 1, Undock(ship_id=1))
    amarrage = ordre(etat, 2, 1, Dock(ship_id=2, station_id=1))
    _, evenements = avancer(etat, (desamarrage, amarrage))
    assert enveloppe(evenements, Undocked) == [(1, identite(desamarrage))]
    assert enveloppe(evenements, Docked) == [(2, identite(amarrage))]
    transfert = ordre(
        etat, 1, 2, Transfer(ship_id=1, item_id=1, quantity=5, direction=Direction.UNLOAD)
    )
    _, evenements = avancer(etat, (transfert,))
    assert enveloppe(evenements, Transferred) == [(1, identite(transfert))]


def test_enveloppes_d_un_echange_entre_acteurs() -> None:
    """L'achat de l'acteur 1 attend : 3 unités à 10,99, séquestre ⌈32,97⌉ = 33. L'acteur 2 vend
    une unité : servi à 10,99, soit 10 ; le séquestre libère 10, puis 1, ce qui dépasse le
    besoin des 2 unités restantes (⌈21,98⌉ = 22). Le vendeur paie la taxe de 1. L'écriture garde
    l'ordre cause ; l'enveloppe ne le porte que s'il est de son acteur."""
    etat = avec_argent(
        monde((vaisseau(1, 1, 1, docked=1), vaisseau(2, 2, 1, cargo=(1, 0), docked=1))),
        {1: 1000},
    )
    etat, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 3, 1099)),))
    vendeur = ordre(etat, 2, 1, vente(2, 1, 1, prix=1000))
    etat, evenements = avancer(etat, (vendeur,))
    cause = identite(vendeur)
    assert ecritures_detaillees(evenements) == [
        (Reason.ESCROW_RELEASE, 10, cause, 1, None),
        (Reason.TRADE_PAYMENT, 10, cause, 1, None),
        (Reason.SALE_TAX, 1, cause, 2, cause),
        (Reason.ESCROW_RELEASE, 1, cause, 1, None),
    ]
    (reste,) = etat.open_orders
    assert (reste.remaining, reste.escrow) == (2, 22)


def test_enveloppe_d_un_achat_a_la_station() -> None:
    etat = avec_argent(monde((vaisseau(1, 1, 1, docked=1),)), {1: 1000})
    etat = msgspec.structs.replace(etat, stations=(station(1, 1, (10, 0)),))
    soumis = ordre(etat, 1, 1, achat(1, 1, 5, 5000))
    _, evenements = avancer(etat, (soumis,))
    cause = identite(soumis)
    assert [e[:1] + e[2:] for e in ecritures_detaillees(evenements)] == [
        (Reason.ITEM_PURCHASE, cause, 1, cause)
    ]


# --- Contrôles refaits au passage : deux vaisseaux du même acteur


def test_deux_chargements_du_meme_hangar() -> None:
    """Le hangar a 60 unités ; les deux vaisseaux en demandent 50. Les transferts passent par
    vaisseau : le vaisseau 1, de plus grand numéro d'ordre, d'abord ; le second est refusé."""
    etat = un_acteur_deux_vaisseaux(hangar=(60, 0))
    charge = [
        ordre(
            etat, 1, numero, Transfer(ship_id=s, item_id=1, quantity=50, direction=Direction.LOAD)
        )
        for numero, s in ((1, 2), (2, 1))
    ]
    apres, evenements = avancer(etat, tuple(charge))
    assert refus(apres, 2) is None
    assert refus(apres, 1) is RefusalCode.QUANTITY_EXCEEDS_HANGAR
    assert [v.cargo for v in apres.ships] == [(50, 0), (0, 0)]
    assert enveloppe(evenements, Transferred) == [(1, identite(charge[1]))]


def test_deux_annulations_du_meme_ordre() -> None:
    """Les annulations passent par vaisseau : celle du vaisseau 1 retire l'ordre, celle du
    vaisseau 2 ne le trouve plus."""
    etat = etat_avec(un_acteur_deux_vaisseaux(), en_file(7, 1, Side.SELL, 5000, 4))
    annule = [
        ordre(etat, 1, numero, CancelOrder(ship_id=s, open_order_id=7))
        for numero, s in ((1, 2), (2, 1))
    ]
    apres, _ = avancer(etat, tuple(annule))
    assert refus(apres, 2) is None
    assert refus(apres, 1) is RefusalCode.UNKNOWN_ORDER
    assert [(h.actor_id, h.quantities) for h in apres.hangars] == [(1, (4, 0))]


def test_deux_ventes_depuis_le_meme_hangar() -> None:
    etat = un_acteur_deux_vaisseaux(hangar=(60, 0))
    ventes = tuple(ordre(etat, 1, s, depuis_le_hangar(s, 50, 5000)) for s in (1, 2))
    apres, _ = avancer(etat, ventes)
    codes = sorted(str(refus(apres, s)) for s in (1, 2))
    assert codes == ["None", str(RefusalCode.QUANTITY_EXCEEDS_HANGAR)]


def test_deux_achats_sur_le_meme_portefeuille() -> None:
    """100 en portefeuille ; chaque achat de 6 à 10 qui attend demande 60."""
    etat = un_acteur_deux_vaisseaux(solde=100)
    achats = tuple(ordre(etat, 1, s, achat(s, 1, 6, 1000)) for s in (1, 2))
    apres, _ = avancer(etat, achats)
    codes = sorted(str(refus(apres, s)) for s in (1, 2))
    assert codes == ["None", str(RefusalCode.INSUFFICIENT_FUNDS)]


def test_deux_ordres_en_file_pour_une_seule_place() -> None:
    un_seul = msgspec.structs.replace(REGLAGES, max_open_orders=1)
    etat = avec_argent(
        monde((vaisseau(1, 1, 1, docked=1), vaisseau(2, 1, 1, docked=1)), reglages=un_seul),
        {1: 1000},
    )
    achats = tuple(ordre(etat, 1, s, achat(s, 1, 1, 1000)) for s in (1, 2))
    apres, _ = avancer(etat, achats, reglages=un_seul)
    codes = sorted(str(refus(apres, s)) for s in (1, 2))
    assert codes == ["None", str(RefusalCode.TOO_MANY_ORDERS)]


def test_les_frais_comptent_dans_l_argent_demande() -> None:
    """Achat de 10 à 10 qui attend, avec frais : 100 de séquestre et 1 de frais ; 100 ne suffit
    pas."""
    etat = avec_argent(monde((vaisseau(1, 1, 1, docked=1),), reglages=AVEC_FRAIS), {1: 100})
    apres, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 10, 1000)),), reglages=AVEC_FRAIS)
    assert refus(apres, 1) is RefusalCode.INSUFFICIENT_FUNDS
    assez = avec_argent(etat, {1: 101})
    apres, _ = avancer(assez, (ordre(assez, 1, 1, achat(1, 1, 10, 1000)),), reglages=AVEC_FRAIS)
    assert refus(apres, 1) is None


def test_un_achat_contre_une_vente_en_file_demande_son_prix() -> None:
    """La vente en file de l'acteur 2 coûte 110, et non 120 au prix limite de l'acheteur : 109 ne
    suffisent pas, 110 suffisent."""
    deux = monde((vaisseau(1, 1, 1, docked=1), vaisseau(2, 2, 1, docked=1)))
    for solde, attendu in ((109, RefusalCode.INSUFFICIENT_FUNDS), (110, None)):
        etat = etat_avec(avec_argent(deux, {1: solde}), en_file(7, 2, Side.SELL, 1100, 10))
        apres, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 10, 1200)),))
        assert refus(apres, 1) is attendu, solde


# --- Nombre d'ordres en file


def test_les_ordres_d_un_autre_acteur_ne_comptent_pas() -> None:
    un_seul = msgspec.structs.replace(REGLAGES, max_open_orders=1)
    etat = avec_argent(
        monde((vaisseau(1, 1, 1, docked=1), vaisseau(2, 2, 1, docked=1)), reglages=un_seul),
        {1: 1000},
    )
    etat = etat_avec(etat, en_file(7, 2, Side.SELL, 5000, 1))
    apres, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 1, 1000)),), reglages=un_seul)
    assert refus(apres, 1) is None


def test_un_ordre_en_file_laisse_une_seconde_place() -> None:
    deux = msgspec.structs.replace(REGLAGES, max_open_orders=2)
    etat = avec_argent(monde((vaisseau(1, 1, 1, docked=1),), reglages=deux), {1: 1000})
    etat = etat_avec(etat, en_file(7, 1, Side.SELL, 5000, 1))
    apres, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 1, 1000)),), reglages=deux)
    assert refus(apres, 1) is None


# --- Rangs et numéros


def test_rangs_et_numeros_des_ordres_mis_en_file_dans_le_meme_tick() -> None:
    """Deux achats qui attendent : numéros 1 et 2 dans l'ordre de passage, rangs 0 et 1."""
    etat = avec_argent(
        monde((vaisseau(1, 1, 1, docked=1), vaisseau(2, 2, 1, docked=1))), {1: 1000, 2: 1000}
    )
    achats = tuple(ordre(etat, a, 1, achat(a, 1, 1, 1000)) for a in (1, 2))
    apres, evenements = avancer(etat, achats)
    places = de_type(evenements, OrderPlaced)
    assert [p.open_order_id for p in places] == [1, 2]
    assert sorted((o.id, o.rank) for o in apres.open_orders) == [(1, 0), (2, 1)]
    assert apres.next_order_id == 3


# --- Totaux des exécutions


def test_deux_vaisseaux_du_meme_acteur_ont_chacun_leur_total() -> None:
    etat = monde(
        (vaisseau(1, 1, 1, cargo=(10, 0), docked=1), vaisseau(2, 1, 1, cargo=(5, 0), docked=1))
    )
    ventes = tuple(ordre(etat, 1, s, vente(s, 1, q)) for s, q in ((1, 10), (2, 5)))
    _, evenements = avancer(etat, ventes)
    totaux = de_type(evenements, OrderFilled)
    assert sorted((f.ship_id, f.open_order_id, f.quantity) for f in totaux) == [
        (1, None, 10),
        (2, None, 5),
    ]


def test_un_ordre_entrant_cumule_ses_executions_contre_des_acteurs() -> None:
    """L'acteur 1 achète 10 à 12 : 4 à 11 à l'acteur 2, puis 6 à 11,50 à l'acteur 3 ; un seul
    total de 10 pour 44 + 69."""
    etat = avec_argent(
        monde(
            (
                vaisseau(1, 1, 1, docked=1),
                vaisseau(2, 2, 1, docked=1),
                vaisseau(3, 3, 1, docked=1),
            )
        ),
        {1: 1000},
    )
    etat = etat_avec(etat, en_file(7, 2, Side.SELL, 1100, 4), en_file(8, 3, Side.SELL, 1150, 6))
    _, evenements = avancer(etat, (ordre(etat, 1, 1, achat(1, 1, 10, 1200)),))
    (total,) = [f for f in de_type(evenements, OrderFilled) if f.ship_id == 1]
    assert (total.open_order_id, total.quantity, total.payment, total.counterparty) == (
        None,
        10,
        113,
        Holder.HUMAN,
    )


def test_une_vente_en_file_cumule_ses_executions_et_ses_taxes() -> None:
    """La vente en file de l'acteur 3 (10 à 11) sert 4 à l'acteur 1 puis 4 à l'acteur 2 : un
    total de 8 pour 88, taxes de 5 + 5 ; il en reste 2, sans séquestre."""
    etat = etat_avec(trois_acteurs(), en_file(7, 3, Side.SELL, 1100, 10))
    achats = tuple(ordre(etat, a, 1, achat(a, 1, 4, 1200)) for a in (1, 2))
    apres, evenements = avancer(etat, achats)
    (total,) = [f for f in de_type(evenements, OrderFilled) if f.open_order_id == 7]
    assert (total.ship_id, total.quantity, total.payment, total.tax) == (3, 8, 88, 10)
    (reste,) = apres.open_orders
    assert (reste.remaining, reste.escrow) == (2, 0)


# --- Règlement


def achat_en_file(solde: int, item_id: int, quantite: int, prix: int) -> State:
    """L'acteur 1 place un achat dans la station 1, sans stock : l'ordre attend en file, son
    séquestre ouvert par `step`."""
    etat = avec_argent(monde((vaisseau(1, 1, 1, docked=1),)), {1: solde})
    apres, _ = avancer(etat, (ordre(etat, 1, 1, achat(1, item_id, quantite, prix)),))
    assert refus(apres, 1) is None
    (attente,) = apres.open_orders
    assert attente.remaining == quantite
    return apres


def test_un_achat_en_file_de_plus_de_cinq_blocs() -> None:
    """La station présente 5 × 1000 unités à chaque passage : un achat de 6000 en file, à 50, est
    servi en deux passages du même règlement quand la station reçoit du stock."""
    etat = achat_en_file(300_000, 1, 6000, 5000)
    etat = msgspec.structs.replace(etat, stations=(station(1, 1, (10_000, 0)),))
    apres, _ = avancer(etat)
    assert apres.open_orders == ()
    assert [(h.actor_id, h.quantities) for h in apres.hangars] == [(1, (6000, 0))]


def test_un_achat_en_file_du_second_objet_servi_au_reglement() -> None:
    etat = achat_en_file(1000, 2, 10, 5000)
    etat = msgspec.structs.replace(etat, stations=(station(1, 1, (0, 10)),))
    apres, _ = avancer(etat)
    assert apres.open_orders == ()
    assert [(h.actor_id, h.quantities) for h in apres.hangars] == [(1, (0, 10))]


# --- Examen


def test_creer_un_personnage_hors_de_la_categorie_admin_est_refuse() -> None:
    etat = monde()
    creation = ordre(etat, 1, 1, CreateCharacter(actor_kind=ActorKind.HUMAN), sender=None)
    apres, _ = avancer(etat, (creation,))
    assert refus(apres, 1) is RefusalCode.FORBIDDEN_CATEGORY
    assert len(apres.actors) == len(etat.actors)


def test_un_refus_pour_un_expediteur_inconnu_ne_donne_aucun_budget() -> None:
    etat = monde((vaisseau(1, 1, 1, docked=1),))
    soumis: SubmittedOrder = ordre(
        etat, 1, 1, Undock(ship_id=1), sender=99, refus=RefusalCode.SUPERSEDED
    )
    apres, _ = avancer(etat, (soumis,))
    (resultat,) = apres.last_tick.results
    assert (resultat.recipient_actor_id, resultat.budget_left) == (99, 0)


def test_charger_tout_juste_ce_qui_tient_en_soute() -> None:
    etat = un_acteur_deux_vaisseaux(hangar=(150, 0))
    charge = Transfer(ship_id=1, item_id=1, quantity=100, direction=Direction.LOAD)
    apres, _ = avancer(etat, (ordre(etat, 1, 1, charge),))
    assert refus(apres, 1) is None
    assert apres.ships[0].cargo == (100, 0)
