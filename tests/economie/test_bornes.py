"""Tests des bornes de l'économie (docs/designs/niveau-2-m1-noyau.md, plan détaillé, point 27 ;
docs/designs/niveau-2-j1-commerce.md, plan détaillé, points 8 quinquies et 8 quindecies)."""

import dataclasses
import enum
from dataclasses import dataclass
from typing import Any

import msgspec
import msgspec.structs
import pytest

from fourx.core.world import generate
from fourx.schema.actors import ActorKind
from fourx.schema.events import CharacterCreated, Event, LedgerEntryRecorded
from fourx.schema.ledger import LedgerEntry, Reason
from fourx.schema.visibility import Visibility
from fourx.server.tunables_loader import load_tunables
from tests.economie.bornes import Bornes, bornes, distances, ecarts, taxe
from tests.scenarios.steps.compat_j1 import evenement_d_achat, evenement_de_vente, motif_de_vente


def evenement(tick: int, payload: object) -> Event:
    return Event(
        tick=tick,
        seq=0,
        event_schema_version=0,
        rules_version="r",
        actor_id=None,
        actor_kind=None,
        policy_id=None,
        policy_version=None,
        causation_id=None,
        visibility=Visibility.ADMIN,
        payload=payload,  # type: ignore[arg-type]
    )


def vente(tick: int, paiement: int, taxe_ecrite: int) -> list[Event]:
    """Une vente à la station : l'événement de vente, l'écriture d'émission et celle de taxe."""
    return [
        evenement(
            tick,
            evenement_de_vente(item_id=2, quantity=1, price=paiement, tax=taxe_ecrite),
        ),
        ecriture(tick, 1, 3, paiement, motif_de_vente()),
        ecriture(tick, 3, 2, taxe_ecrite, Reason.SALE_TAX),
    ]


def ecriture(tick: int, debit: int, credit: int, montant: int, motif: Any) -> Event:
    entree = LedgerEntry(
        debit_account_id=debit,
        credit_account_id=credit,
        amount=montant,
        reason=motif,
        cause=None,
    )
    return evenement(tick, LedgerEntryRecorded(entry=entree))


LIMITES = Bornes(
    fenetre=10,
    n_pnj=1,
    p_max=15,
    d_min=0,
    duree_minimale_d_un_cycle=5,
    cycles_max_par_fenetre=3,
    emission_max=1000,
)


def test_taxe_arrondie_vers_le_haut() -> None:
    assert taxe(1500, 1000) == 150
    assert taxe(1501, 1000) == 151
    assert taxe(1, 1) == 1
    assert taxe(0, 1000) == 0


def test_distances_en_sauts() -> None:
    etat = generate(1, load_tunables())
    dist = distances(etat, etat.systems[0].id)
    assert dist[etat.systems[0].id] == 0
    assert set(dist) == {s.id for s in etat.systems}
    for s in etat.systems:
        for v in s.neighbors:
            assert abs(dist[s.id] - dist[v]) <= 1


def monde_du_lot_b(tunables: Any) -> bool:
    """Vrai sur les réglages du lot B de l'amendement 2 de J1 (55 à 65 systèmes) : jusqu'à la
    fusion du point 8 quaterdecies, ces tests acceptent les deux mondes (plan détaillé,
    point 8 quindecies)."""
    return bool(tunables.systems_min >= 55)


def test_bornes_de_la_graine_1() -> None:
    """Graine 1 : une station et un gisement partagent un système (d_min = 0), p_max = 15, ou 23
    à J1 (150 % de 15, arrondi au-dessus) ; C_min = 2 × 0 × 400 + 2000 ÷ 1 = 2 000 ;
    b' = ⌈10 000 ÷ 2 000⌉ + 1 = 6 ; émission max = 5 × 6 × 2 000 × p_max pour 5 PNJ.

    Monde du lot B : la station la plus proche d'un gisement en est à un saut (d_min = 1) ;
    p_max = 27 (150 % de 18) ; C_min = 2 × 1 × 400 + 2 000 = 2 800 ; b' = ⌈10 000 ÷ 2 800⌉ + 1
    = 5 ; quatre transporteurs, deux stations au plus près à 3 sauts : C_h = 1 200,
    b'_h = ⌈10 000 ÷ 1 200⌉ + 1 = 10 ; 1 × 5 × 2 000 × 27 + 4 × 10 × 2 000 × 27 = 2 430 000."""
    tunables = load_tunables()
    assert (tunables.jump_ticks, tunables.cargo_capacity, tunables.mining_rate) == (400, 2000, 1)
    if monde_du_lot_b(tunables):
        assert bornes(generate(1, tunables), 5, tunables) == Bornes(
            fenetre=10_000,
            n_pnj=5,
            p_max=27,
            d_min=1,
            duree_minimale_d_un_cycle=2800,
            cycles_max_par_fenetre=5,
            emission_max=2_430_000,
            n_transporteurs=4,
            cycles_max_d_un_transporteur=10,
            dotation_d_un_pnj=60_000,
        )
        return
    p_max, emission_max = (23, 1_380_000) if hasattr(tunables, "items") else (15, 900_000)
    transporteurs = {}
    if hasattr(tunables, "hauler_count"):
        # Un transporteur ; les stations sont à 2 sauts : C_h = 800, b'_h = 14 ;
        # 4 × 6 × 2 000 × 23 + 1 × 14 × 2 000 × 23 = 1 748 000.
        emission_max = 1_748_000
        transporteurs = {
            "n_transporteurs": 1,
            "cycles_max_d_un_transporteur": 14,
            "dotation_d_un_pnj": 60_000,
        }
    assert bornes(generate(1, tunables), 5, tunables) == Bornes(
        fenetre=10_000,
        n_pnj=5,
        p_max=p_max,
        d_min=0,
        duree_minimale_d_un_cycle=2000,
        cycles_max_par_fenetre=6,
        emission_max=emission_max,
        **transporteurs,
    )


