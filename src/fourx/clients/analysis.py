"""La fenêtre d'analyse des prix, par-dessus l'onglet Marché.

Document : docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7, et plan détaillé, point 8
(maquette : docs/designs/maquettes/analyse-j1.png).
"""

from dataclasses import dataclass

from rich.text import Text
from textual.widgets import Static

from fourx.clients.chart import (
    Grille,
    candles,
    change_percent,
    deliveries,
    gap,
    lines,
    moving_average,
    scale,
)
from fourx.clients.frames import ATTENTE, couleur
from fourx.clients.market import books_for
from fourx.clients.model import ClientModel
from fourx.clients.palette import role_objet
from fourx.clients.price_history import Period, Slice
from fourx.clients.texts import nom_de_station, prix
from fourx.clients.units import amount

TAILLE_ANALYSE = (88, 30)
LARGEUR_AXE = 8
LARGEUR = TAILLE_ANALYSE[0] - 4 - LARGEUR_AXE
HAUTEUR = 16
OUTILS = ("courbes", "bougies", "moyenne mobile", "écart entre stations")
PERIODES = {Period.DAY: "1 jour", Period.WEEK: "1 semaine"}
SANS_HISTORIQUE = ("1 mois", "1 an")  # grisées jusqu'au monde en ligne (M5)
DEBUTS = {
    Period.DAY: ("il y a 24 h", "il y a 12 h"),
    Period.WEEK: ("il y a 7 jours", "il y a 3 jours et demi"),
}
COULEURS_DES_STATIONS = ("accent", "station", "ore_a", "succes")


@dataclass
class Analysis:
    """Ce que montre la fenêtre : la station choisie, la période et l'outil."""

    station_id: int
    period: Period = Period.DAY
    tool: int = 0

    def key(self, model: ClientModel, item_id: int, touche: str) -> None:
        """↑ ↓ changent de station, ← → de période, o d'outil."""
        assert model.observation is not None
        if touche in ("up", "down"):
            stations = [b.station_id for b in books_for(model.observation, item_id)]
            rang = stations.index(self.station_id) + (1 if touche == "down" else -1)
            self.station_id = stations[rang % len(stations)]
        elif touche == "left":
            self.period = Period.DAY
        elif touche == "right" and model.prices.week_available():
            self.period = Period.WEEK
        elif touche == "o":
            self.tool = (self.tool + 1) % len(OUTILS)


def _entete(
    texte: Text,
    model: ClientModel,
    analyse: Analysis,
    prix_par_station: dict[int, tuple[Slice, ...]],
) -> None:
    """Une ligne par station ; puis les périodes et l'outil."""
    for rang, (ident, tranches) in enumerate(prix_par_station.items()):
        choisie = ident == analyse.station_id
        variation = change_percent(tranches)
        signe, role = ("↑", "succes") if variation > 0 else ("↓", "alerte")
        if variation == 0:
            signe, role = "=", "texte_attenue"
        texte.append("● ", couleur(COULEURS_DES_STATIONS[rang]))
        texte.append(f"{nom_de_station(ident)}  ", "bold" if choisie else couleur("texte_attenue"))
        texte.append_text(amount("argent", f"{prix(tranches[-1].last):<7}"))
        texte.append(f"{signe} {abs(variation)} %", couleur(role))
        texte.append("  ◂ choisie\n" if choisie else "\n", couleur("accent"))
    texte.append("\n")
    for periode, nom in PERIODES.items():
        if periode is analyse.period:
            style = f"{couleur('fond')} on {couleur('accent')}"
        elif periode is Period.DAY or model.prices.week_available():
            style = couleur("texte")
        else:
            style = couleur("trait_faible")
        texte.append(f" {nom} ", style).append(" ")
    for nom in SANS_HISTORIQUE:
        texte.append(f" {nom}  ", couleur("trait_faible"))
    texte.append("    outil : ", couleur("texte_attenue")).append(OUTILS[analyse.tool], "bold")
    if OUTILS[analyse.tool] == "écart entre stations":
        stations = list(prix_par_station)
        suivante = stations[(stations.index(analyse.station_id) + 1) % len(stations)]
        noms = f" : {nom_de_station(analyse.station_id)} − {nom_de_station(suivante)}"
        texte.append(noms, couleur("vaisseau"))
    texte.append("\n\n")


