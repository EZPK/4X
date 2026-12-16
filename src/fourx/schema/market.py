"""Le marché : les objets, le prix et la place en soute.

Document : docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces » et « Interfaces
(amendement 1) » ; ADR 0013 et 0015. Les règles, les PNJ et l'écran emploient ce même calcul. Il
est en nombres entiers, et ses divisions ne portent que sur des nombres positifs ou nuls. Les
montants sont en unités d'argent ; les prix unitaires de l'échelle et des ordres, en centièmes.
"""

import enum
from typing import Annotated

import msgspec

from fourx.schema.types import MAX_INT64

Positif = Annotated[int, msgspec.Meta(ge=1, le=MAX_INT64)]
Naturel = Annotated[int, msgspec.Meta(ge=0, le=MAX_INT64)]

DIX_MILLE = 10_000
CENT = 100
UN_MILLION = 1_000_000
NOMBRE_DE_MINERAIS = 2  # les premiers objets de la liste


class Holder(enum.Enum):
    """Qui détient une offre d'un carnet : la station (son échelle) ou un type d'acteur."""

    STATION = "station"
    HUMAN = "human"
    AI_PLAYER = "ai_player"
    NPC = "npc"


class Item(msgspec.Struct, frozen=True):
    """Un objet échangeable ; son identifiant est son rang dans la liste des objets, à partir de
    1. `base_prices` : un prix de base par station, celui de la station i au rang i."""

    key: str
    volume: Positif
    base_prices: tuple[Positif, ...]
    start_stock: Naturel = 0  # stock de départ dans chaque station (réglage de développement)


class PriceRules(msgspec.Struct, frozen=True):
    """Le prix baisse en ligne droite de `high_bp` (stock nul) à `low_bp` (stock plein), en
    dix-millièmes du prix de base."""

    high_bp: Positif
    low_bp: Positif
    full_stock: Positif


def _cumul(base: int, stock: int, rules: PriceRules) -> int:
    """La somme payée pour faire passer le stock de 0 à `stock`, multipliée par `_diviseur`."""
    plein, haut, bas = rules.full_stock, rules.high_bp, rules.low_bp
    m = min(stock, plein)
    return base * (2 * plein * haut * m - (haut - bas) * m * m + 2 * plein * bas * (stock - m))


def _diviseur(rules: PriceRules) -> int:
    return 2 * DIX_MILLE * rules.full_stock


def posted_price(base: int, stock: int, rules: PriceRules) -> int:
    """Le prix affiché, avant taxe, en centièmes."""
    plein, haut, bas = rules.full_stock, rules.high_bp, rules.low_bp
    return base * (haut * plein - (haut - bas) * min(stock, plein)) // (100 * plein)


def sale_amount(base: int, stock: int, quantity: int, rules: PriceRules) -> int:
    """Le montant d'une vente à la station, avant taxe. Découper la vente ne change pas le total."""
    diviseur = _diviseur(rules)
    return (
        _cumul(base, stock + quantity, rules) // diviseur - _cumul(base, stock, rules) // diviseur
    )


def purchase_cost(base: int, stock: int, quantity: int, rules: PriceRules) -> int:
    """Le coût d'un achat à la station, arrondi au-dessus : acheter puis revendre sur place ne
    rapporte ainsi jamais d'argent."""
    diviseur = _diviseur(rules)
    exact = _cumul(base, stock, rules) - _cumul(base, stock - quantity, rules)
    return (exact + diviseur - 1) // diviseur


def sale_tax(amount: int, tax_rate_bp: int) -> int:
    """La taxe d'une vente, arrondie au-dessus."""
    return (amount * tax_rate_bp + DIX_MILLE - 1) // DIX_MILLE


def used_volume(cargo: tuple[int, ...], items: tuple[Item, ...]) -> int:
    """Le volume occupé en soute."""
    return sum(q * objet.volume for q, objet in zip(cargo, items, strict=True))


def room_for(capacity: int, cargo: tuple[int, ...], items: tuple[Item, ...], item_id: int) -> int:
    """Le nombre d'unités de l'objet qui tiennent encore en soute."""
    libre = max(0, capacity - used_volume(cargo, items))
    return libre // items[item_id - 1].volume


def station_asks(
    base: int, stock: int, rules: PriceRules, steps: int, block: int
) -> tuple[tuple[int, int], ...]:
    """Les offres de vente de la station, du moins cher au plus cher : (prix en centièmes,
    quantité). L'offre k couvre les `block` unités au-dessous de stock − k × block, ou ce qui
    reste ; son prix est le coût de cette tranche, par unité, arrondi vers le haut."""
    offres: list[tuple[int, int]] = []
    for k in range(steps):
        haut = stock - k * block
        quantite = min(block, haut)
        if quantite <= 0:
            break
        cout = purchase_cost(base, haut, quantite, rules)
        offres.append(((cout * CENT + quantite - 1) // quantite, quantite))
    return tuple(offres)


def station_bids(
    base: int, stock: int, rules: PriceRules, steps: int, block: int
) -> tuple[tuple[int, int], ...]:
    """Les offres d'achat de la station, du plus cher au moins cher : (prix en centièmes,
    quantité). L'offre k couvre les `block` unités au-dessus de stock + k × block ; son prix est le
    montant de vente de cette tranche, par unité, arrondi vers le bas."""
    return tuple(
        (sale_amount(base, stock + k * block, block, rules) * CENT // block, block)
        for k in range(steps)
    )


def trade_amount(quantity: int, price: int) -> int:
    """Ce que paie l'acheteur d'une exécution : quantité × prix ÷ 100, arrondi vers le bas."""
    return quantity * price // CENT


def escrow_amount(quantity: int, limit_price: int) -> int:
    """Le séquestre d'un ordre d'achat : quantité × prix limite ÷ 100, arrondi vers le haut."""
    return (quantity * limit_price + CENT - 1) // CENT


def order_fee(queued_quantity: int, limit_price: int, fee_bp: int) -> int:
    """Les frais de la part d'un ordre qui entre en file, en unités d'argent : quantité × prix
    limite × fee_bp ÷ 1 000 000, arrondi vers le haut ; au moins 1 si `fee_bp` est positif."""
    if fee_bp <= 0 or queued_quantity <= 0:
        return 0
    frais = (queued_quantity * limit_price * fee_bp + UN_MILLION - 1) // UN_MILLION
    return max(1, frais)
