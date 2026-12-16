"""Tests du marché sans l'écran (docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces »
et point 7). Le prix vaut 150 % du prix de base sans stock, 100 % à 8000 et 50 % à 16000."""

import msgspec
import pytest

from fourx.clients.market import (
    BAS,
    HABITUEL,
    HAUT,
    Draft,
    Offer,
    market_order,
    offers,
    price_range,
    proceeds,
    reason,
    search,
    station_here,
)
from fourx.schema.actors import Activity
from fourx.schema.market import Item, PriceRules
from fourx.schema.observation import Observation
from fourx.schema.orders import PlaceOrder, Side, Source
from tests.aide_observation import avec_stations, carnets, navire, observation

REGLES = PriceRules(high_bp=15_000, low_bp=5_000, full_stock=16_000)


def marche(
    stocks: tuple[tuple[int, int], ...] = ((0, 8000), (16_000, 0)),
    cargo: tuple[int, int] = (0, 0),
    systeme: int = 1,
    solde: int = 0,
    capacite: int = 1000,
    amarre: int | None = None,
) -> Observation:
    """Deux stations, dans system_1 (prix de base 10 et 15) et system_3 (20 et 15)."""
    obs = observation(
        (navire(system=systeme, cargo=cargo, capacity=capacite, docked=amarre),), solde=solde
    )
    obs = avec_stations(obs, (1, (10, 15)), (3, (20, 15)))
    stations = tuple(
        msgspec.structs.replace(s, stocks=stock)
        for s, stock in zip(obs.stations, stocks, strict=True)
    )
    publics = msgspec.structs.replace(obs.public_tunables, price_rules=REGLES)
    return msgspec.structs.replace(
        obs, stations=stations, public_tunables=publics, books=carnets(stations, publics)
    )


def premier_niveau(obs: Observation, station_id: int, item_id: int, side: Side) -> int:
    """Le prix du meilleur niveau du carnet observé, du côté que rencontre un ordre de `side`."""
    carnet = next(b for b in obs.books if (b.station_id, b.item_id) == (station_id, item_id))
    return (carnet.asks if side is Side.BUY else carnet.bids)[0].price


def ordre_de_marche(obs: Observation, item_id: int, quantite: int, side: Side) -> PlaceOrder:
    return PlaceOrder(
        ship_id=1,
        side=side,
        item_id=item_id,
        quantity=quantite,
        limit_price=premier_niveau(obs, 1, item_id, side),
        duration_ticks=100,
        source=Source.CARGO,
    )


def test_recherche() -> None:
    obs = marche()
    assert search(obs, " ORE_B ") == (2,)
    assert search(obs, "") == (1, 2)
    assert search(obs, "zzz") == ()


def test_les_stations_de_la_plus_proche_a_la_plus_lointaine() -> None:
    obs = marche(systeme=2)  # à égale distance : le plus petit identifiant d'abord
    assert offers(obs, 1) == (
        Offer(station_id=1, price=1500, stock=0, jumps=1, ticks=5),
        Offer(station_id=2, price=1000, stock=16_000, jumps=1, ticks=5),
    )
    assert [o.station_id for o in offers(marche(systeme=3), 2)] == [2, 1]
    assert price_range(obs, 2) == (1500, 2250)


def test_une_station_inaccessible_n_est_pas_proposee() -> None:
    obs = marche()
    systemes = tuple(msgspec.structs.replace(s, neighbors=()) for s in obs.systems)
    isole = msgspec.structs.replace(obs, systems=systemes)
    assert [o.station_id for o in offers(isole, 1)] == [1]


@pytest.mark.parametrize(
    ("prix", "attendu"),
    [(1100, HAUT), (1099, HABITUEL), (901, HABITUEL), (900, BAS)],
)
def test_la_raison_du_prix(prix: int, attendu: str) -> None:
    assert reason(prix, 10) == attendu


def test_ce_que_rapporte_une_vente_apres_taxe() -> None:
    # 100 ore_b à station_1, stock 8000 : 1500 − la baisse (4,6875, arrondie) − 10 % de taxe.
    assert proceeds(marche(), 1, 2, 100) == 1345
    assert proceeds(marche(), 2, 1, 100) == 900  # stock plein : 10 l'unité, moins 10 %


def test_la_station_ou_l_on_est() -> None:
    obs = marche()
    ici = station_here(obs)
    assert ici is not None and ici.id == 1
    assert station_here(marche(systeme=2)) is None
    part = navire(system=1, activity=Activity.EN_ROUTE, route=(2,))
    assert station_here(msgspec.structs.replace(obs, own_ships=(part,))) is None


