"""Tests de `.github/scripts/panneau_local.py` (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, point 7 ; plan détaillé, point 12), sur un petit dépôt git de test, avec des
commandes injectées : aucune vraie partie. La comparaison est le vrai `panneau.py`, lancé depuis
la base."""

import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import pytest

IDENTITE = ["-c", "user.name=test", "-c", "user.email=test@example.invalid"]
NOMS = {
    "src/fourx/core/version.py": "RULES_REVISION",
    "src/fourx/policies/scripted_miner.py": "POLICY_VERSION",
    "src/fourx/schema/events.py": "EVENT_SCHEMA_VERSION",
    "src/fourx/tools/generated_game.py": "PANEL_REVISION",
    "src/fourx/policies/hauler.py": "HAULER_POLICY_VERSION",
}
# Fausse partie générée : écrit grandeurs.json avec la valeur de valeur.txt, note
# PYTHONHASHSEED, attend que l'autre côté ait démarré (les deux parties tournent en même temps),
# bavarde sur sa sortie, puis affiche le dossier de la partie en dernière ligne.
JOUER = """#!/bin/sh
set -eu
parties="$1"
rendez_vous="$2"
journal="$3"
cote=$(basename "$parties")
echo "$cote PYTHONHASHSEED=$PYTHONHASHSEED" >> "$journal"
touch "$rendez_vous/$cote"
attente=0
while [ "$(ls "$rendez_vous" | wc -l)" -lt 2 ]; do
  attente=$((attente + 1))
  [ "$attente" -lt 100 ] || { echo "l'autre côté n'a pas démarré" >&2; exit 1; }
  sleep 0.1
done
mkdir -p "$parties/p"
printf '{"partie/issued": %s}' "$(cat valeur.txt)" > "$parties/p/grandeurs.json"
: > "$parties/p/invariants.jsonl"
echo "bavardage de la partie"
echo "$parties/p"
"""


@pytest.fixture
def panneau_local(charger_script: Callable[[str], ModuleType]) -> ModuleType:
    return charger_script(".github/scripts/panneau_local.py")


def git(depot: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", *IDENTITE, *arguments], cwd=depot, check=True, capture_output=True, text=True
    ).stdout.strip()


def ecrire_versions(depot: Path, **valeurs: int) -> None:
    for chemin, nom in NOMS.items():
        (depot / chemin).parent.mkdir(parents=True, exist_ok=True)
        (depot / chemin).write_text(f"{nom} = {valeurs.get(nom, 1)}\n", encoding="utf-8")


