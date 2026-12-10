"""Adaptation des scénarios aux changements de noms de J1 et de son amendement 1.

Documents : docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces » et point 3 ;
« Interfaces (amendement 1) » et point 8 quater.

Chemin protégé. Une pull request de fonctionnalité ne peut pas modifier les étapes : ce module
construit donc réglages, stations, ordres et événements avec les noms que le code déclare, ceux de
M1, de J1 ou de l'amendement 1 de J1. Il n'importe le code de `fourx` qu'à l'appel. Il est retiré
par les premières pull requests de tests du prochain amendement de J1, ou de J2 s'il vient avant.

Les réglages de test ont des prix fixes : le prix ne dépend pas du stock, et les stations ne
consomment rien. Un scénario qui veut des prix variables donne ses propres réglages du prix.
"""

import importlib
from typing import Any

import msgspec

PRIX_FIXES: dict[str, int] = {"price_high_bp": 10_000, "price_low_bp": 10_000, "consumption_bp": 0}
MARCHE_DE_TEST: dict[str, int] = {**PRIX_FIXES, "full_stock": 16_000, "consumption_ticks": 200}
# Valeurs de test des réglages de l'amendement 1 : frais nuls, pour que les montants des scénarios
# de J1 ne changent pas ; une durée courte de 100 ticks, pour les scénarios d'expiration.
FILES_DE_TEST: dict[str, Any] = {
    "order_fee_bp": 0,
    "order_durations": (100, 28_800, 86_400, 201_600),
    "ladder_steps": 5,
    "ladder_block": 1000,
    "max_open_orders": 50,
    "hauler_count": 0,
    "npc_start_money": 0,
}


def _module(nom: str) -> Any:
    return importlib.import_module(nom)


def _champs(type_struct: Any) -> set[str]:
    return {f.name for f in msgspec.structs.fields(type_struct)}


def avec_files() -> bool:
    """Vrai quand le code déclare les ordres de marché de l'amendement 1."""
    return hasattr(_module("fourx.schema.orders"), "PlaceOrder")


def enum(nom: str) -> Any:
    """Une énumération de l'amendement 1 (`Side`, `Source`, `Direction`, `Holder`), cherchée dans
    `schema/orders.py`, puis dans `schema/market.py`."""
    for module in ("fourx.schema.orders", "fourx.schema.market"):
        trouve = getattr(_module(module), nom, None)
        if trouve is not None:
            return trouve
    raise AttributeError(f"énumération {nom} introuvable")


# --- Réglages


def construire_tunables(reglages: dict[str, Any]) -> Any:
    """`Tunables` à partir de réglages aux noms de M1 (`station_ore_prices` : une ligne par
    station). `objets_en_plus` : des triplets (clé, volume, prix de base par station), ou des
    quadruplets dont le dernier terme est le stock de départ (`Item.start_stock`)."""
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
        valeurs["items"] = tuple(
            item(key=o[0], volume=o[1], base_prices=o[2], **_stock_de_depart(o)) for o in objets
        )
        valeurs = {**MARCHE_DE_TEST, **valeurs}
        if "order_durations" in _champs(tunables):
            valeurs = {**FILES_DE_TEST, **valeurs}
    return tunables(**valeurs)


