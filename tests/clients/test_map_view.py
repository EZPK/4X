"""Tests de fourx.clients.map_view (docs/designs/niveau-2-m1-noyau.md, Technical Plan, point 7 ter,
vue de la carte ; docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 8 septies, et
maquette carte-j1a1.png). Symboles simples (conftest.py) : ◆ pour un système, ▲ pour le
vaisseau.

Carte de tests/aide_observation.py : chaîne system_1 – system_2 – system_3, la station dans
system_1 ; jump_ticks 5. Les positions sont fixées à la main : system_1 en (0,1 ; 0,4),
system_2 en (0,4 ; 0,4), system_3 en (0,7 ; 0,4). Sur une carte de 70 × 23 au zoom 1, une
colonne vaut x × 70 et une ligne y × 23 : les boîtes ont leur coin en haut à gauche en (7, 9),
(28, 9) et (49, 9) ; les losanges, deux cases plus à droite, en (9, 9), (30, 9) et (51, 9), et
leur centre en points Braille (2 × 4 par case) en (19, 38), (61, 38) et (103, 38).
"""

import msgspec
import pytest

from fourx.clients.braille import Cell
from fourx.clients.map_view import (
    VIDE,
    ZOOMS,
    View,
    _cases_du_trait,
    _centre_du_cadre,
    _Grille,
    anchor,
    center_on,
    in_range,
    initial_view,
    pan,
    render,
    role_du_systeme,
    ship_position,
    system_at,
    to_cells,
    zoom,
)
from fourx.clients.model import ClientModel
from fourx.schema.actors import Activity
from fourx.schema.observation import Observation, OtherShipView
from fourx.schema.protocol import PROTOCOL_VERSION, TickUpdate
from tests.aide_observation import ACTEUR, navire, observation

POSITIONS = {1: (0.1, 0.4), 2: (0.4, 0.4), 3: (0.7, 0.4)}
VUE = initial_view(70, 23)


def modele_de(obs: Observation) -> ClientModel:
    modele = ClientModel(ACTEUR)
    modele.on_update(TickUpdate(protocol_version=PROTOCOL_VERSION, observation=obs))
    return modele


def texte(grille: tuple[tuple[Cell, ...], ...], ligne: int, debut: int, fin: int) -> str:
    return "".join(c.char for c in grille[ligne][debut:fin])


def a_l_arret() -> ClientModel:
    return modele_de(observation((navire(system=1),)))


# --- Projection, zoom, déplacement


def test_projection_et_cases_d_ancrage() -> None:
    assert VUE == View(zoom_index=0, center=(0.5, 0.5), width=70, height=23)
    assert to_cells(VUE, (0.0, 0.0)) == (0.0, 0.0)  # le carré couvre toute la carte
    assert to_cells(VUE, (1.0, 1.0)) == (70.0, 23.0)
    assert to_cells(VUE, (0.5, 0.5)) == (35.0, 11.5)
    assert [anchor(VUE, POSITIONS[i]) for i in (1, 2, 3)] == [(7, 9), (28, 9), (49, 9)]


def test_zoom_autour_du_centre_et_bornes() -> None:
    assert zoom(VUE, 1, None) == View(1, (0.5, 0.5), 70, 23)
    assert zoom(VUE, -1, None) is VUE
    au_bout = View(len(ZOOMS) - 1, (0.5, 0.5), 70, 23)
    assert zoom(au_bout, 1, None) is au_bout


def test_zoom_autour_d_une_case_garde_le_point_sous_la_case() -> None:
    point = ((10.5 - 35) / 70 + 0.5, (5.5 - 11.5) / 23 + 0.5)  # centre de la case (10, 5)
    apres = zoom(VUE, 1, (10, 5))
    assert apres.zoom_index == 1
    assert to_cells(apres, point) == pytest.approx((10.5, 5.5))
    loin = zoom(View(0, (0.0, 0.0), 70, 23), 1, (0, 0))
    assert 0 <= loin.center[0] <= 1 and 0 <= loin.center[1] <= 1


