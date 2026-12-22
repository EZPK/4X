"""Le client Textual : l'écran rétro.

Documents : docs/designs/niveau-2-m1-noyau.md, Technical Plan, point 7 bis (touches, ordres,
alertes) et point 7 ter (palette, carte, aide), point 6 (fonction de rappel de vitesse) ;
docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7 (amendement 1) et plan détaillé,
point 8 septies (onglets, écran de station, marché unique, touches). `FourxApp` ne garde que
l'affichage, la saisie en cours et les touches ; l'état du client est dans `ClientModel`, ce que
le joueur regarde ou prépare dans `Etat`, et chaque cadre les lit. Chaque écran est la liste de
ses cadres dans `layout.SCREENS` : `FourxApp` place les cadres de l'écran courant et cache les
autres. Le client ne connaît que `schema` et `policies` (niveau 1, §1) : en mode développement, il
reçoit une simple fonction `set_speed`.

Onglets : 1 la carte, 2 le marché consulté de loin, 3 la station où le vaisseau est à quai (à quai
seulement ; s'amarrer l'ouvre). Sur un clavier AZERTY, les mêmes touches sans Majuscule marchent
aussi (& é ", et : pour la recherche).

Touches : h aide, q quitter le jeu (avec confirmation) ; e fait ce que fait Entrée, sauf dans la
recherche, où il s'écrit. À quai, sur tous les onglets : ? aide ; le cadre Station propose les
services et « quitter le quai » (↑ ↓ choisir, Entrée ouvrir). Carte : Entrée s'amarrer à la station
du système, Tab station suivante, d aller à…, m miner, z / x zoom, c recentrer, flèches déplacer la
vue. Marché de loin : ↑ ↓ station, / chercher un objet, d aller à la station choisie, g analyse.
Station : m et h, services Marché et Hangar et soute. Service Marché : ↑ ↓ objet (ou ordre, quand «
Tes ordres ici » a le focus), Tab acheter, vendre, puis « Tes ordres ici », ← → quantité (1 ; 100
avec Majuscule), Page préc. et Page suiv. prix limite, o durée, Entrée placer l'ordre, Échap
effacer, x annuler l'ordre choisi, c charger ce qu'un achat vient de livrer, g analyse. Service
Hangar et soute : ↑ ↓ objet, ← → quantité (1 ; 100 avec Majuscule), Fin tout, Tab charger ou
décharger, Entrée transférer. À la souris : molette, glisser, survol (bulle) et clic sur un système
(liste des destinations ouverte sur sa ligne). En mode développement : p pause ou reprise, + / −
accélérer / ralentir (×1, ×10, ×100), Espace avancer jusqu'à la prochaine alerte. L'aide s'ouvre au
lancement : c'est un widget superposé, et non un écran modal, pour que `FourxApp` reçoive toujours
les touches. En dessous de 120 × 36, seul un message s'affiche, et seule la touche q agit.
"""

from collections.abc import Callable

from rich.text import Text
from textual import events
from textual.app import App, ComposeResult
from textual.containers import Container, Vertical
from textual.widget import Widget
from textual.widgets import Static

from fourx.clients import layout
from fourx.clients.analysis import TAILLE_ANALYSE, Analysis, CadreAnalyse
from fourx.clients.frames import (
    CHAMPS,
    BarreEtat,
    BarreTouches,
    Bulle,
    CadreAide,
    CadreCarte,
    CadreEnCours,
    CadreHistorique,
    CadreStations,
    CadreVaisseau,
    Etat,
    MapCanvas,
    a_quai,
    destinations,
    nom_d_ecran,
    stations_proches,
    texte_bulle,
    texte_objet,
    zone_active,
)
from fourx.clients.hangar_view import CadreHangar, CadreSoute, CadreTransferer
from fourx.clients.map_view import center_on, pan, ship_position, zoom
from fourx.clients.market import books_for, funds_short, hangar_here, station_here
from fourx.clients.market_view import (
    CadreCarnet,
    CadreNouvelOrdre,
    CadreObjets,
    CadreOrdresIci,
    CadreSiTuVas,
    CadreStationsObjet,
    CadreTitre,
    ordres_ici,
)
from fourx.clients.model import ClientModel, HistoryKind
from fourx.clients.palette import PALETTE
from fourx.clients.station_view import ACTIONS_STATION, QUITTER_LE_QUAI, SERVICES, CadreStation
from fourx.clients.system_view import CadreSysteme
from fourx.clients.texts import minerai, nom_de_station, objet, systeme
from fourx.clients.units import choisir_symboles
from fourx.schema.actors import Activity
from fourx.schema.observation import Observation
from fourx.schema.orders import Command, Direction, Mine, Move, Side
from fourx.schema.protocol import Connection, TickUpdate

PALIERS = (1, 10, 100)
TAILLE_MINIMALE = (120, 36)
TAILLE_AIDE = (90, 28)
HAUT_ET_BAS = 4  # la barre d'état (2 lignes) et la barre des actions (2 lignes)
BANDEAU_ESSAI = 1  # le bandeau de l'essai, entre le corps et la barre des actions
QUITTER = "Quitter termine la partie (pas de reprise avant M5). Entrée pour confirmer."


def aide_minerai(ore_id: int) -> str:
    """La saisie du minerai, loin d'un gisement : le minerai choisi, réglable avec ← →."""
    return f"pas de gisement ici : miner ◂ {minerai(ore_id)} ▸ ? ← → changer · Entrée confirmer"


