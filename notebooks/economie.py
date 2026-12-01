"""L'économie d'une partie, par fenêtre (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 4 à 8 ; plan détaillé, points 7 et 8).

Affiche les métriques d'une partie par fenêtre et sur la partie entière (`compute`, par
`run_metrics`), les fourchettes de la partie générée et les violations d'invariants écrites dans
`invariants.jsonl`. Il explore aussi les segments avec DuckDB (`connect`), sans calculer lui-même
ces grandeurs. Il n'appelle que des fonctions de `fourx.tools`. Son dossier de partie lui arrive
en paramètre :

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
    from fourx.tools.economy import MOTIFS
    from fourx.tools.metrics import run_metrics
    from fourx.tools.ranges import FENETRE
    from fourx.tools.segments import IncompleteRun

    try:
        metriques = run_metrics(partie)
    except IncompleteRun as _erreur:
        mo.stop(True, mo.md(f"Partie non lisible (`{_erreur.state.value}`) : `{partie}`"))
    return FENETRE, MOTIFS, metriques


@app.cell
def _(FENETRE, MOTIFS, metriques, mo):
    def _ligne(_nom, _m):
        return {
            "fenêtre": _nom,
            "masse monétaire": _m.money_supply,
            "croissance de la masse": _m.money_supply_growth,
            **{f"émission {_r.value}": _m.issued_by_reason[_i] for _i, _r in enumerate(MOTIFS)},
            **{
                f"destruction {_r.value}": _m.destroyed_by_reason[_i]
                for _i, _r in enumerate(MOTIFS)
            },
            "écart destruction-taxes": _m.destruction_tax_gap,
            "indice de prix (‰)": _m.price_index,
            "vitesse de circulation (‰)": _m.velocity,
            "argent inactif (‰)": _m.idle_share,
            "inégalité (‰)": _m.inequality,
        }

    _lignes = [
        _ligne(f"{_f.first_tick}-{_f.first_tick + FENETRE - 1}", _f) for _f in metriques.windows
    ]
    _lignes.append(_ligne("partie entière", metriques.whole))
    mo.vstack(
        [
            mo.md("## Métriques (`compute`) ; vide = non mesurable"),
            mo.ui.table(_lignes),
        ]
    )
    return


@app.cell
def _(mo, partie):
    from fourx.tools.homepage import economy_values, values_html

    mo.vstack(
        [
            mo.md("## Valeurs de la page d'accueil (même calcul que la page)"),
            mo.Html(values_html(economy_values(partie))),
        ]
    )
    return


@app.cell
def _(mo):
    from fourx.tools.status import generated_game_ranges

    _fourchettes = generated_game_ranges()
    _lignes = [
        {"métrique": _nom, "minimum": _bornes[0], "maximum": _bornes[1]}
        for _nom, _bornes in (
            (_champ, getattr(_fourchettes, _champ)) for _champ in _fourchettes.__struct_fields__
        )
    ]
    mo.vstack(
        [
            mo.md("## Fourchettes de la partie générée (`metric_ranges`)"),
            mo.ui.table(_lignes),
        ]
    )
    return


@app.cell
def _(mo, partie):
    from fourx.tools.invariants import read_violations

    _violations = read_violations(partie)
    if _violations is None:
        _contenu = mo.md("`invariants.jsonl` absent : invariants non vérifiables.")
    elif not _violations:
        _contenu = mo.md("Aucune violation.")
    else:
        _contenu = mo.ui.table(
            [
                {"invariant": _v.invariant, "tick": _v.tick, "détail": _v.detail}
                for _v in _violations
            ]
        )
    mo.vstack([mo.md("## Violations d'invariants (`invariants.jsonl`)"), _contenu])
    return


@app.cell
def _(mo, partie):
    from fourx.tools.segments import IncompleteRun as _Illisible
    from fourx.tools.segments import connect

    _lignes = []
    try:
        with connect(partie) as _connexion:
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
    except _Illisible as _erreur:
        _lignes = [{"type": f"partie non lisible : {_erreur.state.value}"}]
    mo.vstack([mo.md("## Événements par type (DuckDB, exploration)"), mo.ui.table(_lignes)])
    return


if __name__ == "__main__":
    app.run()
