"""La vue de la carte : projection, zoom, déplacement, système sous le pointeur, grille de cases.

Document : docs/designs/niveau-2-m1-noyau.md, Technical Plan, point 7 ter (vue de la carte) et
point 13 (interface). Fonctions pures, testées sans Textual ; `MapCanvas` (frames.py) ne fait que
peindre la grille que rend `render`.

Le rendu suit la maquette validée de l'amendement 1 de J1 (carte-j1a1.png) : chaque système est
un losange d'une case, sans nom ni numéro, violet (`station`) s'il a une station, blanc (`texte`)
à portée, gris pâle (`texte_attenue`) au loin, sur fond `accent` s'il est survolé. Le vaisseau du
joueur est une fusée jaune, dans les deux cases à gauche du losange de son système (la fusée,
puis une espace : son glyphe peut déborder sur la case suivante) ; en route, sur son lien. Les
liens sont tracés point par point en caractères Braille (2 × 4 points par case), ce qui permet
un trait fin à n'importe quel angle : plein à portée, pointillé et atténué hors de portée ; la
route du vaisseau est en jaune. Au zoom 1, le carré [0, 1] × [0, 1] couvre toute la carte ; la
position d'un système est le coin en haut à gauche de sa boîte : la place de la fusée, puis le
losange. Ordre de dessin : liens, route, systèmes, vaisseau.
"""

import math
from dataclasses import dataclass, replace

from fourx.clients.braille import (
    POINTS_PAR_CASE,
    Cell,
    Position,
    Trace,
    caractere,
    case_du_point,
    points,
    poser,
)
from fourx.clients.model import ClientModel
from fourx.clients.units import thing
from fourx.policies.geometry import distances
from fourx.schema.actors import Activity
from fourx.schema.observation import Observation, OwnShipView

ZOOMS = (1.0, 1.5, 2.0, 3.0, 4.0)
PLACE_DE_LA_FUSEE = 2
LARGEUR_CADRE = PLACE_DE_LA_FUSEE + 1
HAUTEUR_CADRE = 1

Positions = dict[int, Position]


@dataclass(frozen=True)
class View:
    zoom_index: int
    center: tuple[float, float]
    width: int
    height: int


VIDE = Cell(" ", "texte", "fond")


def initial_view(width: int, height: int) -> View:
    """La vue initiale : zoom 1, centrée."""
    return View(zoom_index=0, center=(0.5, 0.5), width=width, height=height)


def to_cells(view: View, position: Position) -> Position:
    """La position en cases de la carte (colonne, ligne), en flottants ; au zoom 1, le carré
    couvre toute la carte."""
    z = ZOOMS[view.zoom_index]
    return (
        (position[0] - view.center[0]) * view.width * z + view.width / 2,
        (position[1] - view.center[1]) * view.height * z + view.height / 2,
    )


def anchor(view: View, position: Position) -> tuple[int, int]:
    """La case d'ancrage : le coin en haut à gauche du cadre du système."""
    colonne, ligne = to_cells(view, position)
    return math.floor(colonne), math.floor(ligne)


def _point_de_la_case(view: View, colonne: int, ligne: int) -> Position:
    """Le point du carré au centre de la case."""
    z = ZOOMS[view.zoom_index]
    return (
        (colonne + 0.5 - view.width / 2) / (view.width * z) + view.center[0],
        (ligne + 0.5 - view.height / 2) / (view.height * z) + view.center[1],
    )


def _dans_le_carre(centre: Position) -> Position:
    return min(max(centre[0], 0.0), 1.0), min(max(centre[1], 0.0), 1.0)


def zoom(view: View, step: int, anchor: tuple[int, int] | None) -> View:
    """Le niveau de zoom suivant (step = 1) ou précédent (step = −1) ; aux bornes, la vue ne change
    pas. Autour d'une case (la molette), le point sous cette case y reste ; sans case (le clavier),
    autour du centre de la vue."""
    rang = min(max(view.zoom_index + step, 0), len(ZOOMS) - 1)
    if rang == view.zoom_index:
        return view
    nouvelle = replace(view, zoom_index=rang)
    if anchor is None:
        return nouvelle
    colonne, ligne = anchor
    point = _point_de_la_case(view, colonne, ligne)
    z = ZOOMS[rang]
    centre = (
        point[0] - (colonne + 0.5 - view.width / 2) / (view.width * z),
        point[1] - (ligne + 0.5 - view.height / 2) / (view.height * z),
    )
    return replace(nouvelle, center=_dans_le_carre(centre))


