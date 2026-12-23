"""La disposition des écrans : la liste des cadres de chaque écran.

Document : docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7 (amendement 1, « une liste
de cadres », objectif 20) ; plan détaillé, point 8 septies. Ajouter, retirer ou déplacer un cadre
ne demande de changer que `SCREENS` : l'application montre, sur chaque écran, les cadres de sa
liste, à leur place, et cache les autres.

Les places sont en cases de caractère, dans le corps de l'écran (entre la barre d'état en haut et
la barre des actions en bas : 120 × 32 cases pour une fenêtre de 120 × 36). Une colonne ou une
ligne négative se compte depuis le bord droit ou le bas ; une largeur ou une hauteur nulle ou
négative s'étend jusqu'au bord, moins sa valeur absolue. Le même écran tient ainsi dans toute
fenêtre d'au moins 120 × 36, et ses cadres extensibles grandissent avec elle.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Frame:
    """Un cadre d'écran : son nom (l'identifiant de son widget) et sa place."""

    name: str
    column: int
    row: int
    width: int
    height: int


SCREENS: dict[str, tuple[Frame, ...]] = {
    "carte": (
        Frame("carte", 0, 0, -38, 0),
        Frame("systeme", -37, 0, 37, 14),
        Frame("stations", -37, 14, 37, 0),
    ),
    "marche": (
        Frame("titre", 0, 0, 0, 1),
        Frame("objets", 0, 1, 30, 0),
        Frame("stations-objet", 31, 1, 0, 14),
        Frame("carnet", 31, 15, 44, 0),
        Frame("si-tu-vas", 76, 15, 0, 0),
    ),
    "station-marche": (
        Frame("station", 0, 0, 24, 0),
        Frame("titre", 25, 0, 0, 1),
        Frame("objets", 25, 1, 28, 0),
        Frame("carnet", 54, 1, 34, 20),
        Frame("nouvel-ordre", 89, 1, 0, 20),
        Frame("ordres-ici", 54, 21, 0, 0),
    ),
    "station-hangar": (
        Frame("station", 0, 0, 24, 0),
        Frame("titre", 25, 0, 0, 1),
        Frame("hangar", 25, 1, 36, 0),
        Frame("transferer", 62, 1, 28, 0),
        Frame("soute", 91, 1, 0, 0),
    ),
}
"""Les cadres de chaque écran : la carte (onglet 1), le marché consulté de loin (onglet 2), et la
station où le vaisseau est à quai (onglet 3), avec son service Marché ou Hangar et soute."""

ZONES: dict[str, tuple[str, ...]] = {
    "carte": ("carte", "stations"),
    "marche": ("objets", "stations-objet"),
    "station-marche": ("objets", "nouvel-ordre", "ordres-ici", "station"),
    "station-hangar": ("hangar", "soute", "station"),
}
"""Les cadres de chaque écran qui reçoivent les touches, dans l'ordre où Tab les parcourt ; le
premier est actif à l'ouverture de l'écran (docs/interface/charte.md, section 4)."""


def place(frame: Frame, width: int, height: int) -> tuple[int, int, int, int]:
    """La place d'un cadre dans un corps de `width` × `height` cases : colonne, ligne, largeur et
    hauteur, la largeur et la hauteur jamais négatives."""
    x = frame.column if frame.column >= 0 else width + frame.column
    y = frame.row if frame.row >= 0 else height + frame.row
    largeur = frame.width if frame.width > 0 else width - x + frame.width
    hauteur = frame.height if frame.height > 0 else height - y + frame.height
    return x, y, max(largeur, 0), max(hauteur, 0)


def names() -> tuple[str, ...]:
    """Le nom de chaque cadre d'au moins un écran, une seule fois, dans l'ordre de `SCREENS`."""
    return tuple(dict.fromkeys(cadre.name for cadres in SCREENS.values() for cadre in cadres))