class AvecTransporteurs:
    """Les réglages chargés, avec `hauler_count` et `npc_start_money` donnés, que le code les
    déclare ou non."""

    def __init__(self, tunables: Any, hauler_count: int, npc_start_money: int) -> None:
        self._tunables = tunables
        self.hauler_count = hauler_count
        self.npc_start_money = npc_start_money

    def __getattr__(self, nom: str) -> Any:
        return getattr(self._tunables, nom)


def test_la_borne_d_emission_compte_le_transporteur() -> None:
    """Graine 1 : les deux stations sont à 2 sauts l'une de l'autre, C_h = 2 × 400 = 800,
    b'_h = ⌈10 000 ÷ 800⌉ + 1 = 14 ; b' = 6. La borne est (5 − H) × 6 × 2 000 × p_max
    + H × 14 × 2 000 × p_max. Monde du lot B : stations au plus près à 3 sauts, b'_h = 10 ;
    b' = 5."""
    tunables = load_tunables()
    etat = generate(1, tunables)
    sans = bornes(etat, 5, AvecTransporteurs(tunables, 0, 0))  # type: ignore[arg-type]
    avec = bornes(etat, 5, AvecTransporteurs(tunables, 2, 500))  # type: ignore[arg-type]
    p = sans.p_max
    b, b_h = (5, 10) if monde_du_lot_b(tunables) else (6, 14)
    assert sans.emission_max == 5 * b * 2000 * p
    assert (sans.n_transporteurs, sans.cycles_max_d_un_transporteur) == (0, 0)
    assert avec.emission_max == 3 * b * 2000 * p + 2 * b_h * 2000 * p
    assert (avec.n_transporteurs, avec.cycles_max_d_un_transporteur) == (2, b_h)
    assert avec.dotation_d_un_pnj == 500


