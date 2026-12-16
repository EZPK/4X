"""Tests du calcul du marché (docs/designs/niveau-2-j1-commerce.md, Technical Plan, points 2 et
2 bis ; plan détaillé, « Interfaces », « Interfaces (amendement 1) », points 5 et 8 sexies)."""

import pytest

from fourx.schema.market import (
    Item,
    PriceRules,
    escrow_amount,
    order_fee,
    posted_price,
    purchase_cost,
    room_for,
    sale_amount,
    sale_tax,
    station_asks,
    station_bids,
    trade_amount,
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


def test_echelle_de_vente_par_tranches_au_dessous_du_stock() -> None:
    """Stock 250 : le prix va de 10 (stock 250) à 12 (stock 150), puis à 14 (stock 50) ; la
    dernière offre n'a que les 50 unités qui restent."""
    assert station_asks(10, 250, REGLES, 3, 100) == ((1100, 100), (1300, 100), (1450, 50))


def test_echelle_de_vente_partielle_ou_vide_quand_le_stock_est_bas() -> None:
    assert station_asks(10, 130, REGLES, 3, 100) == ((1340, 100), (1470, 30))
    assert station_asks(10, 0, REGLES, 3, 100) == ()


def test_echelle_d_achat_par_tranches_au_dessus_du_stock() -> None:
    assert station_bids(10, 250, REGLES, 3, 100) == ((900, 100), (700, 100), (525, 100))
    assert station_bids(10, 600, REGLES, 2, 100) == ((500, 100), (500, 100))


@pytest.mark.parametrize("stock", [0, 1, 99, 250, 499, 500, 9000])
def test_la_station_vend_toujours_au_moins_au_prix_ou_elle_achete(stock: int) -> None:
    ventes = station_asks(10, stock, REGLES, 5, 100)
    achats = station_bids(10, stock, REGLES, 5, 100)
    if ventes:
        assert ventes[0][0] >= achats[0][0]
    assert [p for p, _ in ventes] == sorted(p for p, _ in ventes)
    assert [p for p, _ in achats] == sorted((p for p, _ in achats), reverse=True)


def test_arrondis_de_l_echange_du_sequestre_et_des_frais() -> None:
    """3 unités à 10,99 : 32,97 payés (arrondi au-dessous), 33 bloqués (au-dessus)."""
    assert trade_amount(3, 1099) == 32
    assert escrow_amount(3, 1099) == 33
    assert escrow_amount(3, 1100) == 33
    assert order_fee(1000, 1000, 100) == 100
    assert order_fee(3, 1099, 100) == 1  # 0,03297 : au moins 1


def test_frais_nuls_sans_taux_ou_sans_quantite() -> None:
    assert order_fee(1000, 1000, 0) == 0
    assert order_fee(0, 1000, 100) == 0


def test_frais_d_un_seul_point_de_base() -> None:
    assert order_fee(10_000, 100, 1) == 1


def test_une_soute_d_une_autre_longueur_que_les_objets_est_refusee() -> None:
    with pytest.raises(ValueError):
        used_volume((1, 2), OBJETS)
