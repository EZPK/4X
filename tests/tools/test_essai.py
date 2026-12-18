"""Tests des situations d'essai (docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 9 bis ;
ADR 0017) : chaque situation est atteinte avant son plafond, avec les PNJ de la partie."""

import dataclasses
from collections.abc import Iterator
from pathlib import Path

import pytest

from fourx.clients.npc_host import NpcHost
from fourx.policies.roles import decide_for
from fourx.schema.actors import ActorKind
from fourx.schema.protocol import PROTOCOL_VERSION, SubmitOrders, TickUpdate
from fourx.server.game import Game
from fourx.server.tunables_loader import load_tunables
from fourx.tools.essai import (
    SITUATIONS,
    Pilote,
    Situation,
    SituationNotReached,
    listing,
    pilote_minage,
    prepare,
    un_dixieme,
)
from fourx.tools.generated_game import creer_pnj
from tests.aide_observation import ACTEUR, navire, observation


class Partie:
    """Une partie de la graine de la situation, avec le personnage humain et les PNJ attachés,
    comme dans le lanceur."""

    def __init__(self, dossier: Path, graine: int) -> None:
        reglages = load_tunables()
        self.jeu = Game(dossier, graine, reglages)
        self.humain = self.jeu.create_character(ActorKind.HUMAN)
        pnj = creer_pnj(self.jeu, graine, reglages)
        politiques = decide_for(pnj, reglages.hauler_count)
        for ident in pnj:
            self.jeu.attach(ident, NpcHost(ident, politiques[ident]))


@pytest.fixture
def partie(tmp_path: Path) -> Iterator[Partie]:
    une = Partie(tmp_path, 1)
    yield une
    une.jeu.close()


def preparer(partie: Partie, situation: Situation) -> Pilote:
    """Comme `prepare`, en gardant le pilote, pour lire son prédicat."""
    pilotes: list[Pilote] = []

    def fabrique(actor_id: int) -> Pilote:
        pilote = situation.pilot(actor_id)
        assert isinstance(pilote, Pilote)
        pilotes.append(pilote)
        return pilote

    modele = prepare(partie.jeu, partie.humain, dataclasses.replace(situation, pilot=fabrique))
    assert modele is pilotes[0].model
    return pilotes[0]


RAPIDES = [nom for nom in SITUATIONS if nom != "prix"]


@pytest.mark.parametrize(
    "nom", [*RAPIDES, pytest.param("prix", marks=pytest.mark.lent)], ids=lambda n: str(n)
)
def test_chaque_situation_est_atteinte_avant_son_plafond(partie: Partie, nom: str) -> None:
    situation = SITUATIONS[nom]
    pilote = preparer(partie, situation)
    modele = pilote.model
    navire_ = modele.vaisseau()
    assert modele.observation is not None and navire_ is not None
    assert modele.observation.tick <= situation.max_ticks
    assert modele.pending == ()
    assert pilote.rang == len(pilote.etapes)
    assert pilote.predicat(pilote, navire_, modele.observation)
    assert partie.humain not in [a for a, _ in partie.jeu.clients]


def test_ordre_en_file_vend_un_dixieme(tmp_path: Path) -> None:
    vente = Partie(tmp_path / "vente", 1)
    plein = preparer(vente, SITUATIONS["vente"]).model.vaisseau()
    vente.jeu.close()
    dixieme = Partie(tmp_path / "dixieme", 1)
    reste = preparer(dixieme, SITUATIONS["ordre-en-file"]).model.vaisseau()
    dixieme.jeu.close()
    assert plein is not None and reste is not None
    quantite = max(plein.cargo)
    assert max(reste.cargo) == quantite - un_dixieme(quantite)


def test_le_dixieme_arrondi_vers_le_bas_avec_au_moins_une_unite() -> None:
    assert [un_dixieme(q) for q in (1, 9, 10, 19, 2000)] == [1, 1, 1, 1, 200]


def test_plafond_trop_bas(partie: Partie) -> None:
    trop_court = dataclasses.replace(SITUATIONS["vente"], max_ticks=10)
    with pytest.raises(SituationNotReached, match="« vente »"):
        prepare(partie.jeu, partie.humain, trop_court)
    assert partie.humain not in [a for a, _ in partie.jeu.clients]


def test_le_pilote_rend_d_abord_la_reponse_du_modele(monkeypatch: pytest.MonkeyPatch) -> None:
    pilote = pilote_minage(ACTEUR)
    assert isinstance(pilote, Pilote)
    reponse = SubmitOrders(protocol_version=PROTOCOL_VERSION, orders=())
    monkeypatch.setattr(pilote.model, "on_update", lambda _: reponse)
    mise_a_jour = TickUpdate(
        protocol_version=PROTOCOL_VERSION, observation=observation((navire(system=3),))
    )
    assert pilote.on_update(mise_a_jour) is reponse


def test_le_pilote_ne_rend_plus_rien_une_fois_la_situation_atteinte(partie: Partie) -> None:
    pilote = preparer(partie, SITUATIONS["minage"])
    obs = pilote.model.observation
    assert obs is not None and pilote.reached
    suivante = TickUpdate(protocol_version=PROTOCOL_VERSION, observation=obs)
    assert pilote.on_update(suivante) is None


def test_listing() -> None:
    lignes = listing().splitlines()
    assert len(lignes) == len(SITUATIONS)
    for ligne, (nom, situation) in zip(lignes, SITUATIONS.items(), strict=True):
        assert ligne.startswith(nom)
        assert ligne.endswith(situation.try_text)
