"""Le PNJ transporteur, version 1 (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 6,
amendement 1). Carte de tests/aide_observation.py : systèmes 1 – 2 – 3, saut de 5 ticks, taxe de
10 %, prix fixes. Station 1 dans le système 1 : 5000 ore_a en stock, vendus à 10. Station 2 dans
le système 3, sans stock : elle achète ore_a à 20. Le seul voyage rentable : 100 ore_a achetés
1000 à la station 1, revendus 2000 moins 200 de taxe à la station 2. Ses ordres durent un jour :
28 800 ticks (Technical Plan, point 3)."""

import msgspec

from fourx.policies.hauler import (
    HAULER_POLICY_VERSION,
    POLICY_ID,
    decide,
    station_de_vente,
    voyage,
)
from fourx.schema.actors import Activity, ActorKind
from fourx.schema.observation import HangarView, Observation, OwnOrderView, StationView
from fourx.schema.orders import (
    CancelOrder,
    Command,
    Direction,
    Dock,
    Move,
    PlaceOrder,
    Side,
    Source,
    Transfer,
    Undock,
)
from tests.aide_observation import ACTEUR, carnets, navire, observation, publics

TICK = 7


def marche(
    *navires: object,
    solde: int = 10_000,
    ordres: tuple[OwnOrderView, ...] = (),
    hangars: tuple[HangarView, ...] = (),
) -> Observation:
    obs = observation(tick=TICK, solde=solde)
    stations = (
        StationView(id=1, system_id=1, stocks=(5000, 0)),
        StationView(id=2, system_id=3, stocks=(0, 0)),
    )
    reglages = publics((10, 15), (20, 12))
    return msgspec.structs.replace(
        obs,
        own_ships=navires,
        stations=stations,
        public_tunables=reglages,
        books=carnets(stations, reglages),
        own_orders=ordres,
        hangars=hangars,
    )


def mien(station_id: int, side: Side, arrivee: int, item_id: int = 1) -> OwnOrderView:
    return OwnOrderView(
        id=4,
        actor_kind=ActorKind.NPC,
        station_id=station_id,
        item_id=item_id,
        side=side,
        limit_price=1000,
        remaining=100,
        arrival_tick=arrivee,
        rank=0,
        actor_id=ACTEUR,
        ship_id=1,
        expiry_tick=arrivee + 28_800,
        escrow=0,
    )


def commande(obs: Observation) -> Command | None:
    ordres, _ = decide(obs)
    assert len(ordres) <= 1
    return ordres[0].command if ordres else None


def test_le_voyage_au_plus_grand_gain() -> None:
    obs = marche(navire())
    choix = voyage(obs, obs.own_ships[0])
    assert choix is not None
    assert (choix.item_id, choix.achat.id, choix.vente.id) == (1, 1, 2)
    assert (choix.quantite, choix.prix, choix.gain) == (100, 1000, 800)


def test_aller_a_la_station_d_achat_et_s_y_amarrer() -> None:
    assert commande(marche(navire(system=3))) == Move(ship_id=1, target_system_id=1)
    assert commande(marche(navire())) == Dock(ship_id=1, station_id=1)


def test_acheter_pour_un_jour_au_prix_de_la_derniere_unite() -> None:
    assert commande(marche(navire(docked=1))) == PlaceOrder(
        ship_id=1,
        side=Side.BUY,
        item_id=1,
        quantity=100,
        limit_price=1000,
        duration_ticks=28_800,
        source=Source.CARGO,
    )


def test_sans_l_argent_de_l_achat_aucun_ordre_ou_se_desamarrer() -> None:
    """Séquestre de 1000 pour 100 unités à 10."""
    assert commande(marche(navire(), solde=999)) is None
    assert commande(marche(navire(docked=1), solde=999)) == Undock(ship_id=1)
    assert commande(marche(navire(docked=1), solde=1000)) is not None


def test_une_station_ou_un_achat_attend_n_est_pas_choisie() -> None:
    obs = marche(navire(), ordres=(mien(1, Side.BUY, 3),))
    assert voyage(obs, obs.own_ships[0]) is None
    assert commande(obs) is None


def test_charger_le_hangar() -> None:
    obs = marche(navire(docked=1), hangars=(HangarView(station_id=1, quantities=(100, 0)),))
    assert commande(obs) == Transfer(ship_id=1, item_id=1, quantity=100, direction=Direction.LOAD)


def test_avec_marchandise_aller_a_la_station_de_vente() -> None:
    plein = (100, 0)
    assert commande(marche(navire(cargo=plein, docked=1))) == Undock(ship_id=1)
    assert commande(marche(navire(cargo=plein))) == Move(ship_id=1, target_system_id=3)
    assert commande(marche(navire(system=3, cargo=plein))) == Dock(ship_id=1, station_id=2)


def test_vendre_toute_la_soute_a_la_meilleure_offre() -> None:
    assert commande(marche(navire(system=3, cargo=(100, 0), docked=2))) == PlaceOrder(
        ship_id=1,
        side=Side.SELL,
        item_id=1,
        quantity=100,
        limit_price=2000,
        duration_ticks=28_800,
        source=Source.CARGO,
    )


def test_se_desamarrer_le_tick_qui_suit_la_mise_en_vente() -> None:
    """Le reste de la vente est au hangar : ni le charger, ni annuler la vente."""
    obs = marche(
        navire(system=3, docked=2),
        ordres=(mien(2, Side.SELL, TICK),),
        hangars=(HangarView(station_id=2, quantities=(40, 0)),),
    )
    assert commande(obs) == Undock(ship_id=1)


def test_annuler_une_vente_d_une_visite_precedente() -> None:
    obs = marche(navire(system=3, docked=2), ordres=(mien(2, Side.SELL, TICK - 1),))
    assert commande(obs) == CancelOrder(ship_id=1, open_order_id=4)


def test_station_de_vente_a_egalite_la_plus_proche_puis_le_plus_petit_identifiant() -> None:
    obs = marche(navire(system=2))
    egales = (
        StationView(id=1, system_id=3, stocks=(0, 0)),
        StationView(id=2, system_id=1, stocks=(0, 0)),
        StationView(id=3, system_id=2, stocks=(0, 0)),
    )
    reglages = publics((20, 1), (20, 1), (20, 1))
    obs = msgspec.structs.replace(
        obs, stations=egales, public_tunables=reglages, books=carnets(egales, reglages)
    )
    choisie = station_de_vente(obs, obs.own_ships[0], 1, 100)
    assert choisie is not None and choisie.id == 3
    loin = msgspec.structs.replace(obs, stations=egales[:2], books=carnets(egales[:2], reglages))
    choisie = station_de_vente(loin, loin.own_ships[0], 1, 100)
    assert choisie is not None and choisie.id == 1


def test_en_route_aucun_ordre() -> None:
    assert commande(marche(navire(system=2, activity=Activity.EN_ROUTE, route=(3,)))) is None


def test_numero_et_politique_de_l_ordre() -> None:
    ordres, vus = decide(marche(navire(ident=1), navire(ident=2, system=3)), frozenset({5}))
    assert [o.number for o in ordres] == [TICK * 100, TICK * 100 + 1]
    assert {(o.policy_id, o.policy_version) for o in ordres} == {(POLICY_ID, HAULER_POLICY_VERSION)}
    assert vus == frozenset({5})
