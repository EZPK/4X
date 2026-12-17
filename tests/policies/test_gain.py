"""Tests du choix d'une station et d'un gisement (docs/designs/niveau-2-j1-commerce.md, plan
détaillé, point 5). Sur la carte de tests/aide_observation.py : un saut dure 5 ticks, une soute
de 100 se remplit en 10 ticks, la taxe est de 10 %."""

import msgspec

from fourx.policies.gain import Destination, best_deposit, best_station, net_amount, walk
from fourx.schema.market import Holder, PriceRules
from fourx.schema.observation import LevelView, Observation, SystemView
from tests.aide_observation import avec_stations, carnets, navire, observation

ISOLE = (
    SystemView(id=1, neighbors=(2,)),
    SystemView(id=2, neighbors=(1,)),
    SystemView(id=3, neighbors=()),
)


def gisement(obs: Observation, vus: frozenset[int] = frozenset()) -> int | None:
    choix = best_deposit(obs, obs.own_ships[0], vus)
    return None if choix is None else choix[0].id


def test_montant_net_taxe_deduite() -> None:
    obs = observation()
    assert net_amount(obs, obs.stations[0], 1, 100) == 900
    assert net_amount(obs, obs.stations[0], 2, 1) == 13  # 15, moins une taxe de 2


def test_montant_net_selon_le_stock_de_l_objet() -> None:
    obs = observation()
    publics = msgspec.structs.replace(
        obs.public_tunables, price_rules=PriceRules(high_bp=15_000, low_bp=5_000, full_stock=100)
    )
    station = msgspec.structs.replace(obs.stations[0], stocks=(100, 0))
    # Le montant se lit dans le carnet observé, construit sur le stock de la station.
    obs = msgspec.structs.replace(
        obs, public_tunables=publics, stations=(station,), books=carnets((station,), publics)
    )
    # Stock plein : 50 % de 10, soit 500 pour 100 unités, moins une taxe de 50.
    assert net_amount(obs, station, 1, 100) == 450


def test_la_meilleure_station_compte_le_trajet_et_le_remplissage() -> None:
    obs = avec_stations(observation((navire(),)), (1, (10, 15)), (3, (19, 15)))
    # Depuis system_1 : 900 ÷ (0 + 10) = 90 ; 1710 ÷ (10 + 10) = 85,5.
    vaisseau = obs.own_ships[0]
    assert best_station(obs, vaisseau, 1, 1, 100) == Destination(1, 1, 900, 0)
    plus_cher = avec_stations(obs, (1, (10, 15)), (3, (21, 15)))
    assert best_station(plus_cher, vaisseau, 1, 1, 100) == Destination(2, 3, 1890, 10)


def test_stations_a_egalite_la_plus_proche_puis_le_plus_petit_identifiant() -> None:
    # Depuis system_1 : 1800 ÷ (10 + 10) = 900 ÷ (0 + 10).
    obs = avec_stations(observation((navire(),)), (3, (20, 15)), (1, (10, 15)))
    station = best_station(obs, obs.own_ships[0], 1, 1, 100)
    assert station is not None and station.id == 2
    pareilles = avec_stations(obs, (3, (10, 15)), (1, (10, 15)))
    station = best_station(pareilles, obs.own_ships[0], 2, 1, 100)
    assert station is not None and station.id == 1


def test_une_station_inaccessible_est_ignoree() -> None:
    obs = avec_stations(observation((navire(),)), (1, (10, 15)), (3, (99, 99)))
    obs = msgspec.structs.replace(obs, systems=ISOLE)
    station = best_station(obs, obs.own_ships[0], 1, 1, 100)
    assert station is not None and station.id == 1
    seule = msgspec.structs.replace(obs, stations=obs.stations[1:])
    assert best_station(seule, obs.own_ships[0], 1, 1, 100) is None
    assert gisement(seule) is None


def test_le_gisement_au_plus_grand_gain_par_tick() -> None:
    # Depuis system_1 : ore_a 900 ÷ (5 + 10 + 5 + 1) ≈ 42,9 ; ore_b 1350 ÷ (10 + 10 + 10 + 1)
    # ≈ 43,5.
    obs = observation((navire(),))
    choix = best_deposit(obs, obs.own_ships[0], frozenset())
    assert choix is not None and choix[1] == Destination(2, 3, 1350, 31)
    # ore_b à 11 : 990 ÷ 31 ≈ 31,9. Le plus gros montant n'est pas le meilleur gain par tick.
    assert gisement(observation((navire(),), prix=((10, 11),))) == 1


def test_un_gisement_vide_vu_vide_ou_inaccessible_est_ecarte() -> None:
    assert gisement(observation((navire(),), stocks=(20000, 0))) == 1
    assert gisement(observation((navire(),), stocks=(0, 20000))) == 2
    assert gisement(observation((navire(),), stocks=(20000, None)), frozenset({2})) == 1
    assert gisement(observation((navire(),), stocks=(None, 20000)), frozenset({1})) == 2
    obs = msgspec.structs.replace(observation((navire(),)), systems=ISOLE)
    assert gisement(obs) == 1
    assert gisement(observation((navire(),), stocks=(0, 0))) is None
    assert gisement(observation((navire(cargo=(100, 0)),))) is None


def test_le_stock_d_un_gisement_non_vide_ne_change_pas_le_choix() -> None:
    """Un stock n'est visible que de près : s'il comptait, le vaisseau changerait d'avis en
    arrivant et tournerait en rond sans miner."""
    for stock in (1, 120, 20000, None):
        assert gisement(observation((navire(system=3),), stocks=(None, stock))) == 2


def niveau(prix: int, quantite: int) -> LevelView:
    return LevelView(price=prix, quantity=quantite, holders=(Holder.STATION,))


def test_le_parcours_des_niveaux_du_meilleur_au_moins_bon() -> None:
    niveaux = (niveau(1000, 50), niveau(900, 50), niveau(800, 50))
    # 50 à 1000, puis 30 à 900 : le troisième niveau n'est pas atteint.
    assert walk(niveaux, 80) == (80, 77_000, 900)
    assert walk(niveaux, 130) == (130, 119_000, 800)
    assert walk(niveaux, 500) == (150, 135_000, 800)
    assert walk((), 10) == (0, 0, None)


def test_montant_net_nul_sans_carnet_de_l_objet() -> None:
    obs = msgspec.structs.replace(observation(), books=())
    assert net_amount(obs, obs.stations[0], 1, 100) == 0
