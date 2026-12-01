"""Tests des données GitHub de la page (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, point 8 ; plan détaillé, point 10). Réponses GitHub enregistrées : aucun appel réseau."""

import io
import urllib.error
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import msgspec.json
import pytest

from fourx.tools.github_status import (
    API_EN_ERREUR,
    RESEAU,
    SANS_RESULTAT_NET,
    Illisible,
    etat,
    jalon,
    lire,
    principal,
    resultat_net,
)
from fourx.tools.status import GithubState, MergedPull, OpenPull, WorkflowState

MAINTENANT = datetime(2026, 12, 1, 3, 0, tzinfo=UTC)
RACINE = "https://api.github.com/repos/EZPK/4X"


def executions(*conclusions: str) -> dict[str, Any]:
    """Des exécutions, de la plus récente à la plus ancienne, une heure d'écart chacune."""
    return {
        "workflow_runs": [
            {"conclusion": c, "updated_at": f"2026-11-30T{20 - i:02d}:00:00Z"}
            for i, c in enumerate(conclusions)
        ]
    }


@pytest.mark.parametrize("conclusion", ["success", "failure", "timed_out", "startup_failure"])
def test_conclusions_qui_donnent_un_resultat_net(conclusion: str) -> None:
    assert resultat_net(executions(conclusion)) == WorkflowState(
        net_conclusion=conclusion, net_run_at="2026-11-30T20:00:00Z"
    )


@pytest.mark.parametrize("ignoree", ["cancelled", "skipped", "action_required", "neutral", "stale"])
def test_conclusions_ignorees_pour_le_resultat_net(ignoree: str) -> None:
    assert resultat_net(executions(ignoree, "success")) == WorkflowState(
        net_conclusion="success", net_run_at="2026-11-30T19:00:00Z"
    )


def test_une_annulation_apres_un_echec_ne_masque_pas_l_echec() -> None:
    assert resultat_net(executions("cancelled", "failure", "success")).net_conclusion == "failure"


def test_aucun_resultat_net() -> None:
    with pytest.raises(Illisible, match=SANS_RESULTAT_NET):
        resultat_net(executions("cancelled", "skipped"))
    with pytest.raises(Illisible, match=SANS_RESULTAT_NET):
        resultat_net({"workflow_runs": []})


def test_reponse_mal_formee() -> None:
    with pytest.raises(Illisible, match=API_EN_ERREUR):
        resultat_net({"autre": 1})
    with pytest.raises(Illisible, match=API_EN_ERREUR):
        resultat_net({"workflow_runs": [{"pas de conclusion": 1}]})


def feuille(tmp_path: Path, jalon_en_cours: str = "M2") -> Path:
    chemin = tmp_path / "feuille-de-route.md"
    chemin.write_text(
        f"# Feuille de route\n\nJalon en cours : {jalon_en_cours}\n\n| M2 | … |\n", encoding="utf-8"
    )
    return chemin


def test_jalon(tmp_path: Path) -> None:
    assert jalon(feuille(tmp_path, "M3")) == "M3"
    (tmp_path / "vide.md").write_text("rien\n", encoding="utf-8")
    assert jalon(tmp_path / "vide.md") is None
    (tmp_path / "sans.md").write_text("Jalon en cours :   \n", encoding="utf-8")
    assert jalon(tmp_path / "sans.md") is None


class Github:
    """Un faux GitHub : une réponse enregistrée par adresse ; note les adresses appelées."""

    def __init__(self, reponses: dict[str, Any]) -> None:
        self.reponses = reponses
        self.appels: list[str] = []

    def __call__(self, url: str) -> Any:
        self.appels.append(url)
        reponse = self.reponses[url]
        if isinstance(reponse, Exception):
            raise reponse
        return reponse


def reponses(**changes: Any) -> dict[str, Any]:
    base = {
        f"{RACINE}/actions/workflows/nuit.yml/runs?branch=main&status=completed&per_page=50": (
            executions("success")
        ),
        f"{RACINE}/actions/workflows/ci.yml/runs?branch=main&status=completed&per_page=50": (
            executions("cancelled", "failure")
        ),
        f"{RACINE}/pulls?state=open&per_page=50": [
            {"number": 70, "title": "<b>gras</b> & co", "created_at": "2026-11-29T10:00:00Z"}
        ],
        f"{RACINE}/pulls?state=closed&sort=updated&direction=desc&per_page=50": [
            {"number": 69, "title": "récente", "merged_at": "2026-11-30T22:00:00Z"},
            {"number": 68, "title": "fermée sans fusion", "merged_at": None},
            {"number": 50, "title": "ancienne", "merged_at": "2026-11-23T02:59:59Z"},
            {"number": 51, "title": "juste sept jours", "merged_at": "2026-11-24T03:00:00Z"},
        ],
    }
    base.update(changes)
    return base


