"""Définitions d'étapes du marché à files d'ordres (J1, amendement 1).

Document : docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces (amendement 1) » et
point 8 quater. Ces étapes remplacent celles de S1 à S7 de J1.

Chemin protégé. Les étapes sont écrites avant le code : elles n'importent le code de `fourx`
qu'à l'intérieur des fonctions. S1 à S5 et S9 appliquent `step` directement, avec `Partie`
(`steps_noyau.py`), qui vérifie les invariants à chaque tick ; S6 et S7 passent par le serveur en
mémoire et le modèle client (`steps_partie.py`, `steps_ecrans.py`) ; S8 joue la partie générée.

Conventions que ces étapes figent :
- un prix limite s'écrit en unités avec deux décimales (« 10,20 ») et se passe en centièmes ;
- « au dernier tick, … a vendu … auprès de la station pour M » lit l'`OrderFilled` de l'acteur,
  émis au dernier tick, dont `counterparty` vaut `STATION` (« d'un acteur » : une autre valeur),
  et dont `payment` vaut M ;
- pour annuler un ordre, l'étape retrouve son identifiant dans l'`OrderPlaced` dont l'ordre
  cause (`causation_id`) porte le numéro donné ;
- le tick d'arrivée d'un ordre en file est le tick que produit le `step` qui l'examine (celui que
  porte l'ordre soumis, `steps_noyau.py`) : un ordre de 100 ticks arrivé au tick 4 expire au
  règlement du tick 104 ;
- `market.books_for` rend une ligne par station, de la plus proche à la plus lointaine, puis par
  identifiant ; la meilleure offre d'un côté est le premier niveau du carnet observé, et
  `travel_ticks` vaut le nombre de sauts × `jump_ticks` ;
- `PriceHistory()` se construit sans argument, reçoit une observation par tick, et lit les `Trade`
  de ses événements.
"""

import re
from pathlib import Path
from typing import Any

import msgspec
import pytest
from pytest_bdd import given, parsers, then, when

from tests.scenarios.steps import compat_j1
from tests.scenarios.steps.steps_noyau import REGLAGES_M1, Partie, numero
from tests.scenarios.steps.steps_partie import Serveur, importer, rang_minerai

OBJET = r"(?P<objet>(?:ore|item)_[a-z])"
NUMERO = r"(?:, avec le numéro (?P<num>\d+))?"


def rang_objet(libelle: str) -> int:
    """ore_a → 1, ore_b → 2, item_c → 3 (lettre de rang de l'identifiant)."""
    return ord(libelle[-1]) - ord("a") + 1


def en_centiemes(prix: str) -> int:
    """« 13,40 » → 1340."""
    trouve = re.fullmatch(r"(\d+),(\d\d)", prix)
    assert trouve is not None, prix
    return int(trouve.group(1) + trouve.group(2))


def num_ou_rien(num: str | None) -> int | None:
    return None if num is None else int(num)


# --- Étant donné


@given(parsers.re(r"un marché à files de test, avec une station dans (?P<systeme>system_\d+)"))
def marche_a_files(partie: Partie, systeme: str) -> None:
    partie.reglages = {
        **REGLAGES_M1,
        "price_high_bp": 15_000,
        "price_low_bp": 5_000,
        "full_stock": 500,
        "consumption_bp": 0,
        "ladder_steps": 3,
        "ladder_block": 10,
    }
    partie.systemes = [1, 2, 3]
    partie.station = numero(systeme)
    partie.gisements = {1: [1, 2, None], 2: [2, 3, None]}


@given(parsers.re(r"des frais de mise en file de (?P<part>\d+) %"))
def frais_de_mise_en_file(partie: Partie, part: str) -> None:
    partie.reglages["order_fee_bp"] = int(part) * 100


@given(parsers.re(r"une seconde station dans (?P<systeme>system_\d+)"))
def seconde_station(partie: Partie, systeme: str) -> None:
    partie.autres_stations = [numero(systeme)]


