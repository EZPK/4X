"""La page d'accueil de l'observabilité (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 8, 8 bis, 11 et 13 ; plan détaillé, points 10 et 12 sexies ; CUJ 5).

    python -m fourx.tools.homepage --sortie <dossier> --parties-generees <racine> \\
        --parties <racine> --github <fichier> --construction <fichier>

Écrit `index.html`, `plotly.min.js` et les trois notebooks exportés (`economie.html`,
`parties.html`, `avancement.html`) dans le dossier de sortie. La dernière partie générée est le
dossier le plus récent de sa racine. La page suit la maquette validée
(`docs/designs/maquettes/accueil-m2.html`) ; ses figures viennent de `figures.py`.

Conventions de `index.html` (que lisent aussi les scénarios de M2) : l'élément de chaque domaine
porte `data-domaine` (`economie`, `avancement`) et `data-statut` (`green`, `orange`, `red`) ; la
cause est le texte d'un élément `data-cause` à l'intérieur. Chaque valeur est affichée par un
élément `data-cle`, de clé `<section>/<partie>/<métrique>` (les valeurs de `page_values`) ou
`economie/<partie>/<clé>/<premier tick>` (les tableaux par fenêtre des cartes) ; son attribut
`data-valeur` porte la valeur brute, un entier sans séparateur de milliers ou « non mesurable »,
et son texte est la forme lisible, `readable_text`. Les tuiles ne portent ni `data-domaine`, ni
`data-cause`, ni `data-cle`. Toute chaîne insérée passe par `html.escape`.

Les notebooks gardent leur forme : `valeur_html` et `values_html` écrivent l'entier brut en
texte, sans `data-valeur`.

Rappel : une pull request qui touche ce fichier ou `figures.py` (y compris la feuille de style
de la page, une constante de ce module) joint une page construite, que le propriétaire ouvre sur
le portable avant de fusionner ; la pull request dit le chemin et la commande.
"""

import argparse
import html
import subprocess
import sys
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import plotly.io
import plotly.offline

from fourx.server.tunables_loader import load_tunables
from fourx.tools.figures import (
    AUJOURD_HUI,
    CARTES,
    CONFIG,
    MOIS,
    MOIS_ABREGES,
    MONNAIE,
    NOMS_DES_SERIES,
    SERIES,
    Carte,
    economy_figures,
    fusions_par_jour,
    jour_court,
    libelle_de_fenetre,
    mesurable,
    progress_figure,
    quantieme,
)
from fourx.tools.invariants import read_violations
from fourx.tools.metrics import Metrics, WindowMetrics, run_metrics
from fourx.tools.ranges import Ranges
from fourx.tools.segments import RunState, run_info, run_state
from fourx.tools.status import (
    BuildState,
    GithubState,
    OutOfRange,
    Status,
    economy_status,
    freshness,
    generated_game_ranges,
    instant,
    local_time,
    progress_status,
    read_build,
    read_github,
    windows_out_of_range,
)

RACINE_DU_PROJET = Path(__file__).resolve().parents[3]
NOTEBOOKS = RACINE_DU_PROJET / "notebooks"
ECONOMIE, PARTIES, AVANCEMENT = "economie", "parties", "avancement"
PARTIE_GITHUB = "github"
BUDGET_OCTETS = 52_000_000
SEUIL_DU_BANDEAU_H = 48
RELANCE = "systemctl --user start fourx-accueil.service"
JOURNAL = "journalctl --user -u fourx-accueil.service"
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

# --- Présentation (amendement 1, Technical Plan, point 8 bis)

