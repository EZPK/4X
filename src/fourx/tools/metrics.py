"""Les métriques de l'économie d'une partie (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, points 4 et 13 ; plan détaillé, point 8).

Une seule fonction, `compute`, les calcule en Python sur les événements, par fenêtre de 10 000
ticks et sur la partie entière : la masse monétaire et sa croissance, l'émission et la destruction
par motif (`window_stats`, de M1, inchangée), l'écart entre la destruction et les taxes, l'indice
de prix, la vitesse de circulation, la part de l'argent inactif et l'inégalité des portefeuilles.
Les rapports sont en pour mille, par une seule division entière finale sur des entiers positifs
ou nuls ; une métrique dont le dénominateur est nul est « non mesurable » (`None`).

Le compte débité est celui que l'argent quitte, le compte crédité celui qu'il rejoint. Tout
compte autre que l'émission, la destruction et les séquestres est un portefeuille personnel ; les
portefeuilles comptés sont ceux qui ont au moins une écriture.

Le marché à files (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 8, amendement 1) :
les taxes viennent des `OrderFilled` de vente, les achats aux stations des `OrderFilled` d'achat
contre une station, les frais des écritures `ORDER_FEE` ; leur somme est la destruction attendue.
L'indice de prix lit le prix du dernier `Trade` de chaque (station, minerai) : le prix d'un minerai
est la moyenne de ces derniers prix. Un compte de séquestre est reconnu à ses écritures
`ORDER_ESCROW` et `ESCROW_RELEASE` ; ces mouvements ne sont pas des sorties, et les séquestres
restent dans la masse monétaire, mais pas dans l'inégalité ni dans l'argent inactif.
"""

import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

import msgspec

from fourx.core.ledger import DESTRUCTION_ACCOUNT_ID, ISSUANCE_ACCOUNT_ID
from fourx.core.tunables import Tunables
from fourx.schema.events import Event, LedgerEntryRecorded, OrderFilled, Trade
from fourx.schema.ledger import Reason
from fourx.schema.market import NOMBRE_DE_MINERAIS, Holder
from fourx.schema.orders import Side
from fourx.server.tunables_loader import load_tunables
from fourx.tools.economy import MOTIFS, window_stats
from fourx.tools.ranges import FENETRE, POUR_MILLE, idle_threshold_ticks
from fourx.tools.segments import IncompleteRun, code_rules_version, read_events

HORS_MASSE = (ISSUANCE_ACCOUNT_ID, DESTRUCTION_ACCOUNT_ID)
SEQUESTRE = (Reason.ORDER_ESCROW, Reason.ESCROW_RELEASE)


def _prix_par_minerai(
    derniers: dict[tuple[int, int], int], minerais: Sequence[int]
) -> dict[int, tuple[int, int]]:
    """Par minerai, (somme des derniers prix de chaque station, nombre de stations), pour ceux
    qui ont au moins une exécution."""
    resultat: dict[int, tuple[int, int]] = {}
    for (_, item_id), prix in sorted(derniers.items()):
        if item_id in minerais:
            somme, nombre = resultat.get(item_id, (0, 0))
            resultat[item_id] = (somme + prix, nombre + 1)
    return resultat


class WindowMetrics(msgspec.Struct, frozen=True):
    """Les métriques d'une fenêtre, ou de la partie entière ; `None` si non mesurable."""

    first_tick: int
    money_supply: int
    money_supply_growth: int
    issued_by_reason: tuple[int, ...]
    destroyed_by_reason: tuple[int, ...]
    destruction_tax_gap: int
    price_index: int | None
    velocity: int | None
    idle_share: int | None
    inequality: int | None


class Metrics(msgspec.Struct, frozen=True):
    windows: tuple[WindowMetrics, ...]
    whole: WindowMetrics


def rapport(numerateur: int, denominateur: int) -> int | None:
    """1000 × numérateur ÷ dénominateur, ou `None` si le dénominateur est nul."""
    if denominateur == 0:
        return None
    return POUR_MILLE * numerateur // denominateur


