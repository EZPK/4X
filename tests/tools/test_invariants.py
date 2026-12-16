"""Tests du vérificateur des invariants (docs/designs/niveau-2-m2-observabilite.md, Technical
Plan, point 5 ; plan détaillé, point 8). Les états sont construits avec `tests/aide_monde.py`."""

from pathlib import Path

import msgspec.structs
import pytest

from fourx.core.ledger import Account
from fourx.core.state import Hangar, State
from fourx.core.step import step
from fourx.schema.events import Event, MiningEnded, OrderFilled, StationConsumed
from fourx.schema.ledger import AccountKind
from fourx.schema.orders import Mine, Move, Side
from fourx.tools.invariants import (
    COMPTEUR_D_EMISSION,
    COMPTEUR_DE_DESTRUCTION,
    InvariantChecker,
    Violation,
    possede,
    read_violations,
)
from tests.aide_monde import GRAINE, REGLAGES, monde, ordre, station, vaisseau, vente
from tests.core.aide_marche import en_file


def partie() -> list[tuple[State, State, tuple[Event, ...]]]:
    """Le vaisseau 1 vend sa soute à la station ; le vaisseau 2 va miner ore_a. Chaque élément :
    (avant, après, événements du tick)."""
    etat = monde((vaisseau(1, 1, system=1, cargo=(30, 0), docked=1), vaisseau(2, 2, system=1)))
    ordres = {
        0: lambda e: (ordre(e, 1, 1, vente(1, 1, 30)),),
        1: lambda e: (ordre(e, 2, 1, Move(ship_id=2, target_system_id=2)),),
        8: lambda e: (ordre(e, 2, 2, Mine(ship_id=2, ore_id=1)),),
    }
    ticks = []
    for numero in range(60):
        soumis = ordres[numero](etat) if numero in ordres else ()
        apres, evenements = step(etat, soumis, GRAINE, REGLAGES)
        ticks.append((etat, apres, evenements))
        etat = apres
    return ticks


def test_aucune_violation_sur_une_partie_correcte() -> None:
    ticks = partie()
    verificateur = InvariantChecker(ticks[0][0])
    for avant, apres, evenements in ticks:
        assert verificateur.check(avant, apres, evenements) == (), apres.tick
    assert any(isinstance(e.payload, OrderFilled) for _, _, ev in ticks for e in ev)
    assert any(isinstance(e.payload, MiningEnded) for _, _, ev in ticks for e in ev)
    assert any(v.mined_since_start > 0 for _, apres, _ in ticks for v in apres.ships)


def premier_tick() -> tuple[InvariantChecker, State, State, tuple[Event, ...]]:
    avant, apres, evenements = partie()[0]
    return InvariantChecker(avant), avant, apres, evenements


def avec_registre(etat: State, **champs: object) -> State:
    return msgspec.structs.replace(etat, ledger=msgspec.structs.replace(etat.ledger, **champs))


def test_partie_double() -> None:
    verificateur, avant, apres, evenements = premier_tick()
    portefeuille = apres.ledger.accounts[2]
    comptes = list(apres.ledger.accounts)
    comptes[2] = msgspec.structs.replace(portefeuille, balance=portefeuille.balance + 5)
    faux = avec_registre(apres, accounts=tuple(comptes))
    violations = verificateur.check(avant, faux, evenements)
    assert violations[0] == Violation(1, 1, "somme des comptes 5 au lieu de 0")
    assert (
        Violation(
            2, 1, f"masse monétaire {portefeuille.balance + 5} au lieu de {portefeuille.balance}"
        )
        in violations
    )


def test_compteur_de_destruction_augmente_sans_ecriture() -> None:
    verificateur, avant, apres, evenements = premier_tick()
    detruit = (apres.ledger.destroyed_by_reason[0] + 1, *apres.ledger.destroyed_by_reason[1:])
    faux = avec_registre(apres, destroyed_by_reason=detruit)
    assert verificateur.check(avant, faux, evenements) == (
        Violation(2, 1, "compteur de destruction et écritures du tick différents"),
    )
    assert COMPTEUR_DE_DESTRUCTION == "compteur de destruction et écritures du tick différents"


def test_compteur_d_emission_augmente_sans_ecriture() -> None:
    verificateur, avant, apres, evenements = premier_tick()
    emis = (apres.ledger.issued_by_reason[0] + 1, *apres.ledger.issued_by_reason[1:])
    faux = avec_registre(apres, issued_by_reason=emis)
    assert verificateur.check(avant, faux, evenements) == (Violation(2, 1, COMPTEUR_D_EMISSION),)
    assert COMPTEUR_D_EMISSION == "compteur d'émission et écritures du tick différents"


def test_masse_monetaire_sans_ecriture() -> None:
    """Un portefeuille et le compte d'émission changent ensemble : la somme reste nulle, mais
    la masse ne suit plus les écritures du tick."""
    verificateur, avant, apres, evenements = premier_tick()
    comptes = list(apres.ledger.accounts)
    comptes[0] = msgspec.structs.replace(comptes[0], balance=comptes[0].balance - 7)
    comptes[2] = msgspec.structs.replace(comptes[2], balance=comptes[2].balance + 7)
    faux = avec_registre(apres, accounts=tuple(comptes))
    masse = sum(c.balance for c in comptes[2:])
    assert verificateur.check(avant, faux, evenements) == (
        Violation(2, 1, f"masse monétaire {masse} au lieu de {masse - 7}"),
    )


