"""Définitions d'étapes du marché des stations (J1).

Document : docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces » et point 3.

Chemin protégé. Les étapes sont écrites avant le code : elles n'importent le code de `fourx`
qu'à l'intérieur des fonctions. S1 à S4 appliquent `step` directement, avec `Partie`
(`steps_noyau.py`), qui vérifie la conservation des biens à chaque tick ; S5 à S7 passent par le
serveur en mémoire et le modèle client (`steps_partie.py`, `steps_ecrans.py`).

Conventions que ces étapes figent :
- le prix affiché se calcule avec `posted_price`, à partir de la seule observation ;
- `market.search` rend les identifiants des objets dans l'ordre de la liste des objets ;
- `PriceHistory()` se construit sans argument, et reçoit une observation par tick ;
- l'historique d'un jour a au plus 288 tranches, et garde les plus récentes.
"""

import re
from typing import Any

import msgspec
import pytest
from pytest_bdd import given, parsers, then, when

from tests.scenarios.steps import compat_j1
from tests.scenarios.steps.steps_noyau import REGLAGES_M1, Partie, numero
from tests.scenarios.steps.steps_partie import Serveur, importer, rang_minerai

OBJET = r"(?P<objet>(?:ore|item)_[a-z])"


def rang_objet(libelle: str) -> int:
    """ore_a → 1, ore_b → 2, item_c → 3 (lettre de rang de l'identifiant)."""
    return ord(libelle[-1]) - ord("a") + 1


def en_centiemes(prix: str) -> int:
    """« 13,40 » → 1340."""
    trouve = re.fullmatch(r"(\d+),(\d\d)", prix)
    assert trouve is not None, prix
    return int(trouve.group(1) + trouve.group(2))


def prix_affiche(observation: Any, station_id: int, item_id: int) -> int:
    market = importer("fourx.schema.market")
    publics = observation.public_tunables
    station = next(s for s in observation.stations if s.id == station_id)
    base = compat_j1.prix_de_base(observation, station, item_id)
    return int(market.posted_price(base, station.stocks[item_id - 1], publics.price_rules))


# --- S1 à S4 : les règles


@given(
    parsers.re(r"un marché de test, avec une station dans (?P<systeme>system_\d+)"),
)
def marche_de_test(partie: Partie, systeme: str) -> None:
    partie.reglages = {
        **REGLAGES_M1,
        "price_high_bp": 15_000,
        "price_low_bp": 5_000,
        "full_stock": 500,
        "consumption_bp": 0,
    }
    partie.systemes = [1, 2, 3]
    partie.station = numero(systeme)
    partie.gisements = {1: [1, 2, None], 2: [2, 3, None]}


@given(parsers.re(r"la station consomme (?P<part>\d+) % de ses stocks tous les (?P<n>\d+) ticks"))
def consommation(partie: Partie, part: str, n: str) -> None:
    partie.reglages["consumption_bp"] = int(part) * 100
    partie.reglages["consumption_ticks"] = int(n)


@given(parsers.re(r"une seconde station dans (?P<systeme>system_\d+)"))
def seconde_station(partie: Partie, systeme: str) -> None:
    partie.autres_stations = [numero(systeme)]


@given(
    parsers.re(
        r"un objet de plus dans les réglages : (?P<cle>item_c), de volume (?P<volume>\d+), "
        r"au prix de base (?P<p1>\d+) dans la station 1 et (?P<p2>\d+) dans la station 2"
    )
)
def objet_de_plus(partie: Partie, cle: str, volume: str, p1: str, p2: str) -> None:
    # Les réglages demandent un prix par station possible : la troisième reprend celui de la 2.
    partie.reglages["objets_en_plus"] = [(cle, int(volume), (int(p1), int(p2), int(p2)))]


@given(parsers.re(r"la station 1 a au départ (?P<q>\d+) unités de " + OBJET + " en stock"))
def stock_de_depart(partie: Partie, q: str, objet: str) -> None:
    partie.stocks[rang_objet(objet)] = int(q)


