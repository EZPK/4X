"""Les cadres de l'onglet Marché : « Marché », « Ta soute » et « Échanger ».

Document : docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7, et plan détaillé, point 7
(maquette : docs/designs/maquettes/marche-j1.png). Les stations sont rangées par distance, et rien
ne désigne la meilleure. Survoler le nom d'un objet montre son infobulle.
"""

from rich.style import Style
from rich.text import Text
from textual import events
from textual.message import Message

from fourx.clients.frames import ATTENTE, Cadre, ajouter_barre, couleur, trajet
from fourx.clients.market import (
    BAS,
    HABITUEL,
    HAUT,
    Draft,
    Offer,
    base_price,
    offers,
    proceeds,
    reason,
    search,
    station_here,
)
from fourx.clients.model import ClientModel, HistoryKind
from fourx.clients.palette import role_objet
from fourx.clients.texts import fourchette, nom_de_station, nombre, prix
from fourx.clients.units import amount
from fourx.schema.market import used_volume
from fourx.schema.observation import Observation

COULEURS_DES_RAISONS = {HAUT: "succes", BAS: "alerte", HABITUEL: "texte_attenue"}


def _objet(texte: Text, observation: Observation, item_id: int, largeur: int = 0) -> None:
    """Le nom d'un objet, dans sa couleur ; `meta` le relie à son infobulle."""
    cle = observation.public_tunables.items[item_id - 1].key
    style = Style(color=couleur(role_objet(cle)), bold=True, meta={"objet": item_id})
    texte.append(cle, style=style).append(" " * (largeur - len(cle)))


def _station(
    texte: Text, observation: Observation, offre: Offer, item_id: int, en_soute: int
) -> None:
    attenue = couleur("texte_attenue")
    ici = station_here(observation)
    texte.append(f"\n\n{nom_de_station(offre.station_id)}", f"bold {couleur('station')}")
    if ici is not None and ici.id == offre.station_id:
        texte.append("   tu es ici", attenue)
    else:
        texte.append("   ").append_text(trajet(offre.jumps, offre.ticks))
    raison = reason(offre.price, base_price(observation, offre.station_id, item_id))
    texte.append("\n  prix   ", attenue).append_text(amount("argent", prix(offre.price)))
    texte.append(f"   {raison}", couleur(COULEURS_DES_RAISONS[raison]))
    texte.append("\n  stock  ", attenue)
    ajouter_barre(texte, offre.stock, observation.public_tunables.price_rules.full_stock)
    texte.append(f" {nombre(offre.stock)}")
    if en_soute:
        texte.append(f"\n  tes {nombre(en_soute)} ", attenue)
        _objet(texte, observation, item_id)
        texte.append(" y rapporteraient ", attenue)
        gain = proceeds(observation, offre.station_id, item_id, en_soute)
        texte.append_text(amount("argent", nombre(gain))).append(" après taxe", attenue)


def texte_marche(model: ClientModel, draft: Draft, cherche: bool) -> Text:
    """La recherche et les objets trouvés ; puis l'objet choisi, station par station."""
    obs = model.observation
    navire = model.vaisseau()
    if obs is None or navire is None:
        return Text(ATTENTE)
    attenue = couleur("texte_attenue")
    texte = Text.assemble(("Chercher : ", attenue), (draft.text, "bold"))
    if cherche:
        texte.append("▏", couleur("accent"))
    elif not draft.text:
        texte.append("/", couleur("accent"))
    texte.append("\n")
    trouves = search(obs, draft.text)
    if not trouves:
        return texte.append("\naucun objet de ce nom", attenue)
    for ident in trouves:
        texte.append("\n ▸ " if ident == draft.item_id else "\n   ", couleur("accent"))
        _objet(texte, obs, ident, 12)
        texte.append_text(amount("argent", fourchette(obs, ident)))
    texte.append("\n\n")
    _objet(texte, obs, draft.item_id)
    texte.append(" dans les stations, de la plus proche à la plus lointaine", attenue)
    for offre in offers(obs, draft.item_id):
        _station(texte, obs, offre, draft.item_id, navire.cargo[draft.item_id - 1])
    return texte


