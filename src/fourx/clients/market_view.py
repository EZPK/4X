"""Le marché : un seul écran, consulté de loin (onglet 2) ou à quai (service Marché d'une station).

Document : docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 7 (amendement 1, « un seul
marché, deux usages ») ; plan détaillé, point 8 septies ; maquettes marche-j1a1.png et
station-marche-j1a1.png. De loin : les objets, chaque station de la plus proche à la plus
lointaine avec ses meilleures offres, le carnet de la station choisie et ce que rapporterait la
soute là-bas, sans ordre possible. À quai : les objets, le carnet de la station, « Tes ordres
ici », et le panneau « Nouvel ordre » avec « Ce qui va se passer ». Le titre de l'écran dit lequel
des deux. Rien ne désigne la meilleure station. Survoler le nom d'un objet montre son infobulle.
"""

from rich.style import Style
from rich.text import Text
from textual import events
from textual.message import Message

from fourx.clients.frames import (
    ATTENTE,
    CHAMPS,
    Cadre,
    Etat,
    a_quai,
    couleur,
    marque,
    trajet,
    trajet_court,
    zone_active,
)
from fourx.clients.market import StationBook, books_for, funds_short, search
from fourx.clients.palette import role_objet
from fourx.clients.texts import nom_de_station, nombre, objet
from fourx.clients.units import amount, duration_text
from fourx.policies.gain import book, net_amount
from fourx.policies.geometry import distances
from fourx.schema.market import Holder
from fourx.schema.observation import BookView, LevelView, Observation, OwnOrderView
from fourx.schema.orders import Side, Source
from fourx.schema.protocol import NOMINAL_TICK_PERIOD_S

QUI = {Holder.STATION: "station", Holder.HUMAN: "joueur", Holder.AI_PLAYER: "IA", Holder.NPC: "PNJ"}
UN_JOUR_S = 86_400


def prix_exact(centiemes: int) -> str:
    """« 8,10 » : un prix en centièmes, toujours avec ses deux décimales."""
    return f"{centiemes // 100},{centiemes % 100:02d}"


def _ou_tiret(centiemes: int | None) -> str:
    return "—" if centiemes is None else prix_exact(centiemes)


def jours(ticks: int) -> str:
    """« 1 jour », « 3 jours » : une durée d'ordre, à la période nominale du tick ; en heures si
    elle ne fait pas un nombre entier de jours."""
    secondes = round(ticks * NOMINAL_TICK_PERIOD_S)
    if secondes % UN_JOUR_S:
        return duration_text(ticks)
    n = secondes // UN_JOUR_S
    return f"{n} jour" + ("s" if n > 1 else "")


def de_loin(etat: Etat) -> bool:
    """Le marché consulté de loin : l'onglet 2, ou tout écran hors d'une station."""
    return etat.onglet != "station" or a_quai(etat.model) is None


def station_choisie(etat: Etat) -> StationBook | None:
    """De loin, la station choisie dans la liste (↑ ↓) ; à quai, None."""
    obs = etat.model.observation
    if obs is None or not obs.own_ships or not de_loin(etat):
        return None
    lignes = books_for(obs, etat.ordre.item_id)
    return lignes[etat.station_choisie % len(lignes)] if lignes else None


def carnet_montre(etat: Etat) -> tuple[int, BookView | None] | None:
    """La station dont le carnet s'affiche (à quai, la sienne ; de loin, la choisie) et ce
    carnet."""
    obs = etat.model.observation
    if obs is None or not obs.own_ships:
        return None
    ici = a_quai(etat.model)
    if not de_loin(etat) and ici is not None:
        return ici.id, book(obs, ici.id, etat.ordre.item_id)
    choisie = station_choisie(etat)
    if choisie is None:
        return None
    return choisie.station_id, book(obs, choisie.station_id, etat.ordre.item_id)


def _meilleures(obs: Observation, item_id: int, station_id: int | None) -> tuple[int | None, ...]:
    """Le meilleur achat et la meilleure vente d'un objet : dans la station, ou, de loin, parmi
    toutes les stations."""
    carnets = [b for b in obs.books if b.item_id == item_id]
    if station_id is not None:
        carnets = [b for b in carnets if b.station_id == station_id]
    achats = [b.bids[0].price for b in carnets if b.bids]
    ventes = [b.asks[0].price for b in carnets if b.asks]
    return (max(achats) if achats else None, min(ventes) if ventes else None)


