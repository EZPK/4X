"""La partie générée est reproductible sous deux valeurs de `PYTHONHASHSEED`
(docs/designs/niveau-2-m2-observabilite.md, Technical Plan, point 12 ; plan détaillé, point 9).
Ce dossier sera protégé au plan détaillé, point 12 bis."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]

pytestmark = pytest.mark.lent


def test_meme_grandeurs_json_sous_deux_valeurs_de_pythonhashseed(tmp_path: Path) -> None:
    contenus = []
    for graine in ("0", "1"):
        parties = tmp_path / f"graine-{graine}"
        sortie = subprocess.run(
            [sys.executable, "-m", "fourx.tools.panel", "jouer", str(parties), "--ticks", "10000"],
            cwd=RACINE,
            env={**os.environ, "PYTHONHASHSEED": graine},
            capture_output=True,
            text=True,
            check=False,
            timeout=600,
        )
        assert sortie.returncode == 0, sortie.stderr
        run_dir = Path(sortie.stdout.strip())
        contenus.append((run_dir / "grandeurs.json").read_bytes())
    assert contenus[0] == contenus[1]
    assert b'"1/issued"' in contenus[0]
