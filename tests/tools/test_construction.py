"""Tests de l'enchaînement de la construction quotidienne
(docs/designs/niveau-2-m2-observabilite.md, Technical Plan, points 9 et 13 ; plan détaillé,
point 11) : une étape en échec n'empêche ni les suivantes ni la page ; code de sortie ; contenu
de `construction.json`. Réponses GitHub enregistrées : aucun appel réseau."""

import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import msgspec.json
import pytest

from fourx.server.tunables_loader import load_tunables
from fourx.tools import construction
from fourx.tools.construction import (
    COMMIT_ILLISIBLE,
    DUREE_MAXIMALE_S,
    commit_du_code,
    construire,
    jouer_la_partie_generee,
    principal,
)
from fourx.tools.generated_game import play
from fourx.tools.github_status import RESEAU, Illisible
from fourx.tools.status import BuildState, read_build, read_github
from tests.tools.test_github_status import Github, feuille, reponses

COMMIT = "a" * 40
ETAPES = ["partie_generee", "conservation", "github", "page"]


class Page:
    """Une fausse écriture de la page : note ses arguments et le `construction.json` qu'elle
    trouve ; lève `panne` si elle est donnée."""

    def __init__(self, panne: Exception | None = None) -> None:
        self.panne = panne
        self.appels: list[tuple[Any, ...]] = []
        self.etat_lu: BuildState | None = None
        self.heure: datetime | None = None

    def __call__(
        self,
        sortie: Path,
        generees: Path,
        parties: Path,
        github: Path,
        etat: Path,
        now: datetime,
    ) -> None:
        self.appels.append((sortie, generees, parties, github, etat))
        self.heure = now
        self.etat_lu = read_build(etat)
        if self.panne is not None:
            raise self.panne
        sortie.mkdir(parents=True, exist_ok=True)
        (sortie / "index.html").write_text("page", encoding="utf-8")


def jouer_vide(generees: Path) -> str | None:
    """Une fausse partie générée : un dossier horodaté, vide."""
    (generees / f"20261201-030000-{len(list(generees.iterdir())):06d}").mkdir(parents=True)
    return None


def lancer(
    tmp_path: Path,
    jouer: Any = jouer_vide,
    lecteur: Any = None,
    page: Page | None = None,
) -> tuple[int, BuildState, Page]:
    page = page or Page()
    code = construire(
        tmp_path / "observabilite",
        tmp_path / "runs",
        jouer=jouer,
        lecteur=lecteur or Github(reponses()),
        feuille_de_route=feuille(tmp_path),
        ecrire_la_page=page,
        commit=lambda: COMMIT,
    )
    return code, read_build(tmp_path / "observabilite" / "construction.json"), page


