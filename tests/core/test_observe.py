"""Tests de fourx.core.observe et des classes de visibilité de l'état.

Document : docs/designs/niveau-2-m1-noyau.md, Technical Plan, point 5.
"""

import msgspec
import pytest

from fourx.core import observe as observe_module
from fourx.core.ledger import Account, Ledger
from fourx.core.observe import (
    A_PORTEE,
    DETENUE,
    PUBLIQUE,
    carnet,
    carnets,
    classes,
    observe,
    plan,
    portee,
    systeme_de_reference,
    vue,
)
from fourx.core.state import Actor, Deposit, Hangar, LastTick, OpenOrder, Ship, Station, System
from fourx.schema.actors import ActorKind
from fourx.schema.events import CLASSES, Arrived, DepositRegenerated, Docked, Event, MiningStarted
from fourx.schema.market import Holder
from fourx.schema.observation import (
    DepositView,
    HangarView,
    LevelView,
    OtherShipView,
    OwnShipView,
)
from fourx.schema.orders import Dock, Mine, Move, Side
from fourx.schema.visibility import Visibility
from tests.aide_monde import REGLAGES, avancer, monde, ordre, station, vaisseau, vente
from tests.core.aide_marche import en_file


@pytest.fixture(autouse=True)
def plans_vides(monkeypatch: pytest.MonkeyPatch) -> None:
    """Chaque test part d'un cache de plans vide : `plan` et `classes` y sont donc exécutés.

    Sans cela, un cache rempli par un test précédent cacherait le code de `plan` aux mutants."""
    monkeypatch.setattr(observe_module, "_PLANS", {})


def test_le_plan_est_relu_une_seule_fois_par_couple_de_types() -> None:
    premier = plan(Ship, OtherShipView)
    assert plan(Ship, OtherShipView) is premier
    assert premier == (
        ("id", Visibility.NEARBY),
        ("owner_id", Visibility.NEARBY),
        ("system_id", Visibility.NEARBY),
        ("capacity", Visibility.NEARBY),
        ("docked_station_id", Visibility.NEARBY),
    )


def test_chaque_champ_d_entite_a_une_classe() -> None:
    for entite in (System, Deposit, Station, Actor, Ship, Account, Ledger):
        assert all(c is not None for c in classes(entite).values()), entite


def test_classes_attendues() -> None:
    assert classes(Ship) == {
        "id": Visibility.NEARBY,
        "owner_id": Visibility.NEARBY,
        "system_id": Visibility.NEARBY,
        "capacity": Visibility.NEARBY,
        "activity": Visibility.PRIVATE,
        "route": Visibility.PRIVATE,
        "ticks_to_next_jump": Visibility.PRIVATE,
        "cargo": Visibility.PRIVATE,
        "mining_ore_id": Visibility.PRIVATE,
        "mined_since_start": Visibility.PRIVATE,
        "docked_station_id": Visibility.NEARBY,
    }
    assert classes(Actor) == {
        "id": Visibility.PUBLIC,
        "kind": Visibility.PUBLIC,
        "action_budget": Visibility.PRIVATE,
    }
    assert classes(Account)["balance"] is Visibility.PRIVATE
    assert classes(Account)["owner_id"] is Visibility.ADMIN
    assert set(classes(Station).values()) == {Visibility.PUBLIC}
    assert classes(Deposit)["stock"] is Visibility.NEARBY
    assert {c for n, c in classes(Deposit).items() if n != "stock"} == {Visibility.PUBLIC}
    assert set(classes(Ledger).values()) == {Visibility.ADMIN}


def test_vue_refuse_un_champ_prive_d_un_autre() -> None:
    navire = vaisseau(1, 2, 1)
    assert vue(navire, OtherShipView, A_PORTEE) == OtherShipView(
        id=1, owner_id=2, system_id=1, capacity=100
    )
    with pytest.raises(ValueError, match="^champ activity invisible pour cet acteur$"):
        vue(navire, OwnShipView, A_PORTEE)
    assert vue(navire, OwnShipView, DETENUE).cargo == (0, 0)


