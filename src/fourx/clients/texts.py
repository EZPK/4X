"""Textes du client : refus en français, durées et aide.

Document : docs/designs/niveau-2-m1-noyau.md, Technical Plan, point 7 bis (refus en français,
durées affichées) et point 7 ter (aide) ; plan détaillé, point 23 quinquies (table des refus).
Fonctions pures : elles ne lisent que le résultat d'ordre, la commande refusée, que le modèle
client garde sous le numéro de l'ordre, et l'observation. Le texte de `OrderResult`, construit
par `step`, n'est pas repris.
"""

from fourx.clients.market import price_range
from fourx.clients.units import ICONES, amount, duration
from fourx.clients.units import duration_text as duration_text
from fourx.policies.geometry import distances
from fourx.schema.market import posted_price
from fourx.schema.observation import Observation, OwnShipView, StationView
from fourx.schema.orders import (
    Command,
    CreateCharacter,
    Direction,
    Mine,
    Move,
    PlaceOrder,
    Side,
    Transfer,
)
from fourx.schema.results import OrderResult, RefusalCode

TEXTES_FIXES = {
    RefusalCode.UNKNOWN_SHIP: "vaisseau inconnu",
    RefusalCode.NOT_OWNER: "ce vaisseau n'est pas le vôtre",
    RefusalCode.UNKNOWN_SYSTEM: "système inconnu",
    RefusalCode.QUANTITY_NOT_POSITIVE: "quantité nulle ou négative",
    RefusalCode.UNKNOWN_ITEM: "cet objet n'existe pas",
    RefusalCode.INSUFFICIENT_FUNDS: "pas assez d'argent",
    RefusalCode.NO_ACTION_LEFT: "plus d'action disponible ce tick",
    RefusalCode.SUPERSEDED: "remplacé par un autre ordre du même tick",
    RefusalCode.INVALID_FORMAT: "ordre mal formé",
    RefusalCode.DUPLICATE_NUMBER: "numéro d'ordre déjà utilisé",
    RefusalCode.QUOTA_EXCEEDED: "trop d'ordres ce tick",
    RefusalCode.ACTOR_MISMATCH: "ordre au nom d'un autre personnage",
    RefusalCode.FORBIDDEN_CATEGORY: "catégorie d'ordre interdite",
    RefusalCode.SHIP_DOCKED: "vaisseau à quai : désamarrez d'abord",
    RefusalCode.UNKNOWN_STATION: "pas de cette station dans ce système",
    RefusalCode.UNKNOWN_ORDER: "cet ordre n'est plus en file",
    RefusalCode.NOT_ORDER_OWNER: "cet ordre n'est pas le vôtre",
    RefusalCode.TOO_MANY_ORDERS: "trop d'ordres en file",
    RefusalCode.UNKNOWN_DURATION: "durée d'ordre inconnue",
    RefusalCode.PRICE_NOT_POSITIVE: "prix nul ou négatif",
    RefusalCode.QUANTITY_EXCEEDS_HANGAR: "quantité supérieure au contenu du hangar",
}


def systeme(ident: int) -> str:
    return f"system_{ident}"


def minerai(ore_id: int) -> str:
    return "ore_" + chr(ord("a") + ore_id - 1)


def objet(observation: Observation, item_id: int) -> str:
    """Le nom d'un objet : sa clé dans la liste des objets."""
    objets = observation.public_tunables.items
    return objets[item_id - 1].key if 1 <= item_id <= len(objets) else "objet inconnu"


def prix(centiemes: int) -> str:
    """« 15 » ou « 13,40 »."""
    return f"{centiemes // 100}" + (f",{centiemes % 100:02d}" if centiemes % 100 else "")


def fourchette(observation: Observation, item_id: int) -> str:
    """Les prix d'un objet selon la station : « 10 à 16 »."""
    bas, haut = price_range(observation, item_id)
    return prix(bas) if bas == haut else f"{prix(bas)} à {prix(haut)}"


def nombre(n: int) -> str:
    """« 48 200 »."""
    return f"{n:,}".replace(",", " ")


def prix_affiches(observation: Observation, vue: StationView) -> tuple[str, ...]:
    """Les prix affichés de la station, un par objet : « 15 » ou « 13,40 »."""
    publics = observation.public_tunables
    centiemes = [
        posted_price(o.base_prices[vue.id - 1], stock, publics.price_rules)
        for o, stock in zip(publics.items, vue.stocks, strict=True)
    ]
    return tuple(prix(c) for c in centiemes)


def station(ident: int) -> str:
    """Libellé court d'une station : S1 pour station_1."""
    return f"S{ident}"


