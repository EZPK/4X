"""Les figures de la page d'accueil (docs/designs/niveau-2-m2-observabilite.md, amendement 1 :
Technical Plan, points 8 bis et 13 ; plan détaillé, point 12 sexies).

Les fonctions ne reçoivent que des valeurs déjà calculées : les `WindowMetrics` de `compute` et
les fourchettes de `generated_game_ranges` pour l'économie, `GithubState` pour l'avancement.
Aucune métrique n'est calculée ici. Le seul texte qui ne vient pas du code, le titre d'une pull
request, entre par les données de la figure (`customdata`), échappé par
`html.escape(…, quote=False)`, et n'est jamais collé au gabarit de la bulle (`hovertemplate`).

Rappel : une pull request qui touche ce fichier ou `homepage.py` (y compris la feuille de style
de la page, une constante de `homepage.py`) joint une page construite, que le propriétaire ouvre
sur le portable avant de fusionner ; la pull request dit le chemin et la commande.
"""

import html
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

import plotly.graph_objects as go

from fourx.schema.ledger import Reason
from fourx.tools.economy import MOTIFS
from fourx.tools.metrics import Metrics, WindowMetrics
from fourx.tools.ranges import FENETRE, Ranges
from fourx.tools.status import (
    GithubState,
    OutOfRange,
    instant,
    local_day,
    windows_out_of_range,
)

VENTE = MOTIFS.index(Reason.ITEM_SALE)
TAXE = MOTIFS.index(Reason.SALE_TAX)
DOTATION = MOTIFS.index(Reason.STARTING_GRANT)
FRAIS = MOTIFS.index(Reason.ORDER_FEE)

# --- Couleurs et réglages (Technical Plan, point 8 bis, « Couleurs »)

BLEU = "#2f84e4"
ORANGE = "#ee6b2a"
AVERTISSEMENT = "#fbb315"
GRIS = "#7f7f7f"
BANDE = "rgba(10, 172, 35, 0.16)"
TRANSPARENT = "rgba(0,0,0,0)"
HAUTEUR = 200
# Virgule décimale, espace fine insécable entre les milliers.
SEPARATEURS = ",\N{NARROW NO-BREAK SPACE}"
CONFIG: dict[str, Any] = {
    "displayModeBar": False,
    "scrollZoom": False,
    "doubleClick": False,
    "responsive": True,
}
FOURCHETTE_ADMISE = "fourchette admise"
FOURCHETTE_DE_L_EMISSION = "fourchette de l'émission"
MONNAIE = "unités de monnaie"
POUR_MILLE = "\N{NARROW NO-BREAK SPACE}‰"
AUJOURD_HUI = "aujourd'hui, en cours"
AUJOURD_HUI_SUR_L_AXE = "aujourd'hui,<br>en cours"
AUCUNE_FUSION = "aucune fusion"

# --- Dates en français, d'une table fixe (la locale du service peut être `C`)

JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
JOURS_ABREGES = ("lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim.")
MOIS = (
    "janvier", "février", "mars", "avril", "mai", "juin",
    "juillet", "août", "septembre", "octobre", "novembre", "décembre",
)  # fmt: skip
MOIS_ABREGES = (
    "janv.", "févr.", "mars", "avr.", "mai", "juin",
    "juil.", "août", "sept.", "oct.", "nov.", "déc.",
)  # fmt: skip


def quantieme(jour: int) -> str:
    """Le numéro du jour dans le mois : « 1er », puis « 2 », « 3 »…"""
    return "1er" if jour == 1 else str(jour)


def jour_court(jour: date) -> str:
    """« lun. 30 », pour l'axe des fusions."""
    return f"{JOURS_ABREGES[jour.weekday()]} {quantieme(jour.day)}"


def jour_long(jour: date) -> str:
    """« lundi 30 novembre », pour le titre d'une bulle des fusions."""
    return f"{JOURS[jour.weekday()]} {quantieme(jour.day)} {MOIS[jour.month - 1]}"


