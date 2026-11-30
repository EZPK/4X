"""L'économie d'une partie, par fenêtre (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 4 et 8 ; plan détaillé, point 7).

Lit les segments d'une partie par `read_events`, appelle `window_stats` (fenêtres de 10 000 ticks)
et affiche par fenêtre la masse monétaire, sa croissance, l'émission et la destruction par motif.
Il explore aussi les segments avec DuckDB (`connect`), sans calculer lui-même ces grandeurs. Il
n'appelle que des fonctions de `fourx.tools`. Son dossier de partie lui arrive en paramètre :

    uv run marimo edit notebooks/economie.py -- --partie runs/<dossier de partie>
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
    _parametre = mo.cli_args().get("partie")
    partie = Path(str(_parametre)) if _parametre else None
    mo.stop(
        partie is None,
        mo.md("Paramètre manquant : `-- --partie <dossier de partie>`"),
    )
    return (partie,)


@app.cell
def _(mo, partie):
    from fourx.tools.economy import MOTIFS, window_stats
    from fourx.tools.segments import IncompleteRun, read_events

    try:
        evenements = read_events(partie)
    except IncompleteRun as _erreur:
        mo.stop(True, mo.md(f"Partie non lisible (`{_erreur.state.value}`) : `{partie}`"))
    fenetres = window_stats(evenements)
    return MOTIFS, fenetres


@app.cell
def _(MOTIFS, fenetres, mo):
    _lignes = [
        {
            "premier tick": _f.first_tick,
            **{f"émission {_m.value}": _f.issued_by_reason[_i] for _i, _m in enumerate(MOTIFS)},
            **{
                f"destruction {_m.value}": _f.destroyed_by_reason[_i]
                for _i, _m in enumerate(MOTIFS)
            },
            "croissance de la masse monétaire": _f.money_supply_growth,
            "masse monétaire en fin de fenêtre": _f.money_supply_end,
        }
        for _f in fenetres
    ]
    mo.vstack([mo.md("## Économie par fenêtre (`window_stats`)"), mo.ui.table(_lignes)])
    return


@app.cell
def _(mo, partie):
    from fourx.tools.segments import connect

    with connect(partie) as _connexion:
        _lignes = []
        for (_type,) in _connexion.execute("SHOW TABLES").fetchall():
            _nombre, _premier, _dernier = _connexion.execute(
                f'SELECT count(*), min(tick), max(tick) FROM "{_type}"'
            ).fetchone()
            _lignes.append(
                {
                    "type": _type,
                    "nombre": _nombre,
                    "premier tick": _premier,
                    "dernier tick": _dernier,
                }
            )
    mo.vstack([mo.md("## Événements par type (DuckDB, exploration)"), mo.ui.table(_lignes)])
    return


if __name__ == "__main__":
    app.run()
