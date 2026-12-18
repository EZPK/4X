"""Tests de `.github/scripts/motifs.py` et `.github/scripts/garde.py` (niveau 2 de M0, plan
détaillé, point 26 ; niveau 2 de M2, plan détaillé, point 12)."""

import json
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ETIQUETTE = "fichiers protégés modifiés"


@pytest.fixture
def motifs(charger_script: Callable[[str], ModuleType]) -> ModuleType:
    return charger_script(".github/scripts/motifs.py")


@pytest.fixture
def garde(charger_script: Callable[[str], ModuleType]) -> ModuleType:
    return charger_script(".github/scripts/garde.py")


def evenement(body: str | None = "", etiquettes: list[str] | None = None) -> dict[str, Any]:
    return {"pull_request": {"body": body, "labels": [{"name": nom} for nom in etiquettes or []]}}


@pytest.mark.parametrize(
    ("chemin", "motif", "attendu"),
    [
        ("tests/scenarios/a.feature", "tests/scenarios/**/*.feature", True),
        ("tests/scenarios/x/a.feature", "tests/scenarios/**/*.feature", True),
        ("tests/scenarios/x/y/z/a.feature", "tests/scenarios/**/*.feature", True),
        ("tests/scenarios/a.py", "tests/scenarios/**/*.feature", False),
        (".github/workflows/ci.yml", ".github/**", True),
        (".github", ".github/**", True),
        (".githubx/a", ".github/**", False),
        ("docs/glossaire.md", "docs/*.md", True),
        ("docs/designs/a.md", "docs/*.md", False),
        ("CLAUDE.md", "CLAUDE.md", True),
        ("CLAUDEXmd", "CLAUDE.md", False),
        ("src/CLAUDE.md", "CLAUDE.md", False),
    ],
)
def test_traduction_des_motifs(motifs: ModuleType, chemin: str, motif: str, attendu: bool) -> None:
    assert motifs.correspond(chemin, motif) is attendu


def test_lignes_vides_et_commentaires_ignores(motifs: ModuleType) -> None:
    assert motifs.lire_motifs(["", "  ", "# commentaire", "  a/**  ", "b.txt"]) == ["a/**", "b.txt"]


def test_vraie_liste_des_chemins_proteges(motifs: ModuleType, racine: Path) -> None:
    liste = motifs.lire_fichier_motifs(racine / ".github/chemins-proteges.txt")
    assert len(liste) == 32
    for chemin in (
        "pyproject.toml",
        "uv.lock",
        ".gitignore",
        "setup.cfg",
        "tests/conftest.py",
        "tests/references/rules-1/reference.json",
        "tests/rejeu/test_rejeu.py",
        "tests/economie/bornes.py",
        "tests/core/test_determinisme_statique.py",
        "tests/observabilite/test_recalcul.py",
    ):
        assert motifs.est_couvert(chemin, liste)
    assert not motifs.est_couvert("tests/core/test_step.py", liste)
    assert motifs.est_couvert(".github/workflows/garde.yml", liste)
    assert motifs.est_couvert("tests/scenarios/steps/etapes.py", liste)
    assert not motifs.est_couvert("tests/scenarios/en_attente.txt", liste)
    assert not motifs.est_couvert("src/fourx/core/__init__.py", liste)


def test_plusieurs_objets_et_previous_filename_null(garde: ModuleType) -> None:
    texte = (
        '{"filename": "a.py", "previous_filename": null}\n'
        "\n"
        '{"filename": "b.py", "previous_filename": "c.py"}\n'
    )
    assert garde.lire_fichiers_modifies(texte) == [("a.py", None), ("b.py", "c.py")]


@pytest.mark.parametrize("ligne", ["pas du json", '{"previous_filename": null}', "[1, 2]"])
def test_ligne_invalide(garde: ModuleType, ligne: str) -> None:
    with pytest.raises(garde.ErreurEntree):
        garde.lire_fichiers_modifies(ligne)


def test_chemin_protege_modifie_pose_l_etiquette(garde: ModuleType) -> None:
    resultat = garde.analyser(["CLAUDE.md"], [("CLAUDE.md", None)], evenement("texte"))
    assert resultat["etiquette"] == "poser"
    assert resultat["description"].startswith(garde.DEBUT)
    assert resultat["description"].endswith("\n\ntexte")


