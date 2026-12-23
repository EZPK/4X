"""Tests de fourx.clients.texts (docs/designs/niveau-2-m1-noyau.md, Technical Plan, point 7 bis ;
plan détaillé, point 23 quinquies, table des refus).

Carte de tests/aide_observation.py : chaîne system_1 – system_2 – system_3, station S1 dans
system_1, gisement de ore_a dans system_2, de ore_b dans system_3.
"""

import msgspec
import pytest

from fourx.clients.texts import (
    fourchette,
    help_pages,
    objet,
    prix_affiches,
    refusal_text,
)
from fourx.schema.actors import Activity, ActorKind
from fourx.schema.ids import OrderId
from fourx.schema.market import PriceRules
from fourx.schema.observation import DepositView, Observation, SystemView
from fourx.schema.orders import (
    Command,
    CreateCharacter,
    Direction,
    Mine,
    Move,
    PlaceOrder,
    Side,
    Source,
    Transfer,
)
from fourx.schema.results import OrderResult, RefusalCode
from tests.aide_observation import ACTEUR, avec_stations, navire, observation


def refus(code: RefusalCode) -> OrderResult:
    return OrderResult(
        recipient_actor_id=ACTEUR,
        order_id=OrderId(actor_id=ACTEUR, tick=7, number=1),
        accepted=False,
        refusal=code,
        text=code.value,
        budget_left=9,
    )


@pytest.mark.parametrize(
    ("code", "attendu"),
    [
        (RefusalCode.UNKNOWN_SHIP, "vaisseau inconnu"),
        (RefusalCode.NOT_OWNER, "ce vaisseau n'est pas le vôtre"),
        (RefusalCode.UNKNOWN_SYSTEM, "système inconnu"),
        (RefusalCode.QUANTITY_NOT_POSITIVE, "quantité nulle ou négative"),
        (RefusalCode.NO_ACTION_LEFT, "plus d'action disponible ce tick"),
        (RefusalCode.SUPERSEDED, "remplacé par un autre ordre du même tick"),
        (RefusalCode.INVALID_FORMAT, "ordre mal formé"),
        (RefusalCode.DUPLICATE_NUMBER, "numéro d'ordre déjà utilisé"),
        (RefusalCode.QUOTA_EXCEEDED, "trop d'ordres ce tick"),
        (RefusalCode.ACTOR_MISMATCH, "ordre au nom d'un autre personnage"),
        (RefusalCode.FORBIDDEN_CATEGORY, "catégorie d'ordre interdite"),
    ],
)
def test_refus_sans_donnee(code: RefusalCode, attendu: str) -> None:
    obs = observation((navire(system=1),))
    assert refusal_text(refus(code), Move(ship_id=1, target_system_id=2), obs) == attendu


def test_creation_de_personnage_refusee_sans_donnee() -> None:
    obs = observation((navire(system=1),))
    commande = CreateCharacter(actor_kind=ActorKind.HUMAN)
    assert refusal_text(refus(RefusalCode.FORBIDDEN_CATEGORY), commande, obs) == (
        "catégorie d'ordre interdite"
    )
    with pytest.raises(ValueError, match="^refus SHIP_EN_ROUTE inattendu pour une création"):
        refusal_text(refus(RefusalCode.SHIP_EN_ROUTE), commande, obs)


def test_vaisseau_en_route() -> None:
    """Le saut en cours (3 ticks) puis un saut complet (5 ticks) vers system_3."""
    en_route = msgspec.structs.replace(
        navire(system=1, activity=Activity.EN_ROUTE, route=(2, 3)), ticks_to_next_jump=3
    )
    obs = observation((en_route,))
    texte = refusal_text(refus(RefusalCode.SHIP_EN_ROUTE), Mine(ship_id=1, ore_id=1), obs)
    assert texte == "vaisseau en route : arrivée dans 8 ticks"


def test_deja_dans_le_systeme() -> None:
    obs = observation((navire(system=2),))
    texte = refusal_text(refus(RefusalCode.ALREADY_THERE), Move(ship_id=1, target_system_id=2), obs)
    assert texte == "déjà dans system_2"


