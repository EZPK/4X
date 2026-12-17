"""La fonction `observe`.

Document : docs/designs/niveau-2-m1-noyau.md, Technical Plan, point 5 ; niveau 1, §5.

`observe` lit tout dans l'état, et les réglages qu'il reçoit (ADR 0003). Les vues reprennent
les champs de données de l'état dont la classe de visibilité, relue dans les métadonnées msgspec,
est visible pour l'acteur : publique ; privée et détenue par lui ; de proximité (ADR 0005) et
détenue par lui, ou à portée. La *portée* d'un acteur est l'ensemble des systèmes de ses
vaisseaux et de leurs voisins, dans l'état reçu. Hors de portée, un vaisseau d'autrui disparaît
de l'observation, et un champ de proximité d'une entité publique (le stock d'un gisement) vaut
None. Les événements du dernier tick suivent la classe de leur type ; le système de référence
d'un événement de proximité est celui de sa charge utile, ou, pour un événement de gisement,
le système du gisement.
"""

from typing import Any

import msgspec
import msgspec.inspect

from fourx.core.ledger import Ledger
from fourx.core.market.ladder import ladder
from fourx.core.state import OpenOrder, State, Station
from fourx.core.tunables import Tunables
from fourx.schema.events import Arrived, Departed, DepositRegenerated, Docked, Event, Undocked
from fourx.schema.ledger import AccountKind
from fourx.schema.market import Holder
from fourx.schema.observation import (
    ActorView,
    BookView,
    DepositView,
    HangarView,
    LevelView,
    Observation,
    OtherShipView,
    OwnOrderView,
    OwnShipView,
    PublicTunablesView,
    StationView,
    SystemView,
)
from fourx.schema.orders import Side
from fourx.schema.visibility import Visibility, classe_de

NIVEAUX = 10
"""Le nombre de niveaux de prix d'un carnet observé, de chaque côté."""


def classes(type_entite: type[Any]) -> dict[str, Visibility | None]:
    """Classe de visibilité de chaque champ de données d'un type d'entité de l'état."""
    info = msgspec.inspect.type_info(type_entite)
    resultat: dict[str, Visibility | None] = {}
    for champ in info.fields:  # type: ignore[attr-defined]
        meta = champ.type
        resultat[champ.name] = classe_de(
            meta.extra if isinstance(meta, msgspec.inspect.Metadata) else None
        )
    return resultat


_PLANS: dict[tuple[type[Any], type[Any]], tuple[tuple[str, Visibility | None], ...]] = {}


def plan(type_entite: type[Any], type_vue: type[Any]) -> tuple[tuple[str, Visibility | None], ...]:
    """Les champs d'une vue et leur classe de visibilité dans l'état.

    Les métadonnées d'un type ne changent pas : le plan est relu une fois par couple de types,
    et non à chaque vue (msgspec.inspect est lent : 2 000 ticks prenaient plus de 30 s)."""
    cle = (type_entite, type_vue)
    if cle not in _PLANS:
        visibles = classes(type_entite)
        _PLANS[cle] = tuple(
            (champ.name, visibles[champ.name]) for champ in msgspec.structs.fields(type_vue)
        )
    return _PLANS[cle]


PUBLIQUE = (Visibility.PUBLIC,)
"""Classes visibles d'une entité hors de portée, ou d'un type sans champ de proximité."""
A_PORTEE = (Visibility.PUBLIC, Visibility.NEARBY)
"""Classes visibles d'une entité d'autrui à portée."""
DETENUE = (Visibility.PUBLIC, Visibility.NEARBY, Visibility.PRIVATE)
"""Classes visibles d'une entité détenue par l'acteur."""


def vue(entite: Any, type_vue: type[Any], visibles: tuple[Visibility, ...]) -> Any:
    """Construit une vue en ne copiant que les champs dont la classe est dans `visibles`.

    Un champ de proximité hors de portée vaut None ; tout autre champ invisible pour l'acteur
    lève une erreur."""
    valeurs: dict[str, Any] = {}
    for nom, classe in plan(type(entite), type_vue):
        if classe in visibles:
            valeurs[nom] = getattr(entite, nom)
        elif classe is Visibility.NEARBY:
            valeurs[nom] = None
        else:
            raise ValueError(f"champ {nom} invisible pour cet acteur")
    return type_vue(**valeurs)


def portee(state: State, actor_id: int) -> tuple[int, ...]:
    """Les systèmes des vaisseaux de l'acteur et leurs voisins, triés par identifiant."""
    voisins = {s.id: s.neighbors for s in state.systems}
    propres = [v.system_id for v in state.ships if v.owner_id == actor_id]
    return tuple(
        sorted(s.id for s in state.systems if any(s.id == p or s.id in voisins[p] for p in propres))
    )


def systeme_de_reference(state: State, evenement: Event) -> int:
    """Le système de référence d'un événement de proximité (Technical Plan, point 5)."""
    charge = evenement.payload
    if isinstance(charge, DepositRegenerated):
        return next(d.system_id for d in state.deposits if d.id == charge.deposit_id)
    if isinstance(charge, Departed | Arrived | Docked | Undocked):
        return charge.system_id
    raise ValueError(f"événement de proximité sans système de référence : {type(charge).__name__}")


