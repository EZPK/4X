"""L'amarrage (Technical Plan, point 3, amendement 1)."""

import msgspec.structs

from fourx.core.state import Ship, State


def _remplacer(state: State, vaisseau: Ship) -> State:
    return msgspec.structs.replace(
        state, ships=tuple(vaisseau if s.id == vaisseau.id else s for s in state.ships)
    )


def dock(state: State, ship: Ship, station_id: int) -> State:
    """L'état où le vaisseau est amarré à la station."""
    return _remplacer(state, msgspec.structs.replace(ship, docked_station_id=station_id))


def undock(state: State, ship: Ship) -> State:
    """L'état où le vaisseau n'est plus amarré."""
    return _remplacer(state, msgspec.structs.replace(ship, docked_station_id=None))