def nom_de_station(ident: int) -> str:
    return f"station_{ident}"


def sauts(n: int) -> str:
    return "1 saut" if n == 1 else f"{n} sauts"


def ticks_de_trajet(navire: OwnShipView, jump_ticks: int) -> int:
    """Ticks restants d'un trajet : le saut en cours, puis un saut complet par système restant."""
    return navire.ticks_to_next_jump + (len(navire.route) - 1) * jump_ticks


def _navire(observation: Observation, command: Command) -> OwnShipView | None:
    if isinstance(command, CreateCharacter):
        return None
    return next((v for v in observation.own_ships if v.id == command.ship_id), None)


def _plus_proche(dist: dict[int, int], lieux: list[tuple[int, int]]) -> tuple[int, int] | None:
    """Parmi des lieux (identifiant, système), le plus proche en sauts, puis le plus petit
    identifiant ; None si aucun n'est accessible."""
    accessibles = [(dist[s], ident, s) for ident, s in lieux if s in dist]
    if not accessibles:
        return None
    _, ident, s = min(accessibles)
    return ident, s


def _sans_gisement(observation: Observation, ore_id: int, dist: dict[int, int]) -> str:
    debut = f"pas de gisement de {minerai(ore_id)} ici"
    lieux = [(d.system_id, d.system_id) for d in observation.deposits if d.ore_id == ore_id]
    trouve = _plus_proche(dist, lieux)
    if trouve is None:
        return debut
    return f"{debut} ; le plus proche est dans {systeme(trouve[1])} ({sauts(dist[trouve[1]])})"


def _gisement_vide(observation: Observation, ore_id: int, ici: int, dist: dict[int, int]) -> str:
    lieux = [
        (d.system_id, d.system_id)
        for d in observation.deposits
        if d.ore_id == ore_id and d.system_id != ici and (d.stock is None or d.stock > 0)
    ]
    trouve = _plus_proche(dist, lieux)
    if trouve is None:
        return f"gisement vide ; tous les gisements de {minerai(ore_id)} connus sont vides"
    return (
        f"gisement vide ; le plus proche gisement de {minerai(ore_id)} qui n'est pas connu "
        f"comme vide est dans {systeme(trouve[1])} ({sauts(dist[trouve[1]])})"
    )


def _station_la_plus_proche(observation: Observation, dist: dict[int, int]) -> tuple[int, int]:
    trouve = _plus_proche(dist, [(s.id, s.system_id) for s in observation.stations])
    if trouve is None:
        raise ValueError("aucune station accessible depuis le vaisseau")
    return trouve


def refusal_text(result: OrderResult, command: Command, observation: Observation) -> str:
    """Le refus en français ; pour un refus lié à un lieu, où aller (Technical Plan, 7 bis)."""
    code = result.refusal
    if code is None:
        raise ValueError("refusal_text attend un ordre refusé")
    if code in TEXTES_FIXES:
        return TEXTES_FIXES[code]
    if isinstance(command, CreateCharacter):
        raise ValueError(f"refus {code.name} inattendu pour une création de personnage")
    navire = _navire(observation, command)
    if navire is None:
        raise ValueError(f"vaisseau {command.ship_id} absent de l'observation")
    dist = distances(observation.systems, navire.system_id)
    if code is RefusalCode.SHIP_EN_ROUTE:
        ticks = ticks_de_trajet(navire, observation.public_tunables.jump_ticks)
        return f"vaisseau en route : arrivée dans {ticks} ticks"
    if code is RefusalCode.ALREADY_THERE and isinstance(command, Move):
        return f"déjà dans {systeme(command.target_system_id)}"
    if code is RefusalCode.NO_DEPOSIT_FOR_ORE and isinstance(command, Mine):
        return _sans_gisement(observation, command.ore_id, dist)
    if code is RefusalCode.DEPOSIT_EMPTY and isinstance(command, Mine):
        return _gisement_vide(observation, command.ore_id, navire.system_id, dist)
    if code is RefusalCode.CARGO_FULL and not isinstance(command, Mine):
        return "pas assez de place en soute"
    if code is RefusalCode.CARGO_FULL:
        ident, lieu = _station_la_plus_proche(observation, dist)
        return (
            "cargaison pleine : allez vendre ; la station la plus proche est "
            f"{station(ident)} ({sauts(dist[lieu])})"
        )
    if code is RefusalCode.NOT_AT_STATION and any(
        s.system_id == navire.system_id for s in observation.stations
    ):
        return "vaisseau pas à quai : amarrez-vous d'abord"
    if code is RefusalCode.NOT_AT_STATION:
        ident, lieu = _station_la_plus_proche(observation, dist)
        return (
            f"pas de station ici ; la plus proche est {station(ident)}, "
            f"dans {systeme(lieu)} ({sauts(dist[lieu])})"
        )
    if (
        code is RefusalCode.QUANTITY_EXCEEDS_CARGO
        and (
            (isinstance(command, PlaceOrder) and command.side is Side.SELL)
            or (isinstance(command, Transfer) and command.direction is Direction.UNLOAD)
        )
        and 1 <= command.item_id <= len(navire.cargo)
    ):
        a_bord = navire.cargo[command.item_id - 1]
        return f"quantité supérieure à la cargaison ({a_bord} à bord)"
    raise ValueError(f"refus {code.name} inattendu pour la commande {type(command).__name__}")