@given(
    parsers.re(
        r"un objet de plus dans les réglages : (?P<cle>item_c), de volume (?P<volume>\d+), "
        r"au prix de base (?P<p1>\d+) dans la station 1 et (?P<p2>\d+) dans la station 2"
        r"(?:, avec un stock de départ de (?P<stock>\d+))?"
    )
)
def objet_de_plus(
    partie: Partie, cle: str, volume: str, p1: str, p2: str, stock: str | None
) -> None:
    # Les réglages demandent un prix par station possible : la troisième reprend celui de la 2.
    objet: tuple[Any, ...] = (cle, int(volume), (int(p1), int(p2), int(p2)))
    if stock is not None:
        objet += (int(stock),)
    partie.reglages["objets_en_plus"] = [objet]


@given(parsers.re(r"la station 1 a au départ (?P<q>\d+) unités de " + OBJET + " en stock"))
def stock_de_depart(partie: Partie, q: str, objet: str) -> None:
    partie.stocks[rang_objet(objet)] = int(q)


@given(
    parsers.re(
        r"(?P<acteur>actor_\d+) et son vaisseau (?P<vaisseau>ship_\d+), à quai dans la station de "
        r"(?P<systeme>system_\d+)(?:, avec (?P<argent>\d+) dans son portefeuille)?"
        r"(?:, avec (?P<q>\d+) unités de " + OBJET + " en cargaison)?"
    )
)
def acteur_a_quai(
    partie: Partie,
    acteur: str,
    vaisseau: str,
    systeme: str,
    argent: str | None,
    q: str | None,
    objet: str | None,
) -> None:
    cargaison = [0, 0]
    if q is not None and objet is not None:
        rang = rang_objet(objet)
        cargaison += [0] * (rang - len(cargaison))
        cargaison[rang - 1] = int(q)
    partie.acteurs[numero(acteur)] = None
    partie.vaisseaux[numero(vaisseau)] = [numero(acteur), numero(systeme), cargaison]
    if argent is not None:
        partie.argent[numero(acteur)] = int(argent)
    partie.amarres.add(numero(vaisseau))


# --- Quand


@when(
    parsers.re(
        r"(?P<acteur>actor_\d+) place avec (?P<vaisseau>ship_\d+) un ordre "
        r"(?P<cote>d'achat|de vente) de (?P<q>\d+) "
        + OBJET
        + r" à (?P<prix>\d+,\d\d) pour (?P<duree>\d+) ticks"
        r"(?P<hangar>, depuis le hangar)?" + NUMERO
    )
)
def placer(
    partie: Partie,
    acteur: str,
    vaisseau: str,
    cote: str,
    q: str,
    objet: str,
    prix: str,
    duree: str,
    hangar: str | None,
    num: str | None,
) -> None:
    orders = importer("fourx.schema.orders")
    commande = orders.PlaceOrder(
        ship_id=numero(vaisseau),
        side=compat_j1.enum("Side").BUY if cote == "d'achat" else compat_j1.enum("Side").SELL,
        item_id=rang_objet(objet),
        quantity=int(q),
        limit_price=en_centiemes(prix),
        duration_ticks=int(duree),
        source=compat_j1.enum("Source").HANGAR if hangar else compat_j1.enum("Source").CARGO,
    )
    partie.ordonner(numero(acteur), commande, num_ou_rien(num))


def ordre_en_file_de(partie: Partie, acteur: int, num: int) -> int:
    """L'identifiant de l'ordre en file créé par l'ordre numéro `num` de l'acteur."""
    events = importer("fourx.schema.events")
    trouves = [
        e.payload.open_order_id
        for e in partie.evenements
        if isinstance(e.payload, events.OrderPlaced)
        and e.causation_id is not None
        and (e.causation_id.actor_id, e.causation_id.number) == (acteur, num)
    ]
    assert len(trouves) == 1, trouves
    return int(trouves[0])