@pytest.mark.parametrize(
    ("systeme", "ore_id", "attendu"),
    [
        (1, 1, "pas de gisement de ore_a ici ; le plus proche est dans system_2 (1 saut)"),
        (1, 2, "pas de gisement de ore_b ici ; le plus proche est dans system_3 (2 sauts)"),
        (3, 1, "pas de gisement de ore_a ici ; le plus proche est dans system_2 (1 saut)"),
    ],
)
def test_pas_de_gisement_ici(systeme: int, ore_id: int, attendu: str) -> None:
    obs = observation((navire(system=systeme),))
    commande = Mine(ship_id=1, ore_id=ore_id)
    assert refusal_text(refus(RefusalCode.NO_DEPOSIT_FOR_ORE), commande, obs) == attendu


def etoile(gisements: tuple[DepositView, ...]) -> Observation:
    """system_1 au centre, relié à system_2, system_3 et system_4 ; la station dans system_1."""
    return msgspec.structs.replace(
        observation((navire(system=1),)),
        systems=(
            SystemView(id=1, neighbors=(2, 3, 4)),
            SystemView(id=2, neighbors=(1,)),
            SystemView(id=3, neighbors=(1,)),
            SystemView(id=4, neighbors=(1,)),
        ),
        deposits=gisements,
    )


def test_a_distance_egale_le_systeme_de_plus_petit_identifiant() -> None:
    obs = etoile(
        (
            DepositView(id=1, system_id=4, ore_id=1, stock=5),
            DepositView(id=2, system_id=3, ore_id=1, stock=5),
        )
    )
    texte = refusal_text(refus(RefusalCode.NO_DEPOSIT_FOR_ORE), Mine(ship_id=1, ore_id=1), obs)
    assert texte == "pas de gisement de ore_a ici ; le plus proche est dans system_3 (1 saut)"


def test_aucun_gisement_accessible_du_minerai() -> None:
    obs = msgspec.structs.replace(observation((navire(system=1),)), deposits=())
    texte = refusal_text(refus(RefusalCode.NO_DEPOSIT_FOR_ORE), Mine(ship_id=1, ore_id=2), obs)
    assert texte == "pas de gisement de ore_b ici"


def test_gisement_vide_nomme_le_plus_proche_qui_n_est_pas_connu_comme_vide() -> None:
    """Ici, system_1 est vide ; system_2 est connu vide ; system_3, hors de portée, est inconnu ;
    system_4 a du stock."""
    obs = etoile(
        (
            DepositView(id=1, system_id=1, ore_id=1, stock=0),
            DepositView(id=2, system_id=2, ore_id=1, stock=0),
            DepositView(id=3, system_id=3, ore_id=1, stock=None),
            DepositView(id=4, system_id=4, ore_id=1, stock=7),
            DepositView(id=5, system_id=2, ore_id=2, stock=9),
        )
    )
    texte = refusal_text(refus(RefusalCode.DEPOSIT_EMPTY), Mine(ship_id=1, ore_id=1), obs)
    assert texte == (
        "gisement vide ; le plus proche gisement de ore_a qui n'est pas connu comme vide "
        "est dans system_3 (1 saut)"
    )


def test_gisement_vide_et_tous_les_autres_connus_vides() -> None:
    obs = etoile(
        (
            DepositView(id=1, system_id=1, ore_id=1, stock=0),
            DepositView(id=2, system_id=2, ore_id=1, stock=0),
            DepositView(id=3, system_id=3, ore_id=2, stock=40),
        )
    )
    texte = refusal_text(refus(RefusalCode.DEPOSIT_EMPTY), Mine(ship_id=1, ore_id=1), obs)
    assert texte == "gisement vide ; tous les gisements de ore_a connus sont vides"


def test_gisement_vide_un_gisement_d_une_unite_n_est_pas_vide() -> None:
    obs = etoile(
        (
            DepositView(id=1, system_id=1, ore_id=1, stock=0),
            DepositView(id=2, system_id=4, ore_id=1, stock=1),
        )
    )
    texte = refusal_text(refus(RefusalCode.DEPOSIT_EMPTY), Mine(ship_id=1, ore_id=1), obs)
    assert texte.endswith("est dans system_4 (1 saut)")


