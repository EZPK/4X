"""Tests de l'écran rétro par le pilote de Textual, en 120 × 36 (docs/designs/niveau-2-m1-noyau.md,
Technical Plan, points 7 bis et 7 ter ; objectif 12 ; plan détaillé, points 23 quinquies et
23 nonies). L'aide s'ouvre au lancement : les tests la ferment avant d'agir, sauf ceux de l'aide.

Les observations sont fabriquées, à des ticks éloignés : la carte de tests/aide_observation.py
(chaîne system_1 – system_2 – system_3, S1 dans system_1, ore_a dans system_2, ore_b dans
system_3), et un monde généré de 12 systèmes pour la lisibilité de chaque état du vaisseau.
"""

import asyncio
from collections.abc import Awaitable, Callable
from pathlib import Path

import msgspec
import pytest
from textual import events
from textual.pilot import Pilot
from textual.widgets import Static

from fourx.clients.frames import (
    ATTENTE,
    MapCanvas,
    barre,
    destinations,
    texte_barre,
    texte_bulle,
    texte_destinations,
    texte_en_cours,
    texte_historique,
    texte_stations,
    texte_touches,
    texte_vaisseau,
)
from fourx.clients.map_view import ZOOMS, anchor, ship_position, to_cells
from fourx.clients.market import market_order
from fourx.clients.model import ClientModel
from fourx.clients.palette import PALETTE
from fourx.clients.texts import prix_affiches
from fourx.clients.textual_app import (
    AIDE,
    AIDE_ACHAT,
    AIDE_DEV,
    AIDE_LISTE,
    AIDE_MARCHE,
    AIDE_OUVERTE,
    AIDE_VENTE,
    QUITTER,
    FourxApp,
    message_petite_fenetre,
)
from fourx.clients.units import duration
from fourx.schema.actors import Activity, ActorKind
from fourx.schema.events import Arrived, Event, OrderFilled, Payload
from fourx.schema.ids import OrderId
from fourx.schema.market import Holder
from fourx.schema.observation import Observation, SystemView
from fourx.schema.orders import Command, Mine, Move, OrderCategory, Side
from fourx.schema.protocol import PROTOCOL_VERSION, SubmitOrders, TickUpdate
from fourx.schema.results import OrderResult, RefusalCode
from fourx.schema.visibility import Visibility
from fourx.server.game import Game
from fourx.server.tunables_loader import load_tunables
from tests.aide_observation import ACTEUR, avec_stations, carnets, navire, observation

TAILLE = (120, 36)


class ConnexionFactice:
    """Point de connexion de test : garde les messages soumis, rend les mises à jour en file."""

    def __init__(self) -> None:
        self.soumis: list[SubmitOrders] = []
        self.file: asyncio.Queue[TickUpdate] = asyncio.Queue()

    def submit(self, message: SubmitOrders) -> None:
        self.soumis.append(message)

    async def next_update(self) -> TickUpdate:
        return await self.file.get()


def mise_a_jour(obs: Observation) -> TickUpdate:
    return TickUpdate(protocol_version=PROTOCOL_VERSION, observation=obs)


def evenement(charge: Payload) -> Event:
    return Event(
        tick=840,
        seq=0,
        event_schema_version=0,
        rules_version="r",
        actor_id=ACTEUR,
        actor_kind=ActorKind.HUMAN,
        policy_id=None,
        policy_version=None,
        causation_id=None,
        visibility=Visibility.PRIVATE,
        payload=charge,
    )


def resultat(numero: int, refus: RefusalCode | None = None) -> OrderResult:
    return OrderResult(
        recipient_actor_id=ACTEUR,
        order_id=OrderId(actor_id=ACTEUR, tick=840, number=numero),
        accepted=refus is None,
        refusal=refus,
        text="texte de step",
        budget_left=9,
    )


def lire(app: FourxApp, ident: str) -> str:
    return str(app.query_one(ident, Static).content)


def place(app: FourxApp, ident: str) -> tuple[int, int, int, int]:
    region = app.query_one(ident).region
    return (region.x, region.y, region.width, region.height)


def commandes(connexion: ConnexionFactice) -> list[list[Command]]:
    return [[o.command for o in m.orders] for m in connexion.soumis]


Scenario = Callable[[FourxApp, Pilot[None], ConnexionFactice], Awaitable[None]]


async def piloter(
    obs: Observation | None,
    scenario: Scenario,
    set_speed: Callable[[int | None], None] | None,
    taille: tuple[int, int],
    fermer_l_aide: bool,
) -> ConnexionFactice:
    connexion = ConnexionFactice()
    app = FourxApp(connexion, ACTEUR, set_speed, symboles_simples=True)
    async with app.run_test(size=taille) as pilot:
        if obs is not None:
            await connexion.file.put(mise_a_jour(obs))
        await pilot.pause()
        if fermer_l_aide:
            await pilot.press("escape")
        await scenario(app, pilot, connexion)
        await pilot.pause()
    return connexion


def jouer(
    obs: Observation | None,
    scenario: Scenario,
    set_speed: Callable[[int | None], None] | None = None,
    taille: tuple[int, int] = TAILLE,
    fermer_l_aide: bool = True,
) -> ConnexionFactice:
    return asyncio.run(piloter(obs, scenario, set_speed, taille, fermer_l_aide))


def a_tick(obs: Observation, tick: int) -> Observation:
    return msgspec.structs.replace(obs, tick=tick)


# --- Les touches du tableau


