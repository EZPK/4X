"""L'historique des prix, construit par le client à partir des exécutions (`Trade`) de chaque
observation.

Document : docs/designs/niveau-2-j1-commerce.md, plan détaillé, « Interfaces » (amendement 1) et
point 8 octies. Une tranche où des échanges ont eu lieu porte leurs prix et leur quantité. Une
tranche sans échange reste plate au dernier prix échangé dans la station ; avant tout échange, au
prix affiché par la station.
"""

import enum
from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass

from fourx.schema.events import Trade
from fourx.schema.market import posted_price
from fourx.schema.observation import Observation


class Period(enum.Enum):
    """Une période affichée : la durée d'une tranche, en ticks, et le nombre de tranches."""

    DAY = (100, 288)
    WEEK = (600, 336)


@dataclass(frozen=True)
class Slice:
    """Une tranche : premier prix, plus haut, plus bas, dernier (centièmes), quantité échangée."""

    first: int
    high: int
    low: int
    last: int
    traded: int


class PriceHistory:
    def __init__(self) -> None:
        # (station, objet, période) → tranches (numéro, tranche), la plus récente à la fin.
        self._tranches: dict[tuple[int, int, Period], deque[tuple[int, Slice]]] = {}
        # (station, objet) → prix du dernier échange.
        self._derniers: dict[tuple[int, int], int] = {}

    def record(self, observation: Observation) -> None:
        publics = observation.public_tunables
        echanges: dict[tuple[int, int], list[tuple[int, int]]] = {}
        for e in observation.events:
            if isinstance(e.payload, Trade):
                cle = (e.payload.station_id, e.payload.item_id)
                echanges.setdefault(cle, []).append((e.payload.price, e.payload.quantity))
        for s in observation.stations:
            for item_id, (objet, stock) in enumerate(
                zip(publics.items, s.stocks, strict=True), start=1
            ):
                cle = (s.id, item_id)
                faits = echanges.get(cle, [])
                if faits:
                    self._derniers[cle] = faits[-1][0]
                repli = self._derniers.get(cle)
                if repli is None:
                    repli = posted_price(objet.base_prices[s.id - 1], stock, publics.price_rules)
                for periode in Period:
                    self._ajouter((*cle, periode), observation.tick, repli, faits)

    def _ajouter(
        self,
        cle: tuple[int, int, Period],
        tick: int,
        repli: int,
        faits: Sequence[tuple[int, int]],
    ) -> None:
        """Ajoute les échanges du tick à sa tranche ; le premier échange d'une tranche efface le
        prix de repli qu'elle portait."""
        duree, nombre = cle[2].value
        tranches = self._tranches.setdefault(cle, deque(maxlen=nombre))
        numero = (tick - 1) // duree
        t = tranches.pop()[1] if tranches and tranches[-1][0] == numero else None
        for prix, quantite in faits:
            if t is None or t.traded == 0:
                t = Slice(prix, prix, prix, prix, quantite)
            else:
                t = Slice(t.first, max(t.high, prix), min(t.low, prix), prix, t.traded + quantite)
        tranches.append((numero, t or Slice(repli, repli, repli, repli, 0)))

    def week_available(self) -> bool:
        """Vrai si l'historique couvre plus d'un jour."""
        jour = Period.DAY.value[0] * Period.DAY.value[1]
        semaines = (t for cle, t in self._tranches.items() if cle[2] is Period.WEEK)
        return any(len(t) * Period.WEEK.value[0] > jour for t in semaines)

    def slices(self, station_id: int, item_id: int, period: Period) -> tuple[Slice, ...]:
        return tuple(t for _, t in self._tranches.get((station_id, item_id, period), ()))
