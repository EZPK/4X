"""Propriétés du marché des stations (docs/designs/niveau-2-j1-commerce.md, objectifs 1, 3 et 8 ;
plan détaillé, point 5 ; amendement 1, marché à files)."""

import msgspec
import pytest
from hypothesis import example, given
from hypothesis import strategies as st

from fourx.core.state import State
from fourx.schema.events import OrderFilled
from fourx.schema.market import posted_price, purchase_cost, sale_amount, sale_tax
from fourx.schema.results import RefusalCode
from fourx.server.tunables_loader import load_tunables
from tests.aide_monde import achat, avancer, avec_argent, monde, ordre, station, vaisseau

pytestmark = pytest.mark.proprietes

REELS = load_tunables()
PRIX = st.sampled_from(sorted({p for objet in REELS.items for p in objet.base_prices}))
STOCKS = st.integers(0, 3 * REELS.full_stock)


def consomme(stock: int) -> int:
    """La consommation d'une station, arrondie au-dessus."""
    return -(-stock * REELS.consumption_bp // 10_000)


@given(base=PRIX, stock=STOCKS, quantite=st.integers(1, REELS.cargo_capacity))
def test_livrer_fait_baisser_le_prix_et_consommer_le_fait_monter(
    base: int, stock: int, quantite: int
) -> None:
    """Objectif 1. Le prix reste entre 50 % et 150 % du prix de base."""
    regles = REELS.price_rules
    avant, apres = (posted_price(base, s, regles) for s in (stock, stock + quantite))
    assert 50 * base <= apres <= avant <= 150 * base
    assert avant > apres or stock + 100 > regles.full_stock or quantite < 100
    assert posted_price(base, stock - consomme(stock), regles) >= avant


@given(
    base=PRIX,
    stock=st.integers(1, 3 * REELS.full_stock),
    part=st.integers(1, REELS.cargo_capacity),
    consommation=st.booleans(),
)
@example(base=8, stock=10_190, part=1, consommation=True)
def test_acheter_puis_revendre_sur_place_ne_rapporte_jamais(
    base: int, stock: int, part: int, consommation: bool
) -> None:
    """Objectif 3, y compris quand la station consomme entre l'achat et la vente."""
    quantite = min(part, stock)
    cout = purchase_cost(base, stock, quantite, REELS.price_rules)
    reste = stock - quantite
    reste -= consomme(reste) if consommation else 0
    montant = sale_amount(base, reste, quantite, REELS.price_rules)
    assert montant - sale_tax(montant, REELS.tax_rate_bp) <= cout


# Au-dessus du prix le plus haut de l'échelle (150 % de 10, soit 1500 centièmes) : chaque
# achat prend tout ce que la station offre, et le reste attend en file.
LIMITE = 2000


def deux_acheteurs(stock: int, budgets: dict[int, int] | None = None) -> State:
    """Deux vaisseaux amarrés à la station 1, qui a `stock` ore_a ; chaque portefeuille a
    10 000."""
    etat = monde((vaisseau(1, 1, 1, docked=1), vaisseau(2, 2, 1, docked=1)), budgets=budgets)
    etat = avec_argent(etat, {1: 10_000, 2: 10_000})
    return msgspec.structs.replace(etat, stations=(station(1, 1, (stock, 0)),))


def au_hangar(etat: State) -> dict[int, int]:
    """Les ore_a au hangar de chaque acteur."""
    return {h.actor_id: h.quantities[0] for h in etat.hangars}


@given(
    stock=st.integers(0, 150),
    a=st.integers(1, 100),
    b=st.integers(1, 100),
    graine=st.integers(0, 50),
)
def test_deux_achats_du_meme_stock_au_meme_tick(stock: int, a: int, b: int, graine: int) -> None:
    """Ce qui est acheté ne dépasse jamais le stock ; ce qui n'est pas exécuté attend en file."""
    etat = deux_acheteurs(stock)
    soumis = (
        ordre(etat, 1, 1, achat(1, 1, a, LIMITE)),
        ordre(etat, 2, 1, achat(2, 1, b, LIMITE)),
    )
    apres, evenements = avancer(etat, soumis, graine=graine)
    achats = sum(e.payload.quantity for e in evenements if isinstance(e.payload, OrderFilled))
    assert apres.stations[0].stocks[0] == stock - achats >= 0
    assert sum(au_hangar(apres).values()) == achats == min(stock, a + b)
    assert sum(o.remaining for o in apres.open_orders) == a + b - achats
    resultats = apres.last_tick.results
    assert len(resultats) == 2 and all(r.accepted for r in resultats)


def test_l_ordre_des_achats_ne_depend_pas_du_numero_du_vaisseau() -> None:
    """Objectif 8 : sur vingt graines, chacun des deux vaisseaux est parfois servi le premier."""
    etat = deux_acheteurs(100)
    soumis = tuple(ordre(etat, n, 1, achat(n, 1, 100, LIMITE)) for n in (1, 2))
    servis = set()
    for graine in range(20):
        apres, _ = avancer(etat, soumis, graine=graine)
        servis.add(tuple(sorted(au_hangar(apres).items())))
    assert servis == {((1, 100),), ((2, 100),)}


def test_un_achat_avec_la_derniere_action() -> None:
    etat = deux_acheteurs(100, budgets={1: 1, 2: 0})
    soumis = tuple(ordre(etat, n, 1, achat(n, 1, 10, LIMITE)) for n in (1, 2))
    apres, _ = avancer(etat, soumis)
    refus = {r.order_id.actor_id: r.refusal for r in apres.last_tick.results}
    assert refus == {1: None, 2: RefusalCode.NO_ACTION_LEFT}
    assert au_hangar(apres) == {1: 10}
