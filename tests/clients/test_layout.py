"""Tests de la disposition des écrans (docs/designs/niveau-2-j1-commerce.md, Technical Plan,
point 7, « une liste de cadres » ; plan détaillé, point 8 septies)."""

import pytest

from fourx.clients.layout import SCREENS, ZONES, Frame, names, place

CORPS = (120, 32)  # une fenêtre de 120 × 36, moins les deux barres


@pytest.mark.parametrize(
    ("cadre", "attendu"),
    [
        (Frame("a", 3, 4, 10, 5), (3, 4, 10, 5)),
        (Frame("a", 3, 4, 1, 1), (3, 4, 1, 1)),  # une seule case
        (Frame("a", -37, 2, 37, 14), (83, 2, 37, 14)),  # colonne depuis le bord droit
        (Frame("a", 0, -8, 40, 8), (0, 24, 40, 8)),  # ligne depuis le bas
        (Frame("a", 31, 1, 0, 14), (31, 1, 89, 14)),  # largeur nulle : jusqu'au bord
        (Frame("a", 0, 0, -38, 0), (0, 0, 82, 32)),  # moins 38 colonnes, toute la hauteur
        (Frame("a", 25, 10, 0, -2), (25, 10, 95, 20)),
        (Frame("a", 119, 31, -5, -5), (119, 31, 0, 0)),  # jamais négative
    ],
)
def test_la_place_d_un_cadre(cadre: Frame, attendu: tuple[int, int, int, int]) -> None:
    assert place(cadre, *CORPS) == attendu


def test_les_cadres_d_un_ecran_tiennent_dans_le_corps_sans_se_chevaucher() -> None:
    for largeur, hauteur in (CORPS, (160, 50)):
        for ecran, cadres in SCREENS.items():
            cases: set[tuple[int, int]] = set()
            for cadre in cadres:
                x, y, w, h = place(cadre, largeur, hauteur)
                assert w > 0 and h > 0, (ecran, cadre.name)
                assert x + w <= largeur and y + h <= hauteur, (ecran, cadre.name)
                siennes = {(x + i, y + j) for i in range(w) for j in range(h)}
                assert not cases & siennes, (ecran, cadre.name)
                cases |= siennes


def test_les_cadres_qui_recoivent_les_touches_sont_sur_leur_ecran() -> None:
    assert list(ZONES) == list(SCREENS)
    for ecran, zones in ZONES.items():
        assert zones and set(zones) <= {cadre.name for cadre in SCREENS[ecran]}, ecran


def test_les_ecrans_et_leurs_cadres() -> None:
    assert list(SCREENS) == ["carte", "marche", "station-marche", "station-hangar"]
    assert names() == (
        "carte",
        "systeme",
        "stations",
        "titre",
        "objets",
        "stations-objet",
        "carnet",
        "si-tu-vas",
        "station",
        "nouvel-ordre",
        "ordres-ici",
        "hangar",
        "transferer",
        "soute",
    )