def _nom_objet(texte: Text, observation: Observation, item_id: int, largeur: int = 0) -> None:
    """Le nom d'un objet, dans sa couleur ; `meta` le relie à son infobulle."""
    cle = observation.public_tunables.items[item_id - 1].key
    style = Style(color=couleur(role_objet(cle)), bold=True, meta={"objet": item_id})
    texte.append(cle, style=style).append(" " * max(largeur - len(cle), 0))


def texte_titre(etat: Etat) -> Text:
    obs = etat.model.observation
    ici = a_quai(etat.model)
    if obs is None:
        return Text(ATTENTE)
    texte = Text()
    if etat.onglet == "station" and ici is not None and etat.service == "hangar":
        texte.append("Hangar et soute", f"bold {couleur('texte')}")
        return texte.append(" · ici, tu ranges et tu charges", couleur("accent"))
    if not de_loin(etat) and ici is not None:
        texte.append(f"Marché de {nom_de_station(ici.id)}", f"bold {couleur('texte')}")
        return texte.append(" · ici, tu achètes et tu vends", couleur("accent"))
    texte.append("Marché · tout l'univers", f"bold {couleur('texte')}")
    return texte.append(
        " · ici, tu consultes ; pour acheter ou vendre, entre à quai dans une station",
        couleur("accent"),
    )


def texte_objets(etat: Etat) -> Text:
    """La recherche, puis chaque objet trouvé, son meilleur achat et sa meilleure vente (dans la
    station à quai ; de loin, parmi toutes les stations) ; l'objet choisi est marqué."""
    obs = etat.model.observation
    if obs is None or not obs.own_ships:
        return Text(ATTENTE)
    ordre = etat.ordre
    texte = Text("/ ", f"bold {couleur('accent')}")
    if etat.saisie == "recherche":
        curseur = min(etat.curseur, len(ordre.text))
        sous = ordre.text[curseur : curseur + 1] or " "
        texte.append(ordre.text[:curseur], couleur("texte"))
        texte.append(sous, f"{couleur('fond')} on {couleur('accent')}")
        texte.append(ordre.text[curseur + 1 :], couleur("texte"))
    else:
        texte.append(ordre.text or "chercher", couleur("texte_attenue"))
    texte.append(f"\n{'':10}{'achat':>7}{'vente':>7}", couleur("texte_attenue"))
    ici = None if de_loin(etat) else a_quai(etat.model)
    trouves = search(obs, ordre.text)
    for item_id in trouves:
        choisi = item_id == ordre.item_id
        texte.append("\n").append(*marque(etat, "objets", choisi))
        _nom_objet(texte, obs, item_id, 8)  # 24 colonnes : le cadre « Objets ici »
        achat, vente = _meilleures(obs, item_id, None if ici is None else ici.id)
        texte.append(f"{_ou_tiret(achat):>7}", couleur("succes"))
        texte.append(f"{_ou_tiret(vente):>7}", couleur("alerte"))
    if not trouves:
        texte.append("\naucun objet trouvé", couleur("texte_attenue"))
    return texte