def test_gisement_vide_jamais_celui_du_systeme_du_vaisseau() -> None:
    """Même si son stock n'est pas connu, le gisement du système du vaisseau vient d'être refusé
    comme vide : il n'est pas proposé."""
    obs = etoile(
        (
            DepositView(id=1, system_id=1, ore_id=1, stock=None),
            DepositView(id=2, system_id=4, ore_id=1, stock=None),
        )
    )
    texte = refusal_text(refus(RefusalCode.DEPOSIT_EMPTY), Mine(ship_id=1, ore_id=1), obs)
    assert texte.endswith("est dans system_4 (1 saut)")


def deux_stations(systeme: int) -> Observation:
    """S1 dans system_1, S2 dans system_3 : à égale distance de system_2."""
    obs = avec_stations(
        observation((navire(system=systeme, cargo=(0, 100)),)), (1, (10, 15)), (3, (12, 12))
    )
    return msgspec.structs.replace(obs, stations=obs.stations[::-1])


def test_cargaison_pleine_nomme_la_station_la_plus_proche() -> None:
    obs = deux_stations(3)
    texte = refusal_text(refus(RefusalCode.CARGO_FULL), Mine(ship_id=1, ore_id=2), obs)
    assert texte == "cargaison pleine : allez vendre ; la station la plus proche est S2 (0 sauts)"
    obs = deux_stations(2)
    texte = refusal_text(refus(RefusalCode.CARGO_FULL), Mine(ship_id=1, ore_id=2), obs)
    assert texte == "cargaison pleine : allez vendre ; la station la plus proche est S1 (1 saut)"


def ordre_de_marche(side: Side, item_id: int, quantite: int) -> PlaceOrder:
    return PlaceOrder(
        ship_id=1,
        side=side,
        item_id=item_id,
        quantity=quantite,
        limit_price=1000,
        duration_ticks=100,
        source=Source.CARGO,
    )


def test_pas_de_station_ici() -> None:
    obs = observation((navire(system=3, cargo=(0, 10)),))
    commande = ordre_de_marche(Side.SELL, 2, 10)
    assert refusal_text(refus(RefusalCode.NOT_AT_STATION), commande, obs) == (
        "pas de station ici ; la plus proche est S1, dans system_1 (2 sauts)"
    )
    obs = deux_stations(2)
    assert refusal_text(refus(RefusalCode.NOT_AT_STATION), commande, obs) == (
        "pas de station ici ; la plus proche est S1, dans system_1 (1 saut)"
    )


def test_aucune_station_accessible() -> None:
    obs = msgspec.structs.replace(observation((navire(system=3),)), stations=())
    with pytest.raises(ValueError, match="^aucune station accessible depuis le vaisseau$"):
        refusal_text(refus(RefusalCode.NOT_AT_STATION), ordre_de_marche(Side.SELL, 1, 1), obs)


def test_quantite_superieure_a_la_cargaison() -> None:
    obs = observation((navire(system=1, cargo=(30, 4)),))
    commande = ordre_de_marche(Side.SELL, 2, 10)
    texte = refusal_text(refus(RefusalCode.QUANTITY_EXCEEDS_CARGO), commande, obs)
    assert texte == "quantité supérieure à la cargaison (4 à bord)"
    commande = ordre_de_marche(Side.SELL, 1, 31)
    texte = refusal_text(refus(RefusalCode.QUANTITY_EXCEEDS_CARGO), commande, obs)
    assert texte == "quantité supérieure à la cargaison (30 à bord)"


@pytest.mark.parametrize(
    ("code", "commande"),
    [
        (RefusalCode.ALREADY_THERE, Mine(ship_id=1, ore_id=1)),
        (RefusalCode.NO_DEPOSIT_FOR_ORE, Move(ship_id=1, target_system_id=2)),
        (RefusalCode.DEPOSIT_EMPTY, ordre_de_marche(Side.SELL, 1, 1)),
        (RefusalCode.QUANTITY_EXCEEDS_CARGO, Mine(ship_id=1, ore_id=1)),
        (RefusalCode.QUANTITY_EXCEEDS_CARGO, ordre_de_marche(Side.SELL, 3, 1)),
        (RefusalCode.QUANTITY_EXCEEDS_CARGO, ordre_de_marche(Side.SELL, 0, 1)),
    ],
)
def test_refus_sans_rapport_avec_la_commande(code: RefusalCode, commande: Command) -> None:
    obs = observation((navire(system=1),))
    attendu = f"^refus {code.name} inattendu pour la commande {type(commande).__name__}$"
    with pytest.raises(ValueError, match=attendu):
        refusal_text(refus(code), commande, obs)