def pan(view: View, dx: int, dy: int) -> View:
    """Déplace la vue de dx colonnes et dy lignes ; le centre de la vue reste dans le carré."""
    z = ZOOMS[view.zoom_index]
    centre = (view.center[0] + dx / (view.width * z), view.center[1] + dy / (view.height * z))
    return replace(view, center=_dans_le_carre(centre))


def center_on(view: View, position: Position) -> View:
    """Recentre la vue sur une position (touche c : le vaisseau)."""
    return replace(view, center=_dans_le_carre(position))


def system_at(view: View, positions: Positions, x: int, y: int) -> int | None:
    """Le système dont le losange est sur la case, ou sur une case voisine de la même ligne :
    une cible de trois cases, plus facile à survoler qu'une seule."""
    for ident in sorted(positions):
        colonne, ligne = anchor(view, positions[ident])
        losange = colonne + PLACE_DE_LA_FUSEE
        if losange - 1 <= x <= losange + 1 and y == ligne:
            return ident
    return None


def in_range(observation: Observation, navire: OwnShipView | None) -> frozenset[int]:
    """Les systèmes à portée : celui du vaisseau du joueur et ses voisins."""
    if navire is None:
        return frozenset()
    dist = distances(observation.systems, navire.system_id)
    return frozenset(s for s, d in dist.items() if d <= 1)


def ship_position(model: ClientModel, positions: Positions) -> Position | None:
    """La position du vaisseau du joueur : son système, ou, pendant un saut, le point du lien de
    `system_id` à `route[0]` à la fraction 1 − ticks_to_next_jump ÷ jump_ticks."""
    navire = model.vaisseau()
    obs = model.observation
    if navire is None or obs is None or navire.system_id not in positions:
        return None
    depart = positions[navire.system_id]
    if navire.activity is not Activity.EN_ROUTE or not navire.route:
        return depart
    arrivee = positions.get(navire.route[0])
    if arrivee is None:
        return depart
    fraction = 1 - navire.ticks_to_next_jump / obs.public_tunables.jump_ticks
    return (
        depart[0] + fraction * (arrivee[0] - depart[0]),
        depart[1] + fraction * (arrivee[1] - depart[1]),
    )


PRIORITE = {"trait_faible": 1, "trait_fort": 2, "vaisseau": 3}
POINTILLE = 3  # hors de portée, un point sur trois


def _centre_du_cadre(view: View, position: Position) -> Position:
    """Le centre du losange d'un système, en points Braille."""
    colonne, ligne = anchor(view, position)
    return (
        (colonne + PLACE_DE_LA_FUSEE + 0.5) * POINTS_PAR_CASE[0],
        (ligne + 0.5) * POINTS_PAR_CASE[1],
    )


def _cases_du_trait(a: Position, b: Position) -> list[tuple[int, int]]:
    """Les cases que traverse un trait, dans l'ordre, sans doublon."""
    cases: list[tuple[int, int]] = []
    for point in points(a, b):
        case = case_du_point(point)
        if not cases or cases[-1] != case:
            cases.append(case)
    return cases


class _Grille:
    """La grille en cours de dessin : les traits, puis les cases de texte (« occupées »)."""

    def __init__(self, view: View) -> None:
        self.view = view
        self.braille: Trace = {}
        self.cases: dict[tuple[int, int], Cell] = {}

    def dedans(self, colonne: int, ligne: int) -> bool:
        return 0 <= colonne < self.view.width and 0 <= ligne < self.view.height

    def tracer(self, a: Position, b: Position, plein: bool, role: str, depuis: float = 0.0) -> None:
        """Un lien, point par point : tous les points s'il est plein, un sur trois sinon ; à partir
        de la fraction `depuis` du trait seulement (0 : tout le trait). Une case traversée par
        plusieurs liens prend la couleur du plus important (route, puis lien à portée, puis lien
        lointain)."""
        trait = points(a, b)
        premier = round(depuis * (len(trait) - 1))  # depuis est entre 0 et 1
        for rang, point in enumerate(trait):
            if rang < premier or (not plein and rang % POINTILLE):
                continue
            if self.dedans(*case_du_point(point)):
                poser(self.braille, point, role, PRIORITE)

    def ecrire(self, colonne: int, ligne: int, char: str, fg: str, bg: str = "fond") -> None:
        if self.dedans(colonne, ligne):
            self.cases[(colonne, ligne)] = Cell(char, fg, bg)

    def occupee(self, colonne: int, ligne: int) -> bool:
        return not self.dedans(colonne, ligne) or (colonne, ligne) in self.cases

    def mot(self, colonne: int, ligne: int, mot: str, fg: str, bg: str = "fond") -> None:
        for decalage, char in enumerate(mot):
            self.ecrire(colonne + decalage, ligne, char, fg, bg)

    def _braille(self, colonne: int, ligne: int) -> Cell:
        if (colonne, ligne) not in self.braille:
            return VIDE
        bits, role = self.braille[(colonne, ligne)]
        return Cell(caractere(bits), role, "fond")

    def rendre(self) -> tuple[tuple[Cell, ...], ...]:
        return tuple(
            tuple(
                self.cases.get((colonne, ligne)) or self._braille(colonne, ligne)
                for colonne in range(self.view.width)
            )
            for ligne in range(self.view.height)
        )


