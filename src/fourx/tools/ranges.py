"""Les fourchettes des métriques (docs/designs/niveau-2-m2-observabilite.md, Technical Plan,
points 4, 6 et 8 ; plan détaillé, point 8).

Une fourchette est un couple (minimum, maximum), extrémités incluses, sur une fenêtre. Elle se
calcule à partir de l'état initial de la partie générée, de son nombre de PNJ et des réglages,
sans lire la partie. Ce module n'importe que `fourx.core.state`, `fourx.core.tunables`,
`fourx.core.arith` et `fourx.schema` : un changement des réglages change les fourchettes, et passe
donc par `RULES_REVISION`.

Notations de la croissance de la masse et de l'émission (méthode de `tests/economie/bornes.py`,
niveau 2 de M1, plan détaillé, point 27) : W = 10 000 ; N, le nombre de PNJ ; J = `jump_ticks` ;
M = `cargo_capacity` ÷ `mining_rate`, arrondi vers le bas ; Q = `cargo_capacity` ; p_max, le plus
grand prix payé par une station (stock nul) ; d_min, la plus petite distance en sauts entre une
station et un gisement ; C_min = 2 × d_min × J + M ; b' = ⌈W ÷ C_min⌉ + 1. Le transporteur
(docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 8 quinquies) : H = `hauler_count` ;
s_min, la plus petite distance en sauts entre deux stations ; C_h = s_min × J (un voyage peut tenir
en un seul trajet) ;
b'_h = ⌈W ÷ C_h⌉ + 1 (0 s'il y a moins de deux stations). `emission_max` =
(N − H) × b' × Q × p_max + H × max(b', b'_h) × Q × p_max.

Plafond de la vitesse (même document, Technical Plan, point 8, amendement 1) : V = `emission_max` ;
B = H × b'_h × Q × p_max, les achats des transporteurs d'une fenêtre, aux stations ou aux autres
acteurs ; t = `tax_rate_bp` ; f = `order_fee_bp` ; G = `npc_start_money`. Sorties des portefeuilles
d'une fenêtre au plus O = B + ⌈(t + f) × (V + B) ÷ 10 000⌉ ; masse de fin de fenêtre au moins
(N − H) × G. Plafond : le plus grand de la borne de M2 (taxes seules) et de ⌈1000 × O ÷ ((N − H) ×
G)⌉. Hypothèses : un transporteur achète au plus Q unités par voyage, à au plus p_max ; une unité
entre en file au plus une fois par cycle ; un mineur ne descend pas sous sa dotation.
"""

from collections import deque

import msgspec

from fourx.core.arith import div_trunc, mul_div_ceil, mul_div_trunc
from fourx.core.state import State
from fourx.core.tunables import Tunables
from fourx.schema.market import NOMBRE_DE_MINERAIS, sale_amount, sale_tax

idle_threshold_ticks = 10_000
FENETRE = 10_000
POUR_MILLE = 1000
DIX_MILLE = 10_000
FRAICHEUR_MAX_S = 172_800  # 48 h
# Deux rôles de PNJ et un marché qui sert le premier arrivé : le Gini des portefeuilles n'est plus
# proche de 0 (mesuré jusqu'à 330 ‰ sur 10 graines ; docs/designs/niveau-2-j1-commerce.md,
# Technical Plan, point 8, amendement 1).
INEGALITE_MAX = 350


class Ranges(msgspec.Struct, frozen=True):
    """Une fourchette par métrique qui en a une, nommée comme le champ de `WindowMetrics` ;
    celle de `issued_by_reason` porte sur l'émission de la vente de minerai (`ITEM_SALE`)."""

    money_supply_growth: tuple[int, int]
    issued_by_reason: tuple[int, int]
    destruction_tax_gap: tuple[int, int]
    price_index: tuple[int, int]
    velocity: tuple[int, int]
    idle_share: tuple[int, int]
    inequality: tuple[int, int]
    freshness: tuple[int, int]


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


def prix_de_base(initial: State, tunables: Tunables) -> list[list[int]]:
    """Les prix de base de chaque minerai, dans les stations de l'état initial."""
    return [
        [minerai.base_prices[s.id - 1] for s in initial.stations]
        for minerai in tunables.items[:NOMBRE_DE_MINERAIS]
    ]


def prix_max(initial: State, tunables: Tunables) -> int:
    """p_max : le plus haut prix de base, au stock nul, arrondi au-dessus."""
    return mul_div_ceil(
        max(p for ligne in prix_de_base(initial, tunables) for p in ligne),
        tunables.price_high_bp,
        DIX_MILLE,
    )