def test_zoom_d_une_vue_deja_zoomee_et_decentree() -> None:
    vue = View(1, (0.3, 0.6), 70, 23)  # ×1,5
    point = ((10.5 - 35) / (70 * 1.5) + 0.3, (5.5 - 11.5) / (23 * 1.5) + 0.6)
    apres = zoom(vue, 1, (10, 5))
    assert apres.zoom_index == 2
    assert to_cells(apres, point) == pytest.approx((10.5, 5.5))


def test_pan_deplace_en_colonnes_et_en_lignes_et_reste_dans_le_carre() -> None:
    assert pan(VUE, 7, 2).center == pytest.approx((0.6, 0.5 + 2 / 23))
    assert pan(VUE, 1000, -1000).center == (1.0, 0.0)
    assert center_on(VUE, (1.4, -0.2)).center == (1.0, 0.0)
    assert center_on(VUE, (0.3, 0.6)).center == (0.3, 0.6)
    assert center_on(VUE, (0.5, 1.5)).center == (0.5, 1.0)


def test_systeme_sous_le_pointeur_le_losange_et_ses_voisines() -> None:
    assert [system_at(VUE, POSITIONS, x, 9) for x in (7, 8, 9, 10, 11)] == [None, 1, 1, 1, None]
    assert system_at(VUE, POSITIONS, 9, 10) is None
    assert system_at(VUE, POSITIONS, 9, 8) is None
    assert system_at(VUE, POSITIONS, 51, 9) == 3


def test_portee_et_position_du_vaisseau() -> None:
    obs = observation((navire(system=1),))
    assert in_range(obs, obs.own_ships[0]) == frozenset({1, 2})
    assert in_range(obs, None) == frozenset()
    assert ship_position(a_l_arret(), POSITIONS) == (0.1, 0.4)
    en_route = msgspec.structs.replace(
        navire(system=1, activity=Activity.EN_ROUTE, route=(2, 3)), ticks_to_next_jump=2
    )
    # Fraction 1 − 2 ÷ 5 = 0,6 du lien system_1 – system_2.
    position = ship_position(modele_de(observation((en_route,))), POSITIONS)
    assert position == pytest.approx((0.28, 0.4))
    assert ship_position(modele_de(observation(())), POSITIONS) is None
    assert ship_position(a_l_arret(), {2: (0.4, 0.4)}) is None
    # Une route sans être en route (un minage) : le vaisseau reste sur son système.
    mine = navire(system=1, activity=Activity.MINING, route=(2,))
    assert ship_position(modele_de(observation((mine,))), POSITIONS) == (0.1, 0.4)
    # Un lien qui monte en x et en y : (0 ; 0) → (1 ; 0,5), à la fraction 0,6.
    biais = ship_position(modele_de(observation((en_route,))), {1: (0.0, 0.0), 2: (1.0, 0.5)})
    assert biais == pytest.approx((0.6, 0.3))


def test_une_case_est_dans_la_grille() -> None:
    grille = _Grille(VUE)
    assert grille.dedans(0, 0) and grille.dedans(69, 22)
    assert not grille.dedans(70, 0) and not grille.dedans(0, 23)
    assert not grille.dedans(-1, 0) and not grille.dedans(0, -1)


# --- La grille


def test_grille_vide_sans_observation() -> None:
    grille = render(VUE, POSITIONS, ClientModel(ACTEUR), None)
    assert len(grille) == 23 and all(len(ligne) == 70 for ligne in grille)
    assert all(c == VIDE for ligne in grille for c in ligne)


def test_un_losange_par_systeme_dans_la_couleur_de_son_role() -> None:
    grille = render(VUE, POSITIONS, a_l_arret(), None)
    assert grille[9][9] == Cell("◆", "station", "fond")  # system_1 a une station
    assert grille[9][30] == Cell("◆", "texte", "fond")  # system_2, à portée
    assert grille[9][51] == Cell("◆", "texte_attenue", "fond")  # system_3, au loin
    obs = a_l_arret().observation
    assert obs is not None
    portee = frozenset({1, 2})
    assert [role_du_systeme(obs, i, portee) for i in (1, 2, 3)] == [
        "station",
        "texte",
        "texte_attenue",
    ]