def gini(soldes: Sequence[int]) -> int | None:
    """Σᵢ Σⱼ |xᵢ − xⱼ| × 1000 ÷ (2 × n × Σ x) ; `None` sans portefeuille ou sans argent."""
    total = sum(soldes)
    if not soldes or total == 0:
        return None
    ecarts = sum(abs(x - y) for x in soldes for y in soldes)
    return ecarts * POUR_MILLE // (2 * len(soldes) * total)


def produit(valeurs: Iterable[int]) -> int:
    resultat = 1
    for valeur in valeurs:
        resultat *= valeur
    return resultat


def indice(
    derniers: dict[int, tuple[int, int]], base: dict[int, tuple[int, int]], minerais: Sequence[int]
) -> int:
    """1000 × Π qb × Σₘ (Pₘ × Qₘ) ÷ (Π q × Σₘ (PBₘ × QBₘ)), une seule division finale ;
    `derniers` et `base` donnent, par minerai, (paiements bruts, quantités)."""
    q = {m: derniers[m][1] for m in minerais}
    qb = {m: base[m][1] for m in minerais}
    somme = sum(derniers[m][0] * produit(q[a] for a in minerais if a != m) for m in minerais)
    somme_base = sum(base[m][0] * produit(qb[a] for a in minerais if a != m) for m in minerais)
    return POUR_MILLE * produit(qb.values()) * somme // (produit(q.values()) * somme_base)


def compute(events: Iterable[Event], tunables: Tunables, same_rules: bool) -> Metrics:
    """Les métriques par fenêtre et sur la partie entière (Technical Plan, point 4)."""
    evenements = sorted(events, key=lambda e: (e.tick, e.seq))
    fenetres = window_stats(evenements, FENETRE)
    minerais = range(1, NOMBRE_DE_MINERAIS + 1)
    sorties: dict[int, int] = {}
    attendues: dict[int, int] = {}  # taxes, achats aux stations et frais, par fenêtre
    soldes: dict[int, int] = {}
    sequestres: set[int] = set()
    derniere_ecriture: dict[int, int] = {}
    curseur = 0
    derniers_prix: dict[tuple[int, int], int] = {}
    base: dict[int, tuple[int, int]] | None = None
    sortie: list[WindowMetrics] = []
    for rang, stats in enumerate(fenetres):
        fin = stats.first_tick + FENETRE - 1
        while curseur < len(evenements) and evenements[curseur].tick <= fin:
            evenement = evenements[curseur]
            curseur += 1
            charge = evenement.payload
            if isinstance(charge, OrderFilled):
                if charge.side is Side.SELL:
                    attendues[rang] = attendues.get(rang, 0) + charge.tax
                elif charge.counterparty is Holder.STATION:
                    attendues[rang] = attendues.get(rang, 0) + charge.payment
            elif isinstance(charge, Trade):
                derniers_prix[(charge.station_id, charge.item_id)] = charge.price
            elif isinstance(charge, LedgerEntryRecorded):
                entree = charge.entry
                if entree.reason is Reason.ORDER_FEE:
                    attendues[rang] = attendues.get(rang, 0) + entree.amount
                if entree.reason is Reason.ORDER_ESCROW:
                    sequestres.add(entree.credit_account_id)
                elif entree.reason is Reason.ESCROW_RELEASE:
                    sequestres.add(entree.debit_account_id)
                for compte, signe in ((entree.debit_account_id, -1), (entree.credit_account_id, 1)):
                    if compte not in HORS_MASSE:
                        soldes[compte] = soldes.get(compte, 0) + signe * entree.amount
                        derniere_ecriture[compte] = evenement.tick
                if entree.debit_account_id not in HORS_MASSE and entree.reason not in SEQUESTRE:
                    sorties[rang] = sorties.get(rang, 0) + entree.amount
        par_minerai = _prix_par_minerai(derniers_prix, minerais)
        if base is None and all(m in par_minerai for m in minerais):
            base = par_minerai
        portefeuilles = [c for c in sorted(soldes) if c not in sequestres]
        masse = stats.money_supply_end
        inactifs = sum(
            soldes[c] for c in portefeuilles if fin - derniere_ecriture[c] > idle_threshold_ticks
        )
        sortie.append(
            WindowMetrics(
                first_tick=stats.first_tick,
                money_supply=masse,
                money_supply_growth=stats.money_supply_growth,
                issued_by_reason=stats.issued_by_reason,
                destroyed_by_reason=stats.destroyed_by_reason,
                destruction_tax_gap=sum(stats.destroyed_by_reason) - attendues.get(rang, 0),
                price_index=(
                    indice(par_minerai, base, minerais) if same_rules and base is not None else None
                ),
                velocity=rapport(sorties.get(rang, 0), masse),
                idle_share=rapport(inactifs, masse),
                inequality=gini([soldes[c] for c in portefeuilles]),
            )
        )
    masse_finale = sortie[-1].money_supply if sortie else 0
    derniere = sortie[-1] if sortie else None
    entiere = WindowMetrics(
        first_tick=1,
        money_supply=masse_finale,
        money_supply_growth=sum(f.money_supply_growth for f in sortie),
        issued_by_reason=tuple(
            sum(f.issued_by_reason[i] for f in sortie) for i in range(len(MOTIFS))
        ),
        destroyed_by_reason=tuple(
            sum(f.destroyed_by_reason[i] for f in sortie) for i in range(len(MOTIFS))
        ),
        destruction_tax_gap=sum(f.destruction_tax_gap for f in sortie),
        price_index=derniere.price_index if derniere else None,
        velocity=rapport(sum(sorties.values()), masse_finale),
        idle_share=derniere.idle_share if derniere else None,
        inequality=derniere.inequality if derniere else None,
    )
    return Metrics(windows=tuple(sortie), whole=entiere)


