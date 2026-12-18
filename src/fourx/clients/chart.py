"""Les graphiques de la fenêtre d'analyse : courbes, bougies, moyenne mobile, échanges, écart.

Document : docs/designs/niveau-2-j1-commerce.md, plan détaillé, points 8 et 8 octies. Fonctions
pures, testées sans Textual : elles rendent des cases, que `analysis.py` affiche. Les prix sont en
centièmes. Une courbe finit toujours au bord droit, « maintenant » : un historique encore court
laisse le début vide.
"""

from collections.abc import Sequence
from dataclasses import dataclass

from fourx.clients.braille import Cell, Trace, caractere, points, poser
from fourx.clients.price_history import Slice

MOYENNE_MOBILE = 12
NIVEAUX = " ▁▂▃▄▅▆▇█"
Grille = tuple[tuple[Cell, ...], ...]
Courbe = tuple[str, Sequence[int]]  # la couleur, puis les valeurs, de la plus ancienne à maintenant


def moving_average(valeurs: Sequence[int]) -> tuple[int, ...]:
    """Pour chaque valeur, la moyenne des 12 dernières, elle comprise (moins au début)."""
    fenetres = (valeurs[max(0, i - MOYENNE_MOBILE) : i] for i in range(1, len(valeurs) + 1))
    return tuple(sum(f) // len(f) for f in fenetres)


def gap(choisie: Sequence[Slice], autre: Sequence[Slice]) -> tuple[int, ...]:
    """L'écart entre les prix de deux stations, tranche par tranche."""
    return tuple(a.last - b.last for a, b in zip(choisie, autre, strict=True))


def change_percent(tranches: Sequence[Slice]) -> int:
    """Le prix actuel comparé à celui du début de la période, en pour cent."""
    debut = tranches[0].first
    return round(100 * (tranches[-1].last - debut) / debut)


@dataclass(frozen=True)
class Scale:
    """Place les valeurs de `low` à `high` sur `width` × `height` cases ; `slots` est le nombre de
    tranches d'une période complète."""

    low: int
    high: int
    width: int
    height: int
    slots: int

    def x(self, rang: int, n: int) -> int:
        """La colonne, en points, de la tranche `rang` d'un historique de `n` tranches."""
        return (self.slots - n + rang) * (2 * self.width - 1) // (self.slots - 1)

    def y(self, valeur: int) -> int:
        """La ligne, en points : 0 en haut."""
        return (self.high - valeur) * (4 * self.height - 1) // (self.high - self.low)

    def marks(self) -> dict[int, int]:
        """Les valeurs rondes à écrire sur l'axe : ligne de cases → valeur."""
        ecart = self.high - self.low
        pas = next(
            p
            for puissance in range(1, 19)
            for p in (10**puissance, 2 * 10**puissance, 5 * 10**puissance)
            if ecart // p <= 5
        )
        premiere = -(-self.low // pas) * pas
        return {self.y(v) // 4: v for v in range(premiere, self.high + 1, pas)}


def scale(valeurs: Sequence[int], largeur: int, hauteur: int, slots: int) -> Scale:
    """L'échelle qui contient toutes les valeurs ; autour d'une valeur seule, une unité d'argent
    de chaque côté."""
    bas, haut = min(valeurs), max(valeurs)
    if bas == haut:
        bas, haut = bas - 100, haut + 100
    return Scale(bas, haut, largeur, hauteur, slots)


def _fond(echelle: Scale) -> list[list[Cell]]:
    """Une grille vide, avec un trait pâle à chaque valeur écrite sur l'axe."""
    reperes = echelle.marks()
    return [
        [Cell("┈" if ligne in reperes else " ", "trait", "cadre")] * echelle.width
        for ligne in range(echelle.height)
    ]


def lines(courbes: Sequence[Courbe], echelle: Scale, remplir: bool) -> Grille:
    """Des courbes ; la première passe devant les autres et, avec `remplir`, colore le fond sous
    elle."""
    priorite = {role: -rang for rang, (role, _) in enumerate(courbes)}
    trace: Trace = {}
    for role, valeurs in courbes:
        n = len(valeurs)
        places = [(echelle.x(i, n), echelle.y(v)) for i, v in enumerate(valeurs)]
        for a, b in zip(places, places[1:] or places, strict=False):
            for point in points(a, b):
                poser(trace, point, role, priorite)
    grille = _fond(echelle)
    if remplir:
        devant = courbes[0][0]
        for colonne in range(echelle.width):
            lignes = [y for (x, y), (_, role) in trace.items() if x == colonne and role == devant]
            for ligne in range(max(lignes, default=echelle.height) + 1, echelle.height):
                grille[ligne][colonne] = Cell(" ", "trait", "cadre_clair")
    for (colonne, ligne), (bits, role) in trace.items():
        grille[ligne][colonne] = Cell(caractere(bits), role, "cadre")
    return tuple(tuple(rangee) for rangee in grille)


def _par_colonne(tranches: Sequence[Slice], echelle: Scale) -> dict[int, list[Slice]]:
    """Les tranches de chaque colonne de cases."""
    colonnes: dict[int, list[Slice]] = {}
    for rang, tranche in enumerate(tranches):
        colonnes.setdefault(echelle.x(rang, len(tranches)) // 2, []).append(tranche)
    return colonnes


def candles(tranches: Sequence[Slice], echelle: Scale) -> Grille:
    """Une bougie par colonne : un trait du plus bas au plus haut, un corps du premier au dernier
    prix, vert si le prix monte, rouge s'il baisse."""
    grille = _fond(echelle)
    for colonne, groupe in _par_colonne(tranches, echelle).items():
        debut, fin = groupe[0].first, groupe[-1].last
        role = "succes" if fin >= debut else "alerte"
        haut = echelle.y(max(t.high for t in groupe)) // 4
        bas = echelle.y(min(t.low for t in groupe)) // 4
        corps = sorted((echelle.y(debut) // 4, echelle.y(fin) // 4))
        for ligne in range(haut, bas + 1):
            char = "█" if corps[0] <= ligne <= corps[1] else "│"
            grille[ligne][colonne] = Cell(char, role, "cadre")
    return tuple(tuple(rangee) for rangee in grille)


def volumes(tranches: Sequence[Slice], echelle: Scale) -> str:
    """La quantité échangée par colonne, en barres ; la plus grande remplit la case."""
    echange = {
        colonne: sum(t.traded for t in groupe)
        for colonne, groupe in _par_colonne(tranches, echelle).items()
    }
    plus_grande = max(echange.values(), default=0) or 1
    return "".join(
        NIVEAUX[-(-echange.get(colonne, 0) * 8 // plus_grande)] for colonne in range(echelle.width)
    )