def _stock_de_depart(objet: tuple[Any, ...]) -> dict[str, int]:
    return {"start_stock": objet[3]} if len(objet) > 3 else {}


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
        # Un objet sans stock donné part de son stock de départ, s'il en a un (amendement 1).
        depart = [getattr(objet, "start_stock", 0) for objet in tunables.items]
        rangs = range(1, nombre_d_objets(tunables) + 1)
        return type_station(
            id=ident,
            system_id=system_id,
            stocks=tuple(stocks.get(r, depart[r - 1]) for r in rangs),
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


def a_quai(etat: Any, ship_id: int) -> Any:
    """Pour un état construit à la main : l'état où le vaisseau est amarré à la station de son
    système, quand le code déclare les ordres de l'amendement 1 (`PlaceOrder`, `Dock`…) ; l'état
    inchangé sinon, ou sans station dans ce système."""
    if not avec_files():
        return etat
    navire = next(v for v in etat.ships if v.id == ship_id)
    station = next((s for s in etat.stations if s.system_id == navire.system_id), None)
    if station is None:
        return etat
    navires = tuple(
        msgspec.structs.replace(v, docked_station_id=station.id) if v.id == ship_id else v
        for v in etat.ships
    )
    return msgspec.structs.replace(etat, ships=navires)


def amarrer(serveur: Any, acteur: str) -> None:
    """Dans une partie jouée par le serveur des scénarios (`steps_partie.Serveur`, où `acteur` est
    le nom de l'acteur) : si le code déclare les ordres de l'amendement 1 et que le vaisseau n'est
    pas amarré, envoie `Dock` vers la station de son système, puis joue 1 tick."""
    if not avec_files():
        return
    navire = serveur.vaisseau(acteur)
    if navire.docked_station_id is not None:
        return
    stations = [s for s in serveur.derniere(acteur).stations if s.system_id == navire.system_id]
    assert len(stations) == 1, stations
    dock = _module("fourx.schema.orders").Dock
    serveur.envoyer(acteur, dock(ship_id=navire.id, station_id=stations[0].id))
    serveur.jeu.advance(1)


def ordre_de_vente(ship_id: int, item_id: int, quantity: int, tunables: Any) -> Any:
    """Un `Sell`, ou un `PlaceOrder` de vente au prix limite 1, de la plus courte durée, depuis
    la soute : il rencontre toute l'échelle d'achat de la station."""
    orders = _module("fourx.schema.orders")
    if avec_files():
        return orders.PlaceOrder(
            ship_id=ship_id,
            side=enum("Side").SELL,
            item_id=item_id,
            quantity=quantity,
            limit_price=1,
            duration_ticks=min(tunables.order_durations),
            source=enum("Source").CARGO,
        )
    nom = "item_id" if "item_id" in _champs(orders.Sell) else "ore_id"
    return orders.Sell(ship_id=ship_id, quantity=quantity, **{nom: item_id})


def ordre_d_achat(
    ship_id: int, item_id: int, quantity: int, tunables: Any, stock: int, base: int
) -> Any:
    """Un `Buy`, ou un `PlaceOrder` d'achat au prix de l'offre la plus chère de l'échelle de vente
    d'une station de ce stock et de ce prix de base, de la plus courte durée."""
    orders = _module("fourx.schema.orders")
    if not avec_files():
        return orders.Buy(ship_id=ship_id, item_id=item_id, quantity=quantity)
    offres = _module("fourx.schema.market").station_asks(
        base, stock, tunables.price_rules, tunables.ladder_steps, tunables.ladder_block
    )
    assert offres, "la station n'a aucune offre de vente"
    return orders.PlaceOrder(
        ship_id=ship_id,
        side=enum("Side").BUY,
        item_id=item_id,
        quantity=quantity,
        limit_price=offres[-1][0],
        duration_ticks=min(tunables.order_durations),
        source=enum("Source").CARGO,
    )


def objet_vendu(vente: Any) -> int:
    return int(vente.item_id if hasattr(vente, "item_id") else vente.ore_id)


def _execution(side: str, item_id: int, quantity: int, payment: int, tax: int) -> Any:
    """Un `OrderFilled` du vaisseau 1 dans la station 1, contre la station."""
    return _module("fourx.schema.events").OrderFilled(
        ship_id=1,
        open_order_id=None,
        station_id=1,
        item_id=item_id,
        side=enum("Side")[side],
        quantity=quantity,
        payment=payment,
        tax=tax,
        counterparty=enum("Holder").STATION,
    )


def evenement_de_vente(item_id: int, quantity: int, price: int, tax: int) -> Any:
    """La charge utile d'une vente construite à la main, par le vaisseau 1 dans la station 1 ;
    `price` en unités d'argent : un `Sale`, ou un `OrderFilled` de vente contre la station."""
    if avec_files():
        return _execution("SELL", item_id, quantity, quantity * price, tax)
    sale = _module("fourx.schema.events").Sale
    communs = {"ship_id": 1, "quantity": quantity, "payment": quantity * price, "tax": tax}
    if "item_id" in _champs(sale):
        return sale(station_id=1, item_id=item_id, **communs)
    return sale(ore_id=item_id, price=price, **communs)


def echange_de_vente(item_id: int, quantity: int, price: int) -> Any:
    """L'exécution publique (`Trade`) qui accompagne `evenement_de_vente` : un PNJ vend à la
    station 1, au prix `price` en unités (× 100 en centièmes). `None` sans l'amendement 1."""
    if not avec_files():
        return None
    holder = enum("Holder")
    return _module("fourx.schema.events").Trade(
        station_id=1,
        item_id=item_id,
        quantity=quantity,
        price=price * 100,
        buyer_kind=holder.STATION,
        seller_kind=holder.NPC,
    )


def evenement_d_achat(item_id: int, quantity: int, price: int) -> Any:
    """La charge utile d'un achat construit à la main, par le vaisseau 1 à la station 1 ;
    `price` en unités : un `Purchase`, ou un `OrderFilled` d'achat contre la station."""
    if avec_files():
        return _execution("BUY", item_id, quantity, quantity * price, 0)
    return _module("fourx.schema.events").Purchase(
        ship_id=1, station_id=1, item_id=item_id, quantity=quantity, payment=quantity * price
    )


def _type(nom: str) -> Any:
    return getattr(_module("fourx.schema.events"), nom, None)


def _execution_de_cote(payload: Any, side: str) -> bool:
    filled = _type("OrderFilled")
    return filled is not None and isinstance(payload, filled) and payload.side.name == side


def est_vente(payload: Any) -> bool:
    """Vrai pour un `Sale`, ou un `OrderFilled` de vente ; un `Trade` n'en est pas une."""
    sale = _type("Sale")
    return (sale is not None and isinstance(payload, sale)) or _execution_de_cote(payload, "SELL")


def est_achat(payload: Any) -> bool:
    """Vrai pour un `Purchase`, ou un `OrderFilled` d'achat."""
    purchase = _type("Purchase")
    return (purchase is not None and isinstance(payload, purchase)) or _execution_de_cote(
        payload, "BUY"
    )


def achat_a_une_station(payload: Any) -> bool:
    """Vrai pour un `Purchase`, ou un `OrderFilled` d'achat contre une station."""
    if _execution_de_cote(payload, "BUY"):
        return bool(payload.counterparty.name == "STATION")
    return est_achat(payload)


def montant(payload: Any) -> int:
    return int(payload.payment)


def motif_de_vente() -> Any:
    raison = _module("fourx.schema.ledger").Reason
    return raison["ITEM_SALE" if "ITEM_SALE" in raison.__members__ else "ORE_SALE"]