def test_d_ouvre_la_liste_des_destinations_et_entree_confirme() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("d")
        assert app.query_one("#destinations").display
        assert not app.query_one("#stations").display
        # La liste s'ouvre sur le système du vaisseau : rien n'y est conseillé.
        assert lire(app, "#destinations").startswith("system_1 : ↦  0 sauts")
        assert AIDE_LISTE in lire(app, "#barre")
        await pilot.press("down", "down", "down", "up")
        assert lire(app, "#destinations").splitlines()[0] == ("system_2 : ↦  1 saut   ◔  1 min")
        await pilot.press("enter")
        assert not app.query_one("#destinations").display
        assert app.query_one("#stations").display

    connexion = jouer(a_tick(observation((navire(system=1),)), 2400), scenario)
    assert commandes(connexion) == [[Move(ship_id=1, target_system_id=2)]]
    ordre = connexion.soumis[0].orders[0]
    assert ordre.number == 1 and ordre.actor_id == ACTEUR
    assert ordre.category is OrderCategory.PLAYER


def test_echap_annule_la_liste_et_les_bornes_de_la_liste() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("d", "up", "up")
        assert "> [1] system_1" in lire(app, "#destinations")
        await pilot.press("down", "down", "down", "down")
        assert "> [3] system_3" in lire(app, "#destinations")
        await pilot.press("y")
        assert AIDE_LISTE in lire(app, "#barre")
        await pilot.press("escape")
        assert not app.query_one("#destinations").display

    assert jouer(observation((navire(system=1),)), scenario).soumis == []


def test_m_avec_un_gisement_demande_confirmation() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("m")
        assert "miner ore_b dans system_3 ? Entrée confirmer · Échap annuler" in lire(app, "#barre")
        await pilot.press("y")
        assert "Entrée confirmer le minage · Échap annuler" in lire(app, "#barre")
        await pilot.press("escape", "m", "enter")

    connexion = jouer(observation((navire(system=3),)), scenario)
    assert commandes(connexion) == [[Mine(ship_id=1, ore_id=2)]]


def test_m_sans_gisement_choisit_le_minerai() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("m")
        assert "pas de gisement ici : quel minerai ? a ou b (Échap annule)" in lire(app, "#barre")
        await pilot.press("y")
        assert "quel minerai ? a ou b (Échap annule)" in lire(app, "#barre")
        await pilot.press("a", "m", "b", "m", "escape")

    connexion = jouer(observation((navire(system=1),)), scenario)
    assert commandes(connexion) == [[Mine(ship_id=1, ore_id=1)], [Mine(ship_id=1, ore_id=2)]]


def test_v_ouvre_le_marche_sans_rien_vendre() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("v")
        assert app.query_one("#marche").display and not app.query_one("#carte").display

    assert jouer(observation((navire(system=1, cargo=(30, 70)),)), scenario).soumis == []


def test_q_demande_confirmation_puis_quitte() -> None:
    sorties: list[bool] = []

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("q")
        assert QUITTER in lire(app, "#barre")
        await pilot.press("y")
        assert QUITTER in lire(app, "#barre")
        await pilot.press("escape")
        assert QUITTER not in lire(app, "#barre")
        sorties.append(app.is_running)
        await pilot.press("q", "enter")
        await pilot.pause()
        sorties.append(app.is_running)

    jouer(observation((navire(system=1),)), scenario)
    assert sorties == [True, False]


def test_quitter_avant_le_premier_tick() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert lire(app, "#vaisseau") == ATTENTE
        await pilot.press("d", "m")
        assert "en attente du premier tick" in lire(app, "#barre")
        await pilot.press("q", "enter")

    assert jouer(None, scenario).soumis == []


def test_entree_acquitte_l_alerte_sans_rien_confirmer() -> None:
    arrive = observation(
        (navire(system=3),), tick=840, evenements=(evenement(Arrived(ship_id=1, system_id=3)),)
    )

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert lire(app, "#en-cours").splitlines() == [
            "arrivée : system_3",
            "Entrée : acquitter",
        ]
        await pilot.press("m", "enter")
        assert "arrivée" not in lire(app, "#en-cours")
        assert "t840 arrivée : system_3" in lire(app, "#historique")
        await pilot.press("enter")

    connexion = jouer(arrive, scenario)
    assert commandes(connexion) == [[Mine(ship_id=1, ore_id=2)]]


def test_touche_sans_effet_ligne_d_aide() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("p")
        assert AIDE in lire(app, "#barre") and "dev" not in lire(app, "#barre")
        await pilot.press("space", "a", "r")
        assert AIDE in lire(app, "#barre")

    assert jouer(observation((navire(system=1),)), scenario).soumis == []


def test_un_refus_traduit_dans_l_historique() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        await pilot.press("m", "b")
        refuse = observation(
            (navire(system=1),),
            tick=5000,
            resultats=(resultat(1, RefusalCode.NO_DEPOSIT_FOR_ORE),),
        )
        await connexion.file.put(mise_a_jour(refuse))
        await pilot.pause()
        assert (
            "t5000 ordre « miner ore_b » : refusé : pas de gisement de ore_b ici ; le plus proche "
            "est dans system_3 (2 sauts)"
        ) in lire(app, "#historique").replace("\n", " ")
        assert "ordre envoyé : aucun" in lire(app, "#vaisseau")

    jouer(observation((navire(system=1),)), scenario)


# --- L'onglet Marché (niveau 2 de J1, plan détaillé, point 7)


def test_les_onglets() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        carte = ("#carte", "#vaisseau", "#stations", "#historique")
        marche = ("#marche", "#soute", "#echange")
        for touche, ouverts, fermes in (
            ("2", marche, carte),
            ("1", carte, marche),
            ("é", marche, carte),
            ("ampersand", carte, marche),
        ):
            await pilot.press(touche)
            assert all(app.query_one(ident).display for ident in ouverts), touche
            assert not any(app.query_one(ident).display for ident in fermes), touche
            assert app.query_one("#en-cours").display
        await pilot.press("2")
        assert place(app, "#marche") == (0, 2, 72, 33)
        assert place(app, "#soute") == (73, 7, 47, 8)
        assert place(app, "#echange") == (73, 15, 47, 20)
        await pilot.press("d", "m", "v", "z")
        assert AIDE_MARCHE in lire(app, "#barre") and app.saisie is None
        await pilot.press("q")
        assert QUITTER in lire(app, "#barre")

    assert jouer(observation((navire(system=1),)), scenario).soumis == []


