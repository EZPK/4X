"""Le marché vu par le joueur : la recherche, les stations, et ce qu'il s'apprête à échanger.

Document : docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces » et point 7. Ce
module n'affiche rien.
"""

from bisect import bisect_right
from dataclasses import dataclass, field

from fourx.policies.gain import book, walk
from fourx.policies.geometry import distances
from fourx.schema.actors import Activity
from fourx.schema.market import posted_price, purchase_cost, room_for, sale_amount, sale_tax
from fourx.schema.observation import Observation, StationView
from fourx.schema.orders import PlaceOrder, Side, Source

HAUT = "plus haut que d'habitude ici"
BAS = "plus bas que d'habitude ici"
HABITUEL = "prix habituel"


@dataclass(frozen=True)
class Offer:
    """Un objet dans une station : prix affiché en centièmes, stock, trajet en sauts et en ticks."""

    station_id: int
    price: int
    stock: int
    jumps: int
    ticks: int


def search(observation: Observation, text: str) -> tuple[int, ...]:
    """Les identifiants des objets dont la clé contient le texte, sans tenir compte des
    majuscules ; tous si le texte est vide."""
    cherche = text.strip().lower()
    objets = enumerate(observation.public_tunables.items, start=1)
    return tuple(ident for ident, objet in objets if cherche in objet.key.lower())


def base_price(observation: Observation, station_id: int, item_id: int) -> int:
    return observation.public_tunables.items[item_id - 1].base_prices[station_id - 1]


def _prix(observation: Observation, vue: StationView, item_id: int) -> int:
    base = base_price(observation, vue.id, item_id)
    return posted_price(base, vue.stocks[item_id - 1], observation.public_tunables.price_rules)


def offers(observation: Observation, item_id: int) -> tuple[Offer, ...]:
    """Une ligne par station accessible, de la plus proche à la plus lointaine, puis par
    identifiant."""
    dist = distances(observation.systems, observation.own_ships[0].system_id)
    lignes = [
        Offer(
            station_id=s.id,
            price=_prix(observation, s, item_id),
            stock=s.stocks[item_id - 1],
            jumps=dist[s.system_id],
            ticks=dist[s.system_id] * observation.public_tunables.jump_ticks,
        )
        for s in observation.stations
        if s.system_id in dist
    ]
    return tuple(sorted(lignes, key=lambda o: (o.jumps, o.station_id)))


def price_range(observation: Observation, item_id: int) -> tuple[int, int]:
    """Le prix le plus bas et le prix le plus haut parmi les stations, en centièmes."""
    prix = [_prix(observation, s, item_id) for s in observation.stations]
    return min(prix), max(prix)


def reason(price: int, base: int) -> str:
    """Le prix affiché (en centièmes), comparé au prix de base de la station."""
    if price >= 110 * base:
        return HAUT
    return BAS if price <= 90 * base else HABITUEL


def proceeds(observation: Observation, station_id: int, item_id: int, quantity: int) -> int:
    """Ce que rapporterait maintenant la vente à cette station, après taxe."""
    publics = observation.public_tunables
    stock = next(s.stocks[item_id - 1] for s in observation.stations if s.id == station_id)
    base = base_price(observation, station_id, item_id)
    montant = sale_amount(base, stock, quantity, publics.price_rules)
    return montant - sale_tax(montant, publics.tax_rate_bp)


def station_here(observation: Observation) -> StationView | None:
    """La station où se trouve le vaisseau du joueur : celle où il est amarré, sinon celle de son
    système ; None en route, ou loin de toute station."""
    navire = observation.own_ships[0]
    if navire.docked_station_id is not None:
        return next(s for s in observation.stations if s.id == navire.docked_station_id)
    if navire.activity is Activity.EN_ROUTE:
        return None
    return next((s for s in observation.stations if s.system_id == navire.system_id), None)


