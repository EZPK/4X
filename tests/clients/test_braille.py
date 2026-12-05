"""Tests du tracé Braille (docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 8)."""

from fourx.clients.braille import Trace, caractere, case_du_point, points, poser


def test_les_points_d_un_trait() -> None:
    # Bresenham, de (0, 0) à (5, 2) ; un trait d'un seul point.
    assert points((0.0, 0.0), (5.0, 2.0)) == [(0, 0), (1, 0), (2, 1), (3, 1), (4, 2), (5, 2)]
    assert points((3.0, 3.0), (3.0, 3.0)) == [(3, 3)]
    assert points((2.9, 0.0), (0.0, 0.0)) == [(2, 0), (1, 0), (0, 0)]
    assert points((0.0, 0.0), (0.0, 2.0)) == [(0, 0), (0, 1), (0, 2)]
    assert case_du_point((5, 9)) == (2, 2)  # 2 points par colonne, 4 par ligne


def test_poser_des_points_et_la_couleur_du_plus_important() -> None:
    trace: Trace = {}
    priorite = {"faible": 1, "fort": 2}
    poser(trace, (0, 0), "fort", priorite)
    poser(trace, (1, 3), "faible", priorite)
    assert trace == {(0, 0): (0x81, "fort")}
    poser(trace, (2, 0), "faible", priorite)
    poser(trace, (3, 1), "fort", priorite)
    assert trace[(1, 0)] == (0x11, "fort")
    poser(trace, (4, 2), "faible", priorite)
    poser(trace, (4, 6), "faible", priorite)
    assert trace[(2, 0)] == (0x04, "faible") and trace[(2, 1)] == (0x04, "faible")
    assert caractere(0) == "\u2800" and caractere(0xFF) == "⣿"


def test_les_traits_dans_chaque_sens() -> None:
    assert points((0.0, 0.0), (0.0, -2.0)) == [(0, 0), (0, -1), (0, -2)]
    assert points((0.0, 0.0), (2.0, 5.0)) == [(0, 0), (0, 1), (1, 2), (1, 3), (2, 4), (2, 5)]
    assert points((0.0, 0.0), (5.0, -2.0)) == [(0, 0), (1, 0), (2, -1), (3, -1), (4, -2), (5, -2)]


def test_a_importance_egale_le_dernier_trait_donne_sa_couleur() -> None:
    trace: Trace = {}
    poser(trace, (0, 0), "a", {"a": 1, "b": 1})
    poser(trace, (0, 1), "b", {"a": 1, "b": 1})
    assert trace == {(0, 0): (0x03, "b")}