ESPACE_FINE = "\N{NARROW NO-BREAK SPACE}"
INSECABLE = "\N{NO-BREAK SPACE}"
MOINS = "\N{MINUS SIGN}"
DUREE, PAR_MILLE = "durée", "‰"
UNITES = {
    "money_supply": MONNAIE,
    "money_supply_growth": MONNAIE,
    "issued": MONNAIE,
    "destroyed": MONNAIE,
    "destruction_tax_gap": MONNAIE,
    "issued_ore_sale": MONNAIE,
    "destroyed_sale_tax": MONNAIE,
    "issued_starting_grant": MONNAIE,
    "destroyed_order_fee": MONNAIE,
    "price_index": PAR_MILLE,
    "velocity": PAR_MILLE,
    "idle_share": PAR_MILLE,
    "inequality": PAR_MILLE,
    "freshness": DUREE,
}
"""L'unité de chaque métrique, troisième segment d'une clé `data-cle`."""
LIBELLES_DE_STATUT = {
    "green": ("Bon", "✓"),
    "orange": ("À surveiller", "!"),
    "red": ("En échec", "✕"),
}
BADGES = {
    RunState.COMPLETE: "complète",
    RunState.IN_PROGRESS: "en cours",
    RunState.NO_SEGMENTS: "à régénérer",
    RunState.UNREADABLE: "à régénérer",
    RunState.OTHER_RULES: "régénération impossible",
}
RESULTATS_DES_NUITS = {
    "success": ("✓", "réussi"),
    "failure": ("✕", "échoué"),
    "none": ("–", "aucun passage abouti"),
    "pending": ("…", "pas encore passé"),
}
LIBELLES_DES_COLONNES = {
    "money_supply": f"masse monétaire ({MONNAIE})",
    "issued": f"émission ({MONNAIE})",
    "destroyed": f"destruction ({MONNAIE})",
    "destruction_tax_gap": f"écart destruction − taxes ({MONNAIE})",
    "price_index": "indice de prix",
    "velocity": "vitesse",
    "idle_share": "argent inactif",
    "inequality": "inégalité",
}
LIVRE = "livré"
TITRE = "4X : santé du projet"
PLOTLY_JS = "plotly.min.js"
INTRO_ECONOMIE = (
    "Une carte par métrique de la partie générée, découpée en fenêtres de 10 000 ticks. La "
    "bande verte est la fourchette admise : une valeur qui en sort, marquée d'une croix, fait "
    "passer la section à l'orange. Le nom de chaque carte mène au notebook qui la calcule."
)
INTRO_PARTIES = (
    "Les parties jouées sur le portable, la plus récente en premier. Une partie à régénérer n'a "
    "pas encore ses segments : ses métriques ne sont pas calculées. L'en-tête de chaque colonne "
    "de valeur mène au notebook des parties."
)
BANDEAU = (
    f"Données de plus de {SEUIL_DU_BANDEAU_H} h : la construction quotidienne n'a pas tourné, ou "
    f"a échoué. Lancez <code>{RELANCE}</code> ; en cas d'échec, <code>{JOURNAL}</code> en donne "
    "la cause."
)