def role_du_systeme(observation: Observation, ident: int, portee: frozenset[int]) -> str:
    """La couleur du losange d'un système : `station` s'il a une station, `texte` à portée,
    `texte_attenue` au loin."""
    if any(st.system_id == ident for st in observation.stations):
        return "station"
    return "texte" if ident in portee else "texte_attenue"


def render(
    view: View, positions: Positions, model: ClientModel, hovered: int | None
) -> tuple[tuple[Cell, ...], ...]:
    """La grille de cases que `MapCanvas` peint, `view.height` lignes de `view.width` cases."""
    grille = _Grille(view)
    obs = model.observation
    if obs is None:
        return grille.rendre()
    navire = model.vaisseau()
    portee = in_range(obs, navire)
    places = {i: p for i, p in positions.items() if any(s.id == i for s in obs.systems)}
    centres = {i: _centre_du_cadre(view, p) for i, p in places.items()}
    # Liens : pleins entre deux systèmes à portée, pointillés sinon.
    for s in sorted(obs.systems, key=lambda s: s.id):
        for v in sorted(s.neighbors):
            if v > s.id and s.id in centres and v in centres:
                plein = s.id in portee and v in portee
                role = "trait_fort" if plein else "trait_faible"
                grille.tracer(centres[s.id], centres[v], plein, role)
    # Route du vaisseau, en jaune : seulement ce qui reste à parcourir. Elle suit exactement les
    # points de ses liens ; pendant un saut, les points du lien en cours déjà parcourus (avant la
    # fraction 1 − ticks_to_next_jump ÷ jump_ticks) gardent le tracé du lien.
    if navire is not None and navire.route:
        etapes = [navire.system_id, *navire.route]
        # Un vaisseau qui a une route est en route : la fraction du saut en cours.
        fait = 1 - navire.ticks_to_next_jump / obs.public_tunables.jump_ticks
        for rang, (a, b) in enumerate(zip(etapes, etapes[1:], strict=False)):
            if a in centres and b in centres:
                depuis = fait if rang == 0 else 0.0
                grille.tracer(centres[a], centres[b], True, "vaisseau", depuis)
    # Systèmes : un losange chacun ; le vaisseau arrêté, à gauche du sien.
    en_route = navire is not None and navire.activity is Activity.EN_ROUTE and bool(navire.route)
    for ident in sorted(places):
        colonne, ligne = anchor(view, places[ident])
        role = role_du_systeme(obs, ident, portee)
        if ident == hovered:
            grille.ecrire(colonne + PLACE_DE_LA_FUSEE, ligne, thing("système"), "fond", "accent")
        else:
            grille.ecrire(colonne + PLACE_DE_LA_FUSEE, ligne, thing("système"), role)
        if navire is not None and not en_route and navire.system_id == ident:
            grille.mot(colonne, ligne, thing("vaisseau") + " ", "vaisseau")
    # Le vaisseau en route, sur son lien : à la case de sa fraction, ou à la première case libre
    # qui la suit sur le trait (il ne cache ni un cadre ni une étiquette).
    position = ship_position(model, places)
    if en_route and navire is not None and position is not None:
        x, y = _centre_du_cadre(view, position)
        ici = case_du_point((math.floor(x), math.floor(y)))
        cases = [ici]
        if navire.system_id in centres and navire.route[0] in centres:
            trace = _cases_du_trait(centres[navire.system_id], centres[navire.route[0]])
            rang = min(
                range(len(trace)),
                key=lambda k: (trace[k][0] - ici[0]) ** 2 + (trace[k][1] - ici[1]) ** 2,
            )
            cases = trace[rang:] + trace[:rang][::-1]
        libre = next((c for c in cases if not grille.occupee(*c)), ici)
        grille.ecrire(libre[0], libre[1], thing("vaisseau"), "vaisseau")
    return grille.rendre()
