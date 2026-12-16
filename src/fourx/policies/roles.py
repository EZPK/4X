"""Le rôle de chaque PNJ (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 6,
amendement 1, et « Interfaces (amendement 1) ») : les `hauler_count` PNJ de plus grands
identifiants sont transporteurs, les autres mineurs."""

from collections.abc import Callable

from fourx.policies import hauler, scripted_miner
from fourx.schema.observation import Observation
from fourx.schema.orders import Order

Politique = Callable[[Observation, frozenset[int]], tuple[tuple[Order, ...], frozenset[int]]]


def decide_for(npc_ids: tuple[int, ...], hauler_count: int) -> dict[int, Politique]:
    """La fonction de décision de chaque PNJ, par identifiant."""
    tries = sorted(npc_ids)
    transporteurs = tries[len(tries) - hauler_count :] if hauler_count > 0 else []
    return {
        npc_id: hauler.decide if npc_id in transporteurs else scripted_miner.decide
        for npc_id in tries
    }
