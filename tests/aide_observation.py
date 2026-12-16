"""Aide aux tests de `policies` et `clients` : observations construites à la main.

Même carte que tests/aide_monde.py : la station dans system_1, le gisement de ore_a (id 1) dans
system_2, celui de ore_b (id 2) dans system_3 ; ore_a payé 10, ore_b payé 15.
"""

import msgspec

from fourx.schema.actors import Activity, ActorKind
from fourx.schema.events import Event
from fourx.schema.market import Holder, Item, PriceRules, station_asks, station_bids
from fourx.schema.observation import (
    ActorView,
    BookView,
    DepositView,
    LevelView,
    Observation,
    OwnShipView,
    PublicTunablesView,
    StationView,
    SystemView,
)
from fourx.schema.results import OrderResult

ACTEUR = 1


def publics(
    *prix: tuple[int, int], jump_ticks: int = 5, mining_rate: int = 10
) -> PublicTunablesView:
    """Les réglages publics, aux prix fixes : `prix` donne ceux de chaque station, par minerai."""
    return PublicTunablesView(
        jump_ticks=jump_ticks,
        mining_rate=mining_rate,
        tax_rate_bp=1000,
        price_rules=PriceRules(high_bp=10_000, low_bp=10_000, full_stock=16_000),
        items=tuple(
            Item(key=cle, volume=1, base_prices=tuple(ligne[rang] for ligne in prix))
            for rang, cle in enumerate(("ore_a", "ore_b"))
        ),
        ladder_steps=5,
        ladder_block=1000,
        order_fee_bp=0,
        order_durations=(100, 1000),
        max_open_orders=50,
    )


def carnets(
    stations: tuple[StationView, ...], reglages: PublicTunablesView
) -> tuple[BookView, ...]:
    """Les carnets des stations, réduits à leur échelle (aucun ordre d'acteur en file)."""
    resultat = []
    for s in stations:
        for item_id, objet in enumerate(reglages.items, start=1):
            base = objet.base_prices[s.id - 1]
            stock = s.stocks[item_id - 1]
            arguments = (
                base,
                stock,
                reglages.price_rules,
                reglages.ladder_steps,
                reglages.ladder_block,
            )
            resultat.append(
                BookView(
                    station_id=s.id,
                    item_id=item_id,
                    bids=tuple(
                        LevelView(price=p, quantity=q, holders=(Holder.STATION,))
                        for p, q in station_bids(*arguments)
                    ),
                    asks=tuple(
                        LevelView(price=p, quantity=q, holders=(Holder.STATION,))
                        for p, q in station_asks(*arguments)
                    ),
                )
            )
    return tuple(resultat)


def station(ident: int, system: int) -> StationView:
    return StationView(id=ident, system_id=system, stocks=(0, 0))


def avec_stations(obs: Observation, *lieux: tuple[int, tuple[int, int]]) -> Observation:
    """L'observation avec une station par couple (système, prix des deux minerais)."""
    stations = tuple(station(i, systeme) for i, (systeme, _) in enumerate(lieux, start=1))
    reglages = publics(*(prix for _, prix in lieux))
    return msgspec.structs.replace(
        obs, stations=stations, public_tunables=reglages, books=carnets(stations, reglages)
    )


def navire(
    ident: int = 1,
    system: int = 1,
    activity: Activity = Activity.IDLE,
    cargo: tuple[int, int] = (0, 0),
    capacity: int = 100,
    route: tuple[int, ...] = (),
    docked: int | None = None,
) -> OwnShipView:
    return OwnShipView(
        id=ident,
        owner_id=ACTEUR,
        system_id=system,
        capacity=capacity,
        activity=activity,
        route=route,
        ticks_to_next_jump=5 if route else 0,
        cargo=cargo,
        mining_ore_id=None,
        mined_since_start=0,
        docked_station_id=docked,
    )


def observation(
    navires: tuple[OwnShipView, ...] = (),
    tick: int = 7,
    stocks: tuple[int | None, int | None] = (20000, 20000),
    prix: tuple[tuple[int, int], ...] = ((10, 15),),
    solde: int = 0,
    evenements: tuple[Event, ...] = (),
    resultats: tuple[OrderResult, ...] = (),
) -> Observation:
    return Observation(
        tick=tick,
        actor_id=ACTEUR,
        systems=(
            SystemView(id=1, neighbors=(2,)),
            SystemView(id=2, neighbors=(1, 3)),
            SystemView(id=3, neighbors=(2,)),
        ),
        deposits=(
            DepositView(id=1, system_id=2, ore_id=1, stock=stocks[0]),
            DepositView(id=2, system_id=3, ore_id=2, stock=stocks[1]),
        ),
        stations=(station(1, 1),),
        actors=(ActorView(id=ACTEUR, kind=ActorKind.HUMAN),),
        own_ships=navires,
        other_ships=(),
        wallet_balance=solde,
        action_budget=10,
        events=evenements,
        results=resultats,
        books=carnets((station(1, 1),), publics(*prix)),
        own_orders=(),
        hangars=(),
        public_tunables=publics(*prix),
    )
