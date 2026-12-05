"""Les statuts des domaines de la page d'accueil (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 5, 8 et 13 ; plan détaillé, point 8).

« Économie et jeu », sur la dernière partie générée, dans cet ordre :
- rouge si la construction a échoué en jouant la partie générée, si la partie générée est
  incomplète (métriques illisibles), si les invariants n'ont pas pu être vérifiés
  (`invariants.jsonl` absent), ou si un invariant est violé ;
- orange si une métrique mesurable sort de sa fourchette sur une fenêtre ;
- vert sinon.
« Avancement du projet », sur les données GitHub lues par la construction (`github.json`) :
- rouge si l'état des contrôles après fusion est illisible, ou si le résultat net de `ci.yml` ou
  de `nuit.yml` est un échec (`failure`, `timed_out`, `startup_failure`) ;
- orange si la fraîcheur des contrôles de nuit (l'âge du résultat net de `nuit.yml`) sort de sa
  fourchette ;
- vert sinon.
"""

from datetime import date, datetime
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo

import msgspec
import msgspec.json

from fourx.core.tunables import Tunables
from fourx.core.world import generate, npc_count
from fourx.schema.ledger import Reason
from fourx.server.tunables_loader import load_tunables
from fourx.tools.economy import MOTIFS
from fourx.tools.invariants import Violation
from fourx.tools.metrics import Metrics, WindowMetrics
from fourx.tools.ranges import FENETRE, Ranges, metric_ranges

Level = Literal["green", "orange", "red"]
GRAINE_DE_LA_PARTIE_GENEREE = 1
ETAPE_PARTIE_GENEREE = "partie_generee"
VENTE = MOTIFS.index(Reason.ITEM_SALE)
FUSEAU = ZoneInfo("Europe/Paris")
LIBELLES = {
    "money_supply_growth": "croissance de la masse monétaire",
    "issued_by_reason": "émission de la vente de minerai",
    "destruction_tax_gap": "écart entre la destruction et les taxes",
    "price_index": "indice de prix",
    "velocity": "vitesse de circulation",
    "idle_share": "part de l'argent inactif",
    "inequality": "inégalité des portefeuilles",
}


class Status(msgspec.Struct, frozen=True):
    level: Level
    cause: str


class BuildStep(msgspec.Struct, frozen=True):
    name: str
    ok: bool
    cause: str | None
    at: str


class WorkflowState(msgspec.Struct, frozen=True):
    """Le résultat net d'un fichier de CI : la conclusion et l'heure de son exécution."""

    net_conclusion: str
    net_run_at: str


class OpenPull(msgspec.Struct, frozen=True):
    number: int
    title: str
    created_at: str


class MergedPull(msgspec.Struct, frozen=True):
    number: int
    title: str
    merged_at: str


class NightState(msgspec.Struct, frozen=True):
    """Le résultat des contrôles de nuit d'un jour local : `success`, `failure`, `pending` ou
    `none` (Technical Plan, point 13)."""

    date: str
    result: str


class MilestoneState(msgspec.Struct, frozen=True):
    """Une ligne du tableau de la feuille de route : le jalon, et sa dernière cellule telle
    quelle."""

    id: str
    status: str


class GithubState(msgspec.Struct, frozen=True):
    """Le contenu de `github.json` (Technical Plan, point 13) ; `error` porte la cause quand
    l'état des contrôles après fusion ne peut pas être lu. Les trois derniers champs viennent de
    l'amendement 1 ; leurs valeurs par défaut gardent lisible un `github.json` plus ancien."""

    read_at: str
    error: str | None
    workflows: dict[str, WorkflowState]
    milestone: str | None
    open_pulls: tuple[OpenPull, ...]
    merged: tuple[MergedPull, ...]
    nights: tuple[NightState, ...] = ()
    milestones: tuple[MilestoneState, ...] = ()
    merged_truncated: bool = False


class BuildState(msgspec.Struct, frozen=True):
    """Le contenu de `construction.json` (Technical Plan, point 13)."""

    commit: str
    steps: tuple[BuildStep, ...]


def generated_game_ranges(tunables: Tunables | None = None) -> Ranges:
    """Les fourchettes de la partie générée : sur le monde de la graine 1 et ses PNJ, sans lire
    le dossier de la partie (Technical Plan, point 8) ; réglages de `tunables.toml` par défaut."""
    reglages = load_tunables() if tunables is None else tunables
    initial = generate(GRAINE_DE_LA_PARTIE_GENEREE, reglages)
    return metric_ranges(initial, npc_count(GRAINE_DE_LA_PARTIE_GENEREE, reglages), reglages)


def valeurs(fenetre: WindowMetrics) -> dict[str, int | None]:
    """Les valeurs de la fenêtre qui ont une fourchette, nommées comme les champs de `Ranges`."""
    return {
        "money_supply_growth": fenetre.money_supply_growth,
        "issued_by_reason": fenetre.issued_by_reason[VENTE],
        "destruction_tax_gap": fenetre.destruction_tax_gap,
        "price_index": fenetre.price_index,
        "velocity": fenetre.velocity,
        "idle_share": fenetre.idle_share,
        "inequality": fenetre.inequality,
    }


class OutOfRange(msgspec.Struct, frozen=True):
    """Une fenêtre où une métrique mesurable sort de sa fourchette."""

    first_tick: int
    last_tick: int
    value: int
    minimum: int
    maximum: int