def test_vue_publique_d_un_vaisseau_d_autrui_hors_de_portee() -> None:
    """Hors de portée, les champs de proximité valent None : observe ne garde pas ce vaisseau."""
    assert vue(vaisseau(1, 2, 1), OtherShipView, PUBLIQUE) == OtherShipView(
        id=None,  # type: ignore[arg-type]
        owner_id=None,  # type: ignore[arg-type]
        system_id=None,  # type: ignore[arg-type]
        capacity=None,  # type: ignore[arg-type]
    )


def test_un_champ_sans_metadonnee_n_a_aucune_classe() -> None:
    class SansClasse(msgspec.Struct):
        valeur: int

    assert classes(SansClasse) == {"valeur": None}


def test_observation_d_un_acteur() -> None:
    etat = monde((vaisseau(1, 1, 1, cargo=(0, 10), docked=1), vaisseau(2, 2, 2)))
    etat, _ = avancer(
        etat,
        (
            ordre(etat, 1, 1, vente(1, 2, 10)),
            ordre(etat, 2, 1, Mine(ship_id=2, ore_id=1)),
            ordre(etat, 2, 2, Mine(ship_id=9, ore_id=1)),
        ),
    )
    obs = observe(etat, 1, REGLAGES)
    assert obs.tick == 1 and obs.actor_id == 1
    assert [v.id for v in obs.own_ships] == [1]
    assert [v.id for v in obs.other_ships] == [2]
    assert obs.wallet_balance == 135
    assert obs.action_budget == 10
    assert [s.id for s in obs.systems] == [1, 2, 3]
    assert [d.stock for d in obs.deposits] == [19990, None]
    assert obs.stations[0].stocks == (0, 10)
    assert [a.id for a in obs.actors] == [1, 2]
    types = [type(e.payload).__name__ for e in obs.events]
    assert types == ["Trade", "OrderFilled"]
    assert [r.order_id.actor_id for r in obs.results] == [1]
    autre = observe(etat, 2, REGLAGES)
    assert [type(e.payload).__name__ for e in autre.events] == [
        "MiningStarted",
        "OrderRefused",
        "Trade",
    ]
    assert len(autre.results) == 2
    assert autre.wallet_balance == 0


def test_observation_d_un_inconnu() -> None:
    etat = monde((vaisseau(1, 1, 1),))
    obs = observe(etat, 9, REGLAGES)
    assert obs.wallet_balance == 0 and obs.action_budget == 0
    assert obs.own_ships == () and obs.other_ships == ()
    assert all(d.stock is None for d in obs.deposits)


def test_portee_systemes_des_vaisseaux_et_voisins() -> None:
    etat = monde((vaisseau(1, 1, 1), vaisseau(2, 2, 3)))
    assert portee(etat, 1) == (1, 2)
    assert portee(etat, 2) == (2, 3)
    assert portee(etat, 9) == ()


def test_vaisseau_d_autrui_et_stock_hors_de_portee() -> None:
    """Deux sauts plus loin, un vaisseau d'autrui disparaît, et le stock d'un gisement vaut None ;
    à un saut, le vaisseau apparaît, sans son activité, et le stock est connu."""
    etat = monde((vaisseau(1, 1, 1), vaisseau(2, 2, 3)))
    obs = observe(etat, 1, REGLAGES)
    assert obs.other_ships == ()
    assert [(d.id, d.stock) for d in obs.deposits] == [(1, 20000), (2, None)]
    etat = monde((vaisseau(1, 1, 1), vaisseau(2, 2, 2)))
    obs = observe(etat, 1, REGLAGES)
    assert obs.other_ships == (OtherShipView(id=2, owner_id=2, system_id=2, capacity=100),)
    assert not hasattr(obs.other_ships[0], "activity")


def test_evenements_de_proximite() -> None:
    """Un saut est visible à portée de son système ; la régénération d'un gisement, à portée du
    système du gisement."""
    etat = monde((vaisseau(1, 1, 1), vaisseau(2, 2, 3)), budgets={1: 10, 2: 10})
    etat, _ = avancer(etat, (ordre(etat, 2, 1, Move(ship_id=2, target_system_id=2)),), 5)
    assert etat.ships[1].system_id == 2
    arrivees = [e for e in etat.last_tick.events if isinstance(e.payload, Arrived)]
    assert arrivees and arrivees[0].visibility is Visibility.NEARBY
    vus = [type(e.payload) for e in observe(etat, 1, REGLAGES).events]
    assert Arrived in vus
    regen = Event(
        tick=etat.tick,
        seq=0,
        event_schema_version=0,
        rules_version="r",
        actor_id=None,
        actor_kind=None,
        policy_id=None,
        policy_version=None,
        causation_id=None,
        visibility=Visibility.NEARBY,
        payload=DepositRegenerated(deposit_id=2, stock=20000),
    )
    seul = monde((vaisseau(1, 1, 1),))
    seul = msgspec.structs.replace(seul, last_tick=LastTick(events=(regen,), results=()))
    assert observe(seul, 1, REGLAGES).events == ()
    loin = msgspec.structs.replace(seul, ships=(vaisseau(1, 1, 2),))
    assert observe(loin, 1, REGLAGES).events == (regen,)


