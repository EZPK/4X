"""La fonction `step` (docs/designs/niveau-2-m1-noyau.md, Technical Plan, points 2, 3 et 5 ;
niveau 1, §2 ; le marché : docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 3,
amendement 1, et plan détaillé, « Interfaces (amendement 1) »).

Chronologie du tick : examen des ordres soumis (par actor_id croissant puis numéro croissant),
puis les phases dans leur suite fixe :
1. déplacements : les désamarrages, puis les sauts, puis les amarrages, par vaisseau ;
2. minage ;
3. échanges : les annulations, puis les transferts, par vaisseau ; puis les ordres de marché,
   dans l'ordre du tirage à clé de motif `commerce` (le rang de départage) ;
4. règlement : budget, gisements, consommation, rapprochement des stations, expirations.
Aucun état n'est modifié en place : chaque étape produit de nouvelles tables à partir des
précédentes.
"""

import enum

import msgspec.structs

from fourx.core.arith import div_trunc, mul_div_ceil, rem_trunc
from fourx.core.keyed_random import keyed_draw
from fourx.core.ledger import DESTRUCTION_ACCOUNT_ID, ISSUANCE_ACCOUNT_ID, Account, ouvrir, post
from fourx.core.market.docking import dock, undock
from fourx.core.market.expiry import expired
from fourx.core.market.fees import fee
from fourx.core.market.hangar import contenu, deposer, transfer
from fourx.core.market.matching import Fill, Incoming, match
from fourx.core.state import Actor, Deposit, LastTick, OpenOrder, Ship, State, Station
from fourx.core.tunables import Tunables
from fourx.core.version import rules_version
from fourx.schema.actors import Activity, ActorKind
from fourx.schema.events import (
    CLASSES,
    EVENT_SCHEMA_VERSION,
    Arrived,
    CharacterCreated,
    Departed,
    DepositRegenerated,
    Docked,
    Event,
    LedgerEntryRecorded,
    MiningEnded,
    MiningStarted,
    OrderCancelled,
    OrderExpired,
    OrderFilled,
    OrderPlaced,
    OrderRefused,
    Payload,
    StationConsumed,
    Trade,
    Transferred,
    Undocked,
)
from fourx.schema.ledger import AccountKind, LedgerEntry, Reason
from fourx.schema.market import Holder, escrow_amount, room_for, sale_tax, trade_amount
from fourx.schema.orders import (
    CancelOrder,
    CreateCharacter,
    Direction,
    Dock,
    Mine,
    Move,
    OrderCategory,
    PlaceOrder,
    Side,
    Source,
    SubmittedOrder,
    Transfer,
    Undock,
    identite,
)
from fourx.schema.results import OrderResult, RefusalCode

MOTIF_MINAGE = "minage"
MOTIF_COMMERCE = "commerce"
DIX_MILLE = 10_000
CENT = 100

OrdreDeVaisseau = Move | Mine | Dock | Undock | PlaceOrder | CancelOrder | Transfer
ORDRES_DE_VAISSEAU = (Move, Mine, Dock, Undock, PlaceOrder, CancelOrder, Transfer)


class Phase(enum.Enum):
    MOVEMENT = "movement"
    MINING = "mining"
    TRADE = "trade"
    COMBAT = "combat"
    SETTLEMENT = "settlement"


class _Partie(msgspec.Struct, frozen=True):
    """Un côté acteur d'une exécution : l'ordre qui arrive (`open_order_id` None, `cause`
    l'ordre soumis) ou un ordre en file (`cause` None)."""

    actor_id: int
    ship_id: int
    open_order_id: int | None
    cause: SubmittedOrder | None


class _Total(msgspec.Struct):
    """Les exécutions d'un ordre dans le tick, contre un type de contrepartie."""

    partie: _Partie
    station_id: int
    item_id: int
    side: Side
    counterparty: Holder
    quantity: int = 0
    payment: int = 0
    tax: int = 0


