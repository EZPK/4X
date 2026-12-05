"""Adaptation des scénarios au changement de noms de J1.

Document : docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces » et point 3.

Chemin protégé. Une pull request de fonctionnalité ne peut pas modifier les étapes : ce module
construit donc réglages, stations, ordres et événements avec les noms que le code déclare, ceux de
M1 ou ceux de J1. Il n'importe le code de `fourx` qu'à l'appel. Il est retiré avec les premières
pull requests de tests de J2.

Les réglages de test ont des prix fixes : le prix ne dépend pas du stock, et les stations ne
consomment rien. Un scénario qui veut des prix variables donne ses propres réglages du prix.
"""

import importlib
from typing import Any

import msgspec

PRIX_FIXES: dict[str, int] = {"price_high_bp": 10_000, "price_low_bp": 10_000, "consumption_bp": 0}
MARCHE_DE_TEST: dict[str, int] = {**PRIX_FIXES, "full_stock": 16_000, "consumption_ticks": 200}


def _module(nom: str) -> Any:
    return importlib.import_module(nom)


def _champs(type_struct: Any) -> set[str]:
    return {f.name for f in msgspec.structs.fields(type_struct)}


# --- Réglages


def construire_tunables(reglages: dict[str, Any]) -> Any:
    """`Tunables` à partir de réglages aux noms de M1 (`station_ore_prices` : une ligne par
    station). `objets_en_plus` : des triplets (clé, volume, prix de base par station)."""
    tunables = _module("fourx.core.tunables").Tunables
    valeurs = dict(reglages)
    if "items" in _champs(tunables):
        item = _module("fourx.schema.market").Item
        lignes = valeurs.pop("station_ore_prices")
        objets = [
            (f"ore_{lettre}", 1, tuple(ligne[rang] for ligne in lignes))
            for rang, lettre in enumerate("ab")
        ]
        objets += valeurs.pop("objets_en_plus", [])
        valeurs["items"] = tuple(item(key=k, volume=v, base_prices=p) for k, v, p in objets)
        valeurs = {**MARCHE_DE_TEST, **valeurs}
    return tunables(**valeurs)


def a_prix_fixes(tunables: Any) -> Any:
    """Les mêmes réglages, avec des prix fixes."""
    if "items" not in _champs(type(tunables)):
        return tunables
    return msgspec.structs.replace(tunables, **PRIX_FIXES)


def nombre_d_objets(tunables: Any) -> int:
    if hasattr(tunables, "items"):
        return len(tunables.items)
    return len(tunables.station_ore_prices[0])


# --- État et observation


def station(tunables: Any, ident: int, system_id: int, stocks: dict[int, int]) -> Any:
    """Une station de l'état ; `stocks` : identifiant d'objet → quantité."""
    type_station = _module("fourx.core.state").Station
    if "stocks" in _champs(type_station):
        rangs = range(1, nombre_d_objets(tunables) + 1)
        return type_station(
            id=ident, system_id=system_id, stocks=tuple(stocks.get(r, 0) for r in rangs)
        )
    assert not stocks, "les stations de M1 n'ont pas de stock"
    return type_station(
        id=ident, system_id=system_id, ore_prices=tuple(tunables.station_ore_prices[ident - 1])
    )


def prix_de_base(observation: Any, vue_station: Any, item_id: int) -> int:
    """Le prix de base d'un objet dans une station, lu dans l'observation."""
    if hasattr(vue_station, "ore_prices"):
        return int(vue_station.ore_prices[item_id - 1])
    objet = observation.public_tunables.items[item_id - 1]
    return int(objet.base_prices[vue_station.id - 1])


# --- Ordres, événements et écritures


def ordre_de_vente(ship_id: int, item_id: int, quantity: int) -> Any:
    sell = _module("fourx.schema.orders").Sell
    nom = "item_id" if "item_id" in _champs(sell) else "ore_id"
    return sell(ship_id=ship_id, quantity=quantity, **{nom: item_id})


def objet_vendu(vente: Any) -> int:
    return int(vente.item_id if hasattr(vente, "item_id") else vente.ore_id)


def evenement_de_vente(item_id: int, quantity: int, price: int, tax: int) -> Any:
    """La charge utile d'une vente construite à la main, par le vaisseau 1 dans la station 1."""
    sale = _module("fourx.schema.events").Sale
    communs = {"ship_id": 1, "quantity": quantity, "payment": quantity * price, "tax": tax}
    if "item_id" in _champs(sale):
        return sale(station_id=1, item_id=item_id, **communs)
    return sale(ore_id=item_id, price=price, **communs)


def motif_de_vente() -> Any:
    raison = _module("fourx.schema.ledger").Reason
    return raison["ITEM_SALE" if "ITEM_SALE" in raison.__members__ else "ORE_SALE"]
