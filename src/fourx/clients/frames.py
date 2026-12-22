"""Les cadres de l'écran rétro : un widget Textual par cadre, et l'état de l'interface.

Documents : docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 7 bis et 7 ter (cadres,
palette, aide) ; docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7 (amendement 1 :
onglets, carte, bulle, barre des actions) et plan détaillé, point 8 septies. Chaque cadre lit
l'état de l'interface (`Etat` : le modèle du client et ce que le joueur prépare) par sa méthode
`montrer`, et ne connaît pas les autres : `layout.SCREENS` dit où il se place, sur quel écran.
Le texte de chaque cadre vient d'une fonction, en couleurs de `PALETTE` ; le widget ne fait que
l'afficher. Aucun cadre ne prend le focus : toutes les touches vont à `FourxApp`. La carte
(`MapCanvas`) peint la grille de `map_view.render`, et prévient `FourxApp` d'un clic ou d'un
survol par un message.
"""

import time
from dataclasses import dataclass, field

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
from fourx.clients.layout import ZONES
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
from fourx.clients.market import NouvelOrdre, Transfert, station_here
from fourx.clients.model import ClientModel, HistoryKind, decrire
from fourx.clients.palette import PALETTE, role_objet
from fourx.clients.texts import (
    fourchette,
    help_pages,
    minerai,
    nom_de_station,
    nombre,
    sauts,
    systeme,
)
from fourx.clients.units import amount, duration, duration_text, icon, thing
from fourx.policies.geometry import distances
from fourx.schema.actors import Activity
from fourx.schema.market import room_for, used_volume
from fourx.schema.observation import Observation, OwnShipView, StationView

ATTENTE = "En attente du premier tick…"
LARGEUR_BARRE = 20
COULEURS_DE_L_HISTORIQUE = {
    HistoryKind.ORDER: "accent",
    HistoryKind.SALE: "succes",
    HistoryKind.ALERT: "vaisseau",
    HistoryKind.REFUSAL: "alerte",
}


def couleur(role: str) -> str:
    return PALETTE[role]


CHAMPS = ("sens", "quantité", "prix", "durée")
"""Ce qui se règle dans « Nouvel ordre », de haut en bas."""


@dataclass
class Etat:
    """Ce que lisent les cadres : le modèle du client, et ce que le joueur regarde ou prépare.
    `onglet` : « carte », « marche » ou « station » ; `service` : « marche » ou « hangar » ;
    `saisie` : la saisie en cours, ou None ; `choix` : la ligne de la liste des destinations ;
    `station_choisie` : le rang de la station choisie, dans la liste des stations de la carte ou
    dans celle du marché de loin ; `zone` : le cadre choisi pour recevoir les touches (vide : le
    premier de l'écran ; lire `zone_active`) ; `champ` : le rang, dans `CHAMPS`, de la valeur que
    ← → règlent dans « Nouvel ordre » ; `ordre_choisi` : le rang de l'ordre choisi dans « Tes ordres
    ici » ; `curseur` : la place du curseur dans le texte de la recherche ; `action_station` : le
    rang de l'action choisie dans le cadre Station ; `nouveau` : les touches des actions qui
    viennent de devenir possibles."""

    model: ClientModel
    onglet: str = "carte"
    service: str = "marche"
    ordre: NouvelOrdre = field(default_factory=NouvelOrdre)
    transfert: Transfert = field(default_factory=Transfert)
    saisie: str | None = None
    choix: int = 0
    station_choisie: int = 0
    zone: str = ""
    champ: int = CHAMPS.index("quantité")
    ordre_choisi: int = 0
    curseur: int = 0
    action_station: int = 0
    nouveau: frozenset[str] = frozenset()
    aide: str = ""
    vitesse: str | None = None


def nom_d_ecran(etat: Etat) -> str:
    """Le nom de l'écran courant dans `layout.SCREENS`."""
    return f"station-{etat.service}" if etat.onglet == "station" else etat.onglet


def zone_active(etat: Etat) -> str:
    """Le cadre qui reçoit les touches : celui de la saisie en cours, sinon celui que le joueur a
    choisi (Tab ou un clic), sinon le premier de l'écran."""
    if etat.saisie == "destination":
        return "stations"
    if etat.saisie == "recherche":
        return "objets"
    zones = ZONES[nom_d_ecran(etat)]
    return etat.zone if etat.zone in zones else zones[0]


