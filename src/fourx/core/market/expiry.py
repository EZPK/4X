"""L'expiration des ordres en file (Technical Plan, point 3, amendement 1)."""

from fourx.core.state import OpenOrder, State


def expired(state: State, tick: int) -> tuple[OpenOrder, ...]:
    """Les ordres en file dont le tick d'expiration vaut `tick`, par identifiant."""
    return tuple(o for o in state.open_orders if o.expiry_tick == tick)