@when(
    parsers.re(
        r"(?P<acteur>actor_\d+) annule avec (?P<vaisseau>ship_\d+) son ordre numéro (?P<cible>\d+)"
        + NUMERO
    )
)
def annuler(partie: Partie, acteur: str, vaisseau: str, cible: str, num: str | None) -> None:
    orders = importer("fourx.schema.orders")
    ident = ordre_en_file_de(partie, numero(acteur), int(cible))
    commande = orders.CancelOrder(ship_id=numero(vaisseau), open_order_id=ident)
    partie.ordonner(numero(acteur), commande, num_ou_rien(num))


@when(
    parsers.re(
        r"(?P<acteur>actor_\d+) ordonne à (?P<vaisseau>ship_\d+) de s'amarrer à la station "
        r"(?P<s>\d+)" + NUMERO
    )
)
def amarrer(partie: Partie, acteur: str, vaisseau: str, s: str, num: str | None) -> None:
    orders = importer("fourx.schema.orders")
    commande = orders.Dock(ship_id=numero(vaisseau), station_id=int(s))
    partie.ordonner(numero(acteur), commande, num_ou_rien(num))


@when(
    parsers.re(r"(?P<acteur>actor_\d+) ordonne à (?P<vaisseau>ship_\d+) de se désamarrer" + NUMERO)
)
def desamarrer(partie: Partie, acteur: str, vaisseau: str, num: str | None) -> None:
    orders = importer("fourx.schema.orders")
    commande = orders.Undock(ship_id=numero(vaisseau))
    partie.ordonner(numero(acteur), commande, num_ou_rien(num))


@when(
    parsers.re(
        r"(?P<acteur>actor_\d+) ordonne à (?P<vaisseau>ship_\d+) de (?P<sens>charger|décharger) "
        r"(?P<q>\d+) unités de " + OBJET + NUMERO
    )
)
def transferer(
    partie: Partie, acteur: str, vaisseau: str, sens: str, q: str, objet: str, num: str | None
) -> None:
    """Charger : du hangar vers la soute ; décharger : l'inverse."""
    orders = importer("fourx.schema.orders")
    direction = compat_j1.enum("Direction")
    commande = orders.Transfer(
        ship_id=numero(vaisseau),
        item_id=rang_objet(objet),
        quantity=int(q),
        direction=direction.LOAD if sens == "charger" else direction.UNLOAD,
    )
    partie.ordonner(numero(acteur), commande, num_ou_rien(num))


# --- Alors : S1 à S5 et S9


def du_dernier_tick(partie: Partie) -> list[Any]:
    return [e for e in partie.evenements if e.tick == partie.etat.tick]


@then(
    parsers.re(
        r"le hangar de (?P<acteur>actor_\d+) dans la station (?P<s>\d+) contient (?P<q>\d+) "
        r"unités de " + OBJET
    )
)
def hangar_contient(partie: Partie, acteur: str, s: str, q: str, objet: str) -> None:
    hangars = [
        h for h in partie.etat.hangars if (h.actor_id, h.station_id) == (numero(acteur), int(s))
    ]
    assert len(hangars) <= 1, hangars
    quantite = hangars[0].quantities[rang_objet(objet) - 1] if hangars else 0
    assert quantite == int(q)


@then(
    parsers.re(
        r"au dernier tick, (?P<acteur>actor_\d+) a (?P<sens>vendu|acheté) (?P<q>\d+) unités de "
        + OBJET
        + r" auprès (?P<qui>de la station|d'un acteur) pour (?P<montant>\d+)"
    )
)
def execution_au_dernier_tick(
    partie: Partie, acteur: str, sens: str, q: str, objet: str, qui: str, montant: str
) -> None:
    events = importer("fourx.schema.events")
    side = compat_j1.enum("Side").SELL if sens == "vendu" else compat_j1.enum("Side").BUY
    station = compat_j1.enum("Holder").STATION
    executions = [
        (e.payload.quantity, e.payload.payment, e.payload.counterparty == station)
        for e in du_dernier_tick(partie)
        if isinstance(e.payload, events.OrderFilled)
        and e.actor_id == numero(acteur)
        and e.payload.side == side
        and e.payload.item_id == rang_objet(objet)
    ]
    assert (int(q), int(montant), qui == "de la station") in executions, executions


