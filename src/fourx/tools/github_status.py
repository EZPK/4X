"""Les données GitHub de la page d'accueil (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 8 et 13 ; plan détaillé, point 10).

Lit l'API GitHub sans aucun identifiant, en HTTPS, en quatre appels : les exécutions de
`nuit.yml` puis de `ci.yml` sur la branche `main`, les pull requests ouvertes, puis les pull
requests fermées. Des exécutions de `nuit.yml` viennent aussi les nuits (le jour local de la
lecture et les six jours précédents) ; des pull requests fermées, les fusions des sept jours
complets qui précèdent le jour local de la lecture et celles de ce jour (amendement 1, Technical
Plan, point 13). Le jalon en cours et les jalons sont lus localement dans la feuille de route.
Écrit `github.json` ; quand un appel échoue, `error` porte la cause.

    python -m fourx.tools.github_status --depot EZPK/4X --feuille-de-route <fichier> \\
        --sortie <github.json>
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from typing import Any

import msgspec
import msgspec.json

from fourx.tools.status import (
    GithubState,
    MergedPull,
    MilestoneState,
    NightState,
    OpenPull,
    WorkflowState,
    instant,
    local_day,
    local_time,
)

API = "https://api.github.com"
FICHIERS = ("nuit.yml", "ci.yml")
CONCLUSIONS_NETTES = ("success", "failure", "timed_out", "startup_failure")
PAR_PAGE = 50
JOURS_DE_FUSIONS = 7
JOURS_DE_NUITS = 7
ECHECS = ("failure", "timed_out", "startup_failure")
LIGNE_DE_JALON = re.compile(r"^\|\s*(M\d+)\s*\|(?:.*\|)?\s*([^|]*?)\s*\|\s*$")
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


def nuits(executions: Any, lue: datetime) -> tuple[NightState, ...]:
    """Le résultat des contrôles de nuit pour le jour local de `lue` et les six jours précédents,
    du plus ancien au plus récent. Une nuit est datée par le jour local de `created_at` ; son
    résultat est celui de sa dernière exécution qui a réussi ou échoué ; sans telle exécution,
    `pending` pour le jour de lecture, `none` sinon. Une exécution sans `created_at` rend la
    réponse illisible."""
    aujourd_hui = local_day(lue)
    jours = [aujourd_hui - timedelta(days=n) for n in range(JOURS_DE_NUITS - 1, -1, -1)]
    nettes: dict[date, tuple[datetime, str]] = {}
    terminees: set[date] = set()
    try:
        for execution in executions["workflow_runs"]:
            cree = instant(execution["created_at"])
            conclusion = execution["conclusion"]
            jour = local_day(cree)
            terminees.add(jour)
            if conclusion in CONCLUSIONS_NETTES and (jour not in nettes or cree > nettes[jour][0]):
                nettes[jour] = (cree, "failure" if conclusion in ECHECS else "success")
    except (KeyError, TypeError, ValueError) as erreur:
        raise Illisible(API_EN_ERREUR) from erreur

    def resultat(jour: date) -> str:
        if jour in nettes:
            return nettes[jour][1]
        return "pending" if jour == aujourd_hui and jour not in terminees else "none"

    return tuple(NightState(date=jour.isoformat(), result=resultat(jour)) for jour in jours)


def debut_des_fusions(lue: datetime) -> datetime:
    """Minuit, heure de Paris, du premier des sept jours complets qui précèdent le jour de `lue`."""
    premier = local_day(lue) - timedelta(days=JOURS_DE_FUSIONS)
    return datetime.combine(premier, time(), tzinfo=local_time(lue).tzinfo)


def fusions_de_la_fenetre(fermees: Any, lue: datetime) -> tuple[tuple[MergedPull, ...], bool]:
    """Les fusions des sept jours complets qui précèdent le jour de `lue` et de ce jour, et si la
    liste est tronquée : la réponse compte `PAR_PAGE` éléments et son plus ancien `updated_at`
    est dans la fenêtre."""
    premier = local_day(lue) - timedelta(days=JOURS_DE_FUSIONS)
    fusions = tuple(
        MergedPull(number=p["number"], title=p["title"], merged_at=p["merged_at"])
        for p in fermees
        if p["merged_at"] is not None and local_day(instant(p["merged_at"])) >= premier
    )
    tronquee = False
    if len(fermees) == PAR_PAGE:
        plus_ancienne = min(instant(p["updated_at"]) for p in fermees)
        tronquee = plus_ancienne >= debut_des_fusions(lue)
    return fusions, tronquee


def lire_feuille_de_route(fichier: Path) -> tuple[str | None, tuple[MilestoneState, ...]]:
    """Le jalon en cours et les jalons du tableau, en une lecture et sans exception ; `None` et
    `()` si la feuille de route est illisible (absente, illisible, ou sans ligne de jalon)."""
    try:
        lignes = fichier.read_text(encoding="utf-8").splitlines()
    except OSError, UnicodeDecodeError:
        return None, ()
    jalons = tuple(
        MilestoneState(id=trouve.group(1), status=trouve.group(2))
        for trouve in map(LIGNE_DE_JALON.match, lignes)
        if trouve is not None and trouve.group(2)
    )
    if not jalons:
        return None, ()
    en_cours = None
    for ligne in lignes:
        if ligne.startswith(PREFIXE_DU_JALON):
            en_cours = ligne.removeprefix(PREFIXE_DU_JALON).strip() or None
            break
    return en_cours, jalons


def jalon(feuille_de_route: Path) -> str | None:
    """Le jalon de la ligne « Jalon en cours : … » de la feuille de route."""
    for ligne in feuille_de_route.read_text(encoding="utf-8").splitlines():
        if ligne.startswith(PREFIXE_DU_JALON):
            return ligne.removeprefix(PREFIXE_DU_JALON).strip() or None
    return None


def etat(depot: str, feuille_de_route: Path, now: datetime, lecteur: Lecteur = lire) -> GithubState:
    """Les données GitHub, lues en quatre appels ; `error` porte la cause du premier échec, et
    les nuits sont alors vides. La feuille de route est lue même quand un appel échoue."""
    racine = f"{API}/repos/{depot}"
    workflows: dict[str, WorkflowState] = {}
    ouvertes: tuple[OpenPull, ...] = ()
    fusions: tuple[MergedPull, ...] = ()
    des_nuits: tuple[NightState, ...] = ()
    tronquee = False
    erreur: str | None = None
    try:
        for fichier in FICHIERS:
            executions = lecteur(
                f"{racine}/actions/workflows/{fichier}/runs"
                f"?branch=main&status=completed&per_page={PAR_PAGE}"
            )
            workflows[fichier] = resultat_net(executions)
            if fichier == FICHIERS[0]:
                des_nuits = nuits(executions, now)
        ouvertes = tuple(
            OpenPull(number=p["number"], title=p["title"], created_at=p["created_at"])
            for p in lecteur(f"{racine}/pulls?state=open&per_page={PAR_PAGE}")
        )
        fusions, tronquee = fusions_de_la_fenetre(
            lecteur(f"{racine}/pulls?state=closed&sort=updated&direction=desc&per_page={PAR_PAGE}"),
            now,
        )
    except Illisible as illisible:
        erreur = str(illisible)
    except KeyError, TypeError, ValueError:
        erreur = API_EN_ERREUR
    if erreur is not None:
        workflows = {}
        des_nuits = ()
    en_cours, jalons = lire_feuille_de_route(feuille_de_route)
    return GithubState(
        read_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        error=erreur,
        workflows=workflows,
        milestone=en_cours,
        open_pulls=ouvertes,
        merged=fusions,
        nights=des_nuits,
        milestones=jalons,
        merged_truncated=tronquee,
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