def test_le_marche_avant_le_premier_tick() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("2", "slash")
        assert lire(app, "#marche") == lire(app, "#soute") == lire(app, "#echange") == ATTENTE
        assert "en attente du premier tick" in lire(app, "#barre") and app.saisie is None

    jouer(None, scenario)


def test_dans_la_recherche_les_lettres_ne_commandent_rien() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("2", "slash", *"ore_bq1")
        assert app.brouillon.text == "ore_bq1" and app.onglet == "marche"
        await pilot.press("backspace", "backspace", "home")
        assert app.brouillon.text == "ore_b" and app.brouillon.item_id == 2
        assert lire(app, "#marche").startswith("Chercher : ore_b▏")
        await pilot.press("enter")
        assert app.saisie is None
        assert lire(app, "#marche").startswith("Chercher : ore_b\n")
        await pilot.press("colon", "escape")
        assert app.saisie is None and app.brouillon.text == "ore_b"

    assert jouer(observation((navire(system=1, cargo=(9, 9)),)), scenario).soumis == []


def test_vendre_deux_objets_a_la_suite_et_garder_le_reste() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        await pilot.press("2", "enter")
        assert "choisis d'abord une quantité" in lire(app, "#barre")
        await pilot.press("right", "right")
        assert app.brouillon.quantities == {1: 200}
        await pilot.press("left", "down", "end")
        assert app.brouillon.quantities == {1: 100, 2: 250}
        await pilot.press("right")
        assert AIDE_VENTE in lire(app, "#barre")
        await pilot.press("home", "end", "enter")
        assert app.brouillon.quantities == {}
        assert "Ordre envoyé : vendre 100 ore_a" in lire(app, "#en-cours")
        vendu = observation(
            (navire(system=1, cargo=(200, 250), capacity=1000, docked=1),),
            resultats=(resultat(1),),
        )
        await connexion.file.put(mise_a_jour(vendu))
        await pilot.pause()

    plein = observation((navire(system=1, cargo=(300, 250), capacity=1000, docked=1),))
    assert commandes(jouer(plein, scenario)) == [
        [market_order(plein, 1, 1, 100, Side.SELL)],
        [market_order(plein, 1, 2, 250, Side.SELL)],
    ]


def test_acheter() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("2", "tab", "down", "end", "right")
        assert AIDE_ACHAT in lire(app, "#barre")
        await pilot.press("up", "enter")

    obs = observation((navire(system=1, docked=1),), solde=600)
    stations = (msgspec.structs.replace(obs.stations[0], stocks=(500, 500)),)
    obs = msgspec.structs.replace(
        obs, stations=stations, books=carnets(stations, obs.public_tunables)
    )
    assert commandes(jouer(obs, scenario)) == [[market_order(obs, 1, 2, 40, Side.BUY)]]


def test_loin_d_une_station_rien_ne_s_echange() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("2", "down", "end")
        assert "va dans une station" in lire(app, "#barre")
        assert app.brouillon.item_id == 2 and app.brouillon.quantities == {}
        await pilot.press("enter")

    assert jouer(observation((navire(system=2, cargo=(9, 9)),)), scenario).soumis == []


def test_une_quantite_devenue_impossible_est_reduite_au_tick_suivant() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        await pilot.press("2", "end")
        assert app.brouillon.quantities == {1: 90}
        await connexion.file.put(mise_a_jour(observation((navire(system=1, cargo=(20, 0)),))))
        await pilot.pause()
        assert app.brouillon.quantities == {1: 20}

    jouer(observation((navire(system=1, cargo=(90, 0)),)), scenario)


def test_la_fenetre_d_analyse() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        for tick in range(2, 400, 50):
            suivante = observation((navire(system=1),), tick=tick)
            await connexion.file.put(mise_a_jour(suivante))
            await pilot.pause()
        await pilot.press("2", "down", "g")
        assert app.saisie == "analyse" and app.query_one("#analyse").display
        assert place(app, "#analyse") == (16, 3, 88, 30)
        texte = lire(app, "#analyse")
        assert texte.splitlines()[0].startswith("● station_1  ¤  15")
        assert "outil : courbes" in texte and "livré" in texte and "maintenant" in texte
        assert app.query_one("#analyse").border_title == "ore_b : évolution du prix"
        assert lire(app, "#touches") == " ↑↓ station · ←→ période · o outils · Échap fermer"
        await pilot.press("o", "o", "o")
        assert "outil : écart entre stations : station_1 − station_1" in lire(app, "#analyse")
        await pilot.press("o", "right", "down", "up")
        assert app.analyse.tool == 0 and app.analyse.period.name == "DAY"
        await pilot.press("escape")
        assert app.saisie is None and not app.query_one("#analyse").display

    jouer(observation((navire(system=1),)), scenario)


def test_l_infobulle_d_un_objet() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("2")
        await pilot.hover("#marche", offset=(6, 4))
        await pilot.pause()
        assert app.query_one("#bulle").display
        assert lire(app, "#bulle").splitlines() == [
            "ore_b   minerai",
            "◫  1 par unité",
            "¤  15 selon la station",
        ]
        assert app.query_one("#bulle").region.height == 5
        await pilot.hover("#marche", offset=(40, 20))
        await pilot.pause()
        assert not app.query_one("#bulle").display
        await pilot.hover("#marche", offset=(6, 4))
        await pilot.press("1")
        assert not app.query_one("#bulle").display

    jouer(observation((navire(system=1),)), scenario)


# --- Mode développement


