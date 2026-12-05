"""Tests du cadre « En cours » (docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 6).
Carte de tests/aide_observation.py : la station 1 est dans system_1."""

import msgspec
import pytest

from fourx.clients.current import Current, current
from fourx.clients.model import ClientModel
from fourx.schema.actors import Activity
from fourx.schema.events import Arrived
from fourx.schema.observation import Observation, OtherShipView
from fourx.schema.orders import Mine, Move
from fourx.schema.protocol import PROTOCOL_VERSION, TickUpdate
from tests.aide_observation import ACTEUR, navire, observation
from tests.clients.test_model import evenement


def modele_de(obs: Observation) -> ClientModel:
    modele = ClientModel(ACTEUR)
    modele.on_update(TickUpdate(protocol_version=PROTOCOL_VERSION, observation=obs))
    return modele


def test_avant_le_premier_tick_et_sans_vaisseau() -> None:
    assert current(ClientModel(ACTEUR)) == Current("En attente du premier tick", "", None, False)
    assert current(modele_de(observation(()))) == Current("Aucun vaisseau")


def test_les_alertes_l_une_apres_l_autre() -> None:
    modele = ClientModel(ACTEUR)
    for systeme in (2, 3):
        obs = observation(
            (navire(system=systeme),),
            evenements=(evenement(Arrived(ship_id=1, system_id=systeme)),),
        )
        modele.on_update(TickUpdate(protocol_version=PROTOCOL_VERSION, observation=obs))
    modele.send(Mine(ship_id=1, ore_id=2))  # une alerte passe avant un ordre envoyé
    assert current(modele) == Current(
        "arrivée : system_2 (+1)", "Entrée : acquitter", None, alert=True
    )
    modele.acknowledge()
    assert current(modele) == Current("arrivée : system_3", "Entrée : acquitter", None, alert=True)


def test_des_ordres_attendent_leur_resultat() -> None:
    modele = modele_de(observation((navire(system=1),)))
    modele.send(Mine(ship_id=1, ore_id=2))
    modele.send(Move(ship_id=1, target_system_id=3))
    assert current(modele) == Current(
        "Ordre envoyé : miner ore_b ; déplacer vers system_3", "résultat au prochain tick"
    )


def test_en_route() -> None:
    en_route = msgspec.structs.replace(
        navire(system=1, activity=Activity.EN_ROUTE, route=(2, 3)), ticks_to_next_jump=2
    )
    assert current(modele_de(observation((en_route,)))) == Current(
        "En route vers system_3", "arrivée dans", 7
    )


def test_en_minage_seul_ou_avec_un_autre_vaisseau() -> None:
    en_minage = msgspec.structs.replace(
        navire(system=3, activity=Activity.MINING, cargo=(0, 38)), mining_ore_id=2
    )
    obs = observation((en_minage,))
    assert current(modele_de(obs)) == Current("Minage de ore_b", "fin dans", 7)
    for systeme, detail in ((2, "fin dans"), (3, "fin dans au plus")):
        autre = OtherShipView(id=9, owner_id=2, system_id=systeme, capacity=100)
        voisin = msgspec.structs.replace(obs, other_ships=(autre,))
        assert current(modele_de(voisin)).detail == detail


@pytest.mark.parametrize(
    ("systeme", "cargo", "attendu"),
    [
        (1, (0, 0), Current("À l'arrêt à station_1", "soute vide")),
        (1, (1, 0), Current("À l'arrêt à station_1", "soute entamée")),
        (3, (40, 59), Current("À l'arrêt à system_3", "soute entamée")),
        (3, (40, 60), Current("À l'arrêt à system_3", "soute pleine")),
    ],
)
def test_a_l_arret(systeme: int, cargo: tuple[int, int], attendu: Current) -> None:
    assert current(modele_de(observation((navire(system=systeme, cargo=cargo),)))) == attendu
