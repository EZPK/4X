"""Tests de la page d'accueil et du statut d'avancement (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 8 et 11 ; plan détaillé, point 10). Aucun appel réseau."""

import re
import shutil
from datetime import UTC, datetime, timedelta
from pathlib import Path

import msgspec
import msgspec.json
import pytest

from fourx.server.tunables_loader import load_tunables
from fourx.tools import homepage
from fourx.tools.generated_game import play
from fourx.tools.homepage import (
    date_du_dossier,
    index_html,
    page_values,
    principal,
    pulls_html,
    values_html,
)
from fourx.tools.status import (
    BuildState,
    BuildStep,
    GithubState,
    MergedPull,
    OpenPull,
    Status,
    WorkflowState,
    freshness,
    generated_game_ranges,
    progress_status,
)

LUE = datetime(2026, 12, 1, 3, 0, tzinfo=UTC)
FOURCHETTES = generated_game_ranges()


def iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def github(
    ci: str = "success",
    nuit: str = "success",
    age_nuit: timedelta = timedelta(hours=2),
    erreur: str | None = None,
    titre: str = "une pull request",
) -> GithubState:
    workflows = {
        "ci.yml": WorkflowState(net_conclusion=ci, net_run_at=iso(LUE - timedelta(hours=1))),
        "nuit.yml": WorkflowState(net_conclusion=nuit, net_run_at=iso(LUE - age_nuit)),
    }
    return GithubState(
        read_at=iso(LUE),
        error=erreur,
        workflows={} if erreur else workflows,
        milestone="M2",
        open_pulls=(OpenPull(number=70, title=titre, created_at=iso(LUE - timedelta(days=3))),),
        merged=(MergedPull(number=69, title="fusionnée", merged_at="2026-11-30T22:00:00Z"),),
    )


def construction(echec: str | None = None, cause: str | None = None) -> BuildState:
    return BuildState(
        commit="0" * 40,
        steps=tuple(
            BuildStep(name=n, ok=n != echec, cause=cause if n == echec else None, at=iso(LUE))
            for n in ("partie_generee", "conservation", "github", "page")
        ),
    )


# --- Statut d'avancement


def test_avancement_vert() -> None:
    assert progress_status(github(), LUE, FOURCHETTES) == Status(
        level="green", cause="contrôles après fusion réussis, contrôles de nuit frais"
    )


@pytest.mark.parametrize("echec", ["failure", "timed_out", "startup_failure"])
@pytest.mark.parametrize("fichier", ["ci", "nuit"])
def test_avancement_rouge_sur_un_resultat_net_en_echec(fichier: str, echec: str) -> None:
    etat = github(ci=echec) if fichier == "ci" else github(nuit=echec)
    assert progress_status(etat, LUE, FOURCHETTES) == Status(
        level="red", cause=f"contrôle après fusion en échec : {fichier}.yml ({echec})"
    )


@pytest.mark.parametrize(
    "cause",
    [
        "réseau injoignable",
        "API GitHub en erreur",
        "aucun résultat net dans les 50 dernières exécutions",
    ],
)
def test_avancement_rouge_quand_l_etat_est_illisible(cause: str) -> None:
    assert progress_status(github(erreur=cause), LUE, FOURCHETTES) == Status(
        level="red", cause=f"état des contrôles après fusion illisible : {cause}"
    )


def test_avancement_rouge_quand_un_fichier_n_a_pas_de_resultat_net() -> None:
    etat = msgspec.structs.replace(github(), workflows={"ci.yml": github().workflows["ci.yml"]})
    assert progress_status(etat, LUE, FOURCHETTES) == Status(
        level="red",
        cause="état des contrôles après fusion illisible : aucun résultat net pour nuit.yml",
    )


def test_avancement_orange_au_dela_de_48_h_et_vert_a_48_h() -> None:
    assert progress_status(github(age_nuit=timedelta(hours=49)), LUE, FOURCHETTES) == Status(
        level="orange", cause="contrôles de nuit vieux de 49 h, au-delà de 48 h"
    )
    assert progress_status(github(age_nuit=timedelta(hours=48)), LUE, FOURCHETTES).level == "green"


def test_fraicheur() -> None:
    assert freshness(github(age_nuit=timedelta(hours=3)), LUE) == 10_800
    assert freshness(github(erreur="réseau injoignable"), LUE) is None


# --- Page


