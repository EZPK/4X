"""Les frais de mise en file (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 3,
amendement 1). Frais : quantité en file × prix limite × fee_bp ÷ 1 000 000, arrondi au-dessus,
au moins 1 ; seule la part qui entre en file paie."""

import msgspec
import pytest

from fourx.core.market.fees import fee
from fourx.core.state import State
from fourx.schema.events import OrderPlaced
from fourx.schema.ledger import Reason
from tests.aide_monde import REGLAGES, achat, avancer, avec_argent, monde, ordre, station, vaisseau
from tests.core.aide_marche import de_type, ecritures

AVEC_FRAIS = msgspec.structs.replace(REGLAGES, order_fee_bp=100)


@pytest.mark.parametrize(
    ("quantite", "prix", "fee_bp", "attendu"),
    [
        (10, 1000, 100, 1),  # 10 × 1000 × 100 = 1 000 000 : exactement 1
        (20, 1000, 100, 2),
        (21, 1000, 100, 3),  # 2,1 arrondi au-dessus
        (1, 1, 100, 1),  # au moins 1
        (10, 1000, 0, 0),  # sans frais
        (0, 1000, 100, 0),  # rien en file
    ],
)
def test_frais_arrondis_au_dessus(quantite: int, prix: int, fee_bp: int, attendu: int) -> None:
    reglages = msgspec.structs.replace(REGLAGES, order_fee_bp=fee_bp)
    assert fee(quantite, prix, reglages) == attendu


def etat_d_achat(stock: int) -> State:
    etat = avec_argent(monde((vaisseau(1, 1, 1, docked=1),), reglages=AVEC_FRAIS), {1: 1000})
    return msgspec.structs.replace(etat, stations=(station(1, 1, (stock, 0)),))


def test_seule_la_part_en_file_paie_des_frais() -> None:
    """30 demandés, 10 en stock : 20 entrent en file, frais de 2, séquestre de 200."""
    etat = etat_d_achat(10)
    apres, evenements = avancer(
        etat,
        (ordre(etat, 1, 1, achat(1, 1, 30, 1000)),),
        reglages=AVEC_FRAIS,
    )
    motifs = [(m, montant) for m, _, _, montant in ecritures(evenements)]
    assert motifs == [
        (Reason.ITEM_PURCHASE, 100),
        (Reason.ORDER_FEE, 2),
        (Reason.ORDER_ESCROW, 200),
    ]
    (place,) = de_type(evenements, OrderPlaced)
    assert (place.quantity, place.fee) == (20, 2)
    assert [o.remaining for o in apres.open_orders] == [20]


def test_un_ordre_execute_tout_de_suite_ne_paie_pas_de_frais() -> None:
    etat = etat_d_achat(100)
    _, evenements = avancer(
        etat,
        (ordre(etat, 1, 1, achat(1, 1, 30, 1000)),),
        reglages=AVEC_FRAIS,
    )
    assert [m for m, _, _, _ in ecritures(evenements)] == [Reason.ITEM_PURCHASE]
    assert de_type(evenements, OrderPlaced) == []
