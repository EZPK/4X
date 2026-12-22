"""Tests de l'écran rétro par le pilote de Textual, en 120 × 36 (docs/designs/niveau-2-m1-noyau.md,
Technical Plan, points 7 bis et 7 ter ; docs/designs/niveau-2-j1-commerce.md, Technical Plan,
point 7, et plan détaillé, point 8 septies : onglets, écran de station, marché unique, touches).
L'aide s'ouvre au lancement : les tests la ferment avant d'agir, sauf ceux de l'aide.

Les observations sont fabriquées : la carte de tests/aide_observation.py (chaîne system_1 –
system_2 – system_3, station_1 dans system_1, ore_a dans system_2, ore_b dans system_3), et pour
le marché celle de `marche()` (tests/clients/test_market.py : station_2 dans system_3, frais de
2 %).
"""

import asyncio
from collections.abc import Awaitable, Callable
from pathlib import Path

import msgspec
import pytest
from textual import events
from textual.pilot import Pilot
from textual.widgets import Static

from fourx.clients import layout
from fourx.clients.frames import (
    ATTENTE,
    Etat,
    MapCanvas,
    barre,
    destinations,
    texte_actions,
    texte_barre,
    texte_bulle,
    texte_destinations,
    texte_en_cours,
    texte_historique,
    texte_stations,
    texte_vaisseau,
)
from fourx.clients.map_view import ZOOMS, anchor, ship_position, to_cells
from fourx.clients.model import ClientModel
from fourx.clients.palette import PALETTE
from fourx.clients.textual_app import (
    AIDE_LISTE,
    AIDE_OUVERTE,
    AIDE_PAS_A_QUAI,
    AIDE_SANS_EFFET,
    CADRES,
    QUITTER,
    FourxApp,
    message_petite_fenetre,
)
from fourx.schema.actors import Activity, ActorKind
from fourx.schema.events import Arrived, Event, OrderFilled, Payload
from fourx.schema.ids import OrderId
from fourx.schema.market import Holder
from fourx.schema.observation import Observation, SystemView
from fourx.schema.orders import (
    CancelOrder,
    Command,
    Direction,
    Dock,
    Mine,
    Move,
    OrderCategory,
    PlaceOrder,
    Side,
    Source,
    Transfer,
    Undock,
)
from fourx.schema.protocol import PROTOCOL_VERSION, SubmitOrders, TickUpdate
from fourx.schema.results import OrderResult, RefusalCode
from fourx.schema.visibility import Visibility
from tests.aide_observation import ACTEUR, avec_stations, navire, observation
from tests.clients.test_market import marche
from tests.clients.test_market_view import ordre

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


def actifs(app: FourxApp) -> list[str]:
    """Les cadres au bord épais : le cadre actif, ou aucun sous l'aide ou l'analyse."""
    return [nom for nom in CADRES if app.query_one(f"#{nom}").has_class("actif")]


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


# --- La carte et ses touches


def test_d_ouvre_la_liste_des_destinations_et_entree_confirme() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("d")
        assert app.query_one("#stations").border_title == "Destinations"
        # La liste s'ouvre sur le système du vaisseau : rien n'y est conseillé.
        assert lire(app, "#stations").startswith("system_1 : ↦  0 sauts")
        assert AIDE_LISTE in lire(app, "#barre")
        await pilot.press("down", "down", "down", "up")
        assert lire(app, "#stations").splitlines()[0] == "system_2 : ↦  1 saut   ◔  1 min"
        await pilot.press("enter")
        assert app.query_one("#stations").border_title == "Stations, de la plus proche"

    connexion = jouer(a_tick(observation((navire(system=1),)), 2400), scenario)
    assert commandes(connexion) == [[Move(ship_id=1, target_system_id=2)]]
    ordre_ = connexion.soumis[0].orders[0]
    assert ordre_.number == 1 and ordre_.actor_id == ACTEUR
    assert ordre_.category is OrderCategory.PLAYER


def test_echap_annule_la_liste_et_les_bornes_de_la_liste() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("d", "up", "up")
        assert "▸ system_1" in lire(app, "#stations")
        await pilot.press("down", "down", "down", "down")
        assert "▸ system_3" in lire(app, "#stations")
        await pilot.press("y")
        assert AIDE_LISTE in lire(app, "#barre")
        await pilot.press("escape")
        assert app.saisie is None and lire(app, "#stations").startswith("▸ station_1")

    assert jouer(observation((navire(system=1),)), scenario).soumis == []