def test_chemin_protege_renomme(garde: ModuleType) -> None:
    resultat = garde.analyser(["CLAUDE.md"], [("ailleurs.md", "CLAUDE.md")], evenement())
    assert resultat["etiquette"] == "poser"
    assert "`ailleurs.md`" in resultat["description"]


def test_etiquette_deja_presente_rien(garde: ModuleType) -> None:
    resultat = garde.analyser(["CLAUDE.md"], [("CLAUDE.md", None)], evenement("", [ETIQUETTE]))
    assert resultat["etiquette"] == "rien"


def test_fichier_ordinaire_etiquette_absente_rien(garde: ModuleType) -> None:
    resultat = garde.analyser(["CLAUDE.md"], [("src/a.py", None)], evenement("texte", ["autre"]))
    assert resultat["etiquette"] == "rien"
    assert resultat["description"] == "texte"
    assert resultat["resume"] == "Aucun chemin protégé modifié."
    assert resultat["erreur"] == ""
    assert [e["decision"] for e in resultat["etiquettes"]] == ["rien"] * 4


def test_fichier_ordinaire_etiquette_presente_retirer(garde: ModuleType) -> None:
    resultat = garde.analyser(["CLAUDE.md"], [("src/a.py", None)], evenement("", [ETIQUETTE]))
    assert resultat["etiquette"] == "retirer"


def test_bloc_retire_sans_chemin_protege(garde: ModuleType) -> None:
    ancienne = garde.bloc_des_proteges(["CLAUDE.md"]) + "\n\nrésumé EGM"
    resultat = garde.analyser(["CLAUDE.md"], [("src/a.py", None)], evenement(ancienne))
    assert resultat["description"] == "résumé EGM"


def test_bloc_remplace_jamais_duplique(garde: ModuleType) -> None:
    ancien = garde.bloc_des_proteges(["vieux.md"])
    description = f"{ancien}\n\nrésumé EGM\n\n{ancien}"
    resultat = garde.analyser(["CLAUDE.md"], [("CLAUDE.md", None)], evenement(description))
    assert resultat["description"].count(garde.DEBUT) == 1
    assert resultat["description"].count(garde.FIN) == 1
    assert "vieux.md" not in resultat["description"]
    assert resultat["description"].startswith(garde.DEBUT)
    assert resultat["description"].endswith("résumé EGM\n\n")


@pytest.mark.parametrize("body", [None, ""])
def test_description_vide(garde: ModuleType, body: str | None) -> None:
    resultat = garde.analyser(["CLAUDE.md"], [("CLAUDE.md", None)], evenement(body))
    assert resultat["description"] == garde.bloc_des_proteges(["CLAUDE.md"]) + "\n"
    resultat = garde.analyser(["CLAUDE.md"], [("a.py", None)], evenement(body))
    assert resultat["description"] == ""


def test_nom_hostile_echappe(garde: ModuleType) -> None:
    nom = "docs/adr/a`b\n<!-- garde:fin -->\r.md"
    bloc = garde.bloc_des_proteges([nom])
    assert "`docs/adr/a\\u0060b\\n<!-- garde:fin -->\\r.md`" in bloc
    assert bloc.count("\n") == 4


def test_contenu_du_resume(garde: ModuleType) -> None:
    resultat = garde.analyser(
        ["CLAUDE.md", "docs/**"], [("CLAUDE.md", None), ("docs/a.md", None)], evenement("x")
    )
    assert resultat["resume"] == garde.bloc_des_proteges(["CLAUDE.md", "docs/a.md"])
    assert "- `CLAUDE.md`" in resultat["resume"]
    assert "- `docs/a.md`" in resultat["resume"]


