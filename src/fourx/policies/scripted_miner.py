"""La politique du PNJ mineur, référence scriptée du glossaire, en version 4.

Documents : docs/designs/niveau-2-m1-noyau.md, Technical Plan, point 7 ;
docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 5 (les PNJ), et Technical Plan,
point 6, amendement 1.

La politique reste une fonction pure. Sa seule mémoire, d'un tick à l'autre, est l'ensemble des
gisements que le vaisseau a vus vides : `decide` le reçoit et rend l'ensemble à jour, que l'hôte
des PNJ garde et lui repasse à la décision suivante. Avant de décider, `decide` le met à jour à
partir de l'observation : un gisement visible de stock nul y entre ; un gisement visible de stock
positif en sort ; quand tous les gisements du monde y sont, l'ensemble se vide.

Pour chaque vaisseau :
1. en route ou en minage : aucun ordre ;
2. soute pleine, ou non vide dans le système d'une station : chercher la meilleure station pour
   l'objet le plus abondant ; si elle est ici, s'y amarrer, puis mettre tout cet objet en vente
   par un ordre de marché au plus bas niveau d'achat qu'il faut atteindre pour tout écouler dans
   le carnet observé, pour la durée la plus courte ; sinon, si la soute est pleine, y aller ;
3. sinon, aller au gisement au plus grand montant net par tick, ou y miner ;
4. aucun gisement possible : aller vendre comme au point 2, ou rester à l'arrêt.
Un vaisseau amarré qui n'a plus rien à vendre ici se désamarre avant de repartir.
"""

from fourx.policies.cargo import most_abundant
from fourx.policies.gain import best_deposit, best_station, book, walk
from fourx.schema.actors import Activity
from fourx.schema.observation import Observation, OwnShipView
from fourx.schema.orders import (
    Command,
    Dock,
    Mine,
    Move,
    Order,
    OrderCategory,
    PlaceOrder,
    Side,
    Source,
    Undock,
)

POLICY_ID = "scripted_miner"
POLICY_VERSION = 4


def mettre_a_jour(observation: Observation, seen_empty: frozenset[int]) -> frozenset[int]:
    """L'ensemble des gisements vus vides, mis à jour à partir de l'observation."""
    vus = set(seen_empty)
    for d in observation.deposits:
        if d.stock == 0:
            vus.add(d.id)
        elif d.stock is not None:
            vus.discard(d.id)
    tous = {d.id for d in observation.deposits}
    if tous and vus >= tous:
        # Tous les gisements y sont : l'ensemble se vide, et seuls les gisements vus vides à
        # l'instant y rentrent (s'ils sont tous vus vides, l'ensemble reste vide).
        vus = {d.id for d in observation.deposits if d.stock == 0}
        if vus >= tous:
            vus = set()
    return frozenset(vus)


def sell_order(
    observation: Observation, navire: OwnShipView, station_id: int, item_id: int, quantity: int
) -> PlaceOrder:
    """L'ordre de vente de `quantity` unités, depuis la soute, au plus bas niveau d'achat qu'il
    faut atteindre pour tout écouler dans le carnet observé (le moins bon niveau s'il n'y en a
    pas assez), pour la durée la plus courte."""
    carnet = book(observation, station_id, item_id)
    dernier = walk(carnet.bids, quantity)[2] if carnet is not None else None
    return PlaceOrder(
        ship_id=navire.id,
        side=Side.SELL,
        item_id=item_id,
        quantity=quantity,
        limit_price=max(1, dernier or 1),
        duration_ticks=min(observation.public_tunables.order_durations),
        source=Source.CARGO,
    )


def _vendre(observation: Observation, navire: OwnShipView) -> Command | None:
    """Vendre l'objet le plus abondant si la meilleure station est ici (s'y amarrer d'abord) ;
    sinon y aller."""
    abondant = most_abundant(navire.cargo)
    if abondant is None:
        return None
    item_id, quantite = abondant
    station = best_station(observation, navire, navire.system_id, item_id, quantite)
    if station is None:
        return None
    if station.system_id != navire.system_id:
        return Move(ship_id=navire.id, target_system_id=station.system_id)
    if navire.docked_station_id != station.id:
        return Dock(ship_id=navire.id, station_id=station.id)
    return sell_order(observation, navire, station.id, item_id, quantite)


def _commande(
    observation: Observation, navire: OwnShipView, seen_empty: frozenset[int]
) -> Command | None:
    if navire.activity is not Activity.IDLE:
        return None
    vente = _vendre(observation, navire)
    if isinstance(vente, (Dock, PlaceOrder)):
        return vente
    # Soute pleine : aucun gisement ne convient, et le vaisseau part vendre.
    choix = best_deposit(observation, navire, seen_empty)
    if choix is None:
        commande = vente
    else:
        gisement, _ = choix
        if gisement.system_id != navire.system_id:
            commande = Move(ship_id=navire.id, target_system_id=gisement.system_id)
        else:
            commande = Mine(ship_id=navire.id, ore_id=gisement.ore_id)
    if commande is not None and navire.docked_station_id is not None:
        return Undock(ship_id=navire.id)
    return commande


def decide(
    observation: Observation, seen_empty: frozenset[int] = frozenset()
) -> tuple[tuple[Order, ...], frozenset[int]]:
    """Les ordres du PNJ pour le prochain tick, et l'ensemble à jour des gisements vus vides ;
    numéro d'ordre : tick observé × 100 + rang du vaisseau."""
    vus = mettre_a_jour(observation, seen_empty)
    ordres: list[Order] = []
    for rang, navire in enumerate(observation.own_ships):
        commande = _commande(observation, navire, vus)
        if commande is not None:
            ordres.append(
                Order(
                    actor_id=observation.actor_id,
                    number=observation.tick * 100 + rang,
                    category=OrderCategory.PLAYER,
                    policy_id=POLICY_ID,
                    policy_version=POLICY_VERSION,
                    command=commande,
                )
            )
    return tuple(ordres), vus