@when(
    parsers.re(
        r"(?P<acteur>actor_\d+) ordonne à (?P<vaisseau>ship_\d+) d'acheter (?P<q>\d+) unités de "
        + OBJET
        + r"(?:, avec le numéro (?P<num>\d+))?"
    )
)
def ordre_acheter(
    partie: Partie, acteur: str, vaisseau: str, q: str, objet: str, num: str | None
) -> None:
    orders = importer("fourx.schema.orders")
    commande = orders.Buy(ship_id=numero(vaisseau), item_id=rang_objet(objet), quantity=int(q))
    partie.ordonner(numero(acteur), commande, None if num is None else int(num))


@when(
    parsers.re(
        r"(?P<acteur>actor_\d+) ordonne à (?P<vaisseau>ship_\d+) de vendre (?P<q>\d+) unités de "
        r"(?P<objet>item_[a-z])"
    )
)
def ordre_vendre_objet(partie: Partie, acteur: str, vaisseau: str, q: str, objet: str) -> None:
    commande = compat_j1.ordre_de_vente(numero(vaisseau), rang_objet(objet), int(q))
    partie.ordonner(numero(acteur), commande, None)


@then(parsers.re(r"la station (?P<s>\d+) a (?P<q>\d+) unités de " + OBJET + " en stock"))
def stock_de_station(partie: Partie, s: str, q: str, objet: str) -> None:
    station = next(x for x in partie.etat.stations if x.id == int(s))
    assert station.stocks[rang_objet(objet) - 1] == int(q)


@then(
    parsers.re(
        r"le prix affiché de " + OBJET + r" dans la station (?P<s>\d+) est (?P<prix>\d+,\d\d)"
    )
)
def prix_affiche_vaut(partie: Partie, objet: str, s: str, prix: str) -> None:
    partie.construire()
    observe = importer("fourx.core.observe").observe
    observation = observe(partie.etat, min(partie.acteurs), partie.tunables)
    assert prix_affiche(observation, int(s), rang_objet(objet)) == en_centiemes(prix)


@then(
    parsers.re(
        r"le registre contient une écriture d'achat de (?P<montant>\d+) "
        r"depuis le portefeuille de (?P<acteur>actor_\d+)"
    )
)
def ecriture_achat(partie: Partie, montant: str, acteur: str) -> None:
    motif = importer("fourx.schema.ledger").Reason.ITEM_PURCHASE
    portefeuille = partie.portefeuille(numero(acteur)).id
    assert any(
        e.reason == motif
        and e.amount == int(montant)
        and e.debit_account_id == portefeuille
        and e.credit_account_id == 2
        for e in partie.ecritures()
    )


# --- S5 : la recherche


def observation_du_marche(serveur: Serveur) -> Any:
    """L'observation du propriétaire, où chaque station a un stock différent et non nul, et où
    item_c s'ajoute à la liste des objets."""
    observation = serveur.derniere("propriétaire")
    publics = observation.public_tunables
    item_c = importer("fourx.schema.market").Item(key="item_c", volume=3, base_prices=(20, 30, 40))
    stations = tuple(
        msgspec.structs.replace(
            s, stocks=tuple(1000 * s.id + 100 * rang for rang in range(len(s.stocks) + 1))
        )
        for s in observation.stations
    )
    navires = tuple(msgspec.structs.replace(v, cargo=(*v.cargo, 0)) for v in observation.own_ships)
    return msgspec.structs.replace(
        observation,
        stations=stations,
        own_ships=navires,
        public_tunables=msgspec.structs.replace(publics, items=(*publics.items, item_c)),
    )


@then(parsers.re(r"la recherche « (?P<texte>[^»]*?) ?» (?:trouve (?P<liste>.+)|ne trouve rien)"))
def recherche(serveur: Serveur, texte: str, liste: str | None) -> None:
    market = importer("fourx.clients.market")
    attendus = [] if liste is None else [rang_objet(nom) for nom in liste.split(", ")]
    assert list(market.search(observation_du_marche(serveur), texte)) == attendus


@then(
    parsers.re(
        r"le marché de (?P<ore>ore_[a-z]) montre chaque station une fois, de la plus proche à la "
        r"plus lointaine, avec son prix, son stock et la durée du trajet"
    )
)
def lignes_du_marche(serveur: Serveur, ore: str) -> None:
    market = importer("fourx.clients.market")
    observation = observation_du_marche(serveur)
    item_id = rang_minerai(ore)
    dist = serveur.dist("propriétaire")
    saut = observation.public_tunables.jump_ticks
    attendues = [
        (
            s.id,
            prix_affiche(observation, s.id, item_id),
            s.stocks[item_id - 1],
            dist[s.system_id],
            dist[s.system_id] * saut,
        )
        for s in sorted(observation.stations, key=lambda s: (dist[s.system_id], s.id))
    ]
    assert len(attendues) >= 2, "une seule station : le scénario ne vérifie aucun ordre"
    lignes = [
        (o.station_id, o.price, o.stock, o.jumps, o.ticks)
        for o in market.offers(observation, item_id)
    ]
    assert lignes == attendues


