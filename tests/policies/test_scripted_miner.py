"""Tests de la politique `scripted_miner`, version 4 (docs/designs/niveau-2-m1-noyau.md,
Technical Plan, point 7 ; docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 5, et
Technical Plan, point 6, amendement 1)."""

import msgspec
import pytest

from fourx.core.observe import observe
from fourx.core.state import State
from fourx.policies.scripted_miner import (
    POLICY_ID,
    POLICY_VERSION,
    decide,
    mettre_a_jour,
    sell_order,
)
from fourx.schema.actors import Activity
from fourx.schema.observation import DepositView, Observation, OwnShipView, SystemView
from fourx.schema.orders import (
    Command,
    Dock,
    Mine,
    Move,
    OrderCategory,
    PlaceOrder,
    Side,
    Source,
    SubmittedOrder,
    Undock,
)
from tests.aide_monde import REGLAGES, avancer, monde, vaisseau
from tests.aide_observation import ACTEUR, avec_stations, navire, observation


def vend(item_id: int, quantite: int) -> PlaceOrder:
    """La vente de toute la soute de cet objet, au prix fixe de la station 1 (ore_a 10, ore_b
    15), pour la durée la plus courte des réglages de test."""
    return PlaceOrder(
        ship_id=1,
        side=Side.SELL,
        item_id=item_id,
        quantity=quantite,
        limit_price=1000 if item_id == 1 else 1500,
        duration_ticks=100,
        source=Source.CARGO,
    )


def commandes(obs: Observation, vus: frozenset[int] = frozenset()) -> list[Command]:
    return [o.command for o in decide(obs, vus)[0]]


@pytest.mark.parametrize(
    ("vue", "attendu"),
    [
        # Cargaison vide à la station : aller au minerai le mieux payé (ore_b, system_3).
        (navire(system=1), [Move(ship_id=1, target_system_id=3)]),
        # Arrivé au gisement : miner.
        (navire(system=3), [Mine(ship_id=1, ore_id=2)]),
        # Déjà en minage : aucun nouvel ordre.
        (navire(system=3, activity=Activity.MINING, cargo=(0, 40)), []),
        # En route : aucun ordre.
        (navire(system=2, activity=Activity.EN_ROUTE, route=(3,)), []),
        # Cargaison pleine loin de la station : aller à la station qui paie le mieux.
        (navire(system=3, cargo=(0, 100)), [Move(ship_id=1, target_system_id=1)]),
        # Cargaison pleine dans le système de la station : s'amarrer.
        (navire(system=1, cargo=(0, 100)), [Dock(ship_id=1, station_id=1)]),
        # Amarré, cargaison pleine : vendre.
        (navire(system=1, cargo=(0, 100), docked=1), [vend(2, 100)]),
        # Cargaison mêlée à la station : le plus abondant d'abord.
        (navire(system=1, cargo=(30, 70), docked=1), [vend(2, 70)]),
        # Reste de cargaison à la station : tout vendre avant de repartir.
        (navire(system=1, cargo=(30, 0), docked=1), [vend(1, 30)]),
        # Égalité de quantités : le minerai de plus petit identifiant.
        (navire(system=1, cargo=(50, 50), docked=1), [vend(1, 50)]),
        # Une seule unité à la station : la vendre aussi.
        (navire(system=1, cargo=(1, 0), docked=1), [vend(1, 1)]),
        # Amarré, plus rien à vendre : se désamarrer avant de repartir.
        (navire(system=1, docked=1), [Undock(ship_id=1)]),
        # Pleine, en minage dans le système de la station : attendre la fin du minage.
        (navire(system=1, activity=Activity.MINING, cargo=(100, 0)), []),
        # Cargaison partielle loin de la station : continuer à miner.
        (navire(system=3, cargo=(0, 40)), [Mine(ship_id=1, ore_id=2)]),
    ],
)
def test_activite_voulue(vue: OwnShipView, attendu: list[Command]) -> None:
    assert commandes(observation((vue,))) == attendu


