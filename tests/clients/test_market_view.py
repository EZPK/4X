"""Tests des cadres du marché, de loin et à quai (docs/designs/niveau-2-j1-commerce.md, Technical
Plan, point 7 ; plan détaillé, point 8 septies ; maquettes marche-j1a1.png et
station-marche-j1a1.png). Les carnets de `marche()` sont rappelés en tête de test_market.py."""

import msgspec
from rich.text import Text

from fourx.clients.frames import ATTENTE, Etat
from fourx.clients.market import NouvelOrdre
from fourx.clients.market_view import (
    de_loin,
    jours,
    ordres_ici,
    prix_exact,
    station_choisie,
    texte_carnet,
    texte_nouvel_ordre,
    texte_objets,
    texte_ordres_ici,
    texte_si_tu_vas,
    texte_stations_objet,
    texte_titre,
)
from fourx.clients.model import ClientModel
from fourx.clients.texts import nombre
from fourx.policies.gain import net_amount
from fourx.schema.actors import ActorKind
from fourx.schema.observation import Observation, OwnOrderView
from fourx.schema.orders import Side
from fourx.schema.protocol import PROTOCOL_VERSION, TickUpdate
from tests.aide_observation import ACTEUR, observation
from tests.clients.test_market import marche


def modele_de(obs: Observation) -> ClientModel:
    modele = ClientModel(ACTEUR)
    modele.on_update(TickUpdate(protocol_version=PROTOCOL_VERSION, observation=obs))
    return modele


def etat_de(obs: Observation, **champs: object) -> Etat:
    etat = Etat(model=modele_de(obs))
    for nom, valeur in champs.items():
        setattr(etat, nom, valeur)
    return etat


def ordre(ident: int, station_id: int, item_id: int, side: Side, prix: int) -> OwnOrderView:
    return OwnOrderView(
        id=ident,
        actor_kind=ActorKind.HUMAN,
        station_id=station_id,
        item_id=item_id,
        side=side,
        limit_price=prix,
        remaining=40,
        arrival_tick=1,
        rank=0,
        actor_id=ACTEUR,
        ship_id=1,
        expiry_tick=7 + 1200,
        escrow=0,
    )


def lignes(etat: Etat, texte: Text) -> list[str]:
    return texte.plain.splitlines()


def test_les_prix_en_centiemes_et_les_durees_en_jours() -> None:
    assert [prix_exact(c) for c in (810, 5, 123_456, 0)] == ["8,10", "0,05", "1234,56", "0,00"]
    # 28 800 ticks de 3 s font un jour ; 100 ticks, 5 min.
    assert [jours(t) for t in (28_800, 86_400, 100)] == ["1 jour", "3 jours", "5 min"]


def test_avant_le_premier_tick() -> None:
    for modele in (ClientModel(ACTEUR), modele_de(observation(()))):
        etat = Etat(model=modele, onglet="station")
        for texte in (
            texte_objets,
            texte_stations_objet,
            texte_carnet,
            texte_si_tu_vas,
            texte_ordres_ici,
            texte_nouvel_ordre,
        ):
            assert texte(etat).plain == ATTENTE, texte.__name__
    assert texte_titre(Etat(model=ClientModel(ACTEUR))).plain == ATTENTE


def test_de_loin_ou_a_quai_selon_l_onglet() -> None:
    amarre = marche(amarre=1)
    assert de_loin(etat_de(amarre, onglet="marche"))
    assert not de_loin(etat_de(amarre, onglet="station"))
    assert de_loin(etat_de(marche(), onglet="station"))
    assert station_choisie(etat_de(amarre, onglet="station")) is None


def test_le_titre_dit_quel_marche_ou_quel_service() -> None:
    assert texte_titre(etat_de(marche(), onglet="marche")).plain.startswith(
        "Marché · tout l'univers · ici, tu consultes"
    )
    a_quai = etat_de(marche(amarre=1), onglet="station")
    assert texte_titre(a_quai).plain == "Marché de station_1 · ici, tu achètes et tu vends"
    a_quai.service = "hangar"
    assert texte_titre(a_quai).plain == "Hangar et soute · ici, tu ranges et tu charges"


def test_les_objets_de_loin_le_meilleur_prix_de_toutes_les_stations() -> None:
    etat = etat_de(marche(), onglet="marche")
    assert lignes(etat, texte_objets(etat)) == [
        "/ chercher",
        "            achat  vente",
        "▸ ore_a     14,68  10,63",
        "  ore_b     22,03  15,47",
    ]