# --- Les cartes (tableau des cartes du Technical Plan, point 8 bis, qui fait foi ; plus les cartes
# « frais d'ordre » et « dotation des PNJ », ajoutées à J1 pour les motifs nouveaux :
# niveau-2-j1-commerce.md, point 8 sexies. Chacune a sa propre échelle : la dotation, versée une
# fois au début de la partie, écraserait les frais sur une même figure.)

SERIES: dict[str, Callable[[WindowMetrics], int | None]] = {
    "money_supply": lambda f: f.money_supply,
    "money_supply_growth": lambda f: f.money_supply_growth,
    "issued_ore_sale": lambda f: f.issued_by_reason[VENTE],
    "destroyed_sale_tax": lambda f: f.destroyed_by_reason[TAXE],
    "issued_starting_grant": lambda f: f.issued_by_reason[DOTATION],
    "destroyed_order_fee": lambda f: f.destroyed_by_reason[FRAIS],
    "destruction_tax_gap": lambda f: f.destruction_tax_gap,
    "velocity": lambda f: f.velocity,
    "inequality": lambda f: f.inequality,
    "idle_share": lambda f: f.idle_share,
    "price_index": lambda f: f.price_index,
}
"""La valeur d'une fenêtre pour chaque clé par fenêtre (`economie/<partie>/<clé>/<tick>`)."""

NOMS_DES_SERIES = {
    "money_supply": "masse monétaire",
    "money_supply_growth": "croissance",
    "issued_ore_sale": "émission (vente de minerai)",
    "destroyed_sale_tax": "destruction (taxe de vente)",
    "issued_starting_grant": "émission (dotation des PNJ)",
    "destroyed_order_fee": "destruction (frais d'ordre)",
    "destruction_tax_gap": "écart",
    "velocity": "vitesse",
    "inequality": "inégalité",
    "idle_share": "argent inactif",
    "price_index": "indice de prix",
}


@dataclass(frozen=True)
class Carte:
    """Une ligne du tableau des cartes : `series` sont les clés par fenêtre ; `forme` est
    « ligne », « barres » ou `None` (pas de figure) ; `fourchette` est le nom du champ de
    `Ranges` tracé et mentionné ; `en_tete` donne les clés de `page_values` du chiffre en tête."""

    cle: str
    nom: str
    question: str
    series: tuple[str, ...]
    forme: str | None
    fourchette: str | None
    en_tete: tuple[str, ...]
    libelle_en_tete: str
    unite: str
    raison: str = ""


SANS_MASSE = "aucune masse monétaire ou aucun portefeuille"
CARTES = (
    Carte(
        "money_supply", "masse monétaire",
        "Combien d'argent existe dans le jeu, en fin de fenêtre ?",
        ("money_supply",), "ligne", None, ("money_supply",), "en fin de partie", MONNAIE,
    ),
    Carte(
        "money_supply_growth", "croissance de la masse",
        "Combien d'argent chaque fenêtre a-t-elle ajouté ?",
        ("money_supply_growth",), "barres", "money_supply_growth", (), "", MONNAIE,
    ),
    Carte(
        "issued_destroyed", "émission et destruction",
        "D'où vient l'argent, et où disparaît-il ?",
        ("issued_ore_sale", "destroyed_sale_tax"), "barres", "issued_by_reason",
        ("issued", "destroyed"), "sur la partie entière, tous motifs", MONNAIE,
    ),
    Carte(
        "order_fee", "frais d'ordre",
        "Combien d'argent les frais des ordres mis en file détruisent-ils ?",
        ("destroyed_order_fee",), "barres", None, (), "", MONNAIE,
    ),
    Carte(
        "starting_grant", "dotation des PNJ",
        "Combien d'argent la dotation de départ des PNJ a-t-elle créé ?",
        ("issued_starting_grant",), "barres", None, (), "", MONNAIE,
    ),
    Carte(
        "destruction_tax_gap", "écart entre la destruction et les taxes",
        "La destruction est-elle égale aux taxes et aux achats ?",
        ("destruction_tax_gap",), None, "destruction_tax_gap", ("destruction_tax_gap",),
        "sur la partie entière", MONNAIE,
    ),
    Carte(
        "velocity", "vitesse de circulation",
        "Quelle part de l'argent change de main pendant chaque fenêtre ?",
        ("velocity",), "ligne", "velocity", ("velocity",),
        "sur la partie entière : argent sorti des portefeuilles, rapporté à la masse de fin de "
        "partie", "‰", SANS_MASSE,
    ),
    Carte(
        "inequality", "inégalité des portefeuilles",
        "L'argent est-il réparti également entre les PNJ ?",
        ("inequality",), "ligne", "inequality", ("inequality",), "en fin de partie", "‰",
        SANS_MASSE,
    ),
    Carte(
        "idle_share", "part de l'argent inactif",
        "Quelle part de l'argent dort depuis plus d'une fenêtre ?",
        ("idle_share",), "ligne", "idle_share", ("idle_share",), "en fin de partie", "‰",
        SANS_MASSE,
    ),
    Carte(
        "price_index", "indice de prix",
        "Les prix du minerai montent-ils ou baissent-ils ?",
        ("price_index",), "ligne", "price_index", ("price_index",),
        "dernière fenêtre (c'est aussi sa valeur sur la partie entière)", "‰",
        "au moins un minerai n'a jamais été vendu",
    ),
)  # fmt: skip


