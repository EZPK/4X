"""Les notebooks affichent les mêmes valeurs que la page, et n'importent du projet que des modules
de `fourx.tools` (docs/designs/niveau-2-m2-observabilite.md, Technical Plan, point 8 ; Goals,
objectif 4 ; plan détaillé, point 10). Ce dossier sera protégé au plan détaillé, point 12 bis."""

import ast
import shutil
from pathlib import Path

import msgspec.json
import pytest

from fourx.tools.homepage import NOTEBOOKS, construire, page_values
from tests.observabilite.aide_page import (
    NOM,
    cles_du_notebook,
    construction_de_test,
    github_de_test,
    maintenant,
    partie_a_la_main,
)

LIENS = {"economie": "economie.html", "parties": "parties.html", "avancement": "avancement.html"}


@pytest.mark.lent
def test_chaque_valeur_de_la_page_figure_dans_son_notebook(tmp_path: Path) -> None:
    generees = tmp_path / "generees"
    generee = partie_a_la_main(generees)
    jouees = tmp_path / "jouees"
    shutil.copytree(generee, jouees / NOM)
    fichier_github = tmp_path / "github.json"
    fichier_github.write_bytes(msgspec.json.encode(github_de_test()))
    fichier_construction = tmp_path / "construction.json"
    fichier_construction.write_bytes(msgspec.json.encode(construction_de_test()))
    sortie = tmp_path / "page"
    construire(sortie, generees, jouees, fichier_github, fichier_construction, maintenant())
    valeurs = page_values(generee, jouees, github_de_test(), construction_de_test())
    assert {c.split("/", 1)[0] for c in valeurs} == set(LIENS)
    notebooks = {
        section: cles_du_notebook((sortie / lien).read_text(encoding="utf-8"))
        for section, lien in LIENS.items()
    }
    for cle, valeur in valeurs.items():
        attendu = "non mesurable" if valeur is None else str(valeur)
        assert notebooks[cle.split("/", 1)[0]].get(cle) == attendu, cle


def test_les_notebooks_n_importent_que_des_modules_de_tools() -> None:
    fichiers = sorted(NOTEBOOKS.glob("*.py"))
    assert [f.name for f in fichiers] == ["avancement.py", "economie.py", "parties.py"]
    for fichier in fichiers:
        modules = set()
        for noeud in ast.walk(ast.parse(fichier.read_text(encoding="utf-8"))):
            if isinstance(noeud, ast.ImportFrom) and noeud.module:
                modules.add(noeud.module)
            elif isinstance(noeud, ast.Import):
                modules.update(alias.name for alias in noeud.names)
        du_projet = {m for m in modules if m == "fourx" or m.startswith("fourx.")}
        assert du_projet, fichier.name
        assert all(m.startswith("fourx.tools.") for m in du_projet), (fichier.name, du_projet)
