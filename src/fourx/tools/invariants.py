"""Le vérificateur des invariants de la partie générée (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 5 et 13 ; plan détaillé, point 8).

Les trois invariants du niveau 1, §4 :
1. la somme de tous les comptes vaut zéro (partie double) ;
2. la masse monétaire d'un tick est celle du tick précédent, plus l'émission du tick, moins la
   destruction du tick ; au titre de cet invariant, les compteurs cumulés du registre
   (`issued_by_reason`, `destroyed_by_reason`) augmentent du montant des écritures d'émission et
   de destruction du tick ;
3. les biens se conservent (ADR 0011, modifiée par l'ADR 0015) : aucune quantité négative, et,
   pour chaque objet, le stock de départ (soutes, stations, hangars et ordres de vente), plus
   l'extrait (minages finis et en cours), est égal à ce qui est en soute, dans les stations, dans
   les hangars et bloqué dans les ordres de vente, plus le consommé (totaux depuis le début de la
   partie).

Le séquestre est vérifié ordre par ordre (ADR 0015) : celui d'un ordre d'achat égale ce que
demande sa quantité restante, celui d'un ordre de vente est nul, et le compte de séquestre de
chaque acteur porte la somme des séquestres de ses ordres ; une violation de l'invariant 2.

`InvariantChecker` est créé sur l'état initial ; `check(before, after, events)` reçoit l'état
avant et après un tick et les événements du tick, et rend les violations trouvées.
"""

from collections.abc import Iterable
from pathlib import Path

import msgspec
import msgspec.json

from fourx.core.ledger import money_supply
from fourx.core.state import State
from fourx.schema.events import Event, MiningEnded, MiningStarted, StationConsumed
from fourx.schema.ledger import AccountKind
from fourx.schema.market import escrow_amount
from fourx.schema.orders import Side

FICHIER = "invariants.jsonl"
COMPTEUR_D_EMISSION = "compteur d'émission et écritures du tick différents"
COMPTEUR_DE_DESTRUCTION = "compteur de destruction et écritures du tick différents"


class Violation(msgspec.Struct, frozen=True):
    """Une violation : le numéro de l'invariant (1, 2 ou 3), le tick, et le détail en français."""

    invariant: int
    tick: int
    detail: str


def possede(state: State) -> list[int]:
    """Par objet, la quantité en soute, dans les stations, dans les hangars et bloquée dans les
    ordres de vente."""
    tables = (
        [v.cargo for v in state.ships]
        + [s.stocks for s in state.stations]
        + [h.quantities for h in state.hangars]
    )
    resultat = [sum(quantites) for quantites in zip(*tables, strict=True)]
    for ordre in state.open_orders:
        if ordre.side is Side.SELL:
            resultat[ordre.item_id - 1] += ordre.remaining
    return resultat


def ecarts_de_sequestre(state: State) -> list[str]:
    """Les écarts du séquestre, ordre par ordre puis compte par compte."""
    ecarts: list[str] = []
    par_acteur: dict[int, int] = {}
    for ordre in state.open_orders:
        attendu = escrow_amount(ordre.remaining, ordre.limit_price) if ordre.side is Side.BUY else 0
        if ordre.escrow != attendu:
            ecarts.append(f"séquestre {ordre.escrow} de l'ordre {ordre.id} au lieu de {attendu}")
        par_acteur[ordre.actor_id] = par_acteur.get(ordre.actor_id, 0) + ordre.escrow
    for compte in state.ledger.accounts:
        if compte.kind is AccountKind.ESCROW and compte.owner_id is not None:
            attendu = par_acteur.get(compte.owner_id, 0)
            if compte.balance != attendu:
                ecarts.append(
                    f"compte de séquestre {compte.id} à {compte.balance} au lieu de {attendu}"
                )
    return ecarts