def test_refus_d_un_vaisseau_absent_ou_ordre_accepte() -> None:
    obs = observation((navire(system=1),))
    with pytest.raises(ValueError, match="^vaisseau 9 absent de l'observation$"):
        refusal_text(refus(RefusalCode.CARGO_FULL), Mine(ship_id=9, ore_id=1), obs)
    accepte = msgspec.structs.replace(refus(RefusalCode.CARGO_FULL), accepted=True, refusal=None)
    with pytest.raises(ValueError, match="^refusal_text attend un ordre refusé$"):
        refusal_text(accepte, Mine(ship_id=1, ore_id=1), obs)


def test_nom_d_un_objet() -> None:
    noms = [objet(observation(), ident) for ident in (0, 1, 2, 3)]
    assert noms == ["objet inconnu", "ore_a", "ore_b", "objet inconnu"]


def test_prix_affiches_avec_ou_sans_centimes() -> None:
    # De 150 % (stock vide) à 50 % (stock de 100) : 1 % du prix de base par unité en stock.
    obs = observation()
    publics = msgspec.structs.replace(
        obs.public_tunables,
        price_rules=PriceRules(high_bp=15_000, low_bp=5_000, full_stock=100),
    )
    obs = msgspec.structs.replace(obs, public_tunables=publics)
    vue = msgspec.structs.replace(obs.stations[0], stocks=(50, 48))
    assert prix_affiches(obs, vue) == ("10", "15,30")
    with pytest.raises(ValueError, match="zip"):
        prix_affiches(obs, msgspec.structs.replace(vue, stocks=(50,)))


def test_les_prix_affiches_sont_ceux_de_la_station() -> None:
    # station_2 a ses propres prix de base, 20 et 30 : à mi-stock (50), 100 % du prix de base.
    obs = avec_stations(observation(), (1, (10, 15)), (3, (20, 30)))
    publics = msgspec.structs.replace(
        obs.public_tunables,
        price_rules=PriceRules(high_bp=15_000, low_bp=5_000, full_stock=100),
    )
    obs = msgspec.structs.replace(obs, public_tunables=publics)
    vue = msgspec.structs.replace(obs.stations[1], stocks=(50, 50))
    assert prix_affiches(obs, vue) == ("20", "30")


def test_la_fourchette_d_un_objet() -> None:
    obs = avec_stations(observation(), (1, (10, 15)), (3, (20, 15)))
    publics = msgspec.structs.replace(
        obs.public_tunables,
        price_rules=PriceRules(high_bp=15_000, low_bp=5_000, full_stock=100),
    )
    stations = tuple(msgspec.structs.replace(s, stocks=(50, 50)) for s in obs.stations)
    obs = msgspec.structs.replace(obs, public_tunables=publics, stations=stations)
    assert fourchette(obs, 1) == "10 à 20"
    assert fourchette(obs, 2) == "15"


def test_refus_d_un_achat() -> None:
    obs = observation((navire(system=1, cargo=(0, 100)),))
    achat = ordre_de_marche(Side.BUY, 1, 10)
    textes = {
        RefusalCode.UNKNOWN_ITEM: "cet objet n'existe pas",
        RefusalCode.INSUFFICIENT_FUNDS: "pas assez d'argent",
        RefusalCode.CARGO_FULL: "pas assez de place en soute",
    }
    assert {code: refusal_text(refus(code), achat, obs) for code in textes} == textes


def test_pas_a_quai() -> None:
    obs = observation((navire(system=1, cargo=(0, 10)),))
    commande = ordre_de_marche(Side.SELL, 2, 10)
    assert refusal_text(refus(RefusalCode.NOT_AT_STATION), commande, obs) == (
        "vaisseau pas à quai : amarrez-vous d'abord"
    )


def test_decharger_plus_que_la_cargaison() -> None:
    obs = observation((navire(system=1, cargo=(0, 4), docked=1),))
    commande = Transfer(ship_id=1, item_id=2, quantity=10, direction=Direction.UNLOAD)
    texte = refusal_text(refus(RefusalCode.QUANTITY_EXCEEDS_CARGO), commande, obs)
    assert texte == "quantité supérieure à la cargaison (4 à bord)"


