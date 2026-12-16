"""L'amarrage (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 3, amendement 1)."""

import msgspec

from fourx.core.market.docking import dock, undock
from fourx.schema.actors import Activity
from fourx.schema.events import Docked, Undocked
from fourx.schema.orders import Dock, Undock
from fourx.schema.results import RefusalCode
from tests.aide_monde import avancer, monde, ordre, vaisseau
from tests.core.aide_marche import de_type, refus


def test_dock_et_undock_ne_changent_que_le_vaisseau() -> None:
    etat = monde((vaisseau(1, 1, 1), vaisseau(2, 2, 1)))
    amarre = dock(etat, etat.ships[0], 1)
    assert [s.docked_station_id for s in amarre.ships] == [1, None]
    assert undock(amarre, amarre.ships[0]).ships == etat.ships


def test_s_amarrer_puis_se_desamarrer() -> None:
    etat = monde((vaisseau(1, 1, 1),))
    etat, evenements = avancer(etat, (ordre(etat, 1, 1, Dock(ship_id=1, station_id=1)),))
    assert etat.ships[0].docked_station_id == 1
    assert de_type(evenements, Docked) == [Docked(ship_id=1, system_id=1, station_id=1)]
    etat, evenements = avancer(etat, (ordre(etat, 1, 2, Undock(ship_id=1)),))
    assert etat.ships[0].docked_station_id is None
    assert de_type(evenements, Undocked) == [Undocked(ship_id=1, system_id=1, station_id=1)]


def test_s_amarrer_en_route_est_refuse() -> None:
    en_route = msgspec.structs.replace(
        vaisseau(1, 1, 1), activity=Activity.EN_ROUTE, route=(2,), ticks_to_next_jump=3
    )
    etat = monde((en_route,))
    apres, _ = avancer(etat, (ordre(etat, 1, 1, Dock(ship_id=1, station_id=1)),))
    assert refus(apres, 1) is RefusalCode.SHIP_EN_ROUTE


def test_se_desamarrer_sans_etre_amarre_est_refuse() -> None:
    etat = monde((vaisseau(1, 1, 1),))
    apres, evenements = avancer(etat, (ordre(etat, 1, 1, Undock(ship_id=1)),))
    assert refus(apres, 1) is RefusalCode.NOT_AT_STATION
    assert de_type(evenements, Undocked) == []