def run_metrics(run_dir: Path) -> Metrics:
    """Les métriques d'un dossier de partie, sur les réglages de `tunables.toml` ; `same_rules`
    est vrai si toutes les `rules_version` des événements sont celle du code."""
    evenements = read_events(run_dir)
    code = code_rules_version()
    return compute(evenements, load_tunables(), all(e.rules_version == code for e in evenements))


def texte(valeur: int | None, unite: str = "") -> str:
    return "non mesurable" if valeur is None else f"{valeur}{unite}"


def ligne(nom: str, m: WindowMetrics) -> str:
    emis = ", ".join(f"{r.value} {m.issued_by_reason[i]}" for i, r in enumerate(MOTIFS))
    detruit = ", ".join(f"{r.value} {m.destroyed_by_reason[i]}" for i, r in enumerate(MOTIFS))
    return (
        f"{nom} : masse monétaire {m.money_supply} (croissance {m.money_supply_growth}) ; "
        f"émission {emis} ; destruction {detruit} ; "
        f"écart destruction-taxes {m.destruction_tax_gap} ; "
        f"indice de prix {texte(m.price_index, ' ‰')} ; "
        f"vitesse {texte(m.velocity, ' ‰')} ; "
        f"argent inactif {texte(m.idle_share, ' ‰')} ; "
        f"inégalité {texte(m.inequality, ' ‰')}"
    )


def principal(arguments: Sequence[str]) -> int:
    if len(arguments) != 1:
        print("usage : python -m fourx.tools.metrics <dossier de partie>", file=sys.stderr)
        return 2
    try:
        metriques = run_metrics(Path(arguments[0]))
    except IncompleteRun as erreur:
        print(f"partie non lisible : {erreur.state.value}", file=sys.stderr)
        return 1
    for f in metriques.windows:
        print(ligne(f"fenêtre {f.first_tick}-{f.first_tick + FENETRE - 1}", f))
    print(ligne("partie entière", metriques.whole))
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
