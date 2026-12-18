"""Tests du marché sans l'écran (docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces »
et points 7 et 8 septies). Le prix vaut 150 % du prix de base sans stock, 100 % à 8000 et 50 % à
16000.

Les carnets de `marche()` (échelles des stations, 5 niveaux de 1000 unités), en centièmes :
station_1, ore_a : achats 1468, 1406, 1343, 1281, 1218 ; aucune vente (stock nul).
station_1, ore_b : achats 1453, 1359, … ; ventes 1547, 1641, 1735, 1829, 1922.
station_2, ore_a : achats 1000 (×5) ; ventes 1063, 1188, …
station_2, ore_b : achats 2203, 2109, … ; aucune vente.
"""

import dataclasses

import msgspec
import pytest

from fourx.clients.market import (
    CENT,
    PAS_DE_PRIX,
    Draft,
    NouvelOrdre,
    StationBook,
    Transfert,
    books_for,
    draft_order,
    funds_short,
    hangar_here,
    market_order,
    price_range,
    search,
    station_here,
)
from fourx.schema.actors import Activity, ActorKind
from fourx.schema.events import Event, Payload, Trade
from fourx.schema.market import Holder, Item, PriceRules
from fourx.schema.observation import BookView, HangarView, LevelView, Observation
from fourx.schema.orders import Direction, PlaceOrder, Side, Source
from fourx.schema.visibility import Visibility
from tests.aide_observation import ACTEUR, avec_stations, carnets, navire, observation

REGLES = PriceRules(high_bp=15_000, low_bp=5_000, full_stock=16_000)
FRAIS_BP = 200


def marche(
    stocks: tuple[tuple[int, int], ...] = ((0, 8000), (16_000, 0)),
    cargo: tuple[int, int] = (0, 0),
    systeme: int = 1,
    solde: int = 0,
    capacite: int = 1000,
    amarre: int | None = None,
    hangar: tuple[int, int] | None = None,
) -> Observation:
    """Deux stations, dans system_1 (prix de base 10 et 15) et system_3 (20 et 15) ; des frais
    de 2 % ; `hangar` : le hangar du joueur à station_1."""
    obs = observation(
        (navire(system=systeme, cargo=cargo, capacity=capacite, docked=amarre),), solde=solde
    )
    obs = avec_stations(obs, (1, (10, 15)), (3, (20, 15)))
    stations = tuple(
        msgspec.structs.replace(s, stocks=stock)
        for s, stock in zip(obs.stations, stocks, strict=True)
    )
    publics = msgspec.structs.replace(
        obs.public_tunables, price_rules=REGLES, order_fee_bp=FRAIS_BP
    )
    hangars = () if hangar is None else (HangarView(station_id=1, quantities=hangar),)
    return msgspec.structs.replace(
        obs,
        stations=stations,
        public_tunables=publics,
        books=carnets(stations, publics),
        hangars=hangars,
    )


def echange(station_id: int, item_id: int, prix: int) -> Event:
    charge: Payload = Trade(
        station_id=station_id,
        item_id=item_id,
        quantity=10,
        price=prix,
        buyer_kind=Holder.HUMAN,
        seller_kind=Holder.STATION,
    )
    return Event(
        tick=7,
        seq=0,
        event_schema_version=0,
        rules_version="r",
        actor_id=ACTEUR,
        actor_kind=ActorKind.HUMAN,
        policy_id=None,
        policy_version=None,
        causation_id=None,
        visibility=Visibility.PUBLIC,
        payload=charge,
    )


def test_recherche() -> None:
    obs = marche()
    assert search(obs, " ORE_B ") == (2,)
    assert search(obs, "") == (1, 2)
    assert search(obs, "zzz") == ()


# --- Les carnets de chaque station (S6)


def test_les_stations_de_la_plus_proche_a_la_plus_lointaine() -> None:
    obs = marche(systeme=2)  # à égale distance : le plus petit identifiant d'abord
    assert books_for(obs, 1) == (
        StationBook(1, 1468, 1000, None, None, None, 5),
        StationBook(2, 1000, 1000, 1063, 1000, None, 5),
    )
    assert books_for(marche(systeme=3), 2) == (
        StationBook(2, 2203, 1000, None, None, None, 0),
        StationBook(1, 1453, 1000, 1547, 1000, None, 10),
    )


def test_une_station_inaccessible_vient_en_dernier_sans_trajet() -> None:
    obs = marche(systeme=3)
    systemes = tuple(msgspec.structs.replace(s, neighbors=()) for s in obs.systems)
    isole = msgspec.structs.replace(obs, systems=systemes)
    assert [(b.station_id, b.travel_ticks) for b in books_for(isole, 1)] == [(2, 0), (1, None)]


