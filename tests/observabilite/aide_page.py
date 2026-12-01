"""Aide aux tests de l'observabilité : une partie générée faite d'événements construits à la
main, à la `rules_version` du code, et la lecture des valeurs d'un notebook exporté."""

import html
import re
from datetime import UTC, datetime
from pathlib import Path

import msgspec

from fourx.schema.events import Event
from fourx.schema.ledger import Reason
from fourx.server.events_writer import ecrire_segments
from fourx.tools.segments import code_rules_version
from fourx.tools.status import BuildState, BuildStep, GithubState, WorkflowState
from tests.tools.test_metrics import Fabrique

NOM = "20261201-000000-000000"
LUE = "2026-12-01T03:00:00Z"


def evenements_a_la_main() -> list[Event]:
    """Deux fenêtres : deux portefeuilles, des ventes des deux minerais, une destruction de trop."""
    f = Fabrique()
    f.vente(6, 3, minerai=2, quantite=100, prix=15)
    f.vente(7, 4, minerai=1, quantite=10, prix=10)
    f.ecriture(8, 3, 2, 5, Reason.SALE_TAX)
    f.vente(10_006, 3, minerai=2, quantite=20, prix=12)
    code = code_rules_version()
    return [msgspec.structs.replace(e, rules_version=code) for e in f.evenements]


def partie_a_la_main(racine: Path) -> Path:
    """Un dossier de partie réduit à ses segments, écrits à partir des événements à la main."""
    dossier = racine / NOM
    ecrire_segments(dossier / "events", evenements_a_la_main())
    return dossier


def github_de_test() -> GithubState:
    return GithubState(
        read_at=LUE,
        error=None,
        workflows={
            "ci.yml": WorkflowState(net_conclusion="success", net_run_at="2026-12-01T02:00:00Z"),
            "nuit.yml": WorkflowState(net_conclusion="success", net_run_at="2026-11-30T03:00:00Z"),
        },
        milestone="M2",
        open_pulls=(),
        merged=(),
    )


def construction_de_test() -> BuildState:
    return BuildState(
        commit="0" * 40,
        steps=tuple(
            BuildStep(name=n, ok=True, cause=None, at=LUE)
            for n in ("partie_generee", "conservation", "github", "page")
        ),
    )


def maintenant() -> datetime:
    return datetime.fromisoformat(LUE).astimezone(UTC)


def cles_du_notebook(exporte: str) -> dict[str, str]:
    """Les valeurs des éléments `data-cle` d'un notebook exporté par marimo, qui encode le HTML
    des sorties en chaîne JSON (`<` en `\\u003C`, `&` en `\\u0026`, `"` en `\\"`)."""
    texte = (
        exporte.replace("\\u003C", "<")
        .replace("\\u003E", ">")
        .replace("\\u0026", "&")
        .replace('\\"', '"')
    )
    return {
        m.group(1): html.unescape(m.group(2))
        for m in re.finditer(r'<span data-cle="([^"]+)">([^<]*)</span>', texte)
    }