def _visible(state: State, evenement: Event, actor_id: int, systemes: tuple[int, ...]) -> bool:
    if evenement.visibility is Visibility.PUBLIC:
        return True
    if evenement.visibility is Visibility.PRIVATE:
        return evenement.actor_id == actor_id
    if evenement.visibility is Visibility.NEARBY:
        return systeme_de_reference(state, evenement) in systemes
    return False


def _solde(ledger: Ledger, actor_id: int) -> int:
    for c in ledger.accounts:
        if c.kind is AccountKind.PERSONAL_WALLET and c.owner_id == actor_id:
            return c.balance
    return 0


_DU_PLUS_CHER = {Side.BUY: True, Side.SELL: False}
"""Le sens de tri des niveaux de chaque côté : les achats du plus cher, les ventes du moins cher."""


def _niveaux(offres: list[tuple[int, int, Holder]], cote: Side) -> tuple[LevelView, ...]:
    """Les offres regroupées par prix, du meilleur au moins bon, au plus `NIVEAUX`."""
    par_prix: dict[int, list[tuple[int, Holder]]] = {}
    for prix, quantite, holder in offres:
        par_prix.setdefault(prix, []).append((quantite, holder))
    prix_tries = sorted(par_prix, reverse=_DU_PLUS_CHER[cote])[:NIVEAUX]
    ordre = list(Holder)
    return tuple(
        LevelView(
            price=prix,
            quantity=sum(q for q, _ in par_prix[prix]),
            holders=tuple(h for h in ordre if any(h is x for _, x in par_prix[prix])),
        )
        for prix in prix_tries
    )


def carnet(
    station: Station, item_id: int, en_file: list[OpenOrder], tunables: Tunables
) -> BookView:
    """Le carnet d'un objet dans une station : l'échelle de la station et les ordres en file
    `en_file` de cet objet dans cette station."""
    achats, ventes = ladder(station, item_id, tunables)
    offres: dict[Side, list[tuple[int, int, Holder]]] = {
        Side.BUY: [(o.price, o.quantity, Holder.STATION) for o in achats],
        Side.SELL: [(o.price, o.quantity, Holder.STATION) for o in ventes],
    }
    for o in en_file:
        offres[o.side].append((o.limit_price, o.remaining, Holder[o.actor_kind.name]))
    return BookView(
        station_id=station.id,
        item_id=item_id,
        bids=_niveaux(offres[Side.BUY], Side.BUY),
        asks=_niveaux(offres[Side.SELL], Side.SELL),
    )


def carnets(state: State, tunables: Tunables) -> tuple[BookView, ...]:
    """Les carnets de chaque station et de chaque objet, dans l'ordre des identifiants. Ils sont
    publics : le serveur les calcule une fois par tick et les passe à `observe`."""
    par_lieu: dict[tuple[int, int], list[OpenOrder]] = {}
    for o in state.open_orders:
        par_lieu.setdefault((o.station_id, o.item_id), []).append(o)
    return tuple(
        carnet(s, item_id, par_lieu.get((s.id, item_id), []), tunables)
        for s in state.stations
        for item_id in range(1, len(tunables.items) + 1)
    )


def observe(
    state: State,
    actor_id: int,
    tunables: Tunables,
    books: tuple[BookView, ...] | None = None,
) -> Observation:
    """La vue de l'acteur. `books` : les carnets de `carnets(state, tunables)`, s'ils sont déjà
    calculés pour cet état ; sinon `observe` les calcule."""
    acteur = next((a for a in state.actors if a.id == actor_id), None)
    systemes = portee(state, actor_id)
    evenements = tuple(e for e in state.last_tick.events if _visible(state, e, actor_id, systemes))
    return Observation(
        tick=state.tick,
        actor_id=actor_id,
        systems=tuple(vue(s, SystemView, PUBLIQUE) for s in state.systems),
        deposits=tuple(
            vue(d, DepositView, A_PORTEE if d.system_id in systemes else PUBLIQUE)
            for d in state.deposits
        ),
        stations=tuple(vue(s, StationView, PUBLIQUE) for s in state.stations),
        actors=tuple(vue(a, ActorView, PUBLIQUE) for a in state.actors),
        own_ships=tuple(
            vue(v, OwnShipView, DETENUE) for v in state.ships if v.owner_id == actor_id
        ),
        other_ships=tuple(
            vue(v, OtherShipView, A_PORTEE)
            for v in state.ships
            if v.owner_id != actor_id and v.system_id in systemes
        ),
        wallet_balance=_solde(state.ledger, actor_id),
        action_budget=acteur.action_budget if acteur is not None else 0,
        events=evenements,
        results=tuple(r for r in state.last_tick.results if r.recipient_actor_id == actor_id),
        books=carnets(state, tunables) if books is None else books,
        own_orders=tuple(
            vue(o, OwnOrderView, DETENUE) for o in state.open_orders if o.actor_id == actor_id
        ),
        hangars=tuple(
            HangarView(station_id=h.station_id, quantities=h.quantities)
            for h in state.hangars
            if h.actor_id == actor_id
        ),
        public_tunables=PublicTunablesView(
            jump_ticks=tunables.jump_ticks,
            mining_rate=tunables.mining_rate,
            tax_rate_bp=tunables.tax_rate_bp,
            price_rules=tunables.price_rules,
            items=tunables.items,
            ladder_steps=tunables.ladder_steps,
            ladder_block=tunables.ladder_block,
            order_fee_bp=tunables.order_fee_bp,
            order_durations=tunables.order_durations,
            max_open_orders=tunables.max_open_orders,
        ),
    )