def test_soute_et_stock_negatifs() -> None:
    verificateur, avant, apres, evenements = premier_tick()
    vaisseaux = list(apres.ships)
    vaisseaux[1] = msgspec.structs.replace(vaisseaux[1], cargo=(-1, 1))
    gisements = list(apres.deposits)
    gisements[1] = msgspec.structs.replace(gisements[1], stock=-3)
    stations = (msgspec.structs.replace(apres.stations[0], stocks=(30, -2)),)
    faux = msgspec.structs.replace(
        apres, ships=tuple(vaisseaux), deposits=tuple(gisements), stations=stations
    )
    assert verificateur.check(avant, faux, evenements) == (
        Violation(3, 1, "soute négative du vaisseau 2"),
        Violation(3, 1, "stock négatif du gisement 2"),
        Violation(3, 1, "stock négatif de la station 1"),
        Violation(
            3,
            1,
            "biens non conservés, objet 1 : 30 au départ et extraits, "
            "29 en soute, en station, en hangar, en ordre de vente et consommés",
        ),
        Violation(
            3,
            1,
            "biens non conservés, objet 2 : 0 au départ et extraits, "
            "-1 en soute, en station, en hangar, en ordre de vente et consommés",
        ),
    )


def test_biens_non_conserves() -> None:
    verificateur, avant, apres, evenements = premier_tick()
    vaisseaux = list(apres.ships)
    vaisseaux[1] = msgspec.structs.replace(vaisseaux[1], cargo=(4, 0))
    faux = msgspec.structs.replace(apres, ships=tuple(vaisseaux))
    assert verificateur.check(avant, faux, evenements) == (
        Violation(
            3,
            1,
            "biens non conservés, objet 1 : 30 au départ et extraits, "
            "34 en soute, en station, en hangar, en ordre de vente et consommés",
        ),
    )


def test_les_totaux_de_l_invariant_3_sont_cumules() -> None:
    """Sans le minerai extrait aux ticks précédents, la conservation ne tiendrait pas au suivant."""
    ticks = partie()
    fin = next(
        i
        for i, (_, _, ev) in enumerate(ticks)
        if any(isinstance(e.payload, MiningEnded) for e in ev)
    )
    verificateur = InvariantChecker(ticks[0][0])
    for avant, apres, evenements in ticks[: fin + 2]:
        assert verificateur.check(avant, apres, evenements) == ()
    avant, apres, _ = ticks[fin + 1]
    assert InvariantChecker(ticks[0][0]).check(avant, apres, ())[0].invariant == 3


def test_la_consommation_des_stations_est_comptee() -> None:
    """Une station qui consomme : la conservation tient avec ses événements, pas sans."""
    reglages = msgspec.structs.replace(REGLAGES, consumption_bp=2000, consumption_ticks=1)
    avant = monde((vaisseau(1, 1, system=1),), reglages=reglages)
    avant = msgspec.structs.replace(avant, stations=(station(1, 1, (100, 0)),))
    apres, evenements = step(avant, (), GRAINE, reglages)
    assert [e.payload for e in evenements] == [
        StationConsumed(station_id=1, item_id=1, quantity=20)
    ]
    assert InvariantChecker(avant).check(avant, apres, evenements) == ()
    assert InvariantChecker(avant).check(avant, apres, ())[0].invariant == 3


def test_un_minage_commence_et_fini_dans_le_meme_tick() -> None:
    """Le minerai vient du début de minage : l'état précédent n'en a pas."""
    avant = monde((vaisseau(1, 1, system=3, cargo=(95, 0)),))
    apres, evenements = step(
        avant, (ordre(avant, 1, 1, Mine(ship_id=1, ore_id=2)),), GRAINE, REGLAGES
    )
    assert apres.ships[0].cargo == (95, 5)
    assert MiningEnded(ship_id=1, quantity=5) in [e.payload for e in evenements]
    assert InvariantChecker(avant).check(avant, apres, evenements) == ()


def test_des_tables_d_objets_de_longueurs_differentes_sont_refusees() -> None:
    etat = monde((vaisseau(1, 1, system=1, cargo=(4, 5)),))
    assert possede(etat) == [4, 5]
    with pytest.raises(ValueError, match="zip"):
        possede(msgspec.structs.replace(etat, stations=(station(1, 1, (0,)),)))


def test_read_violations(tmp_path: Path) -> None:
    assert read_violations(tmp_path) is None
    (tmp_path / "invariants.jsonl").write_bytes(b"")
    assert read_violations(tmp_path) == ()
    (tmp_path / "invariants.jsonl").write_bytes(
        b'{"invariant": 2, "tick": 1234, "detail": "x"}\n\n'
        b'{"invariant": 3, "tick": 9, "detail": "y"}\n'
    )
    assert read_violations(tmp_path) == (Violation(2, 1234, "x"), Violation(3, 9, "y"))


def test_sequestre_d_un_ordre_et_de_son_compte() -> None:
    verificateur, avant, apres, evenements = premier_tick()
    achat = msgspec.structs.replace(en_file(1, 1, Side.BUY, 1000, 10), escrow=50)
    compte = Account(id=5, kind=AccountKind.ESCROW, owner_id=1, balance=0)
    faux = avec_registre(apres, accounts=(*apres.ledger.accounts, compte))
    faux = msgspec.structs.replace(faux, open_orders=(achat,))
    assert verificateur.check(avant, faux, evenements) == (
        Violation(2, 1, "séquestre 50 de l'ordre 1 au lieu de 100"),
        Violation(2, 1, "compte de séquestre 5 à 0 au lieu de 50"),
    )


def test_hangar_negatif() -> None:
    verificateur, avant, apres, evenements = premier_tick()
    faux = msgspec.structs.replace(
        apres, hangars=(Hangar(actor_id=1, station_id=1, quantities=(-1, 0)),)
    )
    assert verificateur.check(avant, faux, evenements)[0] == Violation(
        3, 1, "hangar négatif de l'acteur 1, station 1"
    )
