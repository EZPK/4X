"""Réglages des règles (docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 2 et 13 ;
docs/designs/niveau-2-j1-commerce.md, « Interfaces » : la liste des objets et le prix).

Les valeurs de M1 sont dans tunables.toml, donnée du paquet lue par le serveur.
"""

from typing import Annotated

import msgspec

from fourx.schema.market import DIX_MILLE, NOMBRE_DE_MINERAIS, Item, Positif, PriceRules
from fourx.schema.types import MAX_INT64

Naturel = Annotated[int, msgspec.Meta(ge=0, le=MAX_INT64)]
PointsDeBase = Annotated[int, msgspec.Meta(ge=0, le=10_000)]


GISEMENTS_PAR_MINERAI = 2


class Tunables(msgspec.Struct, frozen=True):
    """Bornes vérifiées au décodage de tunables.toml (une division par zéro ou un prix nul
    ferait échouer step), puis contrôles croisés du Technical Plan, point 2 (amendement 1)."""

    jump_ticks: Positif
    mining_rate: Positif
    cargo_capacity: Positif
    tax_rate_bp: PointsDeBase  # taux de taxe en points de base
    deposit_stock: Naturel
    regen_ticks: Positif
    budget_regen: Naturel
    budget_max: Naturel
    systems_min: Positif
    systems_max: Positif
    deposits_min: Positif
    deposits_max: Positif
    stations_min: Positif
    stations_max: Positif
    npc_min: Positif
    npc_max: Positif
    extra_links_max: Positif
    max_neighbors: Positif
    # Prix d'un objet selon le stock de la station, en dix-millièmes du prix de base.
    price_high_bp: Positif
    price_low_bp: Positif
    full_stock: Positif
    consumption_ticks: Positif
    consumption_bp: PointsDeBase  # part des stocks consommée, en points de base
    # Les minerais d'abord : l'identifiant d'un objet est son rang, à partir de 1.
    items: tuple[Item, ...]

    @property
    def price_rules(self) -> PriceRules:
        return PriceRules(
            high_bp=self.price_high_bp, low_bp=self.price_low_bp, full_stock=self.full_stock
        )

    def __post_init__(self) -> None:
        for bas, haut in (
            ("systems_min", "systems_max"),
            ("deposits_min", "deposits_max"),
            ("stations_min", "stations_max"),
            ("npc_min", "npc_max"),
        ):
            if getattr(self, bas) > getattr(self, haut):
                raise ValueError(f"{bas} dépasse {haut}")
        if self.price_low_bp > self.price_high_bp:
            raise ValueError("price_low_bp dépasse price_high_bp")
        if len(self.items) < NOMBRE_DE_MINERAIS:
            raise ValueError("la liste des objets commence par les deux minerais")
        cles = sorted(objet.key for objet in self.items)
        if any(a == b for a, b in zip(cles, cles[1:], strict=False)):
            raise ValueError("deux objets ont la même clé")
        for objet in self.items:
            if len(objet.base_prices) < self.stations_max:
                raise ValueError(f"{objet.key} n'a pas un prix de base par station")
            if min(objet.base_prices) * self.price_low_bp < DIX_MILLE:
                raise ValueError(f"une unité de {objet.key} pourrait valoir moins de 1")
        if self.deposits_min < NOMBRE_DE_MINERAIS * GISEMENTS_PAR_MINERAI:
            raise ValueError("deposits_min est inférieur à 4 (deux gisements par minerai)")
        if self.systems_min < self.deposits_max or self.systems_min < self.stations_max:
            raise ValueError("systems_min est inférieur à deposits_max ou à stations_max")
        if self.max_neighbors < 2:
            raise ValueError("max_neighbors est inférieur à 2")