def test_etat_lu_en_quatre_appels(tmp_path: Path) -> None:
    github = Github(reponses())
    resultat = etat("EZPK/4X", feuille(tmp_path), MAINTENANT, github)
    assert github.appels == list(reponses())
    assert resultat == GithubState(
        read_at="2026-12-01T03:00:00Z",
        error=None,
        workflows={
            "nuit.yml": WorkflowState(net_conclusion="success", net_run_at="2026-11-30T20:00:00Z"),
            "ci.yml": WorkflowState(net_conclusion="failure", net_run_at="2026-11-30T19:00:00Z"),
        },
        milestone="M2",
        open_pulls=(
            OpenPull(number=70, title="<b>gras</b> & co", created_at="2026-11-29T10:00:00Z"),
        ),
        merged=(
            MergedPull(number=69, title="récente", merged_at="2026-11-30T22:00:00Z"),
            MergedPull(number=51, title="juste sept jours", merged_at="2026-11-24T03:00:00Z"),
        ),
    )


@pytest.mark.parametrize(
    ("panne", "cause"),
    [
        (Illisible(RESEAU), RESEAU),
        (Illisible(API_EN_ERREUR), API_EN_ERREUR),
        (executions("cancelled"), SANS_RESULTAT_NET),
    ],
)
def test_etat_illisible_pour_chaque_cause(tmp_path: Path, panne: Any, cause: str) -> None:
    adresse = f"{RACINE}/actions/workflows/ci.yml/runs?branch=main&status=completed&per_page=50"
    resultat = etat("EZPK/4X", feuille(tmp_path), MAINTENANT, Github(reponses(**{adresse: panne})))
    assert resultat.error == cause
    assert resultat.workflows == {}
    assert resultat.milestone == "M2"


def test_etat_reponse_des_pull_requests_mal_formee(tmp_path: Path) -> None:
    adresse = f"{RACINE}/pulls?state=open&per_page=50"
    resultat = etat("EZPK/4X", feuille(tmp_path), MAINTENANT, Github(reponses(**{adresse: [{}]})))
    assert resultat.error == API_EN_ERREUR
    assert resultat.workflows == {}


class Reponse(io.BytesIO):
    def __enter__(self) -> Reponse:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


def test_lire_sans_identifiant(monkeypatch: pytest.MonkeyPatch) -> None:
    requetes: list[Any] = []

    def ouvrir(requete: Any, timeout: float) -> Reponse:
        requetes.append((requete, timeout))
        return Reponse(b'{"a": 1}')

    monkeypatch.setattr("urllib.request.urlopen", ouvrir)
    assert lire("https://api.github.com/x") == {"a": 1}
    ((requete, delai),) = requetes
    assert requete.full_url == "https://api.github.com/x"
    assert requete.get_header("Accept") == "application/vnd.github+json"
    assert requete.get_header("Authorization") is None
    assert delai == 30


@pytest.mark.parametrize(
    ("erreur", "cause"),
    [
        (urllib.error.HTTPError("u", 403, "limite", {}, None), API_EN_ERREUR),  # type: ignore[arg-type]
        (urllib.error.URLError("pas de réseau"), RESEAU),
        (TimeoutError(), RESEAU),
    ],
)
def test_lire_traduit_les_erreurs(
    monkeypatch: pytest.MonkeyPatch, erreur: Exception, cause: str
) -> None:
    def ouvrir(requete: Any, timeout: float) -> Reponse:
        raise erreur

    monkeypatch.setattr("urllib.request.urlopen", ouvrir)
    with pytest.raises(Illisible, match=cause):
        lire("https://api.github.com/x")


def test_lire_json_invalide(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("urllib.request.urlopen", lambda requete, timeout: Reponse(b"<html>"))
    with pytest.raises(Illisible, match=API_EN_ERREUR):
        lire("https://api.github.com/x")


def test_commande_ecrit_github_json(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    sortie = tmp_path / "github.json"
    code = principal(
        [
            "--depot",
            "EZPK/4X",
            "--feuille-de-route",
            str(feuille(tmp_path)),
            "--sortie",
            str(sortie),
        ],
        Github(reponses()),
    )
    assert code == 0
    assert capsys.readouterr().out == "données GitHub lues\n"
    lu = msgspec.json.decode(sortie.read_bytes(), type=GithubState)
    assert lu.workflows["ci.yml"].net_conclusion == "failure"
    adresse = f"{RACINE}/pulls?state=open&per_page=50"
    principal(
        [
            "--depot",
            "EZPK/4X",
            "--feuille-de-route",
            str(feuille(tmp_path)),
            "--sortie",
            str(sortie),
        ],
        Github(reponses(**{adresse: Illisible(RESEAU)})),
    )
    assert capsys.readouterr().out == f"{RESEAU}\n"