@then(
    parsers.re(
        r"(?P<acteur>actor_\d+) a en file un ordre (?P<cote>d'achat|de vente) de (?P<q>\d+) "
        + OBJET
        + r" à (?P<prix>\d+,\d\d)"
    )
)
def ordre_en_file(partie: Partie, acteur: str, cote: str, q: str, objet: str, prix: str) -> None:
    side = compat_j1.enum("Side").BUY if cote == "d'achat" else compat_j1.enum("Side").SELL
    ordres = [
        (o.side, o.item_id, o.remaining, o.limit_price)
        for o in partie.etat.open_orders
        if o.actor_id == numero(acteur)
    ]
    assert (side, rang_objet(objet), int(q), en_centiemes(prix)) in ordres, ordres


@then(parsers.re(r"(?P<acteur>actor_\d+) n'a aucun ordre en file"))
def aucun_ordre(partie: Partie, acteur: str) -> None:
    assert not [o for o in partie.etat.open_orders if o.actor_id == numero(acteur)]


@then(
    parsers.re(
        r"le registre contient une écriture de frais de (?P<montant>\d+) "
        r"depuis le portefeuille de (?P<acteur>actor_\d+)"
    )
)
def ecriture_frais(partie: Partie, montant: str, acteur: str) -> None:
    motif = importer("fourx.schema.ledger").Reason.ORDER_FEE
    portefeuille = partie.portefeuille(numero(acteur)).id
    assert any(
        e.reason == motif
        and e.amount == int(montant)
        and e.debit_account_id == portefeuille
        and e.credit_account_id == 2
        for e in partie.ecritures()
    )


@then("aucune écriture de frais n'est passée au dernier tick")
def aucuns_frais(partie: Partie) -> None:
    events = importer("fourx.schema.events")
    motif = importer("fourx.schema.ledger").Reason.ORDER_FEE
    assert not [
        e
        for e in du_dernier_tick(partie)
        if isinstance(e.payload, events.LedgerEntryRecorded) and e.payload.entry.reason == motif
    ]


@then(parsers.re(r"la station (?P<s>\d+) a (?P<q>\d+) unités de " + OBJET + " en stock"))
def stock_de_station(partie: Partie, s: str, q: str, objet: str) -> None:
    station = next(x for x in partie.etat.stations if x.id == int(s))
    assert station.stocks[rang_objet(objet) - 1] == int(q)


@then(
    parsers.re(
        r"la cargaison de (?P<vaisseau>ship_\d+) contient (?P<q>\d+) unités de "
        r"(?P<objet>item_[a-z])"
    )
)
def cargaison_objet(partie: Partie, vaisseau: str, q: str, objet: str) -> None:
    assert partie.vaisseau(vaisseau).cargo[rang_objet(objet) - 1] == int(q)


@then(
    parsers.re(
        r"l'observation de (?P<acteur>actor_\d+) montre un carnet de " + OBJET + r" dans chaque "
        r"station, avec des offres d'achat et de vente"
    )
)
def carnet_partout(partie: Partie, acteur: str, objet: str) -> None:
    partie.construire()
    observe = importer("fourx.core.observe").observe
    observation = observe(partie.etat, numero(acteur), partie.tunables)
    item_id = rang_objet(objet)
    stations = sorted(s.id for s in partie.etat.stations)
    assert len(stations) >= 2, stations
    for station_id in stations:
        carnets = [
            c for c in observation.books if (c.station_id, c.item_id) == (station_id, item_id)
        ]
        assert len(carnets) == 1, (station_id, carnets)
        assert carnets[0].bids and carnets[0].asks, carnets[0]