# --- S6 : vendre un objet et garder l'autre


@pytest.fixture
def soute_avant() -> dict[str, tuple[int, ...]]:
    return {}


@when(
    parsers.re(
        r"le propriétaire vend tout son (?P<ore>ore_[a-z]) depuis le marché, et garde le reste"
    )
)
def vendre_un_seul(serveur: Serveur, soute_avant: dict[str, tuple[int, ...]], ore: str) -> None:
    navire = serveur.vaisseau("propriétaire")
    soute_avant["propriétaire"] = tuple(navire.cargo)
    item_id = rang_minerai(ore)
    vente = compat_j1.ordre_de_vente(navire.id, item_id, navire.cargo[item_id - 1])
    message = serveur.modeles["propriétaire"].trade((vente,))
    assert message is not None, "aucune vente envoyée"
    serveur.connexions["propriétaire"].submit(message)


@then(
    parsers.re(
        r"la soute du propriétaire ne contient plus de (?P<vendu>ore_[a-z]), et contient autant "
        r"de (?P<garde>ore_[a-z]) qu'avant la vente"
    )
)
def soute_apres(
    serveur: Serveur, soute_avant: dict[str, tuple[int, ...]], vendu: str, garde: str
) -> None:
    avant = soute_avant["propriétaire"]
    apres = serveur.vaisseau("propriétaire").cargo
    v, g = rang_minerai(vendu) - 1, rang_minerai(garde) - 1
    assert avant[v] > 0 and avant[g] > 0, avant
    assert (apres[v], apres[g]) == (0, avant[g])


# --- S7 : l'historique des prix


@pytest.fixture
def historique() -> dict[str, Any]:
    return {}


@when(
    parsers.re(
        r"l'historique des prix reçoit (?P<n>\d+) ticks d'observations, où la station 1 reçoit "
        r"(?P<q>\d+) unités de (?P<ore>ore_[a-z]) au tick (?P<t>\d+)"
    )
)
def remplir_historique(
    serveur: Serveur, historique: dict[str, Any], n: str, q: str, ore: str, t: str
) -> None:
    """Les observations sont celles du serveur, dont on change le tick et le stock de la
    station 1 ; elles ne portent aucun événement."""
    item_id = rang_minerai(ore)
    modele = msgspec.structs.replace(serveur.derniere("propriétaire"), events=())

    def avec_stock(stock: int) -> Any:
        stations = tuple(
            msgspec.structs.replace(
                s, stocks=tuple(stock if i == item_id else 0 for i, _ in enumerate(s.stocks, 1))
            )
            if s.id == 1
            else s
            for s in modele.stations
        )
        return msgspec.structs.replace(modele, stations=stations)

    avant, apres = avec_stock(0), avec_stock(int(q))
    suivi = importer("fourx.clients.price_history").PriceHistory()
    for tick in range(1, int(n) + 1):
        observation = avant if tick < int(t) else apres
        suivi.record(msgspec.structs.replace(observation, tick=tick))
    historique["suivi"] = suivi
    historique["prix"] = [prix_affiche(o, 1, item_id) for o in (avant, apres)]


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
    "il commence au prix d'avant la livraison, finit au prix d'après, "
    "et ne sort pas de ces deux prix"
)
def prix_de_l_historique(historique: dict[str, Any]) -> None:
    tranches = historique["tranches"]
    avant, apres = historique["prix"]
    assert avant > apres, "la livraison ne change pas le prix : le scénario ne vérifie rien"
    assert (tranches[0].first, tranches[-1].last) == (avant, apres)
    assert (max(t.high for t in tranches), min(t.low for t in tranches)) == (avant, apres)


@then(parsers.re(r"il compte (?P<q>\d+) unités livrées"))
def livraisons_de_l_historique(historique: dict[str, Any], q: str) -> None:
    assert sum(t.delivered for t in historique["tranches"]) == int(q)
