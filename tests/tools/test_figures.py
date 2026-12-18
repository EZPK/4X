"""Tests des figures de la page d'accueil (docs/designs/niveau-2-m2-observabilite.md, amendement 1 :
Technical Plan, point 8 bis ; plan détaillé, point 12 sexies ; objectifs 12, 13 et 15)."""

from datetime import date
from typing import Any

import msgspec
import pytest

from fourx.tools import figures
from fourx.tools.figures import (
    AUCUNE_FUSION,
    CARTES,
    CONFIG,
    SERIES,
    economy_figures,
    fusions_par_jour,
    jour_court,
    jour_long,
    libelle_de_fenetre,
    progress_figure,
    quantieme,
)
from fourx.tools.metrics import Metrics, WindowMetrics
from fourx.tools.ranges import Ranges
from fourx.tools.status import GithubState, MergedPull

FOURCHETTES = Ranges(
    money_supply_growth=(0, 1000),
    issued_by_reason=(1, 1000),
    destruction_tax_gap=(0, 0),
    price_index=(800, 1200),
    velocity=(0, 200),
    idle_share=(0, 100),
    inequality=(0, 100),
    freshness=(0, 172_800),
)


def fenetre(first_tick: int, **champs: object) -> WindowMetrics:
    base = WindowMetrics(
        first_tick=first_tick,
        money_supply=500 + first_tick,
        money_supply_growth=500,
        issued_by_reason=(550, 0, 3, 0, 0, 0, 0, 60),
        destroyed_by_reason=(0, 50, 4, 0, 0, 0, 7, 0),
        destruction_tax_gap=0,
        price_index=None,
        velocity=100,
        idle_share=0,
        inequality=20,
    )
    return msgspec.structs.replace(base, **champs)


def metriques(*fenetres: WindowMetrics) -> Metrics:
    return Metrics(windows=fenetres, whole=fenetres[-1])


TROIS = metriques(
    fenetre(1, price_index=1000),
    fenetre(10_001, velocity=300, price_index=None),
    fenetre(20_001, price_index=900, inequality=None),
)


def traces(figure: Any) -> dict[str, Any]:
    return {t["name"]: t for t in figure.to_dict()["data"]}


def test_une_figure_par_carte_sauf_l_ecart_et_les_cartes_non_mesurables() -> None:
    assert list(economy_figures(TROIS, FOURCHETTES)) == [
        "money_supply",
        "money_supply_growth",
        "issued_destroyed",
        "order_fee",
        "starting_grant",
        "velocity",
        "inequality",
        "idle_share",
        "price_index",
    ]
    sans_indice = metriques(fenetre(1), fenetre(10_001))
    assert "price_index" not in economy_figures(sans_indice, FOURCHETTES)
    vides = metriques(fenetre(1, velocity=None, idle_share=None, inequality=None))
    assert set(economy_figures(vides, FOURCHETTES)) == {
        "money_supply",
        "money_supply_growth",
        "issued_destroyed",
        "order_fee",
        "starting_grant",
    }


def test_les_donnees_des_figures_sont_celles_de_compute() -> None:
    figures_ = economy_figures(TROIS, FOURCHETTES)
    fenetres = ["1-10000", "10001-20000", "20001-30000"]
    for carte in CARTES:
        if carte.cle not in figures_:
            continue
        par_nom = traces(figures_[carte.cle])
        for serie in carte.series:
            trace = par_nom[figures.NOMS_DES_SERIES[serie]]
            assert list(trace["x"]) == fenetres, carte.cle
            assert list(trace["y"]) == [SERIES[serie](f) for f in TROIS.windows], serie
        if carte.fourchette is not None:
            minimum, maximum = getattr(FOURCHETTES, carte.fourchette)
            bande = par_nom[
                figures.FOURCHETTE_DE_L_EMISSION
                if carte.cle == "issued_destroyed"
                else figures.FOURCHETTE_ADMISE
            ]
            assert list(bande["y"]) == [maximum] * 3 + [minimum] * 3
            assert list(bande["x"]) == fenetres + fenetres[::-1]
            assert bande["fill"] == "toself" and bande["showlegend"] is True
        else:
            assert len(par_nom) == len(carte.series)
    emission = traces(figures_["issued_destroyed"])
    assert list(emission["émission (vente de minerai)"]["y"]) == [550, 550, 550]
    assert list(emission["destruction (taxe de vente)"]["y"]) == [50, 50, 50]