@pytest.fixture
def depot(tmp_path: Path, racine: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Un dépôt de test : la base (premier commit), dans laquelle on se place."""
    dossier = tmp_path / "depot"
    (dossier / ".github" / "scripts").mkdir(parents=True)
    for script in ("panneau.py", "versions.py"):
        shutil.copy(racine / ".github" / "scripts" / script, dossier / ".github" / "scripts")
    ecrire_versions(dossier)
    (dossier / "jouer.sh").write_text(JOUER, encoding="utf-8")
    (dossier / "valeur.txt").write_text("100\n", encoding="utf-8")
    git(dossier, "init", "--quiet", "--initial-branch", "main")
    git(dossier, "add", "--all")
    git(dossier, "commit", "--quiet", "--message", "base")
    monkeypatch.chdir(dossier)
    return dossier


def commandes(tmp_path: Path, panneau_local: ModuleType, **changees: str) -> dict[str, str]:
    rendez_vous = tmp_path / "rendez-vous"
    rendez_vous.mkdir(exist_ok=True)
    journal = tmp_path / "journal"
    par_defaut: dict[str, str] = panneau_local.COMMANDES
    return par_defaut | {
        "installer": f"echo installer >> {journal}",
        "jouer": f"sh jouer.sh {{parties}} {rendez_vous} {journal}",
        **changees,
    }


def branche(depot: Path, valeur: int, **versions: int) -> None:
    (depot / "valeur.txt").write_text(f"{valeur}\n", encoding="utf-8")
    ecrire_versions(depot, **versions)
    git(depot, "commit", "--quiet", "--all", "--message", "branche")


def worktrees(depot: Path) -> int:
    return git(depot, "worktree", "list", "--porcelain").count("worktree ")


def test_grandeurs_identiques(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    base = git(depot, "rev-parse", "HEAD")
    assert panneau_local.main(["--base", base], commandes(tmp_path, panneau_local)) == 0
    sortie = capsys.readouterr()
    assert sortie.out.startswith("## Panneau de métriques")
    assert "**Résultat :** grandeurs identiques" in sortie.out
    assert "bavardage" not in sortie.out + sortie.err
    assert worktrees(depot) == 1
    assert sorted((tmp_path / "journal").read_text(encoding="utf-8").splitlines()) == [
        "installer",
        "parties-branche PYTHONHASHSEED=0",
        "parties-main PYTHONHASHSEED=0",
    ]


def test_ecart_sans_version(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    base = git(depot, "rev-parse", "HEAD")
    branche(depot, 104)
    assert panneau_local.main(["--base", base], commandes(tmp_path, panneau_local)) == 1
    sortie = capsys.readouterr().out
    assert "| `issued` | 100 | 104 | +4 |" in sortie
    assert "grandeurs différentes sans changement de version" in sortie
    assert worktrees(depot) == 1


def test_ecart_avec_version_changee(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    base = git(depot, "rev-parse", "HEAD")
    branche(depot, 104, PANEL_REVISION=2)
    assert panneau_local.main(["--base", base], commandes(tmp_path, panneau_local)) == 0
    assert "- `PANEL_REVISION` : 1 → 2" in capsys.readouterr().out


def test_ecart_avec_la_version_du_transporteur(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Niveau 2 de J1, point 8 nonies : la cinquième version, lue des deux côtés."""
    base = git(depot, "rev-parse", "HEAD")
    branche(depot, 104, HAULER_POLICY_VERSION=2)
    assert panneau_local.main(["--base", base], commandes(tmp_path, panneau_local)) == 0
    assert "- `HAULER_POLICY_VERSION` : 1 → 2" in capsys.readouterr().out


def test_installation_en_echec(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    base = git(depot, "rev-parse", "HEAD")
    injectees = commandes(tmp_path, panneau_local, installer="echo verrou faux >&2; exit 3")
    assert panneau_local.main(["--base", base], injectees) == 2
    sortie = capsys.readouterr()
    assert sortie.out == ""
    assert "l'installation de la base a échoué" in sortie.err
    assert "verrou faux" in sortie.err
    assert worktrees(depot) == 1


def test_partie_en_echec(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    base = git(depot, "rev-parse", "HEAD")
    (depot / "jouer.sh").write_text(
        'touch "$2/$(basename "$1")"\necho panne de la branche >&2\nexit 1\n', encoding="utf-8"
    )
    git(depot, "commit", "--quiet", "--all", "--message", "branche cassée")
    jouer = "sh jouer.sh {parties} " + str(tmp_path / "rendez-vous") + " " + str(tmp_path / "j")
    injectees = commandes(tmp_path, panneau_local, jouer=jouer)
    assert panneau_local.main(["--base", base], injectees) == 2
    sortie = capsys.readouterr()
    assert sortie.out == ""
    assert "la partie générée côté branche a échoué" in sortie.err
    assert "panne de la branche" in sortie.err
    assert "côté main" not in sortie.err
    assert worktrees(depot) == 1


def test_worktree_sale_retire(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Le vrai `uv sync` crée `.venv` dans le worktree : un fichier ignoré et un fichier non
    suivi n'empêchent pas son retrait."""
    (depot / ".gitignore").write_text(".venv/\n", encoding="utf-8")
    git(depot, "add", ".gitignore")
    git(depot, "commit", "--quiet", "--message", "gitignore")
    base = git(depot, "rev-parse", "HEAD")
    installer = "mkdir -p .venv && touch .venv/ignore non-suivi"
    injectees = commandes(tmp_path, panneau_local, installer=installer)
    assert panneau_local.main(["--base", base], injectees) == 0
    assert worktrees(depot) == 1


def test_retrait_en_echec_garde_le_code_de_la_comparaison(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    base = git(depot, "rev-parse", "HEAD")
    comparer = "rm -rf {code_main} && git -C {code_branche} worktree prune; echo panneau; exit 1"
    injectees = commandes(tmp_path, panneau_local, comparer=comparer)
    assert panneau_local.main(["--base", base], injectees) == 1
    sortie = capsys.readouterr()
    assert sortie.out == "panneau\n"
    assert "retrait du worktree" in sortie.err


def test_partie_qui_n_affiche_pas_de_dossier(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    base = git(depot, "rev-parse", "HEAD")
    injectees = commandes(tmp_path, panneau_local, jouer="echo {parties}/absent")
    assert panneau_local.main(["--base", base], injectees) == 2
    assert "partie générée en échec côté main et branche" in capsys.readouterr().err


def test_comparaison_de_la_base(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """La comparaison est celle de la base, même si la branche change `panneau.py`."""
    base = git(depot, "rev-parse", "HEAD")
    (depot / ".github" / "scripts" / "panneau.py").write_text(
        "import sys\nprint('panneau de la branche')\nsys.exit(0)\n", encoding="utf-8"
    )
    branche(depot, 104)
    assert panneau_local.main(["--base", base], commandes(tmp_path, panneau_local)) == 1
    assert "panneau de la branche" not in capsys.readouterr().out


def test_base_inconnue(
    panneau_local: ModuleType,
    depot: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert panneau_local.main(["--base", "0" * 40], commandes(tmp_path, panneau_local)) == 2
    assert "erreur" in capsys.readouterr().err
    assert worktrees(depot) == 1


def test_commandes_par_defaut(panneau_local: ModuleType) -> None:
    assert panneau_local.COMMANDES == {
        "installer": "uv sync --locked",
        "jouer": "uv run --locked python -m fourx.tools.panel jouer {parties}",
        "comparer": (
            "{python} .github/scripts/panneau.py {partie_main} {partie_branche} {code_main} "
            "{code_branche}"
        ),
    }
