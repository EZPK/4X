"""Tests des contrôles croisés des réglages (docs/designs/niveau-2-m1-noyau.md, Technical Plan,
point 2, amendement 1 ; docs/designs/niveau-2-j1-commerce.md, « Interfaces
(amendement 1) »).

Chaque contrôle est essayé à sa limite, acceptée, puis juste au-delà, refusée avec son message.
"""

from typing import Any

import msgspec
import pytest

from fourx.core.tunables import Tunables
from fourx.schema.market import Item
from tests.aide_monde import REGLAGES


def reglages(**changes: Any) -> Tunables:
    """REGLAGES avec quelques champs changés, en repassant par __post_init__."""
    return Tunables(**{**msgspec.structs.asdict(REGLAGES), **changes})


def test_les_reglages_de_test_sont_acceptes() -> None:
    assert reglages() == REGLAGES


@pytest.mark.parametrize(
    ("bas", "haut"),
    [
        ("systems_min", "systems_max"),
        ("deposits_min", "deposits_max"),
        ("stations_min", "stations_max"),
        ("npc_min", "npc_max"),
    ],
)
def test_un_minimum_ne_depasse_pas_son_maximum(bas: str, haut: str) -> None:
    maximum = getattr(REGLAGES, haut)
    assert getattr(reglages(**{bas: maximum}), bas) == maximum
    with pytest.raises(ValueError, match=f"^{bas} dépasse {haut}$"):
        reglages(**{bas: maximum + 1})


def objet(key: str, *prix: int) -> Item:
    return Item(key=key, volume=1, base_prices=prix)


def test_un_prix_de_base_par_station_possible() -> None:
    assert len(REGLAGES.items[0].base_prices) == REGLAGES.stations_max
    plus = (objet("ore_a", 1, 1, 1, 1), REGLAGES.items[1])
    assert reglages(items=plus).items == plus
    with pytest.raises(ValueError, match="^ore_a n'a pas un prix de base par station$"):
        reglages(items=(objet("ore_a", 1, 1), REGLAGES.items[1]))


def test_les_deux_minerais_d_abord_et_aucune_cle_en_double() -> None:
    with pytest.raises(ValueError, match="^la liste des objets commence par les deux minerais$"):
        reglages(items=REGLAGES.items[:1])
    assert len(reglages(items=(*REGLAGES.items, objet("item_c", 1, 1, 1))).items) == 3
    with pytest.raises(ValueError, match="^deux objets ont la même clé$"):
        reglages(items=(*REGLAGES.items, objet("ore_a", 1, 1, 1)))


def test_une_unite_vaut_toujours_au_moins_1() -> None:
    chers = (objet("ore_a", 2, 2, 2), objet("ore_b", 2, 2, 2))
    assert reglages(items=chers, price_low_bp=5000).price_low_bp == 5000
    with pytest.raises(ValueError, match="^une unité de ore_a pourrait valoir moins de 1$"):
        reglages(items=chers, price_low_bp=4999)


def test_le_prix_le_plus_bas_ne_depasse_pas_le_plus_haut() -> None:
    assert reglages(price_low_bp=10_000).price_low_bp == REGLAGES.price_high_bp
    with pytest.raises(ValueError, match="^price_low_bp dépasse price_high_bp$"):
        reglages(price_low_bp=10_001)


def test_au_moins_deux_gisements_par_minerai() -> None:
    assert reglages(deposits_min=4).deposits_min == 4
    with pytest.raises(
        ValueError, match=r"^deposits_min est inférieur à 4 \(deux gisements par minerai\)$"
    ):
        reglages(deposits_min=3)


def test_assez_de_systemes_pour_les_gisements() -> None:
    assert reglages(systems_min=6).systems_min == REGLAGES.deposits_max
    with pytest.raises(
        ValueError, match="^systems_min est inférieur à deposits_max ou à stations_max$"
    ):
        reglages(systems_min=5)


def test_assez_de_systemes_pour_les_stations() -> None:
    """Gisements bornés à 4 : seul le nombre de stations peut dépasser systems_min."""
    peu = {"deposits_max": 4, "systems_min": 4}
    objets = (objet("ore_a", *(1,) * 5), objet("ore_b", *(1,) * 5))
    assert reglages(**peu, stations_max=4, items=objets).stations_max == 4
    with pytest.raises(
        ValueError, match="^systems_min est inférieur à deposits_max ou à stations_max$"
    ):
        reglages(**peu, stations_max=5, items=objets)


def test_au_moins_deux_voisins_par_systeme() -> None:
    assert reglages(max_neighbors=2).max_neighbors == 2
    with pytest.raises(ValueError, match="^max_neighbors est inférieur à 2$"):
        reglages(max_neighbors=1)


def test_au_moins_une_duree_d_ordre() -> None:
    assert reglages(order_durations=(1,)).order_durations == (1,)
    with pytest.raises(ValueError, match="^order_durations est vide$"):
        reglages(order_durations=())


def test_pas_plus_de_transporteurs_que_le_minimum_de_pnj() -> None:
    assert reglages(hauler_count=3).hauler_count == 3  # npc_min vaut 3
    with pytest.raises(ValueError, match="^hauler_count dépasse npc_min$"):
        reglages(hauler_count=4)
