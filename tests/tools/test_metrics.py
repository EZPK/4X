"""Tests des métriques de l'économie (docs/designs/niveau-2-m2-observabilite.md, Technical Plan,
point 4 ; plan détaillé, point 8). Les événements sont construits à la main ; les comptes 1 et 2
sont l'émission et la destruction, tous les autres des portefeuilles personnels."""

import os
import random
import subprocess
import sys
from pathlib import Path
from typing import Any

import msgspec
import pytest

from fourx.clients.npc_host import NpcHost
from fourx.policies.scripted_miner import decide
from fourx.schema.actors import ActorKind
from fourx.schema.events import DepositRegenerated, Event, LedgerEntryRecorded, Purchase, Sale
from fourx.schema.ledger import LedgerEntry, Reason
from fourx.server.game import Game
from fourx.server.tunables_loader import load_tunables
from fourx.tools import metrics
from fourx.tools.metrics import (
    Metrics,
    WindowMetrics,
    compute,
    gini,
    ligne,
    principal,
    run_metrics,
)
from tests.aide_evenements import evenement

RACINE = Path(__file__).resolve().parents[2]
REGLAGES = load_tunables()
EMISSION, DESTRUCTION = 1, 2


class Fabrique:
    """Construit des événements dans l'ordre, avec un `seq` par tick."""

    def __init__(self) -> None:
        self.evenements: list[Event] = []

    def _ajoute(self, tick: int, charge: Any) -> None:
        seq = sum(1 for e in self.evenements if e.tick == tick)
        self.evenements.append(evenement(tick, seq, charge))

    def ecriture(self, tick: int, debit: int, credit: int, montant: int, motif: Reason) -> None:
        entree = LedgerEntry(
            debit_account_id=debit,
            credit_account_id=credit,
            amount=montant,
            reason=motif,
            cause=None,
        )
        self._ajoute(tick, LedgerEntryRecorded(entry=entree))

    def vente(self, tick: int, portefeuille: int, minerai: int, quantite: int, prix: int) -> None:
        """Une vente, son écriture d'émission et son écriture de taxe (arrondie vers le haut)."""
        paiement = quantite * prix
        taxe = -(-paiement * REGLAGES.tax_rate_bp // 10_000)
        self._ajoute(
            tick,
            Sale(
                ship_id=1,
                station_id=1,
                item_id=minerai,
                quantity=quantite,
                payment=paiement,
                tax=taxe,
            ),
        )
        self.ecriture(tick, EMISSION, portefeuille, paiement, Reason.ITEM_SALE)
        self.ecriture(tick, portefeuille, DESTRUCTION, taxe, Reason.SALE_TAX)

    def autre(self, tick: int) -> None:
        self._ajoute(tick, DepositRegenerated(deposit_id=1, stock=1))

    def calcule(self, same_rules: bool = True) -> Metrics:
        return compute(self.evenements, REGLAGES, same_rules)


def test_aucun_evenement() -> None:
    resultat = compute((), REGLAGES, True)
    assert resultat.windows == ()
    assert resultat.whole == WindowMetrics(
        first_tick=1,
        money_supply=0,
        money_supply_growth=0,
        issued_by_reason=(0, 0, 0),
        destroyed_by_reason=(0, 0, 0),
        destruction_tax_gap=0,
        price_index=None,
        velocity=None,
        idle_share=None,
        inequality=None,
    )


def test_aucune_vente() -> None:
    f = Fabrique()
    f.autre(5)
    (fenetre,) = f.calcule().windows
    assert (fenetre.money_supply, fenetre.issued_by_reason, fenetre.destruction_tax_gap) == (
        0,
        (0, 0, 0),
        0,
    )
    assert (fenetre.price_index, fenetre.velocity, fenetre.idle_share, fenetre.inequality) == (
        None,
        None,
        None,
        None,
    )


def test_une_vente_d_ore_b() -> None:
    f = Fabrique()
    f.vente(6, 3, minerai=2, quantite=100, prix=15)
    (fenetre,) = f.calcule().windows
    assert fenetre == WindowMetrics(
        first_tick=1,
        money_supply=1350,
        money_supply_growth=1350,
        issued_by_reason=(1500, 0, 0),
        destroyed_by_reason=(0, 150, 0),
        destruction_tax_gap=0,
        price_index=None,
        velocity=150 * 1000 // 1350,
        idle_share=0,
        inequality=0,
    )


def test_vente_d_une_seule_unite_a_12() -> None:
    f = Fabrique()
    f.vente(3, 3, minerai=2, quantite=1, prix=12)
    (fenetre,) = f.calcule().windows
    assert (fenetre.money_supply, fenetre.destroyed_by_reason) == (10, (0, 2, 0))
    assert fenetre.velocity == 200


def test_masse_nulle() -> None:
    f = Fabrique()
    f.ecriture(4, EMISSION, 3, 100, Reason.ITEM_SALE)
    f.ecriture(4, 3, DESTRUCTION, 100, Reason.SALE_TAX)
    (fenetre,) = f.calcule().windows
    assert fenetre.money_supply == 0
    assert (fenetre.velocity, fenetre.idle_share, fenetre.inequality) == (None, None, None)
    assert fenetre.destruction_tax_gap == 100


def test_ecart_entre_la_destruction_et_les_taxes() -> None:
    f = Fabrique()
    f.vente(2, 3, minerai=2, quantite=10, prix=12)
    f.ecriture(3, 3, DESTRUCTION, 5, Reason.SALE_TAX)
    f.vente(10_002, 3, minerai=2, quantite=10, prix=12)
    resultat = f.calcule()
    assert [w.destruction_tax_gap for w in resultat.windows] == [5, 0]
    assert resultat.whole.destruction_tax_gap == 5


def test_un_achat_est_une_destruction_attendue() -> None:
    f = Fabrique()
    f.vente(5, 3, minerai=1, quantite=10, prix=10)
    f.ecriture(6, 3, DESTRUCTION, 40, Reason.ITEM_PURCHASE)
    assert f.calcule().whole.destruction_tax_gap == 40  # une écriture sans achat
    achat = Purchase(ship_id=1, station_id=1, item_id=1, quantity=4, payment=40)
    f._ajoute(6, achat)
    assert f.calcule().whole.destruction_tax_gap == 0


def test_un_achat_dans_une_fenetre_sans_vente() -> None:
    f = Fabrique()
    f.vente(5, 3, minerai=1, quantite=10, prix=10)
    f._ajoute(10_006, Purchase(ship_id=1, station_id=1, item_id=1, quantity=4, payment=40))
    f.ecriture(10_006, 3, DESTRUCTION, 40, Reason.ITEM_PURCHASE)
    assert [w.destruction_tax_gap for w in f.calcule().windows] == [0, 0]


def test_ligne_affichee() -> None:
    mesures = WindowMetrics(
        first_tick=1,
        money_supply=11,
        money_supply_growth=12,
        issued_by_reason=(21, 22, 23),
        destroyed_by_reason=(31, 32, 33),
        destruction_tax_gap=41,
        price_index=51,
        velocity=52,
        idle_share=53,
        inequality=None,
    )
    emis, detruit = (
        ", ".join(f"{motif.value} {dizaine + i}" for i, motif in enumerate(Reason, start=1))
        for dizaine in (20, 30)
    )
    assert ligne("fenêtre", mesures) == (
        "fenêtre : masse monétaire 11 (croissance 12) ; "
        f"émission {emis} ; destruction {detruit} ; écart destruction-taxes 41 ; "
        "indice de prix 51 ‰ ; vitesse 52 ‰ ; argent inactif 53 ‰ ; inégalité non mesurable"
    )


def test_l_indice_ne_compte_que_les_minerais() -> None:
    f = Fabrique()
    for debut, prix in ((0, 10), (10_000, 20)):
        f.vente(debut + 10, 3, minerai=1, quantite=1, prix=10)
        f.vente(debut + 11, 3, minerai=2, quantite=1, prix=10)
        f.vente(debut + 12, 3, minerai=3, quantite=1, prix=prix)
    assert [w.price_index for w in f.calcule().windows] == [1000, 1000]


def test_indice_sur_l_exemple_du_document() -> None:
    """Minerai A : 20 pour 1 unité (base : 10 pour 1) ; minerai B : 15 pour 1 unité (base : 45
    pour 3) : 35 contre 25, soit 1 400 ‰."""
    f = Fabrique()
    f.vente(10, 3, minerai=1, quantite=1, prix=10)
    f.vente(11, 3, minerai=2, quantite=3, prix=15)
    f.vente(10_010, 3, minerai=1, quantite=1, prix=20)
    f.vente(10_011, 3, minerai=2, quantite=1, prix=15)
    resultat = f.calcule()
    assert [w.price_index for w in resultat.windows] == [1000, 1400]
    assert resultat.whole.price_index == 1400
    assert [w.price_index for w in f.calcule(same_rules=False).windows] == [None, None]


def test_indice_sur_la_derniere_fenetre_de_vente_de_chaque_minerai() -> None:
    f = Fabrique()
    f.vente(10, 3, minerai=1, quantite=1, prix=10)
    f.vente(11, 3, minerai=2, quantite=1, prix=10)
    f.vente(10_010, 3, minerai=1, quantite=1, prix=30)
    f.autre(20_005)
    assert [w.price_index for w in f.calcule().windows] == [1000, 2000, 2000]


def test_indice_non_mesurable_tant_qu_un_minerai_n_a_jamais_ete_vendu() -> None:
    f = Fabrique()
    f.vente(10, 3, minerai=2, quantite=1, prix=10)
    f.vente(10_010, 3, minerai=2, quantite=1, prix=12)
    resultat = f.calcule()
    assert [w.price_index for w in resultat.windows] == [None, None]
    assert resultat.whole.price_index is None


def test_indice_base_dans_la_premiere_fenetre_ou_chaque_minerai_se_vend() -> None:
    f = Fabrique()
    f.vente(10, 3, minerai=1, quantite=1, prix=10)
    f.vente(10_010, 3, minerai=2, quantite=1, prix=10)
    f.vente(20_010, 3, minerai=1, quantite=1, prix=10)
    f.vente(20_011, 3, minerai=2, quantite=1, prix=20)
    assert [w.price_index for w in f.calcule().windows] == [None, None, 1000]


def test_inegalite_maximale_pour_cinq_portefeuilles() -> None:
    f = Fabrique()
    f.ecriture(1, EMISSION, 3, 1000, Reason.ITEM_SALE)
    for portefeuille in (4, 5, 6, 7):
        f.ecriture(2, EMISSION, portefeuille, 10, Reason.ITEM_SALE)
        f.ecriture(3, portefeuille, DESTRUCTION, 10, Reason.SALE_TAX)
    (fenetre,) = f.calcule().windows
    assert fenetre.inequality == 800
    assert gini([1000, 0, 0, 0, 0]) == 800


def test_un_seul_portefeuille_et_gini() -> None:
    assert gini([42]) == 0
    assert gini([]) is None
    assert gini([0, 0]) is None
    assert gini([10, 30]) == 20 * 2 * 1000 // (2 * 2 * 40)


def test_tout_compte_autre_que_l_emission_et_la_destruction_est_un_portefeuille() -> None:
    f = Fabrique()
    f.ecriture(1, EMISSION, 3, 1000, Reason.ITEM_SALE)
    f.ecriture(2, 3, 99, 400, Reason.ITEM_SALE)
    (fenetre,) = f.calcule().windows
    assert fenetre.money_supply == 1000
    assert fenetre.velocity == 400
    assert fenetre.inequality == gini([600, 400])


def test_argent_inactif() -> None:
    f = Fabrique()
    f.ecriture(5, EMISSION, 3, 1000, Reason.ITEM_SALE)
    f.ecriture(12_000, EMISSION, 4, 3000, Reason.ITEM_SALE)
    f.autre(30_000)
    fenetres = f.calcule().windows
    assert [w.idle_share for w in fenetres] == [0, 250, 1000]
    assert f.calcule().whole.idle_share == 1000


def test_argent_inactif_seuil_strict() -> None:
    """Fin de la deuxième fenêtre : 20 000 ; une écriture au tick 10 000 date d'exactement
    10 000 ticks, et n'est pas inactive."""
    f = Fabrique()
    f.ecriture(10_000, EMISSION, 3, 1000, Reason.ITEM_SALE)
    f.autre(15_000)
    assert [w.idle_share for w in f.calcule().windows] == [0, 0]


def test_nombres_de_fenetres_differents_et_partie_entiere() -> None:
    f = Fabrique()
    f.vente(2, 3, minerai=2, quantite=10, prix=12)
    f.vente(25_000, 4, minerai=2, quantite=20, prix=15)
    resultat = f.calcule()
    assert [w.first_tick for w in resultat.windows] == [1, 10_001, 20_001]
    assert [w.money_supply for w in resultat.windows] == [108, 108, 378]
    assert [w.velocity for w in resultat.windows] == [111, 0, 30 * 1000 // 378]
    assert resultat.whole.first_tick == 1
    assert resultat.whole.money_supply == 378
    assert resultat.whole.money_supply_growth == 378
    assert resultat.whole.issued_by_reason == (420, 0, 0)
    assert resultat.whole.destroyed_by_reason == (0, 42, 0)
    assert resultat.whole.velocity == 42 * 1000 // 378
    assert resultat.whole.inequality == resultat.windows[-1].inequality


def test_l_ordre_d_entree_ne_compte_pas() -> None:
    f = Fabrique()
    f.vente(2, 3, minerai=1, quantite=10, prix=12)
    f.vente(3, 4, minerai=2, quantite=20, prix=15)
    f.vente(12_000, 5, minerai=2, quantite=5, prix=18)
    melange = list(f.evenements)
    random.Random(4).shuffle(melange)
    assert compute(melange, REGLAGES, True) == f.calcule()


def partie_fermee(tmp_path: Path, tunables: Any = None, ticks: int = 400) -> Path:
    jeu = Game(tmp_path / "runs", world_seed=1, tunables=tunables or load_tunables())
    pnj = jeu.create_character(ActorKind.NPC)
    jeu.attach(pnj, NpcHost(pnj, decide))
    jeu.advance(ticks)
    jeu.close()
    return jeu.run_dir


def test_run_metrics_et_same_rules(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    appels: list[bool] = []
    vrai = compute

    def espion(evenements: Any, reglages: Any, same_rules: bool) -> Metrics:
        appels.append(same_rules)
        return vrai(evenements, reglages, same_rules)

    monkeypatch.setattr(metrics, "compute", espion)
    run_metrics(partie_fermee(tmp_path / "a"))
    autres = msgspec.structs.replace(load_tunables(), jump_ticks=5)
    run_metrics(partie_fermee(tmp_path / "b", tunables=autres))
    assert appels == [True, False]


def test_commande(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    run_dir = partie_fermee(tmp_path)
    assert principal([str(run_dir)]) == 0
    lignes = capsys.readouterr().out.splitlines()
    assert lignes[0].startswith("fenêtre 1-10000 : masse monétaire 0 (croissance 0) ; émission")
    assert "indice de prix non mesurable" in lignes[0]
    assert lignes[-1].startswith("partie entière : masse monétaire 0")
    assert len(lignes) == 2


def test_commande_usage_et_partie_illisible(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert principal([]) == 2
    assert capsys.readouterr().err == "usage : python -m fourx.tools.metrics <dossier de partie>\n"
    assert principal([str(tmp_path)]) == 1
    assert capsys.readouterr().err == "partie non lisible : no_segments\n"


def test_memes_metriques_sous_deux_valeurs_de_pythonhashseed(tmp_path: Path) -> None:
    run_dir = partie_fermee(tmp_path, ticks=3000)
    sorties = []
    for graine in ("0", "1"):
        sortie = subprocess.run(
            [sys.executable, "-m", "fourx.tools.metrics", str(run_dir)],
            cwd=RACINE,
            env={**os.environ, "PYTHONHASHSEED": graine},
            capture_output=True,
            text=True,
            check=True,
            timeout=120,
        )
        sorties.append(sortie.stdout)
    assert sorties[0] == sorties[1]
    assert "vitesse" in sorties[0]
