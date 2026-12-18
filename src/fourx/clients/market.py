"""Le marché vu par le joueur : la recherche, les stations, et ce qu'il s'apprête à échanger.

Document : docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces » et point 7. Ce
module n'affiche rien.
"""

import math
from dataclasses import dataclass

from fourx.policies.gain import book, walk
from fourx.policies.geometry import distances
from fourx.schema.actors import Activity
from fourx.schema.events import Trade
from fourx.schema.market import (
    Holder,
    escrow_amount,
    order_fee,
    posted_price,
    room_for,
    sale_tax,
    trade_amount,
)
from fourx.schema.observation import LevelView, Observation, OwnShipView, StationView
from fourx.schema.orders import Direction, PlaceOrder, Side, Source

CENT = 100


@dataclass(frozen=True)
class StationBook:
    """Le carnet d'un objet dans une station, vu de loin : la meilleure offre de chaque côté (prix
    en centièmes et quantité), le prix de la dernière exécution vue, et le trajet en ticks ;
    chacun None s'il manque."""

    station_id: int
    best_bid: int | None
    bid_quantity: int | None
    best_ask: int | None
    ask_quantity: int | None
    last_price: int | None
    travel_ticks: int | None


@dataclass(frozen=True)
class Draft:
    """Ce qui se passerait si personne d'autre n'échangeait au même tick : la quantité exécutée
    tout de suite et son prix moyen en centièmes (None sans exécution), la quantité mise en file,
    les frais, le montant payé (achat) ou reçu après taxe (vente), et le solde après l'ordre,
    séquestre d'un achat en file déduit."""

    filled_now: int
    average_price: int | None
    queued: int
    fee: int
    amount: int
    wallet_after: int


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


def books_for(observation: Observation, item_id: int) -> tuple[StationBook, ...]:
    """Une ligne par station, de la plus proche à la plus lointaine, puis par identifiant ; une
    station hors d'atteinte vient en dernier, sans trajet. La meilleure offre d'un côté est le
    premier niveau du carnet observé ; le dernier prix, celui de la dernière exécution (`Trade`)
    de l'observation dans la station."""
    navire = observation.own_ships[0] if observation.own_ships else None
    dist = {} if navire is None else distances(observation.systems, navire.system_id)
    derniers = {
        e.payload.station_id: e.payload.price
        for e in observation.events
        if isinstance(e.payload, Trade) and e.payload.item_id == item_id
    }
    lignes = []
    for s in observation.stations:
        carnet = book(observation, s.id, item_id)
        achat = carnet.bids[0] if carnet is not None and carnet.bids else None
        vente = carnet.asks[0] if carnet is not None and carnet.asks else None
        sauts = dist.get(s.system_id)
        lignes.append(
            StationBook(
                station_id=s.id,
                best_bid=None if achat is None else achat.price,
                bid_quantity=None if achat is None else achat.quantity,
                best_ask=None if vente is None else vente.price,
                ask_quantity=None if vente is None else vente.quantity,
                last_price=derniers.get(s.id),
                travel_ticks=None
                if sauts is None
                else sauts * observation.public_tunables.jump_ticks,
            )
        )
    return tuple(
        sorted(
            lignes,
            key=lambda b: (math.inf if b.travel_ticks is None else b.travel_ticks, b.station_id),
        )
    )


def draft_order(
    observation: Observation,
    ship: OwnShipView,
    side: Side,
    item_id: int,
    quantity: int,
    limit_price: int,
    duration: int,
) -> Draft:
    """Ce qui se passerait si personne d'autre n'échangeait au même tick, pour un ordre du
    vaisseau dans la station où il est amarré : les niveaux du carnet observé que le prix limite
    atteint s'exécutent tout de suite, du meilleur au moins bon ; le reste entre en file, pour
    `duration` ticks, et paie les frais. Comme dans le noyau, les exécutions contre l'échelle de
    la station sont payées ensemble, arrondies vers le bas, et la taxe d'une vente porte sur ce
    total ; un niveau tenu par d'autres acteurs est payé et taxé à part (approché : un niveau qui
    mêle la station et des acteurs compte comme des acteurs). Lève ValueError si le vaisseau
    n'est pas amarré, ou si la durée n'est pas permise : le noyau refuserait l'ordre."""
    if ship.docked_station_id is None:
        raise ValueError(f"le vaisseau {ship.id} n'est pas amarré")
    publics = observation.public_tunables
    if duration not in publics.order_durations:
        # La durée ne change ni l'exécution ni les frais, mais le noyau refuserait l'ordre.
        raise ValueError(f"durée non permise : {duration}")
    carnet = book(observation, ship.docked_station_id, item_id)
    if carnet is None:
        niveaux: tuple[LevelView, ...] = ()
    elif side is Side.BUY:
        niveaux = tuple(n for n in carnet.asks if n.price <= limit_price)
    else:
        niveaux = tuple(n for n in carnet.bids if n.price >= limit_price)
    executee, valeur, _ = walk(niveaux, quantity)
    restant = executee
    a_la_station = 0  # valeur en centièmes, payée en une fois
    aux_acteurs = 0
    taxe = 0
    for niveau in niveaux:
        pris = min(restant, niveau.quantity)
        restant -= pris
        if niveau.holders == (Holder.STATION,):
            a_la_station += pris * niveau.price
        else:
            paiement = trade_amount(pris, niveau.price)
            aux_acteurs += paiement
            taxe += sale_tax(paiement, publics.tax_rate_bp)
    paiement_station = a_la_station // CENT
    montant = paiement_station + aux_acteurs
    en_file = quantity - executee
    frais = order_fee(en_file, limit_price, publics.order_fee_bp)
    if side is Side.BUY:
        apres = observation.wallet_balance - montant - frais - escrow_amount(en_file, limit_price)
    else:
        montant -= taxe + sale_tax(paiement_station, publics.tax_rate_bp)
        apres = observation.wallet_balance + montant - frais
    return Draft(
        filled_now=executee,
        average_price=valeur // executee if executee else None,
        queued=en_file,
        fee=frais,
        amount=montant,
        wallet_after=apres,
    )