# --- S6 : le marché de loin


def carnets_construits(observation: Any, item_id: int) -> Any:
    """L'observation, où le carnet de l'objet est construit à la main dans chaque station : deux
    niveaux de chaque côté, propres à la station, pour que les deux côtés et le choix du premier
    niveau soient vérifiés."""
    vues = importer("fourx.schema.observation")
    station = (compat_j1.enum("Holder").STATION,)

    def niveaux(*couples: tuple[int, int]) -> tuple[Any, ...]:
        return tuple(vues.LevelView(price=p, quantity=q, holders=station) for p, q in couples)

    autres = tuple(c for c in observation.books if c.item_id != item_id)
    construits = tuple(
        vues.BookView(
            station_id=s.id,
            item_id=item_id,
            bids=niveaux((1000 + 10 * s.id, 100 * s.id), (900, 5)),
            asks=niveaux((2000 + 10 * s.id, 50 * s.id), (2500, 7)),
        )
        for s in observation.stations
    )
    return msgspec.structs.replace(observation, books=autres + construits)


@then(
    parsers.re(
        r"le marché de loin de (?P<ore>ore_[a-z]) montre chaque station une fois, de la plus "
        r"proche à la plus lointaine, avec ses meilleures offres et la durée du trajet"
    )
)
def marche_de_loin(serveur: Serveur, ore: str) -> None:
    market = importer("fourx.clients.market")
    item_id = rang_minerai(ore)
    observation = carnets_construits(serveur.derniere("propriétaire"), item_id)
    dist = serveur.dist("propriétaire")
    saut = observation.public_tunables.jump_ticks

    def meilleure(niveaux: Any) -> tuple[int | None, int | None]:
        return (niveaux[0].price, niveaux[0].quantity) if niveaux else (None, None)

    attendues = []
    for s in sorted(observation.stations, key=lambda s: (dist[s.system_id], s.id)):
        carnets = [c for c in observation.books if (c.station_id, c.item_id) == (s.id, item_id)]
        assert len(carnets) == 1, (s.id, carnets)
        achat, vente = meilleure(carnets[0].bids), meilleure(carnets[0].asks)
        attendues.append((s.id, *achat, *vente, dist[s.system_id] * saut))
    assert len(attendues) >= 2, "une seule station : le scénario ne vérifie aucun ordre"
    lignes = [
        (
            b.station_id,
            b.best_bid,
            b.bid_quantity,
            b.best_ask,
            b.ask_quantity,
            b.travel_ticks,
        )
        for b in market.books_for(observation, item_id)
    ]
    assert lignes == attendues


# --- S7 : l'historique des prix


@pytest.fixture
def historique() -> dict[str, Any]:
    return {}


def echange(serveur: Serveur, tick: int, item_id: int, quantite: int, prix: int) -> Any:
    """Une exécution publique dans la station 1, construite à la main : une station vend à un
    humain."""
    events = importer("fourx.schema.events")
    visibility = importer("fourx.schema.visibility")
    version = importer("fourx.core.version")
    holder = compat_j1.enum("Holder")
    return events.Event(
        tick=tick,
        seq=0,
        event_schema_version=events.EVENT_SCHEMA_VERSION,
        rules_version=version.rules_version(serveur.tunables),
        actor_id=None,
        actor_kind=None,
        policy_id=None,
        policy_version=None,
        causation_id=None,
        visibility=visibility.Visibility.PUBLIC,
        payload=events.Trade(
            station_id=1,
            item_id=item_id,
            quantity=quantite,
            price=prix,
            buyer_kind=holder.HUMAN,
            seller_kind=holder.STATION,
        ),
    )