def libelle_de_fenetre(premier_tick: int) -> str:
    """« 10001-20000 », comme dans la cause d'un statut."""
    return f"{premier_tick}-{premier_tick + FENETRE - 1}"


def mesurable(carte: Carte, metrics: Metrics) -> bool:
    """Vrai si au moins une fenêtre de la carte est mesurable."""
    return any(SERIES[s](f) is not None for s in carte.series for f in metrics.windows)


# --- Figures


def mise_en_page(figure: go.Figure, legende: int, etiquettes: list[str]) -> go.Figure:
    """Réglages communs : pas d'interaction autre que le survol, fond transparent, gris neutre.
    `legende` est le nombre d'entrées de la légende ; `etiquettes` sont les catégories écrites
    sur l'axe horizontal, sans rotation."""
    axe = {"fixedrange": True, "color": GRIS, "gridcolor": GRIS, "linecolor": GRIS}
    figure.update_layout(
        template="none",
        dragmode=False,
        height=HAUTEUR,
        margin={"l": 64, "r": 8, "t": 8 + 18 * legende, "b": 28},
        paper_bgcolor=TRANSPARENT,
        plot_bgcolor=TRANSPARENT,
        font={"color": GRIS, "size": 11},
        separators=SEPARATEURS,
        showlegend=legende > 0,
        legend={
            "orientation": "h",
            "font": {"size": 10},
            "x": 0,
            "y": 1,
            "yanchor": "bottom",
            "itemclick": False,
            "itemdoubleclick": False,
        },
        hovermode="x unified",
        barmode="group",
        xaxis={
            **axe,
            "type": "category",
            "showgrid": False,
            "tickangle": 0,
            "tickvals": etiquettes,
        },
        yaxis={**axe, "tickformat": ",d", "rangemode": "tozero", "zeroline": False},
    )
    return figure


def unite_de_bulle(unite: str) -> str:
    return POUR_MILLE if unite == "‰" else f" {unite}"