class _Tick:
    """Tables de travail d'un tick ; elles redeviennent des tuples triés à la fin de `step`."""

    def __init__(self, state: State, world_seed: int, tunables: Tunables) -> None:
        self.tick = state.tick + 1
        self.world_seed = world_seed
        self.tunables = tunables
        self.rules_version = rules_version(tunables)
        self.systems = {s.id: s for s in state.systems}
        self.deposits = {d.id: d for d in state.deposits}
        self.stations = {s.id: s for s in state.stations}
        self.actors = {a.id: a for a in state.actors}
        self.ships = {s.id: s for s in state.ships}
        self.ordres = {o.id: o for o in state.open_orders}
        self.hangars = state.hangars
        self.next_order_id = state.next_order_id
        self.ledger = msgspec.structs.replace(state.ledger, tick_entries=())
        self.events: list[Event] = []
        self.results: list[OrderResult] = []
        self.desamarrages: list[tuple[SubmittedOrder, Undock]] = []
        self.amarrages: list[tuple[SubmittedOrder, Dock]] = []
        self.annulations: list[tuple[SubmittedOrder, CancelOrder]] = []
        self.transferts: list[tuple[SubmittedOrder, Transfer]] = []
        self.marche: list[tuple[SubmittedOrder, PlaceOrder]] = []
        # Un `OrderFilled` par ordre et par type de contrepartie, émis à la fin du tick, dans
        # l'ordre de leur première exécution. Clé : (acteur, ordre en file, ou −vaisseau pour la
        # part exécutée tout de suite, contrepartie).
        self.totaux: dict[tuple[int, int, Holder], _Total] = {}

    def etat(self) -> State:
        """L'état de travail du moment, pour les fonctions de `core/market`."""
        return State(
            tick=self.tick,
            systems=tuple(self.systems[i] for i in sorted(self.systems)),
            deposits=tuple(self.deposits[i] for i in sorted(self.deposits)),
            stations=tuple(self.stations[i] for i in sorted(self.stations)),
            actors=tuple(self.actors[i] for i in sorted(self.actors)),
            ships=tuple(self.ships[i] for i in sorted(self.ships)),
            ledger=self.ledger,
            last_tick=LastTick(events=(), results=()),
            open_orders=tuple(self.ordres[i] for i in sorted(self.ordres)),
            hangars=self.hangars,
            next_order_id=self.next_order_id,
        )

    def emettre(
        self,
        payload: Payload,
        actor_id: int | None,
        cause: SubmittedOrder | None = None,
    ) -> None:
        acteur = self.actors.get(actor_id) if actor_id is not None else None
        ordre = cause.order if cause is not None else None
        self.events.append(
            Event(
                tick=self.tick,
                seq=len(self.events),
                event_schema_version=EVENT_SCHEMA_VERSION,
                rules_version=self.rules_version,
                actor_id=actor_id,
                actor_kind=acteur.kind if acteur is not None else None,
                policy_id=ordre.policy_id if ordre is not None else None,
                policy_version=ordre.policy_version if ordre is not None else None,
                causation_id=identite(cause) if cause is not None else None,
                visibility=CLASSES[type(payload)],
                payload=payload,
            )
        )

    def passer(
        self, entry: LedgerEntry, actor_id: int | None, cause: SubmittedOrder | None = None
    ) -> None:
        self.ledger = post(self.ledger, entry)
        self.emettre(LedgerEntryRecorded(entry=entry), actor_id, cause)

    def ecrire(
        self,
        debit: int,
        credit: int,
        montant: int,
        motif: Reason,
        actor_id: int,
        cause: SubmittedOrder | None,
    ) -> None:
        """Passe une écriture si le montant est positif. L'enveloppe porte `actor_id` ; elle ne
        porte l'ordre cause que s'il est de cet acteur."""
        if montant <= 0:
            return
        self.passer(
            LedgerEntry(
                debit_account_id=debit,
                credit_account_id=credit,
                amount=montant,
                reason=motif,
                cause=identite(cause) if cause is not None else None,
            ),
            actor_id,
            _propre(cause, actor_id),
        )

    def station_du_systeme(self, system_id: int) -> Station | None:
        """La station du système, s'il en a une (un système a au plus une station)."""
        for station_id in sorted(self.stations):
            if self.stations[station_id].system_id == system_id:
                return self.stations[station_id]
        return None

    def gisement(self, system_id: int, ore_id: int) -> Deposit | None:
        for d in sorted(self.deposits.values(), key=lambda g: g.id):
            if d.system_id == system_id and d.ore_id == ore_id:
                return d
        return None

    def portefeuille(self, actor_id: int) -> Account:
        for c in self.ledger.accounts:
            if c.kind is AccountKind.PERSONAL_WALLET and c.owner_id == actor_id:
                return c
        raise KeyError(actor_id)

    def sequestre(self, actor_id: int) -> int:
        """Le compte de séquestre de l'acteur, ouvert à son premier ordre d'achat en file."""
        for c in self.ledger.accounts:
            if c.kind is AccountKind.ESCROW and c.owner_id == actor_id:
                return c.id
        self.ledger, nouveau = ouvrir(self.ledger, AccountKind.ESCROW, actor_id)
        return nouveau

    def place(self, vaisseau: Ship, item_id: int) -> int:
        """Le nombre d'unités de l'objet qui tiennent encore dans la soute."""
        return room_for(vaisseau.capacity, vaisseau.cargo, self.tunables.items, item_id)

    def hangar(self, actor_id: int, station_id: int) -> tuple[int, ...]:
        return contenu(self.hangars, actor_id, station_id, len(self.tunables.items))

    def au_hangar(self, actor_id: int, station_id: int, item_id: int, variation: int) -> None:
        self.hangars = deposer(
            self.hangars, actor_id, station_id, item_id, variation, len(self.tunables.items)
        )

    def au_stock(self, station_id: int, item_id: int, variation: int) -> None:
        station = self.stations[station_id]
        self.stations[station_id] = msgspec.structs.replace(
            station, stocks=ajouter(station.stocks, item_id, variation)
        )

    def holder(self, actor_id: int) -> Holder:
        return Holder[self.actors[actor_id].kind.name]

    def ordres_en_file(self, actor_id: int) -> int:
        return sum(1 for o in self.ordres.values() if o.actor_id == actor_id)

    def budget(self, actor_id: int) -> int:
        acteur = self.actors.get(actor_id)
        return acteur.action_budget if acteur is not None else 0


def _propre(cause: SubmittedOrder | None, actor_id: int) -> SubmittedOrder | None:
    """L'ordre cause, s'il est de l'acteur de l'enveloppe."""
    return cause if cause is not None and cause.order.actor_id == actor_id else None


def ajouter(quantites: tuple[int, ...], item_id: int, variation: int) -> tuple[int, ...]:
    """Les quantités par objet, dont celle de `item_id` a changé de `variation`."""
    return tuple(q + variation if i == item_id - 1 else q for i, q in enumerate(quantites))


def plus_court_chemin(
    voisins: dict[int, tuple[int, ...]], depart: int, arrivee: int
) -> tuple[int, ...]:
    """Parcours en largeur, voisins par identifiant croissant ; la route exclut le départ.

    Chaque système découvert garde sa route depuis le départ : aucune boucle ne remonte les
    prédécesseurs (un mutant de cette boucle la rendait infinie et saturait la mémoire)."""
    routes: dict[int, tuple[int, ...]] = {depart: ()}
    file = [depart]
    while file:
        courant = file.pop(0)
        if courant == arrivee:
            break
        for voisin in sorted(voisins[courant]):
            if voisin in voisins and voisin not in routes:
                routes[voisin] = (*routes[courant], voisin)
                file.append(voisin)
    return routes[arrivee]


# --- Examen des ordres (« Moment des contrôles », Interfaces (amendement 1))


