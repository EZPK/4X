"""L'enchaînement de la construction quotidienne (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 9 et 13 ; plan détaillé, point 11).

    python -m fourx.tools.construction --fourx <dossier> --parties <racine>

Lancée par `make accueil` dans le clone dédié. Dans le dossier de la construction (`--fourx`,
le dossier `observabilite/` du dépôt de travail), elle enchaîne quatre étapes :
1. `partie_generee` : `python -m fourx.tools.panel jouer <fourx>/parties-generees`, en
   sous-processus, avec `PYTHONHASHSEED` fixé à 0 ;
2. `conservation` : les 7 dernières parties générées sont gardées (`fourx.tools.retention`) ;
3. `github` : lit GitHub et écrit `github.json` ; l'étape est en échec quand `github.json` porte
   une cause dans `error` ;
4. `page` : écrit la page dans `<fourx>/accueil/`.

Le résultat de chaque étape est écrit dans `<fourx>/construction.json`, avec le commit du code
exécuté. Une étape en échec n'empêche pas les suivantes : sa cause est écrite, et la page
l'affiche. La page s'écrit donc toujours, et la commande sort avec le code 0 dès qu'elle est
écrite, pour que systemd ne relance pas une nouvelle partie générée. Elle ne sort en erreur
(code 1) que si la page n'a pas pu être écrite. Les parties jouées (`--parties`) sont lues sans
être modifiées.
"""

import argparse
import os
import subprocess
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path

import msgspec.json

from fourx.tools import github_status, homepage, retention
from fourx.tools.status import ETAPE_PARTIE_GENEREE, BuildState, BuildStep, GithubState

RACINE_DU_PROJET = homepage.RACINE_DU_PROJET
FEUILLE_DE_ROUTE = RACINE_DU_PROJET / "docs" / "feuille-de-route.md"
DEPOT = "EZPK/4X"
PARTIES_GENEREES = "parties-generees"
ACCUEIL = "accueil"
FICHIER_DE_CONSTRUCTION = "construction.json"
FICHIER_GITHUB = "github.json"
ETAPE_CONSERVATION, ETAPE_GITHUB, ETAPE_PAGE = "conservation", "github", "page"
DUREE_MAXIMALE_S = 3600
COMMIT_ILLISIBLE = "illisible"
FIN_DE_CAUSE = 2000

Etape = Callable[[], str | None]
"""Une étape rend `None` si elle a réussi, sa cause sinon, ou lève une exception."""


def maintenant() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def commit_du_code() -> str:
    """Le commit du code exécuté, lu dans le dépôt du projet ; `illisible` s'il ne peut pas
    l'être."""
    resultat = subprocess.run(
        ["git", "-C", str(RACINE_DU_PROJET), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return resultat.stdout.strip() if resultat.returncode == 0 else COMMIT_ILLISIBLE


def jouer_la_partie_generee(generees: Path) -> str | None:
    """Joue la partie générée en sous-processus, `PYTHONHASHSEED` fixé à 0."""
    try:
        resultat = subprocess.run(
            [sys.executable, "-m", "fourx.tools.panel", "jouer", str(generees)],
            env=os.environ | {"PYTHONHASHSEED": "0"},
            capture_output=True,
            text=True,
            check=False,
            timeout=DUREE_MAXIMALE_S,
        )
    except subprocess.TimeoutExpired:
        return f"partie générée interrompue après {DUREE_MAXIMALE_S} s"
    if resultat.returncode == 0:
        return None
    sortie = resultat.stderr.strip()[-FIN_DE_CAUSE:]
    return f"code {resultat.returncode}" + (f" : {sortie}" if sortie else "")


def appliquer_la_conservation(generees: Path) -> str | None:
    try:
        retention.conserver(generees, retention.GARDER)
    except retention.Refus as refus:
        return str(refus)
    return None


def lire_github(
    fichier: Path, feuille_de_route: Path, lecteur: github_status.Lecteur
) -> str | None:
    """Écrit `github.json` ; rend sa cause d'erreur, s'il en porte une. Si la lecture lève une
    exception, `github.json` est écrit quand même, avec cette exception pour cause, pour que la
    page affiche l'avancement du projet en rouge plutôt que de ne pas s'écrire."""
    try:
        donnees = github_status.etat(DEPOT, feuille_de_route, datetime.now(UTC), lecteur)
    except Exception as erreur:
        donnees = GithubState(
            read_at=maintenant(),
            error=f"lecture de GitHub en échec : {type(erreur).__name__} : {erreur}",
            workflows={},
            milestone=None,
            open_pulls=(),
            merged=(),
        )
    fichier.write_bytes(msgspec.json.format(msgspec.json.encode(donnees)) + b"\n")
    return donnees.error


def executer(nom: str, etape: Etape) -> BuildStep:
    """Exécute une étape et rend son résultat. Toute exception est attrapée et écrite comme
    cause : c'est ce qui garantit que la page s'écrit après l'échec d'une étape (Technical
    Plan, point 9) ; l'échec reste visible, dans `construction.json` et sur la page."""
    try:
        cause = etape()
    except Exception as erreur:
        cause = f"{type(erreur).__name__} : {erreur}"
    return BuildStep(name=nom, ok=cause is None, cause=cause, at=maintenant())


def ecrire_etat(fichier: Path, commit: str, etapes: Sequence[BuildStep]) -> None:
    etat = BuildState(commit=commit, steps=tuple(etapes))
    fichier.write_bytes(msgspec.json.format(msgspec.json.encode(etat)) + b"\n")


def construire(
    fourx: Path,
    parties: Path,
    jouer: Callable[[Path], str | None] = jouer_la_partie_generee,
    lecteur: github_status.Lecteur = github_status.lire,
    feuille_de_route: Path = FEUILLE_DE_ROUTE,
    ecrire_la_page: Callable[..., None] = homepage.construire,
    commit: Callable[[], str] = commit_du_code,
) -> int:
    """Enchaîne les quatre étapes ; rend le code de sortie : 0 si la page est écrite, 1 sinon.
    Les paramètres après `parties` ne servent qu'aux tests."""
    generees = fourx / PARTIES_GENEREES
    generees.mkdir(parents=True, exist_ok=True)
    fichier_github = fourx / FICHIER_GITHUB
    fichier_etat = fourx / FICHIER_DE_CONSTRUCTION
    version = commit()
    etapes = [
        executer(ETAPE_PARTIE_GENEREE, lambda: jouer(generees)),
        executer(ETAPE_CONSERVATION, lambda: appliquer_la_conservation(generees)),
        executer(ETAPE_GITHUB, lambda: lire_github(fichier_github, feuille_de_route, lecteur)),
    ]
    ecrire_etat(fichier_etat, version, etapes)

    def page() -> None:
        ecrire_la_page(
            fourx / ACCUEIL, generees, parties, fichier_github, fichier_etat, datetime.now(UTC)
        )

    etapes.append(executer(ETAPE_PAGE, page))
    ecrire_etat(fichier_etat, version, etapes)
    for etape in etapes:
        print(f"{etape.name} : {'réussie' if etape.ok else f'en échec : {etape.cause}'}")
    return 0 if etapes[-1].ok else 1


def principal(arguments: Sequence[str]) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m fourx.tools.construction")
    analyseur.add_argument("--fourx", type=Path, required=True)
    analyseur.add_argument("--parties", type=Path, required=True)
    options = analyseur.parse_args(arguments)
    return construire(options.fourx, options.parties)


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