def marque(etat: Etat, cadre: str, choisie: bool) -> tuple[str, str]:
    """La marque d'une ligne et sa couleur : « ▸ » pour la ligne choisie, en `accent` dans le cadre
    actif, atténuée ailleurs."""
    role = "accent" if zone_active(etat) == cadre else "texte_attenue"
    return "▸ " if choisie else "  ", couleur(role)


def a_quai(model: ClientModel) -> StationView | None:
    """La station où le vaisseau du joueur est amarré, ou None."""
    navire = model.vaisseau()
    obs = model.observation
    if navire is None or obs is None or navire.docked_station_id is None:
        return None
    return station_here(obs)


def stations_proches(observation: Observation, navire: OwnShipView) -> list[tuple[int, int | None]]:
    """Chaque station et son nombre de sauts depuis le vaisseau (None si inaccessible), de la plus
    proche à la plus lointaine, puis par identifiant."""
    dist = distances(observation.systems, navire.system_id)
    lignes = [(s.id, dist.get(s.system_id)) for s in observation.stations]
    return sorted(lignes, key=lambda e: (e[1] is None, e[1] or 0, e[0]))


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
        (thing("système"), "station", " avec station  "),
        (thing("système"), "texte", " à portée  "),
        (thing("système"), "texte_attenue", " lointain  "),
        (thing("vaisseau") + " ", "vaisseau", "ton vaisseau"),
    ]
    for symbole, role, libelle in morceaux:
        texte.append(symbole, style=couleur(role))
        texte.append(libelle, style=couleur("texte_attenue"))
    return texte


def trajet(n: int, ticks: int) -> Text:
    """La distance et la durée d'un trajet."""
    return Text.assemble(amount("distance", sauts(n)), "   ", duration(ticks))


def trajet_court(n: int, ticks: int) -> Text:
    """La distance en sauts et la durée d'un trajet, sur peu de place : l'icône de la
    distance et le nombre de sauts, puis l'icône de la durée et la durée."""
    accent = couleur("accent")
    return Text.assemble(
        (icon("distance"), accent),
        f" {n}  ",
        (icon("durée"), accent),
        f" {duration_text(ticks)}",
        style=couleur("texte"),
    )


def texte_bulle(model: ClientModel, ident: int) -> Text:
    """La bulle d'un système survolé (niveau 2 de J1, Technical Plan, point 7) : le système, une
    ligne et une icône par chose qu'il contient (sa station, et si l'on y est amarré ; son
    gisement, avec son minerai et son stock, ou « ? » hors de portée), puis le trajet depuis le
    vaisseau (pendant un saut, depuis `route[0]`, plus `ticks_to_next_jump`), ou « déjà ici ».
    Les prix n'y sont plus : ils sont au marché."""
    obs = model.observation
    if obs is None:
        return Text(ATTENTE)
    texte = Text(systeme(ident), style=f"bold {couleur('texte')}")
    navire = model.vaisseau()
    ici = [st for st in obs.stations if st.system_id == ident]
    gisements = [d for d in obs.deposits if d.system_id == ident]
    for st in ici:
        texte.append("\n" + thing("station") + " ", style=couleur("station"))
        texte.append(nom_de_station(st.id), style=couleur("station"))
        if navire is not None and navire.docked_station_id == st.id:
            texte.append("  à quai", style=couleur("vaisseau"))
    for d in gisements:
        role = role_objet(minerai(d.ore_id))
        texte.append("\n" + thing("gisement") + " ", style=couleur(role))
        texte.append(minerai(d.ore_id), style=couleur(role))
        stock = "?" if d.stock is None else nombre(d.stock)
        texte.append(f"  {stock}", style=couleur("texte"))
    if not ici and not gisements:
        texte.append("\naucun site", style=couleur("texte_attenue"))
    if navire is None:
        return texte
    texte.append("\n")
    if navire.activity is Activity.EN_ROUTE and navire.route:
        depart, deja = navire.route[0], navire.ticks_to_next_jump
    elif ident == navire.system_id:
        return texte.append("déjà ici", style=couleur("texte_attenue"))
    else:
        depart, deja = navire.system_id, 0
    n = distances(obs.systems, depart).get(ident)
    if n is None:
        return texte.append("inaccessible", style=couleur("texte_attenue"))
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