def test_toutes_les_etapes_reussies(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, etat, page = lancer(tmp_path)
    fourx = tmp_path / "observabilite"
    assert code == 0
    assert etat.commit == COMMIT
    assert [e.name for e in etat.steps] == ETAPES
    assert all(e.ok and e.cause is None for e in etat.steps)
    assert all(datetime.strptime(e.at, "%Y-%m-%dT%H:%M:%SZ") for e in etat.steps)
    assert page.appels == [
        (
            fourx / "accueil",
            fourx / "parties-generees",
            tmp_path / "runs",
            fourx / "github.json",
            fourx / "construction.json",
        )
    ]
    assert page.etat_lu is not None
    assert [e.name for e in page.etat_lu.steps] == ETAPES[:3]
    assert page.heure is not None
    assert page.heure.utcoffset() == timedelta(0)
    github = read_github(fourx / "github.json")
    assert github.error is None
    assert github.milestone == "M2"
    assert len(github.open_pulls) == 1
    assert capsys.readouterr().out.splitlines() == [f"{n} : réussie" for n in ETAPES]


def test_construction_json_au_format_du_document(tmp_path: Path) -> None:
    lancer(tmp_path)
    contenu = msgspec.json.decode((tmp_path / "observabilite" / "construction.json").read_bytes())
    assert set(contenu) == {"commit", "steps"}
    assert [set(e) for e in contenu["steps"]] == [{"name", "ok", "cause", "at"}] * 4


def test_partie_generee_en_echec_n_empeche_ni_les_suivantes_ni_la_page(tmp_path: Path) -> None:
    code, etat, page = lancer(tmp_path, jouer=lambda generees: "code 1 : panne")
    assert code == 0
    assert [(e.name, e.ok, e.cause) for e in etat.steps] == [
        ("partie_generee", False, "code 1 : panne"),
        ("conservation", True, None),
        ("github", True, None),
        ("page", True, None),
    ]
    assert page.etat_lu is not None
    assert page.etat_lu.steps[0].cause == "code 1 : panne"


def test_une_exception_devient_la_cause_de_l_etape(tmp_path: Path) -> None:
    def jouer(generees: Path) -> str | None:
        raise OSError("disque plein")

    code, etat, _ = lancer(tmp_path, jouer=jouer)
    assert code == 0
    assert etat.steps[0].cause == "OSError : disque plein"
    assert [e.ok for e in etat.steps[1:]] == [True, True, True]


def test_conservation_garde_les_sept_dernieres(tmp_path: Path) -> None:
    generees = tmp_path / "observabilite" / "parties-generees"
    for i in range(9):
        (generees / f"20261120-030000-{i:06d}").mkdir(parents=True)
    code, etat, _ = lancer(tmp_path)
    assert code == 0
    assert etat.steps[1].ok
    restantes = sorted(p.name for p in generees.iterdir())
    assert len(restantes) == 7
    assert restantes[-1] == "20261201-030000-000009"


def test_conservation_en_echec_n_empeche_pas_la_page(tmp_path: Path) -> None:
    generees = tmp_path / "observabilite" / "parties-generees"
    exterieur = tmp_path / "runs" / "partie_jouee"
    exterieur.mkdir(parents=True)
    generees.mkdir(parents=True)
    (generees / "20261101-030000-000000").symlink_to(exterieur, target_is_directory=True)
    for i in range(1, 9):
        (generees / f"20261120-030000-{i:06d}").mkdir()
    code, etat, _ = lancer(tmp_path)
    assert code == 0
    assert not etat.steps[1].ok
    assert etat.steps[1].cause is not None
    assert "lien symbolique" in etat.steps[1].cause
    assert exterieur.is_dir()
    assert etat.steps[2].ok and etat.steps[3].ok


def test_github_illisible(tmp_path: Path) -> None:
    panne = Illisible(RESEAU)
    url = next(iter(reponses()))
    code, etat, _ = lancer(tmp_path, lecteur=Github(reponses(**{url: panne})))
    assert code == 0
    assert (etat.steps[2].ok, etat.steps[2].cause) == (False, RESEAU)
    assert read_github(tmp_path / "observabilite" / "github.json").error == RESEAU
    assert etat.steps[3].ok


def test_github_exception_inattendue_ecrit_quand_meme_github_json(tmp_path: Path) -> None:
    def lecteur(url: str) -> Any:
        raise RuntimeError("inattendue")

    code, etat, page = lancer(tmp_path, lecteur=lecteur)
    cause = "lecture de GitHub en échec : RuntimeError : inattendue"
    assert code == 0
    assert (etat.steps[2].ok, etat.steps[2].cause) == (False, cause)
    github = read_github(tmp_path / "observabilite" / "github.json")
    assert github.error == cause
    assert github.workflows == {}
    assert page.appels


def test_page_en_echec_sort_en_erreur(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, etat, _ = lancer(tmp_path, page=Page(RuntimeError("export en échec")))
    assert code == 1
    assert (etat.steps[3].name, etat.steps[3].ok) == ("page", False)
    assert etat.steps[3].cause == "RuntimeError : export en échec"
    assert "page : en échec : RuntimeError : export en échec" in capsys.readouterr().out


def test_jouer_la_partie_generee_avec_pythonhashseed_0(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    appels: list[tuple[list[str], dict[str, Any]]] = []

    def run(commande: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        appels.append((commande, options))
        return subprocess.CompletedProcess(commande, 0, "dossier\n", "")

    monkeypatch.setenv("PYTHONHASHSEED", "123")
    monkeypatch.setattr(subprocess, "run", run)
    generees = tmp_path / "parties-generees"
    assert jouer_la_partie_generee(generees) is None
    [(commande, options)] = appels
    assert commande[1:] == ["-m", "fourx.tools.panel", "jouer", str(generees)]
    assert options["env"]["PYTHONHASHSEED"] == "0"
    assert options["timeout"] == DUREE_MAXIMALE_S
    assert (options["capture_output"], options["text"], options["check"]) == (True, True, False)


def test_jouer_la_partie_generee_en_echec(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def run(commande: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(commande, 3, "", "ligne 1\nerreur finale\n")

    monkeypatch.setattr(subprocess, "run", run)
    assert jouer_la_partie_generee(tmp_path) == "code 3 : ligne 1\nerreur finale"


def test_jouer_la_partie_generee_en_echec_sans_sortie(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def run(commande: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(commande, 1, "", "\n")

    monkeypatch.setattr(subprocess, "run", run)
    assert jouer_la_partie_generee(tmp_path) == "code 1"


def test_jouer_la_partie_generee_trop_longue(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def run(commande: list[str], **options: Any) -> subprocess.CompletedProcess[str]:
        raise subprocess.TimeoutExpired(commande, DUREE_MAXIMALE_S)

    monkeypatch.setattr(subprocess, "run", run)
    assert jouer_la_partie_generee(tmp_path) == "partie générée interrompue après 3600 s"


def test_commit_du_code() -> None:
    commit = commit_du_code()
    assert len(commit) == 40
    assert set(commit) <= set("0123456789abcdef")


def test_commit_illisible(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(construction, "RACINE_DU_PROJET", tmp_path)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    assert commit_du_code() == COMMIT_ILLISIBLE


def test_commande(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    recus: list[tuple[Path, Path]] = []

    def faux(fourx: Path, parties: Path) -> int:
        recus.append((fourx, parties))
        return 1

    monkeypatch.setattr(construction, "construire", faux)
    assert principal(["--fourx", str(tmp_path / "o"), "--parties", str(tmp_path / "r")]) == 1
    assert recus == [(tmp_path / "o", tmp_path / "r")]


@pytest.mark.lent
def test_construction_avec_la_vraie_page(tmp_path: Path) -> None:
    """La vraie page, notebooks exportés compris, sur une partie générée courte."""

    def jouer(generees: Path) -> str | None:
        play(generees, load_tunables(), ticks=30)
        return None

    code = construire(
        tmp_path / "observabilite",
        tmp_path / "runs",
        jouer=jouer,
        lecteur=Github(reponses()),
        feuille_de_route=feuille(tmp_path),
        commit=lambda: COMMIT,
    )
    accueil = tmp_path / "observabilite" / "accueil"
    assert code == 0
    for nom in ("index.html", "economie.html", "parties.html", "avancement.html"):
        assert (accueil / nom).is_file()
    assert 'data-domaine="economie"' in (accueil / "index.html").read_text(encoding="utf-8")


def test_feuille_de_route_du_clone() -> None:
    """Le jalon est lu dans la feuille de route du code exécuté, celle du clone."""
    racine = construction.RACINE_DU_PROJET
    assert construction.FEUILLE_DE_ROUTE == racine / "docs" / "feuille-de-route.md"