def test_vitesse_en_mode_developpement() -> None:
    appels: list[int | None] = []

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert "dev ×1" in lire(app, "#barre")
        await pilot.press("r")
        assert "déjà au palier le plus lent" in lire(app, "#barre")
        await pilot.press("a", "a")
        assert "dev ×100" in lire(app, "#barre")
        await pilot.press("a")
        assert "déjà au palier le plus rapide" in lire(app, "#barre")
        await pilot.press("r", "p")
        assert "dev pause" in lire(app, "#barre")
        await pilot.press("r")
        assert "dev pause" in lire(app, "#barre")
        await pilot.press("p")
        assert "dev ×1" in lire(app, "#barre")
        await pilot.press("y")
        assert AIDE_DEV in lire(app, "#barre")

    jouer(observation((navire(system=1),)), scenario, appels.append)
    assert appels == [10, 100, 10, None, 1]


def test_avancer_jusqu_a_la_prochaine_alerte() -> None:
    appels: list[int | None] = []
    en_route = observation((navire(system=2, activity=Activity.EN_ROUTE, route=(3,)),), tick=900)

    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        await pilot.press("space")
        assert "dev ×100 jusqu'à l'alerte" in lire(app, "#barre")
        arrive = observation(
            (navire(system=3),), tick=1300, evenements=(evenement(Arrived(ship_id=1, system_id=3)),)
        )
        await connexion.file.put(mise_a_jour(arrive))
        await pilot.pause()
        assert "dev ×1" in lire(app, "#barre")
        await pilot.press("space")
        assert "acquittez d'abord l'alerte (Entrée)" in lire(app, "#barre")
        await pilot.press("enter", "space", "r")
        assert "dev ×10" in lire(app, "#barre")
        await pilot.press("space", "a")
        assert "dev ×100" in lire(app, "#barre")
        assert "jusqu'à l'alerte" not in lire(app, "#barre")
        await pilot.press("p", "space")
        assert "dev ×100 jusqu'à l'alerte" in lire(app, "#barre")
        await pilot.press("p")
        assert "dev pause" in lire(app, "#barre")

    jouer(en_route, scenario, appels.append)
    assert appels == [100, 1, 100, 10, 100, 100, None, 100, None]


# --- Chaque état du vaisseau, sur un monde de 12 systèmes (objectif 12)


@pytest.fixture(scope="module")
def monde_12(tmp_path_factory: pytest.TempPathFactory) -> Observation:
    reglages = msgspec.structs.replace(load_tunables(), systems_min=12, systems_max=12)
    partie = Game(tmp_path_factory.mktemp("runs"), world_seed=1, tunables=reglages)
    ident = partie.create_character(ActorKind.HUMAN)
    modele = ClientModel(ident)
    partie.attach(ident, modele)
    partie.advance(1)
    partie.close()
    assert modele.observation is not None
    return msgspec.structs.replace(modele.observation, actor_id=ACTEUR)


def vaisseau_12(obs: Observation, **champs: object) -> Observation:
    ancien = obs.own_ships[0]
    return msgspec.structs.replace(
        obs, own_ships=(msgspec.structs.replace(ancien, owner_id=ACTEUR, **champs),)
    )


@pytest.mark.parametrize("etat", ["arrêt", "route", "minage"])
def test_chaque_etat_du_vaisseau_se_lit_dans_son_cadre(monde_12: Observation, etat: str) -> None:
    depart = monde_12.own_ships[0].system_id
    gisement = next(d for d in monde_12.deposits if d.system_id != depart)
    if etat == "arrêt":
        obs = vaisseau_12(monde_12)
    elif etat == "route":
        obs = vaisseau_12(
            monde_12, activity=Activity.EN_ROUTE, route=(gisement.system_id,), ticks_to_next_jump=62
        )
    else:
        obs = vaisseau_12(
            monde_12,
            system_id=gisement.system_id,
            activity=Activity.MINING,
            mining_ore_id=gisement.ore_id,
            cargo=(38, 0) if gisement.ore_id == 1 else (0, 38),
        )
    obs = a_tick(obs, 7840)

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("d", "enter")
        vaisseau = lire(app, "#vaisseau")
        navire_ = obs.own_ships[0]
        assert f"system_{navire_.system_id}" in vaisseau
        assert {"arrêt": "à l'arrêt", "route": "en route", "minage": "en minage"}[etat] in vaisseau
        if etat == "route":
            assert f"vers system_{gisement.system_id}" in vaisseau
            assert "arrivée dans ◔  4 min" in vaisseau
        if etat == "minage":
            taux = obs.public_tunables.mining_rate
            libre = navire_.capacity - 38  # 38 unités à bord
            assert f"fin dans {duration(-(-libre // taux))}" in vaisseau
        assert "ordre envoyé : déplacer vers system_" in vaisseau
        canevas = app.query_one(MapCanvas)
        for s in obs.systems:
            colonne, ligne = anchor(canevas.vue, canevas.positions[s.id])
            numero = canevas.grille[ligne + 1][colonne + 1 : colonne + 3]
            assert "".join(c.char for c in numero) == f"{s.id:>2}"  # au centre de son cadre
        stations = lire(app, "#stations-texte")
        prix = {st.id: prix_affiches(obs, st) for st in obs.stations}
        for st in obs.stations:
            assert (
                f"S{st.id} system_{st.system_id}  a ¤  {prix[st.id][0]}  b ¤  {prix[st.id][1]}"
                in stations
            )
        assert "Tick 7840" in lire(app, "#barre")

    jouer(obs, scenario)


# --- Les textes des cadres


