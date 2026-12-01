"""La page d'accueil de l'observabilité (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 8, 11 et 13 ; plan détaillé, point 10 ; CUJ 5).

    python -m fourx.tools.homepage --sortie <dossier> --parties-generees <racine> \\
        --parties <racine> --github <fichier> --construction <fichier>

Écrit `index.html` et les trois notebooks exportés (`economie.html`, `parties.html`,
`avancement.html`) dans le dossier de sortie. La dernière partie générée est le dossier le plus
récent de sa racine.

Conventions de `index.html` (que lisent aussi les scénarios de M2) : l'élément de chaque domaine
porte `data-domaine` (`economie`, `avancement`) et `data-statut` (`green`, `orange`, `red`) ; la
cause est le texte d'un élément `data-cause` à l'intérieur ; chaque métrique est affichée par un
élément `data-cle`, de clé `<section>/<partie>/<métrique>` et de texte sa valeur, un entier sans
séparateur de milliers, ou « non mesurable ». Toute chaîne insérée passe par `html.escape`.
"""

import argparse
import html
import subprocess
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from fourx.server.tunables_loader import load_tunables
from fourx.tools.invariants import read_violations
from fourx.tools.metrics import WindowMetrics, run_metrics
from fourx.tools.segments import RunState, run_info, run_state
from fourx.tools.status import (
    BuildState,
    GithubState,
    Status,
    economy_status,
    freshness,
    generated_game_ranges,
    instant,
    progress_status,
    read_build,
    read_github,
)

RACINE_DU_PROJET = Path(__file__).resolve().parents[3]
NOTEBOOKS = RACINE_DU_PROJET / "notebooks"
ECONOMIE, PARTIES, AVANCEMENT = "economie", "parties", "avancement"
PARTIE_GITHUB = "github"
BUDGET_OCTETS = 52_000_000
SEUIL_DU_BANDEAU_H = 48
RELANCE = "systemctl --user start fourx-accueil.service"
NON_MESURABLE = "non mesurable"
LIBELLES = {
    "money_supply": "masse monétaire",
    "issued": "émission",
    "destroyed": "destruction",
    "destruction_tax_gap": "écart entre la destruction et les taxes",
    "price_index": "indice de prix (‰)",
    "velocity": "vitesse de circulation (‰)",
    "idle_share": "part de l'argent inactif (‰)",
    "inequality": "inégalité des portefeuilles (‰)",
    "freshness": "fraîcheur des contrôles de nuit (s)",
}
ETATS = {
    RunState.COMPLETE: "complète",
    RunState.IN_PROGRESS: "en cours",
    RunState.NO_SEGMENTS: "sans segments : à régénérer",
    RunState.UNREADABLE: "segments illisibles : à régénérer",
    RunState.OTHER_RULES: "régénération impossible : rules_version différente",
}
A_REGENERER = (RunState.NO_SEGMENTS, RunState.UNREADABLE)

Valeurs = dict[str, int | None]


def e(texte: object) -> str:
    """Échappe une valeur pour l'insérer dans la page."""
    return html.escape(str(texte))


# --- Valeurs (les mêmes fonctions pour la page et les notebooks)


def metric_values(whole: WindowMetrics) -> Valeurs:
    """Les métriques d'une partie entière affichées par la page ; émission et destruction sont
    les totaux de tous les motifs."""
    return {
        "money_supply": whole.money_supply,
        "issued": sum(whole.issued_by_reason),
        "destroyed": sum(whole.destroyed_by_reason),
        "destruction_tax_gap": whole.destruction_tax_gap,
        "price_index": whole.price_index,
        "velocity": whole.velocity,
        "idle_share": whole.idle_share,
        "inequality": whole.inequality,
    }


def _de_la_partie(section: str, run_dir: Path) -> Valeurs:
    if run_state(run_dir) is not RunState.COMPLETE:
        return {}
    whole = run_metrics(run_dir).whole
    return {f"{section}/{run_dir.name}/{nom}": v for nom, v in metric_values(whole).items()}


def economy_values(generated_run: Path | None) -> Valeurs:
    """Les métriques de la dernière partie générée, si elle est lisible."""
    return {} if generated_run is None else _de_la_partie(ECONOMIE, generated_run)


def played_runs(played_root: Path) -> list[Path]:
    """Les dossiers de parties jouées, du plus ancien au plus récent."""
    if not played_root.is_dir():
        return []
    return sorted(p for p in played_root.iterdir() if p.is_dir())


def played_values(played_root: Path) -> Valeurs:
    """Les métriques des parties jouées complètes."""
    valeurs: Valeurs = {}
    for run_dir in played_runs(played_root):
        valeurs |= _de_la_partie(PARTIES, run_dir)
    return valeurs


