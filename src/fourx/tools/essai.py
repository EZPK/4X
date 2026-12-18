"""Les situations d'essai (docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 9 bis ;
ADR 0017).

Une situation prépare le vrai jeu pour un essai : sa graine donne le monde, et son pilote joue le
personnage humain, sans horloge, jusqu'à la situation voulue (soute pleine, à quai, argent…). Le
pilote joue comme le joueur : il garde un `ClientModel` et produit ses ordres par les méthodes du
modèle qui produisent ceux du joueur. Quand la situation est atteinte, `prepare` détache le pilote
et rend son modèle, que le client reprend tel quel : la partie continue avec l'horloge.

Chaque pull request de fonctionnalité qui change ce que voit ou fait le joueur ajoute sa situation
à `SITUATIONS`.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from fourx.clients.market import books_for, market_order
from fourx.clients.model import ClientModel
from fourx.policies.geometry import distances
from fourx.schema.actors import Activity
from fourx.schema.market import room_for
from fourx.schema.observation import DepositView, Observation, OwnShipView
from fourx.schema.orders import Side, Source
from fourx.schema.protocol import SubmitOrders, SyncClient, TickUpdate
from fourx.server.game import Game

GRAINE = 1
PRIX_APRES_LE_TICK = 28_900
"""La situation `prix` attend plus d'un jour (28 800 ticks) d'historique."""


class SituationNotReached(Exception):
    """La préparation a atteint son plafond sans atteindre la situation : elle ne vaut plus pour
    les règles actuelles."""


class Pilot(SyncClient, Protocol):
    """Le pilote d'une situation : un client synchrone qui joue le personnage humain."""

    model: ClientModel

    @property
    def reached(self) -> bool:
        """Vrai quand la situation est atteinte, et qu'aucun ordre du pilote n'attend."""
        ...


@dataclass(frozen=True)
class Situation:
    name: str
    seed: int
    pilot: Callable[[int], Pilot]
    """Reçoit l'identifiant du personnage humain."""
    max_ticks: int
    """Plafond de la préparation, premier tick compris : deux fois la durée mesurée."""
    try_text: str


# --- Règles communes des pilotes


def plus_proche(observation: Observation, depart: int, systemes: list[int]) -> int | None:
    """Le système le plus proche de `depart` parmi `systemes`, en sauts puis par identifiant ;
    None si aucun n'est accessible."""
    dist = distances(observation.systems, depart)
    accessibles = sorted((dist[s], s) for s in systemes if s in dist)
    return accessibles[0][1] if accessibles else None


def gisement_vise(model: ClientModel, navire: OwnShipView) -> DepositView | None:
    """Le gisement du système le plus proche, hors des gisements vus vides ; dans ce système, le
    gisement du premier minerai par identifiant."""
    obs = model.observation
    if obs is None:
        return None
    possibles = [d for d in obs.deposits if d.id not in model.seen_empty]
    systeme = plus_proche(obs, navire.system_id, [d.system_id for d in possibles])
    if systeme is None:
        return None
    return min((d for d in possibles if d.system_id == systeme), key=lambda d: (d.ore_id, d.id))


def soute_pleine(model: ClientModel, ore_id: int | None) -> bool:
    """La soute ne peut plus prendre une unité du minerai miné."""
    navire = model.vaisseau()
    obs = model.observation
    if navire is None or obs is None or ore_id is None:
        return False
    return room_for(navire.capacity, navire.cargo, obs.public_tunables.items, ore_id) == 0


def systemes_avec_station(observation: Observation) -> set[int]:
    return {s.system_id for s in observation.stations}