def test_texte_vaisseau_de_chaque_etat() -> None:
    modele = ClientModel(ACTEUR)
    assert texte_vaisseau(modele).plain == ATTENTE
    modele.on_update(mise_a_jour(observation((navire(system=1, cargo=(30, 70)),))))
    assert texte_vaisseau(modele).plain.splitlines() == [
        "system_1  à l'arrêt",
        "activité  ░░░░░░░░░░░░░░░░░░░░",
        "cargaison ████████████████████ ◫  100/100",
        "ore_a 30  ore_b 70",
        "aucun trajet ni minage en cours",
        "ordre envoyé : aucun",
    ]
    en_route = msgspec.structs.replace(
        navire(system=1, activity=Activity.EN_ROUTE, route=(2, 3)), ticks_to_next_jump=2
    )
    modele.on_update(mise_a_jour(observation((en_route,))))
    modele.send(Mine(ship_id=1, ore_id=2))
    modele.send(Move(ship_id=1, target_system_id=1))
    assert texte_vaisseau(modele).plain.splitlines() == [
        "system_1  en route vers system_3",
        "saut      ████████████░░░░░░░░",  # 3 ticks sur 5 du saut en cours
        "cargaison ░░░░░░░░░░░░░░░░░░░░ ◫  0/100",
        "ore_a 0  ore_b 0",
        "arrivée dans ◔  1 min",
        "ordre envoyé : miner ore_b ; déplacer vers system_1",
    ]
    en_minage = msgspec.structs.replace(
        navire(system=3, activity=Activity.MINING, cargo=(0, 38)),
        mining_ore_id=2,
        mined_since_start=38,
    )
    modele.on_update(mise_a_jour(observation((en_minage,), stocks=(20000, 50))))
    assert texte_vaisseau(modele).plain.splitlines() == [
        "system_3  en minage de ore_b",
        "minage    ████████░░░░░░░░░░░░",  # 38 sur 38 + 50 : le stock borne le reste
        "cargaison ███████░░░░░░░░░░░░░ ◫  38/100",
        "ore_a 0  ore_b 38",
        "fin dans ◔  1 min",
        "ordre envoyé : miner ore_b ; déplacer vers system_1",  # toujours sans résultat
    ]


def test_les_barres_du_cadre_vaisseau_restent_visibles_avec_une_longue_duree() -> None:
    """Retour de la partie d'essai : une durée longue passait sur deux lignes et poussait la barre
    de la cargaison hors du cadre. Les barres viennent maintenant juste après l'état, et aucune
    ligne avant l'ordre envoyé ne dépasse les 43 colonnes du cadre."""
    en_minage = msgspec.structs.replace(
        navire(system=3, activity=Activity.MINING, cargo=(0, 125)),
        capacity=2000,
        mining_ore_id=2,
        mined_since_start=125,
    )
    modele = ClientModel(ACTEUR)
    obs = observation((en_minage,), stocks=(20000, 20000))
    obs = msgspec.structs.replace(
        obs, public_tunables=msgspec.structs.replace(obs.public_tunables, mining_rate=1)
    )
    modele.on_update(mise_a_jour(obs))
    lignes = texte_vaisseau(modele).plain.splitlines()
    assert lignes[2].endswith(" ◫  125/2000")
    assert lignes[4] == "fin dans ◔  1 h 34 min"
    assert all(len(ligne) <= 43 for ligne in lignes[:5]), lignes


def test_barre_de_progression() -> None:
    assert barre(0, 5) == "░" * 20
    assert barre(5, 5) == "█" * 20
    assert barre(1, 3) == "█" * 6 + "░" * 14
    assert barre(9, 5) == "█" * 20
    assert barre(0, 0) == "░" * 20


def test_texte_stations_prix_et_gisements() -> None:
    modele = ClientModel(ACTEUR)
    assert texte_stations(modele).plain == ATTENTE
    modele.on_update(mise_a_jour(observation((navire(system=1),), stocks=(20000, None))))
    assert texte_stations(modele).plain.splitlines() == [
        "S1 system_1  a ¤  10  b ¤  15",
        "ore_a : system_2 (20000)",
        "ore_b : system_3 (?)",
    ]
    deux = avec_stations(observation((navire(system=1),)), (1, (10, 15)), (3, (20, 15)))
    modele.on_update(mise_a_jour(deux))
    lignes = texte_stations(modele).plain.splitlines()
    assert lignes[:2] == ["S1 system_1  a ¤  10  b ¤  15", "S2 system_3  a ¤  20  b ¤  15"]


def test_texte_historique_les_quatre_dernieres_et_leurs_couleurs() -> None:
    modele = ClientModel(ACTEUR)
    assert texte_historique(modele).plain == ""
    for tick in range(1, 6):
        obs = observation(
            (navire(system=2),),
            tick=tick,
            evenements=(evenement(Arrived(ship_id=1, system_id=2)),),
        )
        modele.on_update(mise_a_jour(obs))
    assert texte_historique(modele).plain.splitlines() == [
        f"t{tick} arrivée : system_2" for tick in range(2, 6)
    ]
    vente = evenement(
        OrderFilled(
            ship_id=1,
            open_order_id=None,
            station_id=1,
            item_id=2,
            side=Side.SELL,
            quantity=10,
            payment=150,
            tax=15,
            counterparty=Holder.STATION,
        )
    )
    modele.on_update(mise_a_jour(observation((navire(system=1),), tick=6, evenements=(vente,))))
    texte = texte_historique(modele, 1)
    assert texte.plain == "t6 vente : 10 ore_b, ¤  150, taxe ¤  15"
    etiquette = next(s for s in texte.spans if s.start == 0)
    assert PALETTE["succes"].lower() in str(etiquette.style).lower()


def test_texte_en_cours() -> None:
    modele = ClientModel(ACTEUR)
    assert texte_en_cours(modele).plain == "En attente du premier tick"
    modele.on_update(mise_a_jour(observation((navire(system=1),))))
    assert texte_en_cours(modele).plain.splitlines() == ["À l'arrêt à station_1", "soute vide"]
    en_route = navire(system=1, activity=Activity.EN_ROUTE, route=(2, 3))
    modele.on_update(mise_a_jour(observation((en_route,))))
    assert texte_en_cours(modele).plain.splitlines() == [
        "En route vers system_3",
        "arrivée dans ◔  1 min",
    ]
    arrive = observation(
        (navire(system=3),), tick=840, evenements=(evenement(Arrived(ship_id=1, system_id=3)),)
    )
    modele.on_update(mise_a_jour(arrive))
    texte = texte_en_cours(modele)
    assert texte.plain.splitlines()[0] == "arrivée : system_3"
    assert PALETTE["vaisseau"].lower() in str(texte.spans[0].style).lower()


