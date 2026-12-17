"""Tests de propriétés sur des parties générées (docs/designs/niveau-2-m1-noyau.md, plan détaillé,
point 19). Profil hypothesis « ci » : sans hasard ni délai (tests/conftest.py)."""

from typing import Any

import msgspec
import msgspec.structs
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from fourx.core.fingerprints import fingerprints
from fourx.core.observe import classes, observe, portee, systeme_de_reference
from fourx.core.state import Actor, Deposit, Ship, State, Station, System
from fourx.core.step import ORDRES_DE_VAISSEAU, step
from fourx.core.tunables import Tunables
from fourx.schema.ledger import AccountKind
from fourx.schema.observation import (
    ActorView,
    DepositView,
    OtherShipView,
    OwnShipView,
    StationView,
    SystemView,
)
from fourx.schema.orders import (
    CancelOrder,
    Direction,
    Dock,
    Mine,
    Move,
    PlaceOrder,
    Side,
    Source,
    SubmittedOrder,
    Transfer,
    Undock,
)
from fourx.schema.results import RefusalCode
from fourx.schema.types import MAX_INT64, MIN_INT64
from fourx.schema.visibility import Visibility
from fourx.tools.invariants import InvariantChecker
from tests.aide_carte import verifier_carte
from tests.aide_monde import PRIX_VARIABLES, REGLAGES, avec_argent, monde, ordre, station, vaisseau

pytestmark = pytest.mark.proprietes

commandes = st.one_of(
    st.builds(Move, ship_id=st.integers(1, 4), target_system_id=st.integers(1, 4)),
    st.builds(Mine, ship_id=st.integers(1, 4), ore_id=st.integers(1, 3)),
    st.builds(Dock, ship_id=st.integers(1, 4), station_id=st.integers(0, 2)),
    st.builds(Undock, ship_id=st.integers(1, 4)),
    st.builds(
        PlaceOrder,
        ship_id=st.integers(1, 4),
        side=st.sampled_from(Side),
        item_id=st.integers(0, 3),
        quantity=st.integers(-2, 120),
        limit_price=st.integers(-1, 2500),
        duration_ticks=st.sampled_from((100, 1000, 7)),
        source=st.sampled_from(Source),
    ),
    st.builds(CancelOrder, ship_id=st.integers(1, 4), open_order_id=st.integers(0, 6)),
    st.builds(
        Transfer,
        ship_id=st.integers(1, 4),
        item_id=st.integers(0, 3),
        quantity=st.integers(-2, 120),
        direction=st.sampled_from(Direction),
    ),
)
tour = st.lists(st.tuples(st.integers(1, 3), st.integers(0, 6), commandes), max_size=6)
partie = st.tuples(
    st.integers(0, 2**32),
    st.integers(0, 40),
    st.integers(2, 12),
    st.lists(tour, min_size=1, max_size=25),
)


def jouer(
    graine: int, stock: int, regen: int, tours: list[list[Any]]
) -> list[tuple[State, State, tuple[Any, ...]]]:
    reglages = msgspec.structs.replace(
        REGLAGES,
        deposit_stock=stock,
        regen_ticks=regen,
        jump_ticks=2,
        full_stock=200,
        consumption_ticks=2,
        **PRIX_VARIABLES,
    )
    etat = monde(
        (
            vaisseau(1, 1, 2),
            vaisseau(2, 2, 2),
            vaisseau(3, 3, 3, cargo=(5, 5)),
            vaisseau(4, 1, 1, cargo=(50, 0)),
        ),
        stocks=(stock, stock),
        reglages=reglages,
    )
    etat = avec_argent(etat, {1: 500, 2: 500, 3: 100})
    etat = msgspec.structs.replace(etat, stations=(station(1, 1, (80, 30)),))
    ticks = []
    for ordres_du_tour in tours:
        soumis = tuple(ordre(etat, a, n, c) for a, n, c in ordres_du_tour)
        apres, evenements = step(etat, soumis, graine, reglages)
        ticks.append((etat, apres, evenements))
        etat = apres
    return ticks


@settings(max_examples=60)
@given(partie)
def test_invariants_apres_chaque_tick(p: tuple[int, int, int, list[list[Any]]]) -> None:
    """Les trois invariants par le vérificateur de `tools` (docs/designs/
    niveau-2-m2-observabilite.md, Technical Plan, point 5), plus les contrôles propres à ce test :
    capacité des soutes, budget, suite des `seq`."""
    verificateur = None
    for avant, apres, evenements in jouer(*p):
        if verificateur is None:
            verificateur = InvariantChecker(avant)
        assert verificateur.check(avant, apres, evenements) == ()
        assert all(sum(v.cargo) <= v.capacity for v in apres.ships)
        assert all(0 <= a.action_budget <= 10 for a in apres.actors)
        assert all(c.balance >= 0 for c in apres.ledger.accounts if c.owner_id is not None)
        assert [e.seq for e in evenements] == list(range(len(evenements)))


@settings(max_examples=40)
@given(partie)
def test_deux_executions_memes_empreintes(p: tuple[int, int, int, list[list[Any]]]) -> None:
    premiere = [fingerprints(apres) for _, apres, _ in jouer(*p)]
    seconde = [fingerprints(apres) for _, apres, _ in jouer(*p)]
    assert premiere == seconde