def _incoming(vaisseau: Ship, commande: PlaceOrder) -> Incoming:
    if vaisseau.docked_station_id is None:
        raise AssertionError("ordre de marché d'un vaisseau qui n'est pas à quai")
    return Incoming(
        actor_id=vaisseau.owner_id,
        ship_id=vaisseau.id,
        station_id=vaisseau.docked_station_id,
        item_id=commande.item_id,
        side=commande.side,
        quantity=commande.quantity,
        limit_price=commande.limit_price,
    )


def _valeur(executions: tuple[Fill, ...]) -> int:
    return sum(e.quantity * e.price for e in executions)


def _cout_d_achat(executions: tuple[Fill, ...]) -> int:
    """Ce que paie l'acheteur pour ces exécutions : celles contre l'échelle de la station sont
    réglées ensemble, les autres une à une."""
    station = tuple(e for e in executions if e.open_order_id is None)
    acteurs = sum(
        trade_amount(e.quantity, e.price) for e in executions if e.open_order_id is not None
    )
    return div_trunc(_valeur(station), CENT) + acteurs


def _refus_de_marche(
    t: _Tick, commande: PlaceOrder
) -> tuple[RefusalCode | None, tuple[Fill, ...], int]:
    """Les contrôles « au passage » d'un ordre de marché, sur l'état du moment : marchandise,
    nombre d'ordres en file, argent. Rend aussi les exécutions et le reste."""
    vaisseau = t.ships[commande.ship_id]
    acteur = vaisseau.owner_id
    station_id = vaisseau.docked_station_id or 0
    if commande.side is Side.SELL:
        if commande.source is Source.CARGO:
            if commande.quantity > vaisseau.cargo[commande.item_id - 1]:
                return RefusalCode.QUANTITY_EXCEEDS_CARGO, (), 0
        elif commande.quantity > t.hangar(acteur, station_id)[commande.item_id - 1]:
            return RefusalCode.QUANTITY_EXCEEDS_HANGAR, (), 0
    executions, reste = match(t.etat(), _incoming(vaisseau, commande), t.tunables)
    if reste > 0 and t.ordres_en_file(acteur) >= t.tunables.max_open_orders:
        return RefusalCode.TOO_MANY_ORDERS, (), 0
    besoin = fee(reste, commande.limit_price, t.tunables)
    if commande.side is Side.BUY:
        besoin += _cout_d_achat(executions) + escrow_amount(reste, commande.limit_price)
    if besoin > t.portefeuille(acteur).balance:
        return RefusalCode.INSUFFICIENT_FUNDS, (), 0
    return None, executions, reste


def _refus_de_transfert(t: _Tick, commande: Transfer) -> RefusalCode | None:
    vaisseau = t.ships[commande.ship_id]
    if commande.direction is Direction.LOAD:
        station_id = vaisseau.docked_station_id or 0
        if commande.quantity > t.hangar(vaisseau.owner_id, station_id)[commande.item_id - 1]:
            return RefusalCode.QUANTITY_EXCEEDS_HANGAR
        if commande.quantity > t.place(vaisseau, commande.item_id):
            return RefusalCode.CARGO_FULL
    elif commande.quantity > vaisseau.cargo[commande.item_id - 1]:
        return RefusalCode.QUANTITY_EXCEEDS_CARGO
    return None


def _refus_de_deplacement(t: _Tick, vaisseau: Ship, commande: Move | Mine) -> RefusalCode | None:
    if vaisseau.docked_station_id is not None:
        return RefusalCode.SHIP_DOCKED
    if vaisseau.activity is Activity.EN_ROUTE:
        return RefusalCode.SHIP_EN_ROUTE
    if isinstance(commande, Move):
        if commande.target_system_id not in t.systems:
            return RefusalCode.UNKNOWN_SYSTEM
        if commande.target_system_id == vaisseau.system_id:
            return RefusalCode.ALREADY_THERE
        return None
    gisement = t.gisement(vaisseau.system_id, commande.ore_id)
    if gisement is None:
        return RefusalCode.NO_DEPOSIT_FOR_ORE
    if gisement.stock == 0:
        return RefusalCode.DEPOSIT_EMPTY
    if t.place(vaisseau, commande.ore_id) == 0:
        return RefusalCode.CARGO_FULL
    return None


def _refus_d_amarrage(t: _Tick, vaisseau: Ship, commande: Dock | Undock) -> RefusalCode | None:
    if isinstance(commande, Undock):
        return RefusalCode.NOT_AT_STATION if vaisseau.docked_station_id is None else None
    if vaisseau.activity is Activity.EN_ROUTE:
        return RefusalCode.SHIP_EN_ROUTE
    if vaisseau.docked_station_id is not None:
        return RefusalCode.SHIP_DOCKED
    station = t.stations.get(commande.station_id)
    if station is None or station.system_id != vaisseau.system_id:
        return RefusalCode.UNKNOWN_STATION
    return None


def _refus_de_file(
    t: _Tick, vaisseau: Ship, commande: PlaceOrder | CancelOrder | Transfer
) -> RefusalCode | None:
    """Les contrôles d'un ordre de marché, d'une annulation ou d'un transfert, avant le budget."""
    if isinstance(commande, CancelOrder):
        ordre = t.ordres.get(commande.open_order_id)
        if ordre is None:
            return RefusalCode.UNKNOWN_ORDER
        if ordre.actor_id != vaisseau.owner_id:
            return RefusalCode.NOT_ORDER_OWNER
        if vaisseau.docked_station_id != ordre.station_id:
            return RefusalCode.NOT_AT_STATION
        return None
    if vaisseau.docked_station_id is None:
        return RefusalCode.NOT_AT_STATION
    if commande.quantity <= 0:
        return RefusalCode.QUANTITY_NOT_POSITIVE
    if not 1 <= commande.item_id <= len(t.tunables.items):
        return RefusalCode.UNKNOWN_ITEM
    if isinstance(commande, PlaceOrder):
        if commande.limit_price <= 0:
            return RefusalCode.PRICE_NOT_POSITIVE
        if commande.duration_ticks not in t.tunables.order_durations:
            return RefusalCode.UNKNOWN_DURATION
    return None


