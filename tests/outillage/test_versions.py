"""Tests de `.github/scripts/versions.py` (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 7 et 13 ; plan détaillé, point 12)."""

from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import pytest


@pytest.fixture
def versions(charger_script: Callable[[str], ModuleType]) -> ModuleType:
    return charger_script(".github/scripts/versions.py")


@pytest.mark.parametrize(
    ("texte", "attendu"),
    [
        ("NOM = 3\n", 3),
        ("NOM: int = 4\n", 4),
        ("NOM:int=5", 5),
        ('"""doc"""\nx = 1\nNOM = 12  \n', 12),
    ],
)
def test_les_deux_formes(versions: ModuleType, texte: str, attendu: int) -> None:
    assert versions.lire_version(texte, "NOM") == attendu


@pytest.mark.parametrize(
    "texte",
    [
        "",
        "AUTRE = 1\n",
        "NOM = 1\nNOM = 1\n",
        "NOM = calcul()\n",
        "NOM = -1\n",
        "  NOM = 1\n",
        "NOM = 1  # commentaire\n",
        "PREFIXE_NOM = 1\n",
        "NOM_SUFFIXE = 1\n",
        "NOM\n= 3\n",
        "NOM =\n3\n",
        "NOM = \u0663\n",
        "NOM = 1234567890123456789\n",
        "NOM = " + "9" * 5000 + "\n",
    ],
)
def test_constante_absente_en_double_ou_illisible(versions: ModuleType, texte: str) -> None:
    assert versions.lire_version(texte, "NOM") is None


def test_dix_huit_chiffres_au_plus(versions: ModuleType) -> None:
    assert versions.lire_version("NOM = 123456789012345678\n", "NOM") == 123456789012345678


def test_fichier_qui_n_est_pas_en_utf8(versions: ModuleType, tmp_path: Path) -> None:
    chemin = tmp_path / "src/fourx/core/version.py"
    chemin.parent.mkdir(parents=True)
    chemin.write_bytes(b"\xff\xfe\nRULES_REVISION = 2\n")
    assert versions.lire_versions(versions.lire_textes(tmp_path))["RULES_REVISION"] == 2


def test_le_nom_n_est_pas_une_expression(versions: ModuleType) -> None:
    assert versions.lire_version("AXB = 1\n", "A.B") is None


def test_les_cinq_versions(versions: ModuleType) -> None:
    assert versions.VERSIONS == (
        ("src/fourx/core/version.py", "RULES_REVISION"),
        ("src/fourx/policies/scripted_miner.py", "POLICY_VERSION"),
        ("src/fourx/schema/events.py", "EVENT_SCHEMA_VERSION"),
        ("src/fourx/tools/generated_game.py", "PANEL_REVISION"),
        ("src/fourx/policies/hauler.py", "HAULER_POLICY_VERSION"),
    )


def test_les_vraies_versions_sont_lisibles(versions: ModuleType, racine: Path) -> None:
    lues = versions.lire_versions(versions.lire_textes(racine))
    assert set(lues) == {nom for _, nom in versions.VERSIONS}
    assert all(isinstance(valeur, int) for valeur in lues.values())


def test_fichier_absent(versions: ModuleType, tmp_path: Path) -> None:
    textes = versions.lire_textes(tmp_path)
    assert textes == {chemin: "" for chemin, _ in versions.VERSIONS}
    assert set(versions.lire_versions(textes).values()) == {None}


def test_option_chemins(versions: ModuleType, capsys: pytest.CaptureFixture[str]) -> None:
    assert versions.principal(["--chemins"]) == 0
    assert capsys.readouterr().out.splitlines() == [c for c, _ in versions.VERSIONS]