def un_dixieme(quantite: int) -> int:
    """Le dixième, arrondi vers le bas, avec au moins une unité."""
    return max(1, quantite // 10)


# --- Les étapes d'un pilote


class Etape:
    """Une étape du pilote : `faite` dit si elle est finie ; `agir` rend l'ordre suivant, ou None
    s'il faut attendre (trajet, minage)."""

    def faite(self, pilote: Pilote) -> bool:
        raise NotImplementedError

    def agir(self, pilote: Pilote, navire: OwnShipView, obs: Observation) -> SubmitOrders | None:
        raise NotImplementedError


class Miner(Etape):
    """Va au gisement visé et le mine ; s'il s'épuise, passe au suivant."""

    def __init__(self, jusqu_a_la_soute_pleine: bool) -> None:
        self.jusqu_a_la_soute_pleine = jusqu_a_la_soute_pleine

    def faite(self, pilote: Pilote) -> bool:
        navire = pilote.model.vaisseau()
        if navire is None:
            return False
        if not self.jusqu_a_la_soute_pleine:
            return navire.activity is Activity.MINING
        return soute_pleine(pilote.model, pilote.ore_id) and navire.activity is not Activity.MINING

    def agir(self, pilote: Pilote, navire: OwnShipView, obs: Observation) -> SubmitOrders | None:
        if navire.activity is not Activity.IDLE:
            return None
        cible = gisement_vise(pilote.model, navire)
        if cible is None:
            return None
        pilote.ore_id = cible.ore_id
        if navire.system_id != cible.system_id:
            return pilote.model.move(cible.system_id)
        return pilote.model.mine(cible.ore_id)


class AllerSansStation(Etape):
    """Va dans le système sans station le plus proche, et s'y arrête."""

    def faite(self, pilote: Pilote) -> bool:
        navire = pilote.model.vaisseau()
        obs = pilote.model.observation
        return (
            navire is not None
            and obs is not None
            and navire.activity is Activity.IDLE
            and navire.system_id not in systemes_avec_station(obs)
        )

    def agir(self, pilote: Pilote, navire: OwnShipView, obs: Observation) -> SubmitOrders | None:
        if navire.activity is not Activity.IDLE:
            return None
        avec = systemes_avec_station(obs)
        cible = plus_proche(obs, navire.system_id, [s.id for s in obs.systems if s.id not in avec])
        return None if cible is None else pilote.model.move(cible)


class AmarrerAuMeilleurAcheteur(Etape):
    """Choisit la station dont la meilleure offre d'achat du minerai miné est la plus haute (à
    égalité, la plus proche), y va et s'y amarre."""

    def faite(self, pilote: Pilote) -> bool:
        navire = pilote.model.vaisseau()
        return (
            navire is not None
            and pilote.station_id is not None
            and navire.docked_station_id == pilote.station_id
        )

    def agir(self, pilote: Pilote, navire: OwnShipView, obs: Observation) -> SubmitOrders | None:
        if navire.activity is not Activity.IDLE or pilote.ore_id is None:
            return None
        if pilote.station_id is None:
            offres = [b for b in books_for(obs, pilote.ore_id) if b.best_bid is not None]
            if not offres:
                return None
            meilleure = max(b.best_bid for b in offres if b.best_bid is not None)
            pilote.station_id = next(b.station_id for b in offres if b.best_bid == meilleure)
        systeme = next(s.system_id for s in obs.stations if s.id == pilote.station_id)
        if navire.system_id != systeme:
            return pilote.model.move(systeme)
        return pilote.model.dock(pilote.station_id)


class VendreUnDixieme(Etape):
    """Vend tout de suite le dixième de la cargaison du minerai miné, au prix et pour la durée que
    donne `market_order`."""

    def __init__(self) -> None:
        self.envoye = False

    def faite(self, pilote: Pilote) -> bool:
        return self.envoye

    def agir(self, pilote: Pilote, navire: OwnShipView, obs: Observation) -> SubmitOrders | None:
        if pilote.ore_id is None or pilote.station_id is None:
            return None
        quantite = un_dixieme(navire.cargo[pilote.ore_id - 1])
        ordre = market_order(obs, pilote.station_id, pilote.ore_id, quantite, Side.SELL)
        self.envoye = True
        return pilote.model.place(
            Side.SELL,
            pilote.ore_id,
            quantite,
            ordre.limit_price,
            ordre.duration_ticks,
            Source.CARGO,
        )


class ToutVendre(Etape):
    """Vend toute la cargaison, par `sell_all`."""

    def faite(self, pilote: Pilote) -> bool:
        navire = pilote.model.vaisseau()
        return navire is not None and not any(navire.cargo)

    def agir(self, pilote: Pilote, navire: OwnShipView, obs: Observation) -> SubmitOrders | None:
        return pilote.model.sell_all()


class Attendre(Etape):
    """Attend sans rien faire jusqu'au tick donné, exclu."""

    def __init__(self, apres_le_tick: int) -> None:
        self.apres_le_tick = apres_le_tick

    def faite(self, pilote: Pilote) -> bool:
        obs = pilote.model.observation
        return obs is not None and obs.tick > self.apres_le_tick

    def agir(self, pilote: Pilote, navire: OwnShipView, obs: Observation) -> SubmitOrders | None:
        return None


Predicat = Callable[["Pilote", OwnShipView, Observation], bool]


class Pilote:
    """Un pilote fait de ses étapes, jouées dans l'ordre, et du prédicat de sa situation."""

    def __init__(self, actor_id: int, etapes: list[Etape], predicat: Predicat) -> None:
        self.model = ClientModel(actor_id)
        self.etapes = etapes
        self.predicat = predicat
        self.rang = 0
        """Le rang de l'étape en cours."""
        self.ore_id: int | None = None
        """Le minerai miné."""
        self.station_id: int | None = None
        """La station choisie pour vendre."""

    def _avancer(self) -> None:
        """Passe les étapes finies : une étape finie le reste, même si le vaisseau repart."""
        while self.rang < len(self.etapes) and self.etapes[self.rang].faite(self):
            self.rang += 1

    @property
    def reached(self) -> bool:
        navire = self.model.vaisseau()
        obs = self.model.observation
        if navire is None or obs is None or self.model.pending:
            return False
        return self.rang == len(self.etapes) and self.predicat(self, navire, obs)

    def on_update(self, update: TickUpdate) -> SubmitOrders | None:
        reponse = self.model.on_update(update)
        if reponse is not None:
            return reponse
        if self.model.pending:
            return None
        self._avancer()
        navire = self.model.vaisseau()
        obs = self.model.observation
        if self.reached or navire is None or obs is None or self.rang == len(self.etapes):
            return None
        return self.etapes[self.rang].agir(self, navire, obs)


# --- Les prédicats des situations


def a_un_vaisseau(pilote: Pilote, navire: OwnShipView, obs: Observation) -> bool:
    return True


def en_minage(pilote: Pilote, navire: OwnShipView, obs: Observation) -> bool:
    return navire.activity is Activity.MINING


def arrete_sans_station(pilote: Pilote, navire: OwnShipView, obs: Observation) -> bool:
    return (
        soute_pleine(pilote.model, pilote.ore_id)
        and navire.activity is Activity.IDLE
        and navire.system_id not in systemes_avec_station(obs)
    )


def a_quai_soute_pleine(pilote: Pilote, navire: OwnShipView, obs: Observation) -> bool:
    return (
        soute_pleine(pilote.model, pilote.ore_id)
        and navire.docked_station_id is not None
        and navire.docked_station_id == pilote.station_id
    )


def a_quai_paye_cargaison(pilote: Pilote, navire: OwnShipView, obs: Observation) -> bool:
    return navire.docked_station_id is not None and obs.wallet_balance > 0 and any(navire.cargo)


def a_quai_paye_vide(pilote: Pilote, navire: OwnShipView, obs: Observation) -> bool:
    return navire.docked_station_id is not None and obs.wallet_balance > 0 and not any(navire.cargo)


def a_quai_apres_un_jour(pilote: Pilote, navire: OwnShipView, obs: Observation) -> bool:
    return a_quai_paye_vide(pilote, navire, obs) and obs.tick > PRIX_APRES_LE_TICK


# --- Les pilotes


def _jusqu_au_systeme_sans_station() -> list[Etape]:
    return [Miner(jusqu_a_la_soute_pleine=True), AllerSansStation()]


def _jusqu_a_quai() -> list[Etape]:
    return [*_jusqu_au_systeme_sans_station(), AmarrerAuMeilleurAcheteur()]


def pilote_depart(actor_id: int) -> Pilot:
    return Pilote(actor_id, [], a_un_vaisseau)


def pilote_minage(actor_id: int) -> Pilot:
    return Pilote(actor_id, [Miner(jusqu_a_la_soute_pleine=False)], en_minage)


def pilote_soute_pleine(actor_id: int) -> Pilot:
    return Pilote(actor_id, _jusqu_au_systeme_sans_station(), arrete_sans_station)


def pilote_vente(actor_id: int) -> Pilot:
    return Pilote(actor_id, _jusqu_a_quai(), a_quai_soute_pleine)


def pilote_ordre_en_file(actor_id: int) -> Pilot:
    return Pilote(actor_id, [*_jusqu_a_quai(), VendreUnDixieme()], a_quai_paye_cargaison)


def pilote_achat_revente(actor_id: int) -> Pilot:
    return Pilote(actor_id, [*_jusqu_a_quai(), ToutVendre()], a_quai_paye_vide)


def pilote_prix(actor_id: int) -> Pilot:
    etapes = [*_jusqu_a_quai(), ToutVendre(), Attendre(PRIX_APRES_LE_TICK)]
    return Pilote(actor_id, etapes, a_quai_apres_un_jour)


# --- Le registre et la préparation

SITUATIONS: dict[str, Situation] = {
    situation.name: situation
    for situation in (
        Situation(
            name="depart",
            seed=GRAINE,
            pilot=pilote_depart,
            max_ticks=2,  # préparation mesurée : 1 tick
            try_text="Trouve une station sur la carte et entre à quai.",
        ),
        Situation(
            name="minage",
            seed=GRAINE,
            pilot=pilote_minage,
            max_ticks=804,  # préparation mesurée : 402 ticks
            try_text="Mine jusqu'à ce que la soute soit pleine.",
        ),
        Situation(
            name="soute-pleine",
            seed=GRAINE,
            pilot=pilote_soute_pleine,
            max_ticks=4_802,  # préparation mesurée : 2 401 ticks
            try_text="Ta soute est pleine : trouve, sans bouger, la station qui paie le mieux.",
        ),
        Situation(
            name="vente",
            seed=GRAINE,
            pilot=pilote_vente,
            max_ticks=5_604,  # préparation mesurée : 2 802 ticks
            try_text="Vends toute ta cargaison ici.",
        ),
        Situation(
            name="ordre-en-file",
            seed=GRAINE,
            pilot=pilote_ordre_en_file,
            max_ticks=5_606,  # préparation mesurée : 2 803 ticks
            try_text=(
                "Place une vente plus chère que le meilleur acheteur, retrouve-la dans le "
                "carnet, puis annule-la."
            ),
        ),
        Situation(
            name="achat-revente",
            seed=GRAINE,
            pilot=pilote_achat_revente,
            max_ticks=5_606,  # préparation mesurée : 2 803 ticks
            try_text=(
                "Achète un objet bon marché ici, charge-le dans la soute et revends-le plus "
                "cher ailleurs."
            ),
        ),
        Situation(
            name="prix",
            seed=GRAINE,
            pilot=pilote_prix,
            max_ticks=57_802,  # préparation mesurée : 28 901 ticks
            try_text="Ouvre l'évolution des prix (g) et dis si c'est le bon moment pour vendre.",
        ),
    )
}
"""Les situations d'essai, par nom."""


def prepare(game: Game, human_id: int, situation: Situation) -> ClientModel:
    """Joue la préparation de la situation, tick par tick, sans horloge, au plus `max_ticks`
    ticks ; détache le pilote et rend son modèle. Lève `SituationNotReached` si le plafond est
    atteint avant la situation."""
    pilote = situation.pilot(human_id)
    game.attach(human_id, pilote)
    try:
        for _ in range(situation.max_ticks):
            game.advance(1)
            if pilote.reached:
                return pilote.model
    finally:
        game.detach(human_id)
    raise SituationNotReached(
        f"la situation d'essai « {situation.name} » n'est pas atteinte en "
        f"{situation.max_ticks} ticks : elle ne vaut plus pour les règles actuelles"
    )


def listing() -> str:
    """Les noms des situations, chacun avec ce qu'il faut y essayer."""
    largeur = max(len(nom) for nom in SITUATIONS)
    return "\n".join(
        f"{nom.ljust(largeur)}  {situation.try_text}" for nom, situation in SITUATIONS.items()
    )