def test_les_objets_a_quai_les_prix_de_la_station() -> None:
    etat = etat_de(marche(amarre=1), onglet="station")
    etat.ordre.item_id = 2
    assert lignes(etat, texte_objets(etat))[2:] == [
        "  ore_a     14,68      —",
        "▸ ore_b     14,53  15,47",
    ]


def test_la_recherche_dans_les_objets() -> None:
    etat = etat_de(marche(), onglet="marche", saisie="recherche")
    etat.ordre = NouvelOrdre(text="b", item_id=2)
    etat.curseur = 1
    assert lignes(etat, texte_objets(etat))[0] == "/ b "  # le curseur, après le texte
    etat.curseur = 0
    surlignes = [(s.start, s.end) for s in texte_objets(etat).spans if " on " in str(s.style)]
    assert surlignes == [(2, 3)]  # le curseur, sous le b
    assert len(lignes(etat, texte_objets(etat))) == 3
    etat.ordre.text = "zzz"
    assert lignes(etat, texte_objets(etat))[2] == "aucun objet trouvé"


def test_les_stations_d_un_objet_de_la_plus_proche_a_la_plus_lointaine() -> None:
    etat = etat_de(marche(), onglet="marche", station_choisie=1)
    assert lignes(etat, texte_stations_objet(etat)) == [
        "  station     trajet                  on achète à        on vend à  dernier",
        "  station_1   ici                   14,68   1 000        —                —",
        "▸ station_2   2 sauts · 1 min       10,00   1 000    10,63   1 000        —",
    ]
    choisie = station_choisie(etat)
    assert choisie is not None and choisie.station_id == 2


def test_le_carnet_de_loin_est_celui_de_la_station_choisie() -> None:
    etat = etat_de(marche(), onglet="marche", station_choisie=1)
    assert lignes(etat, texte_carnet(etat, 2)) == [
        "   prix quantité  qui",
        "on vend · tu achètes",
        "  11,88    1 000  station",
        "  10,63    1 000  station",
        "  écart     0,63",
        "  10,00    1 000  station",
        "  10,00    1 000  station",
        "on achète · tu vends",
    ]


def test_le_carnet_a_quai_montre_tes_ordres_et_les_cotes_vides() -> None:
    obs = msgspec.structs.replace(marche(amarre=1), own_orders=(ordre(4, 1, 1, Side.BUY, 1406),))
    etat = etat_de(obs, onglet="station")
    assert lignes(etat, texte_carnet(etat, 2)) == [
        "   prix quantité  qui",
        "on vend · tu achètes",
        "     personne ne vend",
        "  14,68    1 000  station",
        "  14,06    1 000  station, toi",
        "on achète · tu vends",
    ]
    sans = msgspec.structs.replace(obs, books=())
    texte = texte_carnet(etat_de(sans, onglet="station")).plain
    assert "personne ne vend" in texte and "personne n'achète" in texte


def test_si_tu_vas_le_trajet_et_ce_que_rapporterait_la_soute() -> None:
    obs = marche(cargo=(0, 100))
    etat = etat_de(obs, onglet="marche", station_choisie=1)
    attendu = nombre(net_amount(obs, obs.stations[1], 2, 100))
    texte = lignes(etat, texte_si_tu_vas(etat))
    assert texte[0].startswith("trajet : ") and "2 sauts" in texte[0]
    assert texte[2:6] == [
        "ta soute : 100 ore_b",
        "vendue là-bas maintenant :",
        f"  {attendu} après taxe",
        "  si le carnet ne bouge pas",
    ]
    assert texte[-2:] == ["d : y aller", "Entrée sur la carte : entrer à quai"]
    vide = etat_de(marche(), onglet="marche")
    assert lignes(vide, texte_si_tu_vas(vide))[:3] == ["trajet : tu y es", "", "ta soute est vide"]