@dataclass
class Draft:
    """Ce que le joueur prépare au marché : sa recherche, l'objet choisi, vendre ou acheter, et la
    quantité de chaque objet."""

    text: str = ""
    item_id: int = 1
    buying: bool = False
    quantities: dict[int, int] = field(default_factory=dict)

    def search(self, observation: Observation, text: str) -> None:
        """Change la recherche ; l'objet choisi reste parmi les objets trouvés, s'il y en a."""
        self.text = text
        trouves = search(observation, text)
        if trouves and self.item_id not in trouves:
            self.item_id = trouves[0]

    def select(self, observation: Observation, step: int) -> None:
        """Choisit l'objet trouvé suivant (`step` = 1) ou précédent (−1)."""
        trouves = search(observation, self.text)
        if trouves:
            rang = trouves.index(self.item_id) + step
            self.item_id = trouves[min(max(rang, 0), len(trouves) - 1)]

    def switch(self) -> None:
        """Passe de vendre à acheter, ou l'inverse ; les quantités repartent de 0."""
        self.buying = not self.buying
        self.quantities = {}

    def _cost(self, observation: Observation, vue: StationView, item_id: int, quantity: int) -> int:
        base = base_price(observation, vue.id, item_id)
        regles = observation.public_tunables.price_rules
        return purchase_cost(base, vue.stocks[item_id - 1], quantity, regles)

    def limit(self, observation: Observation, item_id: int) -> int:
        """La plus grande quantité possible de cet objet : ce qui est en soute ; pour un achat, ce
        que permettent le stock, la place et l'argent, une fois les autres achats comptés."""
        vue = station_here(observation)
        if vue is None:
            return 0
        navire = observation.own_ships[0]
        if not self.buying:
            return navire.cargo[item_id - 1]
        autres = {i: q for i, q in self.quantities.items() if i != item_id}
        soute = tuple(q + autres.get(i, 0) for i, q in enumerate(navire.cargo, start=1))
        argent = observation.wallet_balance - sum(
            self._cost(observation, vue, i, q) for i, q in autres.items()
        )
        place = room_for(navire.capacity, soute, observation.public_tunables.items, item_id)
        possibles = range(min(vue.stocks[item_id - 1], place) + 1)
        payables = bisect_right(
            possibles, argent, key=lambda n: self._cost(observation, vue, item_id, n)
        )
        return max(payables - 1, 0)

    def change(self, observation: Observation, quantity: int) -> None:
        """La quantité de l'objet choisi, ramenée entre 0 et la plus grande possible."""
        possible = min(max(quantity, 0), self.limit(observation, self.item_id))
        self.quantities.pop(self.item_id, None)
        if possible:
            self.quantities[self.item_id] = possible

    def adjust(self, observation: Observation) -> None:
        """Après un tick, ramène chaque quantité à ce qui est encore possible."""
        voulues, self.quantities = self.quantities, {}
        for item_id, quantite in voulues.items():
            possible = min(quantite, self.limit(observation, item_id))
            if possible:
                self.quantities[item_id] = possible

    def total(self, observation: Observation) -> int:
        """Ce que le joueur recevra après taxe, ou ce qu'il paiera."""
        vue = station_here(observation)
        if vue is None:
            return 0
        if self.buying:
            return sum(self._cost(observation, vue, i, q) for i, q in self.quantities.items())
        return sum(proceeds(observation, vue.id, i, q) for i, q in self.quantities.items())

    def orders(self, observation: Observation) -> tuple[PlaceOrder, ...]:
        """Un ordre de marché par objet dont la quantité n'est pas nulle, depuis la soute, de la
        plus courte durée, au prix limite qui suffit à tout exécuter dans le carnet observé
        (changement minimal jusqu'à l'écran du point 8 septies)."""
        vue = station_here(observation)
        if vue is None:
            return ()
        return tuple(
            market_order(observation, vue.id, i, q, Side.BUY if self.buying else Side.SELL)
            for i, q in self.quantities.items()
        )


def market_order(
    observation: Observation, station_id: int, item_id: int, quantity: int, side: Side
) -> PlaceOrder:
    """Un ordre de `quantity` unités, au moins bon niveau du carnet observé qu'il faut atteindre
    pour tout exécuter (le dernier niveau s'il n'y en a pas assez), de la plus courte durée."""
    navire = observation.own_ships[0]
    carnet = book(observation, station_id, item_id)
    niveaux = () if carnet is None else carnet.asks if side is Side.BUY else carnet.bids
    dernier = walk(niveaux, quantity)[2]
    return PlaceOrder(
        ship_id=navire.id,
        side=side,
        item_id=item_id,
        quantity=quantity,
        limit_price=max(1, dernier or 1),
        duration_ticks=min(observation.public_tunables.order_durations),
        source=Source.CARGO,
    )
