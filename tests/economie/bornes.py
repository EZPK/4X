"""Les bornes larges de l'économie de la partie de référence (docs/designs/niveau-2-m1-noyau.md,
plan détaillé, point 27, amendement 1 ; Technical Plan, point 9).

Elles se calculent à partir de l'état initial, du nombre de PNJ et des réglages, sans lire la
partie ni dépendre de la politique du PNJ. Notations du plan : W = 10 000 ; N, le nombre de PNJ ;
J = `jump_ticks` ; M = `cargo_capacity` ÷ `mining_rate` ; Q = `cargo_capacity` ; p_max, le plus
grand prix payé par une station ; d_min, la plus petite distance en sauts entre une station et un
gisement ; C_min = 2 × d_min × J + M ; b' = ⌈W ÷ C_min⌉ + 1. Borne haute de l'émission par
fenêtre : N × b' × Q × p_max.

M est arrondi vers le bas : C_min reste une durée minimale, et la borne haute ne peut que grandir.

Depuis J1 (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 8), une station paie au plus
`price_high_bp` de son prix de base, et les achats détruisent aussi de l'argent. Ce module accepte
les noms de M1 et ceux de J1.

Depuis l'amendement 1 de J1 (plan détaillé, point 8 quinquies) :
- les ventes et les achats aux stations sont reconnus par `est_vente`, `achat_a_une_station` et
  `montant` (`tests/scenarios/steps/compat_j1.py`), et la destruction attendue comprend les frais
  de mise en file (champ `fee` des `OrderPlaced`) ;
- la taxe attendue d'une vente à une station est calculée sur son paiement, qui totalise les
  exécutions d'un ordre contre l'échelle de la station dans un tick ; celle d'une vente à un acteur
  est calculée exécution par exécution, sur les `Trade` dont aucun côté n'est une station ;
- la borne d'émission tient compte du transporteur. H = `hauler_count` ; s_min, la plus petite
  distance en sauts entre deux stations ; C_h = 2 × s_min × J ; b'_h = ⌈W ÷ C_h⌉ + 1. La borne
  devient (N − H) × b' × Q × p_max + H × max(b', b'_h) × Q × p_max ; avec H = 0, c'est celle de J1 ;
- la croissance de la masse monétaire d'une fenêtre est bornée par la borne d'émission plus la
  dotation (`npc_start_money`) des PNJ créés dans cette fenêtre.
Les réglages nouveaux sont lus par `getattr`, avec la valeur de J1 par défaut.
"""

from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from fourx.core.state import State
from fourx.core.tunables import Tunables
from fourx.schema.actors import ActorKind
from fourx.schema.events import CharacterCreated, Event
from fourx.schema.ledger import Reason
from fourx.tools.economy import MOTIFS, WindowStats, window_stats
from tests.scenarios.steps.compat_j1 import (
    achat_a_une_station,
    est_vente,
    montant,
    motif_de_vente,
)

FENETRE = 10_000


@dataclass(frozen=True)
class Bornes:
    fenetre: int
    n_pnj: int
    p_max: int
    d_min: int
    duree_minimale_d_un_cycle: int
    cycles_max_par_fenetre: int
    emission_max: int
    n_transporteurs: int = 0
    cycles_max_d_un_transporteur: int = 0
    dotation_d_un_pnj: int = 0


def distances(etat: State, depart: int) -> dict[int, int]:
    """Distances en sauts depuis `depart`, par un parcours en largeur sur les voisins."""
    voisins = {s.id: s.neighbors for s in etat.systems}
    vues = {depart: 0}
    file = deque([depart])
    while file:
        courant = file.popleft()
        for suivant in voisins[courant]:
            if suivant not in vues:
                vues[suivant] = vues[courant] + 1
                file.append(suivant)
    return vues