def _refus_d_etat(t: _Tick, soumis: SubmittedOrder) -> RefusalCode | None:
    """Les contrôles du tableau des ordres, sur l'état du début du tick, dans leur séquence ; le
    budget ; puis ceux « au passage », faits une première fois ici."""
    ordre = soumis.order
    commande = ordre.command
    if not isinstance(commande, ORDRES_DE_VAISSEAU):
        return RefusalCode.FORBIDDEN_CATEGORY
    vaisseau = t.ships.get(commande.ship_id)
    if vaisseau is None:
        return RefusalCode.UNKNOWN_SHIP
    if vaisseau.owner_id != ordre.actor_id:
        return RefusalCode.NOT_OWNER
    if isinstance(commande, (Move, Mine)):
        refus = _refus_de_deplacement(t, vaisseau, commande)
    elif isinstance(commande, (Dock, Undock)):
        refus = _refus_d_amarrage(t, vaisseau, commande)
    else:
        refus = _refus_de_file(t, vaisseau, commande)
    if refus is not None:
        return refus
    if t.budget(ordre.actor_id) <= 0:
        return RefusalCode.NO_ACTION_LEFT
    if isinstance(commande, PlaceOrder):
        return _refus_de_marche(t, commande)[0]
    if isinstance(commande, Transfer):
        return _refus_de_transfert(t, commande)
    return None


def _arreter_minage(t: _Tick, vaisseau: Ship, cause: SubmittedOrder | None = None) -> Ship:
    """Arrête un minage en cours : événement « fin de minage », vaisseau à l'arrêt.

    `cause` est l'ordre qui remplace le minage, ou None quand les règles l'arrêtent."""
    if vaisseau.activity is not Activity.MINING:
        return vaisseau
    t.emettre(
        MiningEnded(ship_id=vaisseau.id, quantity=vaisseau.mined_since_start),
        vaisseau.owner_id,
        cause,
    )
    return msgspec.structs.replace(
        vaisseau, activity=Activity.IDLE, mining_ore_id=None, mined_since_start=0
    )


def _creer_personnage(t: _Tick, soumis: SubmittedOrder, commande: CreateCharacter) -> None:
    actor_id = max(t.actors, default=0) + 1
    ship_id = max(t.ships, default=0) + 1
    t.actors[actor_id] = Actor(
        id=actor_id, kind=commande.actor_kind, action_budget=t.tunables.budget_max
    )
    t.ledger, portefeuille = ouvrir(t.ledger, AccountKind.PERSONAL_WALLET, actor_id)
    stations = sorted(t.stations)
    depart = t.stations[stations[rem_trunc(actor_id - 1, len(stations))]]
    t.ships[ship_id] = Ship(
        id=ship_id,
        owner_id=actor_id,
        system_id=depart.system_id,
        capacity=t.tunables.cargo_capacity,
        activity=Activity.IDLE,
        route=(),
        ticks_to_next_jump=0,
        cargo=(0,) * len(t.tunables.items),
        mining_ore_id=None,
        mined_since_start=0,
    )
    t.emettre(
        CharacterCreated(actor_id=actor_id, actor_kind=commande.actor_kind, ship_id=ship_id),
        actor_id,
        soumis,
    )
    if commande.actor_kind is ActorKind.NPC:
        # La dotation d'un PNJ (réglage de développement, Technical Plan, point 1, amendement 1).
        t.ecrire(
            ISSUANCE_ACCOUNT_ID,
            portefeuille,
            t.tunables.npc_start_money,
            Reason.STARTING_GRANT,
            actor_id,
            None,
        )
    t.results.append(
        OrderResult(
            # Une création n'est acceptée que sans émetteur (ordre d'administration du serveur).
            recipient_actor_id=None,
            order_id=identite(soumis),
            accepted=True,
            refusal=None,
            text="personnage créé",
            budget_left=t.tunables.budget_max,
        )
    )


def _accepter(t: _Tick, soumis: SubmittedOrder) -> None:
    t.results.append(
        OrderResult(
            recipient_actor_id=soumis.sender_actor_id,
            order_id=identite(soumis),
            accepted=True,
            refusal=None,
            text="ordre accepté",
            budget_left=t.budget(soumis.order.actor_id),
        )
    )


def _appliquer(t: _Tick, soumis: SubmittedOrder, commande: OrdreDeVaisseau) -> None:
    ordre = soumis.order
    acteur = t.actors[ordre.actor_id]
    t.actors[acteur.id] = msgspec.structs.replace(acteur, action_budget=acteur.action_budget - 1)
    vaisseau = _arreter_minage(t, t.ships[commande.ship_id], soumis)
    if isinstance(commande, Move):
        voisins = {s.id: s.neighbors for s in t.systems.values()}
        route = plus_court_chemin(voisins, vaisseau.system_id, commande.target_system_id)
        vaisseau = msgspec.structs.replace(
            vaisseau,
            activity=Activity.EN_ROUTE,
            route=route,
            ticks_to_next_jump=t.tunables.jump_ticks,
        )
    elif isinstance(commande, Mine):
        vaisseau = msgspec.structs.replace(
            vaisseau, activity=Activity.MINING, mining_ore_id=commande.ore_id, mined_since_start=0
        )
        t.emettre(
            MiningStarted(ship_id=vaisseau.id, ore_id=commande.ore_id, rate=t.tunables.mining_rate),
            vaisseau.owner_id,
            soumis,
        )
    elif isinstance(commande, Dock):
        t.amarrages.append((soumis, commande))
    elif isinstance(commande, Undock):
        t.desamarrages.append((soumis, commande))
    elif isinstance(commande, CancelOrder):
        t.annulations.append((soumis, commande))
    elif isinstance(commande, Transfer):
        t.transferts.append((soumis, commande))
    else:
        t.marche.append((soumis, commande))
    t.ships[vaisseau.id] = vaisseau
    # Le résultat d'un ordre de la phase des échanges n'est connu qu'à son passage.
    if isinstance(commande, (Move, Mine, Dock, Undock)):
        _accepter(t, soumis)


