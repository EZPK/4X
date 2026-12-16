"""Le hangar d'un acteur dans une station (Technical Plan, point 5 bis, amendement 1)."""

import msgspec.structs

from fourx.core.state import Hangar, Ship, State
from fourx.schema.orders import Direction


def contenu(
    hangars: tuple[Hangar, ...], actor_id: int, station_id: int, n_objets: int
) -> tuple[int, ...]:
    """Les quantités du hangar, par objet ; des zéros s'il n'existe pas."""
    for h in hangars:
        if (h.actor_id, h.station_id) == (actor_id, station_id):
            return h.quantities
    return (0,) * n_objets


def deposer(
    hangars: tuple[Hangar, ...],
    actor_id: int,
    station_id: int,
    item_id: int,
    variation: int,
    n_objets: int,
) -> tuple[Hangar, ...]:
    """Les hangars, où celui de l'acteur dans la station a changé de `variation` unités de
    l'objet ; triés par acteur puis station, sans hangar vide."""
    avant = contenu(hangars, actor_id, station_id, n_objets)
    apres = tuple(q + variation if i == item_id - 1 else q for i, q in enumerate(avant))
    if min(apres) < 0:
        raise ValueError("un hangar ne peut pas contenir une quantité négative")
    autres = [h for h in hangars if (h.actor_id, h.station_id) != (actor_id, station_id)]
    if any(apres):
        autres.append(Hangar(actor_id=actor_id, station_id=station_id, quantities=apres))
    return tuple(sorted(autres, key=lambda h: (h.actor_id, h.station_id)))


def transfer(state: State, ship: Ship, item_id: int, quantity: int, direction: Direction) -> State:
    """L'état après le transfert : `LOAD` du hangar de la station d'amarrage vers la soute,
    `UNLOAD` l'inverse. Les contrôles sont faits par `step`."""
    station_id = ship.docked_station_id
    if station_id is None:
        raise ValueError("transfert d'un vaisseau qui n'est pas à quai")
    sens = 1 if direction is Direction.LOAD else -1
    n_objets = len(ship.cargo)
    cargo = tuple(q + sens * quantity if i == item_id - 1 else q for i, q in enumerate(ship.cargo))
    vaisseau = msgspec.structs.replace(ship, cargo=cargo)
    return msgspec.structs.replace(
        state,
        ships=tuple(vaisseau if s.id == ship.id else s for s in state.ships),
        hangars=deposer(
            state.hangars, ship.owner_id, station_id, item_id, -sens * quantity, n_objets
        ),
    )