AIDE_OUVERTE = "aide ouverte : Entrée, Échap ou h pour la fermer · ↑ ↓ pour la faire défiler"
AIDE_LISTE = "destination : ↑ ↓ choisir · Entrée confirmer · Échap annuler"
AIDE_SANS_EFFET = "sans effet ici : les touches utiles sont en bas de l'écran"
AIDE_PAS_A_QUAI = "l'onglet 3 s'ouvre à quai : Entrée sur la carte, dans le système d'une station"
TOUCHES_DEV = ("p", "plus", "minus", "space")
MINERAIS = 2  # ore_a et ore_b : les minerais qu'on peut choisir de miner loin d'un gisement
TOUCHES_CARTE = ("z", "x", "c")
TOUCHES_VUE = ("left", "right", "up", "down")
TOUCHES_ONGLETS = {
    "1": "carte",
    "ampersand": "carte",
    "2": "marche",
    "é": "marche",
    "3": "station",
    "quotation_mark": "station",
}
TOUCHES_RECHERCHE = ("slash", "colon")
TOUCHES_AIDE = ("h", "question_mark", "comma")
TOUCHES_CADRE = {"tab": 1, "shift+tab": -1}
PAS = {"left": -1, "right": 1, "shift+left": -100, "shift+right": 100}
PAS_DU_PRIX = {"left": -1, "right": 1, "shift+left": -10, "shift+right": 10}
TAILLE_BULLE = (40, 7)

CADRES: dict[str, type[Widget]] = {
    cadre.NOM: cadre
    for cadre in (
        CadreCarte,
        CadreSysteme,
        CadreStations,
        CadreTitre,
        CadreObjets,
        CadreStationsObjet,
        CadreCarnet,
        CadreSiTuVas,
        CadreStation,
        CadreOrdresIci,
        CadreNouvelOrdre,
        CadreHangar,
        CadreTransferer,
        CadreSoute,
        CadreEnCours,
        CadreVaisseau,
        CadreHistorique,
    )
}
"""Chaque cadre que `layout.SCREENS` peut placer, par nom. Un cadre absent de tous les écrans
(« Vaisseau », « Historique », « En cours ») reste disponible : l'ajouter à un écran ne demande
de changer que `SCREENS`."""


def message_petite_fenetre(largeur: int, hauteur: int) -> str:
    return (
        f"Agrandis la fenêtre : {TAILLE_MINIMALE[0]} colonnes × {TAILLE_MINIMALE[1]} lignes au "
        f"moins (actuellement {largeur} × {hauteur})."
    )


def feuille_de_style() -> str:
    p = PALETTE
    return f"""
    Screen {{ layers: base ombre aide; background: {p["fond"]}; color: {p["texte"]}; }}
    #ecran {{ height: 100%; }}
    #petite {{ display: none; padding: 1 2; color: {p["texte"]}; }}
    #barre {{ height: 2; background: {p["fond"]}; }}
    #corps {{ height: 1fr; }}
    #corps > * {{ position: absolute; }}
    #carte {{
        background: {p["fond"]};
        color: {p["texte"]};
        border: round {p["trait"]};
        border-title-color: {p["texte"]};
    }}
    #carte-entete, #carte-legende {{ height: 1; background: {p["fond"]}; }}
    #carte-canevas {{ height: 1fr; }}
    .cadre {{
        background: {p["cadre"]};
        border: round {p["trait"]};
        border-title-color: {p["texte"]};
        padding: 0 1;
        overflow: hidden hidden;
    }}
    #titre {{ background: {p["fond"]}; border: none; padding: 0 1; }}
    #station {{ border-title-color: {p["station"]}; }}
    #nouvel-ordre, #transferer {{ border-title-color: {p["vaisseau"]}; }}
    #corps > .actif {{ border: heavy {p["accent"]}; border-title-color: {p["accent"]}; }}
    #touches {{ height: 2; background: {p["fond"]}; color: {p["texte"]}; }}
    #essai {{ height: {BANDEAU_ESSAI}; background: {p["cadre"]}; color: {p["accent"]}; }}
    #aide, #ombre {{
        position: absolute;
        width: {TAILLE_AIDE[0]};
        height: {TAILLE_AIDE[1]};
    }}
    #aide {{ layer: aide; border: round {p["accent"]}; overflow-y: auto; }}
    #bulle {{
        position: absolute;
        layer: ombre;
        display: none;
        width: {TAILLE_BULLE[0]};
        height: auto;
        max-height: {TAILLE_BULLE[1]};
        background: {p["cadre"]};
        color: {p["texte"]};
        border: round {p["accent"]};
        padding: 0 1;
    }}
    #analyse {{
        position: absolute;
        layer: ombre;
        display: none;
        width: {TAILLE_ANALYSE[0]};
        height: {TAILLE_ANALYSE[1]};
        border: round {p["accent"]};
        border-title-color: {p["accent"]};
        border-subtitle-color: {p["texte_attenue"]};
    }}
    #ombre {{ layer: ombre; background: {p["ombre"]}; }}
    """


