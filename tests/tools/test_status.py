"""Tests du statut du domaine « économie et jeu » (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 5 et 8 ; plan détaillé, point 8)."""

from datetime import datetime, timedelta
from pathlib import Path

import msgspec
import msgspec.json
import msgspec.structs
import pytest

from fourx.core.world import generate, npc_count
from fourx.server.tunables_loader import load_tunables
from fourx.tools.invariants import Violation
from fourx.tools.metrics import Metrics, WindowMetrics
from fourx.tools.ranges import Ranges, metric_ranges
from fourx.tools.status import (
    BuildState,
    BuildStep,
    GithubState,
    OutOfRange,
    Status,
    WorkflowState,
    economy_status,
    freshness,
    generated_game_ranges,
    instant,
    local_day,
    local_time,
    progress_status,
    read_build,
    read_github,
    windows_out_of_range,
)

LUE = "2026-12-01T03:00:00Z"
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


def fenetre(first_tick: int = 1, **champs: object) -> WindowMetrics:
    base = WindowMetrics(
        first_tick=first_tick,
        money_supply=500,
        money_supply_growth=500,
        issued_by_reason=(550, 0),
        destroyed_by_reason=(0, 50),
        destruction_tax_gap=0,
        price_index=None,
        velocity=100,
        idle_share=0,
        inequality=20,
    )
    return msgspec.structs.replace(base, **champs)


def metriques(*fenetres: WindowMetrics) -> Metrics:
    return Metrics(windows=fenetres or (fenetre(),), whole=fenetre())


def construction(echec: str | None = None, cause: str | None = None) -> BuildState:
    return BuildState(
        commit="0" * 40,
        steps=tuple(
            BuildStep(name=n, ok=n != echec, cause=cause if n == echec else None, at="t")
            for n in ("partie_generee", "conservation", "github", "page")
        ),
    )


def test_vert() -> None:
    assert economy_status(metriques(), (), construction(), FOURCHETTES) == Status(
        level="green", cause="aucun invariant violé, toutes les métriques dans leurs fourchettes"
    )


def test_rouge_construction_en_echec_avant_tout_le_reste() -> None:
    attendu = Status(level="red", cause="construction en échec : panel jouer a échoué")
    statut = economy_status(
        None, None, construction("partie_generee", "panel jouer a échoué"), FOURCHETTES
    )
    assert statut == attendu
    sans_cause = economy_status(metriques(), (), construction("partie_generee"), FOURCHETTES)
    assert sans_cause == Status(level="red", cause="construction en échec")


def test_une_autre_etape_en_echec_ne_compte_pas() -> None:
    for etape in ("conservation", "github", "page"):
        assert (
            economy_status(metriques(), (), construction(etape, "x"), FOURCHETTES).level == "green"
        )


def test_rouge_partie_generee_incomplete() -> None:
    assert economy_status(None, (), construction(), FOURCHETTES) == Status(
        level="red", cause="partie générée incomplète"
    )


def test_rouge_invariants_non_verifiables() -> None:
    assert economy_status(metriques(), None, construction(), FOURCHETTES) == Status(
        level="red", cause="invariants non vérifiables : invariants.jsonl absent"
    )


def test_rouge_invariant_viole() -> None:
    une = (Violation(2, 7, "compteur de destruction et écritures du tick différents"),)
    assert economy_status(metriques(), une, construction(), FOURCHETTES) == Status(
        level="red",
        cause="invariant 2 violé au tick 7 : "
        "compteur de destruction et écritures du tick différents",
    )
    deux = (Violation(3, 9, "a"), Violation(1, 12, "b"))
    assert economy_status(metriques(), deux, construction(), FOURCHETTES).cause == (
        "invariant 3 violé au tick 9 : a (2 violations)"
    )