STYLE = """<style>
:root {
  color-scheme: light;
  --page: #f4f4f2; --surface-1: #ffffff; --border: #e2e2de; --grid: #ececea;
  --text-primary: #191919; --text-secondary: #666666; --series-1: #2f84e4;
  --good: #0aac23; --good-text: #006c10; --warning: #fbb315; --critical: #dc3c3d;
  --neutral: #9c9c9c;
}
@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) {
    color-scheme: dark;
    --page: #111111; --surface-1: #191919; --border: #2c2c2c; --grid: #262626;
    --text-primary: #efefef; --text-secondary: #9c9c9c; --good-text: #3fcf55;
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --page: #111111; --surface-1: #191919; --border: #2c2c2c; --grid: #262626;
  --text-primary: #efefef; --text-secondary: #9c9c9c; --good-text: #3fcf55;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--text-primary);
  font: 15px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width: 72rem; margin: 0 auto; padding: 1.5rem 1.25rem 4rem; }
a { color: inherit; }
header { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between;
  gap: .5rem 1.5rem; }
h1 { font-size: 1.6rem; margin: 0; letter-spacing: -0.01em; }
.meta { color: var(--text-secondary); font-size: 14px; margin: 0; }
.meta strong, .meta time { color: var(--text-primary); font-weight: 600; }
.meta .depasse { color: var(--critical); }
button.theme { font: inherit; font-size: 13px; color: var(--text-secondary); background: none;
  border: 1px solid var(--border); border-radius: 6px; padding: .2rem .6rem; cursor: pointer; }
#bandeau { margin: 1rem 0 0; padding: .6rem .9rem; border-radius: 8px;
  background: var(--warning); color: #191919; font-weight: 600; }
.tuiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(15rem, 1fr));
  gap: .9rem; margin: 1.25rem 0 2rem; }
.tuile { background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
  padding: 1rem 1.1rem; text-decoration: none; color: inherit; display: block; }
.tuile:hover { border-color: var(--text-secondary); }
.tuile .nom { display: block; font-size: 13px; color: var(--text-secondary);
  text-transform: uppercase; letter-spacing: .04em; }
.tuile .statut { display: flex; align-items: center; gap: .4rem; font-weight: 650;
  font-size: 1.15rem; margin: .35rem 0 .2rem; }
.tuile .cause { display: block; }
.cause { color: var(--text-secondary); font-size: 14px; }
.pastille { width: 1.25rem; height: 1.25rem; border-radius: 50%; display: inline-grid;
  place-items: center; color: #fff; font-size: .8rem; font-weight: 700; flex: none; }
.pastille.green { background: var(--good); }
.pastille.orange { background: var(--warning); color: #191919; }
.pastille.red { background: var(--critical); }
.pastille.neutre { background: var(--neutral); }
section { margin-top: 2.5rem; }
section > h2 { font-size: 1.25rem; margin: 0 0 .25rem; display: flex; align-items: center;
  gap: .5rem; }
section > p.cause { margin: 0 0 .5rem; }
.relance code, .regenerer { font-size: 12.5px; }
.intro { color: var(--text-secondary); max-width: 48rem; }
.grille { display: grid; grid-template-columns: repeat(auto-fit, minmax(21rem, 1fr));
  gap: .9rem; }
.carte { background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
  padding: 1rem 1.1rem .8rem; min-width: 0; overflow: hidden; }
.carte.defile { overflow-x: auto; }
.carte h3 { font-size: 15px; margin: 0; font-weight: 650; }
.carte h3 + * { margin-top: .1rem; }
.carte h3 a { text-decoration: none; }
.carte h3 a:hover { text-decoration: underline; }
.question { color: var(--text-secondary); font-size: 13.5px; margin: .1rem 0 .5rem; }
.chiffre { display: flex; align-items: baseline; gap: .6rem; flex-wrap: wrap;
  margin-bottom: .2rem; }
.chiffre .valeur { font-size: 1.5rem; font-weight: 650; font-variant-numeric: tabular-nums; }
.chiffre .valeur + .valeur, .chiffre .valeur:has(+ .valeur) { font-size: 1.15rem; }
.chiffre .unite { font-size: 13px; color: var(--text-secondary); }
.mention { font-size: 13px; font-weight: 600; margin: 0 0 .2rem; }
.mention.dans { color: var(--good-text); }
.mention.hors span { display: inline-grid; place-items: center; width: 1rem; height: 1rem;
  border-radius: 50%; background: var(--warning); color: #191919; font-size: .7rem; }
.raison, .vide { color: var(--text-secondary); font-size: 14px; }
.vide { padding: 1rem 0; }
details { margin-top: .35rem; font-size: 13px; color: var(--text-secondary); }
details summary { cursor: pointer; }
table { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }
th, td { text-align: right; padding: .3rem .5rem; border-bottom: 1px solid var(--grid); }
th:first-child, td:first-child { text-align: left; }
th { color: var(--text-secondary); font-weight: 600; font-size: 12.5px; }
.parties td { white-space: nowrap; vertical-align: top; }
.parties td.etat { white-space: normal; min-width: 16rem; text-align: left; font-size: 13px; }
.parties td.etat code { word-break: break-all; }
.parties td.barre { min-width: 6rem; }
.piste { background: var(--grid); border-radius: 4px; height: .6rem; position: relative; }
.piste i { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 4px;
  background: var(--series-1); min-width: 2px; }
.badge { display: inline-flex; align-items: center; gap: .35rem; font-size: 12.5px;
  font-weight: 600; }
.badge::before { content: ""; width: .55rem; height: .55rem; border-radius: 50%;
  background: var(--neutral); }
.badge.complete::before { background: var(--good); }
.badge.in_progress::before { background: var(--series-1); }
.badge.no_segments::before, .badge.unreadable::before { background: var(--warning); }
.pr { list-style: none; padding: 0; margin: .5rem 0 0; font-size: 14px; }
.pr li { padding: .3rem 0; border-bottom: 1px solid var(--grid); }
.pr .jour { color: var(--text-secondary); display: inline-block; min-width: 4.5rem; }
.tronquee { color: var(--critical); font-size: 13px; }
.jalons { display: flex; gap: .35rem; margin: .6rem 0 1rem; padding: 0; list-style: none; }
.jalons li { flex: 1; text-align: center; font-size: 12px; padding: .3rem 0; border-radius: 6px;
  background: var(--grid); color: var(--text-secondary); display: flex; flex-direction: column; }
.jalons li b { font-size: 13px; }
.jalons li.fait { background: var(--good); color: #fff; }
.jalons li.encours { outline: 2px solid var(--series-1); color: var(--text-primary);
  background: var(--surface-1); }
.nuits { display: flex; gap: .4rem; margin: .5rem 0 .2rem; padding: 0; list-style: none;
  flex-wrap: wrap; }
.nuits li { font-size: 12.5px; color: var(--text-secondary); display: inline-flex;
  flex-direction: column; align-items: center; gap: .2rem; min-width: 3.2rem; }
.nuits b { width: 1.2rem; height: 1.2rem; border-radius: 50%; display: grid; place-items: center;
  color: #fff; font-size: .7rem; }
.nuits .success b { background: var(--good); }
.nuits .failure b { background: var(--critical); }
.nuits .none b { border: 2px dashed var(--neutral); color: var(--text-secondary); }
.nuits .pending b { border: 2px dotted var(--series-1); color: var(--text-secondary); }
.legende { font-size: 12px; color: var(--text-secondary); margin: 0 0 .6rem; }
/* Les figures suivent le thème : ces règles l'emportent sur les couleurs écrites par Plotly. */
.js-plotly-plot .xtick text, .js-plotly-plot .ytick text, .js-plotly-plot .legendtext {
  fill: var(--text-secondary) !important; }
.js-plotly-plot .gridlayer path, .js-plotly-plot .zerolinelayer path,
.js-plotly-plot .xaxislayer-above path, .js-plotly-plot .yaxislayer-above path {
  stroke: var(--grid) !important; }
.js-plotly-plot .hoverlayer .hovertext path, .js-plotly-plot .hoverlayer .legend rect.bg {
  fill: var(--surface-1) !important; stroke: var(--border) !important; }
.js-plotly-plot .hoverlayer text { fill: var(--text-primary) !important; }
</style>"""