def test_bornes_avec_trajet_et_minage_arrondi() -> None:
    """Sur la première graine sans colocalisation, C_min compte l'aller-retour ; M arrondi vers le
    bas (2 000 ÷ 3 = 666). C'est la graine 1 dans le monde du lot B, une graine suivante avant."""
    tunables = msgspec.structs.replace(load_tunables(), mining_rate=3)
    graine, etat, limites = next(
        (g, e, b)
        for g in range(1, 200)
        if (b := bornes(e := generate(g, tunables), 5, tunables)).d_min > 0
    )
    assert (graine == 1) if monde_du_lot_b(tunables) else (graine > 1)
    c_min = 2 * limites.d_min * 400 + 666
    assert limites.duree_minimale_d_un_cycle == c_min
    assert limites.cycles_max_par_fenetre == -(-10_000 // c_min) + 1
    variables: Any = tunables
    if hasattr(tunables, "items"):
        bases = [o.base_prices[s.id - 1] for o in variables.items for s in etat.stations]
        assert limites.p_max == -(-max(bases) * 3 // 2)  # 150 %, arrondi au-dessus
    else:
        lignes = [variables.station_ore_prices[s.id - 1] for s in etat.stations]
        assert limites.p_max == max(p for ligne in lignes for p in ligne)
    h = limites.n_transporteurs
    cycles_h = max(limites.cycles_max_par_fenetre, limites.cycles_max_d_un_transporteur)
    par_cycle = 2000 * limites.p_max
    assert limites.emission_max == (
        (5 - h) * limites.cycles_max_par_fenetre * par_cycle + h * cycles_h * par_cycle
    )


def test_un_cycle_dure_au_moins_un_tick() -> None:
    """Sur la première graine où une station et un gisement partagent un système (d_min = 0),
    un minage arrondi à 0 tick donne C_min = 0 : la graine 1 avant le lot B, la graine 5 dans
    son monde."""
    chargees = load_tunables()
    tunables = msgspec.structs.replace(chargees, mining_rate=5000)
    graine = next(g for g in range(1, 200) if bornes(generate(g, chargees), 1, chargees).d_min == 0)
    assert graine == (5 if monde_du_lot_b(tunables) else 1)
    with pytest.raises(ValueError, match="au moins un tick"):
        bornes(generate(graine, tunables), 1, tunables)


def test_aucun_ecart() -> None:
    evenements = [*vente(2, 150, 15), *vente(12, 100, 10)]
    fenetres, erreurs = ecarts(evenements, LIMITES, 1000, 2)
    assert erreurs == []
    assert [f.first_tick for f in fenetres] == [1, 11]


def test_un_achat_sans_destruction_est_releve() -> None:
    achat = evenement_d_achat(item_id=1, quantity=4, price=10)
    evenements = [*vente(2, 150, 15), evenement(3, achat)]
    _, erreurs = ecarts(evenements, LIMITES, 1000, 1)
    assert erreurs == ["fenêtre 1-10 : autre destruction 0, achats et frais 40"]


@dataclass
class OrderPlaced:
    """Une mise en file, reconnue par son nom : l'événement n'existe qu'à partir de l'amendement 1
    de J1. Seuls les frais comptent ici."""

    fee: int


class Holder(enum.Enum):
    """Les types de détenteur d'une offre, reconnus par leur nom (amendement 1 de J1)."""

    STATION = "station"
    NPC = "npc"


@dataclass
class Trade:
    """Une exécution publique, reconnue par son nom (amendement 1 de J1)."""

    quantity: int
    price: int
    buyer_kind: Holder
    seller_kind: Holder


def motif(nom: str) -> Reason:
    """Un motif de l'amendement 1 de J1 ; le test est sauté avec le code de J1."""
    if nom not in Reason.__members__:
        pytest.skip(f"motif {nom} absent : code de J1")
    return Reason[nom]


def test_les_frais_de_mise_en_file_sont_une_destruction_attendue() -> None:
    frais = motif("ORDER_FEE")
    evenements = [*vente(2, 150, 15), evenement(3, OrderPlaced(fee=3)), ecriture(3, 3, 2, 3, frais)]
    _, erreurs = ecarts(evenements, LIMITES, 1000, 1)
    assert erreurs == []
    _, erreurs = ecarts(evenements[:-1], LIMITES, 1000, 1)
    assert erreurs == ["fenêtre 1-10 : autre destruction 0, achats et frais 3"]


def test_la_taxe_d_une_execution_entre_acteurs_se_calcule_sur_chaque_trade() -> None:
    """Deux exécutions entre PNJ, chacune de 3 unités à 4,00 : 12 chacune, taxe 2 chacune, soit 4
    (et non ⌈2,4⌉ = 3 sur le total). Une exécution dont un côté est une station n'en fait attendre
    aucune ici : la vente à une station est comptée par son `OrderFilled`."""
    evenements = [
        *vente(2, 150, 15),
        evenement(3, Trade(3, 400, Holder.NPC, Holder.NPC)),
        evenement(3, Trade(3, 400, Holder.NPC, Holder.NPC)),
        evenement(3, Trade(5, 1000, Holder.STATION, Holder.NPC)),
        ecriture(3, 3, 2, 4, Reason.SALE_TAX),
    ]
    _, erreurs = ecarts(evenements, LIMITES, 1000, 1)
    assert erreurs == []


def test_la_fenetre_de_creation_des_pnj_compte_leur_dotation() -> None:
    """Deux PNJ créés au tick 1, avec une dotation de 500 chacun : la croissance de la fenêtre
    (900 − 90 + 1 000 = 1 810) peut dépasser la borne d'émission (1 000), jusqu'à 1 000 + 2 × 500.
    Sans leur création dans la fenêtre, elle est relevée."""
    dotation = motif("STARTING_GRANT")
    limites = dataclasses.replace(LIMITES, dotation_d_un_pnj=500)
    creation = [
        evenement(1, CharacterCreated(actor_id=a, actor_kind=ActorKind.NPC, ship_id=a))
        for a in (2, 3)
    ]
    dotations = [ecriture(1, 1, 3, 500, dotation) for _ in creation]
    _, erreurs = ecarts([*creation, *dotations, *vente(2, 900, 90)], limites, 1000, 1)
    assert erreurs == []
    _, erreurs = ecarts([*dotations, *vente(2, 900, 90)], limites, 1000, 1)
    assert erreurs == ["fenêtre 1-10 : croissance 1810 hors de [0, 1000]"]


def test_ecarts_releves() -> None:
    evenements = [
        *vente(2, 1200, 120),  # au-dessus de l'émission max
        *vente(12, 100, 9),  # taxe écrite 9, attendue 10
        evenement(25, LedgerEntryRecorded(entry=LedgerEntry(1, 3, 5, Reason.SALE_TAX, None))),
    ]
    _, erreurs = ecarts(evenements, LIMITES, 1000, 4)
    assert erreurs == [
        "3 fenêtres au lieu de 4",
        "fenêtre 1-10 : émission 1200 au-dessus de 1000",
        "fenêtre 1-10 : croissance 1080 hors de [0, 1000]",
        "fenêtre 11-20 : destruction 9, taxes des ventes 10",
        "fenêtre 21-30 : aucune vente",
    ]