def test_principal_codes_de_sortie(garde: ModuleType, tmp_path: Path) -> None:
    chemins = tmp_path / "chemins.txt"
    chemins.write_text("# liste\nCLAUDE.md\n", encoding="utf-8")
    fichiers = tmp_path / "fichiers.jsonl"
    fichiers.write_text('{"filename": "CLAUDE.md", "previous_filename": null}\n', encoding="utf-8")
    evt = tmp_path / "evenement.json"
    evt.write_text(json.dumps(evenement("texte")), encoding="utf-8")
    sortie = tmp_path / "sortie.json"
    arguments = ["--chemins", str(chemins), "--fichiers", str(fichiers), "--evenement", str(evt)]
    assert garde.principal([*arguments, "--sortie", str(sortie)]) == 0
    assert json.loads(sortie.read_text(encoding="utf-8"))["etiquette"] == "poser"
    evt.write_text('{"push": true}', encoding="utf-8")
    assert garde.principal([*arguments, "--sortie", str(sortie)]) == 2
    fichiers.write_text("cassé\n", encoding="utf-8")
    assert garde.principal([*arguments, "--sortie", str(sortie)]) == 2


REFERENCE = [("tests/references/rules-1/reference.json", None)]
FICHIER_VERSION = "src/fourx/core/version.py"
VERSION_0 = {FICHIER_VERSION: "RULES_REVISION = 0\n"}
VERSION_1 = {FICHIER_VERSION: "RULES_REVISION: int = 1\n"}


def decisions(resultat: dict[str, Any]) -> dict[str, str]:
    return {e["nom"]: e["decision"] for e in resultat["etiquettes"]}


def test_references_modifiees_posent_l_etiquette(garde: ModuleType) -> None:
    resultat = garde.analyser(
        ["tests/references/**"], REFERENCE, evenement(), VERSION_0, VERSION_1, ["rules-1"]
    )
    assert decisions(resultat) == {
        ETIQUETTE: "poser",
        garde.ETIQUETTE_REFERENCES: "poser",
        garde.ETIQUETTE_VERSION: "poser",
        garde.ETIQUETTE_FOURCHETTES: "rien",
    }
    assert resultat["erreur"] == ""


def test_etiquette_references_retiree_sans_references(garde: ModuleType) -> None:
    resultat = garde.analyser([], [("src/a.py", None)], evenement("", [garde.ETIQUETTE_REFERENCES]))
    assert decisions(resultat)[garde.ETIQUETTE_REFERENCES] == "retirer"
    assert resultat["erreur"] == ""


@pytest.mark.parametrize(
    ("base", "tete", "dossiers", "message"),
    [
        (VERSION_0, VERSION_0, ["rules-0"], "doit passer de 0 à 1"),
        (VERSION_0, {FICHIER_VERSION: "RULES_REVISION = 2\n"}, ["rules-2"], "doit passer de 0 à 1"),
        (VERSION_0, VERSION_1, [], "seul dossier rules-1"),
        (VERSION_0, VERSION_1, ["rules-0", "rules-1"], "seul dossier rules-1"),
        ({}, VERSION_1, ["rules-1"], "illisible"),
        ({FICHIER_VERSION: ""}, VERSION_1, ["rules-1"], "illisible"),
        (
            VERSION_0,
            {FICHIER_VERSION: "RULES_REVISION = 1\nRULES_REVISION = 2\n"},
            ["rules-1"],
            "illisible",
        ),
    ],
)
def test_regle_plus_un_refusee(
    garde: ModuleType,
    base: dict[str, str],
    tete: dict[str, str],
    dossiers: list[str],
    message: str,
) -> None:
    resultat = garde.analyser(["tests/references/**"], REFERENCE, evenement(), base, tete, dossiers)
    assert message in resultat["erreur"]
    assert message in resultat["resume"]


def test_lecture_de_la_revision_sans_executer(garde: ModuleType) -> None:
    assert garde.lire_version("x = 1\nRULES_REVISION = 3\n", "RULES_REVISION") == 3
    assert garde.lire_version("RULES_REVISION: int = 4\n", "RULES_REVISION") == 4
    assert garde.lire_version("RULES_REVISION = compute()\n", "RULES_REVISION") is None
    assert garde.lire_version("", "RULES_REVISION") is None


