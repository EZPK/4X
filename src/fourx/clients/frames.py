"""Les cadres de l'écran rétro : un widget Textual par cadre.

Document : docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 7 bis et 7 ter (cadres,
palette, aide). Chaque cadre lit `ClientModel` et ne connaît pas les autres : on peut en ajouter,
en retirer ou les réarranger sans toucher au reste. Le texte de chaque cadre vient d'une fonction
de ce module, en couleurs de `PALETTE` ; le widget ne fait que l'afficher. Aucun cadre ne prend le
focus : toutes les touches vont à `FourxApp`. La carte (`MapCanvas`) peint la grille de
`map_view.render`, et prévient `FourxApp` d'un clic ou d'un survol par un message.
"""

import time

from rich.segment import Segment
from rich.style import Style
from rich.text import Text
from textual import events
from textual.app import ComposeResult
from textual.containers import Vertical, VerticalScroll
from textual.message import Message
from textual.strip import Strip
from textual.widget import Widget
from textual.widgets import Static

from fourx.clients.braille import Cell
from fourx.clients.current import current
from fourx.clients.force_layout import force_layout
from fourx.clients.map_view import (
    ZOOMS,
    View,
    in_range,
    initial_view,
    pan,
    render,
    system_at,
    zoom,
)
from fourx.clients.model import ClientModel, HistoryKind, decrire
from fourx.clients.palette import PALETTE, role_objet
from fourx.clients.texts import (
    fourchette,
    help_pages,
    minerai,
    nombre,
    prix_affiches,
    sauts,
    station,
    systeme,
)
from fourx.clients.units import amount, duration
from fourx.policies.geometry import distances
from fourx.schema.actors import Activity
from fourx.schema.market import NOMBRE_DE_MINERAIS, room_for, used_volume
from fourx.schema.observation import Observation, OwnShipView, StationView

ATTENTE = "En attente du premier tick…"
LARGEUR_BARRE = 20
ONGLETS = {"carte": "Carte", "marche": "Marché"}
COULEURS_DE_L_HISTORIQUE = {
    HistoryKind.ORDER: "accent",
    HistoryKind.SALE: "succes",
    HistoryKind.ALERT: "vaisseau",
    HistoryKind.REFUSAL: "alerte",
}


def couleur(role: str) -> str:
    return PALETTE[role]


def texte_entete_carte(model: ClientModel, vue: View) -> Text:
    """L'en-tête de la carte : le nombre de systèmes, combien sont à portée, le zoom, et les
    gestes."""
    obs = model.observation
    texte = Text(" ")
    if obs is not None:
        portee = len(in_range(obs, model.vaisseau()))
        texte.append(f"{len(obs.systems)} systèmes", style=couleur("texte"))
        texte.append(f" · {portee} à portée", style=couleur("texte"))
    zoom_affiche = f"{ZOOMS[vue.zoom_index]:g}".replace(".", ",")
    texte.append(f" · zoom ×{zoom_affiche}", style=couleur("accent"))
    texte.append("   molette, glisser, clic : y aller", style=couleur("texte_attenue"))
    return texte


def texte_legende_carte() -> Text:
    """La légende des symboles de la carte."""
    texte = Text(" ")
    morceaux = [
        ("S1", f"{couleur('fond')} on {couleur('station')}", " station  "),
        ("◆", couleur("ore_a"), " ore_a  "),
        ("◆", couleur("ore_b"), " ore_b  "),
        ("▲", couleur("vaisseau"), " toi  "),
        ("⠒⠒⠒", couleur("trait_fort"), " à portée  "),
        ("⠂⠐⠂", couleur("trait_faible"), " loin, stock ?"),
    ]
    for symbole, style, libelle in morceaux:
        texte.append(symbole, style=style)
        texte.append(libelle, style=couleur("texte_attenue"))
    return texte