def test_choisir_un_objet_parmi_les_objets_trouves() -> None:
    obs = marche()
    saisie = Draft()
    saisie.select(obs, -1)
    assert saisie.item_id == 1
    saisie.select(obs, 1)
    saisie.select(obs, 1)
    assert saisie.item_id == 2
    saisie.search(obs, "ore")
    assert (saisie.text, saisie.item_id) == ("ore", 2)
    saisie.search(obs, "ore_a")
    assert saisie.item_id == 1
    saisie.search(obs, "zzz")
    saisie.select(obs, 1)
    assert saisie.item_id == 1


def test_vendre_au_plus_ce_qui_est_en_soute() -> None:
    obs = marche(cargo=(250, 100))
    saisie = Draft()
    saisie.change(obs, 300)
    assert saisie.quantities == {1: 250}
    saisie.change(obs, -50)
    assert saisie.quantities == {} and saisie.orders(obs) == () and saisie.total(obs) == 0
    saisie.change(obs, 200)
    saisie.select(obs, 1)
    saisie.change(obs, 100)
    assert saisie.total(obs) == proceeds(obs, 1, 1, 200) + proceeds(obs, 1, 2, 100)
    # Chaque quantité tient dans le premier niveau d'achat de la station (1000 unités).
    assert saisie.orders(obs) == (
        ordre_de_marche(obs, 1, 200, Side.SELL),
        ordre_de_marche(obs, 2, 100, Side.SELL),
    )
    saisie.switch()
    assert saisie.buying and saisie.quantities == {}


def test_acheter_selon_le_stock_la_place_et_l_argent() -> None:
    plein = ((16_500, 16_500), (0, 0))  # station_1 : 5 et 7,5 l'unité, au stock plein
    saisie = Draft(buying=True)
    assert saisie.limit(marche(((30, 0), (0, 0)), solde=10_000), 1) == 30
    assert saisie.limit(marche(plein, solde=10_000, cargo=(0, 900)), 1) == 100
    assert saisie.limit(marche(plein, solde=750), 2) == 100
    assert saisie.limit(marche(plein, solde=749), 2) == 99
    assert saisie.limit(marche(plein, solde=0), 2) == 0
    assert saisie.limit(marche(plein, solde=750, systeme=2), 2) == 0
    obs = marche(plein, solde=900)
    saisie.item_id = 2
    saisie.change(obs, 100)
    assert saisie.total(obs) == 750 and saisie.limit(obs, 2) == 100 + 20
    assert saisie.orders(obs) == (ordre_de_marche(obs, 2, 100, Side.BUY),)
    # Il reste 150 d'argent, et 900 unités de place.
    assert saisie.limit(obs, 1) == 30
    assert saisie.limit(marche(plein, solde=100_000, cargo=(0, 850)), 1) == 50


def test_la_place_compte_le_volume_de_chaque_objet() -> None:
    obs = marche(((500, 500), (0, 0)), solde=100_000, capacite=100)
    publics = obs.public_tunables
    gros = Item(key="ore_b", volume=3, base_prices=publics.items[1].base_prices)
    obs = msgspec.structs.replace(
        obs, public_tunables=msgspec.structs.replace(publics, items=(publics.items[0], gros))
    )
    saisie = Draft(buying=True, quantities={1: 10})
    assert saisie.limit(obs, 2) == 30


def test_apres_un_tick_les_quantites_restent_possibles() -> None:
    saisie = Draft(quantities={1: 90, 2: 40})
    saisie.adjust(marche(cargo=(20, 0)))
    assert saisie.quantities == {1: 20}
    achats = Draft(buying=True, quantities={1: 60, 2: 60})
    achats.adjust(marche(((500, 500), (0, 0)), solde=100_000, capacite=100))
    assert achats.quantities == {1: 60, 2: 40}
    achats.adjust(marche(systeme=2, solde=100_000))
    assert achats.quantities == {}
    assert Draft(quantities={1: 5}).total(marche(systeme=2)) == 0


def test_chaque_objet_a_son_propre_stock() -> None:
    # station_1 : 16500 ore_a (5 l'unité), aucun ore_b.
    assert Draft(buying=True).limit(marche(((16_500, 0), (0, 0)), solde=750), 1) == 150


def test_sans_carnet_l_ordre_de_marche_est_au_prix_le_plus_bas() -> None:
    obs = msgspec.structs.replace(observation((navire(),)), books=())
    for side in (Side.BUY, Side.SELL):
        ordre = market_order(obs, 1, 1, 10, side)
        assert (ordre.side, ordre.quantity, ordre.limit_price) == (side, 10, 1)
