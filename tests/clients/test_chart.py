"""Tests des graphiques de la fenêtre d'analyse (docs/designs/niveau-2-j1-commerce.md, plan
détaillé, point 8)."""

import pytest

from fourx.clients.braille import Cell
from fourx.clients.chart import (
    Grille,
    Scale,
    candles,
    change_percent,
    deliveries,
    gap,
    lines,
    moving_average,
    scale,
)
from fourx.clients.price_history import Slice


def plat(*prix: int) -> tuple[Slice, ...]:
    return tuple(Slice(p, p, p, p, 0) for p in prix)


def chars(grille: Grille) -> list[str]:
    return ["".join(c.char for c in rangee) for rangee in grille]


def test_moyenne_mobile_ecart_et_variation() -> None:
    assert moving_average([12, 0, 3]) == (12, 6, 5)
    valeurs = list(range(0, 1300, 100))  # 13 valeurs : la dernière moyenne oublie la première
    assert moving_average(valeurs)[-1] == sum(valeurs[1:]) // 12
    assert gap(plat(10, 20), plat(4, 25)) == (6, -5)
    assert change_percent((Slice(1000, 0, 0, 0, 0), Slice(0, 0, 0, 1130, 0))) == 13
    assert change_percent(plat(1000, 900)) == -10


def test_l_echelle() -> None:
    echelle = scale([1000, 1400], 10, 5, 20)
    assert echelle == Scale(1000, 1400, 10, 5, 20)
    assert (echelle.y(1400), echelle.y(1000), echelle.y(1200)) == (0, 19, 9)
    assert (echelle.x(0, 20), echelle.x(19, 20), echelle.x(0, 2)) == (0, 19, 18)
    assert echelle.marks() == {4: 1000, 3: 1100, 2: 1200, 1: 1300, 0: 1400}
    assert scale([500], 10, 5, 20) == Scale(400, 600, 10, 5, 20)
    assert Scale(1000, 4000, 10, 5, 20).marks() == {4: 1000, 3: 2000, 1: 3000, 0: 4000}
    assert Scale(-30, 70, 10, 5, 20).marks() == {4: -20, 3: 0, 2: 20, 1: 40, 0: 60}


def test_les_courbes_finissent_a_droite() -> None:
    echelle = Scale(0, 300, 4, 2, 8)
    grille = lines([("accent", [300, 300, 0]), ("station", [0, 0, 0, 0])], echelle, False)
    # 3 tranches sur 8 : de x = 5 à x = 7 ; 4 tranches : de x = 4 à x = 7.
    assert chars(grille) == ["┈┈⠈⡇", "┈┈⣀⣸"]
    assert [c.fg for c in grille[1]] == ["trait", "trait", "station", "accent"]  # accent devant
    assert all(c.bg == "cadre" for rangee in grille for c in rangee)


def test_le_fond_sous_la_courbe_choisie() -> None:
    echelle = Scale(0, 400, 3, 4, 6)
    grille = lines([("accent", [400] * 6)], echelle, True)
    assert [c.bg for c in grille[0]] == ["cadre"] * 3
    assert all(c.bg == "cadre_clair" for rangee in grille[1:] for c in rangee)
    assert grille[0][0] == Cell("⠉", "accent", "cadre")
    # La courbe choisie ne couvre que la dernière colonne : le fond n'est coloré que sous elle.
    court = lines([("accent", [400] * 2), ("station", [0] * 6)], echelle, True)
    assert [[c.bg for c in rangee] for rangee in court[1:3]] == [
        ["cadre", "cadre", "cadre_clair"]
    ] * 2
    assert chars(court) == ["┈┈⠉", "┈┈ ", "┈┈ ", "⣀⣀⣀"]


def test_un_seul_prix_est_un_point() -> None:
    grille = lines([("accent", [100])], Scale(0, 200, 2, 1, 4), False)
    assert sum(c.char not in " ┈" for c in grille[0]) == 1 and grille[0][1].fg == "accent"


def test_les_bougies() -> None:
    echelle = Scale(0, 400, 2, 4, 4)
    monte = Slice(first=100, high=400, low=0, last=300, delivered=0)
    baisse = Slice(first=300, high=300, low=100, last=100, delivered=0)
    grille = candles((monte, monte, baisse, baisse), echelle)
    assert chars(grille) == ["██", "██", "██", "│┈"]
    assert grille[0][0].fg == "succes" and grille[1][1].fg == "alerte"


def test_les_livraisons() -> None:
    echelle = Scale(0, 100, 4, 1, 4)
    livre = (Slice(1, 1, 1, 1, 0), Slice(1, 1, 1, 1, 8), Slice(1, 1, 1, 1, 1), Slice(1, 1, 1, 1, 3))
    assert deliveries(livre, echelle) == " █▁▃"
    assert deliveries(plat(1, 1), echelle) == "    "


def test_moyennes_entieres_et_variations_sur_toute_la_periode() -> None:
    assert moving_average([1, 2]) == (1, 1)
    assert change_percent(plat(1000, 2000, 1990)) == 99
    with pytest.raises(ValueError):
        gap(plat(1, 2), plat(1))


def test_des_graduations_rondes() -> None:
    assert Scale(0, 3, 1, 4, 2).marks() == {3: 0}  # au plus fin, tous les dixièmes
    assert Scale(0, 6000, 1, 8, 2).marks() == {7: 0, 5: 2000, 2: 4000, 0: 6000}
    assert Scale(0, 2000, 1, 8, 2).marks() == {7: 0, 5: 500, 3: 1000, 1: 1500, 0: 2000}
    assert Scale(0, 550, 1, 8, 2).marks() == {7: 0, 6: 100, 4: 200, 3: 300, 2: 400, 0: 500}
    assert Scale(0, 199, 1, 8, 2).marks() == {7: 0, 5: 50, 3: 100, 1: 150}


def test_un_trait_pale_seulement_aux_graduations() -> None:
    grille = lines([("accent", [100, 100])], Scale(0, 100, 1, 8, 2), False)
    assert chars(grille) == ["⠉", "┈", " ", "┈", "┈", " ", "┈", "┈"]


def test_le_fond_commence_sous_la_courbe() -> None:
    grille = lines([("accent", [200] * 6)], Scale(0, 400, 3, 4, 6), True)
    assert [rangee[0].bg for rangee in grille] == ["cadre", "cadre", "cadre_clair", "cadre_clair"]


def test_une_bougie_de_trois_tranches() -> None:
    tranches = (
        Slice(first=200, high=500, low=150, last=300, delivered=0),
        Slice(first=300, high=700, low=300, last=650, delivered=0),
        Slice(first=650, high=650, low=500, last=600, delivered=0),
    )
    grille = candles(tranches, Scale(0, 1000, 1, 8, 3))
    # Du plus haut (700, ligne 2) au plus bas (150, ligne 6) ; le corps de 200 à 600.
    assert chars(grille) == ["┈", "┈", "│", "█", "█", "█", "█", "┈"]
    assert grille[2][0].fg == "succes"
    egal = candles(plat(500, 500, 500), Scale(0, 1000, 1, 8, 3))
    assert {c.fg for rangee in egal for c in rangee} == {"succes", "trait"}


def test_aucune_livraison_sans_historique() -> None:
    assert deliveries((), Scale(0, 100, 3, 1, 4)) == "   "
