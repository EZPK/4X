"""Le cadre du système, sur la carte.

Document : docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7 (amendement 1, « le cadre
du système ») ; plan détaillé, point 8 septies ; maquette carte-j1a1.png. Il liste ce que contient
le système du vaisseau, une ligne et une icône par chose (station, gisement), avec ce qu'on peut y
faire, puis ce que le joueur peut faire ici.
"""

from rich.text import Text

from fourx.clients.frames import ATTENTE, Cadre, Etat, couleur
from fourx.clients.palette import role_objet
from fourx.clients.texts import minerai, nom_de_station, nombre, systeme
from fourx.clients.units import thing
from fourx.schema.actors import Activity


def texte_systeme(etat: Etat) -> Text:
    """Ce que contient le système du vaisseau, puis « Ici : » et les actions possibles."""
    model = etat.model
    obs = model.observation
    navire = model.vaisseau()
    if obs is None or navire is None:
        return Text(ATTENTE)
    if navire.activity is Activity.EN_ROUTE:
        return Text("en route : le système d'arrivée s'affichera ici", couleur("texte_attenue"))
    ident = navire.system_id
    stations = [s for s in obs.stations if s.system_id == ident]
    gisements = [d for d in obs.deposits if d.system_id == ident]
    texte = Text(f"Dans ce système : {len(stations) + len(gisements)}", couleur("texte_attenue"))
    for s in stations:
        texte.append(f"\n{thing('station')} ", couleur("station"))
        texte.append(f"{nom_de_station(s.id):<11}", couleur("station"))
        texte.append("station", couleur("texte_attenue"))
        texte.append("\n   marché, hangar", couleur("texte"))
        if navire.docked_station_id == s.id:
            texte.append(" · à quai", couleur("vaisseau"))
    for d in gisements:
        role = role_objet(minerai(d.ore_id))
        texte.append(f"\n{thing('gisement')} ", couleur(role))
        texte.append(f"{minerai(d.ore_id):<6}", couleur(role))
        stock = "?" if d.stock is None else nombre(d.stock)
        texte.append(f"{stock:>8}  ", couleur("texte"))
        texte.append("gisement", couleur("texte_attenue"))
        texte.append(f"\n   à miner : {minerai(d.ore_id)}", couleur("texte"))
    if not stations and not gisements:
        texte.append(f"\naucun site dans {systeme(ident)}", couleur("texte_attenue"))
    possibles = []
    if stations and navire.docked_station_id is None:
        possibles.append("entrer à quai")
    if navire.docked_station_id is not None:
        possibles.append("quitter le quai")
    possibles += [f"miner {minerai(d.ore_id)}" for d in gisements]
    texte.append("\n\nIci : ", couleur("texte_attenue"))
    texte.append(" · ".join(possibles) or "rien", couleur("accent"))
    return texte


class CadreSysteme(Cadre):
    NOM = "systeme"
    TITRE = "Système"

    def titre(self, etat: Etat) -> str:
        navire = etat.model.vaisseau()
        if navire is None or navire.activity is Activity.EN_ROUTE:
            return self.TITRE
        return f"{systeme(navire.system_id)} · ici"

    def texte(self, etat: Etat) -> Text:
        return texte_systeme(etat)
