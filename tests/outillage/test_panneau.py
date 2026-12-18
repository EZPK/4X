"""Tests de `.github/scripts/panneau.py` (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 7 et 13 ; plan détaillé, point 12) : la règle de sortie, cas par cas."""

import json
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

NOMS = {
    "src/fourx/core/version.py": "RULES_REVISION",
    "src/fourx/policies/scripted_miner.py": "POLICY_VERSION",
    "src/fourx/schema/events.py": "EVENT_SCHEMA_VERSION",
    "src/fourx/tools/generated_game.py": "PANEL_REVISION",
    "src/fourx/policies/hauler.py": "HAULER_POLICY_VERSION",
}
GRANDEURS = {
    "1/destroyed": 17,
    "1/inequality": 0,
    "1/issued": 120,
    "1/money_supply": 103,
    "1/velocity": 165,
    "10001/destroyed": 30,
    "10001/inequality": 223,
    "10001/issued": 300,
    "10001/money_supply": 373,
    "10001/velocity": 80,
    "partie/destroyed": 47,
    "partie/inequality": 223,
    "partie/issued": 420,
    "partie/money_supply": 373,
    "partie/velocity": None,
}


@pytest.fixture
def panneau(charger_script: Callable[[str], ModuleType]) -> ModuleType:
    return charger_script(".github/scripts/panneau.py")


def code(dossier: Path, **valeurs: int | None) -> Path:
    """Une racine de code avec les cinq fichiers des versions ; `None` omet la constante."""
    for chemin, nom in NOMS.items():
        fichier = dossier / chemin
        fichier.parent.mkdir(parents=True, exist_ok=True)
        valeur = valeurs.get(nom, 1)
        fichier.write_text("" if valeur is None else f"{nom} = {valeur}\n", encoding="utf-8")
    return dossier


def partie(
    dossier: Path,
    grandeurs: dict[str, Any] | None = None,
    violations: list[dict[str, Any]] | None = None,
    sans: str = "",
) -> Path:
    dossier.mkdir(parents=True)
    if sans != "grandeurs":
        contenu = GRANDEURS if grandeurs is None else grandeurs
        (dossier / "grandeurs.json").write_text(json.dumps(contenu), encoding="utf-8")
    if sans != "invariants":
        lignes = "".join(json.dumps(v) + "\n" for v in violations or [])
        (dossier / "invariants.jsonl").write_text(lignes, encoding="utf-8")
    return dossier


def lancer(
    panneau: ModuleType,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    branche: dict[str, Any] | None = None,
    violations: list[dict[str, Any]] | None = None,
    versions_branche: dict[str, int | None] | None = None,
    versions_main: dict[str, int | None] | None = None,
    sans_main: str = "",
    sans_branche: str = "",
) -> tuple[int, str, str]:
    arguments = [
        partie(tmp_path / "partie-main", sans=sans_main),
        partie(tmp_path / "partie-branche", branche, violations, sans_branche),
        code(tmp_path / "code-main", **(versions_main or {})),
        code(tmp_path / "code-branche", **(versions_branche or {})),
    ]
    resultat = panneau.principal([str(a) for a in arguments])
    sortie = capsys.readouterr()
    return resultat, sortie.out, sortie.err


