"""Le hangar et le transfert (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 5 bis,
amendement 1)."""

import msgspec
import pytest

from fourx.core.market.hangar import contenu, deposer, transfer
from fourx.core.state import Hangar, State
from fourx.schema.events import Transferred
from fourx.schema.orders import Direction, Transfer
from fourx.schema.results import RefusalCode
from tests.aide_monde import avancer, monde, ordre, vaisseau
from tests.core.aide_marche import de_type, refus


def test_contenu_d_un_hangar_absent() -> None:
    assert contenu((), 1, 1, 2) == (0, 0)


def test_deposer_trie_et_retire_les_hangars_vides() -> None:
    hangars = deposer((), 2, 1, 1, 5, 2)
    hangars = deposer(hangars, 1, 3, 2, 4, 2)
    assert hangars == (
        Hangar(actor_id=1, station_id=3, quantities=(0, 4)),
        Hangar(actor_id=2, station_id=1, quantities=(5, 0)),
    )
    assert deposer(hangars, 2, 1, 1, -5, 2) == (hangars[0],)
    with pytest.raises(ValueError, match="quantité négative"):
        deposer(hangars, 2, 1, 1, -6, 2)


def amarre(cargo: tuple[int, int], hangar: tuple[int, int]) -> State:
    etat = monde((vaisseau(1, 1, 1, cargo=cargo, docked=1),))
    return msgspec.structs.replace(
        etat, hangars=(Hangar(actor_id=1, station_id=1, quantities=hangar),)
    )


def test_charger_et_decharger() -> None:
    etat = amarre((0, 3), (7, 0))
    charge = transfer(etat, etat.ships[0], 1, 7, Direction.LOAD)
    assert charge.ships[0].cargo == (7, 3) and charge.hangars == ()
    decharge = transfer(charge, charge.ships[0], 2, 3, Direction.UNLOAD)
    assert decharge.ships[0].cargo == (7, 0)
    assert decharge.hangars == (Hangar(actor_id=1, station_id=1, quantities=(0, 3)),)


def test_transfert_d_un_vaisseau_qui_n_est_pas_a_quai() -> None:
    etat = monde((vaisseau(1, 1, 1),))
    with pytest.raises(ValueError, match="pas à quai"):
        transfer(etat, etat.ships[0], 1, 1, Direction.LOAD)


def test_transfert_par_step_et_son_evenement() -> None:
    etat = amarre((0, 0), (7, 0))
    commande = Transfer(ship_id=1, item_id=1, quantity=7, direction=Direction.LOAD)
    apres, evenements = avancer(etat, (ordre(etat, 1, 1, commande),))
    assert refus(apres, 1) is None
    assert apres.ships[0].cargo == (7, 0) and apres.hangars == ()
    assert de_type(evenements, Transferred) == [
        Transferred(ship_id=1, station_id=1, item_id=1, quantity=7, direction=Direction.LOAD)
    ]


@pytest.mark.parametrize(
    ("docked", "cargo", "hangar", "commande", "code"),
    [
        (None, (5, 0), (5, 0), (1, 1, Direction.UNLOAD), RefusalCode.NOT_AT_STATION),
        (1, (5, 0), (5, 0), (1, 0, Direction.UNLOAD), RefusalCode.QUANTITY_NOT_POSITIVE),
        (1, (5, 0), (5, 0), (3, 1, Direction.UNLOAD), RefusalCode.UNKNOWN_ITEM),
        (1, (5, 0), (5, 0), (1, 6, Direction.UNLOAD), RefusalCode.QUANTITY_EXCEEDS_CARGO),
        (1, (5, 0), (5, 0), (1, 6, Direction.LOAD), RefusalCode.QUANTITY_EXCEEDS_HANGAR),
        (1, (98, 0), (5, 0), (1, 3, Direction.LOAD), RefusalCode.CARGO_FULL),
    ],
)
def test_refus_d_un_transfert(
    docked: int | None,
    cargo: tuple[int, int],
    hangar: tuple[int, int],
    commande: tuple[int, int, Direction],
    code: RefusalCode,
) -> None:
    """Soute de 100 ; chaque cas, dans l'ordre des contrôles."""
    etat = monde((vaisseau(1, 1, 1, cargo=cargo, docked=docked),))
    etat = msgspec.structs.replace(
        etat, hangars=(Hangar(actor_id=1, station_id=1, quantities=hangar),)
    )
    item_id, quantite, sens = commande
    transfert = Transfer(ship_id=1, item_id=item_id, quantity=quantite, direction=sens)
    apres, _ = avancer(etat, (ordre(etat, 1, 1, transfert),))
    assert refus(apres, 1) is code
    assert (apres.ships, apres.hangars) == (etat.ships, etat.hangars)