SCRIPT = """<script>
(function () {
  const construite = new Date(document.getElementById("construction").getAttribute("datetime"));
  const ecart = Date.now() - construite.getTime();
  const heures = Math.floor(ecart / 3600000), minutes = Math.floor((ecart % 3600000) / 60000);
  let age = "il y a " + minutes + " min";
  if (heures >= 48) { age = "il y a " + Math.floor(heures / 24) + " jours"; }
  else if (heures >= 1) { age = "il y a " + heures + " h " + String(minutes).padStart(2, "0"); }
  if (ecart >= 0) { document.getElementById("age").textContent = age; }
  if (ecart > SEUIL * 3600 * 1000) { document.getElementById("bandeau").hidden = false; }
  const racine = document.documentElement, bouton = document.getElementById("theme");
  const sombre = () => racine.dataset.theme
    ? racine.dataset.theme === "dark"
    : matchMedia("(prefers-color-scheme: dark)").matches;
  const etiquette = () => { bouton.textContent = sombre() ? "thème clair" : "thème sombre"; };
  bouton.addEventListener("click", () => {
    racine.dataset.theme = sombre() ? "light" : "dark";
    etiquette();
  });
  etiquette();
  // Les figures sont dessinées pendant la lecture de la page, avant que la grille ait sa largeur
  // finale : un redimensionnement les remet à la largeur de leur carte.
  window.addEventListener("load", () => { window.dispatchEvent(new Event("resize")); });
})();
</script>""".replace("SEUIL", str(SEUIL_DU_BANDEAU_H))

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


# --- Formes lisibles (Technical Plan, point 8 bis, « Valeurs affichées et valeurs lues »)


def milliers(nombre: int) -> str:
    """L'entier avec l'espace fine insécable entre les milliers, et le signe moins U+2212."""
    chiffres = str(abs(nombre))
    groupes: list[str] = []
    while len(chiffres) > 3:
        groupes.insert(0, chiffres[-3:])
        chiffres = chiffres[:-3]
    return (MOINS if nombre < 0 else "") + ESPACE_FINE.join([chiffres, *groupes])


def readable_text(cle: str, valeur: int | None) -> str:
    """La forme lisible d'une valeur, selon l'unité du troisième segment de sa clé : unités de
    monnaie (écrites dans le libellé, pas dans le chiffre), ‰, ou heures et minutes."""
    morceaux = cle.split("/")
    metrique = morceaux[2] if len(morceaux) >= 3 else ""
    if metrique not in UNITES:
        raise ValueError(f"clé sans unité connue : {cle}")
    if valeur is None:
        return NON_MESURABLE
    unite = UNITES[metrique]
    if unite == DUREE:
        heures, reste = divmod(abs(valeur), 3600)
        signe = MOINS if valeur < 0 else ""
        return f"{signe}{heures}{ESPACE_FINE}h{ESPACE_FINE}{reste // 60:02d}"
    if unite == PAR_MILLE:
        return f"{milliers(valeur)}{ESPACE_FINE}‰"
    return milliers(valeur)


def readable_size(octets: int) -> str:
    """La place occupée en Mo (10⁶ octets), à une décimale, arrondie au plus proche."""
    dixiemes = (octets + 50_000) // 100_000
    return f"{milliers(dixiemes // 10)},{dixiemes % 10}{INSECABLE}Mo"