def test_grandeurs_identiques(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    resultat, sortie, _ = lancer(panneau, tmp_path, capsys)
    assert resultat == 0
    assert "Aucune version changée." in sortie
    assert "Aucune fenêtre en écart." in sortie
    assert "| `money_supply` | 373 | 373 | — |" in sortie
    assert "| `velocity` | non mesurable | non mesurable | — |" in sortie
    assert sortie.rstrip().endswith("**Résultat :** grandeurs identiques")


def test_partie_entiere_dans_l_ordre_du_document(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _, sortie, _ = lancer(panneau, tmp_path, capsys)
    positions = [
        sortie.index(f"| `{g}` |")
        for g in ("money_supply", "issued", "destroyed", "inequality", "velocity")
    ]
    assert positions == sorted(positions)


def test_ecart_sur_une_seule_fenetre_sans_version(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    branche = GRANDEURS | {"10001/issued": 312}
    resultat, sortie, _ = lancer(panneau, tmp_path, capsys, branche)
    assert resultat == 1
    assert panneau.SANS_VERSION == "grandeurs différentes sans changement de version"
    assert f"**Résultat :** {panneau.SANS_VERSION}" in sortie
    assert "| `10001/issued` | 300 | 312 | +12 |" in sortie
    assert "`1/issued`" not in sortie
    assert "| `issued` | 420 | 420 | — |" in sortie


def test_cle_presente_d_un_seul_cote(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    branche = GRANDEURS | {"20001/issued": 5}
    resultat, sortie, _ = lancer(panneau, tmp_path, capsys, branche)
    assert resultat == 1
    assert "| `20001/issued` | absente | 5 | clé d'un seul côté |" in sortie


def test_cle_manquante_cote_branche(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    branche = {k: v for k, v in GRANDEURS.items() if k != "partie/velocity"}
    resultat, sortie, _ = lancer(panneau, tmp_path, capsys, branche)
    assert resultat == 1
    assert "| `velocity` | non mesurable | absente | clé d'un seul côté |" in sortie


def test_mesurable_d_un_seul_cote(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    branche = GRANDEURS | {"partie/velocity": 7}
    resultat, sortie, _ = lancer(panneau, tmp_path, capsys, branche)
    assert resultat == 1
    assert "| `velocity` | non mesurable | 7 | mesurable d'un seul côté |" in sortie


def test_version_changee_ecart_affiche_et_reussite(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    branche = GRANDEURS | {"partie/money_supply": 300}
    resultat, sortie, _ = lancer(
        panneau, tmp_path, capsys, branche, versions_branche={"PANEL_REVISION": 2}
    )
    assert resultat == 0
    assert sortie.index("**Versions changées :**") < sortie.index("### Partie entière")
    assert "- `PANEL_REVISION` : 1 → 2" in sortie
    assert "| `money_supply` | 373 | 300 | -73 |" in sortie
    assert "écart annoncé" in sortie


def test_version_changee_sans_ecart(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    resultat, sortie, _ = lancer(panneau, tmp_path, capsys, versions_branche={"POLICY_VERSION": 3})
    assert resultat == 0
    assert "- `POLICY_VERSION` : 1 → 3" in sortie


def test_la_version_du_transporteur_annonce_l_ecart(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Niveau 2 de J1, point 8 nonies : la cinquième version suivie suffit à annoncer un écart."""
    branche = GRANDEURS | {"partie/money_supply": 300}
    resultat, sortie, _ = lancer(
        panneau, tmp_path, capsys, branche, versions_branche={"HAULER_POLICY_VERSION": 2}
    )
    assert resultat == 0
    assert "- `HAULER_POLICY_VERSION` : 1 → 2" in sortie
    assert "écart annoncé" in sortie


@pytest.mark.parametrize("versions", [{}, {"PANEL_REVISION": 2}])
def test_violation_d_invariant_echoue_quelles_que_soient_les_versions(
    panneau: ModuleType,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    versions: dict[str, int | None],
) -> None:
    violations = [{"invariant": 2, "tick": 1234, "detail": "somme `|` des soldes\nfausse"}]
    resultat, sortie, _ = lancer(
        panneau, tmp_path, capsys, violations=violations, versions_branche=versions
    )
    assert resultat == 1
    assert panneau.VIOLATION == "violation d'invariant dans la partie de la branche"
    assert f"**Résultat :** {panneau.VIOLATION}" in sortie
    assert "- invariant 2, tick 1234 : `somme \\u0060\\|\\u0060 des soldes\\nfausse`" in sortie


def test_violation_l_emporte_sur_un_ecart(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    violations = [{"invariant": 1, "tick": 5, "detail": "x"}]
    branche = GRANDEURS | {"1/issued": 1}
    resultat, sortie, _ = lancer(panneau, tmp_path, capsys, branche, violations)
    assert resultat == 1
    assert f"**Résultat :** {panneau.VIOLATION}" in sortie


def test_cle_hostile_echappee(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    branche = GRANDEURS | {"partie/a`|b\n## titre": 1}
    _, sortie, _ = lancer(panneau, tmp_path, capsys, branche)
    assert "| `a\\u0060\\|b\\n## titre` |" in sortie
    assert "\n## titre" not in sortie


@pytest.mark.parametrize(
    ("options", "message"),
    [
        ({"sans_main": "grandeurs"}, "partie-main/grandeurs.json illisible"),
        ({"sans_branche": "grandeurs"}, "partie-branche/grandeurs.json illisible"),
        ({"sans_branche": "invariants"}, "invariants.jsonl illisible"),
        ({"versions_main": {"POLICY_VERSION": None}}, "introuvable côté main : POLICY_VERSION"),
        (
            {"versions_branche": {"RULES_REVISION": None, "PANEL_REVISION": None}},
            "introuvable côté branche : RULES_REVISION, PANEL_REVISION",
        ),
        ({"branche": ["pas", "un objet"]}, "valeurs entières ou null"),
        ({"branche": {"1/issued": 1.5}}, "valeurs entières ou null"),
        ({"branche": {"1/issued": True}}, "valeurs entières ou null"),
        ({"branche": {"1/issued": "3"}}, "valeurs entières ou null"),
        ({"violations": [{"invariant": 1, "tick": "5", "detail": "x"}]}, "mal formée"),
        ({"violations": [{"invariant": 1, "tick": 5}]}, "mal formée"),
    ],
)
def test_entree_manquante_ou_illisible(
    panneau: ModuleType,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    options: dict[str, Any],
    message: str,
) -> None:
    resultat, sortie, erreur = lancer(panneau, tmp_path, capsys, **options)
    assert resultat == 2
    assert message in erreur
    assert sortie == ""


def test_invariants_json_invalide(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    branche = partie(tmp_path / "partie-branche")
    (branche / "invariants.jsonl").write_text("\n{cassé\n", encoding="utf-8")
    arguments = [
        partie(tmp_path / "partie-main"),
        branche,
        code(tmp_path / "m"),
        code(tmp_path / "b"),
    ]
    assert panneau.principal([str(a) for a in arguments]) == 2
    assert "ligne 2 : JSON invalide" in capsys.readouterr().err


def test_grandeurs_json_invalide(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    main = partie(tmp_path / "partie-main")
    (main / "grandeurs.json").write_text("{", encoding="utf-8")
    arguments = [
        main,
        partie(tmp_path / "partie-branche"),
        code(tmp_path / "m"),
        code(tmp_path / "b"),
    ]
    assert panneau.principal([str(a) for a in arguments]) == 2


def test_nombre_d_arguments(panneau: ModuleType, capsys: pytest.CaptureFixture[str]) -> None:
    assert panneau.principal(["a", "b", "c"]) == 2
    assert "usage" in capsys.readouterr().err


def test_entier_trop_grand_dans_grandeurs_json(
    panneau: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    branche = partie(tmp_path / "partie-branche")
    (branche / "grandeurs.json").write_text(
        '{"partie/issued": ' + "9" * 5000 + "}", encoding="utf-8"
    )
    arguments = [
        partie(tmp_path / "partie-main"),
        branche,
        code(tmp_path / "m"),
        code(tmp_path / "b"),
    ]
    assert panneau.principal([str(a) for a in arguments]) == 2
    assert "illisible" in capsys.readouterr().err
