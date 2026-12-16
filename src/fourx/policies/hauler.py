"""La politique du PNJ transporteur, en version 1.

Document : docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 6, amendement 1.

Le transporteur ne garde aucune mémoire d'un tick à l'autre : il décide à partir de l'observation
seule, un ordre par tick, pour son vaisseau. Il achète dans une station A et revend dans une
station B, là où le gain par tick de trajet est le plus grand. À chaque tick, vaisseau à l'arrêt :
1. amarré à une station où l'un de ses ordres de vente, placé à une visite précédente, est encore
   en file : il l'annule ;
2. amarré à une station où son hangar contient des objets : il les charge ;
3. amarré à la station de vente de sa cargaison : il met toute la soute en vente, au prix de la
   meilleure offre d'achat, pour un jour ;
4. avec de la marchandise ailleurs : il va à la station de vente et s'y amarre ;
5. sans marchandise : il choisit un voyage (objet, A, B) ; sans gain positif, ou sans l'argent de
   l'achat et des frais, il n'envoie aucun ordre ; sinon il va à A, s'y amarre et place un ordre
   d'achat de q au prix de la q-ième unité la moins chère, pour un jour.
Le tick qui suit la mise en vente, il se désamarre, avant tout autre pas : sans quoi le pas 2
chargerait le reste du hangar et le pas 1 annulerait la vente qu'il vient de placer. Amarré sans
rien d'autre à faire ici (voyage ailleurs, aucun voyage), il se désamarre aussi.

La station de vente de la cargaison est celle dont les offres d'achat paient le plus pour toute
la soute, taxe déduite ; à égalité, la plus proche, puis le plus petit identifiant.
"""

from dataclasses import dataclass
from fractions import Fraction

from fourx.policies.cargo import most_abundant
from fourx.policies.gain import book, walk
from fourx.policies.geometry import distances
from fourx.schema.actors import Activity
from fourx.schema.market import escrow_amount, order_fee, room_for, sale_tax
from fourx.schema.observation import Observation, OwnShipView, StationView
from fourx.schema.orders import (
    CancelOrder,
    Command,
    Direction,
    Dock,
    Move,
    Order,
    OrderCategory,
    PlaceOrder,
    Side,
    Source,
    Transfer,
    Undock,
)

POLICY_ID = "hauler"
HAULER_POLICY_VERSION = 1
UN_JOUR = 28_800
"""La durée de ses ordres : un jour de jeu, en ticks (Technical Plan, point 3, amendement 1)."""


@dataclass(frozen=True)
class Voyage:
    """Un voyage : l'objet, la station d'achat, celle de vente, la quantité, le prix limite
    d'achat (en centièmes) et le gain attendu."""

    item_id: int
    achat: StationView
    vente: StationView
    quantite: int
    prix: int
    gain: int


def _station(observation: Observation, station_id: int) -> StationView:
    return next(s for s in observation.stations if s.id == station_id)


def _net_de_vente(observation: Observation, station_id: int, item_id: int, quantite: int) -> int:
    carnet = book(observation, station_id, item_id)
    if carnet is None:
        return 0
    montant = walk(carnet.bids, quantite)[1] // 100
    return montant - sale_tax(montant, observation.public_tunables.tax_rate_bp)


def station_de_vente(
    observation: Observation, navire: OwnShipView, item_id: int, quantite: int
) -> StationView | None:
    """La station dont les offres d'achat paient le plus pour la cargaison, taxe déduite."""
    dist = distances(observation.systems, navire.system_id)
    candidates = [s for s in observation.stations if s.system_id in dist]
    return min(
        candidates,
        key=lambda s: (
            -_net_de_vente(observation, s.id, item_id, quantite),
            dist[s.system_id],
            s.id,
        ),
        default=None,
    )


def _achat_en_file(observation: Observation, station_id: int, item_id: int) -> bool:
    """Un de ses achats de l'objet attend déjà dans la station : ce qu'il livrera restera au
    hangar, chargé à une visite suivante."""
    return any(
        o.station_id == station_id and o.item_id == item_id and o.side is Side.BUY
        for o in observation.own_orders
    )