def funds_short(observation: Observation, side: Side, draft: Draft) -> bool:
    """L'argent manque-t-il pour cet ordre ? Le noyau le vérifie avant toute exécution : un achat
    paie ses exécutions, le séquestre de ce qui entre en file et les frais ; une vente, les
    seuls frais, que l'argent qu'elle rapporte ne couvre pas."""
    if side is Side.BUY:
        return draft.wallet_after < 0
    return draft.fee > observation.wallet_balance


def price_range(observation: Observation, item_id: int) -> tuple[int, int]:
    """Le prix le plus bas et le prix le plus haut parmi les stations, en centièmes."""
    prix = [_prix(observation, s, item_id) for s in observation.stations]
    return min(prix), max(prix)


def station_here(observation: Observation) -> StationView | None:
    """La station où se trouve le vaisseau du joueur : celle où il est amarré, sinon celle de son
    système ; None en route, ou loin de toute station."""
    navire = observation.own_ships[0]
    if navire.docked_station_id is not None:
        return next(s for s in observation.stations if s.id == navire.docked_station_id)
    if navire.activity is Activity.EN_ROUTE:
        return None
    return next((s for s in observation.stations if s.system_id == navire.system_id), None)


PAS_DE_PRIX = 10
"""Le pas du prix limite, en centièmes : Page préc. et Page suiv. le changent de 0,10."""