def test_tab_passe_aux_stations_et_d_se_rend_a_la_choisie() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert lire(app, "#stations").splitlines() == [
            "▸ station_1  ici",
            "  station_2  ↦ 2  ◔ 1 min",
        ]
        await pilot.press("tab")
        assert ("↑↓", "station") in app.actions()
        await pilot.press("down")
        assert lire(app, "#stations").splitlines()[1].startswith("▸ station_2")
        await pilot.press("d")
        assert lire(app, "#stations").startswith("system_3 : ↦  2 sauts")
        await pilot.press("enter")

    obs = avec_stations(observation((navire(system=1),)), (1, (10, 15)), (3, (20, 15)))
    assert commandes(jouer(obs, scenario)) == [[Move(ship_id=1, target_system_id=3)]]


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
        assert "pas de gisement ici : miner ◂ ore_a ▸ ? ← → changer" in lire(app, "#barre")
        assert ("←→", "minerai") in app.actions()
        await pilot.press("y")
        assert "miner ◂ ore_a ▸" in lire(app, "#barre")
        await pilot.press("enter", "m", "right")
        assert "miner ◂ ore_b ▸" in lire(app, "#barre")
        await pilot.press("right")
        assert "miner ◂ ore_a ▸" in lire(app, "#barre")  # après le dernier, le premier
        await pilot.press("left", "e", "m", "escape")  # e : comme Entrée

    connexion = jouer(observation((navire(system=1),)), scenario)
    assert commandes(connexion) == [[Mine(ship_id=1, ore_id=1)], [Mine(ship_id=1, ore_id=2)]]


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
        assert lire(app, "#systeme") == lire(app, "#stations") == ATTENTE
        await pilot.press("d", "m")
        assert "en attente du premier tick" in lire(app, "#barre")
        await pilot.press("q", "enter")

    assert jouer(None, scenario).soumis == []


def test_entree_acquitte_l_alerte_hors_d_une_station() -> None:
    arrive = observation(
        (navire(system=3),), tick=840, evenements=(evenement(Arrived(ship_id=1, system_id=3)),)
    )

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert lire(app, "#barre").splitlines()[1].startswith(" ✓  arrivée : system_3")
        assert lire(app, "#barre").endswith("il y a 0 min")
        await pilot.press("enter")
        assert app.model.alerts == ()
        assert "t840 arrivée : system_3" in texte_historique(app.model).plain
        assert lire(app, "#barre").splitlines()[1].startswith(" i  À l'arrêt")
        await pilot.press("m", "enter")

    connexion = jouer(arrive, scenario)
    assert commandes(connexion) == [[Mine(ship_id=1, ore_id=2)]]


def test_touche_sans_effet_ligne_d_aide() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("p")
        assert AIDE_SANS_EFFET in lire(app, "#barre") and "dev" not in lire(app, "#barre")
        await pilot.press("space", "a", "r")
        assert AIDE_SANS_EFFET in lire(app, "#barre")
        await pilot.press("3")
        assert AIDE_PAS_A_QUAI in lire(app, "#barre") and app.onglet == "carte"

    assert jouer(observation((navire(system=1),)), scenario).soumis == []


def test_un_refus_traduit_dans_l_historique() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        await pilot.press("m", "right", "enter")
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
        ) in texte_historique(app.model).plain.replace("\n", " ")

    jouer(observation((navire(system=1),)), scenario)


def test_le_cadre_du_systeme() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert app.query_one("#systeme").border_title == "system_1 · ici"
        assert lire(app, "#systeme").splitlines() == [
            "Dans ce système : 1",
            "⌂ station_1  station",
            "   marché, hangar",
            "",
            "Ici : entrer à quai",
        ]

    jouer(observation((navire(system=1),)), scenario)


# --- Les onglets et la disposition (layout.SCREENS)


def visibles(app: FourxApp) -> set[str]:
    return {nom for nom in CADRES if app.query_one(f"#{nom}").display}


def places(app: FourxApp, ecran: str) -> dict[str, tuple[int, int, int, int]]:
    return {c.name: place(app, f"#{c.name}") for c in layout.SCREENS[ecran]}


def test_les_onglets_montrent_les_cadres_de_leur_ecran() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        carte = {"carte", "systeme", "stations"}
        marche_ = {"titre", "objets", "stations-objet", "carnet", "si-tu-vas"}
        assert visibles(app) == carte
        for touche, ouverts in (
            ("2", marche_),
            ("1", carte),
            ("é", marche_),
            ("ampersand", carte),
        ):
            await pilot.press(touche)
            assert visibles(app) == ouverts, touche
        await pilot.press("2", "m", "v", "x")
        assert AIDE_SANS_EFFET in lire(app, "#barre") and app.saisie is None
        await pilot.press("q")
        assert QUITTER in lire(app, "#barre")

    assert jouer(observation((navire(system=1),)), scenario).soumis == []


def test_disposition_en_120_x_36() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert place(app, "#barre") == (0, 0, 120, 2)
        assert place(app, "#touches") == (0, 34, 120, 2)
        # Le corps fait 120 × 32, sous la barre d'état.
        assert places(app, "carte") == {
            "carte": (0, 2, 82, 32),
            "systeme": (83, 2, 37, 14),
            "stations": (83, 16, 37, 18),
        }
        assert place(app, "#carte-canevas") == (1, 4, 80, 28)  # la carte minimale
        await pilot.press("2")
        assert places(app, "marche") == {
            "titre": (0, 2, 120, 1),
            "objets": (0, 3, 30, 31),
            "stations-objet": (31, 3, 89, 14),
            "carnet": (31, 17, 44, 17),
            "si-tu-vas": (76, 17, 44, 17),
        }

    jouer(observation((navire(system=1),)), scenario)