def emission_max(initial: State, npc_count: int, tunables: Tunables) -> int:
    """La borne haute de l'émission d'une fenêtre (notations en tête du module)."""
    p_max = prix_max(initial, tunables)
    gisements = {g.system_id for g in initial.deposits}
    d_min = min(
        d
        for station in initial.stations
        for systeme, d in distances(initial, station.system_id).items()
        if systeme in gisements
    )
    minage = div_trunc(tunables.cargo_capacity, tunables.mining_rate)
    c_min = 2 * d_min * tunables.jump_ticks + minage
    if c_min <= 0:
        raise ValueError("un cycle dure au moins un tick")
    cycles = mul_div_ceil(FENETRE, 1, c_min) + 1
    transporteurs = tunables.hauler_count
    cycles_h = max(cycles, cycles_d_un_transporteur(initial, tunables.jump_ticks))
    par_cycle = tunables.cargo_capacity * p_max
    return (npc_count - transporteurs) * cycles * par_cycle + transporteurs * cycles_h * par_cycle


def cycles_d_un_transporteur(initial: State, jump_ticks: int) -> int:
    """b'_h = ⌈W ÷ C_h⌉ + 1, avec C_h = s_min × J ; 0 s'il y a moins de deux stations."""
    systemes = [s.system_id for s in initial.stations]
    paires = [distances(initial, a)[b] for a in systemes for b in systemes if a != b]
    if not paires:
        return 0
    c_h = min(paires) * jump_ticks
    if c_h <= 0:
        raise ValueError("un voyage du transporteur dure au moins un tick")
    return mul_div_ceil(FENETRE, 1, c_h) + 1


def bornes_de_l_indice(initial: State, tunables: Tunables) -> tuple[int, int]:
    """De 1000 × Σ prix minimaux ÷ Σ prix maximaux à 1000 × Σ prix maximaux ÷ Σ prix minimaux,
    sur les minerais du panier et les stations de l'état initial (Technical Plan, point 6). Le
    prix minimal est celui d'un stock plein, le maximal celui d'un stock nul."""
    par_minerai = prix_de_base(initial, tunables)
    minimaux = sum(min(prix) for prix in par_minerai) * tunables.price_low_bp
    maximaux = sum(max(prix) for prix in par_minerai) * tunables.price_high_bp
    return (
        mul_div_trunc(POUR_MILLE, minimaux, maximaux),
        mul_div_trunc(POUR_MILLE, maximaux, minimaux),
    )


def vitesse_des_seules_taxes(initial: State, tunables: Tunables) -> int:
    """La borne de M2, quand la taxe est la seule sortie des portefeuilles : le plus grand
    rapport 1000 × t ÷ (q × p − t), sur les prix p des stations de l'état initial et les quantités
    q de 1 à la capacité de la soute, avec t = ⌈q × p × taxe ÷ 10 000⌉ (Technical Plan, point 6)."""
    meilleure = 0
    regles = tunables.price_rules
    for prix in sorted({p for ligne in prix_de_base(initial, tunables) for p in ligne}):
        for quantite in range(1, tunables.cargo_capacity + 1):
            # Le montant le plus bas, celui d'un stock plein, où l'arrondi de la taxe pèse le plus.
            paiement = sale_amount(prix, regles.full_stock, quantite, regles)
            taxe = sale_tax(paiement, tunables.tax_rate_bp)
            if paiement > taxe:
                meilleure = max(meilleure, mul_div_trunc(POUR_MILLE, taxe, paiement - taxe))
    return meilleure


def vitesse_max(initial: State, npc_count: int, tunables: Tunables) -> int:
    """Le plafond de la vitesse d'une fenêtre (notations et hypothèses en tête du module). Sans
    transporteur ni frais, la taxe reste la seule sortie : la borne de M2."""
    taxes_seules = vitesse_des_seules_taxes(initial, tunables)
    transporteurs = tunables.hauler_count
    if transporteurs == 0 and tunables.order_fee_bp == 0:
        return taxes_seules
    masse_min = (npc_count - transporteurs) * tunables.npc_start_money
    if masse_min <= 0:
        raise ValueError("plafond de la vitesse non calculable : aucune dotation de mineur")
    achats = (
        transporteurs
        * cycles_d_un_transporteur(initial, tunables.jump_ticks)
        * tunables.cargo_capacity
        * prix_max(initial, tunables)
    )
    ventes = emission_max(initial, npc_count, tunables)
    sorties = achats + mul_div_ceil(
        tunables.tax_rate_bp + tunables.order_fee_bp, ventes + achats, DIX_MILLE
    )
    return max(taxes_seules, mul_div_ceil(POUR_MILLE, sorties, masse_min))


def metric_ranges(initial: State, npc_count: int, tunables: Tunables) -> Ranges:
    """Les fourchettes du Technical Plan, points 6 et 8, extrémités incluses."""
    plafond = emission_max(initial, npc_count, tunables)
    return Ranges(
        money_supply_growth=(0, plafond),
        issued_by_reason=(1, plafond),
        destruction_tax_gap=(0, 0),
        price_index=bornes_de_l_indice(initial, tunables),
        velocity=(0, vitesse_max(initial, npc_count, tunables)),
        idle_share=(0, 100),
        inequality=(0, INEGALITE_MAX),
        freshness=(0, FRAICHEUR_MAX_S),
    )