def test_gisement_le_mieux_paye_vide() -> None:
    obs = observation((navire(system=1),), stocks=(20000, 0))
    assert commandes(obs) == [Move(ship_id=1, target_system_id=2)]


def test_gisement_d_une_seule_unite_non_vide() -> None:
    obs = observation((navire(system=1),), stocks=(20000, 1))
    assert commandes(obs) == [Move(ship_id=1, target_system_id=3)]


def test_tous_les_gisements_vus_vides_l_ensemble_se_vide() -> None:
    """Tous les gisements sont vus vides : l'ensemble se vide, mais un gisement visible et vide
    reste écarté ; le vaisseau attend sur place."""
    obs = observation((navire(system=2),), stocks=(0, 0))
    ordres, vus = decide(obs, frozenset())
    assert vus == frozenset()
    assert ordres == ()


def test_a_prix_egal_le_gisement_le_plus_proche() -> None:
    obs = observation((navire(system=1),), prix=((15, 15),))
    assert commandes(obs) == [Move(ship_id=1, target_system_id=2)]


@pytest.mark.parametrize(
    ("cargo", "cible"),
    [
        # ore_a : station_2 paie 20, station_1 10 ; station_2 est aussi la plus proche.
        ((100, 0), 2),
        # ore_b : station_1 paie 15, station_2 5 ; 1350 ÷ (10 + 10) contre 450 ÷ (5 + 10).
        ((0, 100), 1),
    ],
)
def test_cargaison_pleine_vers_la_station_qui_paie_le_mieux_ce_minerai(
    cargo: tuple[int, int], cible: int
) -> None:
    obs = avec_stations(observation((navire(system=3, cargo=cargo),)), (1, (10, 15)), (2, (20, 5)))
    assert commandes(obs) == [Move(ship_id=1, target_system_id=cible)]


def test_reste_de_cargaison_et_meilleure_station_ailleurs_repartir_miner() -> None:
    """La soute n'est pas pleine : le vaisseau ne fait pas le trajet pour vendre si peu."""
    obs = avec_stations(observation((navire(system=1, cargo=(5, 0)),)), (1, (1, 15)), (3, (99, 15)))
    assert commandes(obs) == [Move(ship_id=1, target_system_id=2)]


def test_champs_de_l_ordre() -> None:
    obs = observation((navire(1, system=1), navire(2, system=3, activity=Activity.MINING)), tick=7)
    (seul,) = decide(obs)[0]
    assert seul.actor_id == ACTEUR
    assert seul.number == 700
    assert seul.category is OrderCategory.PLAYER
    assert (seul.policy_id, seul.policy_version) == (POLICY_ID, POLICY_VERSION)
    assert (POLICY_ID, POLICY_VERSION) == ("scripted_miner", 4)


def test_numeros_par_rang_de_vaisseau() -> None:
    obs = observation((navire(1, system=1), navire(2, system=3)), tick=3)
    assert [o.number for o in decide(obs)[0]] == [300, 301]


# --- Mémoire des gisements vus vides, sur une chaîne de cinq systèmes


def chaine(systeme: int, gisements: tuple[DepositView, ...]) -> Observation:
    """Une chaîne 1–2–3–4–5, la station dans system_1 (ore_a 10, ore_b 15)."""
    systemes = tuple(
        SystemView(id=s, neighbors=tuple(v for v in (s - 1, s + 1) if 1 <= v <= 5))
        for s in range(1, 6)
    )
    return msgspec.structs.replace(
        observation((navire(system=systeme),)), systems=systemes, deposits=gisements
    )