def prix_le_plus_haut(etat: State, tunables: Any) -> int:
    """Le plus grand prix qu'une station de l'état paie pour un minerai."""
    if not hasattr(tunables, "items"):
        stations: Any = etat.stations
        return int(max(p for station in stations for p in station.ore_prices))
    base = max(o.base_prices[s.id - 1] for o in tunables.items[:2] for s in etat.stations)
    return int(-(-base * tunables.price_high_bp // 10_000))


def bornes(etat_initial: State, n_pnj: int, tunables: Tunables) -> Bornes:
    p_max = prix_le_plus_haut(etat_initial, tunables)
    gisements = {g.system_id for g in etat_initial.deposits}
    d_min = min(
        d
        for station in etat_initial.stations
        for systeme, d in distances(etat_initial, station.system_id).items()
        if systeme in gisements
    )
    minage = tunables.cargo_capacity // tunables.mining_rate
    c_min = 2 * d_min * tunables.jump_ticks + minage
    if c_min <= 0:
        raise ValueError("un cycle dure au moins un tick")
    b_prime = -(-FENETRE // c_min) + 1
    reglages: Any = tunables
    h = int(getattr(reglages, "hauler_count", 0))
    b_h = cycles_d_un_transporteur(etat_initial, tunables.jump_ticks) if h > 0 else 0
    q = tunables.cargo_capacity
    return Bornes(
        fenetre=FENETRE,
        n_pnj=n_pnj,
        p_max=p_max,
        d_min=d_min,
        duree_minimale_d_un_cycle=c_min,
        cycles_max_par_fenetre=b_prime,
        emission_max=(n_pnj - h) * b_prime * q * p_max + h * max(b_prime, b_h) * q * p_max,
        n_transporteurs=h,
        cycles_max_d_un_transporteur=b_h,
        dotation_d_un_pnj=int(getattr(reglages, "npc_start_money", 0)),
    )


def cycles_d_un_transporteur(etat: State, jump_ticks: int) -> int:
    """b'_h = ⌈W ÷ C_h⌉ + 1, avec C_h = s_min × J : un voyage peut tenir en un seul trajet, quand
    le transporteur achète là où il vient de vendre ; 0 s'il y a moins de deux stations, où le
    transporteur ne trouve aucun voyage."""
    systemes = [s.system_id for s in etat.stations]
    paires = [distances(etat, a)[b] for a in systemes for b in systemes if a != b]
    if not paires:
        return 0
    c_h = min(paires) * jump_ticks
    if c_h <= 0:
        raise ValueError("un voyage du transporteur dure au moins un tick")
    return -(-FENETRE // c_h) + 1


def taxe(paiement: int, tax_rate_bp: int) -> int:
    """La taxe d'une vente, arrondie vers le haut (Technical Plan, point 3)."""
    return -(-paiement * tax_rate_bp // 10_000)


def _station(holder: Any) -> bool:
    return holder is None or holder.name == "STATION"


def taxe_attendue(charge: Any, tax_rate_bp: int) -> int:
    """La taxe qu'un événement fait attendre : celle d'une vente à une station (`Sale` de J1, ou
    `OrderFilled` de vente contre une station), sur son paiement ; celle d'une exécution entre
    deux acteurs (`Trade` sans station), sur son montant ; 0 pour le reste. Une vente à un acteur
    (`OrderFilled` contre un acteur) est comptée par ses `Trade`."""
    if est_vente(charge) and _station(getattr(charge, "counterparty", None)):
        return taxe(montant(charge), tax_rate_bp)
    if type(charge).__name__ == "Trade" and not (
        _station(charge.buyer_kind) or _station(charge.seller_kind)
    ):
        return taxe(charge.quantity * charge.price // 100, tax_rate_bp)
    return 0


def _ajouter(table: dict[int, int], rang: int, valeur: int) -> None:
    if valeur:
        table[rang] = table.get(rang, 0) + valeur


def ecarts(
    evenements: Sequence[Event], limites: Bornes, tax_rate_bp: int, n_fenetres: int
) -> tuple[tuple[WindowStats, ...], list[str]]:
    """Les fenêtres de la partie et la liste de leurs écarts aux bornes (vide si aucun) :
    émission des ventes strictement positive et au plus `emission_max` ; destruction par la taxe
    égale à la somme des taxes attendues (`taxe_attendue`), arrondies vers le haut ; autre
    destruction égale aux achats aux stations plus les frais de mise en file de la fenêtre ;
    croissance de la masse monétaire entre 0 et `emission_max`, plus la dotation des PNJ créés dans
    la fenêtre (`window_stats` la calcule déjà comme l'émission moins la destruction :
    l'invariant 2 n'est pas revérifié ici, `step` le garde à chaque tick)."""
    fenetres = window_stats(evenements, limites.fenetre)
    vente, taxe_de_vente = MOTIFS.index(motif_de_vente()), MOTIFS.index(Reason.SALE_TAX)
    taxes: dict[int, int] = {}
    achats_et_frais: dict[int, int] = {}
    pnj_crees: dict[int, int] = {}
    for e in evenements:
        rang = (e.tick - 1) // limites.fenetre
        charge: Any = e.payload
        _ajouter(taxes, rang, taxe_attendue(charge, tax_rate_bp))
        if achat_a_une_station(charge):
            _ajouter(achats_et_frais, rang, montant(charge))
        elif type(charge).__name__ == "OrderPlaced":
            _ajouter(achats_et_frais, rang, charge.fee)
        elif isinstance(charge, CharacterCreated) and charge.actor_kind is ActorKind.NPC:
            _ajouter(pnj_crees, rang, 1)
    erreurs: list[str] = []
    if len(fenetres) != n_fenetres:
        erreurs.append(f"{len(fenetres)} fenêtres au lieu de {n_fenetres}")
    for rang, f in enumerate(fenetres):
        nom = f"fenêtre {f.first_tick}-{f.first_tick + limites.fenetre - 1}"
        emis = f.issued_by_reason[vente]
        detruit = f.destroyed_by_reason[taxe_de_vente]
        autres = sum(f.destroyed_by_reason) - detruit
        if emis <= 0:
            erreurs.append(f"{nom} : aucune vente")
        if emis > limites.emission_max:
            erreurs.append(f"{nom} : émission {emis} au-dessus de {limites.emission_max}")
        if detruit != taxes.get(rang, 0):
            erreurs.append(f"{nom} : destruction {detruit}, taxes des ventes {taxes.get(rang, 0)}")
        attendu = achats_et_frais.get(rang, 0)
        if autres != attendu:
            erreurs.append(f"{nom} : autre destruction {autres}, achats et frais {attendu}")
        plafond = limites.emission_max + pnj_crees.get(rang, 0) * limites.dotation_d_un_pnj
        if not 0 <= f.money_supply_growth <= plafond:
            erreurs.append(f"{nom} : croissance {f.money_supply_growth} hors de [0, {plafond}]")
    return fenetres, erreurs