def progress_values(github: GithubState) -> Valeurs:
    """La fraîcheur des contrôles de nuit, à l'heure de lecture de GitHub."""
    return {f"{AVANCEMENT}/{PARTIE_GITHUB}/freshness": freshness(github, instant(github.read_at))}


def page_values(
    generated_run: Path | None, played_root: Path, github: GithubState, build: BuildState
) -> Valeurs:
    """Les valeurs affichées par la page, par clé ; `build` ne porte aucune valeur affichée,
    mais fait partie des entrées de la page."""
    del build
    return economy_values(generated_run) | played_values(played_root) | progress_values(github)


def valeur_html(cle: str, valeur: int | None) -> str:
    texte = NON_MESURABLE if valeur is None else str(valeur)
    return f'<span data-cle="{e(cle)}">{e(texte)}</span>'


def values_html(valeurs: Valeurs, lien: str | None = None) -> str:
    """Une liste des valeurs, chacune dans son élément `data-cle`, avec un lien éventuel."""
    lignes = []
    for cle, valeur in valeurs.items():
        nom = LIBELLES.get(cle.rsplit("/", 1)[-1], cle)
        libelle = f'<a href="{e(lien)}">{e(nom)}</a>' if lien else e(nom)
        lignes.append(f"<li>{libelle} : {valeur_html(cle, valeur)}</li>")
    return "<ul>" + "".join(lignes) + "</ul>"


def pulls_html(github: GithubState) -> str:
    """Le jalon, les pull requests ouvertes et les fusions des sept derniers jours, en texte."""
    lue = instant(github.read_at)
    ouvertes = "".join(
        f"<li>#{p.number} {e(p.title)} (ouverte depuis {(lue - instant(p.created_at)).days} j)</li>"
        for p in github.open_pulls
    )
    fusions = "".join(
        f"<li>#{p.number} {e(p.title)} (fusionnée le {e(p.merged_at[:10])})</li>"
        for p in github.merged
    )
    return (
        f"<p>Jalon en cours : {e(github.milestone or 'inconnu')}</p>"
        f"<h3>Pull requests ouvertes</h3><ul>{ouvertes or '<li>aucune</li>'}</ul>"
        f"<h3>Fusions des sept derniers jours</h3><ul>{fusions or '<li>aucune</li>'}</ul>"
    )


# --- Page


def taille(chemin: Path) -> int:
    """La place occupée par un dossier, en octets."""
    if not chemin.exists():
        return 0
    return sum(f.stat().st_size for f in chemin.rglob("*") if f.is_file())


def derniere_partie(racine: Path) -> Path | None:
    parties = played_runs(racine)
    return parties[-1] if parties else None


def date_du_dossier(run_dir: Path) -> str:
    """La date d'un dossier de partie, lue dans son nom horodaté (UTC)."""
    try:
        moment = datetime.strptime(run_dir.name, "%Y%m%d-%H%M%S-%f")
    except ValueError:
        return run_dir.name
    return moment.strftime("%Y-%m-%d %H:%M:%S UTC")


def section_de_statut(domaine: str, titre: str, statut: Status, corps: str) -> str:
    relance = (
        ""
        if statut.level == "green"
        else f"<p>Relancer la construction : <code>{e(RELANCE)}</code></p>"
    )
    return (
        f'<section data-domaine="{e(domaine)}" data-statut="{e(statut.level)}">'
        f"<h2>{e(titre)} : {e(statut.level)}</h2>"
        f"<p data-cause>{e(statut.cause)}</p>{corps}{relance}</section>"
    )


def section_des_parties(played_root: Path) -> str:
    blocs = []
    for run_dir in played_runs(played_root):
        etat = run_state(run_dir)
        info = run_info(run_dir)
        meta = (
            f"graine {e(info.seed if info.seed is not None else 'manquante')}, "
            f"dernier tick {e(info.last_tick if info.last_tick is not None else 'manquant')}, "
            f"{e(ETATS[etat])}"
        )
        corps = ""
        if etat is RunState.COMPLETE:
            corps = values_html(_de_la_partie(PARTIES, run_dir), f"{PARTIES}.html")
        elif etat in A_REGENERER:
            commande = f"uv run python -m fourx.tools.segments regenerer {run_dir}"
            corps = f"<p>Régénérer : <code>{e(commande)}</code></p>"
        blocs.append(f"<h3>{e(date_du_dossier(run_dir))}</h3><p>{meta}</p>{corps}")
    return (
        '<section id="parties"><h2>Parties jouées</h2>'
        + ("".join(blocs) or "<p>Aucune partie jouée.</p>")
        + "</section>"
    )