INCONNUE = "(connue au premier tick)"


def help_pages(observation: Observation | None, dev: bool) -> tuple[str, ...]:
    """Les lignes de l'aide « Comment jouer » (Technical Plan, point 7 ter). Une durée qui dépend
    d'une observation absente, ou d'un vaisseau du joueur absent, est remplacée par « (connue au
    premier tick) »."""
    minage = saut = INCONNUE
    if observation is not None:
        reglages = observation.public_tunables
        saut = duration(reglages.jump_ticks).plain
        if observation.own_ships:
            capacite = observation.own_ships[0].capacity
            minage = duration(-(-capacite // reglages.mining_rate)).plain
    lignes = [
        "COMMENT JOUER",
        "Tu pilotes un vaisseau minier. Tu gagnes ta vie en trois étapes, qui prennent du temps :",
        f"1. Miner (m) : remplir une soute vide prend {minage}, dans un système qui a un gisement.",
        "2. Transporter (d, ou un clic sur la carte) : un saut entre deux systèmes voisins dure "
        f"{saut}.",
        "3. Vendre : dans le système d'une station, Entrée te met à quai ; l'onglet 3, la "
        "station, ouvre son marché. Un ordre au prix du carnet s'exécute tout de suite, moins une "
        "taxe ; à un autre prix, il attend en file, et paie des frais.",
        "Ce que tu achètes arrive dans ton hangar de la station ; le service Hangar et soute le "
        "charge dans ta soute.",
        "Ce que tu vois : toute la carte et le marché de chaque station. Les autres vaisseaux et "
        "le stock d'un gisement, seulement dans ton système et les systèmes voisins ; ailleurs, "
        "« ? ».",
        "Le temps : un tick dure environ 3 secondes à la vitesse normale, et le monde avance même "
        "si tu ne fais rien. Une alerte te prévient à l'arrivée et à la fin du minage.",
        "Premier objectif : vendre une première cargaison. La barre du haut dit où tu en es ; "
        "la barre du bas, ce que tu peux faire.",
        "Les icônes : " + " · ".join(amount(nom, nom).plain for nom in ICONES),
        "Les touches :",
        "Partout : Tab cadre suivant (ou un clic) ; le cadre actif a un bord épais · ↑ ↓ choisir · "
        "← → régler",
        "1, 2, 3 : la carte, le marché vu de loin, la station où tu es à quai",
        "Sur la carte : d déplacer (Entrée envoie, Échap annule) · m miner · Entrée entrer à quai "
        "· z / x zoom · c recentrer · flèches : déplacer la vue, ou choisir une station",
        "Au marché de loin : ↑ ↓ objet ou station · / chercher un objet · d aller à la station "
        "choisie · g évolution des prix",
        "À la station : s service suivant (le marché, le hangar et la soute)",
        "Au marché de la station : Entrée sur un objet prépare l'ordre · ↑ ↓ sens, quantité, prix, "
        "durée · ← → régler (plus vite avec Majuscule) · Fin tout vendre · Entrée placer l'ordre · "
        "Suppr annuler l'ordre choisi · l charger ce qu'un achat vient de livrer",
        "Au hangar : le cadre Ton hangar charge, le cadre Ta soute décharge · ← → quantité · Fin "
        "tout · Entrée transférer",
        "g, au marché : l'évolution des prix (↑ ↓ station · ← → période · o outils)",
        "h ou ? : ouvrir cette aide",
        "Entrée ou e : confirmer, ou acquitter une alerte · Échap : annuler",
        "q : quitter le jeu · à quai, le cadre Station propose de quitter le quai",
    ]
    if dev:
        lignes.append(
            "Mode développement : p pause, + / − accélérer / ralentir, Espace avancer jusqu'à la "
            "prochaine alerte"
        )
    lignes.append("Entrée, Échap ou h : fermer")
    return tuple(lignes)
