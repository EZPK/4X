"""Les parties jouées (docs/designs/niveau-2-m2-observabilite.md, Technical Plan, points 3, 4 et 8 ;
plan détaillé, point 10).

Liste les parties jouées d'une racine, avec leurs métadonnées et leur état, et affiche les
métriques des parties complètes, par les mêmes fonctions que la page d'accueil. Il n'appelle que
des fonctions de `fourx.tools`. Sa racine lui arrive en paramètre :

    uv run marimo edit notebooks/parties.py -- --parties .worktrees/stable/runs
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
    _parametre = mo.cli_args().get("parties")
    racine = Path(str(_parametre)) if _parametre else None
    mo.stop(racine is None, mo.md("Paramètre manquant : `-- --parties <racine des parties>`"))
    return (racine,)


@app.cell
def _(mo, racine):
    from fourx.tools.homepage import ETATS, date_du_dossier, played_runs
    from fourx.tools.segments import run_info, run_state

    _lignes = []
    for _partie in played_runs(racine):
        _info = run_info(_partie)
        _lignes.append(
            {
                "partie": date_du_dossier(_partie),
                "graine": _info.seed,
                "dernier tick": _info.last_tick,
                "état": ETATS[run_state(_partie)],
            }
        )
    mo.vstack([mo.md("## Parties jouées"), mo.ui.table(_lignes) if _lignes else mo.md("Aucune.")])
    return


@app.cell
def _(mo, racine):
    from fourx.tools.homepage import played_values, values_html

    mo.vstack(
        [
            mo.md("## Métriques des parties complètes (même calcul que la page)"),
            mo.Html(values_html(played_values(racine))),
        ]
    )
    return


if __name__ == "__main__":
    app.run()
