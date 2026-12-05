"""Tests de l'historique des prix (docs/designs/niveau-2-j1-commerce.md, plan détaillé,
« Interfaces » et point 8). Le prix vaut 150 % du prix de base sans stock, 100 % à 8000 et 50 %
à 16000."""

import msgspec
import pytest

from fourx.clients.price_history import Period, PriceHistory, Slice
from fourx.schema.actors import ActorKind
from fourx.schema.events import Event, Payload, StationConsumed
from fourx.schema.observation import Observation
from fourx.schema.visibility import Visibility
from tests.aide_observation import ACTEUR
from tests.clients.test_market import marche


def consommation(station_id: int, item_id: int, quantite: int) -> Event:
    charge: Payload = StationConsumed(station_id=station_id, item_id=item_id, quantity=quantite)
    return Event(
        tick=1,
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


def au_tick(tick: int, stock: int, *evenements: Event) -> Observation:
    """station_1 a `stock` ore_a ; station_2 garde 16000 ore_a."""
    return msgspec.structs.replace(marche(((stock, 0), (16_000, 0))), tick=tick, events=evenements)


def test_une_tranche_garde_le_premier_le_plus_haut_le_plus_bas_et_le_dernier() -> None:
    suivi = PriceHistory()
    for tick, stock in ((1, 8000), (2, 0), (3, 16_000), (4, 4000)):
        suivi.record(au_tick(tick, stock))
    assert suivi.slices(1, 1, Period.DAY) == (Slice(1000, 1500, 500, 1250, 16_000),)
    assert suivi.slices(2, 1, Period.WEEK) == (Slice(1000, 1000, 1000, 1000, 0),)
    assert suivi.slices(1, 2, Period.DAY) == (Slice(2250, 2250, 2250, 2250, 0),)
    assert suivi.slices(9, 1, Period.DAY) == ()


def test_les_tranches_d_un_jour_et_d_une_semaine() -> None:
    suivi = PriceHistory()
    for tick in (100, 101, 600, 601):
        suivi.record(au_tick(tick, 8000))
    assert len(suivi.slices(1, 1, Period.DAY)) == 4  # 1 à 100, 101 à 200, 501 à 600, 601 à 700
    assert len(suivi.slices(1, 1, Period.WEEK)) == 2  # 1 à 600, 601 à 1200
    long = PriceHistory()
    for tick in range(1, 300 * 100 + 1, 50):
        long.record(au_tick(tick, 8000))
    assert len(long.slices(1, 1, Period.DAY)) == 288


def test_les_livraisons_corrigees_de_la_consommation() -> None:
    suivi = PriceHistory()
    suivi.record(au_tick(1, 1000))
    suivi.record(au_tick(2, 1500))  # 500 livrées
    suivi.record(au_tick(3, 1460, consommation(1, 1, 40)))  # consommation seule
    suivi.record(au_tick(4, 1660, consommation(1, 1, 40), consommation(2, 1, 9)))  # 240 livrées
    suivi.record(au_tick(5, 1600))  # un achat : rien de livré
    assert [t.delivered for t in suivi.slices(1, 1, Period.DAY)] == [740]


def test_la_semaine_s_ouvre_apres_un_jour_d_historique() -> None:
    suivi = PriceHistory()
    assert not suivi.week_available()
    for tick in range(1, 28_801, 600):
        suivi.record(au_tick(tick, 8000))
    assert not suivi.week_available()  # 48 tranches de 600 ticks : un jour tout juste
    suivi.record(au_tick(28_801, 8000))
    assert suivi.week_available()


def test_une_nouvelle_tranche_et_des_stocks_mal_formes() -> None:
    suivi = PriceHistory()
    suivi.record(au_tick(1, 8000))
    assert suivi.slices(1, 1, Period.DAY) == (Slice(1000, 1000, 1000, 1000, 0),)
    observation = au_tick(2, 8000)
    station = msgspec.structs.replace(observation.stations[0], stocks=(8000,))
    with pytest.raises(ValueError):
        suivi.record(msgspec.structs.replace(observation, stations=(station,)))


def test_la_semaine_compte_les_tranches_d_une_semaine() -> None:
    suivi = PriceHistory()
    for tick in range(1, 5001, 100):  # 50 tranches d'un jour, 9 d'une semaine
        suivi.record(au_tick(tick, 8000))
    assert not suivi.week_available()