def texte_stations(etat: Etat) -> Text:
    """Les stations, de la plus proche à la plus lointaine : « ici », ou le nombre de sauts et la
    durée du trajet ; la station choisie est marquée. Rien ne désigne la meilleure station
    (J1, objectif 10)."""
    obs = etat.model.observation
    navire = etat.model.vaisseau()
    if obs is None or navire is None:
        return Text(ATTENTE)
    texte = Text()
    lignes = stations_proches(obs, navire)
    for rang, (ident, n) in enumerate(lignes):
        if rang:
            texte.append("\n")
        choisie = rang == etat.station_choisie % len(lignes)
        texte.append(*marque(etat, "stations", choisie))
        texte.append(f"{nom_de_station(ident):<11}", style=couleur("station"))
        if n == 0:
            texte.append("ici", style=couleur("texte"))
        elif n is None:
            texte.append("inaccessible", style=couleur("texte_attenue"))
        else:
            texte.append_text(trajet_court(n, n * obs.public_tunables.jump_ticks))
    return texte


def destinations(observation: Observation, depart: int) -> list[tuple[int, Text]]:
    """Chaque système, sa distance et ses sites ; le stock des gisements proches, « ? » pour les
    autres."""
    lignes = []
    dist = distances(observation.systems, depart)
    for s in observation.systems:
        sites = [nom_de_station(st.id) for st in observation.stations if st.system_id == s.id]
        sites += [
            f"{minerai(d.ore_id)} ({'?' if d.stock is None else d.stock})"
            for d in observation.deposits
            if d.system_id == s.id
        ]
        n = dist.get(s.id)
        ligne = Text.assemble(f"{systeme(s.id)}  ", amount("distance", _loin(n)))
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
            texte.append("\n▸ " if i == choix else "\n  ").append_text(ligne)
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


def onglets(model: ClientModel) -> tuple[tuple[str, str, str], ...]:
    """Les onglets ouverts : (identifiant, touche, nom). L'onglet 3, la station, n'existe qu'à
    quai."""
    liste = [("carte", "1", "Carte"), ("marche", "2", "Marché")]
    ici = a_quai(model)
    if ici is not None:
        liste.append(("station", "3", f"{thing('station')} {nom_de_station(ici.id)}"))
    return tuple(liste)


def texte_barre(etat: Etat, largeur: int) -> Text:
    """Ligne 1 : les onglets ; à droite, le solde, et en mode développement la vitesse demandée.
    Ligne 2 : l'aide d'une touche sans effet ; sinon l'alerte la plus ancienne et son âge ; sinon
    où en est le joueur (« En cours »)."""
    model = etat.model
    obs = model.observation
    texte = Text()
    for ident, touche, nom in onglets(model):
        ouvert = f"{couleur('fond')} on {couleur('accent')}"
        style = ouvert if ident == etat.onglet else couleur("texte_attenue")
        texte.append(f" {touche} {nom} ", style)
        texte.append(" ")
    droite = Text()
    if etat.vitesse is not None:
        droite.append(f"dev {etat.vitesse}  ", style=couleur("vaisseau"))
    solde = "—" if obs is None else nombre(obs.wallet_balance)
    droite.append_text(amount("argent", solde))
    texte.append(" " * max(largeur - len(texte) - len(droite) - 1, 1))
    texte.append_text(droite)
    texte.append("\n")
    if etat.aide:
        return texte.append(" " + etat.aide, style=couleur("accent"))
    if model.alerts and obs is not None:
        alerte = model.alerts[0]
        texte.append(" ✓ ", style=f"{couleur('fond')} on {couleur('succes')}")
        texte.append(f" {alerte.text}", style=couleur("succes"))
        age = f"il y a {duration_text(obs.tick - alerte.tick)}"
        texte.append(" " * max(largeur - len(texte.plain.split(chr(10))[-1]) - len(age) - 1, 1))
        return texte.append(age, style=couleur("texte_attenue"))
    en_cours = current(model)
    texte.append(" i ", style=f"{couleur('fond')} on {couleur('accent')}")
    texte.append(f" {en_cours.title}", style=couleur("texte"))
    if en_cours.detail:
        texte.append(f" · {en_cours.detail}", style=couleur("texte_attenue"))
    if en_cours.ticks is not None:
        texte.append(f" · {duration_text(en_cours.ticks)}", style=couleur("texte_attenue"))
    return texte