def test_destinations_et_fenetre_de_la_liste() -> None:
    obs = observation((navire(system=1),), stocks=(20000, None))
    assert [(i, t.plain) for i, t in destinations(obs, 1)] == [
        (1, "[1] system_1  ↦  0 sauts  S1"),
        (2, "[2] system_2  ↦  1 saut  ore_a (20000)"),
        (3, "[3] system_3  ↦  2 sauts  ore_b (?)"),
    ]
    modele = ClientModel(ACTEUR)
    assert texte_destinations(modele, 0, 5).plain == ATTENTE
    modele.on_update(mise_a_jour(obs))
    assert texte_destinations(modele, 2, 3).plain.splitlines() == [
        "system_3 : ↦  2 sauts   ◔  1 min",
        "  [2] system_2  ↦  1 saut  ore_a (20000)",
        "> [3] system_3  ↦  2 sauts  ore_b (?)",
    ]
    assert len(texte_destinations(modele, 0, 0).plain.splitlines()) == 4
    isole = msgspec.structs.replace(
        obs,
        systems=(
            SystemView(id=1, neighbors=(2,)),
            SystemView(id=2, neighbors=(1,)),
            SystemView(id=3, neighbors=()),
        ),
    )
    modele.on_update(mise_a_jour(isole))
    assert texte_destinations(modele, 2, 0).plain.splitlines()[0] == "system_3 : inaccessible"
    assert destinations(isole, 1)[2][1].plain == "[3] system_3  ↦  ?  ore_b (?)"


def test_texte_barre() -> None:
    modele = ClientModel(ACTEUR)
    assert texte_barre(modele, None, "", "carte").plain == (
        " 1 Carte  2 Marché   Tick — │ Solde —\n "
    )
    modele.on_update(mise_a_jour(observation((navire(),), tick=840, solde=1500)))
    assert texte_barre(modele, "×10", "aide", "marche").plain == (
        " 1 Carte  2 Marché   Tick 840  ◔  42 min │ ¤  1 500 │ dev ×10\n aide"
    )


def test_texte_touches() -> None:
    assert (
        texte_touches(None, False, "carte")
        == " 2 marché · d déplacer · m miner · h aide · q quitter"
    )
    assert (
        texte_touches("destination", False, "carte")
        == " ↑↓ choisir · Entrée confirmer · Échap annuler"
    )
    assert texte_touches("miner", False, "carte") == " Entrée confirmer · Échap annuler"
    assert texte_touches("quitter", False, "carte") == " Entrée confirmer · Échap annuler"
    assert texte_touches("minerai", False, "carte") == " a ou b : minerai · Échap annuler"
    assert texte_touches(None, True, "carte") == " ↑↓ défiler · Entrée, Échap ou h fermer"
    assert texte_touches("destination", True, "carte") == texte_touches(None, True, "carte")
    assert texte_touches("recherche", False, "marche") == (
        " écris le nom d'un objet · Entrée ou Échap fermer la recherche"
    )
    assert texte_touches(None, False, "marche") == (
        " 1 carte · / chercher · ↑↓ objet · ←→ Début Fin quantité · Tab acheter · "
        "Entrée envoyer · g analyse · h aide · q quitter"
    )
    assert len(texte_touches(None, False, "marche")) <= TAILLE[0]


# --- Disposition de l'écran (Technical Plan, point 7 ter)


def test_disposition_en_120_x_36() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert place(app, "#barre") == (0, 0, 120, 2)
        assert place(app, "#carte") == (0, 2, 72, 27)
        assert place(app, "#carte-entete") == (1, 3, 70, 1)
        assert place(app, "#carte-canevas") == (1, 4, 70, 23)  # la carte minimale
        assert place(app, "#carte-legende") == (1, 27, 70, 1)
        assert place(app, "#en-cours") == (73, 2, 47, 5)
        assert place(app, "#vaisseau") == (73, 7, 47, 8)
        assert place(app, "#stations") == (73, 15, 47, 14)
        assert place(app, "#historique") == (0, 29, 120, 6)
        assert place(app, "#touches") == (0, 35, 120, 1)
        assert lire(app, "#touches") == " 2 marché · d déplacer · m miner · h aide · q quitter"
        await pilot.press("d")
        assert place(app, "#destinations") == (73, 15, 47, 14)
        assert lire(app, "#touches") == " ↑↓ choisir · Entrée confirmer · Échap annuler"

    jouer(observation((navire(system=1),)), scenario)


def test_au_dela_de_120_x_36_la_carte_et_les_stations_grandissent() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert place(app, "#carte") == (0, 2, 92, 33)
        assert place(app, "#carte-canevas") == (1, 4, 90, 29)
        assert place(app, "#en-cours") == (93, 2, 47, 5)
        assert place(app, "#stations") == (93, 15, 47, 20)

    jouer(observation((navire(system=1),)), scenario, taille=(140, 42))


@pytest.mark.parametrize("taille", [(119, 36), (120, 35)])
def test_petite_fenetre_un_message_et_seule_q_agit(taille: tuple[int, int]) -> None:
    sorties: list[bool] = []

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert app.query_one("#petite").display
        assert not app.query_one("#ecran").display
        assert not app.query_one("#aide").display
        assert lire(app, "#petite") == message_petite_fenetre(*taille)
        assert lire(app, "#petite") == (
            "Agrandis la fenêtre : 120 colonnes × 36 lignes au moins "
            f"(actuellement {taille[0]} × {taille[1]})."
        )
        await pilot.press("d", "enter", "m", "v")
        await pilot.press("q")
        assert QUITTER in lire(app, "#petite")
        await pilot.press("escape")
        assert QUITTER not in lire(app, "#petite")
        sorties.append(app.is_running)
        await pilot.press("q", "enter")
        await pilot.pause()
        sorties.append(app.is_running)

    connexion = jouer(observation((navire(system=1, cargo=(0, 50)),)), scenario, taille=taille)
    assert connexion.soumis == [] and sorties == [True, False]