@dataclass
class NouvelOrdre:
    """Ce que le joueur prépare au marché : sa recherche, l'objet choisi, acheter ou vendre, la
    quantité, le prix limite en centièmes (None : la meilleure offre d'en face, sinon le prix de
    base) et le rang de la durée parmi les durées permises."""

    text: str = ""
    item_id: int = 1
    side: Side = Side.BUY
    quantity: int = 0
    limit_price: int | None = None
    duration_rank: int = 0

    def _effacer(self) -> None:
        self.quantity = 0
        self.limit_price = None

    def search(self, observation: Observation, text: str) -> None:
        """Change la recherche ; l'objet choisi reste parmi les objets trouvés, s'il y en a."""
        self.text = text
        trouves = search(observation, text)
        if trouves and self.item_id not in trouves:
            self.item_id = trouves[0]
            self._effacer()

    def select(self, observation: Observation, step: int) -> None:
        """Choisit l'objet trouvé suivant (`step` = 1) ou précédent (−1) ; l'ordre repart de zéro
        si l'objet change."""
        trouves = search(observation, self.text)
        if trouves:
            rang = trouves.index(self.item_id) + step
            choisi = trouves[min(max(rang, 0), len(trouves) - 1)]
            if choisi != self.item_id:
                self.item_id = choisi
                self._effacer()

    def switch(self) -> None:
        """Passe d'acheter à vendre, ou l'inverse ; la quantité et le prix repartent de zéro."""
        self.side = Side.SELL if self.side is Side.BUY else Side.BUY
        self._effacer()

    def clear(self) -> None:
        """Efface le panneau : quantité nulle, prix de la meilleure offre."""
        self._effacer()

    def source(self, observation: Observation) -> Source:
        """D'où part une vente : la soute si elle contient l'objet, sinon le hangar de la station.
        Un achat est livré au hangar, quelle que soit la source."""
        navire = observation.own_ships[0]
        if self.side is Side.SELL and navire.cargo[self.item_id - 1] == 0:
            return Source.HANGAR
        return Source.CARGO

    def available(self, observation: Observation) -> int | None:
        """La plus grande quantité à vendre, dans la source ; None pour un achat, que seul
        l'argent limite."""
        if self.side is Side.BUY:
            return None
        navire = observation.own_ships[0]
        if self.source(observation) is Source.CARGO:
            return navire.cargo[self.item_id - 1]
        return next(
            (
                h.quantities[self.item_id - 1]
                for h in observation.hangars
                if h.station_id == navire.docked_station_id
            ),
            0,
        )

    def change_quantity(self, observation: Observation, step: int) -> None:
        """Ajoute `step` à la quantité, ramenée entre 0 et la plus grande possible."""
        plafond = self.available(observation)
        voulue = max(self.quantity + step, 0)
        self.quantity = voulue if plafond is None else min(voulue, plafond)

    def everything(self, observation: Observation) -> None:
        """Toute la quantité de la source, pour une vente ; sans effet sur un achat."""
        plafond = self.available(observation)
        if plafond is not None:
            self.quantity = plafond

    def price(self, observation: Observation) -> int:
        """Le prix limite : celui choisi, sinon la meilleure offre d'en face dans la station où
        le vaisseau est amarré, sinon le prix de base de cette station."""
        if self.limit_price is not None:
            return self.limit_price
        ici = station_here(observation)
        if ici is None:
            return 1
        carnet = book(observation, ici.id, self.item_id)
        niveaux = () if carnet is None else carnet.asks if self.side is Side.BUY else carnet.bids
        if niveaux:
            return niveaux[0].price
        return CENT * base_price(observation, ici.id, self.item_id)

    def change_price(self, observation: Observation, step: int) -> None:
        """Ajoute `step` pas de 0,10 au prix limite, qui reste d'au moins 0,01."""
        self.limit_price = max(self.price(observation) + step * PAS_DE_PRIX, 1)

    def duration(self, observation: Observation) -> int:
        """La durée choisie, en ticks."""
        durees = observation.public_tunables.order_durations
        return durees[self.duration_rank % len(durees)]

    def next_duration(self, observation: Observation) -> None:
        """La durée permise suivante, en revenant à la première après la dernière."""
        self.duration_rank = (self.duration_rank + 1) % len(
            observation.public_tunables.order_durations
        )

    def draft(self, observation: Observation) -> Draft | None:
        """Ce qui se passerait ; None si le vaisseau n'est pas amarré."""
        navire = observation.own_ships[0] if observation.own_ships else None
        if navire is None or navire.docked_station_id is None:
            return None
        return draft_order(
            observation,
            navire,
            self.side,
            self.item_id,
            self.quantity,
            self.price(observation),
            self.duration(observation),
        )


def hangar_here(observation: Observation) -> tuple[int, ...]:
    """Les quantités du hangar du joueur dans la station où son vaisseau est amarré, par objet ;
    des zéros sans hangar ou hors d'une station."""
    navire = observation.own_ships[0]
    for h in observation.hangars:
        if h.station_id == navire.docked_station_id:
            return h.quantities
    return tuple(0 for _ in observation.public_tunables.items)


@dataclass
class Transfert:
    """Le panneau « Transférer » du service Hangar et soute : l'objet choisi, charger (du hangar
    vers la soute) ou décharger, et la quantité."""

    item_id: int = 1
    direction: Direction = Direction.LOAD

    quantity: int = 0

    def maximum(self, observation: Observation) -> int:
        """La plus grande quantité possible : ce que contient le hangar, dans la place libre de la
        soute, pour charger ; ce que contient la soute, pour décharger."""
        navire = observation.own_ships[0]
        if self.direction is Direction.UNLOAD:
            return navire.cargo[self.item_id - 1]
        place = room_for(
            navire.capacity, navire.cargo, observation.public_tunables.items, self.item_id
        )
        return min(hangar_here(observation)[self.item_id - 1], place)

    def select(self, observation: Observation, step: int) -> None:
        """L'objet suivant (`step` = 1) ou précédent (−1) parmi ceux du hangar ou de la soute ;
        la quantité repart de zéro si l'objet change."""
        navire = observation.own_ships[0]
        hangar = hangar_here(observation)
        presents = tuple(
            i for i in range(1, len(hangar) + 1) if hangar[i - 1] or navire.cargo[i - 1]
        ) or (self.item_id,)
        if self.item_id in presents:
            rang = presents.index(self.item_id) + step
            choisi = presents[min(max(rang, 0), len(presents) - 1)]
        else:
            choisi = presents[0]
        if choisi != self.item_id:
            self.item_id = choisi
            self.quantity = 0

    def switch(self) -> None:
        """Passe de charger à décharger, ou l'inverse ; la quantité repart de zéro."""
        self.direction = Direction.UNLOAD if self.direction is Direction.LOAD else Direction.LOAD
        self.quantity = 0

    def change(self, observation: Observation, step: int) -> None:
        """Ajoute `step` à la quantité, ramenée entre 0 et la plus grande possible."""
        self.quantity = min(max(self.quantity + step, 0), self.maximum(observation))

    def everything(self, observation: Observation) -> None:
        self.quantity = self.maximum(observation)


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