def test_ni_nom_ni_gisement_ni_autre_vaisseau() -> None:
    autres = (
        OtherShipView(id=7, owner_id=2, system_id=2, capacity=100),
        OtherShipView(id=9, owner_id=3, system_id=1, capacity=100),
    )
    obs = msgspec.structs.replace(observation((navire(system=1),)), other_ships=autres)
    grille = render(View(2, (0.25, 0.4), 70, 23), POSITIONS, modele_de(obs), None)
    caracteres = {c.char for ligne in grille for c in ligne}
    assert {c for c in caracteres if not "\u2800" <= c <= "\u28ff"} == {" ", "◆", "▲"}
    assert sum(c.char == "▲" for ligne in grille for c in ligne) == 1


def test_le_vaisseau_a_l_arret_dans_les_deux_cases_a_gauche_de_son_losange() -> None:
    grille = render(VUE, POSITIONS, a_l_arret(), None)
    assert grille[9][7:10] == (
        Cell("▲", "vaisseau", "fond"),
        Cell(" ", "vaisseau", "fond"),
        Cell("◆", "station", "fond"),
    )


def test_liens_traits_fins_a_portee_points_sinon() -> None:
    grille = render(VUE, POSITIONS, a_l_arret(), None)
    # La rangée 38 des points est la rangée 2 de la ligne 9 : les points 3 et 6 de la case.
    assert grille[9][20] == Cell("⠤", "trait_fort", "fond")  # system_1 – system_2, plein
    # system_2 – system_3, un point sur trois depuis x = 61 : x = 82 (rang 21) dans la case 41,
    # à gauche ; la case 40 (x = 80 et 81, rangs 19 et 20) reste vide.
    assert grille[9][40] == VIDE
    assert grille[9][41] == Cell("⠄", "trait_faible", "fond")


def test_route_en_jaune_et_vaisseau_sur_son_lien() -> None:
    en_route = msgspec.structs.replace(
        navire(system=1, activity=Activity.EN_ROUTE, route=(2, 3)), ticks_to_next_jump=2
    )
    grille = render(VUE, POSITIONS, modele_de(observation((en_route,))), None)
    # Déjà parcouru (de system_1 au vaisseau) : le lien à portée reprend son tracé.
    assert grille[9][15] == Cell("⠤", "trait_fort", "fond")
    # Reste à parcourir (du vaisseau à system_2, puis jusqu'à system_3) : en jaune.
    assert grille[9][25] == Cell("⠤", "vaisseau", "fond")
    assert grille[9][40] == Cell("⠤", "vaisseau", "fond")  # la route couvre le lien lointain
    # Fraction 0,6 : boîte en 0,28 × 70 = 19,6, soit la colonne 19 ; losange en 21.
    assert grille[9][21] == Cell("▲", "vaisseau", "fond")
    assert grille[9][7] == VIDE  # plus de ▲ à gauche du losange de départ


def test_les_sauts_suivants_de_la_route_partent_de_leur_systeme() -> None:
    # system_3 sous system_2 : la route tourne à angle droit en system_2. Le deuxième saut part du
    # centre du losange de system_2, (61, 38) en points, et descend jusqu'à (61, 74), et non du
    # vaisseau : la colonne de droite de la case 30 est jaune entre les deux losanges.
    positions = {1: (0.1, 0.4), 2: (0.4, 0.4), 3: (0.4, 0.8)}
    en_route = msgspec.structs.replace(
        navire(system=1, activity=Activity.EN_ROUTE, route=(2, 3)), ticks_to_next_jump=2
    )
    grille = render(VUE, positions, modele_de(observation((en_route,))), None)
    for ligne in (12, 14, 16):
        assert grille[ligne][30] == Cell("⢸", "vaisseau", "fond"), ligne
    assert grille[14][25] == VIDE  # là où passerait un trait parti du vaisseau