def test_le_dernier_prix_est_celui_de_la_derniere_execution_de_l_objet() -> None:
    evenements = (echange(1, 1, 1400), echange(1, 2, 999), echange(1, 1, 1450), echange(2, 2, 5))
    obs = msgspec.structs.replace(marche(), events=evenements)
    assert [b.last_price for b in books_for(obs, 1)] == [1450, None]
    assert [b.last_price for b in books_for(obs, 2)] == [999, 5]


def test_sans_vaisseau_ni_carnet_les_lignes_restent() -> None:
    obs = msgspec.structs.replace(marche(), own_ships=(), books=())
    assert books_for(obs, 1) == (
        StationBook(1, None, None, None, None, None, None),
        StationBook(2, None, None, None, None, None, None),
    )


# --- Ce qui va se passer


def test_un_achat_prend_les_niveaux_atteints_et_met_le_reste_en_file() -> None:
    obs = marche(solde=100_000, amarre=1)
    projet = draft_order(obs, obs.own_ships[0], Side.BUY, 2, 2500, 1641, 100)
    # 1000 à 15,47 et 1000 à 16,41 ; 500 en file : frais 2 % et séquestre de 500 × 16,41.
    assert projet == Draft(
        filled_now=2000, average_price=1594, queued=500, fee=165, amount=31_880, wallet_after=59_750
    )


def test_une_vente_paie_la_taxe_sur_ce_qui_s_execute() -> None:
    obs = marche(solde=100_000, amarre=1)
    projet = draft_order(obs, obs.own_ships[0], Side.SELL, 1, 3500, 1343, 1000)
    # 14 680 + 14 060 + 13 430 = 42 170, moins 10 % de taxe ; 500 en file à 13,43 : frais 135.
    assert projet == Draft(
        filled_now=3000,
        average_price=1405,
        queued=500,
        fee=135,
        amount=37_953,
        wallet_after=137_818,
    )


def test_un_prix_limite_qui_n_atteint_rien_met_tout_en_file() -> None:
    obs = marche(solde=1000, amarre=1)
    projet = draft_order(obs, obs.own_ships[0], Side.BUY, 2, 10, 1546, 100)
    # Frais : 2 % de 154,60, arrondis à 4 ; séquestre : 154,60 arrondi à 155.
    assert projet == Draft(0, None, 10, 4, 0, 1000 - 4 - 155)
    vente = draft_order(obs, obs.own_ships[0], Side.SELL, 1, 10, 1469, 100)
    assert (vente.filled_now, vente.queued, vente.amount) == (0, 10, 0)
    assert draft_order(obs, obs.own_ships[0], Side.SELL, 1, 10, 1468, 100).filled_now == 10


def test_le_paiement_de_chaque_niveau_est_arrondi_vers_le_bas() -> None:
    obs = marche(solde=100_000, amarre=1)
    projet = draft_order(obs, obs.own_ships[0], Side.BUY, 2, 1003, 1641, 100)
    # 1000 × 15,47 = 15 470 et 3 × 16,41 = 49,23, arrondi à 49.
    assert projet.amount == 15_470 + 49


def test_la_station_est_payee_en_une_fois_et_un_acteur_a_part() -> None:
    """Comme le noyau : les exécutions contre l'échelle de la station sont payées ensemble,
    arrondies une fois ; celles contre un acteur, niveau par niveau, avec chacune sa taxe."""
    obs = marche(solde=100_000, amarre=1)
    station = (Holder.STATION,)
    carnet = BookView(
        station_id=1,
        item_id=2,
        bids=(
            LevelView(price=1560, quantity=3, holders=station),
            LevelView(price=1550, quantity=3, holders=station),
            LevelView(price=1545, quantity=3, holders=(Holder.HUMAN,)),
        ),
        asks=(
            LevelView(price=1550, quantity=3, holders=station),
            LevelView(price=1560, quantity=3, holders=station),
        ),
    )
    obs = msgspec.structs.replace(obs, books=(carnet,))
    achat = draft_order(obs, obs.own_ships[0], Side.BUY, 2, 6, 1560, 100)
    # 46,50 + 46,80 = 93,30, arrondi une fois à 93 (et non 46 + 46 = 92).
    assert achat.amount == 93
    vente = draft_order(obs, obs.own_ships[0], Side.SELL, 2, 9, 1545, 100)
    # Station : 46,80 + 46,50 = 93,30 → 93, taxe 10 % arrondie vers le haut : 10 ; acteur :
    # 3 × 15,45 = 46,35 → 46, taxe 5.
    assert vente.amount == 93 - 10 + 46 - 5


