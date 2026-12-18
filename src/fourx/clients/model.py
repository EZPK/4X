"""Le modèle du client, sans Textual.

Document : docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 7 bis (architecture du
client, ordres envoyés, alertes, durées), 7 ter (historique typé, gisements vus vides) et 13
(interface de `ClientModel`). `ClientModel` garde la dernière observation, les ordres envoyés
sans résultat (numéro → commande), la file de vente, les alertes non acquittées, l'historique et
les gisements vus vides, mis à jour comme par l'hôte des PNJ, et l'historique des prix (J1). Il
reçoit une mise à jour et rend le message à envoyer, s'il y en a un : l'échange suivant de la file.
Il implémente `SyncClient` : attaché au serveur en mode sans horloge, le message qu'il rend entre au
tick suivant ; en mode avec horloge, `FourxApp` le soumet par sa connexion.
"""

import enum
from dataclasses import dataclass

from fourx.clients.market import market_order, station_here
from fourx.clients.price_history import PriceHistory
from fourx.clients.texts import minerai, objet, refusal_text, station, systeme, ticks_de_trajet
from fourx.clients.units import amount
from fourx.policies.cargo import most_abundant
from fourx.policies.scripted_miner import mettre_a_jour
from fourx.schema.actors import Activity
from fourx.schema.events import Arrived, MiningEnded, MiningStarted, OrderFilled
from fourx.schema.market import room_for, used_volume
from fourx.schema.observation import Observation, OwnShipView
from fourx.schema.orders import (
    CancelOrder,
    Command,
    CreateCharacter,
    Direction,
    Dock,
    Mine,
    Move,
    Order,
    OrderCategory,
    PlaceOrder,
    Side,
    Source,
    Transfer,
    Undock,
)
from fourx.schema.protocol import PROTOCOL_VERSION, SubmitOrders, TickUpdate


class AlertKind(enum.Enum):
    ARRIVED = "arrived"
    MINING_ENDED = "mining_ended"


@dataclass(frozen=True)
class Alert:
    kind: AlertKind
    tick: int
    text: str


class HistoryKind(enum.Enum):
    """Le type d'une entrée de l'historique ; il donne la couleur de son étiquette."""

    ORDER = "order"
    SALE = "sale"
    ALERT = "alert"
    REFUSAL = "refusal"


@dataclass(frozen=True)
class HistoryEntry:
    """Une entrée de l'historique ; `text` ne porte pas le tick."""

    tick: int
    kind: HistoryKind
    text: str


def decrire(command: Command, observation: Observation) -> str:
    """Le contenu d'un ordre, tel que l'historique et le cadre Vaisseau le nomment."""
    if isinstance(command, Move):
        return f"déplacer vers {systeme(command.target_system_id)}"
    if isinstance(command, Mine):
        return f"miner {minerai(command.ore_id)}"
    if isinstance(command, PlaceOrder):
        verbe = "vendre" if command.side is Side.SELL else "acheter"
        return f"{verbe} {command.quantity} {objet(observation, command.item_id)}"
    if isinstance(command, Dock):
        return f"s'amarrer à {station(command.station_id)}"
    if isinstance(command, Undock):
        return "se désamarrer"
    if isinstance(command, CancelOrder):
        return f"annuler l'ordre {command.open_order_id}"
    if isinstance(command, Transfer):
        verbe = "charger" if command.direction is Direction.LOAD else "décharger"
        return f"{verbe} {command.quantity} {objet(observation, command.item_id)}"
    if isinstance(command, CreateCharacter):
        return f"créer un personnage {command.actor_kind.value}"
    raise ValueError(f"commande inconnue : {type(command).__name__}")


