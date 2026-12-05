"""Tests du calcul du marché (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 2 ;
plan détaillé, « Interfaces » et point 5)."""

import pytest

from fourx.schema.market import (
    Item,
    PriceRules,
    posted_price,
    purchase_cost,
    room_for,
    sale_amount,
    sale_tax,
    used_volume,
)

REGLES = PriceRules(high_bp=15_000, low_bp=5_000, full_stock=500)
OBJETS = (
    Item(key="ore_a", volume=1, base_prices=(10,)),
    Item(key="ore_b", volume=1, base_prices=(15,)),
    Item(key="item_c", volume=3, base_prices=(20,)),
)


@pytest.mark.parametrize(
    ("stock", "prix"),
    [(0, 1500), (80, 1340), (100, 1300), (250, 1000), (499, 502), (500, 500), (9000, 500)],
)
def test_le_prix_affiche_va_de_150_a_50_pour_cent(stock: int, prix: int) -> None:
    """En centièmes, pour un prix de base de 10."""
    assert posted_price(10, stock, REGLES) == prix


def test_une_vente_est_payee_unite_par_unite() -> None:
    # 100 unités entre 15,00 et 13,00 : 14,00 en moyenne.
    assert sale_amount(10, 0, 100, REGLES) == 1400
    # Au-delà du stock plein, chaque unité vaut le prix le plus bas.
    assert sale_amount(10, 500, 100, REGLES) == 500
    # Une vente qui franchit le stock plein : 100 unités de 7,00 à 5,00, puis 100 à 5,00.
    assert sale_amount(10, 400, 200, REGLES) == 600 + 500


def test_decouper_une_vente_ne_change_pas_le_total() -> None:
    entier = sale_amount(15, 37, 463, REGLES)
    assert sum(sale_amount(15, 37 + n, 1, REGLES) for n in range(463)) == entier


def test_le_cout_d_un_achat_est_arrondi_au_dessus() -> None:
    # 50 unités rachetées entre 13,00 et 14,00.
    assert purchase_cost(10, 100, 50, REGLES) == 675
    assert purchase_cost(10, 1, 1, REGLES) == 15  # 14,99 arrondi au-dessus


def test_une_unite_vaut_au_moins_1() -> None:
    assert sale_amount(2, 500, 1, REGLES) == 1
    assert purchase_cost(2, 600, 1, REGLES) == 1


def test_la_taxe_est_arrondie_au_dessus() -> None:
    assert [sale_tax(m, 1000) for m in (0, 1, 10, 11, 675)] == [0, 1, 1, 2, 68]
    assert sale_tax(675, 0) == 0


def test_place_en_soute_avec_un_volume_de_3() -> None:
    assert used_volume((10, 5, 4), OBJETS) == 27
    assert room_for(100, (10, 5, 4), OBJETS, 1) == 73
    assert room_for(100, (10, 5, 4), OBJETS, 3) == 24  # 73 ÷ 3
    assert room_for(26, (10, 5, 4), OBJETS, 1) == 0  # soute déjà trop pleine
