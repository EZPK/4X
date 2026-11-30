"""Le vérificateur des invariants de la partie générée (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 5 et 13 ; plan détaillé, point 8).

Les trois invariants du niveau 1, §4 :
1. la somme de tous les comptes vaut zéro (partie double) ;
2. la masse monétaire d'un tick est celle du tick précédent, plus l'émission du tick, moins la
   destruction du tick ; au titre de cet invariant, les compteurs cumulés du registre
   (`issued_by_reason`, `destroyed_by_reason`) augmentent du montant des écritures d'émission et
   de destruction du tick ;
3. les biens se conservent : aucune quantité négative, et la soute initiale, plus le minerai des
   fins de minage, plus le minerai des minages en cours, est égale à la soute actuelle plus le
   minerai vendu (totaux cumulés depuis le début de la partie).

`InvariantChecker` est créé sur l'état initial ; `check(before, after, events)` reçoit l'état
avant et après un tick et les événements du tick, et rend les violations trouvées.
"""

from collections.abc import Iterable
from pathlib import Path

import msgspec
import msgspec.json

from fourx.core.ledger import money_supply
from fourx.core.state import State
from fourx.schema.actors import Activity
from fourx.schema.events import Event, MiningEnded, Sale
from fourx.schema.ledger import AccountKind

FICHIER = "invariants.jsonl"
COMPTEUR_D_EMISSION = "compteur d'émission et écritures du tick différents"
COMPTEUR_DE_DESTRUCTION = "compteur de destruction et écritures du tick différents"


class Violation(msgspec.Struct, frozen=True):
    """Une violation : le numéro de l'invariant (1, 2 ou 3), le tick, et le détail en français."""

    invariant: int
    tick: int
    detail: str


class InvariantChecker:
    def __init__(self, initial: State) -> None:
        self._soute_initiale = sum(sum(v.cargo) for v in initial.ships)
        self._fins_de_minage = 0
        self._vendu = 0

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
        for vaisseau in after.ships:
            if any(q < 0 for q in vaisseau.cargo):
                violations.append(Violation(3, tick, f"soute négative du vaisseau {vaisseau.id}"))
        for gisement in after.deposits:
            if gisement.stock < 0:
                violations.append(Violation(3, tick, f"stock négatif du gisement {gisement.id}"))
        for event in events:
            if isinstance(event.payload, MiningEnded):
                self._fins_de_minage += event.payload.quantity
            elif isinstance(event.payload, Sale):
                self._vendu += event.payload.quantity
        en_cours = sum(v.mined_since_start for v in after.ships if v.activity is Activity.MINING)
        extrait = self._soute_initiale + self._fins_de_minage + en_cours
        garde = sum(sum(v.cargo) for v in after.ships) + self._vendu
        if extrait != garde:
            violations.append(
                Violation(
                    3,
                    tick,
                    f"biens non conservés : {extrait} en soute initiale et extraits, "
                    f"{garde} en soute et vendus",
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