def _refuser(t: _Tick, soumis: SubmittedOrder, code: RefusalCode) -> None:
    destinataire = soumis.sender_actor_id
    t.emettre(OrderRefused(order_id=identite(soumis), refusal=code), destinataire, soumis)
    t.results.append(
        OrderResult(
            recipient_actor_id=destinataire,
            order_id=identite(soumis),
            accepted=False,
            refusal=code,
            text=code.value,
            budget_left=t.budget(destinataire) if destinataire is not None else 0,
        )
    )


def _examiner(t: _Tick, orders: tuple[SubmittedOrder, ...]) -> None:
    # Un seul ordre examiné par (acteur, vaisseau) : le premier dans l'ordre (acteur, numéro),
    # donc celui de plus petit numéro ; les autres sont remplacés, même à numéro égal.
    examines: dict[tuple[int, int], int] = {}
    for soumis in sorted(orders, key=lambda s: (s.order.actor_id, s.order.number)):
        ordre = soumis.order
        commande = ordre.command
        if soumis.sender_actor_id is None:
            if ordre.category is OrderCategory.ADMIN and isinstance(commande, CreateCharacter):
                _creer_personnage(t, soumis, commande)
            else:
                _refuser(t, soumis, RefusalCode.FORBIDDEN_CATEGORY)
            continue
        if soumis.reception_refusal is not None:
            _refuser(t, soumis, soumis.reception_refusal)
            continue
        if isinstance(commande, ORDRES_DE_VAISSEAU):
            cle = (ordre.actor_id, commande.ship_id)
            if cle in examines:
                _refuser(t, soumis, RefusalCode.SUPERSEDED)
                continue
            examines[cle] = ordre.number
        code = _refus_d_etat(t, soumis)
        if code is not None:
            _refuser(t, soumis, code)
        elif isinstance(commande, ORDRES_DE_VAISSEAU):
            _appliquer(t, soumis, commande)


# --- Phase des déplacements


def _vaisseau(etat: State, ship_id: int) -> Ship:
    for s in etat.ships:
        if s.id == ship_id:
            return s
    raise KeyError(ship_id)


def _deplacement(t: _Tick) -> None:
    for soumis, desamarrage in sorted(t.desamarrages, key=lambda e: e[1].ship_id):
        vaisseau = t.ships[desamarrage.ship_id]
        station_id = vaisseau.docked_station_id or 0
        t.ships[vaisseau.id] = _vaisseau(undock(t.etat(), vaisseau), vaisseau.id)
        t.emettre(
            Undocked(ship_id=vaisseau.id, system_id=vaisseau.system_id, station_id=station_id),
            vaisseau.owner_id,
            soumis,
        )
    for ship_id in sorted(t.ships):
        vaisseau = t.ships[ship_id]
        if vaisseau.activity is not Activity.EN_ROUTE:
            continue
        restant = vaisseau.ticks_to_next_jump - 1
        if restant > 0:
            t.ships[ship_id] = msgspec.structs.replace(vaisseau, ticks_to_next_jump=restant)
            continue
        suivant = vaisseau.route[0]
        t.emettre(Departed(ship_id=ship_id, system_id=vaisseau.system_id), vaisseau.owner_id)
        t.emettre(Arrived(ship_id=ship_id, system_id=suivant), vaisseau.owner_id)
        route = vaisseau.route[1:]
        t.ships[ship_id] = msgspec.structs.replace(
            vaisseau,
            system_id=suivant,
            route=route,
            activity=Activity.EN_ROUTE if route else Activity.IDLE,
            ticks_to_next_jump=t.tunables.jump_ticks if route else 0,
        )
    for soumis, amarrage in sorted(t.amarrages, key=lambda e: e[1].ship_id):
        vaisseau = t.ships[amarrage.ship_id]
        t.ships[vaisseau.id] = _vaisseau(dock(t.etat(), vaisseau, amarrage.station_id), vaisseau.id)
        t.emettre(
            Docked(
                ship_id=vaisseau.id, system_id=vaisseau.system_id, station_id=amarrage.station_id
            ),
            vaisseau.owner_id,
            soumis,
        )


# --- Phase du minage


def _minage(t: _Tick) -> None:
    par_gisement: dict[int, list[Ship]] = {}
    for ship_id in sorted(t.ships):
        vaisseau = t.ships[ship_id]
        if vaisseau.activity is not Activity.MINING or vaisseau.mining_ore_id is None:
            continue
        gisement = t.gisement(vaisseau.system_id, vaisseau.mining_ore_id)
        if gisement is not None:
            par_gisement.setdefault(gisement.id, []).append(vaisseau)
    for deposit_id in sorted(par_gisement):
        gisement = t.deposits[deposit_id]
        vaisseaux = par_gisement[deposit_id]
        demandes = {
            v.id: min(t.tunables.mining_rate, t.place(v, gisement.ore_id)) for v in vaisseaux
        }
        if sum(demandes.values()) > gisement.stock:
            vaisseaux = sorted(
                vaisseaux,
                key=lambda v: (keyed_draw(t.world_seed, t.tick, v.id, MOTIF_MINAGE), v.id),
            )
        stock = gisement.stock
        for vaisseau in vaisseaux:
            recu = min(demandes[vaisseau.id], stock)
            stock -= recu
            vaisseau = msgspec.structs.replace(
                vaisseau,
                cargo=ajouter(vaisseau.cargo, gisement.ore_id, recu),
                mined_since_start=vaisseau.mined_since_start + recu,
            )
            t.ships[vaisseau.id] = vaisseau
        t.deposits[deposit_id] = msgspec.structs.replace(gisement, stock=stock)
    for ship_id in sorted(v.id for vaisseaux in par_gisement.values() for v in vaisseaux):
        courant = t.ships[ship_id]
        gisement_courant = t.gisement(courant.system_id, courant.mining_ore_id or 0)
        if (
            gisement_courant is None
            or gisement_courant.stock == 0
            or t.place(courant, gisement_courant.ore_id) == 0
        ):
            t.ships[ship_id] = _arreter_minage(t, courant)