def windows_out_of_range(metrics: Metrics, ranges: Ranges) -> dict[str, tuple[OutOfRange, ...]]:
    """Pour chaque métrique de `valeurs()`, les fenêtres où elle sort de sa fourchette, dans leur
    ordre (tuple vide si aucune) ; une fenêtre non mesurable n'en sort jamais."""
    hors: dict[str, list[OutOfRange]] = {nom: [] for nom in LIBELLES}
    for fenetre in metrics.windows:
        for nom, valeur in valeurs(fenetre).items():
            minimum, maximum = getattr(ranges, nom)
            if valeur is not None and not minimum <= valeur <= maximum:
                hors[nom].append(
                    OutOfRange(
                        first_tick=fenetre.first_tick,
                        last_tick=fenetre.first_tick + FENETRE - 1,
                        value=valeur,
                        minimum=minimum,
                        maximum=maximum,
                    )
                )
    return {nom: tuple(liste) for nom, liste in hors.items()}


def hors_fourchette(metrics: Metrics, ranges: Ranges) -> str | None:
    """La première métrique mesurable hors de sa fourchette, par fenêtre puis dans l'ordre de
    `LIBELLES`, décrite en français ; `None` si toutes y sont."""
    par_metrique = windows_out_of_range(metrics, ranges)
    premieres = [
        (liste[0].first_tick, rang, nom)
        for rang, (nom, liste) in enumerate(par_metrique.items())
        if liste
    ]
    if not premieres:
        return None
    _, _, nom = min(premieres)
    hors = par_metrique[nom][0]
    return (
        f"{LIBELLES[nom]} hors de sa fourchette sur la fenêtre "
        f"{hors.first_tick}-{hors.last_tick} : "
        f"{hors.value} hors de [{hors.minimum}, {hors.maximum}]"
    )


def economy_status(
    metrics: Metrics | None,
    violations: tuple[Violation, ...] | None,
    build: BuildState,
    ranges: Ranges,
) -> Status:
    """Le statut d'« économie et jeu » ; `None` veut dire « non vérifiable »."""
    for etape in build.steps:
        if etape.name == ETAPE_PARTIE_GENEREE and not etape.ok:
            cause = f" : {etape.cause}" if etape.cause else ""
            return Status(level="red", cause=f"construction en échec{cause}")
    if metrics is None:
        return Status(level="red", cause="partie générée incomplète")
    if violations is None:
        return Status(level="red", cause="invariants non vérifiables : invariants.jsonl absent")
    if violations:
        premiere = violations[0]
        autres = f" ({len(violations)} violations)" if len(violations) > 1 else ""
        return Status(
            level="red",
            cause=f"invariant {premiere.invariant} violé au tick {premiere.tick} : "
            f"{premiere.detail}{autres}",
        )
    ecart = hors_fourchette(metrics, ranges)
    if ecart is not None:
        return Status(level="orange", cause=ecart)
    return Status(
        level="green", cause="aucun invariant violé, toutes les métriques dans leurs fourchettes"
    )


FICHIERS_DE_CI = ("ci.yml", "nuit.yml")
FICHIER_DE_NUIT = "nuit.yml"
ECHECS = ("failure", "timed_out", "startup_failure")


def instant(texte: str) -> datetime:
    """Une heure ISO 8601 de GitHub (`2026-12-01T03:00:00Z`)."""
    return datetime.fromisoformat(texte)


def local_time(moment: datetime) -> datetime:
    """Le moment à l'heure de Paris, quel que soit le fuseau du système ; seule fonction qui
    nomme ce fuseau (Technical Plan, point 8 bis, « Dates »)."""
    return moment.astimezone(FUSEAU)


def local_day(moment: datetime) -> date:
    """Le jour local du moment : seule source du jour local pour la page et ses données."""
    return local_time(moment).date()


def freshness(github: GithubState, now: datetime) -> int | None:
    """L'âge, en secondes, du résultat net de `nuit.yml` ; `None` s'il n'y en a pas."""
    nuit = github.workflows.get(FICHIER_DE_NUIT)
    if github.error is not None or nuit is None:
        return None
    return int((now - instant(nuit.net_run_at)).total_seconds())


def progress_status(github: GithubState, now: datetime, ranges: Ranges) -> Status:
    """Le statut d'« avancement du projet »."""
    if github.error is not None:
        return Status(
            level="red", cause=f"état des contrôles après fusion illisible : {github.error}"
        )
    for fichier in FICHIERS_DE_CI:
        etat = github.workflows.get(fichier)
        if etat is None:
            return Status(
                level="red",
                cause=f"état des contrôles après fusion illisible : aucun résultat net pour "
                f"{fichier}",
            )
        if etat.net_conclusion in ECHECS:
            return Status(
                level="red",
                cause=f"contrôle après fusion en échec : {fichier} ({etat.net_conclusion})",
            )
    age = freshness(github, now)
    minimum, maximum = ranges.freshness
    if age is not None and not minimum <= age <= maximum:
        return Status(
            level="orange",
            cause=f"contrôles de nuit vieux de {age // 3600} h, au-delà de {maximum // 3600} h",
        )
    return Status(level="green", cause="contrôles après fusion réussis, contrôles de nuit frais")


def read_github(chemin: Path) -> GithubState:
    """Les données GitHub écrites dans `github.json`."""
    return msgspec.json.decode(chemin.read_bytes(), type=GithubState)


def read_build(chemin: Path) -> BuildState:
    """L'état de la construction écrit dans `construction.json`."""
    return msgspec.json.decode(chemin.read_bytes(), type=BuildState)