def attributs_de_valeur(cle: str, valeur: int | None) -> str:
    brute = NON_MESURABLE if valeur is None else str(valeur)
    return f'data-cle="{e(cle)}" data-valeur="{e(brute)}"'


def valeur_affichee_html(cle: str, valeur: int | None) -> str:
    """L'élément qui affiche une valeur : sa clé, sa valeur brute, et sa forme lisible."""
    return f"<span {attributs_de_valeur(cle, valeur)}>{e(readable_text(cle, valeur))}</span>"


def cellule_html(cle: str, valeur: int | None) -> str:
    return f"<td {attributs_de_valeur(cle, valeur)}>{e(readable_text(cle, valeur))}</td>"


def heure_locale(moment: datetime) -> str:
    local = local_time(moment)
    return f"{local.hour}{ESPACE_FINE}h{ESPACE_FINE}{local.minute:02d}"


def date_de_construction(moment: datetime) -> str:
    """« 1er décembre 2026 à 17 h 48 », à l'heure de Paris."""
    local = local_time(moment)
    return f"{quantieme(local.day)} {MOIS[local.month - 1]} {local.year} à {heure_locale(moment)}"


def date_courte(moment: datetime) -> str:
    """« 1er déc. à 17 h 47 », à l'heure de Paris."""
    local = local_time(moment)
    return f"{quantieme(local.day)} {MOIS_ABREGES[local.month - 1]} à {heure_locale(moment)}"


def date_locale_du_dossier(dossier: Path) -> str:
    """La date et l'heure de début d'une partie, à l'heure de Paris, en français ; le nom du
    dossier s'il n'est pas horodaté."""
    try:
        moment = datetime.strptime(dossier.name, "%Y%m%d-%H%M%S-%f").replace(tzinfo=UTC)
    except ValueError:
        return dossier.name
    return date_courte(moment)


def jour_de_nuit(jour: date) -> str:
    """« 1er déc. »"""
    return f"{quantieme(jour.day)} {MOIS_ABREGES[jour.month - 1]}"


# --- Morceaux de la page


def pastille(level: str) -> str:
    symbole = LIBELLES_DE_STATUT[level][1]
    return f'<span class="pastille {e(level)}" aria-hidden="true">{symbole}</span>'


def statut_html(statut: Status) -> str:
    """La pastille et le libellé français d'un statut."""
    return f"{pastille(statut.level)}{e(LIBELLES_DE_STATUT[statut.level][0])}"


def tuile(ancre: str, nom: str, statut: str, cause: str) -> str:
    """Une tuile : un lien vers sa section, sans `data-domaine`, `data-cause` ni `data-cle`."""
    return (
        f'<a class="tuile" href="#{e(ancre)}"><span class="nom">{e(nom)}</span>'
        f'<span class="statut">{statut}</span><span class="cause">{e(cause)}</span></a>'
    )


def tuile_des_parties(played_root: Path) -> str:
    etats = [run_state(p) for p in played_runs(played_root)]
    comptes = " ; ".join(f"{etats.count(s)} {ETATS[s]}" for s in RunState if s in etats)
    nombre = f"{len(etats)} partie" + ("s" if len(etats) > 1 else "")
    return tuile(
        PARTIES,
        "Parties jouées",
        f'<span class="pastille neutre" aria-hidden="true">i</span>{e(nombre)}',
        comptes or "aucune partie jouée",
    )


def ouvrir_section(domaine: str, titre: str, statut: Status) -> str:
    """L'en-tête d'une section qui a un statut : `data-domaine`, `data-statut`, la pastille et le
    libellé, la cause dans `data-cause`, puis la commande de relance si elle n'est pas verte."""
    relance = (
        ""
        if statut.level == "green"
        else f'<p class="relance">Relancer la construction : <code>{e(RELANCE)}</code></p>'
    )
    return (
        f'<section id="{e(domaine)}" data-domaine="{e(domaine)}" data-statut="{e(statut.level)}">'
        f"<h2>{pastille(statut.level)}{e(titre)} : {e(LIBELLES_DE_STATUT[statut.level][0])}</h2>"
        f'<p class="cause" data-cause>{e(statut.cause)}</p>{relance}'
    )


def figure_html(figure: Any, identifiant: str) -> str:
    """Une figure insérée sans script de Plotly (il est chargé une fois dans l'en-tête)."""
    return str(
        plotly.io.to_html(
            figure,
            full_html=False,
            include_plotlyjs=False,
            div_id=identifiant,
            config=CONFIG,
        )
    )


