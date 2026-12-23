"""Tests de l'écran de station et des cadres du système, du hangar et de la soute
(docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7 ; plan détaillé, point 8 septies ;
maquettes carte-j1a1.png, station-marche-j1a1.png et station-hangar-j1a1.png)."""

import msgspec

from fourx.clients.frames import ATTENTE, Etat
from fourx.clients.hangar_view import texte_hangar, texte_soute, texte_transferer
from fourx.clients.market import Transfert
from fourx.clients.model import ClientModel
from fourx.clients.station_view import texte_station
from fourx.clients.system_view import texte_systeme
from fourx.schema.actors import Activity
from fourx.schema.orders import Direction, Side
from tests.aide_observation import ACTEUR, navire, observation
from tests.clients.test_market import marche
from tests.clients.test_market_view import etat_de, ordre


def test_avant_le_premier_tick_ou_loin_d_un_quai() -> None:
    for etat in (Etat(model=ClientModel(ACTEUR)), etat_de(marche())):
        assert texte_station(etat).plain == ATTENTE
        assert texte_hangar(etat).plain == ATTENTE
        assert texte_transferer(etat).plain == ATTENTE
    assert texte_systeme(Etat(model=ClientModel(ACTEUR))).plain == ATTENTE
    assert texte_soute(Etat(model=ClientModel(ACTEUR))).plain == ATTENTE


def test_le_systeme_dit_ce_qu_il_contient_et_ce_qu_on_y_fait() -> None:
    etat = etat_de(observation((navire(system=2),)))
    assert texte_systeme(etat).plain.splitlines() == [
        "Dans ce système : 1",
        "∴ ore_a   20 000  gisement",
        "   à miner : ore_a",
        "",
        "Ici : miner ore_a",
    ]
    a_quai = etat_de(observation((navire(system=1, docked=1),)))
    assert texte_systeme(a_quai).plain.splitlines()[2:] == [
        "   marché, hangar · à quai",
        "",
        "Ici : quitter le quai",
    ]
    vide = msgspec.structs.replace(observation((navire(system=2),)), deposits=())
    assert texte_systeme(etat_de(vide)).plain.splitlines() == [
        "Dans ce système : 0",
        "aucun site dans system_2",
        "",
        "Ici : rien",
    ]
    en_route = navire(system=1, activity=Activity.EN_ROUTE, route=(2,))
    assert "en route" in texte_systeme(etat_de(observation((en_route,)))).plain


def test_la_station_ses_services_son_hangar_et_tes_ordres() -> None:
    obs = msgspec.structs.replace(
        marche(amarre=1, hangar=(5, 7)),
        own_orders=(
            ordre(4, 1, 1, Side.BUY, 1406),
            ordre(5, 1, 1, Side.BUY, 1300),
            ordre(6, 1, 2, Side.SELL, 1600),
            ordre(7, 2, 2, Side.SELL, 1600),
        ),
    )
    etat = etat_de(obs, onglet="station", service="hangar")
    assert texte_station(etat).plain.splitlines() == [
        "system_1 · à quai",
        "",
        "Services  s suivant",
        "  Marché",
        "    acheter, vendre",
        "▸ Hangar et soute",
        "    ranger, charger",
        "",
        "  d'autres services",
        "  viendront",
        "",
        "  Quitter le quai",
        "    vers la carte",
        "",
        "Ton hangar ici",
        "◫  12",
        "",
        "Tes ordres ici",
        "2 achats · 1 vente en cours",
    ]
    rien = etat_de(marche(amarre=1), onglet="station")
    assert texte_station(rien).plain.splitlines()[-1] == "aucun"
    # Cadre actif : la marque suit l'action choisie, et non le service ouvert.
    etat.zone, etat.action_station = "station", 2
    lignes = texte_station(etat).plain.splitlines()
    assert [ligne for ligne in lignes if ligne.startswith("▸")] == ["▸ Quitter le quai"]


def test_le_hangar_ici_et_ce_qu_un_achat_vient_d_y_livrer() -> None:
    etat = etat_de(marche(amarre=1, hangar=(0, 40)), onglet="station", service="hangar")
    assert texte_hangar(etat).plain.splitlines() == [
        "  objet       quantité         ◫",
        "  ore_b             40        40",
        "",
        "◫  40 gratuit",
        "",
        "Le hangar garde ce que tu achètes ici ; tu le charges dans ta soute.",
    ]
    etat.model.delivered = (2, 40)
    assert "ore_b : 40 nouveau, livré par un achat" in texte_hangar(etat).plain
    vide = etat_de(marche(amarre=1), onglet="station", service="hangar")
    assert texte_hangar(vide).plain.splitlines()[1] == "  vide"


def test_transferer_dit_le_maximum_et_ce_qui_restera() -> None:
    obs = marche(amarre=1, hangar=(0, 40), cargo=(25, 0), capacite=60)
    etat = etat_de(obs, onglet="station", service="hangar")
    etat.transfert = Transfert(item_id=2, quantity=10)
    assert texte_transferer(etat).plain.splitlines() == [
        "ore_b",
        "",
        " → charger ",
        " ← décharger ",
        "",
        "quantité",
        "  ◂ 10 ▸",
        "  au plus 35",
        "",
        "après :",
        "hangar 30",
        "soute  ◫  35 / 60",
    ]
    etat.transfert = Transfert(item_id=2, quantity=35)
    assert texte_transferer(etat).plain.splitlines()[-1] == "soute  ◫  60 / 60  pleine"
    etat.transfert = Transfert(item_id=1, direction=Direction.UNLOAD, quantity=5)
    assert texte_transferer(etat).plain.splitlines()[7:] == [
        "  au plus 25",
        "",
        "après :",
        "hangar 5",
        "soute  ◫  20 / 60",
    ]


def test_la_soute_et_sa_barre() -> None:
    etat = etat_de(
        marche(amarre=1, cargo=(25, 0), capacite=100),
        onglet="station",
        service="hangar",
        zone="soute",
    )
    assert texte_soute(etat).plain.splitlines() == [
        "  objet   quantité      ◫",
        "▸ ore_a         25     25",
        "",
        "◫  25 / 100",
        "█████░░░░░░░░░░░░░░░",
    ]
