"""Les données GitHub de la page d'accueil (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 8 et 13 ; plan détaillé, point 10).

Lit l'API GitHub sans aucun identifiant, en HTTPS, en quatre appels : les exécutions de
`nuit.yml` puis de `ci.yml` sur la branche `main`, les pull requests ouvertes, puis les pull
requests fermées (pour les fusions des sept derniers jours). Le jalon en cours est lu localement
dans la feuille de route. Écrit `github.json` ; quand un appel échoue, `error` porte la cause.

    python -m fourx.tools.github_status --depot EZPK/4X --feuille-de-route <fichier> \\
        --sortie <github.json>
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import msgspec
import msgspec.json

from fourx.tools.status import GithubState, MergedPull, OpenPull, WorkflowState, instant

API = "https://api.github.com"
FICHIERS = ("nuit.yml", "ci.yml")
CONCLUSIONS_NETTES = ("success", "failure", "timed_out", "startup_failure")
PAR_PAGE = 50
JOURS_DE_FUSIONS = 7
PREFIXE_DU_JALON = "Jalon en cours :"
RESEAU = "réseau injoignable"
API_EN_ERREUR = "API GitHub en erreur"
SANS_RESULTAT_NET = "aucun résultat net dans les 50 dernières exécutions"

Lecteur = Callable[[str], Any]


class Illisible(Exception):
    """L'état des contrôles après fusion ne peut pas être lu ; le message est la cause."""


def lire(url: str) -> Any:
    """Un appel anonyme à l'API GitHub ; le JSON de la réponse."""
    requete = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(requete, timeout=30) as reponse:  # noqa: S310 (API fixe)
            return json.loads(reponse.read())
    except urllib.error.HTTPError as erreur:
        raise Illisible(API_EN_ERREUR) from erreur
    except (urllib.error.URLError, TimeoutError, OSError) as erreur:
        raise Illisible(RESEAU) from erreur
    except ValueError as erreur:
        raise Illisible(API_EN_ERREUR) from erreur


def resultat_net(executions: Any) -> WorkflowState:
    """La première exécution, de la plus récente à la plus ancienne, qui a réussi ou échoué ;
    une exécution annulée, sautée ou neutre ne masque pas le résultat net."""
    try:
        liste = executions["workflow_runs"]
        for execution in liste:
            if execution["conclusion"] in CONCLUSIONS_NETTES:
                return WorkflowState(
                    net_conclusion=execution["conclusion"], net_run_at=execution["updated_at"]
                )
    except (KeyError, TypeError) as erreur:
        raise Illisible(API_EN_ERREUR) from erreur
    raise Illisible(SANS_RESULTAT_NET)


def jalon(feuille_de_route: Path) -> str | None:
    """Le jalon de la ligne « Jalon en cours : … » de la feuille de route."""
    for ligne in feuille_de_route.read_text(encoding="utf-8").splitlines():
        if ligne.startswith(PREFIXE_DU_JALON):
            return ligne.removeprefix(PREFIXE_DU_JALON).strip() or None
    return None


def etat(depot: str, feuille_de_route: Path, now: datetime, lecteur: Lecteur = lire) -> GithubState:
    """Les données GitHub, lues en quatre appels ; `error` porte la cause du premier échec."""
    racine = f"{API}/repos/{depot}"
    workflows: dict[str, WorkflowState] = {}
    ouvertes: tuple[OpenPull, ...] = ()
    fusions: tuple[MergedPull, ...] = ()
    erreur: str | None = None
    try:
        for fichier in FICHIERS:
            workflows[fichier] = resultat_net(
                lecteur(
                    f"{racine}/actions/workflows/{fichier}/runs"
                    f"?branch=main&status=completed&per_page={PAR_PAGE}"
                )
            )
        ouvertes = tuple(
            OpenPull(number=p["number"], title=p["title"], created_at=p["created_at"])
            for p in lecteur(f"{racine}/pulls?state=open&per_page={PAR_PAGE}")
        )
        depuis = now - timedelta(days=JOURS_DE_FUSIONS)
        fusions = tuple(
            MergedPull(number=p["number"], title=p["title"], merged_at=p["merged_at"])
            for p in lecteur(
                f"{racine}/pulls?state=closed&sort=updated&direction=desc&per_page={PAR_PAGE}"
            )
            if p["merged_at"] is not None and instant(p["merged_at"]) >= depuis
        )
    except Illisible as illisible:
        erreur = str(illisible)
        workflows = {}
    except KeyError, TypeError, ValueError:
        erreur = API_EN_ERREUR
        workflows = {}
    return GithubState(
        read_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        error=erreur,
        workflows=workflows,
        milestone=jalon(feuille_de_route),
        open_pulls=ouvertes,
        merged=fusions,
    )


def principal(arguments: Sequence[str], lecteur: Lecteur = lire) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m fourx.tools.github_status")
    analyseur.add_argument("--depot", required=True)
    analyseur.add_argument("--feuille-de-route", type=Path, required=True)
    analyseur.add_argument("--sortie", type=Path, required=True)
    options = analyseur.parse_args(arguments)
    donnees = etat(options.depot, options.feuille_de_route, datetime.now(UTC), lecteur)
    options.sortie.write_bytes(msgspec.json.format(msgspec.json.encode(donnees)) + b"\n")
    print(donnees.error or "données GitHub lues")
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