def test_tes_ordres_ici_et_ailleurs() -> None:
    obs = msgspec.structs.replace(
        marche(amarre=1),
        own_orders=(
            ordre(4, 1, 1, Side.BUY, 1406),
            ordre(5, 2, 2, Side.SELL, 2500),
            ordre(6, 1, 2, Side.SELL, 1600),
        ),
    )
    etat = etat_de(obs, onglet="station", zone="ordres-ici", ordre_choisi=1)
    assert [o.id for o in ordres_ici(etat)] == [4, 6]
    # 1200 ticks de 3 s : une heure.
    assert lignes(etat, texte_ordres_ici(etat)) == [
        "  achat ore_a         40 à    14,06   expire dans 1 h",
        "▸ vente ore_b         40 à    16,00   expire dans 1 h",
        "",
        "Ailleurs : 1 ordre · vente ore_b à station_2",
        "",
        "Suppr : annuler l'ordre choisi (frais perdus)",
    ]
    etat.zone = "objets"  # hors du cadre actif : ni ordre choisi, ni touche
    assert "▸" not in texte_ordres_ici(etat).plain and "Suppr" not in texte_ordres_ici(etat).plain
    rien = etat_de(marche(amarre=1), onglet="station")
    assert lignes(rien, texte_ordres_ici(rien)) == ["aucun ordre ici"]
    assert ordres_ici(etat_de(marche(), onglet="station")) == ()


def test_nouvel_ordre_d_achat_ce_qui_va_se_passer() -> None:
    etat = etat_de(marche(solde=100_000, amarre=1), onglet="station")
    etat.ordre = NouvelOrdre(item_id=2, quantity=2500, limit_price=1641)
    texte = lignes(etat, texte_nouvel_ordre(etat))
    assert texte == [
        "   acheter   vendre  ",
        "  ore_b",
        "",
        "  quantité ◂ 2 500 ▸",
        "  prix max ◂ 16,41 ▸",
        "  meilleure vente 15,47",
        "  durée    ◂ 5 min ▸",
        "",
        "Ce qui va se passer",
        "tout de suite 2 000",
        "  à 15,94 en moyenne",
        "en file       500",
        "frais         165",
        "payé          31 880",
        "solde         59 750",
        "→ ton hangar de station_1",
    ]
    # Le cadre fait 31 colonnes, 27 pour le texte, et 20 lignes, 18 pour le texte.
    assert max(map(len, texte)) <= 27 and len(texte) <= 18


def test_nouvel_ordre_marque_le_champ_a_regler_dans_le_cadre_actif() -> None:
    etat = etat_de(marche(amarre=1), onglet="station")
    assert not any(ligne.startswith("▸") for ligne in lignes(etat, texte_nouvel_ordre(etat)))
    etat.zone = "nouvel-ordre"
    for champ, debut in enumerate(("▸  acheter", "▸ quantité", "▸ prix max", "▸ durée")):
        etat.champ = champ
        marquees = [x for x in lignes(etat, texte_nouvel_ordre(etat)) if x.startswith("▸")]
        assert len(marquees) == 1 and marquees[0].startswith(debut), marquees


def test_nouvel_ordre_de_vente_depuis_la_soute() -> None:
    etat = etat_de(marche(cargo=(30, 0), amarre=1), onglet="station")
    etat.ordre = NouvelOrdre(side=Side.SELL, quantity=10, limit_price=1500)
    texte = lignes(etat, texte_nouvel_ordre(etat))
    assert "  au plus 30 (soute)" in texte
    assert "  prix min ◂ 15,00 ▸" in texte and "  meilleur achat 14,68" in texte
    assert "tout de suite rien" in texte and "reçu          0" in texte
    assert max(map(len, texte)) <= 27 and len(texte) <= 18
    assert not any("hangar" in ligne for ligne in texte)


def test_une_vente_sans_argent_pour_les_frais() -> None:
    # 10 ore_a à 15 : rien ne s'exécute (meilleur achat 14,68), tout entre en file ; les frais
    # (3) se paient avant la vente, et le solde est nul.
    etat = etat_de(marche(cargo=(30, 0), amarre=1), onglet="station")
    etat.ordre = NouvelOrdre(side=Side.SELL, quantity=10, limit_price=1500)
    assert lignes(etat, texte_nouvel_ordre(etat))[-1] == "pas assez pour les frais"


def test_nouvel_ordre_sans_quantite_ou_sans_argent() -> None:
    etat = etat_de(marche(amarre=1), onglet="station")
    assert lignes(etat, texte_nouvel_ordre(etat))[-1] == "choisis une quantité : ← →"
    etat.ordre = NouvelOrdre(item_id=2, quantity=10)
    texte = lignes(etat, texte_nouvel_ordre(etat))
    assert "pas assez d'argent" in texte
    assert texte_nouvel_ordre(etat_de(marche(), onglet="station")).plain == ATTENTE
