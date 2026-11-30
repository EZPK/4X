"""Tests de la lecture des événements d'une partie (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 3 et 13 ; plan détaillé, point 5)."""

from pathlib import Path

import msgspec.json

from fourx.clients.npc_host import NpcHost
from fourx.policies.scripted_miner import decide
from fourx.schema.actors import ActorKind
from fourx.schema.events import Event
from fourx.server.game import Game
from fourx.server.tunables_loader import load_tunables
from fourx.tools.segments import read_events


def partie_jouee(tmp_path: Path, ticks: int) -> Game:
    """Deux personnages créés au tick 1 (deux événements d'un même tick), un PNJ qui joue, puis
    un troisième personnage créé au dernier tick."""
    jeu = Game(tmp_path, world_seed=3, tunables=load_tunables())
    pnj = jeu.create_character(ActorKind.NPC)
    jeu.attach(pnj, NpcHost(pnj, decide))
    jeu.create_character(ActorKind.HUMAN)
    jeu.advance(ticks - 1)
    jeu.create_character(ActorKind.HUMAN)
    jeu.advance(1)
    return jeu


def test_read_events_rend_les_evenements_de_la_partie(tmp_path: Path) -> None:
    jeu = partie_jouee(tmp_path, 200)
    jeu.close()
    lus = read_events(jeu.run_dir)
    assert isinstance(lus, tuple)
    assert lus
    assert lus == jeu.events()


def test_read_events_pendant_la_partie(tmp_path: Path) -> None:
    jeu = partie_jouee(tmp_path, 50)
    try:
        assert read_events(jeu.run_dir) == jeu.events()
    finally:
        jeu.close()


def test_read_events_trie_par_tick_puis_seq_et_ignore_les_lignes_vides(tmp_path: Path) -> None:
    jeu = partie_jouee(tmp_path, 200)
    jeu.close()
    attendus = jeu.events()
    assert len({e.tick for e in attendus}) > 1
    assert any(a.tick == b.tick for a, b in zip(attendus, attendus[1:], strict=False)), (
        "il faut deux événements d'un même tick pour éprouver le tri par seq"
    )
    dossier = tmp_path / "desordre"
    dossier.mkdir()
    encodeur = msgspec.json.Encoder()
    lignes = [encodeur.encode(e) for e in reversed(attendus)]
    (dossier / "events.jsonl").write_bytes(
        b"\n".join(lignes[:3] + [b"", b"  "] + lignes[3:]) + b"\n"
    )
    assert read_events(dossier) == attendus


def test_read_events_fichier_vide(tmp_path: Path) -> None:
    (tmp_path / "events.jsonl").write_bytes(b"")
    assert read_events(tmp_path) == ()


def test_read_events_decode_chaque_champ(tmp_path: Path) -> None:
    jeu = partie_jouee(tmp_path, 10)
    jeu.close()
    decodeur = msgspec.json.Decoder(Event)
    ligne = (jeu.run_dir / "events.jsonl").read_bytes().splitlines()[0]
    assert read_events(jeu.run_dir)[0] == decodeur.decode(ligne)