@pytest.fixture(scope="module")
def generee(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Une partie générée courte, jouée une fois pour le module."""
    racine = tmp_path_factory.mktemp("generees")
    play(racine, load_tunables(), ticks=30)
    return racine


def page(generee: Path, tmp_path: Path, **options: object) -> str:
    etat = options.pop("github", github())
    build = options.pop("build", construction())
    jouees = options.pop("jouees", tmp_path / "jouees")
    assert isinstance(etat, GithubState) and isinstance(build, BuildState)
    assert isinstance(jouees, Path)
    return index_html(generee, jouees, etat, build, LUE + timedelta(minutes=5))


def statut(contenu: str, domaine: str) -> str:
    trouve = re.search(rf'data-domaine="{domaine}" data-statut="(\w+)"', contenu)
    assert trouve is not None
    return trouve.group(1)


def test_page_heure_de_construction_bandeau_et_seuil(generee: Path, tmp_path: Path) -> None:
    contenu = page(generee, tmp_path)
    assert '<time id="construction" datetime="2026-12-01T03:05:00Z">' in contenu
    assert '<div id="bandeau" hidden>Données de plus de 48 h</div>' in contenu
    assert "> 48 * 3600 * 1000" in contenu
    assert statut(contenu, "economie") == "orange"
    assert statut(contenu, "avancement") == "green"
    assert (
        "Relancer la construction : <code>systemctl --user start fourx-accueil.service" in contenu
    )


def test_page_construction_en_echec(generee: Path, tmp_path: Path) -> None:
    contenu = page(generee, tmp_path, build=construction("partie_generee", "<i>panne</i>"))
    assert statut(contenu, "economie") == "red"
    assert "construction en échec : &lt;i&gt;panne&lt;/i&gt;" in contenu
    assert "<i>panne</i>" not in contenu


def test_page_echappe_les_titres_de_pull_request(generee: Path, tmp_path: Path) -> None:
    contenu = page(generee, tmp_path, github=github(titre='<script>alert("x")</script>'))
    assert "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;" in contenu
    assert "<script>alert" not in contenu
    assert "#70" in contenu and "ouverte depuis 3 j" in contenu
    assert "#69 fusionnée (fusionnée le 2026-11-30)" in contenu
    assert "Jalon en cours : M2" in contenu


def test_page_place_occupee_et_budget(
    generee: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    contenu = page(generee, tmp_path)
    place = homepage.taille(generee)
    assert f"parties générées {place} octets, parties jouées 0 octets." in contenu
    assert "budget dépassé" not in contenu
    monkeypatch.setattr(homepage, "BUDGET_OCTETS", 10)
    assert "budget dépassé" in page(generee, tmp_path)


def test_page_parties_jouees_et_regeneration(generee: Path, tmp_path: Path) -> None:
    jouees = tmp_path / "jouees"
    (partie,) = generee.iterdir()
    complete = shutil.copytree(partie, jouees / "20261130-100000-000000")
    plantee = shutil.copytree(partie, jouees / "20261130-110000-000000")
    (plantee / "events" / "sale.parquet").unlink()
    contenu = page(generee, tmp_path, jouees=jouees)
    assert "<h3>2026-11-30 10:00:00 UTC</h3><p>graine 1, dernier tick 30, complète</p>" in contenu
    assert f'data-cle="parties/{complete.name}/money_supply"' in contenu
    assert "sans segments : à régénérer" in contenu
    assert f"uv run python -m fourx.tools.segments regenerer {plantee}" in contenu


def test_page_sans_partie_jouee(generee: Path, tmp_path: Path) -> None:
    assert "<p>Aucune partie jouée.</p>" in page(generee, tmp_path)


def test_page_sans_partie_generee(tmp_path: Path) -> None:
    (tmp_path / "vide").mkdir()
    contenu = page(tmp_path / "vide", tmp_path)
    assert statut(contenu, "economie") == "red"
    assert "partie générée incomplète" in contenu
    assert "Dernière partie générée : aucune" in contenu


def test_page_values_cles_et_valeurs(generee: Path, tmp_path: Path) -> None:
    (partie,) = generee.iterdir()
    valeurs = page_values(partie, tmp_path / "jouees", github(), construction())
    assert valeurs[f"economie/{partie.name}/money_supply"] == 0
    assert valeurs[f"economie/{partie.name}/velocity"] is None
    assert valeurs["avancement/github/freshness"] == 7200
    assert {c.split("/")[0] for c in valeurs} == {"economie", "avancement"}
    assert page_values(None, tmp_path, github(erreur="x"), construction()) == {
        "avancement/github/freshness": None
    }


def test_values_html_et_pulls_html() -> None:
    assert values_html({"a/b/velocity": 7, "a/b/price_index": None}, "x.html") == (
        '<ul><li><a href="x.html">vitesse de circulation (‰)</a> : '
        '<span data-cle="a/b/velocity">7</span></li>'
        '<li><a href="x.html">indice de prix (‰)</a> : '
        '<span data-cle="a/b/price_index">non mesurable</span></li></ul>'
    )
    assert "<li>aucune</li>" in pulls_html(
        msgspec.structs.replace(github(), open_pulls=(), merged=())
    )


def test_date_du_dossier() -> None:
    assert date_du_dossier(Path("20261130-202319-143250")) == "2026-11-30 20:23:19 UTC"
    assert date_du_dossier(Path("autre")) == "autre"


@pytest.mark.lent
def test_commande_echappe_aussi_dans_le_notebook_exporte(generee: Path, tmp_path: Path) -> None:
    fichier = tmp_path / "github.json"
    fichier.write_bytes(msgspec.json.encode(github(titre="<b>titre</b>")))
    build = tmp_path / "construction.json"
    build.write_bytes(msgspec.json.encode(construction()))
    sortie = tmp_path / "page"
    arguments = [
        "--sortie", str(sortie), "--parties-generees", str(generee),
        "--parties", str(tmp_path / "jouees"), "--github", str(fichier),
        "--construction", str(build),
    ]  # fmt: skip
    assert principal(arguments) == 0
    assert sorted(p.name for p in sortie.iterdir()) == [
        "avancement.html",
        "economie.html",
        "index.html",
        "parties.html",
    ]
    assert "&lt;b&gt;titre&lt;/b&gt;" in (sortie / "index.html").read_text(encoding="utf-8")
    exporte = (sortie / "avancement.html").read_text(encoding="utf-8")
    assert "&lt;b&gt;titre&lt;/b&gt;" in exporte.replace("\\u0026", "&")
    assert "\\u003Cb\\u003Etitre" not in exporte