class FourxApp(App[None]):
    TITLE = "4X"
    ENABLE_COMMAND_PALETTE = False
    CSS = feuille_de_style()

    def __init__(
        self,
        connection: Connection,
        actor_id: int,
        set_speed: Callable[[int | None], None] | None = None,
        symboles_simples: bool = False,
        model: ClientModel | None = None,
        try_text: str | None = None,
    ) -> None:
        """`model` : le modèle de la préparation d'un essai, gardé tel quel, sans ses alertes ;
        `try_text` : le texte du bandeau de l'essai (docs/designs/niveau-2-j1-commerce.md, plan
        détaillé, point 9 bis)."""
        super().__init__()
        choisir_symboles(symboles_simples)
        self.connection = connection
        if model is None:
            model = ClientModel(actor_id)
        else:
            model.clear_alerts()
        self.model = model
        self.try_text = try_text
        self.etat = Etat(model=self.model)
        self.set_speed = set_speed
        self.analyse = Analysis(station_id=1)
        self.aide_ouverte = True
        self.petite_fenetre = False
        self.taille = (0, 0)
        self.minerai_a_miner: int | None = None
        self.palier = 1
        self.en_pause = False
        self.en_avance = False
        self.possibles_avant: frozenset[str] = frozenset()
        self.etait_a_quai = False

    # Raccourcis vers l'état de l'interface, lus par les tests et par les cadres.

    @property
    def onglet(self) -> str:
        return self.etat.onglet

    @property
    def saisie(self) -> str | None:
        return self.etat.saisie

    @saisie.setter
    def saisie(self, valeur: str | None) -> None:
        self.etat.saisie = valeur

    @property
    def aide(self) -> str:
        return self.etat.aide

    @aide.setter
    def aide(self, valeur: str) -> None:
        self.etat.aide = valeur

    def compose(self) -> ComposeResult:
        yield Static("", markup=False, id="petite")
        with Vertical(id="ecran"):
            yield BarreEtat()
            with Container(id="corps"):
                for fabrique in CADRES.values():
                    yield fabrique()
            if self.try_text is not None:
                yield Static(self.try_text, markup=False, id="essai")
            yield BarreTouches()
        yield Static("", id="ombre")
        yield CadreAnalyse()
        yield CadreAide()
        yield Bulle()

    def on_mount(self) -> None:
        for nom in CADRES:
            if nom != "carte":
                self.query_one(f"#{nom}").add_class("cadre")
        for ident in ("#aide", "#analyse"):
            self.query_one(ident).add_class("cadre")
        self.placer(self.size.width, self.size.height)
        self.rafraichir()
        self.run_worker(self.recevoir(), exclusive=True)

    def on_resize(self, event: events.Resize) -> None:
        self.placer(event.size.width, event.size.height)
        self.rafraichir()

    def placer(self, largeur: int, hauteur: int) -> None:
        """Centre l'aide, son ombre et l'analyse ; en dessous de 120 × 36, n'affiche que le
        message."""
        self.taille = (largeur, hauteur)
        self.petite_fenetre = largeur < TAILLE_MINIMALE[0] or hauteur < TAILLE_MINIMALE[1]
        x = max((largeur - TAILLE_AIDE[0]) // 2, 0)
        y = max((hauteur - TAILLE_AIDE[1]) // 2, 0)
        self.query_one("#aide").styles.offset = (x, y)
        self.query_one("#ombre").styles.offset = (x + 2, y + 1)
        x = max((largeur - TAILLE_ANALYSE[0]) // 2, 0)
        y = max((hauteur - TAILLE_ANALYSE[1]) // 2, 0)
        self.query_one("#analyse").styles.offset = (x, y)

    async def recevoir(self) -> None:
        while True:
            self.recevoir_mise_a_jour(await self.connection.next_update())

    def recevoir_mise_a_jour(self, update: TickUpdate) -> None:
        """Passe la mise à jour au modèle, soumet sa réponse ; pendant l'avance jusqu'à la
        prochaine alerte, une nouvelle alerte remet la vitesse à ×1. S'amarrer ouvre l'onglet 3 ;
        se désamarrer le ferme. Une action qui vient de devenir possible est marquée
        « NOUVEAU »."""
        avant = len(self.model.alerts)
        historique = len(self.model.history)
        reponse = self.model.on_update(update)
        refus = [e.text for e in self.model.history[historique:] if e.kind is HistoryKind.REFUSAL]
        if refus:
            self.aide = refus[-1]  # un refus se lit dans la barre d'état jusqu'à la touche suivante
        if reponse is not None:
            self.connection.submit(reponse)
        if self.en_avance and len(self.model.alerts) > avant:
            self.en_avance = False
            self.palier = 1
            self.vitesse(1)
        quai = a_quai(self.model) is not None
        if quai and not self.etait_a_quai:
            self.ouvrir_l_onglet("station")  # s'amarrer ouvre l'onglet 3
        elif self.etat.onglet == "station" and not quai:
            self.ouvrir_l_onglet("carte")
        self.etait_a_quai = quai
        possibles = self.nouveautes_possibles()
        self.etat.nouveau = (self.etat.nouveau | (possibles - self.possibles_avant)) & possibles
        self.possibles_avant = possibles
        self.rafraichir()

    # --- Écrans et cadres

    def ecran(self) -> str:
        """Le nom de l'écran courant dans `layout.SCREENS`."""
        return nom_d_ecran(self.etat)

    def corps(self) -> tuple[int, int]:
        """La taille du corps de l'écran, entre la barre d'état et la barre des actions."""
        largeur, hauteur = self.taille
        bandeau = 0 if self.try_text is None else BANDEAU_ESSAI
        return largeur, max(hauteur - HAUT_ET_BAS - bandeau, 0)

    def disposer(self) -> None:
        """Montre les cadres de l'écran courant, à leur place, et cache les autres ; le
        cadre actif a un bord épais, sauf sous l'aide ou l'analyse, qui reçoivent les touches."""
        couvert = self.aide_ouverte or self.saisie == "analyse"
        actif = None if couvert else zone_active(self.etat)
        cadres = {cadre.name: cadre for cadre in layout.SCREENS[self.ecran()]}
        largeur, hauteur = self.corps()
        for nom in CADRES:
            widget = self.query_one(f"#{nom}")
            cadre = cadres.get(nom)
            widget.display = cadre is not None
            widget.set_class(nom == actif, "actif")
            if cadre is not None:
                x, y, w, h = layout.place(cadre, largeur, hauteur)
                widget.styles.offset = (x, y)
                widget.styles.width = w
                widget.styles.height = h

    # --- Affichage

    def libelle_vitesse(self) -> str | None:
        if self.set_speed is None:
            return None
        if self.en_pause:
            return "pause"
        if self.en_avance:
            return "×100 jusqu'à l'alerte"
        return f"×{self.palier}"

    def rafraichir(self) -> None:
        petite = self.query_one("#petite", Static)
        petite.display = self.petite_fenetre
        self.query_one("#ecran").display = not self.petite_fenetre
        aide_visible = self.aide_ouverte and not self.petite_fenetre
        self.query_one(CadreAide).display = aide_visible
        self.query_one("#ombre").display = aide_visible
        fenetre = self.query_one(CadreAnalyse)
        fenetre.display = self.saisie == "analyse" and not self.petite_fenetre
        if self.petite_fenetre:
            message = message_petite_fenetre(*self.taille)
            petite.update(message + ("\n\n" + QUITTER if self.saisie == "quitter" else ""))
            return
        self.etat.vitesse = self.libelle_vitesse()
        self.disposer()
        for cadre in layout.SCREENS[self.ecran()]:
            self.query_one(f"#{cadre.name}").montrer(self.etat)  # type: ignore[attr-defined]
        if self.saisie == "analyse":
            fenetre.montrer(self.model, self.analyse, self.etat.ordre.item_id)
        if aide_visible:
            self.query_one(CadreAide).montrer(self.model, self.set_speed is not None)
        self.query_one(BarreEtat).montrer(self.etat)
        self.query_one(BarreTouches).montrer(self.actions(), self.etat.nouveau)

    # --- Ce qui est possible

    def station_du_systeme(self) -> int | None:
        """La station où s'amarrer : celle du système du vaisseau, s'il y est arrêté et pas déjà
        amarré."""
        navire = self.model.vaisseau()
        obs = self.model.observation
        if navire is None or obs is None or navire.docked_station_id is not None:
            return None
        if navire.activity is Activity.EN_ROUTE:
            return None
        ici = station_here(obs)
        return None if ici is None else ici.id

    def nouveautes_possibles(self) -> frozenset[str]:
        """Les touches des actions qui peuvent porter la puce « NOUVEAU » et sont possibles :
        s'amarrer (Entrée, sur la carte) et charger ce qu'un achat vient de livrer (l)."""
        possibles = set()
        if self.station_du_systeme() is not None:
            possibles.add("Entrée")
        if self.model.delivered is not None and a_quai(self.model) is not None:
            possibles.add("l")
        return frozenset(possibles)

    def actions(self) -> tuple[tuple[str, str], ...]:
        """La barre des actions : les touches possibles maintenant, et ce qu'elles font."""
        aide = ("h", "aide")
        cadre = ("Tab", "cadre suivant")
        quitter = (("q", "quitter"),)
        if self.aide_ouverte:
            return (("↑↓", "défiler"), ("Entrée Échap h", "fermer l'aide"))
        saisies = {
            "destination": (("↑↓", "choisir"), ("Entrée", "y aller"), ("Échap", "annuler")),
            "miner": (("Entrée", "confirmer"), ("Échap", "annuler")),
            "quitter": (("Entrée", "confirmer"), ("Échap", "annuler")),
            "minerai": (("←→", "minerai"), ("Entrée", "miner"), ("Échap", "annuler")),
            "analyse": (("↑↓", "station"), ("←→", "période"), ("o", "outils"), ("Échap", "fermer")),
            "recherche": (
                ("lettres", "chercher"),
                ("←→", "curseur"),
                ("↑↓", "objet"),
                ("Entrée Échap", "fermer"),
            ),
        }
        if self.saisie in saisies:
            return saisies[self.saisie]
        if self.etat.onglet == "carte":
            liste: list[tuple[str, str]] = []
            ici = self.station_du_systeme()
            if ici is not None:
                liste.append(("Entrée", f"entrer à quai à {nom_de_station(ici)}"))
            liste += [cadre, ("d", "aller à…"), ("m", "miner")]
            if zone_active(self.etat) == "stations":
                liste.append(("↑↓", "station"))
            else:
                liste.append(("←↑↓→", "déplacer la vue"))
            liste += [("z x", "zoom"), ("c", "recentrer")]
            liste += [("2", "marché"), aide, *quitter]
            return tuple(liste)
        if self.etat.onglet == "marche":
            choisie = self.station_de_loin()
            aller = "" if choisie is None else nom_de_station(choisie)
            return (
                ("↑↓", "objet" if zone_active(self.etat) == "objets" else "station"),
                cadre,
                ("/", "chercher un objet"),
                ("d", f"aller à {aller}"),
                ("g", "analyse"),
                ("1", "carte"),
                aide,
                *quitter,
            )
        if zone_active(self.etat) == "station":
            action = ACTIONS_STATION[self.etat.action_station % len(ACTIONS_STATION)]
            ouvrir = "quitter le quai" if action[0] == QUITTER_LE_QUAI else f"ouvrir {action[1]}"
            return (("↑↓", "choisir"), ("Entrée", ouvrir), cadre, aide, *quitter)
        if self.etat.service == "hangar":
            return (
                ("↑↓", "objet"),
                ("←→", "quantité"),
                ("Fin", "tout"),
                ("Entrée", "charger" if zone_active(self.etat) == "hangar" else "décharger"),
                ("Tab", "l'autre cadre"),
                ("s", "marché"),
                aide,
                *quitter,
            )
        liste = []
        livre = self.model.delivered
        obs = self.model.observation
        if livre is not None and obs is not None:
            quoi = f"{livre[1]} {objet(obs, livre[0])}"
            liste.append(("l", f"charger {quoi} dans la soute"))
        zone = zone_active(self.etat)
        if zone == "objets":
            liste += [("↑↓", "objet"), ("Entrée", "préparer l'ordre"), ("/", "chercher")]
        elif zone == "ordres-ici":
            if ordres_ici(self.etat):
                liste += [("↑↓", "ordre"), ("Suppr", "annuler l'ordre choisi")]
        else:
            liste += [("↑↓", "champ"), ("←→", "régler")]
            if self.etat.ordre.side is Side.SELL:
                liste.append(("Fin", "tout"))
            liste.append(("Entrée", "placer l'ordre"))
            liste.append(("Échap", "effacer"))
        liste += [cadre, ("g", "analyse"), ("s", "hangar et soute"), aide, *quitter]
        return tuple(liste)

    def station_de_loin(self) -> int | None:
        """La station choisie au marché de loin."""
        obs = self.model.observation
        if obs is None or not obs.own_ships:
            return None
        lignes = books_for(obs, self.etat.ordre.item_id)
        if not lignes:
            return None
        return lignes[self.etat.station_choisie % len(lignes)].station_id

    # --- Ordres

    def envoyer(self, command: Command) -> None:
        self.connection.submit(self.model.send(command))

    def vitesse(self, facteur: int | None) -> None:
        if self.set_speed is not None:
            self.set_speed(facteur)

    # --- Touches

    def on_key(self, event: events.Key) -> None:
        event.stop()
        self.aide = ""
        self.etat.nouveau = frozenset()
        if self.petite_fenetre:
            self.dans_la_petite_fenetre(event.key)
        elif self.aide_ouverte:
            self.dans_l_aide(event.key)
        elif self.saisie == "recherche":
            self.dans_la_recherche(event)
        else:
            self.touche("enter" if event.key == "e" else event.key)
        self.rafraichir()

    def dans_la_petite_fenetre(self, touche: str) -> None:
        """Seule q agit, avec sa confirmation."""
        if self.saisie == "quitter":
            if touche in ("enter", "e"):
                self.exit()
            elif touche == "escape":
                self.saisie = None
        elif touche == "q":
            self.saisie = "quitter"

    def dans_l_aide(self, touche: str) -> None:
        if touche in ("enter", "e", "escape", *TOUCHES_AIDE):
            self.aide_ouverte = False
        elif touche in ("up", "down"):
            cadre = self.query_one(CadreAide)
            if touche == "up":
                cadre.scroll_up(animate=False)
            else:
                cadre.scroll_down(animate=False)
        elif touche == "q":
            self.aide_ouverte = False
            self.saisie = "quitter"
            self.aide = QUITTER
        elif self.set_speed is not None and touche in TOUCHES_DEV:
            self.developpement(touche)
        else:
            self.aide = AIDE_OUVERTE

    def ouvrir_l_aide(self) -> None:
        self.saisie = None
        self.aide_ouverte = True
        self.query_one(CadreAide).scroll_home(animate=False)

    def touche(self, touche: str) -> None:
        if touche in TOUCHES_AIDE:
            self.ouvrir_l_aide()  # même pendant une saisie, qu'il annule
        elif self.saisie is not None:
            self.dans_la_saisie(touche)
        elif touche in TOUCHES_ONGLETS:
            self.ouvrir_l_onglet(TOUCHES_ONGLETS[touche])
        elif touche == "q":
            self.saisie = "quitter"
            self.aide = QUITTER
        elif touche in TOUCHES_CADRE:
            zones = layout.ZONES[self.ecran()]
            rang = zones.index(zone_active(self.etat)) + TOUCHES_CADRE[touche]
            self.activer(zones[rang % len(zones)])
        elif self.etat.onglet == "carte" and self.carte(touche):
            pass
        elif self.etat.onglet == "marche" and self.marche_de_loin(touche):
            pass
        elif self.etat.onglet == "station" and self.station(touche):
            pass
        elif self.set_speed is not None and touche in TOUCHES_DEV:
            self.developpement(touche)
        elif touche == "enter" and self.model.alerts:
            self.model.acknowledge()
        else:
            self.aide = AIDE_SANS_EFFET

    def activer(self, zone: str) -> None:
        """Rend un cadre actif ; vide : le premier de l'écran. Au hangar, le cadre actif est celui
        d'où part le transfert : le hangar pour charger, la soute pour décharger."""
        self.etat.zone = zone
        self.etat.champ = CHAMPS.index("quantité")
        if zone == "station":
            self.etat.action_station = [a[0] for a in ACTIONS_STATION].index(self.etat.service)
        if self.ecran() == "station-hangar":
            sens = Direction.LOAD if zone_active(self.etat) == "hangar" else Direction.UNLOAD
            if self.etat.transfert.direction is not sens:
                self.etat.transfert.switch()
            self.choisir_a_transferer(0)

    def quitter_le_quai(self) -> None:
        """« Quitter le quai », dans le cadre Station : désamarre et revient à la carte."""
        message = self.model.undock()
        if message is not None:
            self.connection.submit(message)
        self.ouvrir_l_onglet("carte")

    def ouvrir_l_onglet(self, onglet: str) -> None:
        if onglet == "station" and a_quai(self.model) is None:
            self.aide = AIDE_PAS_A_QUAI
            return
        self.etat.onglet = onglet
        self.etat.station_choisie = 0
        self.activer("")
        self.query_one(Bulle).display = False

    def ouvrir_l_analyse(self, station_id: int | None) -> None:
        if station_id is None:
            self.aide = "en attente du premier tick"
            return
        self.saisie = "analyse"
        self.query_one(Bulle).display = False
        self.analyse.station_id = station_id

    # --- La carte

    def carte(self, touche: str) -> bool:
        """Les touches de la carte ; False si la touche n'y fait rien."""
        navire = self.model.vaisseau()
        obs = self.model.observation
        if touche in TOUCHES_CARTE:
            self.vue_de_la_carte(touche)
            return True
        dans_la_liste = zone_active(self.etat) == "stations"
        if touche in TOUCHES_VUE and not dans_la_liste:
            self.vue_de_la_carte(touche)
            return True
        if touche not in ("enter", "up", "down", "d", "m"):
            return False
        if navire is None or obs is None:
            self.aide = "en attente du premier tick"
            return True
        if touche == "enter":
            ici = self.station_du_systeme()
            if ici is None:
                return False
            message = self.model.dock(ici)
            if message is not None:
                self.connection.submit(message)
            if self.model.alerts:  # Entrée acquitte aussi l'alerte la plus ancienne
                self.model.acknowledge()
        elif touche in ("up", "down"):
            self.choisir_une_station(obs, 1 if touche == "down" else -1)
        elif touche == "d":
            lignes = stations_proches(obs, navire)
            cible = navire.system_id
            if self.etat.station_choisie and lignes:
                ident = lignes[self.etat.station_choisie % len(lignes)][0]
                cible = next(s.system_id for s in obs.stations if s.id == ident)
            self.ouvrir_la_liste(cible)
        else:
            self.miner(navire.system_id)
        return True

    def choisir_une_station(self, obs: Observation, pas: int) -> None:
        self.etat.station_choisie = (self.etat.station_choisie + pas) % max(len(obs.stations), 1)

    def miner(self, system_id: int) -> None:
        obs = self.model.observation
        assert obs is not None
        ici = [d for d in obs.deposits if d.system_id == system_id]
        if ici:
            self.saisie = "miner"
            self.minerai_a_miner = ici[0].ore_id
            self.aide = (
                f"miner {minerai(ici[0].ore_id)} dans {systeme(system_id)} ? "
                "Entrée confirmer · Échap annuler"
            )
        else:
            self.saisie = "minerai"
            self.minerai_a_miner = 1
            self.aide = aide_minerai(1)

    def vue_de_la_carte(self, touche: str) -> None:
        """z / x : zoom avant et arrière autour du centre ; c : recentrer sur le vaisseau ;
        flèches : déplacer la vue d'un dixième de la zone visible."""
        canevas = self.query_one(MapCanvas)
        vue = canevas.vue
        if touche in ("z", "x"):
            nouvelle = zoom(vue, 1 if touche == "z" else -1, None)
        elif touche == "c":
            position = ship_position(self.model, canevas.positions)
            if position is None:
                self.aide = "en attente du premier tick"
                return
            nouvelle = center_on(vue, position)
        else:
            dx = max(vue.width // 10, 1)
            dy = max(vue.height // 10, 1)
            decalages = {"left": (-dx, 0), "right": (dx, 0), "up": (0, -dy), "down": (0, dy)}
            nouvelle = pan(vue, *decalages[touche])
        if nouvelle == vue:
            self.aide = AIDE_SANS_EFFET
            return
        canevas.changer_vue(nouvelle)

    def ouvrir_la_liste(self, cible: int) -> None:
        """Ouvre la liste des destinations sur la ligne du système `cible`."""
        obs = self.model.observation
        if obs is None:
            return
        self.saisie = "destination"
        self.aide = AIDE_LISTE
        self.etat.choix = next((i for i, s in enumerate(obs.systems) if s.id == cible), 0)

    # --- Le marché de loin

    def marche_de_loin(self, touche: str) -> bool:
        obs = self.model.observation
        if touche not in ("up", "down", "d", "g", *TOUCHES_RECHERCHE):
            return False
        if obs is None or not obs.own_ships:
            self.aide = "en attente du premier tick"
        elif touche in TOUCHES_RECHERCHE:
            self.ouvrir_la_recherche()
        elif touche in ("up", "down"):
            pas = 1 if touche == "down" else -1
            if zone_active(self.etat) == "objets":
                self.etat.ordre.select(obs, pas)
            else:
                self.choisir_une_station(obs, pas)
        elif touche == "g":
            self.ouvrir_l_analyse(self.station_de_loin())
        else:
            choisie = self.station_de_loin()
            vue = next((s for s in obs.stations if s.id == choisie), None)
            if vue is not None and vue.system_id != obs.own_ships[0].system_id:
                self.envoyer(Move(ship_id=obs.own_ships[0].id, target_system_id=vue.system_id))
            else:
                self.aide = "tu y es déjà : Entrée sur la carte pour entrer à quai"
        return True

    def ouvrir_la_recherche(self) -> None:
        self.activer("objets")
        self.saisie = "recherche"
        self.etat.curseur = len(self.etat.ordre.text)

    def dans_la_recherche(self, event: events.Key) -> None:
        """Les caractères s'insèrent au curseur ; ← → Début Fin le déplacent ; Retour arrière et
        Suppr effacent avant et sous lui ; ↑ ↓ choisissent l'objet ; Entrée ou Échap la ferme."""
        obs = self.model.observation
        ordre = self.etat.ordre
        if event.key in ("enter", "escape") or obs is None:
            self.saisie = None
            return
        texte, curseur = ordre.text, min(self.etat.curseur, len(ordre.text))
        deplacements = {"left": curseur - 1, "right": curseur + 1, "home": 0, "end": len(texte)}
        if event.key in ("up", "down"):
            ordre.select(obs, 1 if event.key == "down" else -1)
        elif event.key in deplacements:
            curseur = deplacements[event.key]
        elif event.key == "backspace" and curseur:
            texte, curseur = texte[: curseur - 1] + texte[curseur:], curseur - 1
        elif event.key == "delete":
            texte = texte[:curseur] + texte[curseur + 1 :]
        elif event.is_printable and event.character is not None:
            texte, curseur = texte[:curseur] + event.character + texte[curseur:], curseur + 1
        if texte != ordre.text:
            ordre.search(obs, texte)
        self.etat.curseur = min(max(curseur, 0), len(texte))

    # --- La station

    def station(self, touche: str) -> bool:
        obs = self.model.observation
        if obs is None or a_quai(self.model) is None:
            return False
        if touche == "s":
            services = [ident for ident, _, _ in SERVICES]
            rang = services.index(self.etat.service) + 1
            self.etat.service = services[rang % len(services)]
            self.activer("")
            return True
        if zone_active(self.etat) == "station" and touche in ("up", "down", "enter"):
            self.actions_de_la_station(touche)
            return True
        if self.etat.service == "hangar":
            return self.hangar(touche)
        return self.service_marche(touche)

    def actions_de_la_station(self, touche: str) -> None:
        """Le cadre Station : ↑ ↓ choisissent un service ou « quitter le quai », Entrée l'ouvre."""
        rang = self.etat.action_station
        if touche in ("up", "down"):
            pas = -1 if touche == "up" else 1
            self.etat.action_station = min(max(rang + pas, 0), len(ACTIONS_STATION) - 1)
            return
        ident = ACTIONS_STATION[rang][0]
        if ident == QUITTER_LE_QUAI:
            self.quitter_le_quai()
            return
        self.etat.service = ident
        self.activer("")

    def service_marche(self, touche: str) -> bool:
        obs = self.model.observation
        assert obs is not None
        if touche in TOUCHES_RECHERCHE:
            self.ouvrir_la_recherche()
        elif touche == "l":
            message = self.model.load_delivered()
            if message is None:
                self.aide = "rien de nouveau à charger"
            else:
                self.connection.submit(message)
        elif touche == "g":
            ici = a_quai(self.model)
            self.ouvrir_l_analyse(None if ici is None else ici.id)
        elif zone_active(self.etat) == "objets":
            if touche in ("up", "down"):
                self.etat.ordre.select(obs, 1 if touche == "down" else -1)
            elif touche == "enter":
                self.activer("nouvel-ordre")
            else:
                return False
        elif zone_active(self.etat) == "ordres-ici":
            return self.ordres_places(touche)
        else:
            return self.nouvel_ordre(touche, obs)
        return True

    def ordres_places(self, touche: str) -> bool:
        """Les touches de « Tes ordres ici »."""
        mes_ordres = ordres_ici(self.etat)
        if touche not in ("up", "down", "delete") or not mes_ordres:
            return False
        if touche == "delete":
            choisi = mes_ordres[self.etat.ordre_choisi % len(mes_ordres)]
            message = self.model.cancel(choisi.id)
            if message is not None:
                self.connection.submit(message)
        else:
            pas = 1 if touche == "down" else -1
            self.etat.ordre_choisi = (self.etat.ordre_choisi + pas) % len(mes_ordres)
        return True

    def nouvel_ordre(self, touche: str, obs: Observation) -> bool:
        """Les touches de « Nouvel ordre » : ↑ ↓ choisissent le champ, ← → le règlent."""
        ordre = self.etat.ordre
        if touche in ("up", "down"):
            pas = 1 if touche == "down" else -1
            self.etat.champ = min(max(self.etat.champ + pas, 0), len(CHAMPS) - 1)
        elif touche in PAS:
            self.regler(CHAMPS[self.etat.champ], touche, obs)
        elif touche == "end":
            if ordre.available(obs) is None:
                self.aide = "Fin sert à tout vendre : pour un achat, règle la quantité avec ← →"
            else:
                ordre.everything(obs)
        elif touche == "escape":
            ordre.clear()
            self.activer("objets")
        elif touche == "enter":
            self.placer_l_ordre()
        else:
            return False
        return True

    def regler(self, champ: str, touche: str, obs: Observation) -> None:
        ordre = self.etat.ordre
        if champ == "sens":
            ordre.switch()
        elif champ == "quantité":
            ordre.change_quantity(obs, PAS[touche])
            if PAS[touche] > 0 and ordre.available(obs) == ordre.quantity:
                self.aide = "tu n'en as pas plus"
        elif champ == "prix":
            ordre.change_price(obs, PAS_DU_PRIX[touche])
        else:
            durees = len(obs.public_tunables.order_durations)
            for _ in range(1 if PAS[touche] > 0 else durees - 1):  # reculer : faire le tour
                ordre.next_duration(obs)

    def placer_l_ordre(self) -> None:
        obs = self.model.observation
        assert obs is not None
        ordre = self.etat.ordre
        projet = ordre.draft(obs)
        if projet is None or ordre.quantity == 0:
            self.aide = "choisis d'abord une quantité : ← → (100 avec Majuscule)"
            return
        if funds_short(obs, ordre.side, projet):
            quoi = "cet ordre" if ordre.side is Side.BUY else "les frais de ce qui entre en file"
            self.aide = f"pas assez d'argent pour {quoi}"
            return
        message = self.model.place(
            ordre.side,
            ordre.item_id,
            ordre.quantity,
            ordre.price(obs),
            ordre.duration(obs),
            ordre.source(obs),
        )
        if message is not None:
            self.connection.submit(message)
            ordre.clear()

    def hangar(self, touche: str) -> bool:
        obs = self.model.observation
        assert obs is not None
        transfert = self.etat.transfert
        if touche in ("up", "down"):
            self.choisir_a_transferer(1 if touche == "down" else -1)
        elif touche in PAS:
            transfert.change(obs, PAS[touche])
        elif touche == "end":
            transfert.everything(obs)
        elif touche == "enter":
            if transfert.quantity == 0:
                self.aide = "choisis d'abord une quantité : ← →, ou Fin pour tout"
                return True
            sens = "charger" if transfert.direction is Direction.LOAD else "décharger"
            message = self.model.transfer(
                transfert.item_id, transfert.quantity, transfert.direction
            )
            if message is not None:
                self.connection.submit(message)
                self.aide = f"{sens} {transfert.quantity} {objet(obs, transfert.item_id)} : envoyé"
                transfert.quantity = 0
        else:
            return False
        return True

    def choisir_a_transferer(self, pas: int) -> None:
        """L'objet suivant (1), précédent (−1), ou le même (0), parmi ceux du cadre actif ; le
        premier si l'objet choisi n'y est pas. La quantité repart de zéro si l'objet change."""
        obs = self.model.observation
        if obs is None or not obs.own_ships:
            return
        charger = self.etat.transfert.direction is Direction.LOAD
        contenu = hangar_here(obs) if charger else obs.own_ships[0].cargo
        presents = [ident for ident, q in enumerate(contenu, start=1) if q]
        if not presents:
            return
        choisi = presents[0]
        if self.etat.transfert.item_id in presents:
            rang = presents.index(self.etat.transfert.item_id) + pas
            choisi = presents[min(max(rang, 0), len(presents) - 1)]
        if choisi != self.etat.transfert.item_id:
            self.etat.transfert.item_id = choisi
            self.etat.transfert.quantity = 0

    # --- Souris

    def on_click(self, event: events.Click) -> None:
        """Un clic dans un cadre qui reçoit les touches le rend actif ; ignoré pendant une saisie
        ou quand l'aide est ouverte."""
        if self.saisie is not None or self.aide_ouverte or self.petite_fenetre:
            return
        widget = event.widget
        if widget is None:
            return
        for noeud in widget.ancestors_with_self:
            if noeud.id in layout.ZONES[self.ecran()] and noeud.id != zone_active(self.etat):
                self.activer(noeud.id)
                self.rafraichir()
                return

    def on_map_canvas_clic(self, message: MapCanvas.Clic) -> None:
        """Un clic sur un système : la liste des destinations s'ouvre sur sa ligne ; ignoré
        pendant une saisie ou quand l'aide est ouverte."""
        navire = self.model.vaisseau()
        if self.saisie is not None or self.aide_ouverte or self.petite_fenetre or navire is None:
            return
        self.aide = ""
        if message.ident == navire.system_id:
            self.aide = f"déjà dans {systeme(message.ident)}"
        else:
            self.ouvrir_la_liste(message.ident)
        self.rafraichir()

    def on_map_canvas_survol(self, message: MapCanvas.Survol) -> None:
        ident = message.ident
        texte = None if ident is None else texte_bulle(self.model, ident)
        self.montrer_la_bulle(texte, message.x, message.y)

    def on_cadre_objets_survol(self, message: CadreObjets.Survol) -> None:
        obs = self.model.observation
        ident = message.ident
        texte = None if ident is None or obs is None else texte_objet(obs, ident)
        self.montrer_la_bulle(texte, message.x, message.y)

    def montrer_la_bulle(self, texte: Text | None, pointeur_x: int, pointeur_y: int) -> None:
        """La bulle : deux cases à droite et en dessous du pointeur ; à gauche ou au-dessus près
        des bords."""
        bulle = self.query_one(Bulle)
        if texte is None or self.aide_ouverte or self.saisie == "analyse":
            bulle.display = False
            return
        largeur, hauteur = self.taille
        x, y = pointeur_x + 2, pointeur_y + 2
        if x + TAILLE_BULLE[0] > largeur:
            x = max(pointeur_x - 2 - TAILLE_BULLE[0], 0)
        if y + TAILLE_BULLE[1] > hauteur:
            y = max(pointeur_y - 2 - TAILLE_BULLE[1], 0)
        bulle.styles.offset = (x, y)
        bulle.update(texte)
        bulle.display = True

    # --- Saisies

    def dans_la_saisie(self, touche: str) -> None:
        if touche == "escape":
            self.saisie = None
            return
        navire = self.model.vaisseau()
        obs = self.model.observation
        if self.saisie == "quitter":
            if touche == "enter":
                self.exit()
            else:
                self.aide = QUITTER
        elif navire is None or obs is None:
            self.saisie = None
        elif self.saisie == "analyse":
            self.analyse.key(self.model, self.etat.ordre.item_id, touche)
        elif self.saisie == "destination":
            lignes = destinations(obs, navire.system_id)
            self.aide = AIDE_LISTE
            if touche == "up":
                self.etat.choix = max(self.etat.choix - 1, 0)
            elif touche == "down":
                self.etat.choix = min(self.etat.choix + 1, len(lignes) - 1)
            elif touche == "enter":
                self.saisie = None
                self.aide = ""
                cible = lignes[self.etat.choix][0]
                self.envoyer(Move(ship_id=navire.id, target_system_id=cible))
        elif self.saisie == "miner":
            if touche == "enter" and self.minerai_a_miner is not None:
                self.saisie = None
                self.envoyer(Mine(ship_id=navire.id, ore_id=self.minerai_a_miner))
            else:
                self.aide = "Entrée confirmer le minage · Échap annuler"
        elif self.saisie == "minerai":
            choisi = self.minerai_a_miner or 1
            if touche in ("left", "right"):
                choisi = (choisi - 1 + (1 if touche == "right" else -1)) % MINERAIS + 1
                self.minerai_a_miner = choisi
                self.aide = aide_minerai(choisi)
            elif touche == "enter":
                self.saisie = None
                self.envoyer(Mine(ship_id=navire.id, ore_id=choisi))
            else:
                self.aide = aide_minerai(choisi)

    def developpement(self, touche: str) -> None:
        if touche == "p":
            self.en_avance = False
            self.en_pause = not self.en_pause
            self.vitesse(None if self.en_pause else self.palier)
            return
        if touche == "space":
            if self.model.alerts:
                self.aide = "acquittez d'abord l'alerte (Entrée)"
                return
            self.en_pause = False
            self.en_avance = True
            self.vitesse(100)
            return
        rang = PALIERS.index(100 if self.en_avance else self.palier)
        voulu = rang + 1 if touche == "plus" else rang - 1
        if not 0 <= voulu < len(PALIERS):
            if not self.en_avance:
                self.aide = "déjà au palier le plus " + ("rapide" if touche == "plus" else "lent")
                return
            voulu = rang
        self.en_avance = False
        self.palier = PALIERS[voulu]
        if not self.en_pause:
            self.vitesse(self.palier)