def test_reglages_publics_et_aucun_autre() -> None:
    obs = observe(monde((vaisseau(1, 1, 1),)), 1, REGLAGES)
    assert (obs.public_tunables.jump_ticks, obs.public_tunables.mining_rate) == (5, 10)
    noms = set(obs.public_tunables.__struct_fields__)
    assert noms == {
        "jump_ticks",
        "mining_rate",
        "tax_rate_bp",
        "price_rules",
        "items",
        "ladder_steps",
        "ladder_block",
        "order_fee_bp",
        "order_durations",
        "max_open_orders",
    }
    assert noms - {"price_rules"} <= set(REGLAGES.__struct_fields__)
    assert obs.public_tunables.price_rules == REGLAGES.price_rules
    for nom in sorted(noms - {"price_rules"}):
        assert getattr(obs.public_tunables, nom) == getattr(REGLAGES, nom), nom


def test_tout_type_de_proximite_a_un_systeme_de_reference() -> None:
    for entite in (System, Deposit, Station, Actor, Ship):
        if Visibility.NEARBY in classes(entite).values():
            assert "system_id" in entite.__struct_fields__, entite
    for type_evenement, classe in CLASSES.items():
        if classe is Visibility.NEARBY:
            champs = set(type_evenement.__struct_fields__)
            assert "system_id" in champs or "deposit_id" in champs, type_evenement


def test_vue_d_un_gisement_hors_de_portee() -> None:
    gisement = Deposit(id=1, system_id=3, ore_id=1, stock=7)
    assert vue(gisement, DepositView, PUBLIQUE).stock is None
    assert vue(gisement, DepositView, A_PORTEE).stock == 7


def _evenement(visibilite: Visibility, charge: object, acteur: int | None = None) -> Event:
    return Event(
        tick=0,
        seq=0,
        event_schema_version=0,
        rules_version="r",
        actor_id=acteur,
        actor_kind=None,
        policy_id=None,
        policy_version=None,
        causation_id=None,
        visibility=visibilite,
        payload=charge,  # type: ignore[arg-type]
    )


def test_un_evenement_public_est_vu_de_tous() -> None:
    public = _evenement(Visibility.PUBLIC, DepositRegenerated(deposit_id=2, stock=20000))
    etat = monde((vaisseau(1, 1, 1),))
    etat = msgspec.structs.replace(etat, last_tick=LastTick(events=(public,), results=()))
    assert observe(etat, 1, REGLAGES).events == (public,)
    assert observe(etat, 9, REGLAGES).events == (public,)


def test_un_evenement_de_proximite_sans_systeme_de_reference_est_refuse() -> None:
    sans_systeme = _evenement(
        Visibility.NEARBY, MiningStarted(ship_id=1, ore_id=1, rate=10), acteur=1
    )
    with pytest.raises(
        ValueError, match="^événement de proximité sans système de référence : MiningStarted$"
    ):
        systeme_de_reference(monde((vaisseau(1, 1, 1),)), sans_systeme)


def test_un_ordre_en_file_et_un_hangar_ont_leurs_classes() -> None:
    publics = {"id", "actor_kind", "station_id", "item_id", "side", "limit_price"}
    publics |= {"remaining", "arrival_tick", "rank"}
    assert {n for n, c in classes(OpenOrder).items() if c is Visibility.PUBLIC} == publics
    assert {n for n, c in classes(OpenOrder).items() if c is not Visibility.PUBLIC} == {
        "actor_id",
        "ship_id",
        "expiry_tick",
        "escrow",
    }
    assert set(classes(OpenOrder).values()) == {Visibility.PUBLIC, Visibility.PRIVATE}
    assert set(classes(Hangar).values()) == {Visibility.PRIVATE}