def test_principal_avec_les_fichiers_de_la_tete(garde: ModuleType, tmp_path: Path) -> None:
    chemins = tmp_path / "chemins.txt"
    chemins.write_text("tests/references/**\n", encoding="utf-8")
    fichiers = tmp_path / "fichiers.jsonl"
    fichiers.write_text(
        '{"filename": "tests/references/rules-1/reference.json", "previous_filename": null}\n',
        encoding="utf-8",
    )
    evt = tmp_path / "evenement.json"
    evt.write_text(json.dumps(evenement()), encoding="utf-8")
    base = tmp_path / "versions-base"
    tete = tmp_path / "versions-tete"
    for dossier in (base, tete):
        (dossier / FICHIER_VERSION).parent.mkdir(parents=True)
        (dossier / FICHIER_VERSION).write_text("RULES_REVISION = 0\n", encoding="utf-8")
    refs = tmp_path / "refs.txt"
    refs.write_text("rules-0\n", encoding="utf-8")
    sortie = tmp_path / "sortie.json"
    arguments = [
        "--chemins",
        str(chemins),
        "--fichiers",
        str(fichiers),
        "--evenement",
        str(evt),
        "--sortie",
        str(sortie),
        "--versions-base",
        str(base),
        "--versions-tete",
        str(tete),
        "--references-tete",
        str(refs),
    ]
    assert garde.principal(arguments) == 0
    assert "doit passer de 0 à 1" in json.loads(sortie.read_text(encoding="utf-8"))["erreur"]


# --- Versions changées et fourchettes changées (niveau 2 de M2, plan détaillé, point 12)

POLITIQUE = "src/fourx/policies/scripted_miner.py"
PANNEAU = "src/fourx/tools/generated_game.py"


def textes(**valeurs: int) -> dict[str, str]:
    """Les cinq fichiers des versions, aux valeurs données (0 par défaut)."""
    noms = {
        FICHIER_VERSION: "RULES_REVISION",
        POLITIQUE: "POLICY_VERSION",
        "src/fourx/schema/events.py": "EVENT_SCHEMA_VERSION",
        PANNEAU: "PANEL_REVISION",
        "src/fourx/policies/hauler.py": "HAULER_POLICY_VERSION",
    }
    return {chemin: f"{nom} = {valeurs.get(nom, 0)}\n" for chemin, nom in noms.items()}


def test_version_changee_pose_l_etiquette_et_le_bloc(garde: ModuleType) -> None:
    resultat = garde.analyser(
        [], [("src/a.py", None)], evenement("résumé"), textes(), textes(PANEL_REVISION=1)
    )
    assert decisions(resultat)[garde.ETIQUETTE_VERSION] == "poser"
    bloc = garde.bloc_des_versions([("PANEL_REVISION", 0, 1)])
    assert resultat["description"] == f"{bloc}\n\nrésumé"
    assert "- `PANEL_REVISION` : 0 → 1" in bloc
    assert garde.RENVOI_PANNEAU == "L'écart est dans le résumé de la tâche panneau."
    assert bloc.startswith(garde.DEBUT_VERSIONS) and bloc.endswith(garde.FIN_VERSIONS)
    assert bloc in resultat["resume"]


def test_bloc_des_versions_apres_celui_des_chemins_proteges(garde: ModuleType) -> None:
    resultat = garde.analyser(
        ["src/**"],
        [(POLITIQUE, None)],
        evenement("résumé"),
        textes(),
        textes(POLICY_VERSION=3, RULES_REVISION=2),
    )
    proteges = garde.bloc_des_proteges([POLITIQUE])
    versions = garde.bloc_des_versions([("RULES_REVISION", 0, 2), ("POLICY_VERSION", 0, 3)])
    assert resultat["description"] == f"{proteges}\n\n{versions}\n\nrésumé"


def test_bloc_des_versions_remplace_jamais_duplique(garde: ModuleType) -> None:
    ancien = garde.bloc_des_versions([("POLICY_VERSION", 1, 2)])
    description = f"{ancien}\n\nrésumé\n\n{ancien}"
    resultat = garde.analyser(
        [], [("src/a.py", None)], evenement(description), textes(), textes(PANEL_REVISION=1)
    )
    assert resultat["description"].count(garde.DEBUT_VERSIONS) == 1
    assert "POLICY_VERSION" not in resultat["description"]
    assert "PANEL_REVISION" in resultat["description"]