def entiers(valeur: Any) -> list[int]:
    if isinstance(valeur, bool):
        return []
    if isinstance(valeur, int):
        return [valeur]
    if isinstance(valeur, tuple):
        return [i for v in valeur for i in entiers(v)]
    if isinstance(valeur, msgspec.Struct):
        return [i for f in valeur.__struct_fields__ for i in entiers(getattr(valeur, f))]
    return []


@settings(max_examples=30)
@given(partie)
def test_entiers_sur_64_bits(p: tuple[int, int, int, list[list[Any]]]) -> None:
    for _, apres, _ in jouer(*p):
        assert all(MIN_INT64 <= i <= MAX_INT64 for i in entiers(apres))


SOURCES = {
    SystemView: System,
    DepositView: Deposit,
    StationView: Station,
    ActorView: Actor,
    OwnShipView: Ship,
    OtherShipView: Ship,
}


@settings(max_examples=30)
@given(partie)
def test_visibilite_des_observations(p: tuple[int, int, int, list[list[Any]]]) -> None:
    for _, apres, _ in jouer(*p):
        for acteur in (1, 2, 3):
            obs = observe(apres, acteur, REGLAGES)
            a_portee = portee(apres, acteur)
            for liste in (
                obs.systems,
                obs.deposits,
                obs.stations,
                obs.actors,
                obs.own_ships,
                obs.other_ships,
            ):
                for v in liste:
                    source = classes(SOURCES[type(v)])
                    detient = isinstance(v, OwnShipView)
                    for champ in v.__struct_fields__:
                        classe = source[champ]
                        if classe is Visibility.NEARBY and not detient:
                            proche = getattr(v, "system_id", None) in a_portee
                            assert proche or getattr(v, champ) is None, (v, champ)
                            continue
                        assert classe is Visibility.PUBLIC or (
                            classe in (Visibility.PRIVATE, Visibility.NEARBY) and detient
                        )
            assert all(v.system_id in a_portee for v in obs.other_ships)
            vaisseaux_proches = sorted(
                v.id for v in apres.ships if v.owner_id != acteur and v.system_id in a_portee
            )
            assert sorted(v.id for v in obs.other_ships) == vaisseaux_proches
            assert all(v.owner_id == acteur for v in obs.own_ships)
            assert all(v.owner_id != acteur for v in obs.other_ships)
            portefeuille = next(
                c
                for c in apres.ledger.accounts
                if c.kind is AccountKind.PERSONAL_WALLET and c.owner_id == acteur
            )
            assert obs.wallet_balance == portefeuille.balance
            assert all(
                e.visibility is Visibility.PUBLIC
                or (e.visibility is Visibility.PRIVATE and e.actor_id == acteur)
                or (
                    e.visibility is Visibility.NEARBY and systeme_de_reference(apres, e) in a_portee
                )
                for e in obs.events
            )
            caches = [
                e
                for e in apres.last_tick.events
                if e.visibility is Visibility.NEARBY
                and systeme_de_reference(apres, e) not in a_portee
            ]
            assert not any(e in obs.events for e in caches)
            assert all(r.recipient_actor_id == acteur for r in obs.results)


@settings(max_examples=30)
@given(
    st.lists(
        st.tuples(st.integers(1, 3), st.integers(0, 6), commandes),
        max_size=8,
        unique_by=lambda o: (o[0], o[1]),
    )
)
def test_chaque_ordre_recoit_un_resultat(ordres_bruts: list[Any]) -> None:
    etat = avec_argent(monde((vaisseau(1, 1, 2), vaisseau(2, 2, 1, cargo=(0, 10)))), {2: 300})
    etat = msgspec.structs.replace(etat, stations=(station(1, 1, (50, 10)),))
    soumis: tuple[SubmittedOrder, ...] = tuple(ordre(etat, a, n, c) for a, n, c in ordres_bruts)
    apres, _ = step(etat, soumis, 1, REGLAGES)
    assert len(apres.last_tick.results) == len(soumis)
    for r in apres.last_tick.results:
        assert r.accepted == (r.refusal is None)
        assert r.refusal is None or isinstance(r.refusal, RefusalCode)
    acceptes = {
        (r.order_id.actor_id, r.order_id.number) for r in apres.last_tick.results if r.accepted
    }
    vus = [
        (s.order.actor_id, s.order.command.ship_id)
        for s in soumis
        if (s.order.actor_id, s.order.number) in acceptes
        and isinstance(s.order.command, ORDRES_DE_VAISSEAU)
    ]
    assert len(vus) == len(set(vus))


def test_reglages_valides() -> None:
    assert isinstance(REGLAGES, Tunables)


@pytest.mark.parametrize("graine", range(1, 51))
def test_disposition_et_grille_de_la_carte(graine: int) -> None:
    """La carte rétro sur 50 graines (Technical Plan, point 7 ter, disposition de la carte) :
    chaque système une fois, dans le carré, sans recouvrement des boîtes ; au zoom 1, en 72 × 27
    et en 52 × 21, chaque case d'un système dans la grille, aucune sur celle d'un autre, et au
    moins une case libre entre deux systèmes. Les graines 1 à 2 000 : marque `lent`
    (tests/clients/test_force_layout.py)."""
    verifier_carte(graine)