def test_disposition_de_la_station() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert places(app, "station-marche") == {
            "station": (0, 2, 24, 32),
            "titre": (25, 2, 95, 1),
            "objets": (25, 3, 28, 31),
            "carnet": (54, 3, 34, 20),
            "nouvel-ordre": (89, 3, 31, 20),
            "ordres-ici": (54, 23, 66, 11),
        }
        await pilot.press("s")
        assert places(app, "station-hangar") == {
            "station": (0, 2, 24, 32),
            "titre": (25, 2, 95, 1),
            "hangar": (25, 3, 36, 31),
            "transferer": (62, 3, 28, 31),
            "soute": (91, 3, 29, 31),
        }

    jouer(marche(amarre=1), scenario)


def test_au_dela_de_120_x_36_la_carte_et_les_stations_grandissent() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert places(app, "carte") == {
            "carte": (0, 2, 102, 38),
            "systeme": (103, 2, 37, 14),
            "stations": (103, 16, 37, 24),
        }
        assert place(app, "#carte-canevas") == (1, 4, 100, 34)

    jouer(observation((navire(system=1),)), scenario, taille=(140, 42))


def test_ajouter_un_cadre_a_un_ecran_ne_demande_que_screens(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Le cadre « Vaisseau » existe sans être sur aucun écran : l'ajouter à la carte ne change que
    `layout.SCREENS` (niveau 2 de J1, plan détaillé, point 8 septies, « liste des cadres »)."""
    ecrans = dict(layout.SCREENS)
    ecrans["carte"] = (*ecrans["carte"], layout.Frame("vaisseau", 0, -8, 40, 8))
    monkeypatch.setattr(layout, "SCREENS", ecrans)

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert "vaisseau" in visibles(app)
        assert place(app, "#vaisseau") == (0, 26, 40, 8)
        assert lire(app, "#vaisseau").startswith("system_1  à l'arrêt")

    jouer(observation((navire(system=1),)), scenario)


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
        await pilot.press("d", "enter", "m", "2")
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


# --- S'amarrer, la station, se désamarrer


def test_entree_s_amarre_et_l_amarrage_ouvre_la_station() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        assert app.etat.nouveau == frozenset()  # en route : rien à faire ici
        await connexion.file.put(mise_a_jour(observation((navire(system=1),))))
        await pilot.pause()
        # Arrivé dans le système de la station, s'amarrer vient de devenir possible : l'action
        # porte la puce « NOUVEAU ».
        assert app.etat.nouveau == {"Entrée"}
        assert lire(app, "#touches").startswith("NOUVEAU  Entrée  entrer à quai à station_1")
        await pilot.press("enter")
        assert app.etat.nouveau == frozenset()  # une touche efface la puce
        a_quai = observation((navire(system=1, docked=1),), resultats=(resultat(1),))
        await connexion.file.put(mise_a_jour(a_quai))
        await pilot.pause()
        assert app.onglet == "station" and app.ecran() == "station-marche"
        assert " 3 ⌂ station_1 " in lire(app, "#barre").splitlines()[0]
        await pilot.press("1")
        assert app.onglet == "carte"
        assert "Entrée" not in dict(app.actions())  # déjà à quai
        await pilot.press("3")
        assert app.onglet == "station"
        await pilot.press("q")  # q quitte le jeu, même à quai, après confirmation
        assert app.saisie == "quitter"
        await pilot.press("escape", "shift+tab")
        assert actifs(app) == ["station"]
        assert ("Entrée", "ouvrir Hangar et soute") not in app.actions()
        await pilot.press("down")
        assert ("Entrée", "ouvrir Hangar et soute") in app.actions()
        await pilot.press("down")
        assert lire(app, "#station").count("▸") == 1
        assert ("Entrée", "quitter le quai") in app.actions()
        await pilot.press("e")
        assert app.onglet == "carte" and app.saisie is None and app.is_running
        parti = observation((navire(system=1),), resultats=(resultat(2),))
        await connexion.file.put(mise_a_jour(parti))
        await pilot.pause()
        await pilot.press("3")
        assert AIDE_PAS_A_QUAI in lire(app, "#barre")

    en_route = navire(system=2, activity=Activity.EN_ROUTE, route=(1,))
    connexion = jouer(observation((en_route,)), scenario)
    assert commandes(connexion) == [[Dock(ship_id=1, station_id=1)], [Undock(ship_id=1)]]


def test_en_route_ou_sans_station_entree_ne_s_amarre_pas() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert app.station_du_systeme() is None
        await pilot.press("enter")
        assert AIDE_SANS_EFFET in lire(app, "#barre")

    en_route = navire(system=1, activity=Activity.EN_ROUTE, route=(2,))
    assert jouer(observation((en_route,)), scenario).soumis == []
    assert jouer(observation((navire(system=2),)), scenario).soumis == []


def test_se_desamarrer_ferme_l_onglet_de_la_station() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        assert app.onglet == "station"
        await connexion.file.put(mise_a_jour(marche()))
        await pilot.pause()
        assert app.onglet == "carte"

    jouer(marche(amarre=1), scenario)


def test_a_quai_s_change_de_service_et_h_ouvre_l_aide() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert lire(app, "#station").splitlines()[3:5] == ["▸ Marché", "    acheter, vendre"]
        await pilot.press("s")
        assert app.ecran() == "station-hangar" and not app.aide_ouverte
        assert lire(app, "#titre") == "Hangar et soute · ici, tu ranges et tu charges"
        await pilot.press("s")
        assert app.ecran() == "station-marche"
        await pilot.press("h")
        assert app.aide_ouverte and actifs(app) == []
        await pilot.press("question_mark")
        assert not app.aide_ouverte

    jouer(marche(amarre=1), scenario)


# --- Le marché de loin


def test_le_marche_de_loin_consulte_sans_ordre_possible() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("2")
        assert lire(app, "#titre").startswith("Marché · tout l'univers")
        assert app.query_one("#carnet").border_title == "Carnet · ore_a · station_1"
        await pilot.press("down")
        assert app.query_one("#carnet").border_title == "Carnet · ore_b · station_1"
        await pilot.press("up", "tab", "down")
        assert app.query_one("#carnet").border_title == "Carnet · ore_a · station_2"
        assert app.query_one("#si-tu-vas").border_title == "Si tu vas à station_2"
        assert ("d", "aller à station_2") in app.actions()
        await pilot.press("enter")
        assert AIDE_SANS_EFFET in lire(app, "#barre")
        await pilot.press("down")
        assert app.query_one("#carnet").border_title == "Carnet · ore_a · station_1"
        await pilot.press("d")
        assert "tu y es déjà" in lire(app, "#barre")
        await pilot.press("up", "d")

    assert commandes(jouer(marche(), scenario)) == [[Move(ship_id=1, target_system_id=3)]]


def test_le_marche_avant_le_premier_tick() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("2", "slash")
        for ident in ("#objets", "#stations-objet", "#carnet", "#si-tu-vas"):
            assert lire(app, ident) == ATTENTE, ident
        assert "en attente du premier tick" in lire(app, "#barre") and app.saisie is None

    jouer(None, scenario)


def test_dans_la_recherche_les_lettres_ne_commandent_rien() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("2", "slash", *"ore_bq1")
        assert app.etat.ordre.text == "ore_bq1" and app.onglet == "marche"
        await pilot.press("backspace", "backspace", "home")
        assert app.etat.ordre.text == "ore_b" and app.etat.ordre.item_id == 2
        assert app.etat.curseur == 0 and lire(app, "#objets").startswith("/ ore_b\n")
        await pilot.press("end")
        assert lire(app, "#objets").startswith("/ ore_b \n")  # le curseur, après le texte
        await pilot.press("home")
        await pilot.press("end", "left", "left", "left")  # or|e_b
        assert app.etat.curseur == 2
        await pilot.press("backspace", "x")  # ox|e_b
        assert (app.etat.ordre.text, app.etat.curseur) == ("oxe_b", 2)
        await pilot.press("delete", "end", "q")  # ox_bq|
        assert (app.etat.ordre.text, app.etat.curseur) == ("ox_bq", 5)
        await pilot.press("home", *["delete"] * 5, *"ore_b")
        assert (app.etat.ordre.text, app.etat.curseur) == ("ore_b", 5)
        assert app.etat.ordre.item_id == 2
        assert ("←→", "curseur") in app.actions()
        await pilot.press("enter")
        assert app.saisie is None
        assert lire(app, "#objets").startswith("/ ore_b\n")
        await pilot.press("colon", "escape")
        assert app.saisie is None and app.etat.ordre.text == "ore_b"

    assert jouer(observation((navire(system=1, cargo=(9, 9)),)), scenario).soumis == []


def test_la_fenetre_d_analyse() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        for tick in range(2, 400, 50):
            await connexion.file.put(mise_a_jour(a_tick(marche(), tick)))
            await pilot.pause()
        await pilot.press("2", "tab", "down", "g")
        assert app.saisie == "analyse" and app.query_one("#analyse").display
        assert place(app, "#analyse") == (16, 3, 88, 30)
        assert app.analyse.station_id == 2
        texte = lire(app, "#analyse")
        assert "outil : courbes" in texte and "maintenant" in texte
        assert app.query_one("#analyse").border_title == "ore_a : évolution du prix"
        assert lire(app, "#touches").startswith(" ↑↓  station")
        await pilot.press("o", "o", "o")
        assert "outil : écart entre stations" in lire(app, "#analyse")
        await pilot.press("o", "right", "down", "up")
        assert app.analyse.tool == 0 and app.analyse.period.name == "DAY"
        await pilot.press("escape")
        assert app.saisie is None and not app.query_one("#analyse").display

    jouer(marche(), scenario)


def test_l_infobulle_d_un_objet() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("2")
        # La ligne de ore_b est la quatrième du cadre ; son nom commence en colonne 4.
        await pilot.hover("#objets", offset=(5, 4))
        await pilot.pause()
        assert app.query_one("#bulle").display
        assert lire(app, "#bulle").splitlines()[0] == "ore_b   minerai"
        await pilot.hover("#objets", offset=(20, 20))
        await pilot.pause()
        assert not app.query_one("#bulle").display
        await pilot.hover("#objets", offset=(5, 4))
        await pilot.press("1")
        assert not app.query_one("#bulle").display

    jouer(marche(), scenario)


# --- Le service Marché


def test_acheter_puis_vendre_a_quai() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("down", "enter")
        assert actifs(app) == ["nouvel-ordre"]
        await pilot.press("enter")
        assert "choisis d'abord une quantité" in lire(app, "#barre")
        await pilot.press("end")
        assert "Fin sert à tout vendre" in lire(app, "#barre")
        await pilot.press("shift+right", "right", "left", "down", "right")
        assert (app.etat.ordre.item_id, app.etat.ordre.quantity) == (2, 100)
        assert "▸ prix max ◂ 15,57 ▸" in lire(app, "#nouvel-ordre").splitlines()
        await pilot.press("enter")
        assert app.etat.ordre.quantity == 0  # le panneau s'efface après l'envoi
        await pilot.press("shift+tab", "up", "enter", "up", "right", "down", "end")
        assert app.etat.ordre.quantity == 30
        await pilot.press("shift+right")
        assert app.etat.ordre.quantity == 30
        assert "tu n'en as pas plus" in lire(app, "#barre")
        await pilot.press("down", "left", "down", "right", "right", "left", "enter")

    commandes_ = commandes(jouer(marche(cargo=(30, 0), amarre=1, solde=100_000), scenario))
    assert commandes_ == [
        [PlaceOrder(1, Side.BUY, 2, 100, 1557, 100, Source.CARGO)],
        [PlaceOrder(1, Side.SELL, 1, 30, 1458, 1000, Source.CARGO)],
    ]


def test_un_refus_se_lit_dans_la_barre() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        await pilot.press("tab", "up", "right", "down", "right", "enter")
        refuse = msgspec.structs.replace(
            marche(cargo=(30, 0), amarre=1, solde=100),
            results=(resultat(1, RefusalCode.QUANTITY_EXCEEDS_CARGO),),
        )
        await connexion.file.put(mise_a_jour(refuse))
        await pilot.pause()
        assert "ordre « vendre 1 ore_a » : refusé" in lire(app, "#barre").splitlines()[1]
        await pilot.press("o")
        assert "refusé" not in lire(app, "#barre")

    jouer(marche(cargo=(30, 0), amarre=1, solde=100), scenario)


def test_echap_efface_et_pas_d_ordre_sans_argent() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("down", "enter", "shift+right", "down", "right")
        prix = app.etat.ordre.limit_price
        assert prix is not None
        await pilot.press("escape")
        assert actifs(app) == ["objets"]
        assert (app.etat.ordre.quantity, app.etat.ordre.limit_price) == (0, None)
        await pilot.press("enter", "right", "enter")
        assert "pas assez d'argent pour cet ordre" in lire(app, "#barre")
        # Une vente qui entre en file paie ses frais avant de rapporter quoi que ce soit.
        await pilot.press("escape", "up", "enter", "up", "right", "down", "right")
        await pilot.press("down", "right", "right", "right", "right", "enter")
        assert "pas assez d'argent pour les frais" in lire(app, "#barre")

    assert jouer(marche(amarre=1, cargo=(30, 0)), scenario).soumis == []


def test_suppr_annule_l_ordre_choisi_dans_son_cadre() -> None:
    obs = msgspec.structs.replace(
        marche(amarre=1),
        own_orders=(ordre(4, 1, 1, Side.BUY, 1406), ordre(6, 1, 2, Side.SELL, 1600)),
    )

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("delete")
        assert AIDE_SANS_EFFET in lire(app, "#barre")
        await pilot.press("tab", "tab")
        assert actifs(app) == ["ordres-ici"]
        assert lire(app, "#ordres-ici").startswith("▸ achat ore_a")
        assert ("Suppr", "annuler l'ordre choisi") in app.actions()
        await pilot.press("down")
        assert lire(app, "#ordres-ici").splitlines()[1].startswith("▸ vente ore_b")
        await pilot.press("delete", "tab")
        assert actifs(app) == ["station"]

    assert commandes(jouer(obs, scenario)) == [[CancelOrder(ship_id=1, open_order_id=6)]]


def test_tab_parcourt_les_cadres_de_chaque_ecran() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        async def tour() -> None:
            zones = layout.ZONES[app.ecran()]
            for attendu in (*zones, zones[0]):
                assert actifs(app) == [attendu]
                bord = app.query_one(f"#{attendu}").styles.border_top
                assert bord[0] == "heavy" and bord[1].hex == PALETTE["accent"]
                await pilot.press("tab")
            await pilot.press("shift+tab", "shift+tab")
            assert actifs(app) == [zones[-1]] if len(zones) == 2 else [zones[0]]

        await tour()
        for touche in ("s", "1", "2"):
            await pilot.press(touche)
            await tour()

    assert jouer(marche(amarre=1, hangar=(5, 5), cargo=(5, 5)), scenario).soumis == []


def test_un_clic_rend_un_cadre_actif() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.click("#ordres-ici", offset=(3, 3))
        assert actifs(app) == ["ordres-ici"]
        await pilot.click("#carnet", offset=(3, 3))  # il ne reçoit aucune touche
        assert actifs(app) == ["ordres-ici"]
        await pilot.press("slash")
        assert actifs(app) == ["objets"]
        await pilot.click("#nouvel-ordre", offset=(3, 3))  # pendant une saisie : ignoré
        assert actifs(app) == ["objets"]
        await pilot.press("escape", "1", "tab")
        assert actifs(app) == ["stations"]
        await pilot.click("#carte-legende", offset=(3, 0))
        assert actifs(app) == ["carte"]

    assert jouer(marche(amarre=1), scenario).soumis == []


def livraison(quantite: int) -> Event:
    return evenement(
        OrderFilled(
            ship_id=1,
            open_order_id=None,
            station_id=1,
            item_id=2,
            side=Side.BUY,
            quantity=quantite,
            payment=150,
            tax=0,
            counterparty=Holder.STATION,
        )
    )


def test_l_charge_ce_qu_un_achat_vient_de_livrer() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], connexion: ConnexionFactice) -> None:
        await pilot.press("l")
        assert "rien de nouveau à charger" in lire(app, "#barre")
        livre = msgspec.structs.replace(marche(amarre=1), events=(livraison(10),))
        await connexion.file.put(mise_a_jour(livre))
        await pilot.pause()
        assert app.etat.nouveau == {"l"}
        assert lire(app, "#touches").startswith("NOUVEAU  l  charger 10 ore_b dans la soute")
        await pilot.press("l")
        assert app.model.delivered is None

    connexion = jouer(marche(amarre=1), scenario)
    assert commandes(connexion) == [
        [Transfer(ship_id=1, item_id=2, quantity=10, direction=Direction.LOAD)]
    ]


# --- Le service Hangar et soute


def test_transferer_du_hangar_a_la_soute_et_retour() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("s", "enter")
        assert "choisis d'abord une quantité" in lire(app, "#barre")
        assert app.etat.transfert.item_id == 2
        await pilot.press("end")
        assert app.etat.transfert.quantity == 40
        assert lire(app, "#transferer").splitlines()[0] == "ore_b"
        await pilot.press("enter")
        assert "charger 40 ore_b : envoyé" in lire(app, "#barre")
        await pilot.press("tab", "shift+right", "left", "enter")

    obs = marche(amarre=1, hangar=(0, 40), cargo=(25, 0))
    assert commandes(jouer(obs, scenario)) == [
        [Transfer(ship_id=1, item_id=2, quantity=40, direction=Direction.LOAD)],
        [Transfer(ship_id=1, item_id=1, quantity=24, direction=Direction.UNLOAD)],
    ]


def test_le_hangar_et_la_soute() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press("s")
        assert lire(app, "#hangar").splitlines()[:2] == [
            "  objet       quantité         ◫",
            "▸ ore_b             40        40",
        ]
        await pilot.press("tab")
        assert lire(app, "#soute").splitlines()[:2] == [
            "  objet   quantité      ◫",
            "▸ ore_a         25     25",
        ]

    jouer(marche(amarre=1, hangar=(0, 40), cargo=(25, 0)), scenario)


# --- Mode développement


def test_vitesse_en_mode_developpement() -> None:
    appels: list[int | None] = []

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert "dev ×1" in lire(app, "#barre")
        await pilot.press("minus")
        assert "déjà au palier le plus lent" in lire(app, "#barre")
        await pilot.press("plus", "plus")
        assert "dev ×100" in lire(app, "#barre")
        await pilot.press("plus")
        assert "déjà au palier le plus rapide" in lire(app, "#barre")
        await pilot.press("minus", "p")
        assert "dev pause" in lire(app, "#barre")
        await pilot.press("minus")
        assert "dev pause" in lire(app, "#barre")
        await pilot.press("p")
        assert "dev ×1" in lire(app, "#barre")
        await pilot.press("y")
        assert AIDE_SANS_EFFET in lire(app, "#barre")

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
        await pilot.press("enter", "space", "minus")
        assert "dev ×10" in lire(app, "#barre")
        await pilot.press("space", "plus")
        assert "dev ×100" in lire(app, "#barre")
        assert "jusqu'à l'alerte" not in lire(app, "#barre")
        await pilot.press("p", "space")
        assert "dev ×100 jusqu'à l'alerte" in lire(app, "#barre")
        await pilot.press("p")
        assert "dev pause" in lire(app, "#barre")

    jouer(en_route, scenario, appels.append)
    assert appels == [100, 1, 100, 10, 100, 100, None, 100, None]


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


def test_texte_stations() -> None:
    modele = ClientModel(ACTEUR)
    assert texte_stations(Etat(model=modele)).plain == ATTENTE
    deux = avec_stations(observation((navire(system=2),)), (1, (10, 15)), (3, (20, 15)))
    systemes = (
        SystemView(id=1, neighbors=(2,)),
        SystemView(id=2, neighbors=(1,)),
        SystemView(id=3, neighbors=()),
    )
    modele.on_update(mise_a_jour(msgspec.structs.replace(deux, systems=systemes)))
    assert texte_stations(Etat(model=modele, station_choisie=1)).plain.splitlines() == [
        "  station_1  ↦ 1  ◔ 1 min",
        "▸ station_2  inaccessible",
    ]


def test_destinations_et_fenetre_de_la_liste() -> None:
    obs = observation((navire(system=1),), stocks=(20000, None))
    assert [(i, t.plain) for i, t in destinations(obs, 1)] == [
        (1, "system_1  ↦  0 sauts  station_1"),
        (2, "system_2  ↦  1 saut  ore_a (20000)"),
        (3, "system_3  ↦  2 sauts  ore_b (?)"),
    ]
    modele = ClientModel(ACTEUR)
    assert texte_destinations(modele, 0, 5).plain == ATTENTE
    modele.on_update(mise_a_jour(obs))
    assert texte_destinations(modele, 2, 3).plain.splitlines() == [
        "system_3 : ↦  2 sauts   ◔  1 min",
        "  system_2  ↦  1 saut  ore_a (20000)",
        "▸ system_3  ↦  2 sauts  ore_b (?)",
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
    assert destinations(isole, 1)[2][1].plain == "system_3  ↦  ?  ore_b (?)"


def test_texte_barre() -> None:
    modele = ClientModel(ACTEUR)
    vide = texte_barre(Etat(model=modele), 40).plain.splitlines()
    # Les onglets à gauche, le solde à droite, une case avant le bord.
    assert vide[0].startswith(" 1 Carte   2 Marché  ") and vide[0].endswith(" ¤  —")
    assert len(vide[0]) == 39
    modele.on_update(mise_a_jour(observation((navire(docked=1),), tick=840, solde=1500)))
    etat = Etat(model=modele, onglet="station", vitesse="×10", aide="aide")
    lignes = texte_barre(etat, 70).plain.splitlines()
    assert lignes[0].startswith(" 1 Carte   2 Marché   3 ⌂ station_1  ")
    assert lignes[0].endswith(" dev ×10  ¤  1 500") and len(lignes[0]) == 69
    assert lignes[1] == " aide"


def test_texte_actions_et_la_puce_nouveau() -> None:
    actions = (("Entrée", "entrer à quai"), ("d", "aller à…"), ("q", "quitter"))
    assert texte_actions(actions, frozenset(), 120).plain == (
        " Entrée  entrer à quai    d  aller à…    q  quitter   "
    )
    assert texte_actions(actions, frozenset({"Entrée"}), 120).plain.startswith(
        "NOUVEAU  Entrée  entrer à quai   "
    )
    # Trop large pour une ligne : la barre passe à la ligne entre deux actions.
    assert texte_actions(actions, frozenset(), 30).plain.splitlines() == [
        " Entrée  entrer à quai   ",
        " d  aller à…    q  quitter   ",
    ]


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
        assert lire(app, "#touches").startswith(" ↑↓  défiler    Entrée Échap h  fermer l'aide")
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
        await pilot.press("enter")
        assert len(app.model.alerts) == 0

    jouer(arrive, scenario, fermer_l_aide=False)


def test_les_touches_du_mode_developpement_restent_actives_dans_l_aide() -> None:
    appels: list[int | None] = []

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert "Mode développement" in lire(app, "#aide-texte")
        await pilot.press("plus", "p")
        assert app.aide_ouverte
        assert "dev pause" in lire(app, "#barre")

    jouer(observation((navire(system=1),)), scenario, appels.append, fermer_l_aide=False)
    assert appels == [10, None]


def test_la_barre_dit_ce_qui_est_en_cours() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        assert lire(app, "#barre").splitlines()[1].startswith(" i  À l'arrêt à station_1")
        await pilot.press("d", "down", "enter")
        en_cours = lire(app, "#barre").splitlines()[1]
        assert en_cours.startswith(" i  Ordre envoyé : déplacer vers system_2")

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
        assert lire(app, "#stations").startswith("system_2 : ↦  0 sauts")

    jouer(observation((navire(system=2),)), scenario)


def test_z_x_zooment_et_les_bornes_affichent_la_ligne_d_aide() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        assert canevas.vue.zoom_index == 0 and canevas.vue.center == (0.5, 0.5)
        await pilot.press("x")
        assert AIDE_SANS_EFFET in lire(app, "#barre") and canevas.vue.zoom_index == 0
        await pilot.press("z", "z")
        assert canevas.vue.zoom_index == 2 and canevas.vue.center == (0.5, 0.5)
        await pilot.press("z", "z")
        assert canevas.vue.zoom_index == len(ZOOMS) - 1
        await pilot.press("z")
        assert AIDE_SANS_EFFET in lire(app, "#barre")
        await pilot.press("x")
        assert canevas.vue.zoom_index == len(ZOOMS) - 2

    jouer(observation((navire(system=1),)), scenario)


def test_les_fleches_deplacent_la_vue_et_c_la_recentre() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        await pilot.press("z", "right", "down")
        assert (canevas.vue.width, canevas.vue.height) == (80, 28)
        assert canevas.vue.center == pytest.approx(
            (0.5 + 8 / (80 * ZOOMS[1]), 0.5 + 2 / (28 * ZOOMS[1]))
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
            (depart[0] - 4 / (80 * ZOOMS[1]), depart[1] - 2 / (28 * ZOOMS[1]))
        )
        assert app.saisie is None

    jouer(observation((navire(system=1),)), scenario)


def test_le_survol_montre_la_bulle_et_le_clic_ouvre_la_liste() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        colonne, ligne = anchor(canevas.vue, canevas.positions[3])
        await pilot.hover(MapCanvas, offset=(colonne + 2, ligne))
        await pilot.pause()
        bulle = app.query_one("#bulle")
        assert bulle.display
        assert lire(app, "#bulle") == texte_bulle(app.model, 3).plain
        assert canevas.grille[ligne][colonne + 2].bg == "accent"
        await pilot.click(MapCanvas, offset=(colonne + 3, ligne))
        assert app.saisie == "destination"
        assert lire(app, "#stations").startswith("system_3 : ↦  2 sauts")
        await pilot.press("escape")
        colonne, ligne = anchor(canevas.vue, canevas.positions[1])
        await pilot.click(MapCanvas, offset=(colonne + 2, ligne))
        assert app.saisie is None
        assert "déjà dans system_1" in lire(app, "#barre")

    jouer(observation((navire(system=1),)), scenario)


def test_le_clic_est_ignore_pendant_l_aide_et_une_saisie() -> None:
    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        canevas.post_message(MapCanvas.Clic(3))
        await pilot.pause()
        assert app.aide_ouverte and app.saisie is None
        await pilot.press("escape", "m")
        canevas.post_message(MapCanvas.Clic(3))
        await pilot.pause()
        assert app.saisie == "minerai"

    jouer(observation((navire(system=1),)), scenario, fermer_l_aide=False)


def test_texte_bulle() -> None:
    modele = ClientModel(ACTEUR)
    assert texte_bulle(modele, 1).plain == ATTENTE
    modele.on_update(mise_a_jour(observation((navire(system=1, docked=1),), stocks=(20000, None))))
    assert texte_bulle(modele, 1).plain.splitlines() == [
        "system_1",
        "⌂ station_1  à quai",
        "déjà ici",
    ]
    assert texte_bulle(modele, 2).plain.splitlines() == [
        "system_2",
        "∴ ore_a  20 000",
        "↦  1 saut   ◔  1 min",
    ]
    assert texte_bulle(modele, 3).plain.splitlines()[1] == "∴ ore_b  ?"
    assert modele.observation is not None
    sans_site = msgspec.structs.replace(modele.observation, deposits=())
    modele.on_update(mise_a_jour(sans_site))
    assert texte_bulle(modele, 2).plain.splitlines()[1] == "aucun site"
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
        assert app.query_one("#carte").border_title == "Carte · 3 systèmes"
        assert lire(app, "#carte-entete") == (
            " 3 systèmes · 2 à portée · zoom ×1   molette, glisser, clic : y aller"
        )
        await pilot.press("z")
        assert "zoom ×1,5" in lire(app, "#carte-entete")
        assert lire(app, "#carte-legende") == (
            " ◆ avec station  ◆ à portée  ◆ lointain  ▲ ton vaisseau"
        )

    jouer(observation((navire(system=1),)), scenario)


# --- L'essai (docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 9 bis)

BANDEAU = "essai vente : Vends toute ta cargaison ici."


async def ouvrir(app: FourxApp, scenario: Callable[[FourxApp], None]) -> None:
    async with app.run_test(size=TAILLE) as pilot:
        await pilot.pause()
        scenario(app)


def test_le_modele_transmis_garde_son_historique_et_perd_ses_alertes() -> None:
    arrive = observation(
        (navire(system=3),), tick=840, evenements=(evenement(Arrived(ship_id=1, system_id=3)),)
    )
    modele = ClientModel(ACTEUR)
    modele.on_update(mise_a_jour(arrive))
    prix = modele.prices
    assert modele.alerts

    def scenario(app: FourxApp) -> None:
        assert app.model is modele
        assert app.model.prices is prix
        assert app.model.alerts == ()
        assert "t840 arrivée : system_3" in texte_historique(app.model).plain

    asyncio.run(ouvrir(FourxApp(ConnexionFactice(), ACTEUR, model=modele), scenario))


def test_le_bandeau_de_l_essai_et_la_taille_du_corps() -> None:
    def scenario(app: FourxApp) -> None:
        assert lire(app, "#essai") == BANDEAU
        assert place(app, "#essai") == (0, TAILLE[1] - 3, TAILLE[0], 1)
        assert app.corps() == (TAILLE[0], TAILLE[1] - 5)

    app = FourxApp(ConnexionFactice(), ACTEUR, symboles_simples=True, try_text=BANDEAU)
    asyncio.run(ouvrir(app, scenario))


def test_sans_essai_l_ecran_ne_change_pas() -> None:
    def scenario(app: FourxApp) -> None:
        assert not app.query("#essai")
        assert app.corps() == (TAILLE[0], TAILLE[1] - 4)
        assert app.model.alerts == ()

    asyncio.run(ouvrir(FourxApp(ConnexionFactice(), ACTEUR, symboles_simples=True), scenario))


def test_la_carte_dessinee_avant_les_positions_se_redessine() -> None:
    """À quai dès le premier tick, un dessin en retard peut passer avant le calcul des positions :
    la carte ne doit pas rester vide quand on l'ouvre."""

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        canevas = app.query_one(MapCanvas)
        assert app.onglet == "station" and canevas.positions == {}
        canevas.dessiner()
        await pilot.press("1")
        await pilot.pause(MapCanvas.INTERVALLE * 2)
        losanges = sum(case.char == "◆" for ligne in canevas.grille for case in ligne)
        assert losanges == 3

    jouer(marche(amarre=1), scenario)
