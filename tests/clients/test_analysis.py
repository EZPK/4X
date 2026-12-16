"""Tests de la fenêtre d'analyse des prix (docs/designs/niveau-2-j1-commerce.md, Technical Plan,
point 7 ; plan détaillé, points 8 et 8 sexies). Deux stations : station_1 dans system_1,
station_2 dans system_3."""

from fourx.clients.analysis import OUTILS, Analysis, texte_analyse
from fourx.clients.frames import ATTENTE
from fourx.clients.model import ClientModel
from fourx.clients.price_history import Period
from tests.aide_observation import ACTEUR, observation
from tests.clients.test_market import marche
from tests.clients.test_market_view import modele_de


def test_haut_et_bas_changent_de_station_en_boucle() -> None:
    modele = modele_de(marche())
    analyse = Analysis(station_id=1)
    analyse.key(modele, 1, "down")
    assert analyse.station_id == 2
    analyse.key(modele, 1, "down")
    assert analyse.station_id == 1
    analyse.key(modele, 1, "up")
    assert analyse.station_id == 2


def test_la_semaine_reste_grisee_sans_historique() -> None:
    modele = modele_de(marche())
    analyse = Analysis(station_id=1)
    assert not modele.prices.week_available()
    analyse.key(modele, 1, "right")
    assert analyse.period is Period.DAY


def test_o_passe_a_l_outil_suivant_en_boucle() -> None:
    modele = modele_de(marche())
    analyse = Analysis(station_id=1)
    for rang in range(1, len(OUTILS) + 1):
        analyse.key(modele, 1, "o")
        assert analyse.tool == rang % len(OUTILS)


def test_en_attente_sans_observation_ni_vaisseau() -> None:
    analyse = Analysis(station_id=1)
    assert texte_analyse(ClientModel(ACTEUR), analyse, 1).plain == ATTENTE
    assert texte_analyse(modele_de(observation(())), analyse, 1).plain == ATTENTE


def test_chaque_outil_affiche_les_stations_et_les_extremes() -> None:
    modele = modele_de(marche())
    for outil in range(len(OUTILS)):
        texte = texte_analyse(modele, Analysis(station_id=1, tool=outil), 1).plain
        assert "◂ choisie" in texte
        assert f"outil : {OUTILS[outil]}" in texte
        assert "plus bas" in texte and "plus haut" in texte
    ecart = texte_analyse(
        modele, Analysis(station_id=1, tool=OUTILS.index("écart entre stations")), 1
    )
    assert "outil : écart entre stations : station_1 − station_2" in ecart.plain