def test_la_fenetre_agrandie_retrouve_l_ecran() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.resize_terminal(90, 25)
        await pilot.pause()
        assert app.query_one("#petite").display
        assert lire(app, "#petite") == message_petite_fenetre(90, 25)
        await pilot.resize_terminal(120, 36)
        await pilot.pause()
        assert not app.query_one("#petite").display
        assert app.query_one("#ecran").display

    jouer(observation((navire(system=1),)), scenario)


# --- L'aide (Technical Plan, point 7 ter)


def test_l_aide_s_ouvre_au_lancement_centree_avec_son_ombre() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert app.query_one("#aide").display and app.query_one("#ombre").display
        assert place(app, "#aide") == (15, 4, 90, 28)
        assert place(app, "#ombre") == (17, 5, 90, 28)
        texte = lire(app, "#aide-texte").splitlines()
        assert texte[0] == "COMMENT JOUER"
        assert "prend ◔  1 min," in texte[2]
        assert texte[-1] == "Entrée, Échap ou h : fermer"
        assert lire(app, "#touches") == " ↑↓ défiler · Entrée, Échap ou h fermer"
        await pilot.press("escape")
        assert not app.query_one("#aide").display and not app.query_one("#ombre").display

    jouer(observation((navire(system=1),)), scenario, fermer_l_aide=False)


def test_l_aide_avant_le_premier_tick() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert "(connue au premier tick)" in lire(app, "#aide-texte")

    jouer(None, scenario, fermer_l_aide=False)


def test_les_touches_de_l_aide() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("d")
        assert AIDE_OUVERTE in lire(app, "#barre")
        assert app.saisie is None and app.aide_ouverte
        await pilot.press("up", "down", "down")
        assert AIDE_OUVERTE not in lire(app, "#barre") and app.aide_ouverte
        assert app.query_one("#aide").scroll_y == 2  # l'aide dépasse sa hauteur et défile
        await pilot.press("up")
        assert app.query_one("#aide").scroll_y == 1
        await pilot.press("h")
        assert not app.aide_ouverte
        await pilot.press("h")
        assert app.aide_ouverte
        assert app.query_one("#aide").scroll_y == 0  # rouverte en haut
        await pilot.press("enter")
        assert not app.aide_ouverte
        await pilot.press("d", "h")
        assert app.aide_ouverte and app.saisie is None
        assert not app.query_one("#destinations").display
        await pilot.press("q")
        assert not app.aide_ouverte and app.saisie == "quitter"
        assert QUITTER in lire(app, "#barre")
        await pilot.press("escape")
        assert app.saisie is None

    connexion = jouer(observation((navire(system=1),)), scenario, fermer_l_aide=False)
    assert connexion.soumis == []


def test_entree_ferme_l_aide_avant_l_alerte() -> None:
    arrive = observation(
        (navire(system=3),), tick=840, evenements=(evenement(Arrived(ship_id=1, system_id=3)),)
    )

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("enter")
        assert not app.aide_ouverte
        assert len(app.model.alerts) == 1
        assert lire(app, "#en-cours").startswith("arrivée : system_3")
        await pilot.press("enter")
        assert len(app.model.alerts) == 0

    jouer(arrive, scenario, fermer_l_aide=False)


def test_les_touches_du_mode_developpement_restent_actives_dans_l_aide() -> None:
    appels: list[int | None] = []

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert "Mode développement" in lire(app, "#aide-texte")
        await pilot.press("a", "p")
        assert app.aide_ouverte
        assert "dev pause" in lire(app, "#barre")

    jouer(observation((navire(system=1),)), scenario, appels.append, fermer_l_aide=False)
    assert appels == [10, None]


def test_le_cadre_en_cours_suit_le_modele() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert lire(app, "#en-cours").splitlines()[0] == "À l'arrêt à station_1"
        await pilot.press("d", "down", "enter")
        assert lire(app, "#en-cours").splitlines()[0] == "Ordre envoyé : déplacer vers system_2"

    jouer(observation((navire(system=1),)), scenario)


# --- La carte rétro (Technical Plan, point 7 ter, vue de la carte)


def souris(
    classe: type[events.MouseEvent], canevas: MapCanvas, x: int, y: int, bouton: int = 0
) -> events.MouseEvent:
    region = canevas.region
    return classe(canevas, x, y, 0, 0, bouton, False, False, False, region.x + x, region.y + y)


def test_d_ouvre_la_liste_sur_le_systeme_du_vaisseau() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("d")
        assert lire(app, "#destinations").startswith("system_2 : ↦  0 sauts")

    jouer(observation((navire(system=2),)), scenario)


def test_z_x_zooment_et_les_bornes_affichent_la_ligne_d_aide() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        assert canevas.vue.zoom_index == 0 and canevas.vue.center == (0.5, 0.5)
        await pilot.press("x")
        assert AIDE in lire(app, "#barre") and canevas.vue.zoom_index == 0
        await pilot.press("z", "z")
        assert canevas.vue.zoom_index == 2 and canevas.vue.center == (0.5, 0.5)
        await pilot.press("z", "z")
        assert canevas.vue.zoom_index == len(ZOOMS) - 1
        await pilot.press("z")
        assert AIDE in lire(app, "#barre")
        await pilot.press("x")
        assert canevas.vue.zoom_index == len(ZOOMS) - 2

    jouer(observation((navire(system=1),)), scenario)


def test_les_fleches_deplacent_la_vue_et_c_la_recentre() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        await pilot.press("z", "right", "down")
        assert (canevas.vue.width, canevas.vue.height) == (70, 23)
        assert canevas.vue.center == pytest.approx(
            (0.5 + 7 / (70 * ZOOMS[1]), 0.5 + 2 / (23 * ZOOMS[1]))
        )
        await pilot.press("left", "up")
        assert canevas.vue.center == pytest.approx((0.5, 0.5))
        await pilot.press("c")
        assert canevas.vue.center == ship_position(app.model, canevas.positions)

    jouer(observation((navire(system=1),)), scenario)