def test_trous_et_croix_sur_les_fenetres_hors_fourchette() -> None:
    figures_ = economy_figures(TROIS, FOURCHETTES)
    vitesse = traces(figures_["velocity"])
    assert list(vitesse["hors fourchette"]["x"]) == ["10001-20000"]
    assert list(vitesse["hors fourchette"]["y"]) == [300]
    assert vitesse["hors fourchette"]["marker"]["symbol"] == "x"
    assert vitesse["hors fourchette"]["marker"]["color"] == "#fbb315"
    indice = traces(figures_["price_index"])
    assert list(indice["indice de prix"]["y"]) == [1000, None, 900]
    assert indice["indice de prix"]["connectgaps"] is False
    assert "hors fourchette" not in indice
    assert "hors fourchette" not in traces(figures_["money_supply"])


def test_legende_bande_toujours_series_a_partir_de_deux() -> None:
    figures_ = economy_figures(TROIS, FOURCHETTES)
    assert figures_["money_supply"].layout.showlegend is False
    assert figures_["velocity"].layout.showlegend is True
    vitesse = traces(figures_["velocity"])
    assert vitesse["vitesse"]["showlegend"] is False
    emission = traces(figures_["issued_destroyed"])
    assert emission["émission (vente de minerai)"]["showlegend"] is True
    assert emission["destruction (taxe de vente)"]["showlegend"] is True
    assert emission["destruction (taxe de vente)"]["type"] == "bar"
    assert figures_["issued_destroyed"].layout.margin.t == 8 + 18 * 3


def test_configuration_et_mise_en_page() -> None:
    assert CONFIG == {
        "displayModeBar": False,
        "scrollZoom": False,
        "doubleClick": False,
        "responsive": True,
    }
    for figure in [*economy_figures(TROIS, FOURCHETTES).values(), progress_figure(github())]:
        mise = figure.layout
        assert mise.dragmode is False
        assert mise.height == 200
        assert mise.xaxis.fixedrange is True and mise.yaxis.fixedrange is True
        assert mise.xaxis.tickangle == 0
        assert mise.legend.itemclick is False and mise.legend.itemdoubleclick is False
        assert mise.font.color == "#7f7f7f"
        assert mise.xaxis.gridcolor == "#7f7f7f" and mise.yaxis.linecolor == "#7f7f7f"
        assert mise.paper_bgcolor == "rgba(0,0,0,0)" and mise.plot_bgcolor == "rgba(0,0,0,0)"
        assert mise.separators == ",\N{NARROW NO-BREAK SPACE}"
        assert mise.yaxis.tickformat == ",d"
    gabarit = figures.mise_en_page(progress_figure(github()), 0, []).layout.template
    assert gabarit.to_plotly_json() == {"data": {"scatter": [{"type": "scatter"}]}}


def test_couleurs_des_series_et_bulles() -> None:
    emission = traces(economy_figures(TROIS, FOURCHETTES)["issued_destroyed"])
    assert emission["émission (vente de minerai)"]["marker"]["color"] == "#2f84e4"
    assert emission["destruction (taxe de vente)"]["marker"]["color"] == "#ee6b2a"
    assert emission["émission (vente de minerai)"]["hovertemplate"] == (
        "émission (vente de minerai) : %{y:,d} unités de monnaie<br>"
        "fourchette admise : %{customdata[0]:,d} à %{customdata[1]:,d}<extra></extra>"
    )
    assert list(emission["émission (vente de minerai)"]["customdata"][0]) == [1, 1000]
    assert emission["destruction (taxe de vente)"]["hovertemplate"] == (
        "destruction (taxe de vente) : %{y:,d} unités de monnaie<extra></extra>"
    )
    vitesse = traces(economy_figures(TROIS, FOURCHETTES)["velocity"])
    assert vitesse["vitesse"]["hovertemplate"].startswith(
        "vitesse : %{y:,d}\N{NARROW NO-BREAK SPACE}‰<br>fourchette admise"
    )
    assert vitesse["vitesse"]["mode"] == "lines+markers"