def plafond(a: int, b: int) -> int:
    """⌈a ÷ b⌉ pour des entiers positifs."""
    return -(-a // b)


class ClientModel:
    def __init__(self, actor_id: int) -> None:
        self.actor_id = actor_id
        self.observation: Observation | None = None
        self._numero = 0
        self._envoyes: dict[int, Command] = {}
        self._file: list[Command] = []
        self._vente_en_cours: int | None = None
        self._alertes: list[Alert] = []
        self._historique: list[HistoryEntry] = []
        self.seen_empty: frozenset[int] = frozenset()
        self.prices = PriceHistory()
        self.delivered: tuple[int, int] | None = None
        """Ce que des achats viennent de livrer au hangar : (objet, quantité), jusqu'au
        chargement de cet objet ou au désamarrage."""

    @property
    def pending(self) -> tuple[tuple[int, Command], ...]:
        """Les ordres envoyés qui attendent leur résultat, par numéro croissant."""
        return tuple(sorted(self._envoyes.items()))

    @property
    def alerts(self) -> tuple[Alert, ...]:
        """Les alertes non acquittées, la plus ancienne d'abord."""
        return tuple(self._alertes)

    @property
    def history(self) -> tuple[HistoryEntry, ...]:
        return tuple(self._historique)

    def _noter(self, tick: int, kind: HistoryKind, text: str) -> None:
        self._historique.append(HistoryEntry(tick=tick, kind=kind, text=text))

    def vaisseau(self) -> OwnShipView | None:
        """Le vaisseau du joueur : chaque personnage en a un à M1."""
        if self.observation is None or not self.observation.own_ships:
            return None
        return self.observation.own_ships[0]

    def _message(self, command: Command) -> SubmitOrders:
        if isinstance(command, Undock) or (
            isinstance(command, Transfer)
            and command.direction is Direction.LOAD
            and self.delivered is not None
            and command.item_id == self.delivered[0]
        ):
            self.delivered = None
        self._numero += 1
        self._envoyes[self._numero] = command
        ordre = Order(
            actor_id=self.actor_id,
            number=self._numero,
            category=OrderCategory.PLAYER,
            policy_id=None,
            policy_version=None,
            command=command,
        )
        return SubmitOrders(protocol_version=PROTOCOL_VERSION, orders=(ordre,))

    def send(self, command: Command) -> SubmitOrders:
        """Un ordre du joueur ; il vide la file. Un déplacement ou un minage d'un vaisseau amarré
        met d'abord `Undock` en file : le déplacement part après son résultat."""
        navire = self.vaisseau()
        if (
            isinstance(command, (Move, Mine))
            and navire is not None
            and navire.docked_station_id is not None
        ):
            return self._suite((Undock(ship_id=navire.id), command))
        self._file = []
        self._vente_en_cours = None
        return self._message(command)

    def move(self, target_system_id: int) -> SubmitOrders | None:
        navire = self.vaisseau()
        if navire is None:
            return None
        return self.send(Move(ship_id=navire.id, target_system_id=target_system_id))

    def mine(self, ore_id: int) -> SubmitOrders | None:
        navire = self.vaisseau()
        if navire is None:
            return None
        return self.send(Mine(ship_id=navire.id, ore_id=ore_id))

    def dock(self, station_id: int) -> SubmitOrders | None:
        navire = self.vaisseau()
        if navire is None:
            return None
        return self.send(Dock(ship_id=navire.id, station_id=station_id))

    def undock(self) -> SubmitOrders | None:
        navire = self.vaisseau()
        if navire is None:
            return None
        return self.send(Undock(ship_id=navire.id))

    def place(
        self,
        side: Side,
        item_id: int,
        quantity: int,
        limit_price: int,
        duration_ticks: int,
        source: Source,
    ) -> SubmitOrders | None:
        navire = self.vaisseau()
        if navire is None:
            return None
        return self.send(
            PlaceOrder(
                ship_id=navire.id,
                side=side,
                item_id=item_id,
                quantity=quantity,
                limit_price=limit_price,
                duration_ticks=duration_ticks,
                source=source,
            )
        )

    def cancel(self, open_order_id: int) -> SubmitOrders | None:
        navire = self.vaisseau()
        if navire is None:
            return None
        return self.send(CancelOrder(ship_id=navire.id, open_order_id=open_order_id))

    def transfer(self, item_id: int, quantity: int, direction: Direction) -> SubmitOrders | None:
        navire = self.vaisseau()
        if navire is None:
            return None
        return self.send(
            Transfer(ship_id=navire.id, item_id=item_id, quantity=quantity, direction=direction)
        )

    def sell_all(self) -> SubmitOrders | None:
        """Si le vaisseau n'est pas amarré, `Dock` d'abord ; puis un ordre de vente par objet, le
        plus abondant d'abord (à quantités égales, le plus petit identifiant), un par tick, au
        plus bas niveau d'achat du carnet observé qu'il faut atteindre pour tout vendre, de la
        plus courte durée, depuis la soute. None si la cargaison est vide ou sans station ici."""
        navire = self.vaisseau()
        observation = self.observation
        if navire is None or observation is None:
            return None
        ici = station_here(observation)
        if ici is None:
            return None
        quantites = sorted(
            ((q, rang + 1) for rang, q in enumerate(navire.cargo) if q > 0),
            key=lambda e: (-e[0], e[1]),
        )
        if not quantites:
            return None
        ventes: list[Command] = [
            market_order(observation, ici.id, item_id, q, Side.SELL) for q, item_id in quantites
        ]
        if navire.docked_station_id is None:
            ventes.insert(0, Dock(ship_id=navire.id, station_id=ici.id))
        return self._suite(tuple(ventes))

    def load_delivered(self) -> SubmitOrders | None:
        """Charge dans la soute ce qu'un achat vient de livrer au hangar (l'action « NOUVEAU » du
        service Marché) ; None s'il n'y a rien de nouveau."""
        if self.delivered is None:
            return None
        item_id, quantite = self.delivered
        return self.transfer(item_id, quantite, Direction.LOAD)

    def _suite(self, commandes: tuple[Command, ...]) -> SubmitOrders:
        """Le premier ordre part tout de suite, chaque suivant après le résultat accepté du
        précédent."""
        self._file = []
        self._vente_en_cours = None
        message = self._message(commandes[0])
        self._file = list(commandes[1:])
        self._vente_en_cours = self._numero
        return message

    def clear_alerts(self) -> None:
        """Retire toutes les alertes ; l'historique les garde."""
        self._alertes = []

    def acknowledge(self) -> None:
        """Retire l'alerte la plus ancienne."""
        if self._alertes:
            self._alertes.pop(0)

    def remaining_ticks(self) -> int | None:
        """Ticks restants du trajet ou du minage en cours ; None à l'arrêt."""
        navire = self.vaisseau()
        if navire is None or self.observation is None:
            return None
        reglages = self.observation.public_tunables
        if navire.activity is Activity.EN_ROUTE:
            return ticks_de_trajet(navire, reglages.jump_ticks)
        if navire.activity is Activity.MINING:
            place = room_for(
                navire.capacity, navire.cargo, reglages.items, navire.mining_ore_id or 1
            )
            libre = plafond(place, reglages.mining_rate)
            stocks = [
                d.stock
                for d in self.observation.deposits
                if d.system_id == navire.system_id
                and d.ore_id == navire.mining_ore_id
                and d.stock is not None
            ]
            return min([libre] + [plafond(s, reglages.mining_rate) for s in stocks])
        return None

    def _alerter(self, kind: AlertKind, tick: int, text: str) -> None:
        self._alertes.append(Alert(kind=kind, tick=tick, text=text))
        self._noter(tick, HistoryKind.ALERT, text)

    def _minerai_mine(
        self, observation: Observation, precedente: Observation | None, navire: OwnShipView
    ) -> int:
        """Le minerai d'un minage qui vient de finir : celui du minage commencé dans ce même
        tick, sinon celui de l'observation précédente, sinon le plus abondant de la cargaison."""
        for e in observation.events:
            if isinstance(e.payload, MiningStarted) and e.payload.ship_id == navire.id:
                return e.payload.ore_id
        if precedente is not None:
            for v in precedente.own_ships:
                if v.id == navire.id and v.mining_ore_id is not None:
                    return v.mining_ore_id
        abondant = most_abundant(navire.cargo)
        if abondant is None:
            raise ValueError(
                "fin de minage d'un vaisseau à la cargaison vide et au minerai inconnu"
            )
        return abondant[0]

    def on_update(self, update: TickUpdate) -> SubmitOrders | None:
        observation = update.observation
        precedente = self.observation
        self.observation = observation
        self.seen_empty = mettre_a_jour(observation, self.seen_empty)
        self.prices.record(observation)
        tick = observation.tick
        reponse: SubmitOrders | None = None
        for resultat in observation.results:
            command = self._envoyes.pop(resultat.order_id.number, None)
            if command is None:
                continue
            if resultat.accepted:
                self._noter(
                    tick, HistoryKind.ORDER, f"ordre « {decrire(command, observation)} » : accepté"
                )
            else:
                texte = refusal_text(resultat, command, observation)
                self._noter(
                    tick,
                    HistoryKind.REFUSAL,
                    f"ordre « {decrire(command, observation)} » : refusé : {texte}",
                )
            if resultat.order_id.number == self._vente_en_cours:
                self._vente_en_cours = None
                if resultat.accepted and self._file:
                    reponse = self._message(self._file.pop(0))
                    self._vente_en_cours = self._numero
                else:
                    self._file = []
        propres = {v.id: v for v in observation.own_ships}
        for e in observation.events:
            charge = e.payload
            if (
                isinstance(charge, OrderFilled)
                and charge.side is Side.SELL
                and charge.ship_id in propres
            ):
                self._noter(
                    tick,
                    HistoryKind.SALE,
                    f"vente : {charge.quantity} {objet(observation, charge.item_id)}, "
                    f"{amount('argent', str(charge.payment))}, "
                    f"taxe {amount('argent', str(charge.tax))}",
                )
            elif isinstance(charge, OrderFilled) and charge.ship_id in propres:
                self._noter(
                    tick,
                    HistoryKind.SALE,
                    f"achat : {charge.quantity} {objet(observation, charge.item_id)}, "
                    f"{amount('argent', str(charge.payment))}",
                )
                deja = self.delivered
                if deja is not None and deja[0] == charge.item_id:
                    self.delivered = (charge.item_id, deja[1] + charge.quantity)
                else:
                    self.delivered = (charge.item_id, charge.quantity)
            elif (
                isinstance(charge, Arrived)
                and charge.ship_id in propres
                and not propres[charge.ship_id].route
            ):
                self._alerter(AlertKind.ARRIVED, tick, f"arrivée : {systeme(charge.system_id)}")
            elif (
                isinstance(charge, MiningEnded)
                and charge.ship_id in propres
                and e.causation_id is None
            ):
                navire = propres[charge.ship_id]
                ore_id = self._minerai_mine(observation, precedente, navire)
                charge_utile = used_volume(navire.cargo, observation.public_tunables.items)
                texte = f"fin de minage : {minerai(ore_id)} {charge_utile}/{navire.capacity}"
                self._alerter(AlertKind.MINING_ENDED, tick, texte)
        return reponse
