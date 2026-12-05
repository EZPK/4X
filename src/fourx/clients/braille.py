"""Le tracé de points et de traits en caractères Braille : 2 × 4 points par case.

Documents : docs/adr/0012-courbes-en-braille-et-icones.md ; docs/designs/niveau-2-j1-commerce.md,
plan détaillé, point 8. La carte et les courbes de prix l'emploient.
"""

import math
from collections.abc import Mapping
from dataclasses import dataclass

Position = tuple[float, float]
Point = tuple[int, int]
Case = tuple[int, int]
Trace = dict[Case, tuple[int, str]]  # les points allumés de chaque case, et leur couleur

# Les points d'une case : (colonne du point, ligne du point) → bit du caractère U+2800.
BITS_BRAILLE = {
    (0, 0): 0x01,
    (0, 1): 0x02,
    (0, 2): 0x04,
    (1, 0): 0x08,
    (1, 1): 0x10,
    (1, 2): 0x20,
    (0, 3): 0x40,
    (1, 3): 0x80,
}
POINTS_PAR_CASE = (2, 4)


@dataclass(frozen=True)
class Cell:
    """Une case dessinée : son caractère, et les rôles de ses couleurs dans la palette."""

    char: str
    fg: str
    bg: str


def points(a: Position, b: Position) -> list[Point]:
    """Les points d'un trait de a à b, dans l'ordre (tracé de Bresenham). La boucle est bornée par
    |dx| + |dy| + 1 points, le plus long tracé possible : aucune erreur ne peut la faire tourner
    sans fin."""
    x0, y0 = math.floor(a[0]), math.floor(a[1])
    x1, y1 = math.floor(b[0]), math.floor(b[1])
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    erreur = dx + dy
    trait = []
    for _ in range(dx - dy + 1):
        trait.append((x0, y0))
        if (x0, y0) == (x1, y1):
            break
        double = 2 * erreur
        if double >= dy:
            erreur += dy
            x0 += sx
        if double <= dx:
            erreur += dx
            y0 += sy
    return trait


def case_du_point(point: Point) -> Case:
    return point[0] // POINTS_PAR_CASE[0], point[1] // POINTS_PAR_CASE[1]


def poser(trace: Trace, point: Point, role: str, priorite: Mapping[str, int]) -> None:
    """Allume un point ; une case traversée par plusieurs traits prend la couleur du plus
    important."""
    case = case_du_point(point)
    bit = BITS_BRAILLE[(point[0] % POINTS_PAR_CASE[0], point[1] % POINTS_PAR_CASE[1])]
    bits, ancien = trace.get(case, (0, role))
    trace[case] = (bits | bit, ancien if priorite[ancien] > priorite[role] else role)


def caractere(bits: int) -> str:
    return chr(0x2800 + bits)