def _ajouter_prix(texte: Text, obs: Observation, vue: StationView) -> None:
    """Les prix des minerais dans une station : « a », l'icône de l'argent, le prix."""
    for rang, prix in enumerate(prix_affiches(obs, vue)[:NOMBRE_DE_MINERAIS]):
        lettre = chr(ord("a") + rang)
        texte.append(f"  {lettre} ", style=couleur(f"ore_{lettre}"))
        texte.append_text(amount("argent", prix))


def trajet(n: int, ticks: int) -> Text:
    """La distance et la durée d'un trajet."""
    return Text.assemble(amount("distance", sauts(n)), "   ", duration(ticks))


def texte_bulle(model: ClientModel, ident: int) -> Text:
    """La bulle d'un système survolé : son libellé, ses sites, le stock (ou « ? »), puis la distance
    et la durée du trajet depuis le vaisseau (pendant un saut, depuis `route[0]`, plus
    `ticks_to_next_jump`) ; « déjà ici » sur le système du vaisseau."""
    obs = model.observation
    if obs is None:
        return Text(ATTENTE)
    texte = Text(systeme(ident))
    ici = [st for st in obs.stations if st.system_id == ident]
    gisements = [d for d in obs.deposits if d.system_id == ident]
    for st in ici:
        texte.append("\n" + station(st.id))
        _ajouter_prix(texte, obs, st)
    for d in gisements:
        stock = "?" if d.stock is None else d.stock
        texte.append(f"\ngisement de {minerai(d.ore_id)}, stock {stock}")
    if not ici and not gisements:
        texte.append("\naucun site")
    navire = model.vaisseau()
    if navire is None:
        return texte
    texte.append("\n")
    if navire.activity is Activity.EN_ROUTE and navire.route:
        depart, deja = navire.route[0], navire.ticks_to_next_jump
    elif ident == navire.system_id:
        return texte.append("déjà ici")
    else:
        depart, deja = navire.system_id, 0
    n = distances(obs.systems, depart).get(ident)
    if n is None:
        return texte.append("inaccessible")
    return texte.append_text(trajet(n, deja + n * obs.public_tunables.jump_ticks))


def texte_objet(observation: Observation, item_id: int) -> Text:
    """L'infobulle d'un objet : son nom, son volume et ses prix. « minerai » s'affiche si un
    gisement le donne."""
    objet = observation.public_tunables.items[item_id - 1]
    texte = Text.assemble((objet.key, f"bold {couleur(role_objet(objet.key))}"))
    if any(d.ore_id == item_id for d in observation.deposits):
        texte.append("   minerai", style=couleur("texte_attenue"))
    texte.append("\n").append_text(amount("volume", f"{objet.volume} par unité"))
    prix = f"{fourchette(observation, item_id)} selon la station"
    return texte.append("\n").append_text(amount("argent", prix))


def texte_en_cours(model: ClientModel) -> Text:
    """Où en est le joueur ; une alerte est en couleur `vaisseau`."""
    en_cours = current(model)
    role = "vaisseau" if en_cours.alert else "texte"
    texte = Text.assemble((en_cours.title, f"bold {couleur(role)}"))
    if en_cours.detail:
        texte.append("\n" + en_cours.detail, style=couleur("texte_attenue"))
    if en_cours.ticks is not None:
        texte.append(" ").append_text(duration(en_cours.ticks))
    return texte