def test_deux_niveaux_tenus_par_des_acteurs_sont_payes_et_taxes_chacun() -> None:
    obs = marche(solde=100_000, amarre=1)
    acteurs = (Holder.HUMAN,)
    carnet = BookView(
        station_id=1,
        item_id=2,
        bids=(
            LevelView(price=1550, quantity=3, holders=acteurs),
            LevelView(price=1545, quantity=3, holders=acteurs),
        ),
        asks=(
            LevelView(price=1545, quantity=3, holders=acteurs),
            LevelView(price=1550, quantity=3, holders=acteurs),
        ),
    )
    obs = msgspec.structs.replace(obs, books=(carnet,))
    # 3 × 15,45 = 46,35 → 46 et 3 × 15,50 = 46,50 → 46 ; la taxe de 10 % de chacun : 5.
    assert draft_order(obs, obs.own_ships[0], Side.BUY, 2, 6, 1550, 100).amount == 92
    assert draft_order(obs, obs.own_ships[0], Side.SELL, 2, 6, 1545, 100).amount == 92 - 10


def test_la_station_est_arrondie_une_seule_fois_sur_le_total() -> None:
    obs = marche(solde=100_000, amarre=1)
    carnet = BookView(
        station_id=1,
        item_id=2,
        bids=(),
        asks=(LevelView(price=1533, quantity=3, holders=(Holder.STATION,)),),
    )
    obs = msgspec.structs.replace(obs, books=(carnet,))
    # 3 × 15,33 = 45,99 → 45.
    assert draft_order(obs, obs.own_ships[0], Side.BUY, 2, 3, 1533, 100).amount == 45


def test_une_duree_non_permise_est_refusee() -> None:
    obs = marche(solde=100_000, amarre=1)
    with pytest.raises(ValueError, match="durée non permise : 50"):
        draft_order(obs, obs.own_ships[0], Side.BUY, 2, 3, 1547, 50)


def test_l_argent_qui_manque() -> None:
    pauvre = marche(solde=4, amarre=1)
    vente = draft_order(pauvre, pauvre.own_ships[0], Side.SELL, 1, 10, 1500, 100)
    assert vente.fee == 3 and not funds_short(pauvre, Side.SELL, vente)
    plus_cher = draft_order(pauvre, pauvre.own_ships[0], Side.SELL, 1, 20, 1500, 100)
    assert plus_cher.fee == 6 and funds_short(pauvre, Side.SELL, plus_cher)
    juste = draft_order(pauvre, pauvre.own_ships[0], Side.SELL, 1, 11, 1500, 100)
    assert juste.fee == 4 and not funds_short(pauvre, Side.SELL, juste)
    achat = draft_order(pauvre, pauvre.own_ships[0], Side.BUY, 2, 1, 1547, 100)
    assert achat.wallet_after == 4 - 15 and funds_short(pauvre, Side.BUY, achat)
    assert not funds_short(pauvre, Side.BUY, dataclasses.replace(achat, wallet_after=0))


def test_sans_carnet_rien_ne_s_execute() -> None:
    obs = msgspec.structs.replace(marche(solde=500, amarre=1), books=())
    assert draft_order(obs, obs.own_ships[0], Side.SELL, 1, 10, 100, 100) == Draft(
        0, None, 10, 1, 0, 499
    )


def test_seul_un_vaisseau_a_quai_prepare_un_ordre() -> None:
    obs = marche()
    with pytest.raises(ValueError, match="pas amarré"):
        draft_order(obs, obs.own_ships[0], Side.BUY, 1, 1, 100, 100)


# --- Le panneau « Nouvel ordre »


def test_choisir_un_objet_parmi_les_objets_trouves() -> None:
    obs = marche()
    ordre = NouvelOrdre()
    ordre.select(obs, -1)
    assert ordre.item_id == 1
    ordre.select(obs, 1)
    ordre.select(obs, 1)
    assert ordre.item_id == 2
    ordre.search(obs, "ore")
    assert (ordre.text, ordre.item_id) == ("ore", 2)
    ordre.search(obs, "ore_a")
    assert ordre.item_id == 1
    ordre.search(obs, "zzz")
    ordre.select(obs, 1)
    assert ordre.item_id == 1