def test_deux_gisements_proches_vides_le_vaisseau_va_plus_loin() -> None:
    """Les deux gisements de ore_b les plus proches sont vides : le vaisseau va miner le
    troisième, et ne revient pas vers un gisement vu vide devenu inconnu hors de portée."""
    obs = chaine(
        2,
        (
            DepositView(id=2, system_id=2, ore_id=2, stock=0),
            DepositView(id=4, system_id=3, ore_id=2, stock=0),
            DepositView(id=6, system_id=5, ore_id=2, stock=None),
        ),
    )
    ordres, vus = decide(obs, frozenset())
    assert vus == frozenset({2, 4})
    assert [o.command for o in ordres] == [Move(ship_id=1, target_system_id=5)]
    plus_loin = chaine(
        4,
        (
            DepositView(id=2, system_id=2, ore_id=2, stock=None),
            DepositView(id=4, system_id=3, ore_id=2, stock=0),
            DepositView(id=6, system_id=5, ore_id=2, stock=None),
        ),
    )
    assert commandes(plus_loin, vus) == [Move(ship_id=1, target_system_id=5)]


def test_un_seul_gisement_vide_le_vaisseau_va_miner_l_autre() -> None:
    obs = chaine(
        3,
        (
            DepositView(id=2, system_id=3, ore_id=2, stock=0),
            DepositView(id=4, system_id=5, ore_id=2, stock=None),
        ),
    )
    assert commandes(obs) == [Move(ship_id=1, target_system_id=5)]


def test_un_gisement_revu_plein_sort_de_l_ensemble() -> None:
    obs = chaine(2, (DepositView(id=2, system_id=2, ore_id=2, stock=100),))
    assert mettre_a_jour(obs, frozenset({2, 9})) == frozenset({9})


def test_l_ensemble_se_vide_quand_il_contient_tous_les_gisements() -> None:
    """Le dernier gisement vu vide complète l'ensemble : il se vide, et seuls les gisements vus
    vides à l'instant y rentrent."""
    obs = chaine(
        5,
        (
            DepositView(id=2, system_id=2, ore_id=2, stock=None),
            DepositView(id=6, system_id=5, ore_id=2, stock=0),
        ),
    )
    assert mettre_a_jour(obs, frozenset({2})) == frozenset({6})


# --- Sur le noyau


def _soumettre(state: State, obs_tick: int) -> tuple[SubmittedOrder, ...]:
    return tuple(
        SubmittedOrder(
            tick=obs_tick + 1, sender_actor_id=o.actor_id, order=o, reception_refusal=None
        )
        for o in decide(observe(state, ACTEUR, REGLAGES))[0]
    )


def test_aucun_ordre_pendant_dix_ticks_de_minage() -> None:
    state = monde((vaisseau(1, ACTEUR, system=3, capacity=200),))
    state, _ = avancer(state, _soumettre(state, state.tick))
    for _ in range(10):
        obs = observe(state, ACTEUR, REGLAGES)
        assert obs.own_ships[0].activity is Activity.MINING
        assert decide(obs)[0] == ()
        state, _ = avancer(state)
    # Le minage commence au tick de l'ordre : 1 + 10 ticks de minage.
    assert state.ships[0].cargo[1] == 11 * REGLAGES.mining_rate


def test_un_cycle_complet_rapporte() -> None:
    """Depuis la station, cargaison vide : aller, miner, revenir et vendre en moins de 40 ticks."""
    state = monde((vaisseau(1, ACTEUR, system=1),))
    for _ in range(40):
        state, _ = avancer(state, _soumettre(state, state.tick))
    obs = observe(state, ACTEUR, REGLAGES)
    assert obs.wallet_balance > 0
    assert sum(obs.own_ships[0].cargo) < REGLAGES.cargo_capacity


def test_sans_carnet_l_ordre_de_vente_est_au_prix_le_plus_bas() -> None:
    obs = msgspec.structs.replace(observation((navire(),)), books=())
    ordre = sell_order(obs, obs.own_ships[0], 1, 1, 10)
    assert (ordre.side, ordre.quantity, ordre.limit_price) == (Side.SELL, 10, 1)