def texte_stations_objet(etat: Etat) -> Text:
    """De loin : chaque station, de la plus proche, son trajet, sa meilleure offre d'achat et de
    vente (prix et quantité), et le prix de la dernière exécution vue ; la choisie est marquée."""
    obs = etat.model.observation
    if obs is None or not obs.own_ships:
        return Text(ATTENTE)
    lignes = books_for(obs, etat.ordre.item_id)
    texte = Text(
        f"  {'station':<12}{'trajet':<18}{'on achète à':>17}{'on vend à':>17}{'dernier':>9}",
        couleur("texte_attenue"),
    )
    saut = obs.public_tunables.jump_ticks
    for rang, ligne in enumerate(lignes):
        choisie = rang == etat.station_choisie % len(lignes)
        texte.append("\n").append(*marque(etat, "stations-objet", choisie))
        texte.append(f"{nom_de_station(ligne.station_id):<12}", couleur("station"))
        if ligne.travel_ticks is None:
            chemin = Text("inaccessible", couleur("texte"))
        elif ligne.travel_ticks == 0:
            chemin = Text("ici", couleur("texte"))
        else:
            chemin = trajet_court(ligne.travel_ticks // saut, ligne.travel_ticks)
        chemin.truncate(18, pad=True)
        texte.append_text(chemin)
        for prix, quantite, role in (
            (ligne.best_bid, ligne.bid_quantity, "succes"),
            (ligne.best_ask, ligne.ask_quantity, "alerte"),
        ):
            q = "" if quantite is None else nombre(quantite)
            texte.append(f"{_ou_tiret(prix):>9}{q:>8}", couleur(role))
        texte.append(f"{_ou_tiret(ligne.last_price):>9}", couleur("texte"))
    return texte


def _qui(etat: Etat, station_id: int, side: Side, niveau: LevelView) -> str:
    obs = etat.model.observation
    assert obs is not None
    noms = [QUI[h] for h in niveau.holders]
    if any(
        (o.station_id, o.item_id, o.side, o.limit_price)
        == (station_id, etat.ordre.item_id, side, niveau.price)
        for o in obs.own_orders
    ):
        noms.append("toi")
    return ", ".join(noms)


def texte_carnet(etat: Etat, niveaux: int = 5) -> Text:
    """Le carnet : les offres de vente, de la moins bonne à la meilleure, l'écart, puis les offres
    d'achat, de la meilleure à la moins bonne ; chaque niveau dit son prix, sa quantité et qui le
    tient (« toi » si l'un de tes ordres est à ce prix)."""
    montre = carnet_montre(etat)
    if montre is None:
        return Text(ATTENTE)
    station_id, carnet = montre
    # 7 + 9 + 2 colonnes : il en reste 12 pour « qui » dans le carnet de 34 colonnes du quai.
    texte = Text(f"{'prix':>7}{'quantité':>9}  qui", couleur("texte_attenue"))
    texte.append("\non vend · tu achètes", couleur("alerte"))
    ventes = () if carnet is None else carnet.asks[:niveaux]
    achats = () if carnet is None else carnet.bids[:niveaux]
    for niveau in reversed(ventes):
        texte.append(
            f"\n{prix_exact(niveau.price):>7}{nombre(niveau.quantity):>9}  ", couleur("alerte")
        )
        texte.append(_qui(etat, station_id, Side.SELL, niveau), couleur("station"))
    if not ventes:
        texte.append("\n     personne ne vend", couleur("texte_attenue"))
    if ventes and achats:
        ecart = prix_exact(ventes[0].price - achats[0].price)
        texte.append(f"\n{'écart':>7}{ecart:>9}", f"bold {couleur('texte')}")
    for niveau in achats:
        texte.append(
            f"\n{prix_exact(niveau.price):>7}{nombre(niveau.quantity):>9}  ", couleur("succes")
        )
        texte.append(_qui(etat, station_id, Side.BUY, niveau), couleur("station"))
    if not achats:
        texte.append("\n     personne n'achète", couleur("texte_attenue"))
    return texte.append("\non achète · tu vends", couleur("succes"))


def texte_si_tu_vas(etat: Etat) -> Text:
    """De loin : le trajet jusqu'à la station choisie, et ce que rapporterait maintenant la vente
    de la soute là-bas, taxe déduite, si le carnet ne bouge pas."""
    obs = etat.model.observation
    navire = etat.model.vaisseau()
    choisie = station_choisie(etat)
    if obs is None or navire is None or choisie is None:
        return Text(ATTENTE)
    vue = next(s for s in obs.stations if s.id == choisie.station_id)
    texte = Text()
    n = distances(obs.systems, navire.system_id).get(vue.system_id)
    if n is None:
        texte.append("inaccessible", couleur("texte"))
    elif n == 0:
        texte.append("tu y es", couleur("texte"))
    else:
        texte.append_text(trajet(n, n * obs.public_tunables.jump_ticks))
    en_soute = [(rang, q) for rang, q in enumerate(navire.cargo, start=1) if q]
    if not en_soute:
        texte.append("\n\nta soute est vide", couleur("texte_attenue"))
    for item_id, q in en_soute:
        texte.append(f"\n\nta soute : {nombre(q)} ", couleur("texte_attenue"))
        _nom_objet(texte, obs, item_id)
        texte.append("\nvendue là-bas maintenant :\n  ", couleur("texte_attenue"))
        texte.append(f"{nombre(net_amount(obs, vue, item_id, q))} après taxe", couleur("succes"))
    if en_soute:
        texte.append("\n  si le carnet ne bouge pas", couleur("texte_attenue"))
    texte.append("\n\nd : y aller\nEntrée sur la carte : entrer à quai", couleur("accent"))
    return texte


def ordres_ici(etat: Etat) -> tuple[OwnOrderView, ...]:
    """Les ordres du joueur dans la station où il est à quai, par identifiant."""
    obs = etat.model.observation
    ici = a_quai(etat.model)
    if obs is None or ici is None:
        return ()
    return tuple(o for o in obs.own_orders if o.station_id == ici.id)


def texte_ordres_ici(etat: Etat) -> Text:
    """Tes ordres dans cette station, une ligne chacun (le choisi marqué quand ce cadre est
    actif), puis tes ordres ailleurs, et comment annuler."""
    obs = etat.model.observation
    ici = a_quai(etat.model)
    if obs is None or ici is None:
        return Text(ATTENTE)
    ici_ordres = ordres_ici(etat)
    actif = zone_active(etat) == "ordres-ici"
    texte = Text()
    for rang, o in enumerate(ici_ordres):
        choisi = actif and rang == etat.ordre_choisi % len(ici_ordres)
        sens = "achat" if o.side is Side.BUY else "vente"
        texte.append(*marque(etat, "ordres-ici", choisi))
        texte.append(f"{sens:<6}", couleur("succes" if o.side is Side.BUY else "alerte"))
        _nom_objet(texte, obs, o.item_id, 8)
        texte.append(f"{nombre(o.remaining):>8} à {prix_exact(o.limit_price):>8}", couleur("texte"))
        reste = max(o.expiry_tick - obs.tick, 0)
        texte.append("   ").append_text(amount("durée", duration_text(reste))).append("\n")
    if not ici_ordres:
        texte.append("aucun ordre ici\n", couleur("texte_attenue"))
    ailleurs = [o for o in obs.own_orders if o.station_id != ici.id]
    if ailleurs:
        texte.append(
            f"\nAilleurs : {len(ailleurs)} ordre" + ("s" if len(ailleurs) > 1 else ""),
            couleur("texte_attenue"),
        )
        for o in ailleurs[:3]:
            sens = "achat" if o.side is Side.BUY else "vente"
            texte.append(f" · {sens} {objet(obs, o.item_id)} à ", couleur("texte"))
            texte.append(nom_de_station(o.station_id), couleur("station"))
        texte.append(" …" if len(ailleurs) > 3 else "", couleur("texte_attenue"))
        texte.append("\n")
    if ici_ordres and actif:
        texte.append("\nSuppr : annuler l'ordre choisi (frais perdus)", couleur("accent"))
    return texte


def texte_nouvel_ordre(etat: Etat) -> Text:
    """Acheter ou vendre, l'objet, puis une ligne par valeur : la quantité (et son maximum pour
    une vente), le prix limite (et la meilleure offre d'en face), la durée ; dans le cadre actif,
    « ▸ » marque la valeur que ← → règlent. Puis « Ce qui va se passer » : exécuté tout de suite
    et à quel prix moyen, mis en file, frais, montant payé ou reçu, solde après, et où arrivent
    les objets."""
    obs = etat.model.observation
    ici = a_quai(etat.model)
    if obs is None or ici is None:
        return Text(ATTENTE)
    ordre = etat.ordre
    achat = ordre.side is Side.BUY
    actif = zone_active(etat) == "nouvel-ordre"

    def champ(nom: str, libelle: str, valeur: str, role: str) -> None:
        texte.append("\n").append(
            *marque(etat, "nouvel-ordre", actif and CHAMPS[etat.champ] == nom)
        )
        texte.append(f"{libelle:<9}", couleur("texte_attenue"))
        texte.append(f"◂ {valeur} ▸", f"bold {couleur(role)}")

    def detail(ligne: str) -> None:
        texte.append(f"\n  {ligne}", couleur("texte_attenue"))

    texte = Text().append(*marque(etat, "nouvel-ordre", actif and CHAMPS[etat.champ] == "sens"))
    for side, libelle in ((Side.BUY, "acheter"), (Side.SELL, "vendre")):
        choisi = side is ordre.side
        style = f"{couleur('fond')} on {couleur('accent')}" if choisi else couleur("texte_attenue")
        texte.append(f" {libelle} ", style).append(" ")
    texte.append("\n  ")
    _nom_objet(texte, obs, ordre.item_id)
    texte.append("\n")
    champ("quantité", "quantité", nombre(ordre.quantity), "texte")
    plafond = ordre.available(obs)
    if plafond is not None:
        depuis = "soute" if ordre.source(obs) is Source.CARGO else "hangar"
        detail(f"au plus {nombre(plafond)} ({depuis})")
    champ("prix", "prix max" if achat else "prix min", prix_exact(ordre.price(obs)), "vaisseau")
    meilleur_achat, meilleure_vente = _meilleures(obs, ordre.item_id, ici.id)
    if achat:
        detail(f"meilleure vente {_ou_tiret(meilleure_vente)}")
    else:
        detail(f"meilleur achat {_ou_tiret(meilleur_achat)}")
    champ("durée", "durée", jours(ordre.duration(obs)), "texte")
    texte.append("\n\nCe qui va se passer", couleur("texte_attenue"))
    projet = ordre.draft(obs)
    if projet is None or ordre.quantity == 0:
        return texte.append("\nchoisis une quantité : ← →", couleur("accent"))
    texte.append(f"\n{'tout de suite':<14}", couleur("texte"))
    if projet.filled_now and projet.average_price is not None:
        texte.append(nombre(projet.filled_now), couleur("succes"))
        texte.append(f"\n  à {prix_exact(projet.average_price)} en moyenne", couleur("texte"))
    else:
        texte.append("rien", couleur("texte_attenue"))
    texte.append(f"\n{'en file':<14}", couleur("texte"))
    texte.append(nombre(projet.queued) if projet.queued else "rien", couleur("texte"))
    manque = funds_short(obs, ordre.side, projet)
    for libelle, montant, role in (
        ("frais", projet.fee, "texte"),
        ("payé" if achat else "reçu", projet.amount, "texte"),
        ("solde", projet.wallet_after, "alerte" if manque else "texte"),
    ):
        texte.append(f"\n{libelle:<11}", couleur("texte"))
        valeur = amount("argent", nombre(montant))
        valeur.stylize(couleur(role), 1)
        texte.append_text(valeur)
    if manque:
        quoi = "d'argent" if achat else "pour les frais"
        texte.append(f"\npas assez {quoi}", couleur("alerte"))
    if achat:
        texte.append(f"\n→ ton hangar de {nom_de_station(ici.id)}", couleur("texte_attenue"))
    return texte


class CadreObjets(Cadre):
    """La liste des objets ; prévient `FourxApp` quand le pointeur survole le nom d'un objet."""

    NOM = "objets"
    TITRE = "Objets"

    class Survol(Message):
        def __init__(self, ident: int | None, x: int, y: int) -> None:
            super().__init__()
            self.ident = ident
            self.x = x
            self.y = y

    def titre(self, etat: Etat) -> str:
        return "Objets" if de_loin(etat) else "Objets ici"

    def texte(self, etat: Etat) -> Text:
        return texte_objets(etat)

    def on_mouse_move(self, event: events.MouseMove) -> None:
        event.stop()
        ident = event.style.meta.get("objet")
        self.post_message(self.Survol(ident, event.screen_x, event.screen_y))

    def on_leave(self, event: events.Leave) -> None:
        self.post_message(self.Survol(None, 0, 0))


class CadreTitre(Cadre):
    """La ligne de titre de l'écran : quel marché, ou quel service."""

    NOM = "titre"

    def texte(self, etat: Etat) -> Text:
        return texte_titre(etat)


class CadreStationsObjet(Cadre):
    NOM = "stations-objet"
    TITRE = "Les stations"

    def titre(self, etat: Etat) -> str:
        obs = etat.model.observation
        if obs is None:
            return self.TITRE
        return f"{objet(obs, etat.ordre.item_id)} dans les stations, de la plus proche"

    def texte(self, etat: Etat) -> Text:
        return texte_stations_objet(etat)


class CadreCarnet(Cadre):
    NOM = "carnet"
    TITRE = "Carnet"

    def titre(self, etat: Etat) -> str:
        obs = etat.model.observation
        montre = carnet_montre(etat)
        if obs is None or montre is None:
            return self.TITRE
        nom = objet(obs, etat.ordre.item_id)
        if de_loin(etat):
            return f"Carnet · {nom} · {nom_de_station(montre[0])}"
        return f"Carnet · {nom}"

    def texte(self, etat: Etat) -> Text:
        hauteur = self.content_region.height
        return texte_carnet(etat, max((hauteur - 4) // 2, 1) if hauteur else 5)


class CadreSiTuVas(Cadre):
    NOM = "si-tu-vas"
    TITRE = "Si tu y vas"

    def titre(self, etat: Etat) -> str:
        choisie = station_choisie(etat)
        if choisie is None:
            return self.TITRE
        return f"Si tu vas à {nom_de_station(choisie.station_id)}"

    def texte(self, etat: Etat) -> Text:
        return texte_si_tu_vas(etat)


class CadreOrdresIci(Cadre):
    NOM = "ordres-ici"
    TITRE = "Tes ordres ici"

    def texte(self, etat: Etat) -> Text:
        return texte_ordres_ici(etat)


class CadreNouvelOrdre(Cadre):
    NOM = "nouvel-ordre"
    TITRE = "Nouvel ordre"

    def texte(self, etat: Etat) -> Text:
        return texte_nouvel_ordre(etat)