def mention(hors: tuple[OutOfRange, ...], mesurables: int) -> str:
    """« hors fourchette sur la fenêtre … » ou « dans la fourchette sur les N fenêtres »."""
    if hors:
        fenetres = ", ".join(f"{h.first_tick}-{h.last_tick}" for h in hors)
        nombre = "la fenêtre" if len(hors) == 1 else "les fenêtres"
        return (
            f'<p class="mention hors"><span aria-hidden="true">!</span> '
            f"hors fourchette sur {nombre} {e(fenetres)}</p>"
        )
    fenetres = "la fenêtre" if mesurables == 1 else f"les {mesurables} fenêtres"
    return (
        f'<p class="mention dans"><span aria-hidden="true">✓</span> '
        f"dans la fourchette sur {fenetres}</p>"
    )


def chiffre_en_tete(carte: Carte, partie: str, economie: Valeurs) -> str:
    if not carte.en_tete:
        return ""
    valeurs = []
    for cle in carte.en_tete:
        complete = f"{ECONOMIE}/{partie}/{cle}"
        prefixe = f"{LIBELLES[cle]} " if len(carte.en_tete) > 1 else ""
        valeurs.append(
            f'<span class="valeur">{e(prefixe)}'
            f"{valeur_affichee_html(complete, economie[complete])}</span>"
        )
    unite = f"{carte.unite} " if carte.unite == MONNAIE else ""
    return (
        f'<div class="chiffre">{"".join(valeurs)}'
        f'<span class="unite">{e(unite + carte.libelle_en_tete)}</span></div>'
    )


def tableau_par_fenetre(carte: Carte, partie: str, metriques: Metrics) -> str:
    unite = f" ({MONNAIE})" if carte.unite == MONNAIE else ""
    entetes = "".join(f"<th>{e(NOMS_DES_SERIES[s] + unite)}</th>" for s in carte.series)
    lignes = "".join(
        f"<tr><td>{e(libelle_de_fenetre(f.first_tick))}</td>"
        + "".join(
            cellule_html(f"{ECONOMIE}/{partie}/{s}/{f.first_tick}", SERIES[s](f))
            for s in carte.series
        )
        + "</tr>"
        for f in metriques.windows
    )
    return (
        "<details><summary>Voir les chiffres</summary><table>"
        f"<thead><tr><th>Fenêtre</th>{entetes}</tr></thead><tbody>{lignes}</tbody>"
        "</table></details>"
    )


def carte_html(
    carte: Carte,
    partie: str,
    metriques: Metrics,
    economie: Valeurs,
    hors: dict[str, tuple[OutOfRange, ...]],
    figures: dict[str, Any],
) -> str:
    """Une carte du tableau des cartes (Technical Plan, point 8 bis)."""
    morceaux = [
        f'<div class="carte" id="carte-{e(carte.cle)}">'
        f'<h3><a href="{ECONOMIE}.html">{e(carte.nom[0].upper() + carte.nom[1:])}</a></h3>'
        f'<p class="question">{e(carte.question)}</p>',
        chiffre_en_tete(carte, partie, economie),
    ]
    if not mesurable(carte, metriques):
        morceaux.append(f'<p class="raison">Non mesurable : {e(carte.raison)}.</p>')
    else:
        if carte.fourchette is not None:
            premiere = SERIES[carte.series[0]]
            mesurables = sum(premiere(f) is not None for f in metriques.windows)
            morceaux.append(mention(hors[carte.fourchette], mesurables))
        if carte.cle in figures:
            morceaux.append(figure_html(figures[carte.cle], f"figure-{ECONOMIE}-{carte.cle}"))
    morceaux.append(tableau_par_fenetre(carte, partie, metriques) + "</div>")
    return "".join(morceaux)


def corps_economie(
    generee: Path | None,
    metriques: Metrics | None,
    economie: Valeurs,
    ranges: Ranges,
    statut: Status,
) -> str:
    if generee is None:
        nom = "<p>Partie générée : aucune partie générée.</p>"
    else:
        nom = (
            f"<p>Partie générée : <strong>{e(generee.name)}</strong>, commencée le "
            f"{e(date_locale_du_dossier(generee))}.</p>"
        )
    if metriques is None or generee is None:
        return nom + f'<p class="vide">aucune métrique : {e(statut.cause)}</p>'
    hors = windows_out_of_range(metriques, ranges)
    figures = economy_figures(metriques, ranges)
    cartes = "".join(
        carte_html(c, generee.name, metriques, economie, hors, figures) for c in CARTES
    )
    return nom + f'<p class="intro">{e(INTRO_ECONOMIE)}</p><div class="grille">{cartes}</div>'


