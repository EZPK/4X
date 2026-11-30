"""Les statuts des domaines de la page d'accueil (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 5, 8 et 13 ; plan détaillé, point 8).

« Économie et jeu », sur la dernière partie générée, dans cet ordre :
- rouge si la construction a échoué en jouant la partie générée, si la partie générée est
  incomplète (métriques illisibles), si les invariants n'ont pas pu être vérifiés
  (`invariants.jsonl` absent), ou si un invariant est violé ;
- orange si une métrique mesurable sort de sa fourchette sur une fenêtre ;
- vert sinon.
« Avancement du projet » (`GithubState`, `progress_status`) vient au plan détaillé, point 10.
"""

from typing import Literal

import msgspec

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
VENTE = MOTIFS.index(Reason.ORE_SALE)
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


def hors_fourchette(metrics: Metrics, ranges: Ranges) -> str | None:
    """La première métrique mesurable hors de sa fourchette, par fenêtre puis dans l'ordre de
    `LIBELLES`, décrite en français ; `None` si toutes y sont."""
    for fenetre in metrics.windows:
        for nom, valeur in valeurs(fenetre).items():
            minimum, maximum = getattr(ranges, nom)
            if valeur is not None and not minimum <= valeur <= maximum:
                return (
                    f"{LIBELLES[nom]} hors de sa fourchette sur la fenêtre "
                    f"{fenetre.first_tick}-{fenetre.first_tick + FENETRE - 1} : "
                    f"{valeur} hors de [{minimum}, {maximum}]"
                )
    return None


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
