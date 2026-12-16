"""Les frais de mise en file (Technical Plan, point 3, amendement 1)."""

from fourx.core.tunables import Tunables
from fourx.schema.market import order_fee


def fee(queued_quantity: int, limit_price: int, tunables: Tunables) -> int:
    """Les frais de la part d'un ordre qui entre en file, en unités d'argent."""
    return order_fee(queued_quantity, limit_price, tunables.order_fee_bp)