def test_aucune_version_changee_retire_l_etiquette_et_le_bloc(garde: ModuleType) -> None:
    ancien = garde.bloc_des_versions([("PANEL_REVISION", 0, 1)])
    resultat = garde.analyser(
        [],
        [("src/a.py", None)],
        evenement(f"{ancien}\n\nrésumé", [garde.ETIQUETTE_VERSION]),
        textes(PANEL_REVISION=1),
        textes(PANEL_REVISION=1),
    )
    assert decisions(resultat)[garde.ETIQUETTE_VERSION] == "retirer"
    assert resultat["description"] == "résumé"
    assert "Versions changées" not in resultat["resume"]


def test_version_illisible_d_un_cote_est_un_changement(garde: ModuleType) -> None:
    tete = textes() | {PANNEAU: "PANEL_REVISION = calcul()\n<!-- garde-versions:fin -->\n"}
    resultat = garde.analyser([], [("src/a.py", None)], evenement(), textes(), tete)
    assert decisions(resultat)[garde.ETIQUETTE_VERSION] == "poser"
    assert "- `PANEL_REVISION` : 0 → illisible" in resultat["description"]
    assert "calcul" not in resultat["description"]
    assert resultat["description"].count(garde.FIN_VERSIONS) == 1


def test_sans_fichiers_des_versions_aucun_changement(garde: ModuleType) -> None:
    resultat = garde.analyser([], [("src/a.py", None)], evenement())
    assert decisions(resultat)[garde.ETIQUETTE_VERSION] == "rien"


@pytest.mark.parametrize(
    "fichier", [("src/fourx/tools/ranges.py", None), ("ailleurs.py", "src/fourx/tools/ranges.py")]
)
def test_fourchettes_changees(garde: ModuleType, fichier: tuple[str, str | None]) -> None:
    resultat = garde.analyser([], [fichier], evenement())
    assert decisions(resultat)[garde.ETIQUETTE_FOURCHETTES] == "poser"


def test_fourchettes_inchangees_retire_l_etiquette(garde: ModuleType) -> None:
    resultat = garde.analyser(
        [], [("src/fourx/tools/metrics.py", None)], evenement("", [garde.ETIQUETTE_FOURCHETTES])
    )
    assert decisions(resultat)[garde.ETIQUETTE_FOURCHETTES] == "retirer"


def test_la_version_du_transporteur_pose_l_etiquette(garde: ModuleType) -> None:
    """Niveau 2 de J1, point 8 nonies : la cinquième version suivie, sous son nom."""
    resultat = garde.analyser(
        [], [("src/a.py", None)], evenement("résumé"), textes(), textes(HAULER_POLICY_VERSION=1)
    )
    assert decisions(resultat)[garde.ETIQUETTE_VERSION] == "poser"
    assert "- `HAULER_POLICY_VERSION` : 0 → 1" in resultat["description"]


def test_principal_lit_les_dossiers_des_versions(garde: ModuleType, tmp_path: Path) -> None:
    chemins = tmp_path / "chemins.txt"
    chemins.write_text("CLAUDE.md\n", encoding="utf-8")
    fichiers = tmp_path / "fichiers.jsonl"
    fichiers.write_text('{"filename": "src/a.py", "previous_filename": null}\n', encoding="utf-8")
    evt = tmp_path / "evenement.json"
    evt.write_text(json.dumps(evenement()), encoding="utf-8")
    for dossier, valeur in (("versions-base", 0), ("versions-tete", 5)):
        for chemin, texte in textes(POLICY_VERSION=valeur).items():
            (tmp_path / dossier / chemin).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / dossier / chemin).write_text(texte, encoding="utf-8")
    sortie = tmp_path / "sortie.json"
    arguments = ["--chemins", str(chemins), "--fichiers", str(fichiers), "--evenement", str(evt)]
    arguments += ["--sortie", str(sortie), "--versions-base", str(tmp_path / "versions-base")]
    arguments += ["--versions-tete", str(tmp_path / "versions-tete")]
    assert garde.principal(arguments) == 0
    resultat = json.loads(sortie.read_text(encoding="utf-8"))
    assert "- `POLICY_VERSION` : 0 → 5" in resultat["description"]
