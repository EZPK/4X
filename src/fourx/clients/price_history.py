"""L'historique des prix, construit par le client à partir de chaque observation.

Document : docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces » et point 8.
"""

import enum
from collections import deque
from dataclasses import dataclass

from fourx.schema.events import StationConsumed
from fourx.schema.market import posted_price
from fourx.schema.observation import Observation


class Period(enum.Enum):
    """Une période affichée : la durée d'une tranche, en ticks, et le nombre de tranches."""

    DAY = (100, 288)
    WEEK = (600, 336)


@dataclass(frozen=True)
class Slice:
    """Une tranche : premier prix, plus haut, plus bas, dernier (centièmes), quantité livrée."""

    first: int
    high: int
    low: int
    last: int
    delivered: int


class PriceHistory:
    def __init__(self) -> None:
        # (station, objet, période) → tranches (numéro, tranche), la plus récente à la fin.
        self._tranches: dict[tuple[int, int, Period], deque[tuple[int, Slice]]] = {}
        self._stocks: dict[tuple[int, int], int] = {}

    def record(self, observation: Observation) -> None:
        publics = observation.public_tunables
        consomme = {
            (e.payload.station_id, e.payload.item_id): e.payload.quantity
            for e in observation.events
            if isinstance(e.payload, StationConsumed)
        }
        for s in observation.stations:
            for item_id, (objet, stock) in enumerate(
                zip(publics.items, s.stocks, strict=True), start=1
            ):
                cle = (s.id, item_id)
                prix = posted_price(objet.base_prices[s.id - 1], stock, publics.price_rules)
                variation = stock - self._stocks.get(cle, stock) + consomme.get(cle, 0)
                self._stocks[cle] = stock
                for periode in Period:
                    self._ajouter((*cle, periode), observation.tick, prix, max(0, variation))

    def _ajouter(self, cle: tuple[int, int, Period], tick: int, prix: int, livre: int) -> None:
        duree, nombre = cle[2].value
        tranches = self._tranches.setdefault(cle, deque(maxlen=nombre))
        numero = (tick - 1) // duree
        if tranches and tranches[-1][0] == numero:
            t = tranches.pop()[1]
            nouvelle = Slice(
                t.first, max(t.high, prix), min(t.low, prix), prix, t.delivered + livre
            )
        else:
            nouvelle = Slice(prix, prix, prix, prix, livre)
        tranches.append((numero, nouvelle))

    def week_available(self) -> bool:
        """Vrai si l'historique couvre plus d'un jour."""
        jour = Period.DAY.value[0] * Period.DAY.value[1]
        semaines = (t for cle, t in self._tranches.items() if cle[2] is Period.WEEK)
        return any(len(t) * Period.WEEK.value[0] > jour for t in semaines)

    def slices(self, station_id: int, item_id: int, period: Period) -> tuple[Slice, ...]:
        return tuple(t for _, t in self._tranches.get((station_id, item_id, period), ()))