@pytest.mark.parametrize(
    ("champs", "libelle", "valeur", "bornes"),
    [
        ({"money_supply_growth": -1}, "croissance de la masse monétaire", -1, "[0, 1000]"),
        ({"money_supply_growth": 1001}, "croissance de la masse monétaire", 1001, "[0, 1000]"),
        ({"issued_by_reason": (0, 9)}, "émission de la vente de minerai", 0, "[1, 1000]"),
        ({"issued_by_reason": (1001, 0)}, "émission de la vente de minerai", 1001, "[1, 1000]"),
        ({"destruction_tax_gap": 3}, "écart entre la destruction et les taxes", 3, "[0, 0]"),
        ({"destruction_tax_gap": -3}, "écart entre la destruction et les taxes", -3, "[0, 0]"),
        ({"price_index": 799}, "indice de prix", 799, "[800, 1200]"),
        ({"price_index": 1201}, "indice de prix", 1201, "[800, 1200]"),
        ({"velocity": 201}, "vitesse de circulation", 201, "[0, 200]"),
        ({"idle_share": 101}, "part de l'argent inactif", 101, "[0, 100]"),
        ({"inequality": 101}, "inégalité des portefeuilles", 101, "[0, 100]"),
    ],
)
def test_orange_metrique_hors_de_sa_fourchette(
    champs: dict[str, object], libelle: str, valeur: int, bornes: str
) -> None:
    statut = economy_status(
        metriques(fenetre(), fenetre(10_001, **champs)), (), construction(), FOURCHETTES
    )
    assert statut == Status(
        level="orange",
        cause=f"{libelle} hors de sa fourchette sur la fenêtre 10001-20000 : "
        f"{valeur} hors de {bornes}",
    )


def test_extremites_incluses_et_non_mesurables_ignorees() -> None:
    bords = fenetre(
        money_supply_growth=1000,
        issued_by_reason=(1, 0),
        price_index=1200,
        velocity=200,
        idle_share=100,
        inequality=100,
    )
    assert economy_status(metriques(bords), (), construction(), FOURCHETTES).level == "green"
    vides = fenetre(price_index=None, velocity=None, idle_share=None, inequality=None)
    assert economy_status(metriques(vides), (), construction(), FOURCHETTES).level == "green"


def test_premiere_fenetre_et_premiere_metrique_hors_fourchette() -> None:
    statut = economy_status(
        metriques(fenetre(velocity=300, inequality=300), fenetre(10_001, money_supply_growth=-5)),
        (),
        construction(),
        FOURCHETTES,
    )
    assert statut.cause.startswith("vitesse de circulation hors de sa fourchette sur la fenêtre 1-")


def test_build_state_decode_construction_json() -> None:
    contenu = (
        b'{"commit": "abc", "steps": [{"name": "partie_generee", "ok": false, '
        b'"cause": "x", "at": "2026-12-01T03:00:00Z"}]}'
    )
    assert msgspec.json.decode(contenu, type=BuildState) == BuildState(
        commit="abc",
        steps=(BuildStep(name="partie_generee", ok=False, cause="x", at="2026-12-01T03:00:00Z"),),
    )


def test_fourchettes_de_la_partie_generee() -> None:
    reglages = load_tunables()
    attendu = metric_ranges(generate(1, reglages), npc_count(1, reglages), reglages)
    assert generated_game_ranges() == attendu
    assert generated_game_ranges(reglages) == attendu
    autres = msgspec.structs.replace(reglages, tax_rate_bp=2000)
    assert generated_game_ranges(autres).velocity != attendu.velocity


# --- Avancement du projet (plan détaillé, point 10) : cas que les tests de la page ne couvrent pas


def etat_github(erreur: str | None = None, age_s: int = 0, nuit: bool = True) -> GithubState:
    workflows = {"ci.yml": WorkflowState(net_conclusion="success", net_run_at=LUE)}
    if nuit:
        lancee = (instant(LUE) - timedelta(seconds=age_s)).strftime("%Y-%m-%dT%H:%M:%SZ")
        workflows["nuit.yml"] = WorkflowState(net_conclusion="success", net_run_at=lancee)
    return GithubState(
        read_at=LUE, error=erreur, workflows=workflows, milestone="M2", open_pulls=(), merged=()
    )


def test_freshness_sans_valeur_si_erreur_meme_avec_nuit_ou_sans_nuit() -> None:
    assert freshness(etat_github(erreur="réseau injoignable"), instant(LUE)) is None
    assert freshness(etat_github(nuit=False), instant(LUE)) is None
    assert freshness(etat_github(age_s=90), instant(LUE)) == 90