def test_changer_d_objet_ou_de_sens_efface_quantite_et_prix() -> None:
    obs = marche(amarre=1)
    ordre = NouvelOrdre(quantity=5, limit_price=300)
    ordre.select(obs, 0)
    assert (ordre.quantity, ordre.limit_price) == (5, 300)
    ordre.select(obs, 1)
    assert (ordre.item_id, ordre.quantity, ordre.limit_price) == (2, 0, None)
    ordre = NouvelOrdre(quantity=5, limit_price=300)
    ordre.search(obs, "ore_b")
    assert (ordre.quantity, ordre.limit_price) == (0, None)
    ordre = NouvelOrdre(quantity=5, limit_price=300)
    ordre.switch()
    assert (ordre.side, ordre.quantity, ordre.limit_price) == (Side.SELL, 0, None)
    ordre.switch()
    assert ordre.side is Side.BUY
    ordre = NouvelOrdre(quantity=5, limit_price=300)
    ordre.clear()
    assert (ordre.quantity, ordre.limit_price) == (0, None)


def test_une_vente_part_de_la_soute_sinon_du_hangar() -> None:
    ordre = NouvelOrdre(side=Side.SELL)
    obs = marche(cargo=(30, 0), amarre=1, hangar=(70, 40))
    assert (ordre.source(obs), ordre.available(obs)) == (Source.CARGO, 30)
    ordre.item_id = 2
    assert (ordre.source(obs), ordre.available(obs)) == (Source.HANGAR, 40)
    assert ordre.available(marche(amarre=1)) == 0
    achat = NouvelOrdre(item_id=2)
    assert (achat.source(obs), achat.available(obs)) == (Source.CARGO, None)


def test_la_quantite_reste_entre_zero_et_ce_qu_on_a() -> None:
    obs = marche(cargo=(250, 0), amarre=1)
    vente = NouvelOrdre(side=Side.SELL)
    vente.change_quantity(obs, -1)
    assert vente.quantity == 0
    vente.change_quantity(obs, 100)
    vente.change_quantity(obs, 100)
    vente.change_quantity(obs, 100)
    assert vente.quantity == 250
    vente.change_quantity(obs, -1)
    assert vente.quantity == 249
    vente.everything(obs)
    assert vente.quantity == 250
    achat = NouvelOrdre()
    achat.change_quantity(obs, 100)
    achat.change_quantity(obs, 100)
    achat.everything(obs)
    assert achat.quantity == 200


def test_le_prix_par_defaut_est_la_meilleure_offre_d_en_face() -> None:
    obs = marche(amarre=1)
    assert NouvelOrdre(item_id=2).price(obs) == 1547
    assert NouvelOrdre(item_id=2, side=Side.SELL).price(obs) == 1453
    # Personne ne vend ore_a à station_1 : le prix de base de la station.
    assert NouvelOrdre(item_id=1).price(obs) == CENT * 10
    sans_carnet = msgspec.structs.replace(obs, books=())
    assert NouvelOrdre(item_id=1).price(sans_carnet) == CENT * 10
    assert NouvelOrdre(item_id=1, limit_price=7).price(obs) == 7
    loin = marche(systeme=2)
    assert NouvelOrdre().price(loin) == 1


def test_le_prix_change_par_pas_de_dix_centiemes_sans_passer_sous_un() -> None:
    obs = marche(amarre=1)
    ordre = NouvelOrdre(item_id=2)
    ordre.change_price(obs, 1)
    assert ordre.limit_price == 1547 + PAS_DE_PRIX == 1557
    ordre.change_price(obs, -2)
    assert ordre.limit_price == 1537
    ordre.change_price(obs, -1000)
    assert ordre.limit_price == 1


def test_la_duree_parcourt_les_durees_permises_en_boucle() -> None:
    obs = marche()
    ordre = NouvelOrdre()
    assert ordre.duration(obs) == 100
    ordre.next_duration(obs)
    assert ordre.duration(obs) == 1000
    ordre.next_duration(obs)
    assert (ordre.duration_rank, ordre.duration(obs)) == (0, 100)
    trois = msgspec.structs.replace(obs.public_tunables, order_durations=(100, 1000, 10_000))
    obs = msgspec.structs.replace(obs, public_tunables=trois)
    ordre.next_duration(obs)
    assert ordre.duration(obs) == 1000


def test_le_projet_du_panneau_suit_ses_choix() -> None:
    obs = marche(solde=100_000, amarre=1)
    ordre = NouvelOrdre(item_id=2, quantity=2500, limit_price=1641)
    assert ordre.draft(obs) == draft_order(obs, obs.own_ships[0], Side.BUY, 2, 2500, 1641, 100)
    assert ordre.draft(marche()) is None
    assert ordre.draft(msgspec.structs.replace(obs, own_ships=())) is None


