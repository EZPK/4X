"""Le marché : les objets, le prix et la place en soute.

Document : docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces » ; ADR 0013. Les
règles, les PNJ et l'écran emploient ce même calcul. Il est en nombres entiers, et ses divisions ne
portent que sur des nombres positifs ou nuls.
"""

from typing import Annotated

import msgspec

from fourx.schema.types import MAX_INT64

Positif = Annotated[int, msgspec.Meta(ge=1, le=MAX_INT64)]

DIX_MILLE = 10_000
NOMBRE_DE_MINERAIS = 2  # les premiers objets de la liste


class Item(msgspec.Struct, frozen=True):
    """Un objet échangeable ; son identifiant est son rang dans la liste des objets, à partir de
    1. `base_prices` : un prix de base par station, celui de la station i au rang i."""

    key: str
    volume: Positif
    base_prices: tuple[Positif, ...]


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