def test_fraicheur_nulle_est_dans_la_fourchette() -> None:
    assert progress_status(etat_github(age_s=0), instant(LUE), FOURCHETTES).level == "green"
    futur = progress_status(etat_github(age_s=-1), instant(LUE), FOURCHETTES)
    assert futur == Status(level="orange", cause="contrôles de nuit vieux de -1 h, au-delà de 48 h")


def test_read_github_et_read_build(tmp_path: Path) -> None:
    fichier = tmp_path / "github.json"
    fichier.write_bytes(msgspec.json.encode(etat_github(age_s=5)))
    assert read_github(fichier) == etat_github(age_s=5)
    build = tmp_path / "construction.json"
    build.write_bytes(msgspec.json.encode(construction("github", "x")))
    assert read_build(build) == construction("github", "x")


# --- Amendement 1 : fenêtres hors fourchette, heure et jour locaux


def test_windows_out_of_range_une_cle_par_metrique_dans_l_ordre_des_fenetres() -> None:
    hors = windows_out_of_range(
        metriques(
            fenetre(velocity=300, price_index=None),
            fenetre(10_001, velocity=201, inequality=100),
            fenetre(20_001, velocity=200),
        ),
        FOURCHETTES,
    )
    assert list(hors) == [
        "money_supply_growth",
        "issued_by_reason",
        "destruction_tax_gap",
        "price_index",
        "velocity",
        "idle_share",
        "inequality",
    ]
    assert hors["velocity"] == (
        OutOfRange(first_tick=1, last_tick=10_000, value=300, minimum=0, maximum=200),
        OutOfRange(first_tick=10_001, last_tick=20_000, value=201, minimum=0, maximum=200),
    )
    assert all(hors[nom] == () for nom in hors if nom != "velocity")


def test_windows_out_of_range_sous_le_minimum_et_sans_fenetre() -> None:
    hors = windows_out_of_range(metriques(fenetre(issued_by_reason=(0, 0))), FOURCHETTES)
    assert hors["issued_by_reason"] == (
        OutOfRange(first_tick=1, last_tick=10_000, value=0, minimum=1, maximum=1000),
    )
    vide = windows_out_of_range(Metrics(windows=(), whole=fenetre()), FOURCHETTES)
    assert vide == {nom: () for nom in vide} and len(vide) == 7
    assert "freshness" not in vide


def test_cause_hors_fourchette_inchangee() -> None:
    statut = economy_status(
        metriques(fenetre(), fenetre(10_001, inequality=101, velocity=250)),
        (),
        construction(),
        FOURCHETTES,
    )
    assert statut == Status(
        level="orange",
        cause="vitesse de circulation hors de sa fourchette sur la fenêtre 10001-20000 : "
        "250 hors de [0, 200]",
    )


@pytest.mark.usefixtures("fuseau_new_york")
@pytest.mark.parametrize(
    ("utc", "heure_de_paris"),
    [
        ("2026-12-01T23:30:00Z", datetime(2026, 12, 2, 0, 30)),
        ("2026-10-24T22:30:00Z", datetime(2026, 10, 25, 0, 30)),
        ("2026-10-25T22:30:00Z", datetime(2026, 10, 25, 23, 30)),
    ],
)
def test_heure_et_jour_de_paris(utc: str, heure_de_paris: datetime) -> None:
    locale = local_time(instant(utc))
    assert locale.replace(tzinfo=None) == heure_de_paris
    ete = heure_de_paris.month == 10 and heure_de_paris.hour < 3
    assert locale.tzname() == ("CEST" if ete else "CET")
    assert local_day(instant(utc)) == heure_de_paris.date()


def test_github_json_d_avant_l_amendement_se_lit_encore(tmp_path: Path) -> None:
    chemin = tmp_path / "github.json"
    chemin.write_text(
        '{"read_at": "2026-12-01T03:00:00Z", "error": null, "workflows": {}, '
        '"milestone": "M2", "open_pulls": [], "merged": []}',
        encoding="utf-8",
    )
    lu = read_github(chemin)
    assert lu.nights == () and lu.milestones == () and lu.merged_truncated is False