def texte_soute(model: ClientModel) -> Text:
    """Le volume occupé, puis chaque objet à bord."""
    obs = model.observation
    navire = model.vaisseau()
    if obs is None or navire is None:
        return Text(ATTENTE)
    objets = obs.public_tunables.items
    charge = used_volume(navire.cargo, objets)
    texte = amount("volume", f"{nombre(charge)} / {nombre(navire.capacity)}").append("\n")
    for ident, quantite in enumerate(navire.cargo, start=1):
        if quantite:
            texte.append("\n")
            _objet(texte, obs, ident, 8)
            ajouter_barre(texte, quantite * objets[ident - 1].volume, navire.capacity)
            texte.append(f" {nombre(quantite)}")
    return texte


def texte_echange(model: ClientModel, draft: Draft) -> Text:
    """Ce que le joueur vend ou achète ici, le montant estimé, et le dernier résultat."""
    obs = model.observation
    navire = model.vaisseau()
    if obs is None or navire is None:
        return Text(ATTENTE)
    attenue = couleur("texte_attenue")
    vue = station_here(obs)
    if vue is None:
        texte = Text("Va dans une station pour vendre ou acheter.", attenue)
    else:
        choisi, autre = f"{couleur('fond')} on {couleur('accent')}", attenue
        texte = Text.assemble(
            (f"À {nom_de_station(vue.id)} : ", attenue),
            (" vendre ", autre if draft.buying else choisi),
            (" acheter ", choisi if draft.buying else autre),
            "\n",
        )
        disponibles = vue.stocks if draft.buying else navire.cargo
        for ident, quantite in enumerate(disponibles, start=1):
            if quantite:
                voulue = draft.quantities.get(ident, 0)
                texte.append("\n▸ " if ident == draft.item_id else "\n  ", couleur("accent"))
                _objet(texte, obs, ident, 7)
                texte.append("◂", couleur("accent")).append(f"{nombre(voulue):>7} ", "bold")
                texte.append("▸", couleur("accent"))
                reste = "il en reste" if draft.buying else "tu gardes"
                texte.append(f"  {reste} {nombre(quantite - voulue)}", attenue)
        if not any(disponibles):
            vide = "la station n'a rien à vendre" if draft.buying else "ta soute est vide"
            texte.append(f"\n{vide}", attenue)
        texte.append("\n\nTu paieras " if draft.buying else "\n\nTu recevras ", attenue)
        texte.append_text(amount("argent", nombre(draft.total(obs))))
        if not draft.buying:
            texte.append(" après taxe", attenue)
    for entree in reversed(model.history):
        if entree.kind in (HistoryKind.SALE, HistoryKind.REFUSAL):
            role = "succes" if entree.kind is HistoryKind.SALE else "alerte"
            texte.append(f"\n\nt{entree.tick} ", couleur(role)).append(entree.text)
            break
    return texte


class CadreObjets(Cadre):
    """Un cadre qui prévient `FourxApp` quand le pointeur survole le nom d'un objet."""

    class Survol(Message):
        def __init__(self, ident: int | None, x: int, y: int) -> None:
            super().__init__()
            self.ident = ident
            self.x = x
            self.y = y

    def on_mouse_move(self, event: events.MouseMove) -> None:
        event.stop()
        ident = event.style.meta.get("objet")
        self.post_message(self.Survol(ident, event.screen_x, event.screen_y))

    def on_leave(self, event: events.Leave) -> None:
        self.post_message(self.Survol(None, 0, 0))


class CadreMarche(CadreObjets):
    def __init__(self) -> None:
        super().__init__("Marché", "marche")

    def montrer(self, model: ClientModel, draft: Draft, cherche: bool) -> None:
        self.update(texte_marche(model, draft, cherche))


class CadreSoute(CadreObjets):
    def __init__(self) -> None:
        super().__init__("Ta soute", "soute")

    def montrer(self, model: ClientModel) -> None:
        self.update(texte_soute(model))


class CadreEchange(CadreObjets):
    def __init__(self) -> None:
        super().__init__("Échanger", "echange")

    def montrer(self, model: ClientModel, draft: Draft) -> None:
        self.update(texte_echange(model, draft))