def test_les_frais_d_ordre_et_la_dotation_ont_chacun_leur_carte() -> None:
    """Les motifs ORDER_FEE et STARTING_GRANT : une carte chacun, sans fourchette, en barres de
    la première couleur des séries."""
    figures_ = economy_figures(TROIS, FOURCHETTES)
    frais = traces(figures_["order_fee"])
    dotation = traces(figures_["starting_grant"])
    assert list(frais) == ["destruction (frais d'ordre)"]
    assert list(dotation) == ["émission (dotation des PNJ)"]
    assert list(frais["destruction (frais d'ordre)"]["y"]) == [7, 7, 7]
    assert list(dotation["émission (dotation des PNJ)"]["y"]) == [60, 60, 60]
    for trace in (frais["destruction (frais d'ordre)"], dotation["émission (dotation des PNJ)"]):
        assert trace["type"] == "bar" and trace["marker"]["color"] == "#2f84e4"
        assert trace["showlegend"] is False
    assert frais["destruction (frais d'ordre)"]["hovertemplate"] == (
        "destruction (frais d'ordre) : %{y:,d} unités de monnaie<extra></extra>"
    )


def test_libelles_de_fenetre_et_dates() -> None:
    assert libelle_de_fenetre(10_001) == "10001-20000"
    assert quantieme(1) == "1er" and quantieme(30) == "30"
    assert jour_court(date(2026, 11, 30)) == "lun. 30"
    assert jour_court(date(2026, 12, 1)) == "mar. 1er"
    assert jour_long(date(2026, 11, 30)) == "lundi 30 novembre"
    assert jour_long(date(2026, 12, 6)) == "dimanche 6 décembre"
    assert jour_long(date(2026, 8, 1)) == "samedi 1er août"


def github(*fusions: MergedPull, lue: str = "2026-12-01T10:00:00Z") -> GithubState:
    return GithubState(
        read_at=lue,
        error=None,
        workflows={},
        milestone="M2",
        open_pulls=(),
        merged=fusions,
    )


TITRE = "<b>gras</b> l'a %{x}"


def test_fusions_par_jour_huit_barres_et_jour_de_lecture() -> None:
    etat = github(
        MergedPull(number=72, title="aujourd'hui", merged_at="2026-12-01T08:00:00Z"),
        MergedPull(number=71, title=TITRE, merged_at="2026-11-30T09:00:00Z"),
        MergedPull(number=70, title="la veille aussi", merged_at="2026-11-30T08:00:00Z"),
        MergedPull(number=60, title="hors fenêtre", merged_at="2026-11-23T22:00:00Z"),
    )
    figure = progress_figure(etat)
    (barres,) = figure.to_dict()["data"]
    assert list(barres["x"]) == [
        "mar.<br>24", "mer.<br>25", "jeu.<br>26", "ven.<br>27", "sam.<br>28", "dim.<br>29",
        "lun.<br>30", "aujourd'hui,<br>en cours",
    ]  # fmt: skip
    assert list(barres["y"]) == [0, 0, 0, 0, 0, 0, 2, 1]
    assert list(barres["marker"]["opacity"]) == [1.0] * 7 + [0.45]
    assert [list(c) for c in barres["customdata"]][-2:] == [
        ["lundi 30 novembre", "#71 &lt;b&gt;gras&lt;/b&gt; l'a %{x}<br>#70 la veille aussi"],
        ["mardi 1er décembre", "#72 aujourd'hui"],
    ]
    assert list(barres["customdata"][0]) == ["mardi 24 novembre", AUCUNE_FUSION]
    assert barres["hovertemplate"] == "<b>%{customdata[0]}</b><br>%{customdata[1]}<extra></extra>"
    assert "gras" not in barres["hovertemplate"]
    assert figure.layout.hovermode == "closest"
    assert figure.layout.showlegend is False


@pytest.mark.usefixtures("fuseau_new_york")
def test_une_fusion_a_23_h_30_utc_compte_le_lendemain() -> None:
    etat = github(MergedPull(number=1, title="t", merged_at="2026-11-30T23:30:00Z"))
    par_jour = fusions_par_jour(etat)
    assert par_jour[date(2026, 12, 1)] == ["#1 t"]
    assert par_jour[date(2026, 11, 30)] == []
    assert list(par_jour)[0] == date(2026, 11, 24)
