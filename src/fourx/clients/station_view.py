"""L'écran de station : la colonne de gauche, avec les services, le résumé du hangar et des ordres.

Document : docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7 (amendement 1, « l'écran
de station ») ; plan détaillé, point 8 septies ; maquettes station-marche-j1a1.png et
station-hangar-j1a1.png. Le service choisi s'affiche à droite, dans ses propres cadres.
"""

from rich.text import Text

from fourx.clients.frames import ATTENTE, Cadre, Etat, a_quai, couleur, marque, zone_active
from fourx.clients.market import hangar_here
from fourx.clients.texts import nom_de_station, nombre, systeme
from fourx.clients.units import amount, thing
from fourx.schema.market import used_volume
from fourx.schema.orders import Side

SERVICES = (
    ("marche", "Marché", "acheter, vendre"),
    ("hangar", "Hangar et soute", "ranger, charger"),
)
"""Les services d'une station : identifiant, nom et ce qu'on y fait. Les services à
venir (équipement, fabrication) prendront place à la suite ; la touche s passe
au suivant."""

QUITTER_LE_QUAI = "quai"
ACTIONS_STATION = (*SERVICES, (QUITTER_LE_QUAI, "Quitter le quai", "vers la carte"))
"""Ce que propose le cadre Station : les services, puis quitter le quai."""


def texte_station(etat: Etat) -> Text:
    """Le système et « à quai », les services (le choisi marqué), une place pour les services à
    venir, le volume du hangar ici, et le nombre d'achats et de ventes en cours ici."""
    model = etat.model
    obs = model.observation
    ici = a_quai(model)
    if obs is None or ici is None:
        return Text(ATTENTE)
    texte = Text(f"{systeme(ici.system_id)} · à quai\n\n", couleur("texte_attenue"))
    texte.append("Services  ", couleur("texte_attenue"))
    texte.append("s", f"bold {couleur('accent')}").append(" suivant", couleur("texte_attenue"))
    actif = zone_active(etat) == "station"
    for rang, (ident, nom, quoi) in enumerate(ACTIONS_STATION):
        if ident == QUITTER_LE_QUAI:
            texte.append("\n\n  d'autres services\n  viendront\n", couleur("texte_attenue"))
        choisi = rang == etat.action_station if actif else ident == etat.service
        texte.append("\n").append(*marque(etat, "station", choisi))
        ouvert = ident == etat.service
        texte.append(nom, f"bold {couleur('texte')}" if ouvert else couleur("texte"))
        texte.append(f"\n    {quoi}", couleur("texte_attenue"))
    volume = used_volume(hangar_here(obs), obs.public_tunables.items)
    texte.append("\n\nTon hangar ici\n", couleur("texte_attenue"))
    texte.append_text(amount("volume", nombre(volume)))
    ici_ordres = [o for o in obs.own_orders if o.station_id == ici.id]
    achats = sum(1 for o in ici_ordres if o.side is Side.BUY)
    ventes = len(ici_ordres) - achats
    texte.append("\n\nTes ordres ici\n", couleur("texte_attenue"))
    if not ici_ordres:
        return texte.append("aucun", couleur("texte"))
    morceaux = []
    if achats:
        morceaux.append(f"{achats} achat" + ("s" if achats > 1 else ""))
    if ventes:
        morceaux.append(f"{ventes} vente" + ("s" if ventes > 1 else ""))
    return texte.append(" · ".join(morceaux) + " en cours", couleur("texte"))


class CadreStation(Cadre):
    NOM = "station"
    TITRE = "Station"

    def titre(self, etat: Etat) -> str:
        ici = a_quai(etat.model)
        if ici is None:
            return self.TITRE
        return f"{thing('station')} {nom_de_station(ici.id)}"

    def texte(self, etat: Etat) -> Text:
        return texte_station(etat)