def frise_des_jalons(github: GithubState) -> str:
    """La frise des jalons, ou ce qui la remplace (Technical Plan, point 8 bis, « États
    dégradés »)."""
    if github.milestones:
        jalons = []
        for jalon in github.milestones:
            if jalon.status == LIVRE:
                classe = "fait"
            elif jalon.id == github.milestone:
                classe = "encours"
            else:
                classe = "avenir"
            jalons.append(
                f'<li class="{classe}"><b>{e(jalon.id)}</b><span>{e(jalon.status)}</span></li>'
            )
        return f'<ol class="jalons">{"".join(jalons)}</ol>'
    if github.error is not None:
        return f'<p class="vide">données GitHub illisibles : {e(github.error)}</p>'
    if github.milestone is not None:
        return f"<p>Jalon en cours : {e(github.milestone)}</p>"
    return '<p class="vide">feuille de route illisible</p>'


def nuits_html(github: GithubState) -> str:
    if not github.nights:
        return '<p class="vide">nuits inconnues</p>'
    reperes = []
    for nuit in github.nights:
        symbole, texte = RESULTATS_DES_NUITS.get(nuit.result, ("?", nuit.result))
        reperes.append(
            f'<li class="{e(nuit.result)}" title="{e(texte)}"><b>{e(symbole)}</b>'
            f"<span>{e(jour_de_nuit(date.fromisoformat(nuit.date)))}</span></li>"
        )
    legende = " · ".join(f"{symbole} {texte}" for symbole, texte in RESULTATS_DES_NUITS.values())
    return f'<ol class="nuits">{"".join(reperes)}</ol><p class="legende">{e(legende)}</p>'


def fusions_html(github: GithubState) -> str:
    par_jour = fusions_par_jour(github)
    jours = list(par_jour)
    completes = sum(len(par_jour[j]) for j in jours[:-1])
    du_jour = len(par_jour[jours[-1]])
    lignes = "".join(
        f'<li><span class="jour">{e(AUJOURD_HUI if j == jours[-1] else jour_court(j))}</span> '
        f"{ligne}</li>"
        for j in reversed(jours)
        for ligne in par_jour[j]
    )
    tronquee = '<p class="tronquee">liste tronquée</p>' if github.merged_truncated else ""
    return (
        f'<p class="question">{completes} fusion{"s" if completes > 1 else ""} sur les sept jours '
        f"complets ; {du_jour} aujourd'hui (jusqu'à la lecture).</p>"
        + figure_html(progress_figure(github), "figure-avancement-merged")
        + "<details><summary>Voir la liste</summary>"
        + f'<ul class="pr">{lignes or "<li>aucune fusion</li>"}</ul></details>'
        + tronquee
    )


def ouvertes_html(github: GithubState) -> str:
    lue = instant(github.read_at)
    ouvertes = "".join(
        f"<li>#{p.number} {e(p.title)} (ouverte depuis {(lue - instant(p.created_at)).days} j)</li>"
        for p in github.open_pulls
    )
    return f'<ul class="pr">{ouvertes or "<li>aucune</li>"}</ul>'


def corps_avancement(github: GithubState) -> str:
    fraicheur = progress_values(github)
    ((cle, valeur),) = fraicheur.items()
    lien = (
        f'<p><a href="{AVANCEMENT}.html">Fraîcheur des contrôles de nuit</a> : '
        f"{valeur_affichee_html(cle, valeur)}</p>"
    )
    if github.error is not None:
        illisible = f'<p class="vide">données GitHub illisibles : {e(github.error)}</p>'
        nuits, fusions, ouvertes = illisible, illisible, illisible
    else:
        nuits, fusions, ouvertes = nuits_html(github), fusions_html(github), ouvertes_html(github)
    return (
        '<div class="grille">'
        f'<div class="carte"><h3>Jalons</h3>{frise_des_jalons(github)}'
        f"<h3>Contrôles de nuit</h3>{nuits}{lien}</div>"
        f'<div class="carte"><h3>Fusions par jour</h3>{fusions}</div>'
        f'<div class="carte"><h3>Pull requests ouvertes</h3>{ouvertes}</div>'
        "</div>"
    )


