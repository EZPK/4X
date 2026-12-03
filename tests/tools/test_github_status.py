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
    PAR_PAGE,
    RESEAU,
    SANS_RESULTAT_NET,
    Illisible,
    debut_des_fusions,
    etat,
    fusions_de_la_fenetre,
    jalon,
    lire,
    lire_feuille_de_route,
    nuits,
    principal,
    resultat_net,
)
from fourx.tools.status import (
    GithubState,
    MergedPull,
    MilestoneState,
    NightState,
    OpenPull,
    WorkflowState,
)

MAINTENANT = datetime(2026, 12, 1, 3, 0, tzinfo=UTC)
RACINE = "https://api.github.com/repos/EZPK/4X"


def executions(*conclusions: str) -> dict[str, Any]:
    """Des exécutions, de la plus récente à la plus ancienne, une heure d'écart chacune."""
    return {
        "workflow_runs": [
            {
                "conclusion": c,
                "created_at": f"2026-11-30T{19 - i:02d}:50:00Z",
                "updated_at": f"2026-11-30T{20 - i:02d}:00:00Z",
            }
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


def fermee(numero: int, titre: str, fusion: str | None) -> dict[str, Any]:
    """Une pull request fermée ; `updated_at` suit `merged_at`."""
    return {
        "number": numero,
        "title": titre,
        "merged_at": fusion,
        "updated_at": fusion or "2026-11-30T12:00:00Z",
    }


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
            fermee(69, "récente", "2026-11-30T22:00:00Z"),
            fermee(68, "fermée sans fusion", None),
            fermee(50, "ancienne", "2026-11-23T22:59:59Z"),
            fermee(51, "juste sept jours", "2026-11-23T23:00:00Z"),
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
            MergedPull(number=51, title="juste sept jours", merged_at="2026-11-23T23:00:00Z"),
        ),
        nights=(
            NightState(date="2026-11-25", result="none"),
            NightState(date="2026-11-26", result="none"),
            NightState(date="2026-11-27", result="none"),
            NightState(date="2026-11-28", result="none"),
            NightState(date="2026-11-29", result="none"),
            NightState(date="2026-11-30", result="success"),
            NightState(date="2026-12-01", result="pending"),
        ),
        milestones=(MilestoneState(id="M2", status="…"),),
        merged_truncated=False,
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


# --- Amendement 1 : nuits, jalons, fenêtre des fusions


def execution(conclusion: str, cree: str) -> dict[str, Any]:
    return {"conclusion": conclusion, "created_at": cree, "updated_at": cree}


def resultats(*runs: dict[str, Any], lue: datetime = MAINTENANT) -> dict[str, str]:
    return {n.date: n.result for n in nuits({"workflow_runs": list(runs)}, lue)}


@pytest.mark.usefixtures("fuseau_new_york")
def test_nuits_sous_un_autre_fuseau() -> None:
    lue = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
    trouve = resultats(
        execution("success", "2026-11-25T03:10:00Z"),
        execution("failure", "2026-11-26T03:10:00Z"),
        execution("timed_out", "2026-11-27T03:10:00Z"),
        execution("cancelled", "2026-11-28T03:10:00Z"),
        execution("success", "2026-11-30T03:10:00Z"),
        execution("failure", "2026-11-30T02:10:00Z"),
        execution("success", "2026-12-01T03:10:00Z"),
        lue=lue,
    )
    assert trouve == {
        "2026-11-25": "success",
        "2026-11-26": "failure",
        "2026-11-27": "failure",
        "2026-11-28": "none",
        "2026-11-29": "none",
        "2026-11-30": "success",
        "2026-12-01": "success",
    }


@pytest.mark.usefixtures("fuseau_new_york")
def test_nuits_un_jour_compte_au_jour_de_paris() -> None:
    """Créée le 30 novembre à 23 h 30 UTC, l'exécution est la nuit du 1er décembre à Paris."""
    trouve = resultats(execution("failure", "2026-11-30T23:30:00Z"))
    assert trouve["2026-12-01"] == "failure"
    assert trouve["2026-11-30"] == "none"


def test_nuit_echouee_puis_reussie_et_ordre_des_executions() -> None:
    assert (
        resultats(
            execution("success", "2026-11-30T05:00:00Z"),
            execution("failure", "2026-11-30T03:00:00Z"),
        )["2026-11-30"]
        == "success"
    )
    assert (
        resultats(
            execution("failure", "2026-11-30T03:00:00Z"),
            execution("success", "2026-11-30T05:00:00Z"),
        )["2026-11-30"]
        == "success"
    )
    assert (
        resultats(
            execution("success", "2026-11-30T03:00:00Z"),
            execution("startup_failure", "2026-11-30T05:00:00Z"),
        )["2026-11-30"]
        == "failure"
    )


def test_nuit_relancee_un_autre_jour_garde_sa_nuit_d_origine() -> None:
    relancee = {
        "conclusion": "success",
        "created_at": "2026-11-28T03:00:00Z",
        "run_started_at": "2026-11-30T09:00:00Z",
        "updated_at": "2026-11-30T09:10:00Z",
    }
    trouve = resultats(relancee)
    assert trouve["2026-11-28"] == "success"
    assert trouve["2026-11-30"] == "none"


def test_jour_de_lecture_avant_et_apres_son_execution() -> None:
    assert resultats()["2026-12-01"] == "pending"
    assert resultats(execution("cancelled", "2026-12-01T02:10:00Z"))["2026-12-01"] == "none"
    assert resultats(execution("success", "2026-12-01T02:10:00Z"))["2026-12-01"] == "success"
    assert list(resultats()) == [
        "2026-11-25",
        "2026-11-26",
        "2026-11-27",
        "2026-11-28",
        "2026-11-29",
        "2026-11-30",
        "2026-12-01",
    ]


def test_une_execution_sans_created_at_est_une_reponse_illisible() -> None:
    with pytest.raises(Illisible, match=API_EN_ERREUR):
        nuits({"workflow_runs": [{"conclusion": "cancelled", "updated_at": "x"}]}, MAINTENANT)
    with pytest.raises(Illisible, match=API_EN_ERREUR):
        nuits({"autre": []}, MAINTENANT)


def test_nuits_vides_si_l_etat_est_illisible(tmp_path: Path) -> None:
    adresse = f"{RACINE}/pulls?state=open&per_page=50"
    lu = etat("EZPK/4X", feuille(tmp_path), MAINTENANT, Github(reponses(**{adresse: RESEAU_COUPE})))
    assert lu.error == RESEAU and lu.nights == () and lu.workflows == {}
    assert lu.milestones == (MilestoneState(id="M2", status="…"),)


RESEAU_COUPE = Illisible(RESEAU)


def test_nuits_sans_created_at_dans_etat(tmp_path: Path) -> None:
    adresse = f"{RACINE}/actions/workflows/nuit.yml/runs?branch=main&status=completed&per_page=50"
    sans = {"workflow_runs": [{"conclusion": "success", "updated_at": "2026-11-30T03:00:00Z"}]}
    lu = etat("EZPK/4X", feuille(tmp_path), MAINTENANT, Github(reponses(**{adresse: sans})))
    assert lu.error == API_EN_ERREUR and lu.nights == ()


FEUILLE = """# Feuille de route

Jalon en cours : M2

| Jalon | Critère de sortie | Document de niveau 2 | Statut |
| :-- | :-- | :-- | :-- |
| M0 | critère | `docs/a.md` | livré |
| M1 | critère | `docs/b.md` |  livré  |
| M2 | critère | `docs/c.md` | approuvé |
| M3 | critère | `docs/d.md` |  |
| Autre | critère | x | y |
"""


def test_lire_feuille_de_route(tmp_path: Path) -> None:
    chemin = tmp_path / "feuille.md"
    chemin.write_text(FEUILLE, encoding="utf-8")
    assert lire_feuille_de_route(chemin) == (
        "M2",
        (
            MilestoneState(id="M0", status="livré"),
            MilestoneState(id="M1", status="livré"),
            MilestoneState(id="M2", status="approuvé"),
        ),
    )
    sans_ligne = tmp_path / "sans-ligne.md"
    sans_ligne.write_text(FEUILLE.replace("Jalon en cours : M2\n", ""), encoding="utf-8")
    assert lire_feuille_de_route(sans_ligne)[0] is None
    assert len(lire_feuille_de_route(sans_ligne)[1]) == 3


@pytest.mark.parametrize("contenu", [None, b"\xff\xfe", "Jalon en cours : M2\n\n| M2 |  |\n"])
def test_feuille_de_route_illisible(tmp_path: Path, contenu: str | bytes | None) -> None:
    chemin = tmp_path / "feuille.md"
    if isinstance(contenu, bytes):
        chemin.write_bytes(contenu)
    elif contenu is not None:
        chemin.write_text(contenu, encoding="utf-8")
    assert lire_feuille_de_route(chemin) == (None, ())


def test_feuille_de_route_absente_ne_rend_pas_l_etat_illisible(tmp_path: Path) -> None:
    lu = etat("EZPK/4X", tmp_path / "absente.md", MAINTENANT, Github(reponses()))
    assert lu.error is None
    assert lu.milestone is None and lu.milestones == ()


def pulls_fermees(*fusions: str, nombre: int = 0, plus_ancienne: str = "") -> list[Any]:
    liste = [fermee(100 + i, f"pr {i}", f) for i, f in enumerate(fusions)]
    while len(liste) < nombre:
        liste.append(fermee(200 + len(liste), "fermée", None) | {"updated_at": plus_ancienne})
    return liste


@pytest.mark.usefixtures("fuseau_new_york")
def test_fusions_sur_sept_jours_complets_et_le_jour_de_lecture() -> None:
    lue = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
    fusions, tronquee = fusions_de_la_fenetre(
        pulls_fermees(
            "2026-12-01T09:00:00Z",
            "2026-11-30T23:30:00Z",
            "2026-11-23T23:00:00Z",
            "2026-11-23T22:59:59Z",
        ),
        lue,
    )
    assert [p.merged_at for p in fusions] == [
        "2026-12-01T09:00:00Z",
        "2026-11-30T23:30:00Z",
        "2026-11-23T23:00:00Z",
    ]
    assert tronquee is False


def test_liste_tronquee() -> None:
    lue = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
    dans = pulls_fermees(nombre=PAR_PAGE, plus_ancienne="2026-11-23T23:00:00Z")
    assert fusions_de_la_fenetre(dans, lue)[1] is True
    avant = pulls_fermees(nombre=PAR_PAGE, plus_ancienne="2026-11-23T22:59:59Z")
    assert fusions_de_la_fenetre(avant, lue)[1] is False
    courte = pulls_fermees(nombre=PAR_PAGE - 1, plus_ancienne="2026-11-30T00:00:00Z")
    assert fusions_de_la_fenetre(courte, lue)[1] is False
    sans_date = [{"number": 1, "title": "t", "merged_at": None}] * (PAR_PAGE - 1)
    assert fusions_de_la_fenetre(sans_date, lue) == ((), False)


def test_liste_de_50_sans_updated_at_est_illisible(tmp_path: Path) -> None:
    adresse = f"{RACINE}/pulls?state=closed&sort=updated&direction=desc&per_page=50"
    sans = [{"number": 1, "title": "t", "merged_at": None}] * PAR_PAGE
    lu = etat("EZPK/4X", feuille(tmp_path), MAINTENANT, Github(reponses(**{adresse: sans})))
    assert lu.error == API_EN_ERREUR


def test_debut_des_fusions() -> None:
    assert debut_des_fusions(datetime(2026, 12, 1, 10, 0, tzinfo=UTC)) == datetime(
        2026, 11, 23, 23, 0, tzinfo=UTC
    )
    # Le 1er novembre, le premier des sept jours (25 octobre) est encore en heure d'été.
    assert debut_des_fusions(datetime(2026, 11, 1, 10, 0, tzinfo=UTC)) == datetime(
        2026, 10, 24, 22, 0, tzinfo=UTC
    )