def voyage(observation: Observation, navire: OwnShipView) -> Voyage | None:
    """Le voyage au plus grand gain par tick de trajet, du vaisseau à A puis à B ; à égalité, le
    plus petit triplet (objet, A, B). None si aucun gain n'est positif. Une station où un de ses
    achats du même objet attend encore n'est pas choisie comme A."""
    publics = observation.public_tunables
    vide = (0,) * len(publics.items)
    depuis_le_vaisseau = distances(observation.systems, navire.system_id)
    meilleur: tuple[Fraction, Voyage] | None = None
    for item_id in range(1, len(publics.items) + 1):
        soute = room_for(navire.capacity, vide, publics.items, item_id)
        for a in observation.stations:
            carnet_a = book(observation, a.id, item_id)
            if (
                carnet_a is None
                or a.system_id not in depuis_le_vaisseau
                or _achat_en_file(observation, a.id, item_id)
            ):
                continue
            depuis_a = distances(observation.systems, a.system_id)
            for b in observation.stations:
                carnet_b = book(observation, b.id, item_id)
                if b.id == a.id or carnet_b is None or b.system_id not in depuis_a:
                    continue
                offert = sum(n.quantity for n in carnet_a.asks)
                demande = sum(n.quantity for n in carnet_b.bids)
                q = min(soute, offert, demande)
                if q <= 0:
                    continue
                _, cout, prix = walk(carnet_a.asks, q)
                gain = _net_de_vente(observation, b.id, item_id, q) - -(-cout // 100)
                trajet = (
                    depuis_le_vaisseau[a.system_id] + depuis_a[b.system_id]
                ) * publics.jump_ticks
                if gain <= 0 or prix is None or trajet <= 0:
                    continue
                cle = Fraction(gain, trajet)
                if meilleur is None or cle > meilleur[0]:
                    meilleur = (cle, Voyage(item_id, a, b, q, prix, gain))
    return meilleur[1] if meilleur is not None else None


def _vers(navire: OwnShipView, station: StationView) -> Command:
    """Aller à la station et s'y amarrer : se désamarrer d'abord si besoin."""
    if navire.docked_station_id is not None:
        return Undock(ship_id=navire.id)
    if navire.system_id != station.system_id:
        return Move(ship_id=navire.id, target_system_id=station.system_id)
    return Dock(ship_id=navire.id, station_id=station.id)


def _a_quai(observation: Observation, navire: OwnShipView, station_id: int) -> Command | None:
    """Les pas 1 et 2 : annuler une vente d'une visite précédente, charger le hangar."""
    for ordre in observation.own_orders:
        if (
            ordre.station_id == station_id
            and ordre.side is Side.SELL
            and ordre.arrival_tick < observation.tick
        ):
            return CancelOrder(ship_id=navire.id, open_order_id=ordre.id)
    publics = observation.public_tunables
    for hangar in observation.hangars:
        if hangar.station_id != station_id:
            continue
        for item_id, quantite in enumerate(hangar.quantities, start=1):
            place = room_for(navire.capacity, navire.cargo, publics.items, item_id)
            if quantite > 0 and place > 0:
                return Transfer(
                    ship_id=navire.id,
                    item_id=item_id,
                    quantity=min(quantite, place),
                    direction=Direction.LOAD,
                )
    return None


def _commande(observation: Observation, navire: OwnShipView) -> Command | None:
    if navire.activity is not Activity.IDLE:
        return None
    ici = navire.docked_station_id
    if ici is not None and any(
        o.station_id == ici and o.side is Side.SELL and o.arrival_tick == observation.tick
        for o in observation.own_orders
    ):
        # Sa vente vient d'être placée ici : il se désamarre (pas 3).
        return Undock(ship_id=navire.id)
    if ici is not None:
        commande = _a_quai(observation, navire, ici)
        if commande is not None:
            return commande
    publics = observation.public_tunables
    abondant = most_abundant(navire.cargo)
    if abondant is not None:
        item_id, quantite = abondant
        vente = station_de_vente(observation, navire, item_id, quantite)
        if vente is None:
            return Undock(ship_id=navire.id) if ici is not None else None
        if ici != vente.id:
            return _vers(navire, vente)
        carnet = book(observation, vente.id, item_id)
        meilleure = carnet.bids[0].price if carnet is not None and carnet.bids else 1
        return PlaceOrder(
            ship_id=navire.id,
            side=Side.SELL,
            item_id=item_id,
            quantity=quantite,
            limit_price=max(1, meilleure),
            duration_ticks=UN_JOUR,
            source=Source.CARGO,
        )
    choix = voyage(observation, navire)
    besoin = (
        escrow_amount(choix.quantite, choix.prix)
        + order_fee(choix.quantite, choix.prix, publics.order_fee_bp)
        if choix is not None
        else 0
    )
    if choix is None or besoin > observation.wallet_balance:
        return Undock(ship_id=navire.id) if ici is not None else None
    if ici != choix.achat.id:
        return _vers(navire, choix.achat)
    return PlaceOrder(
        ship_id=navire.id,
        side=Side.BUY,
        item_id=choix.item_id,
        quantity=choix.quantite,
        limit_price=choix.prix,
        duration_ticks=UN_JOUR,
        source=Source.CARGO,
    )


def decide(
    observation: Observation, seen_empty: frozenset[int] = frozenset()
) -> tuple[tuple[Order, ...], frozenset[int]]:
    """Les ordres du transporteur pour le prochain tick ; `seen_empty` est rendu inchangé.
    Numéro d'ordre : tick observé × 100 + rang du vaisseau."""
    ordres: list[Order] = []
    for rang, navire in enumerate(observation.own_ships):
        commande = _commande(observation, navire)
        if commande is not None:
            ordres.append(
                Order(
                    actor_id=observation.actor_id,
                    number=observation.tick * 100 + rang,
                    category=OrderCategory.PLAYER,
                    policy_id=POLICY_ID,
                    policy_version=HAULER_POLICY_VERSION,
                    command=commande,
                )
            )
    return tuple(ordres), seen_empty