def test_refus_du_marche_a_files() -> None:
    obs = observation((navire(system=1, docked=1),))
    commande = ordre_de_marche(Side.BUY, 1, 10)
    textes = {
        RefusalCode.SHIP_DOCKED: "vaisseau à quai : désamarrez d'abord",
        RefusalCode.UNKNOWN_STATION: "pas de cette station dans ce système",
        RefusalCode.UNKNOWN_ORDER: "cet ordre n'est plus en file",
        RefusalCode.NOT_ORDER_OWNER: "cet ordre n'est pas le vôtre",
        RefusalCode.TOO_MANY_ORDERS: "trop d'ordres en file",
        RefusalCode.UNKNOWN_DURATION: "durée d'ordre inconnue",
        RefusalCode.PRICE_NOT_POSITIVE: "prix nul ou négatif",
        RefusalCode.QUANTITY_EXCEEDS_HANGAR: "quantité supérieure au contenu du hangar",
    }
    assert {code: refusal_text(refus(code), commande, obs) for code in textes} == textes


def test_chaque_code_a_un_texte() -> None:
    """Aucun code de RefusalCode n'est oublié : chacun a son cas dans les tests ci-dessus."""
    assert len(RefusalCode) == 28


# --- L'aide (amendement 2, Technical Plan, point 7 ter)

AIDE_ATTENDUE = (
    "COMMENT JOUER",
    "Tu pilotes un vaisseau minier. Tu gagnes ta vie en trois étapes, qui prennent du temps :",
    "1. Miner (m) : remplir une soute vide prend {minage}, dans un système qui a un gisement.",
    "2. Transporter (d, ou un clic sur la carte) : un saut entre deux systèmes voisins dure "
    "{saut}.",
    "3. Vendre : dans le système d'une station, Entrée te met à quai ; l'onglet 3, la station, "
    "ouvre son marché. Un ordre au prix du carnet s'exécute tout de suite, moins une taxe ; à un "
    "autre prix, il attend en file, et paie des frais.",
    "Ce que tu achètes arrive dans ton hangar de la station ; le service Hangar et soute le "
    "charge dans ta soute.",
    "Ce que tu vois : toute la carte et le marché de chaque station. Les autres vaisseaux et le "
    "stock d'un gisement, seulement dans ton système et les systèmes voisins ; ailleurs, « ? ».",
    "Le temps : un tick dure environ 3 secondes à la vitesse normale, et le monde avance même si "
    "tu ne fais rien. Une alerte te prévient à l'arrivée et à la fin du minage.",
    "Premier objectif : vendre une première cargaison. La barre du haut dit où tu en es ; la barre "
    "du bas, ce que tu peux faire.",
    "Les icônes : ¤  argent · ↦  distance · ◔  durée · ◫  volume · ▼  poids",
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
)
LIGNE_DEV = (
    "Mode développement : p pause, + / − accélérer / ralentir, Espace avancer jusqu'à la "
    "prochaine alerte"
)
FERMER = "Entrée, Échap ou h : fermer"


def aide_attendue(minage: str, saut: str, dev: bool) -> tuple[str, ...]:
    lignes = tuple(ligne.format(minage=minage, saut=saut) for ligne in AIDE_ATTENDUE)
    return lignes + ((LIGNE_DEV,) if dev else ()) + (FERMER,)


@pytest.mark.parametrize("dev", [False, True])
def test_aide_avec_observation(dev: bool) -> None:
    # Capacité 210, mining_rate 10, jump_ticks 5 : 21 ticks de minage.
    obs = observation((navire(system=1, capacity=210),))
    assert help_pages(obs, dev) == aide_attendue("◔  2 min", "◔  1 min", dev)


def test_aide_arrondit_le_minage_vers_le_haut() -> None:
    petit = msgspec.structs.replace(navire(system=1), capacity=201)
    lignes = help_pages(observation((petit,)), False)
    assert "prend ◔  2 min," in lignes[2]


@pytest.mark.parametrize("dev", [False, True])
def test_aide_sans_observation(dev: bool) -> None:
    inconnue = "(connue au premier tick)"
    assert help_pages(None, dev) == aide_attendue(inconnue, inconnue, dev)


def test_aide_sans_vaisseau_du_joueur() -> None:
    assert help_pages(observation(()), False) == aide_attendue(
        "(connue au premier tick)", "◔  1 min", False
    )