def figure_de_carte(
    carte: Carte, metrics: Metrics, ranges: Ranges, hors: tuple[OutOfRange, ...]
) -> go.Figure:
    """La figure d'une carte : la bande de fourchette, les séries, et une croix sur chaque fenêtre
    hors fourchette."""
    fenetres = [libelle_de_fenetre(f.first_tick) for f in metrics.windows]
    figure = go.Figure()
    borne: tuple[int, int] | None = None
    if carte.fourchette is not None:
        borne = getattr(ranges, carte.fourchette)
        minimum, maximum = borne
        figure.add_trace(
            go.Scatter(
                x=fenetres + fenetres[::-1],
                y=[maximum] * len(fenetres) + [minimum] * len(fenetres),
                fill="toself",
                fillcolor=BANDE,
                line={"width": 0},
                mode="lines",
                name=FOURCHETTE_DE_L_EMISSION
                if carte.cle == "issued_destroyed"
                else FOURCHETTE_ADMISE,
                hoverinfo="skip",
                showlegend=True,
            )
        )
    plusieurs = len(carte.series) > 1
    for rang, serie in enumerate(carte.series):
        valeurs = [SERIES[serie](f) for f in metrics.windows]
        couleur = BLEU if rang == 0 else ORANGE
        avec_borne = borne is not None and rang == 0
        gabarit = f"{NOMS_DES_SERIES[serie]} : %{{y:,d}}{unite_de_bulle(carte.unite)}"
        if avec_borne:
            gabarit += f"<br>{FOURCHETTE_ADMISE} : %{{customdata[0]:,d}} à %{{customdata[1]:,d}}"
        commun: dict[str, Any] = {
            "x": fenetres,
            "y": valeurs,
            "name": NOMS_DES_SERIES[serie],
            "showlegend": plusieurs,
            "hovertemplate": gabarit + "<extra></extra>",
            "customdata": [list(borne)] * len(fenetres) if avec_borne and borne else None,
        }
        if carte.forme == "barres":
            figure.add_trace(go.Bar(marker={"color": couleur}, **commun))
        else:
            figure.add_trace(
                go.Scatter(
                    mode="lines+markers",
                    connectgaps=False,
                    line={"color": couleur, "width": 2},
                    marker={"color": couleur, "size": 6},
                    **commun,
                )
            )
    if hors:
        figure.add_trace(
            go.Scatter(
                x=[libelle_de_fenetre(h.first_tick) for h in hors],
                y=[h.value for h in hors],
                mode="markers",
                marker={"symbol": "x", "size": 13, "color": AVERTISSEMENT},
                name="hors fourchette",
                hoverinfo="skip",
                showlegend=False,
            )
        )
    entrees = (borne is not None) + (len(carte.series) if plusieurs else 0)
    return mise_en_page(figure, entrees, fenetres[::3])


def economy_figures(metrics: Metrics, ranges: Ranges) -> dict[str, go.Figure]:
    """Les figures des cartes, par clé de carte ; ni l'écart entre la destruction et les taxes,
    ni une carte dont aucune fenêtre n'est mesurable, n'en ont."""
    hors = windows_out_of_range(metrics, ranges)
    return {
        carte.cle: figure_de_carte(
            carte, metrics, ranges, hors[carte.fourchette] if carte.fourchette else ()
        )
        for carte in CARTES
        if carte.forme is not None and mesurable(carte, metrics)
    }


def jours_des_fusions(github: GithubState) -> list[date]:
    """Les sept jours complets qui précèdent le jour de lecture, puis le jour de lecture."""
    aujourd_hui = local_day(instant(github.read_at))
    return [aujourd_hui - timedelta(days=n) for n in range(7, -1, -1)]


def fusions_par_jour(github: GithubState) -> dict[date, list[str]]:
    """Les lignes « #69 titre » de chaque jour, titres échappés, dans l'ordre de `merged`."""
    par_jour: dict[date, list[str]] = {jour: [] for jour in jours_des_fusions(github)}
    for pull in github.merged:
        jour = local_day(instant(pull.merged_at))
        if jour in par_jour:
            par_jour[jour].append(f"#{pull.number} {html.escape(pull.title, quote=False)}")
    return par_jour


def progress_figure(github: GithubState) -> go.Figure:
    """Les fusions par jour : sept jours complets, puis le jour de lecture, distingué."""
    par_jour = fusions_par_jour(github)
    jours = list(par_jour)
    libelles = [jour_court(j).replace(" ", "<br>") for j in jours[:-1]] + [AUJOURD_HUI_SUR_L_AXE]
    figure = go.Figure(
        go.Bar(
            x=libelles,
            y=[len(par_jour[j]) for j in jours],
            marker={"color": BLEU, "opacity": [1.0] * (len(jours) - 1) + [0.45]},
            customdata=[[jour_long(j), "<br>".join(par_jour[j]) or AUCUNE_FUSION] for j in jours],
            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<extra></extra>",
            name="fusions",
            showlegend=False,
        )
    )
    mise_en_page(figure, 0, libelles)
    figure.update_layout(hovermode="closest", margin={"l": 32, "b": 40})
    return figure