BANDEAU = f"""<script>
const construite = new Date(document.getElementById("construction").getAttribute("datetime"));
if (Date.now() - construite.getTime() > {SEUIL_DU_BANDEAU_H} * 3600 * 1000) {{
  document.getElementById("bandeau").hidden = false;
}}
</script>"""

STYLE = """<style>
body { font-family: sans-serif; max-width: 60rem; margin: auto; }
#bandeau { background: orange; padding: 0.5rem; }
section[data-statut="green"] h2 { color: green; }
section[data-statut="orange"] h2 { color: darkorange; }
section[data-statut="red"] h2 { color: red; }
</style>"""


def index_html(
    generated_root: Path,
    played_root: Path,
    github: GithubState,
    build: BuildState,
    now: datetime,
) -> str:
    """Le contenu de `index.html`."""
    tunables = load_tunables()
    generee = derniere_partie(generated_root)
    economie = economy_values(generee)
    metriques = run_metrics(generee) if economie and generee is not None else None
    violations = read_violations(generee) if generee is not None else None
    statut_economie = economy_status(metriques, violations, build, generated_game_ranges(tunables))
    statut_avancement = progress_status(
        github, instant(github.read_at), generated_game_ranges(tunables)
    )
    place_generees, place_jouees = taille(generated_root), taille(played_root)
    depasse = generee is not None and taille(generee) > BUDGET_OCTETS
    construite = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    corps_economie = (
        f"<p>Dernière partie générée : {e(generee.name if generee else 'aucune')}</p>"
        + values_html(economie, f"{ECONOMIE}.html")
    )
    corps_avancement = values_html(progress_values(github), f"{AVANCEMENT}.html") + pulls_html(
        github
    )
    return (
        '<!doctype html>\n<html lang="fr"><head><meta charset="utf-8">'
        f"<title>4X : accueil de l'observabilité</title>{STYLE}</head><body>"
        f'<div id="bandeau" hidden>Données de plus de {SEUIL_DU_BANDEAU_H} h</div>'
        f'<p>Page construite le <time id="construction" datetime="{e(construite)}">'
        f"{e(construite)}</time>. Place occupée : parties générées {place_generees} octets, "
        f"parties jouées {place_jouees} octets"
        + (" ; budget dépassé" if depasse else "")
        + ".</p>"
        + section_de_statut(ECONOMIE, "Économie et jeu", statut_economie, corps_economie)
        + section_de_statut(AVANCEMENT, "Avancement du projet", statut_avancement, corps_avancement)
        + section_des_parties(played_root)
        + BANDEAU
        + "</body></html>\n"
    )


def exporter(notebook: str, sortie: Path, parametres: Sequence[str]) -> None:
    """Exporte un notebook en HTML, avec ses sorties calculées."""
    resultat = subprocess.run(
        [
            sys.executable,
            "-m",
            "marimo",
            "export",
            "html",
            str(NOTEBOOKS / f"{notebook}.py"),
            "-o",
            str(sortie / f"{notebook}.html"),
            "--",
            *parametres,
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=600,
    )
    if resultat.returncode != 0:
        raise RuntimeError(f"export du notebook {notebook} en échec : {resultat.stderr[-2000:]}")


def construire(
    sortie: Path,
    generated_root: Path,
    played_root: Path,
    github_file: Path,
    build_file: Path,
    now: datetime,
) -> None:
    """Écrit la page et les trois notebooks exportés dans `sortie`."""
    github = read_github(github_file)
    build = read_build(build_file)
    sortie.mkdir(parents=True, exist_ok=True)
    (sortie / "index.html").write_text(
        index_html(generated_root, played_root, github, build, now), encoding="utf-8"
    )
    generee = derniere_partie(generated_root)
    exporter(ECONOMIE, sortie, ["--partie", str(generee)] if generee else [])
    exporter(PARTIES, sortie, ["--parties", str(played_root)])
    exporter(AVANCEMENT, sortie, ["--github", str(github_file)])


def principal(arguments: Sequence[str]) -> int:
    analyseur = argparse.ArgumentParser(prog="python -m fourx.tools.homepage")
    analyseur.add_argument("--sortie", type=Path, required=True)
    analyseur.add_argument("--parties-generees", type=Path, required=True)
    analyseur.add_argument("--parties", type=Path, required=True)
    analyseur.add_argument("--github", type=Path, required=True)
    analyseur.add_argument("--construction", type=Path, required=True)
    options = analyseur.parse_args(arguments)
    try:
        construire(
            options.sortie,
            options.parties_generees,
            options.parties,
            options.github,
            options.construction,
            datetime.now(UTC),
        )
    except RuntimeError as erreur:
        print(erreur, file=sys.stderr)
        return 1
    print(options.sortie / "index.html")
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
