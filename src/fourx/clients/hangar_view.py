"""Le service Hangar et soute d'une station : le hangar, le panneau « Transférer », la soute.

Document : docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7 (amendement 1) ; plan
détaillé, point 8 septies ; maquette station-hangar-j1a1.png. Le hangar est gratuit et sans limite
dans l'amendement 1 : le loyer de la maquette vient avec l'amendement suivant.
"""

from rich.text import Text

from fourx.clients.frames import (
    ATTENTE,
    Cadre,
    Etat,
    a_quai,
    ajouter_barre,
    couleur,
    marque,
    zone_active,
)
from fourx.clients.market import hangar_here
from fourx.clients.palette import role_objet
from fourx.clients.texts import nom_de_station, nombre, objet
from fourx.clients.units import amount, icon
from fourx.schema.market import used_volume
from fourx.schema.orders import Direction

COLONNES_HANGAR = (10, 10, 10)  # 32 colonnes avec la marque : le cadre « Ton hangar »
COLONNES_SOUTE = (8, 8, 7)  # 25 colonnes : le cadre « Ta soute »


def _lignes(
    etat: Etat, cadre: str, quantites: tuple[int, ...], colonnes: tuple[int, int, int]
) -> Text:
    """Une ligne par objet présent : objet, quantité, volume, dans des colonnes de ces largeurs ;
    l'objet choisi est marqué dans le cadre actif, celui d'où part le transfert."""
    obs = etat.model.observation
    assert obs is not None
    objets = obs.public_tunables.items
    nom, quantite, volume = colonnes
    texte = Text(
        f"  {'objet':<{nom}}{'quantité':>{quantite}}{icon('volume'):>{volume}}",
        couleur("texte_attenue"),
    )
    presents = [(rang, q) for rang, q in enumerate(quantites, start=1) if q]
    for item_id, q in presents:
        cle = objets[item_id - 1].key
        choisi = zone_active(etat) == cadre and item_id == etat.transfert.item_id
        texte.append("\n").append(*marque(etat, cadre, choisi))
        texte.append(f"{cle:<{nom}}", couleur(role_objet(cle)))
        en_volume = nombre(q * objets[item_id - 1].volume)
        texte.append(f"{nombre(q):>{quantite}}{en_volume:>{volume}}", couleur("texte"))
    if not presents:
        texte.append("\n  vide", couleur("texte_attenue"))
    return texte


def texte_hangar(etat: Etat) -> Text:
    obs = etat.model.observation
    if obs is None or a_quai(etat.model) is None:
        return Text(ATTENTE)
    hangar = hangar_here(obs)
    texte = _lignes(etat, "hangar", hangar, COLONNES_HANGAR)
    livre = etat.model.delivered
    if livre is not None:
        texte.append(
            f"\n\n{objet(obs, livre[0])} : {nombre(livre[1])} nouveau, livré par un achat",
            couleur("vaisseau"),
        )
    volume = used_volume(hangar, obs.public_tunables.items)
    texte.append("\n\n").append_text(amount("volume", f"{nombre(volume)} gratuit"))
    texte.append("\n\nLe hangar garde ce que tu achètes ici ; tu le charges dans ta soute.")
    return texte


def texte_transferer(etat: Etat) -> Text:
    """L'objet choisi, charger ou décharger, la quantité et son maximum, puis ce que contiendront
    le hangar et la soute après."""
    obs = etat.model.observation
    navire = etat.model.vaisseau()
    if obs is None or navire is None or a_quai(etat.model) is None:
        return Text(ATTENTE)
    t = etat.transfert
    cle = objet(obs, t.item_id)
    texte = Text(cle, couleur(role_objet(cle)))
    for direction, libelle in ((Direction.LOAD, "→ charger"), (Direction.UNLOAD, "← décharger")):
        choisi = direction is t.direction
        style = f"{couleur('fond')} on {couleur('accent')}" if choisi else couleur("texte_attenue")
        texte.append("\n\n" if direction is Direction.LOAD else "\n").append(f" {libelle} ", style)
    plafond = t.maximum(obs)
    texte.append("\n\nquantité\n", couleur("texte_attenue"))
    texte.append(f"  ◂ {nombre(t.quantity)} ▸", f"bold {couleur('texte')}")
    texte.append(f"\n  au plus {nombre(plafond)}", couleur("texte_attenue"))
    signe = 1 if t.direction is Direction.LOAD else -1
    hangar = hangar_here(obs)[t.item_id - 1] - signe * t.quantity
    soute = list(navire.cargo)
    soute[t.item_id - 1] += signe * t.quantity
    charge = used_volume(tuple(soute), obs.public_tunables.items)
    texte.append("\n\naprès :", couleur("texte_attenue"))
    texte.append(f"\nhangar {nombre(hangar)}", couleur("texte"))
    texte.append("\nsoute  ", couleur("texte"))
    texte.append_text(amount("volume", f"{nombre(charge)} / {nombre(navire.capacity)}"))
    if charge >= navire.capacity:
        texte.append("  pleine", couleur("alerte"))
    return texte


def texte_soute(etat: Etat) -> Text:
    obs = etat.model.observation
    navire = etat.model.vaisseau()
    if obs is None or navire is None:
        return Text(ATTENTE)
    texte = _lignes(etat, "soute", navire.cargo, COLONNES_SOUTE)
    charge = used_volume(navire.cargo, obs.public_tunables.items)
    texte.append("\n\n").append_text(
        amount("volume", f"{nombre(charge)} / {nombre(navire.capacity)}")
    )
    texte.append("\n")
    ajouter_barre(texte, charge, navire.capacity)
    return texte


class CadreHangar(Cadre):
    NOM = "hangar"
    TITRE = "Ton hangar"

    def titre(self, etat: Etat) -> str:
        ici = a_quai(etat.model)
        return self.TITRE if ici is None else f"Ton hangar à {nom_de_station(ici.id)}"

    def texte(self, etat: Etat) -> Text:
        return texte_hangar(etat)


class CadreTransferer(Cadre):
    NOM = "transferer"
    TITRE = "Transférer"

    def texte(self, etat: Etat) -> Text:
        return texte_transferer(etat)


class CadreSoute(Cadre):
    NOM = "soute"
    TITRE = "Ta soute"

    def texte(self, etat: Etat) -> Text:
        return texte_soute(etat)