def section_des_parties(played_root: Path) -> str:
    parties = list(reversed(played_runs(played_root)))
    if not parties:
        corps = "<p>Aucune partie jouée.</p>"
    else:
        infos = {p: run_info(p) for p in parties}
        plus_longue = max((i.last_tick or 0 for i in infos.values()), default=0)
        entetes = "".join(
            f'<th><a href="{PARTIES}.html">{e(LIBELLES_DES_COLONNES[nom])}</a></th>'
            for nom in LIBELLES_DES_COLONNES
        )
        lignes = []
        for run_dir in parties:
            etat, info = run_state(run_dir), infos[run_dir]
            ticks = info.last_tick
            largeur = 0 if not ticks or not plus_longue else 100 * ticks // plus_longue
            detail = "" if BADGES[etat] == ETATS[etat] else f"<br>{e(ETATS[etat])}"
            if etat in A_REGENERER:
                commande = f"uv run python -m fourx.tools.segments regenerer {run_dir}"
                detail += f'<br><code class="regenerer">{e(commande)}</code>'
            valeurs = _de_la_partie(PARTIES, run_dir)
            cellules = "".join(
                cellule_html(
                    f"{PARTIES}/{run_dir.name}/{nom}", valeurs[f"{PARTIES}/{run_dir.name}/{nom}"]
                )
                if valeurs
                else "<td>—</td>"
                for nom in LIBELLES_DES_COLONNES
            )
            lignes.append(
                f"<tr><td>{e(date_locale_du_dossier(run_dir))}</td>"
                f"<td>{e('—' if info.seed is None else info.seed)}</td>"
                f"<td>{e('—' if ticks is None else milliers(ticks))}</td>"
                f'<td class="barre"><div class="piste"><i style="width:{largeur}%"></i></div></td>'
                f'<td class="etat"><span class="badge {e(etat.name.lower())}">'
                f"{e(BADGES[etat])}</span>{detail}</td>{cellules}</tr>"
            )
        corps = (
            '<div class="carte defile"><table class="parties"><thead><tr><th>Commencée le</th>'
            "<th>Graine</th><th>Ticks joués</th><th></th><th>État</th>"
            f"{entetes}</tr></thead><tbody>{''.join(lignes)}</tbody></table></div>"
        )
    return (
        f'<section id="{PARTIES}"><h2><span class="pastille neutre" aria-hidden="true">i</span>'
        f'Parties jouées</h2><p class="intro">{e(INTRO_PARTIES)}</p>{corps}</section>'
    )


def index_html(
    generated_root: Path,
    played_root: Path,
    github: GithubState,
    build: BuildState,
    now: datetime,
) -> str:
    """Le contenu de `index.html`."""
    tunables = load_tunables()
    ranges = generated_game_ranges(tunables)
    generee = derniere_partie(generated_root)
    economie = economy_values(generee)
    metriques = run_metrics(generee) if economie and generee is not None else None
    violations = read_violations(generee) if generee is not None else None
    statut_economie = economy_status(metriques, violations, build, ranges)
    statut_avancement = progress_status(github, instant(github.read_at), ranges)
    place = (
        f"parties générées <strong>{e(readable_size(taille(generated_root)))}</strong>, "
        f"parties jouées <strong>{e(readable_size(taille(played_root)))}</strong>"
    )
    if generee is not None and taille(generee) > BUDGET_OCTETS:
        place += ' · <strong class="depasse">budget dépassé</strong>'
    construite = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    return (
        '<!doctype html>\n<html lang="fr"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{e(TITRE)}</title>"
        f'<script src="{PLOTLY_JS}"></script>{STYLE}</head><body><main>'
        f'<header><h1>{e(TITRE)}</h1><p class="meta">Page construite le '
        f'<time id="construction" datetime="{e(construite)}">{e(date_de_construction(now))}</time>'
        f' (<span id="age">âge calculé à l\'ouverture</span>) · place occupée : {place} · '
        '<button class="theme" id="theme" type="button">thème</button></p></header>'
        f'<div id="bandeau" hidden>{BANDEAU}</div>'
        '<div class="tuiles">'
        + tuile(ECONOMIE, "Économie et jeu", statut_html(statut_economie), statut_economie.cause)
        + tuile(
            AVANCEMENT,
            "Avancement du projet",
            statut_html(statut_avancement),
            statut_avancement.cause,
        )
        + tuile_des_parties(played_root)
        + "</div>"
        + ouvrir_section(ECONOMIE, "Économie et jeu", statut_economie)
        + corps_economie(generee, metriques, economie, ranges, statut_economie)
        + "</section>"
        + ouvrir_section(AVANCEMENT, "Avancement du projet", statut_avancement)
        + corps_avancement(github)
        + "</section>"
        + section_des_parties(played_root)
        + f"</main>{SCRIPT}</body></html>\n"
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
    """Écrit la page, le script de Plotly et les trois notebooks exportés dans `sortie`."""
    github = read_github(github_file)
    build = read_build(build_file)
    sortie.mkdir(parents=True, exist_ok=True)
    (sortie / PLOTLY_JS).write_text(str(plotly.offline.get_plotlyjs()), encoding="utf-8")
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