def test_dans_une_saisie_les_touches_de_la_carte_sont_sans_effet() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        await pilot.press("d", "left", "z", "c")
        assert canevas.vue.zoom_index == 0 and canevas.vue.center == (0.5, 0.5)
        assert AIDE_LISTE in lire(app, "#barre")

    jouer(observation((navire(system=1),)), scenario)


def test_la_molette_zoome_autour_du_pointeur() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        avant = canevas.vue
        canevas.post_message(souris(events.MouseScrollUp, canevas, 10, 5))
        await pilot.pause()
        apres = canevas.vue
        assert apres.zoom_index == 1
        # Le point sous la case (10, 5) y reste.
        point = (
            (10.5 - avant.width / 2) / avant.width + avant.center[0],
            (5.5 - avant.height / 2) / avant.height + avant.center[1],
        )
        assert to_cells(apres, point) == pytest.approx((10.5, 5.5))
        canevas.post_message(souris(events.MouseScrollDown, canevas, 10, 5))
        await pilot.pause()
        assert canevas.vue.zoom_index == 0

    jouer(observation((navire(system=1),)), scenario)


def test_le_glisser_deplace_la_vue_sans_cliquer() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        await pilot.press("z")
        depart = canevas.vue.center
        canevas.post_message(souris(events.MouseDown, canevas, 30, 10, bouton=1))
        canevas.post_message(souris(events.MouseMove, canevas, 34, 12, bouton=1))
        canevas.post_message(souris(events.MouseUp, canevas, 34, 12, bouton=1))
        await pilot.pause()
        assert canevas.vue.center == pytest.approx(
            (depart[0] - 4 / (70 * ZOOMS[1]), depart[1] - 2 / (23 * ZOOMS[1]))
        )
        assert app.saisie is None

    jouer(observation((navire(system=1),)), scenario)


def test_le_survol_montre_la_bulle_et_le_clic_ouvre_la_liste() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        colonne, ligne = anchor(canevas.vue, canevas.positions[3])
        await pilot.hover(MapCanvas, offset=(colonne + 1, ligne + 1))
        await pilot.pause()
        bulle = app.query_one("#bulle")
        assert bulle.display
        assert lire(app, "#bulle") == texte_bulle(app.model, 3).plain
        assert lire(app, "#bulle").splitlines() == [
            "system_3",
            "gisement de ore_b, stock 20000",
            "↦  2 sauts   ◔  1 min",
        ]
        assert canevas.grille[ligne + 1][colonne + 2].bg == "accent"
        await pilot.click(MapCanvas, offset=(colonne + 3, ligne + 2))
        assert app.saisie == "destination"
        assert lire(app, "#destinations").startswith("system_3 : ↦  2 sauts")
        await pilot.press("escape")
        colonne, ligne = anchor(canevas.vue, canevas.positions[1])
        await pilot.click(MapCanvas, offset=(colonne + 1, ligne + 1))
        assert app.saisie is None
        assert "déjà dans system_1" in lire(app, "#barre")

    jouer(observation((navire(system=1),)), scenario)


def test_le_clic_est_ignore_pendant_l_aide_et_une_saisie() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        colonne, ligne = anchor(canevas.vue, canevas.positions[3])
        canevas.post_message(MapCanvas.Clic(3))
        await pilot.pause()
        assert app.aide_ouverte and app.saisie is None
        await pilot.press("escape", "m")
        canevas.post_message(MapCanvas.Clic(3))
        await pilot.pause()
        assert app.saisie == "minerai"
        assert (colonne, ligne) == anchor(canevas.vue, canevas.positions[3])

    jouer(observation((navire(system=1),)), scenario, fermer_l_aide=False)


def test_texte_bulle() -> None:
    modele = ClientModel(ACTEUR)
    assert texte_bulle(modele, 1).plain == ATTENTE
    modele.on_update(mise_a_jour(observation((navire(system=1),), stocks=(20000, None))))
    assert texte_bulle(modele, 1).plain.splitlines() == [
        "system_1",
        "S1  a ¤  10  b ¤  15",
        "déjà ici",
    ]
    assert texte_bulle(modele, 3).plain.splitlines() == [
        "system_3",
        "gisement de ore_b, stock ?",
        "↦  2 sauts   ◔  1 min",
    ]
    en_route = msgspec.structs.replace(
        navire(system=1, activity=Activity.EN_ROUTE, route=(2, 3)), ticks_to_next_jump=2
    )
    modele.on_update(mise_a_jour(observation((en_route,))))
    assert texte_bulle(modele, 1).plain.splitlines()[-1] == "↦  1 saut   ◔  1 min"
    assert texte_bulle(modele, 2).plain.splitlines()[-1] == "↦  0 sauts   ◔  1 min"
    assert texte_bulle(modele, 3).plain.splitlines()[-1] == "↦  1 saut   ◔  1 min"


def test_rien_de_l_application_n_importe_le_serveur() -> None:
    """Le client reçoit une simple fonction de vitesse, ou rien (Technical Plan, point 6)."""
    source = Path(__file__).resolve().parents[2] / "src" / "fourx" / "clients" / "textual_app.py"
    assert "fourx.server" not in source.read_text(encoding="utf-8")


def test_entete_et_legende_de_la_carte() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert lire(app, "#carte-entete") == (
            " 3 systèmes · 2 à portée · zoom ×1   molette, glisser, clic : y aller"
        )
        await pilot.press("z")
        assert "zoom ×1,5" in lire(app, "#carte-entete")
        assert lire(app, "#carte-legende") == (
            " S1 station  ◆ ore_a  ◆ ore_b  ▲ toi  ⠒⠒⠒ à portée  ⠂⠐⠂ loin, stock ?"
        )

    jouer(observation((navire(system=1),)), scenario)