# --- Phase des échanges


def _echanges(t: _Tick) -> None:
    """Les annulations, puis les transferts, par vaisseau ; puis les ordres de marché du tick, un
    par un, dans l'ordre du tirage à clé : la position dans ce tirage est le rang de départage.
    `_commerce` applique chaque groupe d'exécutions : objets, paiement, séquestre et `taxe`."""
    for soumis, annulation in sorted(t.annulations, key=lambda e: e[1].ship_id):
        _annuler(t, soumis, annulation)
    for soumis, transfert in sorted(t.transferts, key=lambda e: e[1].ship_id):
        _transferer(t, soumis, transfert)
    tirage = sorted(
        t.marche,
        key=lambda e: (
            keyed_draw(t.world_seed, t.tick, e[1].ship_id, MOTIF_COMMERCE),
            e[1].ship_id,
        ),
    )
    for rang, (soumis, commande) in enumerate(tirage):
        _placer(t, soumis, commande, rang)


def _annuler(t: _Tick, soumis: SubmittedOrder, commande: CancelOrder) -> None:
    ordre = t.ordres.get(commande.open_order_id)
    if ordre is None or ordre.actor_id != soumis.order.actor_id:
        _refuser(t, soumis, RefusalCode.UNKNOWN_ORDER)
        return
    _retirer(t, ordre, soumis)
    _accepter(t, soumis)


def _retirer(t: _Tick, ordre: OpenOrder, cause: SubmittedOrder | None) -> None:
    """Retire un ordre de la file : annulation (`cause`, l'ordre d'annulation) ou expiration
    (`cause` None). Une vente rend ses objets au hangar, un achat son séquestre."""
    del t.ordres[ordre.id]
    rendus = ordre.remaining if ordre.side is Side.SELL else 0
    if rendus > 0:
        t.au_hangar(ordre.actor_id, ordre.station_id, ordre.item_id, rendus)
    if ordre.escrow > 0:
        t.ecrire(
            t.sequestre(ordre.actor_id),
            t.portefeuille(ordre.actor_id).id,
            ordre.escrow,
            Reason.ESCROW_RELEASE,
            ordre.actor_id,
            cause,
        )
    evenement: OrderCancelled | OrderExpired
    if cause is not None:
        evenement = OrderCancelled(
            open_order_id=ordre.id, returned_quantity=rendus, returned_money=ordre.escrow
        )
    else:
        evenement = OrderExpired(
            open_order_id=ordre.id, returned_quantity=rendus, returned_money=ordre.escrow
        )
    t.emettre(evenement, ordre.actor_id, cause)


def _transferer(t: _Tick, soumis: SubmittedOrder, commande: Transfer) -> None:
    refus = _refus_de_transfert(t, commande)
    if refus is not None:
        _refuser(t, soumis, refus)
        return
    vaisseau = t.ships[commande.ship_id]
    station_id = vaisseau.docked_station_id or 0
    apres = transfer(t.etat(), vaisseau, commande.item_id, commande.quantity, commande.direction)
    t.ships[vaisseau.id] = _vaisseau(apres, vaisseau.id)
    t.hangars = apres.hangars
    t.emettre(
        Transferred(
            ship_id=vaisseau.id,
            station_id=station_id,
            item_id=commande.item_id,
            quantity=commande.quantity,
            direction=commande.direction,
        ),
        vaisseau.owner_id,
        soumis,
    )
    _accepter(t, soumis)


def _placer(t: _Tick, soumis: SubmittedOrder, commande: PlaceOrder, rang: int) -> None:
    """Un ordre de marché, à son passage : contrôles, exécutions, puis le reste en file."""
    refus, executions, reste = _refus_de_marche(t, commande)
    if refus is not None:
        _refuser(t, soumis, refus)
        return
    vaisseau = t.ships[commande.ship_id]
    acteur = vaisseau.owner_id
    station_id = vaisseau.docked_station_id or 0
    if commande.side is Side.SELL:
        if commande.source is Source.CARGO:
            t.ships[vaisseau.id] = msgspec.structs.replace(
                vaisseau, cargo=ajouter(vaisseau.cargo, commande.item_id, -commande.quantity)
            )
        else:
            t.au_hangar(acteur, station_id, commande.item_id, -commande.quantity)
    entrant = _Partie(actor_id=acteur, ship_id=vaisseau.id, open_order_id=None, cause=soumis)
    au_prix_de_la_station = tuple(e for e in executions if e.open_order_id is None)
    if au_prix_de_la_station:
        _commerce(
            t, station_id, commande.item_id, commande.side, entrant, None, au_prix_de_la_station
        )
    for e in executions:
        if e.open_order_id is not None:
            ordre = t.ordres[e.open_order_id]
            en_file = _Partie(
                actor_id=ordre.actor_id, ship_id=ordre.ship_id, open_order_id=ordre.id, cause=None
            )
            _commerce(t, station_id, commande.item_id, commande.side, entrant, en_file, (e,))
    if reste > 0:
        _mettre_en_file(t, soumis, commande, station_id, reste, rang)
    _accepter(t, soumis)