def texte_actions(
    actions: tuple[tuple[str, str], ...], nouveau: frozenset[str], largeur: int
) -> Text:
    """La barre des actions, sur deux lignes : chaque touche sur fond `accent`, puis ce qu'elle
    fait ; une action qui vient de devenir possible est précédée de la puce jaune « NOUVEAU »
    (niveau 2 de J1, Technical Plan, point 7)."""
    texte = Text()
    ligne = 0
    for touche, libelle in actions:
        morceau = Text()
        if touche in nouveau:
            morceau.append("NOUVEAU ", style=f"bold {couleur('vaisseau')}")
            morceau.append(f" {touche} ", style=f"{couleur('fond')} on {couleur('vaisseau')}")
            morceau.append(f" {libelle}", style=f"bold {couleur('vaisseau')}")
        else:
            morceau.append(f" {touche} ", style=f"{couleur('fond')} on {couleur('accent')}")
            morceau.append(f" {libelle}", style=couleur("texte"))
        morceau.append("   ")
        if ligne + len(morceau) > largeur and ligne:
            texte.append("\n")
            ligne = 0
        texte.append_text(morceau)
        ligne += len(morceau)
    return texte


def texte_aide(model: ClientModel, dev: bool) -> Text:
    """L'aide « Comment jouer », son titre en couleur `accent`."""
    lignes = help_pages(model.observation, dev)
    texte = Text(lignes[0], style=f"bold {couleur('accent')}")
    for ligne in lignes[1:]:
        texte.append("\n" + ligne, style=couleur("texte"))
    return texte


class Cadre(Static):
    """Un cadre de texte, sans balisage, qui ne prend pas le focus. `NOM` est l'identifiant de
    son widget, et son nom dans `layout.SCREENS`."""

    can_focus = False
    NOM = ""
    TITRE = ""

    def __init__(self) -> None:
        super().__init__(ATTENTE, markup=False, id=self.NOM)
        self.border_title = self.TITRE

    def titre(self, etat: Etat) -> str:
        return self.TITRE

    def texte(self, etat: Etat) -> Text:
        raise NotImplementedError

    def montrer(self, etat: Etat) -> None:
        self.border_title = self.titre(etat)
        self.update(self.texte(etat))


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
        """Les entrées de la grille : vue, survol, liens, vaisseau, vaisseaux visibles, stocks."""
        obs = self.model.observation if self.model is not None else None
        if obs is None:
            return (self.vue, self.survol)
        return (
            self.vue,
            self.survol,
            self._graphe,  # vide tant que les positions ne sont pas calculées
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
    NOM = "carte"

    def __init__(self) -> None:
        super().__init__(id=self.NOM)
        self.border_title = "Carte"
        self.model: ClientModel | None = None

    def compose(self) -> ComposeResult:
        yield Static("", markup=False, id="carte-entete")
        yield MapCanvas()
        yield Static(texte_legende_carte(), markup=False, id="carte-legende")

    def montrer(self, etat: Etat) -> None:
        self.model = etat.model
        obs = etat.model.observation
        self.border_title = "Carte" if obs is None else f"Carte · {len(obs.systems)} systèmes"
        canevas = self.query_one(MapCanvas)
        canevas.montrer(etat.model)
        entete = texte_entete_carte(etat.model, canevas.vue)
        self.query_one("#carte-entete", Static).update(entete)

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
    NOM = "en-cours"
    TITRE = "En cours"

    def texte(self, etat: Etat) -> Text:
        return texte_en_cours(etat.model)


class CadreVaisseau(Cadre):
    NOM = "vaisseau"
    TITRE = "Vaisseau"

    def texte(self, etat: Etat) -> Text:
        return texte_vaisseau(etat.model)


class CadreStations(Cadre):
    """Les stations, de la plus proche ; pendant le choix d'une destination, la liste des
    destinations prend sa place."""

    NOM = "stations"
    TITRE = "Stations, de la plus proche"

    def titre(self, etat: Etat) -> str:
        return "Destinations" if etat.saisie == "destination" else self.TITRE

    def texte(self, etat: Etat) -> Text:
        if etat.saisie == "destination":
            return texte_destinations(etat.model, etat.choix, self.content_region.height)
        return texte_stations(etat)


class CadreHistorique(Cadre):
    NOM = "historique"
    TITRE = "Historique"

    def texte(self, etat: Etat) -> Text:
        return texte_historique(etat.model)


class BarreEtat(Static):
    can_focus = False

    def __init__(self) -> None:
        super().__init__("", markup=False, id="barre")

    def montrer(self, etat: Etat) -> None:
        self.update(texte_barre(etat, self.size.width or 120))


class BarreTouches(Static):
    can_focus = False

    def __init__(self) -> None:
        super().__init__("", markup=False, id="touches")

    def montrer(self, actions: tuple[tuple[str, str], ...], nouveau: frozenset[str]) -> None:
        self.update(texte_actions(actions, nouveau, self.size.width or 120))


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