class InvariantChecker:
    def __init__(self, initial: State) -> None:
        self._depart = possede(initial)
        self._extrait = [0] * len(self._depart)
        self._consomme = [0] * len(self._depart)

    def check(self, before: State, after: State, events: Iterable[Event]) -> tuple[Violation, ...]:
        tick = after.tick
        violations: list[Violation] = []
        comptes = after.ledger.accounts
        total = sum(c.balance for c in comptes)
        if total != 0:
            violations.append(Violation(1, tick, f"somme des comptes {total} au lieu de 0"))
        emission = {c.id for c in comptes if c.kind is AccountKind.ISSUANCE}
        destruction = {c.id for c in comptes if c.kind is AccountKind.DESTRUCTION}
        ecritures = after.ledger.tick_entries
        emis = sum(e.amount for e in ecritures if e.debit_account_id in emission)
        detruit = sum(e.amount for e in ecritures if e.credit_account_id in destruction)
        compteur_emis = sum(after.ledger.issued_by_reason) - sum(before.ledger.issued_by_reason)
        compteur_detruit = sum(after.ledger.destroyed_by_reason) - sum(
            before.ledger.destroyed_by_reason
        )
        if compteur_emis != emis:
            violations.append(Violation(2, tick, COMPTEUR_D_EMISSION))
        if compteur_detruit != detruit:
            violations.append(Violation(2, tick, COMPTEUR_DE_DESTRUCTION))
        masse = money_supply(after.ledger)
        attendue = money_supply(before.ledger) + emis - detruit
        if masse != attendue:
            violations.append(Violation(2, tick, f"masse monétaire {masse} au lieu de {attendue}"))
        violations.extend(Violation(2, tick, e) for e in ecarts_de_sequestre(after))
        for hangar in after.hangars:
            if any(q < 0 for q in hangar.quantities):
                violations.append(
                    Violation(
                        3,
                        tick,
                        f"hangar négatif de l'acteur {hangar.actor_id}, "
                        f"station {hangar.station_id}",
                    )
                )
        for vaisseau in after.ships:
            if any(q < 0 for q in vaisseau.cargo):
                violations.append(Violation(3, tick, f"soute négative du vaisseau {vaisseau.id}"))
        for gisement in after.deposits:
            if gisement.stock < 0:
                violations.append(Violation(3, tick, f"stock négatif du gisement {gisement.id}"))
        for station in after.stations:
            if any(q < 0 for q in station.stocks):
                violations.append(Violation(3, tick, f"stock négatif de la station {station.id}"))
        # Le minerai d'une fin de minage est celui du minage commencé dans ce tick, sinon celui de
        # l'état précédent.
        en_minage = {v.id: v.mining_ore_id for v in before.ships if v.mining_ore_id is not None}
        for event in events:
            charge = event.payload
            if isinstance(charge, MiningStarted):
                en_minage[charge.ship_id] = charge.ore_id
            elif isinstance(charge, MiningEnded):
                self._extrait[en_minage[charge.ship_id] - 1] += charge.quantity
            elif isinstance(charge, StationConsumed):
                self._consomme[charge.item_id - 1] += charge.quantity
        en_cours = [0] * len(self._depart)
        for vaisseau in after.ships:
            if vaisseau.mining_ore_id is not None:
                en_cours[vaisseau.mining_ore_id - 1] += vaisseau.mined_since_start
        for rang, present in enumerate(possede(after)):
            entre = self._depart[rang] + self._extrait[rang] + en_cours[rang]
            garde = present + self._consomme[rang]
            if entre != garde:
                violations.append(
                    Violation(
                        3,
                        tick,
                        f"biens non conservés, objet {rang + 1} : {entre} au départ et extraits, "
                        f"{garde} en soute, en station, en hangar, en ordre de vente et consommés",
                    )
                )
        return tuple(violations)


def read_violations(run_dir: Path) -> tuple[Violation, ...] | None:
    """Les violations écrites dans `invariants.jsonl` ; `None` si le fichier manque (invariants
    non vérifiables, Technical Plan, point 5)."""
    chemin = run_dir / FICHIER
    if not chemin.is_file():
        return None
    decodeur = msgspec.json.Decoder(Violation)
    return tuple(decodeur.decode(ligne) for ligne in chemin.read_bytes().splitlines() if ligne)


def write_violations(run_dir: Path, violations: Iterable[Violation]) -> None:
    """Écrit `invariants.jsonl` : une ligne par violation, fichier vide s'il n'y en a pas."""
    encodeur = msgspec.json.Encoder()
    (run_dir / FICHIER).write_bytes(b"".join(encodeur.encode(v) + b"\n" for v in violations))
