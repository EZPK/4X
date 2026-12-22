"""Les grandeurs affichées : une icône, deux espaces, la valeur.

Documents : docs/adr/0012-courbes-en-braille-et-icones.md ; docs/designs/niveau-2-j1-commerce.md,
objectif 11 et plan détaillé, point 6. Ce module est le seul du client qui contient les icônes.
Elles viennent des polices Nerd Font ; l'option `--symboles-simples` les remplace par des symboles
ordinaires.
"""

from rich.text import Text

from fourx.clients.palette import PALETTE
from fourx.schema.protocol import NOMINAL_TICK_PERIOD_S

ICONES = {
    "argent": "",
    "distance": "",
    "durée": "",
    "volume": "",
    "poids": "",
}
SYMBOLES_SIMPLES = {
    "argent": "¤",
    "distance": "↦",
    "durée": "◔",
    "volume": "◫",
    "poids": "▼",
}

THINGS = {
    "système": ("\u25c6", "\u25c6"),
    "vaisseau": ("\U000f0463", "▲"),
    "station": ("\U000f0471", "⌂"),
    "gisement": ("\U000f0629", "∴"),
}
"""Les types d'éléments de la carte (niveau 2 de J1, plan détaillé, point 8 septies) : le glyphe
Nerd Font et le symbole simple de chacun. Un glyphe peut déborder sur la case suivante : il est
suivi d'une espace là où il précède du texte."""

_symboles = dict(ICONES)
_choses = {nom: glyphe for nom, (glyphe, _) in THINGS.items()}


def choisir_symboles(simples: bool) -> None:
    """Les icônes Nerd Font, ou les symboles simples, pour tout le client."""
    _symboles.update(SYMBOLES_SIMPLES if simples else ICONES)
    _choses.update({nom: paire[1 if simples else 0] for nom, paire in THINGS.items()})


def thing(kind: str) -> str:
    """L'icône d'un type d'élément de la carte (une clé de `THINGS`), selon le choix des
    symboles."""
    return _choses[kind]


def icon(kind: str) -> str:
    """L'icône d'une grandeur (une clé de `ICONES`), selon le choix des symboles."""
    return _symboles[kind]


def amount(kind: str, text: str) -> Text:
    """Une valeur précédée de l'icône de sa grandeur (une clé de `ICONES`)."""
    couleur = PALETTE["vaisseau" if kind == "argent" else "accent"]
    return Text.assemble((_symboles[kind], couleur), f"  {text}")


def duration_text(ticks: int) -> str:
    """« 1 h 20 min » : la durée à la période nominale, arrondie à la minute supérieure."""
    secondes = round(ticks * NOMINAL_TICK_PERIOD_S)
    heures, minutes = divmod(-(-secondes // 60), 60)
    if heures == 0:
        return f"{minutes} min"
    return f"{heures} h {minutes} min" if minutes else f"{heures} h"


def duration(ticks: int) -> Text:
    """Une durée, avec son icône."""
    return amount("durée", duration_text(ticks))