def test_la_route_est_le_lien_lui_meme_et_non_un_second_trait() -> None:
    """Retour du propriétaire : la route ne doit pas être un second trait posé sur le lien, mais
    le lien lui-même, jaune pour ce qui reste à parcourir. Sur un lien en diagonale, toute case
    jaune est une case du trait du lien, avec les mêmes points que le lien seul."""
    positions = {1: (0.1, 0.3), 2: (0.45, 0.7), 3: (0.9, 0.9)}
    en_route = msgspec.structs.replace(
        navire(system=1, activity=Activity.EN_ROUTE, route=(2,)), ticks_to_next_jump=2
    )
    avec_route = render(VUE, positions, modele_de(observation((en_route,))), None)
    sans_route = render(VUE, positions, a_l_arret(), None)
    trait = set(
        _cases_du_trait(_centre_du_cadre(VUE, positions[1]), _centre_du_cadre(VUE, positions[2]))
    )
    jaunes = {
        (x, y)
        for y, ligne in enumerate(avec_route)
        for x, case in enumerate(ligne)
        if case.fg == "vaisseau" and case.char != "▲"
    }
    assert jaunes and jaunes <= trait
    for x, y in jaunes:
        assert avec_route[y][x].char == sans_route[y][x].char  # mêmes points que le lien
    parcourues = {
        (x, y)
        for x, y in trait
        if avec_route[y][x].fg == "trait_fort" and avec_route[y][x].char != " "
    }
    assert parcourues  # le début du lien reste blanc


def test_le_vaisseau_en_route_ne_cache_pas_un_losange() -> None:
    # Le saut vient de commencer : la case de sa fraction est le losange de départ.
    en_route = msgspec.structs.replace(
        navire(system=1, activity=Activity.EN_ROUTE, route=(2,)), ticks_to_next_jump=5
    )
    grille = render(VUE, POSITIONS, modele_de(observation((en_route,))), None)
    assert grille[9][9] == Cell("◆", "station", "fond")
    assert grille[9][10] == Cell("▲", "vaisseau", "fond")  # première case libre du trait


def test_le_systeme_survole() -> None:
    grille = render(VUE, POSITIONS, a_l_arret(), 3)
    assert grille[9][51] == Cell("◆", "fond", "accent")
    assert grille[9][30] == Cell("◆", "texte", "fond")


def test_tracer_a_partir_d_une_fraction_du_trait() -> None:
    # Un trait horizontal de 11 points, de x = 0 à x = 10, sur la rangée 0 des cases.
    # À partir de la moitié : le point 5 est le premier tracé (round(0,5 × 10) = 5).
    grille = _Grille(View(0, (0.5, 0.5), 10, 1))
    grille.tracer((0.0, 0.0), (10.0, 0.0), True, "vaisseau", 0.5)
    assert (2, 0) in grille.braille and grille.braille[(2, 0)] == (0x08, "vaisseau")  # x = 5
    assert (1, 0) not in grille.braille  # x = 2 et 3 : avant la moitié
    assert grille.braille[(5, 0)] == (0x01, "vaisseau")  # x = 10, le dernier point
    entier = _Grille(View(0, (0.5, 0.5), 10, 1))
    entier.tracer((0.0, 0.0), (10.0, 0.0), True, "vaisseau")
    assert entier.braille[(0, 0)] == (0x09, "vaisseau")  # x = 0 et 1 : tout le trait


def test_un_mot_s_ecrit_case_par_case_dans_la_grille() -> None:
    grille = _Grille(View(0, (0.5, 0.5), 4, 1))
    grille.mot(2, 0, "abc", "texte")
    assert "".join(c.char for c in grille.rendre()[0]) == "  ab"
    assert grille.occupee(2, 0) and not grille.occupee(1, 0) and grille.occupee(4, 0)


def test_la_grille_sans_vaisseau_du_joueur() -> None:
    grille = render(VUE, POSITIONS, modele_de(observation(())), None)
    assert grille[9][30].fg == "texte_attenue"  # aucun système à portée sans vaisseau
    assert not any(c.char == "▲" for ligne in grille for c in ligne)


def test_positions_manquantes_ou_inconnues() -> None:
    # system_3 n'a pas de position, et une position désigne un système inconnu (99) : ni l'un ni
    # l'autre n'est dessiné, et la route vers system_3 s'arrête à system_2.
    positions = {1: (0.1, 0.4), 2: (0.4, 0.4), 99: (0.7, 0.1)}
    en_route = msgspec.structs.replace(
        navire(system=1, activity=Activity.EN_ROUTE, route=(2, 3)), ticks_to_next_jump=2
    )
    grille = render(VUE, positions, modele_de(observation((en_route,))), None)
    assert grille[2][51] == VIDE  # là où serait le losange de 99
    assert grille[9][25] == Cell("⠤", "vaisseau", "fond")
    assert grille[9][40] == VIDE  # plus de lien ni de route vers system_3
