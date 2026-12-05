"""Tests des cadres de l'onglet Marché (docs/designs/niveau-2-j1-commerce.md, plan détaillé,
point 7)."""

import msgspec

from fourx.clients.frames import ATTENTE
from fourx.clients.market import Draft
from fourx.clients.market_view import texte_echange, texte_marche, texte_soute
from fourx.clients.model import ClientModel
from fourx.schema.actors import Activity
from fourx.schema.observation import Observation
from fourx.schema.protocol import PROTOCOL_VERSION, TickUpdate
from fourx.schema.results import RefusalCode
from tests.aide_observation import ACTEUR, navire, observation
from tests.clients.test_market import marche
from tests.clients.test_model import resultat


def modele_de(obs: Observation) -> ClientModel:
    modele = ClientModel(ACTEUR)
    modele.on_update(TickUpdate(protocol_version=PROTOCOL_VERSION, observation=obs))
    return modele


def test_avant_le_premier_tick() -> None:
    for modele in (ClientModel(ACTEUR), modele_de(observation(()))):
        assert texte_marche(modele, Draft(), False).plain == ATTENTE
        assert texte_soute(modele).plain == ATTENTE
        assert texte_echange(modele, Draft()).plain == ATTENTE


def test_le_marche_station_par_station() -> None:
    modele = modele_de(marche(cargo=(0, 100)))
    assert texte_marche(modele, Draft(item_id=2), False).plain.splitlines() == [
        "Chercher : /",
        "",
        "   ore_a       ¤  10 à 15",
        " ▸ ore_b       ¤  15 à 22,50",
        "",
        "ore_b dans les stations, de la plus proche à la plus lointaine",
        "",
        "station_1   tu es ici",
        "  prix   ¤  15   prix habituel",
        "  stock  ██████████░░░░░░░░░░ 8 000",
        "  tes 100 ore_b y rapporteraient ¤  1 345 après taxe",
        "",
        "station_2   ↦  2 sauts   ◔  1 min",
        "  prix   ¤  22,50   plus haut que d'habitude ici",
        "  stock  ░░░░░░░░░░░░░░░░░░░░ 0",
        "  tes 100 ore_b y rapporteraient ¤  2 020 après taxe",
    ]


def test_le_marche_sans_cet_objet_en_soute_et_en_route() -> None:
    part = navire(system=1, activity=Activity.EN_ROUTE, route=(2,))
    modele = modele_de(msgspec.structs.replace(marche(), own_ships=(part,)))
    texte = texte_marche(modele, Draft(text="ore_a"), True).plain
    assert texte.startswith("Chercher : ore_a▏\n\n ▸ ore_a")
    assert "rapporteraient" not in texte and "tu es ici" not in texte
    vide = texte_marche(modele, Draft(text="zzz"), False).plain
    assert vide == "Chercher : zzz\n\naucun objet de ce nom"


def test_la_soute() -> None:
    assert texte_soute(modele_de(marche(cargo=(0, 250)))).plain.splitlines() == [
        "◫  250 / 1 000",
        "",
        "ore_b   █████░░░░░░░░░░░░░░░ 250",
    ]


def test_echanger() -> None:
    modele = modele_de(marche(cargo=(600, 400)))
    vente = Draft(quantities={1: 600})
    assert texte_echange(modele, vente).plain.splitlines() == [
        "À station_1 :  vendre  acheter ",
        "",
        "▸ ore_a  ◂    600 ▸  tu gardes 0",
        "  ore_b  ◂      0 ▸  tu gardes 400",
        "",
        "Tu recevras ¤  7 998 après taxe",
    ]
    achat = texte_echange(modele, Draft(item_id=2, buying=True)).plain.splitlines()
    assert achat[2:] == ["▸ ore_b  ◂      0 ▸  il en reste 8 000", "", "Tu paieras ¤  0"]
    assert all(len(ligne) <= 43 for ligne in achat)


def test_echanger_rien_a_echanger() -> None:
    modele = modele_de(marche(((0, 0), (0, 0))))
    assert "ta soute est vide" in texte_echange(modele, Draft()).plain
    assert "la station n'a rien à vendre" in texte_echange(modele, Draft(buying=True)).plain
    loin = texte_echange(modele_de(marche(systeme=2)), Draft()).plain
    assert loin == "Va dans une station pour vendre ou acheter."


def test_le_dernier_refus_reste_visible() -> None:
    modele = modele_de(marche(cargo=(5, 0)))
    modele.trade(Draft(quantities={1: 5}).orders(marche(cargo=(5, 0))))
    refus = msgspec.structs.replace(
        marche(cargo=(5, 0)), results=(resultat(1, RefusalCode.NO_ACTION_LEFT),)
    )
    modele.on_update(TickUpdate(protocol_version=PROTOCOL_VERSION, observation=refus))
    assert texte_echange(modele, Draft()).plain.endswith(
        "t7 ordre « vendre 5 ore_a » : refusé : plus d'action disponible ce tick"
    )