def barre(fait: int, total: int) -> str:
    """Une barre de progression de 20 cases : █ fait, ░ à faire."""
    pleines = 0 if total <= 0 else min(fait * LARGEUR_BARRE // total, LARGEUR_BARRE)
    return "█" * pleines + "░" * (LARGEUR_BARRE - pleines)


def _progres(model: ClientModel, navire: OwnShipView) -> tuple[str, int, int]:
    """Le libellé, le fait et le total de la barre du saut ou du minage en cours."""
    obs = model.observation
    assert obs is not None
    reglages = obs.public_tunables
    if navire.activity is Activity.EN_ROUTE:
        return "saut", reglages.jump_ticks - navire.ticks_to_next_jump, reglages.jump_ticks
    if navire.activity is Activity.MINING:
        restant = room_for(navire.capacity, navire.cargo, reglages.items, navire.mining_ore_id or 1)
        for d in obs.deposits:
            if (
                d.system_id == navire.system_id
                and d.ore_id == navire.mining_ore_id
                and d.stock is not None
            ):
                restant = min(restant, d.stock)
        return "minage", navire.mined_since_start, navire.mined_since_start + restant
    return "activité", 0, 1


def texte_vaisseau(model: ClientModel) -> Text:
    """Le cadre Vaisseau, six lignes : l'état ; la barre du saut ou du minage en cours ; la barre
    de la cargaison ; sa composition ; la durée restante ; l'ordre envoyé. Les barres viennent juste
    après l'état : une ligne trop longue pour le cadre, qui passe sur deux lignes, ne les pousse
    jamais hors du cadre ; seul l'ordre envoyé, en dernier, peut être long."""
    navire = model.vaisseau()
    if model.observation is None or navire is None:
        return Text(ATTENTE)
    objets = model.observation.public_tunables.items
    restants = model.remaining_ticks()
    if navire.activity is Activity.EN_ROUTE:
        etat, debut_estimation = f"en route vers {systeme(navire.route[-1])}", "arrivée dans"
    elif navire.activity is Activity.MINING:
        nom = "" if navire.mining_ore_id is None else f" de {minerai(navire.mining_ore_id)}"
        etat, debut_estimation = f"en minage{nom}", "fin dans"
    else:
        etat, debut_estimation = "à l'arrêt", ""
    texte = Text(systeme(navire.system_id), style=f"bold {couleur('texte')}")
    texte.append(f"  {etat}\n", style=couleur("texte"))
    libelle, fait, total = _progres(model, navire)
    texte.append(f"{libelle:<10}", style=couleur("texte_attenue"))
    ajouter_barre(texte, fait, total)
    texte.append("\ncargaison ", style=couleur("texte_attenue"))
    charge = used_volume(navire.cargo, objets)
    ajouter_barre(texte, charge, navire.capacity)
    texte.append(" ").append_text(amount("volume", f"{charge}/{navire.capacity}")).append("\n")
    for rang, q in enumerate(navire.cargo):
        if rang:
            texte.append("  ")
        cle = objets[rang].key
        texte.append(f"{cle} {q}", style=couleur(role_objet(cle)))
    if restants is None:
        texte.append("\naucun trajet ni minage en cours", style=couleur("texte_attenue"))
    else:
        texte.append(f"\n{debut_estimation} ", style=couleur("texte_attenue"))
        texte.append_text(duration(restants))
    texte.append("\n")
    envoyes = [decrire(c, model.observation) for _, c in model.pending]
    texte.append("ordre envoyé : " + (" ; ".join(envoyes) if envoyes else "aucun"))
    return texte


def ajouter_barre(texte: Text, fait: int, total: int) -> None:
    trace = barre(fait, total)
    pleines = trace.count("█")
    texte.append(trace[:pleines], style=couleur("accent"))
    texte.append(trace[pleines:], style=couleur("trait_faible"))


def texte_stations(model: ClientModel) -> Text:
    """Une ligne par station et ses prix ; puis, par minerai, les systèmes de ses gisements et leur
    stock, « ? » hors de portée. Rien ne désigne la meilleure station (J1, objectif 10)."""
    obs = model.observation
    if obs is None:
        return Text(ATTENTE)
    texte = Text()
    for s in obs.stations:
        texte.append(f"{station(s.id)} ", style=f"bold {couleur('station')}")
        texte.append(systeme(s.system_id), style=couleur("texte"))
        _ajouter_prix(texte, obs, s)
        texte.append("\n")
    for rang in range(2):
        lieux = [
            f"{systeme(d.system_id)} ({'?' if d.stock is None else d.stock})"
            for d in obs.deposits
            if d.ore_id == rang + 1
        ]
        texte.append(f"{minerai(rang + 1)} : ", style=couleur(f"ore_{chr(ord('a') + rang)}"))
        texte.append(", ".join(lieux) or "aucun gisement", style=couleur("texte"))
        if rang == 0:
            texte.append("\n")
    return texte


def texte_historique(model: ClientModel, nombre: int = 4) -> Text:
    """Les dernières entrées de l'historique, la plus récente en bas, chacune « t[tick] [texte] »,
    l'étiquette colorée selon son type."""
    texte = Text()
    for rang, entree in enumerate(model.history[-nombre:]):
        if rang:
            texte.append("\n")
        texte.append(
            f"t{entree.tick}", style=f"bold {couleur(COULEURS_DE_L_HISTORIQUE[entree.kind])}"
        )
        texte.append(f" {entree.text}", style=couleur("texte"))
    return texte


def destinations(observation: Observation, depart: int) -> list[tuple[int, Text]]:
    """Chaque système, sa distance et ses sites ; le stock des gisements proches, « ? » pour les
    autres."""
    lignes = []
    dist = distances(observation.systems, depart)
    for s in observation.systems:
        sites = [station(st.id) for st in observation.stations if st.system_id == s.id]
        sites += [
            f"{minerai(d.ore_id)} ({'?' if d.stock is None else d.stock})"
            for d in observation.deposits
            if d.system_id == s.id
        ]
        n = dist.get(s.id)
        ligne = Text.assemble(f"[{s.id}] {systeme(s.id)}  ", amount("distance", _loin(n)))
        lignes.append((s.id, ligne.append("".join(f"  {site}" for site in sites))))
    return lignes


def _loin(n: int | None) -> str:
    return "?" if n is None else sauts(n)


def texte_destinations(model: ClientModel, choix: int, hauteur: int) -> Text:
    """Pour la ligne choisie, la distance et la durée du trajet ; puis la liste des destinations,
    dont une fenêtre de `hauteur` − 1 lignes suit la ligne choisie (toute la liste si la hauteur
    n'est pas encore connue)."""
    obs = model.observation
    navire = model.vaisseau()
    if obs is None or navire is None:
        return Text(ATTENTE)
    lignes = destinations(obs, navire.system_id)
    cible = lignes[choix][0]
    n = distances(obs.systems, navire.system_id).get(cible)
    texte = Text(f"{systeme(cible)} : ")
    if n is None:
        texte.append("inaccessible")
    else:
        texte.append_text(trajet(n, n * obs.public_tunables.jump_ticks))
    place = max(hauteur - 1, 1) if hauteur > 0 else len(lignes)
    premier = min(max(choix - place // 2, 0), max(len(lignes) - place, 0))
    for i, (_, ligne) in enumerate(lignes):
        if premier <= i < premier + place:
            texte.append("\n> " if i == choix else "\n  ").append_text(ligne)
    return texte


def texte_barre(model: ClientModel, vitesse: str | None, aide: str, onglet: str) -> Text:
    """Ligne 1 : les onglets, le tick, la durée de jeu estimée, le solde ; en mode développement,
    la vitesse demandée. Ligne 2 : la ligne d'aide d'une touche sans effet, ou l'invite de la saisie
    en cours."""
    obs = model.observation
    texte = Text()
    for rang, (ident, nom) in enumerate(ONGLETS.items(), start=1):
        ouvert = f"{couleur('fond')} on {couleur('accent')}"
        texte.append(f" {rang} {nom} ", ouvert if ident == onglet else couleur("texte_attenue"))
    texte.append("  ")
    if obs is None:
        texte.append("Tick —", style=f"bold {couleur('texte')}")
        texte.append(" │ Solde —", style=couleur("texte"))
    else:
        texte.append(f"Tick {obs.tick}", style=f"bold {couleur('texte')}")
        texte.append("  ").append_text(duration(obs.tick))
        texte.append(" │ ", style=couleur("texte_attenue"))
        texte.append_text(amount("argent", nombre(obs.wallet_balance)))
    if vitesse is not None:
        texte.append(" │ ", style=couleur("texte_attenue"))
        texte.append(f"dev {vitesse}", style=couleur("vaisseau"))
    texte.append("\n " + aide, style=couleur("accent"))
    return texte


def texte_touches(saisie: str | None, aide_ouverte: bool, onglet: str) -> str:
    """Les touches utiles dans la saisie en cours."""
    if aide_ouverte:
        return " ↑↓ défiler · Entrée, Échap ou h fermer"
    if saisie == "destination":
        return " ↑↓ choisir · Entrée confirmer · Échap annuler"
    if saisie in ("miner", "quitter"):
        return " Entrée confirmer · Échap annuler"
    if saisie == "minerai":
        return " a ou b : minerai · Échap annuler"
    if saisie == "analyse":
        return " ↑↓ station · ←→ période · o outils · Échap fermer"
    if saisie == "recherche":
        return " écris le nom d'un objet · Entrée ou Échap fermer la recherche"
    if onglet == "marche":
        return (
            " 1 carte · / chercher · ↑↓ objet · ←→ Début Fin quantité · Tab acheter · "
            "Entrée envoyer · g analyse · h aide · q quitter"
        )
    return " 2 marché · d déplacer · m miner · h aide · q quitter"


def texte_aide(model: ClientModel, dev: bool) -> Text:
    """L'aide « Comment jouer », son titre en couleur `accent`."""
    lignes = help_pages(model.observation, dev)
    texte = Text(lignes[0], style=f"bold {couleur('accent')}")
    for ligne in lignes[1:]:
        texte.append("\n" + ligne, style=couleur("texte"))
    return texte


class Cadre(Static):
    """Un cadre de texte, sans balisage, qui ne prend pas le focus."""

    can_focus = False

    def __init__(self, titre: str, ident: str) -> None:
        super().__init__(ATTENTE, markup=False, id=ident)
        self.border_title = titre


class MapCanvas(Widget):
    """La carte rétro : peint la grille de `map_view.render` (cadres, texte, liens en Braille), en
    couleurs de la palette. La molette zoome autour du pointeur, le glisser déplace la vue, le
    survol montre la bulle, le clic choisit une destination. La grille n'est recalculée que si l'une
    de ses entrées change ; les mises à jour du tick sont plafonnées à 10 dessins par seconde."""

    can_focus = False
    INTERVALLE = 0.1

    class Clic(Message):
        def __init__(self, ident: int) -> None:
            super().__init__()
            self.ident = ident

    class Survol(Message):
        def __init__(self, ident: int | None, x: int, y: int) -> None:
            super().__init__()
            self.ident = ident
            self.x = x
            self.y = y

    class Vue(Message):
        """La vue a changé (zoom, déplacement) : l'en-tête de la carte se met à jour."""

    def __init__(self) -> None:
        super().__init__(id="carte-canevas")
        self.model: ClientModel | None = None
        self.positions: dict[int, tuple[float, float]] = {}
        self._graphe: tuple[tuple[int, tuple[int, ...]], ...] = ()
        self.vue: View = initial_view(1, 1)
        self.survol: int | None = None
        self.grille: tuple[tuple[Cell, ...], ...] = ()
        self._cle: object = None
        self._appui: tuple[int, int] | None = None
        self._vue_a_l_appui: View | None = None
        self._glisse = False
        self._dernier_dessin = 0.0
        self._attente = False

    # --- Données

    def montrer(self, model: ClientModel) -> None:
        """Une mise à jour du modèle : dessinée tout de suite, ou au plus tard dans 0,1 s."""
        self.model = model
        obs = model.observation
        if obs is not None:
            graphe = tuple((s.id, tuple(sorted(s.neighbors))) for s in obs.systems)
            if graphe != self._graphe:
                self._graphe = graphe
                self.positions = force_layout(obs.systems)
        attente = self.INTERVALLE - (time.monotonic() - self._dernier_dessin)
        if attente <= 0:
            self.dessiner()
        elif not self._attente:
            self._attente = True
            self.set_timer(attente, self._dessiner_en_retard)

    def _dessiner_en_retard(self) -> None:
        self._attente = False
        self.dessiner()

    def _entrees(self) -> object:
        """Les entrées de la grille : vue, survol, vaisseau, vaisseaux visibles, stocks."""
        obs = self.model.observation if self.model is not None else None
        if obs is None:
            return (self.vue, self.survol)
        return (
            self.vue,
            self.survol,
            tuple(obs.own_ships),
            tuple(sorted((v.system_id, v.id) for v in obs.other_ships)),
            tuple((d.id, d.stock) for d in obs.deposits),
            tuple(obs.stations),
        )

    def dessiner(self) -> None:
        self._dernier_dessin = time.monotonic()
        if self.model is None:
            return
        cle = self._entrees()
        if cle == self._cle:
            return
        self._cle = cle
        self.grille = render(self.vue, self.positions, self.model, self.survol)
        self.refresh()

    def changer_vue(self, vue: View) -> None:
        self.vue = vue
        self.dessiner()
        self.post_message(self.Vue())

    def on_resize(self, event: events.Resize) -> None:
        self.vue = View(self.vue.zoom_index, self.vue.center, event.size.width, event.size.height)
        self.dessiner()

    # --- Peinture

    def render_line(self, y: int) -> Strip:
        if y >= len(self.grille):
            return Strip.blank(self.size.width, Style(bgcolor=PALETTE["fond"]))
        segments: list[Segment] = []
        for case in self.grille[y]:
            style = Style(color=PALETTE[case.fg], bgcolor=PALETTE[case.bg])
            if segments and segments[-1].style == style:
                segments[-1] = Segment(segments[-1].text + case.char, style)
            else:
                segments.append(Segment(case.char, style))
        return Strip(segments)

    # --- Souris

    def on_mouse_scroll_up(self, event: events.MouseScrollUp) -> None:
        event.stop()
        self.changer_vue(zoom(self.vue, 1, (event.x, event.y)))

    def on_mouse_scroll_down(self, event: events.MouseScrollDown) -> None:
        event.stop()
        self.changer_vue(zoom(self.vue, -1, (event.x, event.y)))

    def on_mouse_down(self, event: events.MouseDown) -> None:
        event.stop()
        if event.button == 1:
            self._appui = (event.x, event.y)
            self._vue_a_l_appui = self.vue
            self._glisse = False

    def on_mouse_move(self, event: events.MouseMove) -> None:
        event.stop()
        if event.button == 1 and self._appui is not None and self._vue_a_l_appui is not None:
            # Le contenu suit le pointeur depuis l'appui, dès qu'il a bougé d'une case.
            dx = int(event.x) - self._appui[0]
            dy = int(event.y) - self._appui[1]
            if dx or dy:
                self._glisse = True
            self.changer_vue(pan(self._vue_a_l_appui, -dx, -dy))
            return
        survol = system_at(self.vue, self.positions, event.x, event.y)
        if survol != self.survol:
            self.survol = survol
            self.dessiner()
        self.post_message(self.Survol(survol, event.screen_x, event.screen_y))

    def on_mouse_up(self, event: events.MouseUp) -> None:
        event.stop()
        if self._appui is not None and not self._glisse:
            ident = system_at(self.vue, self.positions, event.x, event.y)
            if ident is not None:
                self.post_message(self.Clic(ident))
        self._appui = None
        self._vue_a_l_appui = None
        self._glisse = False

    def on_leave(self, event: events.Leave) -> None:
        if self.survol is not None:
            self.survol = None
            self.dessiner()
        self.post_message(self.Survol(None, 0, 0))


class CadreCarte(Vertical):
    """Le cadre de la carte : l'en-tête, le canevas et la légende."""

    can_focus = False

    def __init__(self) -> None:
        super().__init__(id="carte")
        self.border_title = "Carte"
        self.model: ClientModel | None = None

    def compose(self) -> ComposeResult:
        yield Static("", markup=False, id="carte-entete")
        yield MapCanvas()
        yield Static(texte_legende_carte(), markup=False, id="carte-legende")

    def montrer(self, model: ClientModel) -> None:
        self.model = model
        canevas = self.query_one(MapCanvas)
        canevas.montrer(model)
        self.query_one("#carte-entete", Static).update(texte_entete_carte(model, canevas.vue))

    def on_map_canvas_vue(self, message: MapCanvas.Vue) -> None:
        if self.model is not None:
            canevas = self.query_one(MapCanvas)
            entete = texte_entete_carte(self.model, canevas.vue)
            self.query_one("#carte-entete", Static).update(entete)


class Bulle(Static):
    """La bulle d'information d'un système ou d'un objet survolé, près du pointeur."""

    can_focus = False

    def __init__(self) -> None:
        super().__init__("", markup=False, id="bulle")


class CadreEnCours(Cadre):
    def __init__(self) -> None:
        super().__init__("En cours", "en-cours")

    def montrer(self, model: ClientModel) -> None:
        self.update(texte_en_cours(model))


class CadreVaisseau(Cadre):
    def __init__(self) -> None:
        super().__init__("Vaisseau", "vaisseau")

    def montrer(self, model: ClientModel) -> None:
        self.update(texte_vaisseau(model))


class CadreStations(VerticalScroll):
    """Les prix et les gisements ; le cadre défile quand son contenu dépasse sa hauteur."""

    can_focus = False

    def __init__(self) -> None:
        super().__init__(id="stations")
        self.border_title = "Stations"

    def compose(self) -> ComposeResult:
        yield Static(ATTENTE, markup=False, id="stations-texte")

    def montrer(self, model: ClientModel) -> None:
        self.query_one("#stations-texte", Static).update(texte_stations(model))


class CadreHistorique(Cadre):
    def __init__(self) -> None:
        super().__init__("Historique", "historique")

    def montrer(self, model: ClientModel) -> None:
        self.update(texte_historique(model))


class CadreDestinations(Cadre):
    """La liste des destinations, à la place du cadre Stations pendant la saisie."""

    def __init__(self) -> None:
        super().__init__("Destinations", "destinations")

    def montrer(self, model: ClientModel, choix: int) -> None:
        self.update(texte_destinations(model, choix, self.content_region.height))


class BarreEtat(Static):
    can_focus = False

    def __init__(self) -> None:
        super().__init__("", markup=False, id="barre")

    def montrer(self, model: ClientModel, vitesse: str | None, aide: str, onglet: str) -> None:
        self.update(texte_barre(model, vitesse, aide, onglet))


class BarreTouches(Static):
    can_focus = False

    def __init__(self) -> None:
        super().__init__("", markup=False, id="touches")

    def montrer(self, saisie: str | None, aide_ouverte: bool, onglet: str) -> None:
        self.update(texte_touches(saisie, aide_ouverte, onglet))


class CadreAide(VerticalScroll):
    """L'aide « Comment jouer », superposée au centre de l'écran ; elle défile."""

    can_focus = False

    def __init__(self) -> None:
        super().__init__(id="aide")
        self.border_title = "Aide"

    def compose(self) -> ComposeResult:
        yield Static("", markup=False, id="aide-texte")

    def montrer(self, model: ClientModel, dev: bool) -> None:
        self.query_one("#aide-texte", Static).update(texte_aide(model, dev))