# --- Le hangar et le panneau « Transférer »


def test_le_hangar_de_la_station_ou_l_on_est_a_quai() -> None:
    assert hangar_here(marche(amarre=1, hangar=(3, 4))) == (3, 4)
    assert hangar_here(marche(amarre=1)) == (0, 0)
    assert hangar_here(marche(hangar=(3, 4))) == (0, 0)


def test_charger_au_plus_le_hangar_dans_la_place_libre() -> None:
    transfert = Transfert()
    assert transfert.maximum(marche(amarre=1, hangar=(70, 0), capacite=1000)) == 70
    assert transfert.maximum(marche(amarre=1, hangar=(70, 0), capacite=50, cargo=(0, 20))) == 30
    transfert.switch()
    assert transfert.direction is Direction.UNLOAD
    assert transfert.maximum(marche(amarre=1, hangar=(70, 0), cargo=(12, 0))) == 12


def test_la_place_compte_le_volume_de_chaque_objet() -> None:
    obs = marche(amarre=1, hangar=(0, 500), capacite=100)
    publics = obs.public_tunables
    gros = Item(key="ore_b", volume=3, base_prices=publics.items[1].base_prices)
    obs = msgspec.structs.replace(
        obs, public_tunables=msgspec.structs.replace(publics, items=(publics.items[0], gros))
    )
    assert Transfert(item_id=2).maximum(obs) == 33


def test_la_quantite_a_transferer_reste_possible() -> None:
    obs = marche(amarre=1, hangar=(70, 0))
    transfert = Transfert(quantity=0)
    transfert.change(obs, -1)
    assert transfert.quantity == 0
    transfert.change(obs, 100)
    assert transfert.quantity == 70
    transfert.change(obs, -1)
    assert transfert.quantity == 69
    transfert.everything(obs)
    assert transfert.quantity == 70
    transfert.switch()
    assert (transfert.direction, transfert.quantity) == (Direction.UNLOAD, 0)
    transfert.switch()
    assert transfert.direction is Direction.LOAD


def test_choisir_parmi_les_objets_du_hangar_ou_de_la_soute() -> None:
    obs = marche(amarre=1, hangar=(0, 5), cargo=(0, 0))
    transfert = Transfert(quantity=3)
    transfert.select(obs, 1)  # ore_a n'est nulle part : on va au premier objet présent
    assert (transfert.item_id, transfert.quantity) == (2, 0)
    transfert.quantity = 3
    transfert.select(obs, 1)
    assert (transfert.item_id, transfert.quantity) == (2, 3)
    deux = marche(amarre=1, hangar=(0, 5), cargo=(4, 0))
    transfert.select(deux, -1)
    assert (transfert.item_id, transfert.quantity) == (1, 0)
    transfert.select(deux, -1)
    assert transfert.item_id == 1
    vide = marche(amarre=1)
    transfert.select(vide, 1)
    assert transfert.item_id == 1


# --- Le reste


def test_la_fourchette_des_prix_affiches() -> None:
    assert price_range(marche(systeme=2), 2) == (1500, 2250)


def test_la_station_ou_l_on_est() -> None:
    obs = marche()
    ici = station_here(obs)
    assert ici is not None and ici.id == 1
    assert station_here(marche(systeme=2)) is None
    part = navire(system=1, activity=Activity.EN_ROUTE, route=(2,))
    assert station_here(msgspec.structs.replace(obs, own_ships=(part,))) is None
    amarre = msgspec.structs.replace(obs, own_ships=(navire(system=2, docked=1),))
    ici = station_here(amarre)
    assert ici is not None and ici.id == 1


def test_sans_carnet_l_ordre_de_marche_est_au_prix_le_plus_bas() -> None:
    obs = msgspec.structs.replace(observation((navire(),)), books=())
    for side in (Side.BUY, Side.SELL):
        ordre = market_order(obs, 1, 1, 10, side)
        assert (ordre.side, ordre.quantity, ordre.limit_price) == (side, 10, 1)


def test_l_ordre_de_marche_atteint_le_niveau_qu_il_faut() -> None:
    obs = marche()
    # Un achat de 1 500 ore_b à station_1 prend les deux premières ventes : 1547 et 1641.
    assert market_order(obs, 1, 2, 1500, Side.BUY).limit_price == 1641
    assert market_order(obs, 1, 1, 1500, Side.SELL) == PlaceOrder(
        ship_id=1,
        side=Side.SELL,
        item_id=1,
        quantity=1500,
        limit_price=1406,
        duration_ticks=100,
        source=Source.CARGO,
    )