def _mettre_en_file(
    t: _Tick, soumis: SubmittedOrder, commande: PlaceOrder, station_id: int, reste: int, rang: int
) -> None:
    acteur = soumis.order.actor_id
    portefeuille = t.portefeuille(acteur).id
    frais = fee(reste, commande.limit_price, t.tunables)
    t.ecrire(portefeuille, DESTRUCTION_ACCOUNT_ID, frais, Reason.ORDER_FEE, acteur, soumis)
    sequestre = escrow_amount(reste, commande.limit_price) if commande.side is Side.BUY else 0
    if sequestre > 0:
        t.ecrire(portefeuille, t.sequestre(acteur), sequestre, Reason.ORDER_ESCROW, acteur, soumis)
    ordre = OpenOrder(
        id=t.next_order_id,
        actor_kind=t.actors[acteur].kind,
        station_id=station_id,
        item_id=commande.item_id,
        side=commande.side,
        limit_price=commande.limit_price,
        remaining=reste,
        arrival_tick=t.tick,
        rank=rang,
        actor_id=acteur,
        ship_id=commande.ship_id,
        expiry_tick=t.tick + commande.duration_ticks,
        escrow=sequestre,
    )
    t.ordres[ordre.id] = ordre
    t.next_order_id += 1
    t.emettre(
        OrderPlaced(
            open_order_id=ordre.id,
            station_id=station_id,
            item_id=commande.item_id,
            side=commande.side,
            quantity=reste,
            limit_price=commande.limit_price,
            expiry_tick=ordre.expiry_tick,
            fee=frais,
        ),
        acteur,
        soumis,
    )


def _commerce(
    t: _Tick,
    station_id: int,
    item_id: int,
    cote: Side,
    partie: _Partie,
    autre: _Partie | None,
    executions: tuple[Fill, ...],
) -> None:
    """Règle un groupe d'exécutions entre `partie`, de côté `cote`, et `autre` (un acteur, ou la
    station si None) : objets, paiement, séquestre, `taxe`, et les événements. Un groupe contre
    une station est réglé en une fois, la taxe portant sur son total."""
    acheteur, vendeur = (partie, autre) if cote is Side.BUY else (autre, partie)
    quantite = sum(e.quantity for e in executions)
    if autre is None:
        paiement = div_trunc(_valeur(executions), CENT)
    else:
        paiement = sum(trade_amount(e.quantity, e.price) for e in executions)
    cause = partie.cause
    # Les objets : un achat arrive au hangar de l'acheteur, dans la station de l'ordre ; ceux d'un
    # vendeur acteur ont déjà quitté sa soute ou son hangar.
    if acheteur is not None:
        t.au_hangar(acheteur.actor_id, station_id, item_id, quantite)
    else:
        t.au_stock(station_id, item_id, quantite)
    if vendeur is None:
        t.au_stock(station_id, item_id, -quantite)
    # L'argent : un achat en file paie depuis son séquestre.
    if acheteur is not None and acheteur.open_order_id is not None:
        t.ecrire(
            t.sequestre(acheteur.actor_id),
            t.portefeuille(acheteur.actor_id).id,
            paiement,
            Reason.ESCROW_RELEASE,
            acheteur.actor_id,
            cause,
        )
    taxe = 0
    if vendeur is None:
        if acheteur is not None:
            t.ecrire(
                t.portefeuille(acheteur.actor_id).id,
                DESTRUCTION_ACCOUNT_ID,
                paiement,
                Reason.ITEM_PURCHASE,
                acheteur.actor_id,
                cause,
            )
    else:
        portefeuille = t.portefeuille(vendeur.actor_id).id
        if acheteur is None:
            t.ecrire(
                ISSUANCE_ACCOUNT_ID,
                portefeuille,
                paiement,
                Reason.ITEM_SALE,
                vendeur.actor_id,
                cause,
            )
        else:
            t.ecrire(
                t.portefeuille(acheteur.actor_id).id,
                portefeuille,
                paiement,
                Reason.TRADE_PAYMENT,
                acheteur.actor_id,
                cause,
            )
        taxe = sale_tax(paiement, t.tunables.tax_rate_bp)
        if taxe > 0:
            t.passer(
                LedgerEntry(
                    debit_account_id=portefeuille,
                    credit_account_id=DESTRUCTION_ACCOUNT_ID,
                    amount=taxe,
                    reason=Reason.SALE_TAX,
                    cause=identite(cause) if cause is not None else None,
                ),
                vendeur.actor_id,
                _propre(cause, vendeur.actor_id),
            )
    # Les ordres en file touchés.
    if acheteur is not None and acheteur.open_order_id is not None:
        _reduire(t, acheteur.open_order_id, quantite, paiement, cause)
    if vendeur is not None and vendeur.open_order_id is not None:
        _reduire(t, vendeur.open_order_id, quantite, 0, cause)
    # Les événements : une exécution publique chacune, puis les totaux de chaque acteur.
    achete = Holder.STATION if acheteur is None else t.holder(acheteur.actor_id)
    vendu = Holder.STATION if vendeur is None else t.holder(vendeur.actor_id)
    for e in executions:
        t.emettre(
            Trade(
                station_id=station_id,
                item_id=item_id,
                quantity=e.quantity,
                price=e.price,
                buyer_kind=achete,
                seller_kind=vendu,
            ),
            None,
        )
    if acheteur is not None:
        _totaliser(t, acheteur, station_id, item_id, Side.BUY, vendu, quantite, paiement, 0)
    if vendeur is not None:
        _totaliser(t, vendeur, station_id, item_id, Side.SELL, achete, quantite, paiement, taxe)


def _reduire(
    t: _Tick, ordre_id: int, quantite: int, paye: int, cause: SubmittedOrder | None
) -> None:
    """Un ordre en file perd la quantité exécutée ; un achat ramène son séquestre à ce que
    demande sa quantité restante, et rend la différence au portefeuille."""
    ordre = t.ordres[ordre_id]
    reste = ordre.remaining - quantite
    sequestre = ordre.escrow - paye
    if ordre.side is Side.BUY:
        besoin = escrow_amount(reste, ordre.limit_price)
        t.ecrire(
            t.sequestre(ordre.actor_id),
            t.portefeuille(ordre.actor_id).id,
            sequestre - besoin,
            Reason.ESCROW_RELEASE,
            ordre.actor_id,
            cause,
        )
        sequestre = besoin
    if reste == 0:
        del t.ordres[ordre_id]
    else:
        t.ordres[ordre_id] = msgspec.structs.replace(ordre, remaining=reste, escrow=sequestre)


