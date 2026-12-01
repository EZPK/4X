"""L'avancement du projet (docs/designs/niveau-2-m2-observabilite.md, Technical Plan, point 8 ;
plan détaillé, point 10).

Affiche le statut d'« avancement du projet », la fraîcheur des contrôles de nuit, les résultats
nets des contrôles après fusion, le jalon en cours, les pull requests ouvertes et les fusions
des sept derniers jours, par les mêmes fonctions que la page d'accueil. Les textes venus de
GitHub sont affichés en texte brut, jamais en Markdown. Il n'appelle que des fonctions de
`fourx.tools`. Le fichier des données GitHub lui arrive en paramètre :

    uv run marimo edit notebooks/avancement.py -- --github <github.json>
"""

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path

    import marimo as mo

    return Path, mo


@app.cell
def _(Path, mo):
    from fourx.tools.status import read_github

    _parametre = mo.cli_args().get("github")
    mo.stop(not _parametre, mo.md("Paramètre manquant : `-- --github <github.json>`"))
    github = read_github(Path(str(_parametre)))
    return (github,)


@app.cell
def _(github, mo):
    from fourx.tools.homepage import progress_values, pulls_html, values_html
    from fourx.tools.status import generated_game_ranges, instant, progress_status

    _statut = progress_status(github, instant(github.read_at), generated_game_ranges())
    _resultats = [
        {"fichier": _f, "résultat net": _w.net_conclusion, "heure": _w.net_run_at}
        for _f, _w in sorted(github.workflows.items())
    ]
    mo.vstack(
        [
            mo.md("## Avancement du projet"),
            mo.plain_text(f"statut : {_statut.level} ; cause : {_statut.cause}"),
            mo.plain_text(f"lu le {github.read_at} ; erreur : {github.error or 'aucune'}"),
            mo.Html(values_html(progress_values(github))),
            mo.ui.table(_resultats) if _resultats else mo.plain_text("aucun résultat net"),
            mo.Html(pulls_html(github)),
        ]
    )
    return


if __name__ == "__main__":
    app.run()