def _graphique(
    analyse: Analysis, prix_par_station: dict[int, tuple[Slice, ...]]
) -> tuple[Grille, dict[int, int], str]:
    """Les cases du graphique, les valeurs de son axe, et les livraisons à la station choisie."""
    stations = list(prix_par_station)
    rang = stations.index(analyse.station_id)
    tranches = prix_par_station[analyse.station_id]
    derniers = [t.last for t in tranches]
    couleur_choisie = COULEURS_DES_STATIONS[rang]
    slots = analyse.period.value[1]
    outil = OUTILS[analyse.tool]
    if outil == "bougies":
        echelle = scale([p for t in tranches for p in (t.high, t.low)], LARGEUR, HAUTEUR, slots)
        cases = candles(tranches, echelle)
    elif outil == "moyenne mobile":
        echelle = scale(derniers, LARGEUR, HAUTEUR, slots)
        courbes = [("vaisseau", moving_average(derniers)), (couleur_choisie, derniers)]
        cases = lines(courbes, echelle, False)
    elif outil == "écart entre stations":
        autre = prix_par_station[stations[(rang + 1) % len(stations)]]
        ecarts = gap(tranches, autre)
        echelle = scale([*ecarts, 0], LARGEUR, HAUTEUR, slots)
        zero = [0] * slots
        cases = lines([("vaisseau", ecarts), ("trait_fort", zero)], echelle, False)
    else:
        autres = [
            (COULEURS_DES_STATIONS[i], [t.last for t in prix_par_station[s]])
            for i, s in enumerate(stations)
            if i != rang
        ]
        toutes = [(couleur_choisie, derniers), *autres]
        echelle = scale([v for _, valeurs in toutes for v in valeurs], LARGEUR, HAUTEUR, slots)
        cases = lines(toutes, echelle, True)
    return cases, echelle.marks(), deliveries(tranches, echelle)


def texte_analyse(model: ClientModel, analyse: Analysis, item_id: int) -> Text:
    """La fenêtre : les stations, les périodes, le graphique, les livraisons, puis le plus bas, la
    moyenne et le plus haut de la station choisie."""
    obs = model.observation
    if obs is None or not obs.own_ships:
        return Text(ATTENTE)
    attenue = couleur("texte_attenue")
    prix_par_station = {
        o.station_id: model.prices.slices(o.station_id, item_id, analyse.period)
        for o in books_for(obs, item_id)
    }
    texte = Text()
    _entete(texte, model, analyse, prix_par_station)
    cases, axe, livraisons = _graphique(analyse, prix_par_station)
    for ligne, rangee in enumerate(cases):
        valeur = prix(axe[ligne]) if ligne in axe else ""
        texte.append(f"{valeur:>{LARGEUR_AXE - 2}}  ", attenue)
        for case in rangee:
            texte.append(case.char, f"{couleur(case.fg)} on {couleur(case.bg)}")
        texte.append("\n")
    cle = obs.public_tunables.items[item_id - 1].key
    texte.append("livré   ", attenue).append(livraisons, couleur(role_objet(cle)))
    debut, milieu = DEBUTS[analyse.period]
    reste = LARGEUR - len(debut) - len("maintenant")
    texte.append(f"\n{'':{LARGEUR_AXE}}{debut}{milieu:^{reste}}maintenant\n\n", attenue)
    tranches = prix_par_station[analyse.station_id]
    moyenne = sum(t.last for t in tranches) // len(tranches)
    for nom, valeur_prix in (
        ("plus bas", min(t.low for t in tranches)),
        ("moyenne", moyenne),
        ("plus haut", max(t.high for t in tranches)),
    ):
        texte.append(f"{nom} ", attenue).append_text(amount("argent", prix(valeur_prix)))
        texte.append("     ")
    return texte


class CadreAnalyse(Static):
    """La fenêtre d'analyse, superposée à l'écran du marché (touche g)."""

    can_focus = False

    def __init__(self) -> None:
        super().__init__(ATTENTE, markup=False, id="analyse")
        self.border_title = "Analyse"
        self.border_subtitle = "↑↓ station · ←→ période · o outils · Échap fermer"

    def montrer(self, model: ClientModel, analyse: Analysis, item_id: int) -> None:
        obs = model.observation
        if obs is not None:
            cle = obs.public_tunables.items[item_id - 1].key
            self.border_title = f"{cle} : évolution du prix"
        self.update(texte_analyse(model, analyse, item_id))