def _totaliser(
    t: _Tick,
    partie: _Partie,
    station_id: int,
    item_id: int,
    cote: Side,
    contrepartie: Holder,
    quantite: int,
    paiement: int,
    taxe: int,
) -> None:
    ordre = partie.open_order_id if partie.open_order_id is not None else -partie.ship_id
    cle = (partie.actor_id, ordre, contrepartie)
    total = t.totaux.get(cle)
    if total is None:
        total = _Total(
            partie=partie,
            station_id=station_id,
            item_id=item_id,
            side=cote,
            counterparty=contrepartie,
        )
        t.totaux[cle] = total
    total.quantity += quantite
    total.payment += paiement
    total.tax += taxe


def _emettre_les_totaux(t: _Tick) -> None:
    for total in t.totaux.values():
        partie = total.partie
        t.emettre(
            OrderFilled(
                ship_id=partie.ship_id,
                open_order_id=partie.open_order_id,
                station_id=total.station_id,
                item_id=total.item_id,
                side=total.side,
                quantity=total.quantity,
                payment=total.payment,
                tax=total.tax,
                counterparty=total.counterparty,
            ),
            partie.actor_id,
            partie.cause,
        )


# --- Phase du règlement


def _reglement(t: _Tick) -> None:
    for actor_id in sorted(t.actors):
        acteur = t.actors[actor_id]
        budget = min(t.tunables.budget_max, acteur.action_budget + t.tunables.budget_regen)
        t.actors[actor_id] = msgspec.structs.replace(acteur, action_budget=budget)
    if rem_trunc(t.tick, t.tunables.regen_ticks) == 0:
        for deposit_id in sorted(t.deposits):
            gisement = msgspec.structs.replace(
                t.deposits[deposit_id], stock=t.tunables.deposit_stock
            )
            t.deposits[deposit_id] = gisement
            t.emettre(DepositRegenerated(deposit_id=deposit_id, stock=gisement.stock), None)
    if rem_trunc(t.tick, t.tunables.consumption_ticks) == 0:
        for station_id in sorted(t.stations):
            _consommer(t, station_id)
    for station_id in sorted(t.stations):
        for item_id in range(1, len(t.tunables.items) + 1):
            _rapprocher(t, station_id, item_id)
    for ordre in expired(t.etat(), t.tick):
        _retirer(t, ordre, None)


def _consommer(t: _Tick, station_id: int) -> None:
    """La station fait disparaître une part de chacun de ses stocks."""
    station = t.stations[station_id]
    consommes = tuple(
        mul_div_ceil(stock, t.tunables.consumption_bp, DIX_MILLE) for stock in station.stocks
    )
    t.stations[station_id] = msgspec.structs.replace(
        station, stocks=tuple(s - c for s, c in zip(station.stocks, consommes, strict=True))
    )
    for item_id, quantite in enumerate(consommes, start=1):
        if quantite > 0:
            t.emettre(
                StationConsumed(station_id=station_id, item_id=item_id, quantity=quantite), None
            )


def _rapprocher(t: _Tick, station_id: int, item_id: int) -> None:
    """Le rapprochement d'une station : son échelle, présentée comme un ordre nouveau de chaque
    côté, rencontre les ordres d'acteurs déjà en file, à leur prix, jusqu'à ce que plus rien ne
    s'exécute. Chaque exécution est réglée par ordre d'acteur."""
    if not any(o.station_id == station_id and o.item_id == item_id for o in t.ordres.values()):
        return
    execute = True
    while execute:
        execute = False
        for cote in (Side.SELL, Side.BUY):
            incoming = Incoming(
                actor_id=None,
                ship_id=None,
                station_id=station_id,
                item_id=item_id,
                side=cote,
                quantity=t.tunables.ladder_steps * t.tunables.ladder_block,
                limit_price=0,
            )
            executions, _ = match(t.etat(), incoming, t.tunables)
            par_ordre: dict[int, list[Fill]] = {}
            for e in executions:
                par_ordre.setdefault(e.open_order_id or 0, []).append(e)
            for ordre_id, groupe in par_ordre.items():
                ordre = t.ordres[ordre_id]
                partie = _Partie(
                    actor_id=ordre.actor_id,
                    ship_id=ordre.ship_id,
                    open_order_id=ordre.id,
                    cause=None,
                )
                _commerce(t, station_id, item_id, ordre.side, partie, None, tuple(groupe))
                execute = True


def step(
    state: State, orders: tuple[SubmittedOrder, ...], world_seed: int, tunables: Tunables
) -> tuple[State, tuple[Event, ...]]:
    """Fait avancer le monde d'un tick ; seul point d'entrée des règles (niveau 1, §2)."""
    t = _Tick(state, world_seed, tunables)
    _examiner(t, orders)
    _deplacement(t)
    _minage(t)
    _echanges(t)
    # Phase de combat : vide à M1.
    _reglement(t)
    _emettre_les_totaux(t)
    evenements = tuple(t.events)
    nouveau = State(
        tick=t.tick,
        systems=state.systems,
        deposits=tuple(t.deposits[i] for i in sorted(t.deposits)),
        stations=tuple(t.stations[i] for i in sorted(t.stations)),
        actors=tuple(t.actors[i] for i in sorted(t.actors)),
        ships=tuple(t.ships[i] for i in sorted(t.ships)),
        ledger=t.ledger,
        last_tick=LastTick(events=evenements, results=tuple(t.results)),
        open_orders=tuple(t.ordres[i] for i in sorted(t.ordres)),
        hangars=t.hangars,
        next_order_id=t.next_order_id,
    )
    return nouveau, evenements


__all__ = ["Phase", "step"]
