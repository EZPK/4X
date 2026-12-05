"""Le contenu du cadre « En cours » : où en est le joueur, sans lui dire quoi faire.

Document : docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7, et plan détaillé, point 6.
Fonction pure : elle ne lit que `ClientModel`. Le premier cas qui s'applique l'emporte : aucune
observation, aucun vaisseau, une alerte à acquitter, des ordres sans résultat, un trajet, un
minage, puis l'arrêt.
"""

from dataclasses import dataclass

from fourx.clients.model import ClientModel, decrire
from fourx.clients.texts import minerai, nom_de_station, systeme
from fourx.schema.actors import Activity
from fourx.schema.market import used_volume
from fourx.schema.observation import Observation, OwnShipView


@dataclass(frozen=True)
class Current:
    """Un titre et un détail, suivi d'une durée en ticks s'il y en a une."""

    title: str
    detail: str = ""
    ticks: int | None = None
    alert: bool = False


def _a_l_arret(observation: Observation, navire: OwnShipView) -> Current:
    ici = [s.id for s in observation.stations if s.system_id == navire.system_id]
    lieu = nom_de_station(ici[0]) if ici else systeme(navire.system_id)
    charge = used_volume(navire.cargo, observation.public_tunables.items)
    if charge == 0:
        soute = "vide"
    else:
        soute = "pleine" if charge >= navire.capacity else "entamée"
    return Current(f"À l'arrêt à {lieu}", f"soute {soute}")


def current(model: ClientModel) -> Current:
    """Ce qui est en cours pour le joueur."""
    observation = model.observation
    if observation is None:
        return Current("En attente du premier tick")
    navire = model.vaisseau()
    if navire is None:
        return Current("Aucun vaisseau")
    if model.alerts:
        autres = len(model.alerts) - 1
        titre = model.alerts[0].text + (f" (+{autres})" if autres else "")
        return Current(titre, "Entrée : acquitter", alert=True)
    if model.pending:
        ordres = " ; ".join(decrire(c, observation) for _, c in model.pending)
        return Current(f"Ordre envoyé : {ordres}", "résultat au prochain tick")
    restants = model.remaining_ticks()
    if navire.activity is Activity.EN_ROUTE:
        return Current(f"En route vers {systeme(navire.route[-1])}", "arrivée dans", restants)
    if navire.mining_ore_id is not None:
        # Un autre vaisseau au même endroit peut vider le gisement plus tôt.
        partage = any(v.system_id == navire.system_id for v in observation.other_ships)
        borne = "fin dans au plus" if partage else "fin dans"
        return Current(f"Minage de {minerai(navire.mining_ore_id)}", borne, restants)
    return _a_l_arret(observation, navire)
