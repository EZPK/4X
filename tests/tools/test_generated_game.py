"""Tests de la partie générée (docs/designs/niveau-2-m2-observabilite.md, Technical Plan,
points 5 et 12 ; plan détaillé, point 9)."""

from pathlib import Path

import pytest

from fourx.core.world import npc_count
from fourx.schema.actors import ActorKind
from fourx.schema.events import CharacterCreated
from fourx.server.tunables_loader import load_tunables
from fourx.tools import generated_game
from fourx.tools.generated_game import PANEL_REVISION, play
from fourx.tools.invariants import COMPTEUR_DE_DESTRUCTION, Violation, read_violations
from fourx.tools.segments import RunState, read_events, run_info, run_state


def test_revision_du_panneau() -> None:
    assert PANEL_REVISION == 1


def test_play_joue_la_graine_1_avec_ses_pnj(tmp_path: Path) -> None:
    reglages = load_tunables()
    run_dir = play(tmp_path, reglages, ticks=50)
    assert run_dir.parent == tmp_path
    assert run_state(run_dir) is RunState.COMPLETE
    evenements = read_events(run_dir)
    crees = [e.payload for e in evenements if isinstance(e.payload, CharacterCreated)]
    assert len(crees) == npc_count(1, reglages)
    assert {c.actor_kind for c in crees} == {ActorKind.NPC}
    assert max(e.tick for e in evenements) <= 50
    assert read_violations(run_dir) == ()
    assert (run_dir / "invariants.jsonl").read_bytes() == b""


def test_play_autre_graine_et_nombre_de_ticks(tmp_path: Path) -> None:
    reglages = load_tunables()
    run_dir = play(tmp_path, reglages, seed=4, ticks=7)
    info = run_info(run_dir)
    assert (info.seed, info.last_tick) == (4, 7)


def test_play_ecrit_les_violations_du_verificateur(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    class Faux:
        def __init__(self, initial: object) -> None:
            self.appels = 0

        def check(self, avant: object, apres: object, evenements: object) -> tuple[Violation, ...]:
            self.appels += 1
            if self.appels == 2:
                return (Violation(2, 2, COMPTEUR_DE_DESTRUCTION), Violation(3, 2, "x"))
            return ()

    monkeypatch.setattr(generated_game, "InvariantChecker", Faux)
    run_dir = play(tmp_path, load_tunables(), ticks=4)
    assert read_violations(run_dir) == (
        Violation(2, 2, COMPTEUR_DE_DESTRUCTION),
        Violation(3, 2, "x"),
    )