def test_carnet_echelle_et_ordres_regroupes_par_prix() -> None:
    """Prix fixes à 10 : l'échelle vend 5 × 1000 à 1000 centièmes et achète 5 × 1000 à 1000.
    Les ordres au même prix que l'échelle rejoignent son niveau ; les détenteurs suivent l'ordre
    de `Holder`, sans doublon."""
    station_1 = station(1, 1, (20_000, 0))
    npc = msgspec.structs.replace(en_file(2, 3, Side.SELL, 1000, 7), actor_kind=ActorKind.NPC)
    file = [
        npc,
        en_file(1, 2, Side.SELL, 900, 4),
        en_file(3, 4, Side.SELL, 1000, 2),
        en_file(4, 2, Side.BUY, 1100, 6),
    ]
    vu = carnet(station_1, 1, file, REGLAGES)
    assert (vu.station_id, vu.item_id) == (1, 1)
    assert vu.asks == (
        LevelView(price=900, quantity=4, holders=(Holder.HUMAN,)),
        LevelView(price=1000, quantity=5009, holders=(Holder.STATION, Holder.HUMAN, Holder.NPC)),
    )
    assert vu.bids == (
        LevelView(price=1100, quantity=6, holders=(Holder.HUMAN,)),
        LevelView(price=1000, quantity=5000, holders=(Holder.STATION,)),
    )


def test_carnet_au_plus_dix_niveaux_du_meilleur_au_moins_bon() -> None:
    file = [en_file(i, 2, Side.BUY, 2000 + i, 1) for i in range(1, 13)]
    vu = carnet(station(1, 1), 1, file, REGLAGES)
    assert [n.price for n in vu.bids] == [2000 + i for i in range(12, 2, -1)]
    assert vu.asks == ()  # station sans stock, aucune vente en file


def test_carnets_de_chaque_station_et_objet_et_vue_de_l_acteur() -> None:
    etat = monde((vaisseau(1, 1, 1), vaisseau(2, 2, 1)))
    file = (en_file(1, 1, Side.SELL, 1500, 3), en_file(2, 2, Side.BUY, 500, 4, item_id=2))
    hangars = (
        Hangar(actor_id=1, station_id=1, quantities=(0, 5)),
        Hangar(actor_id=2, station_id=1, quantities=(9, 0)),
    )
    etat = msgspec.structs.replace(
        etat,
        stations=(station(1, 1), station(2, 3)),
        open_orders=file,
        hangars=hangars,
    )
    livres = carnets(etat, REGLAGES)
    assert [(b.station_id, b.item_id) for b in livres] == [(1, 1), (1, 2), (2, 1), (2, 2)]
    assert livres[0].asks[0] == LevelView(price=1500, quantity=3, holders=(Holder.HUMAN,))
    vue_1 = observe(etat, 1, REGLAGES)
    assert vue_1.books == livres
    assert [o.id for o in vue_1.own_orders] == [1]
    assert vue_1.own_orders[0].ship_id == 1
    assert vue_1.hangars == (HangarView(station_id=1, quantities=(0, 5)),)
    assert observe(etat, 1, REGLAGES, books=()).books == ()
    assert [o.id for o in observe(etat, 2, REGLAGES).own_orders] == [2]


def test_l_amarrage_est_vu_a_portee_de_son_systeme() -> None:
    """Le vaisseau 1 s'amarre dans system_1 ; le vaisseau 2, dans system_3, ne voit que
    system_2 et system_3."""
    etat = monde((vaisseau(1, 1, 1), vaisseau(2, 2, 3)))
    etat, _ = avancer(etat, (ordre(etat, 1, 1, Dock(ship_id=1, station_id=1)),))
    amarrages = [e for e in etat.last_tick.events if isinstance(e.payload, Docked)]
    assert amarrages and amarrages[0].visibility is Visibility.NEARBY
    assert Docked in [type(e.payload) for e in observe(etat, 1, REGLAGES).events]
    assert Docked not in [type(e.payload) for e in observe(etat, 2, REGLAGES).events]
    proche = msgspec.structs.replace(etat, ships=(etat.ships[0], vaisseau(2, 2, 2)))
    assert Docked in [type(e.payload) for e in observe(proche, 2, REGLAGES).events]