@when(
    parsers.re(
        r"l'historique des prix reçoit (?P<n>\d+) ticks d'observations, avec, dans la station 1, "
        r"une exécution de (?P<q1>\d+) (?P<ore>ore_[a-z]) à (?P<p1>\d+,\d\d) au tick (?P<t1>\d+) "
        r"et une de (?P<q2>\d+) (?P=ore) à (?P<p2>\d+,\d\d) au tick (?P<t2>\d+)"
    )
)
def remplir_historique(
    serveur: Serveur,
    historique: dict[str, Any],
    n: str,
    q1: str,
    ore: str,
    p1: str,
    t1: str,
    q2: str,
    p2: str,
    t2: str,
) -> None:
    """Les observations sont celles du serveur, dont on change le tick et les événements : seules
    deux d'entre elles portent une exécution."""
    item_id = rang_minerai(ore)
    modele = msgspec.structs.replace(serveur.derniere("propriétaire"), events=())
    echanges = {
        int(t1): echange(serveur, int(t1), item_id, int(q1), en_centiemes(p1)),
        int(t2): echange(serveur, int(t2), item_id, int(q2), en_centiemes(p2)),
    }
    suivi = importer("fourx.clients.price_history").PriceHistory()
    for tick in range(1, int(n) + 1):
        evenements = (echanges[tick],) if tick in echanges else ()
        suivi.record(msgspec.structs.replace(modele, tick=tick, events=evenements))
    historique["suivi"] = suivi


@then(
    parsers.re(
        r"l'historique d'un jour de (?P<ore>ore_[a-z]) dans la station (?P<s>\d+) a "
        r"(?P<n>\d+) tranches"
    )
)
def tranches_d_un_jour(historique: dict[str, Any], ore: str, s: str, n: str) -> None:
    jour = importer("fourx.clients.price_history").Period.DAY
    historique["tranches"] = historique["suivi"].slices(int(s), rang_minerai(ore), jour)
    assert len(historique["tranches"]) == int(n)


@then(
    parsers.re(
        r"seules deux tranches comptent des échanges : (?P<q1>\d+) unités à (?P<p1>\d+,\d\d), "
        r"puis (?P<q2>\d+) unités à (?P<p2>\d+,\d\d)"
    )
)
def tranches_echangees(historique: dict[str, Any], q1: str, p1: str, q2: str, p2: str) -> None:
    avec = [
        (t.first, t.high, t.low, t.last, t.traded) for t in historique["tranches"] if t.traded > 0
    ]
    a, b = en_centiemes(p1), en_centiemes(p2)
    assert avec == [(a, a, a, a, int(q1)), (b, b, b, b, int(q2))]


# --- S8 : les PNJ jouent chaque ordre nouveau


@pytest.fixture
def generee() -> dict[str, Any]:
    return {}


@given(
    parsers.re(
        r"une partie générée de (?P<ticks>\d+) ticks sur les réglages de tunables\.toml, "
        r"graine (?P<graine>\d+), jouée par play"
    )
)
def partie_generee_du_marche(
    generee: dict[str, Any], tmp_path: Path, ticks: str, graine: str
) -> None:
    generated_game = importer("fourx.tools.generated_game")
    tunables_loader = importer("fourx.server.tunables_loader")
    segments = importer("fourx.tools.segments")
    dossier = generated_game.play(
        tmp_path / "runs", tunables_loader.load_tunables(), int(graine), int(ticks)
    )
    generee["evenements"] = segments.read_events(dossier)


@then(
    "les événements des PNJ montrent au moins un amarrage, un désamarrage, un ordre de marché "
    "exécuté ou mis en file, une annulation et un transfert"
)
def ordres_des_pnj(generee: dict[str, Any]) -> None:
    actors = importer("fourx.schema.actors")
    vus = {
        type(e.payload).__name__
        for e in generee["evenements"]
        if e.actor_kind == actors.ActorKind.NPC
    }
    for attendus in (
        {"Docked"},
        {"Undocked"},
        {"OrderFilled", "OrderPlaced"},
        {"OrderCancelled"},
        {"Transferred"},
    ):
        assert attendus & vus, (attendus, sorted(vus))
