"""Définitions d'étapes de M2 : segments d'événements, métriques et page d'accueil.

Document : docs/designs/niveau-2-m2-observabilite.md, plan détaillé, point 4 ; Technical Plan,
points 3 (segments), 4 (métriques), 5 (invariants), 6 (fourchettes), 8 (page), 8 bis
(présentation de la page, amendement 1) et 13 (identifiants).

Chemin protégé. Les étapes sont écrites avant le code : elles n'importent le code de `fourx`
qu'à l'intérieur des fonctions, par `importlib`, et n'appellent que les interfaces du Technical
Plan, point 13. Elles réutilisent la partie du serveur en mémoire des étapes du volet B de M1
(fixture `serveur`, `tests/scenarios/steps/steps_partie.py`). L'état GitHub est simulé par un
`github.json` de test, et l'état de la construction par un `construction.json` de test : aucune
étape n'appelle le réseau.

Conventions que ces étapes figent :
- les segments d'une partie fermée sont `events/<type>.parquet`, un par type d'événement
  (`event_columns`), et le dossier `events/` ne contient rien d'autre ;
- une *partie plantée* est jouée dans un processus à part, qui s'arrête par `os._exit` sans
  appeler `Game.close` : le système libère alors le verrou de partie ;
- `python -m fourx.tools.segments regenerer <dossier>` finit avec le code 0 quand il a régénéré
  les segments, et, quand il refuse le dossier, avec un autre code, sans trace d'exception
  (« Traceback ») et sans créer de segment ;
- `page_values(generated_run, played_root, github, build)` reçoit les structures décodées de
  `github.json` (`GithubState`) et de `construction.json` (`BuildState`) ; ses clés
  `<section>/<partie>/<métrique>` commencent par `economie` pour « économie et jeu », `parties`
  pour « parties jouées » et `avancement` pour « avancement du projet » ; les métriques des deux
  premières sections sont calculées à partir des seuls événements (objectif 3) : ni métadonnée,
  ni place occupée, ni horloge ;
- un dossier de partie qui ne contient que son dossier `events/` (sans instantané ni journal)
  est lu comme une partie complète : ses métriques viennent de ses segments, et ses métadonnées
  (lues hors des événements) manquent (objectif 3) ;
- `python -m fourx.tools.homepage` finit avec le code 0 et écrit `index.html` dans `--sortie` ;
  dans `index.html`, l'élément de chaque domaine porte l'attribut `data-domaine` (`economie`
  pour « économie et jeu », `avancement` pour « avancement du projet ») et l'attribut
  `data-statut` (`green`, `orange` ou `red`, le `level` de `Status`) ; la cause du statut est le
  texte d'un élément d'attribut `data-cause`, à l'intérieur de celui du domaine ; chaque métrique
  de `page_values` est affichée par un élément d'attribut `data-cle` égal à sa clé, dont
  l'attribut `data-valeur` porte la valeur, un entier écrit par `str()` (signe moins ASCII),
  sans séparateur de milliers, ou « non mesurable » (le texte de l'élément est une forme
  lisible, que les étapes ne lisent pas) ;
- dans un `github.json` de test illisible, `error` porte la cause et `workflows` est vide ; le
  `construction.json` de test marque alors l'étape `github` en échec (Technical Plan, point 9) ;
- chaque commande rend la main en moins de 300 secondes.
"""

import importlib
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import msgspec
import pytest
from pytest_bdd import given, parsers, then, when

from tests.scenarios.steps import compat_j1
from tests.scenarios.steps.steps_partie import Serveur

RACINE = Path(__file__).resolve().parents[3]
DELAI_S = 300
ETAPES_DE_CONSTRUCTION = ("partie_generee", "conservation", "github", "page")
STATUTS = {"vert": "green", "orange": "orange", "rouge": "red"}
DOMAINES = {"économie et jeu": "economie", "avancement du projet": "avancement"}
ELEMENTS_VIDES = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}

# Partie plantée : jouée dans un processus à part, arrêté sans fermer la partie.
PARTIE_PLANTEE = """
import os
import sys
from pathlib import Path

import msgspec

from fourx.clients.npc_host import NpcHost
from fourx.policies import scripted_miner
from fourx.schema.actors import ActorKind
from fourx.server.game import Game
from fourx.server.tunables_loader import load_tunables

runs, reglages, graine, ticks = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
tunables = load_tunables()
if reglages == "de test":
    tunables = msgspec.structs.replace(tunables, jump_ticks=5, mining_rate=10)
jeu = Game(runs, graine, tunables)
ident = int(jeu.create_character(ActorKind.NPC))
jeu.attach(ident, NpcHost(ident, scripted_miner.decide))
jeu.advance(ticks)
os._exit(3)
"""


def importer(nom: str) -> Any:
    return importlib.import_module(nom)


def maintenant() -> datetime:
    return datetime.now(UTC)


def iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


class LecteurDePage(HTMLParser):
    """Lit dans `index.html` le statut et la cause de chaque domaine, et l'attribut
    `data-valeur` de chaque élément `data-cle` (`None` quand l'attribut manque, sans erreur).
    Une balise vide ou auto-fermante n'ouvre rien ; une balise fermante sans ouvrante
    correspondante est ignorée."""

    def __init__(self) -> None:
        super().__init__()
        self.statuts: dict[str, str] = {}
        self.causes: dict[str, list[str]] = {}
        self.valeurs: dict[str, str | None] = {}
        # Une entrée par élément ouvert : sa balise et ses rôles, (nature, nom) avec nature parmi
        # "domaine" (le domaine) et "cause" (le domaine englobant).
        self._pile: list[tuple[str, list[tuple[str, str]]]] = []

    def _roles(self, attrs: list[tuple[str, str | None]]) -> list[tuple[str, str]]:
        attributs = dict(attrs)
        roles: list[tuple[str, str]] = []
        domaine = attributs.get("data-domaine")
        if domaine is not None:
            assert domaine not in self.statuts, f"domaine en double dans index.html : {domaine}"
            self.statuts[domaine] = attributs.get("data-statut") or ""
            self.causes[domaine] = []
            roles.append(("domaine", domaine))
        if "data-cause" in attributs:
            englobants = [nom for _, rs in self._pile for nature, nom in rs if nature == "domaine"]
            englobants += [nom for nature, nom in roles if nature == "domaine"]
            assert englobants, "élément data-cause hors de l'élément d'un domaine"
            roles.append(("cause", englobants[-1]))
        cle = attributs.get("data-cle")
        if cle is not None:
            assert cle not in self.valeurs, f"clé en double dans index.html : {cle}"
            self.valeurs[cle] = attributs.get("data-valeur")
        return roles

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        roles = self._roles(attrs)
        if tag not in ELEMENTS_VIDES:
            self._pile.append((tag, roles))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._roles(attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag in ELEMENTS_VIDES or all(ouvert != tag for ouvert, _ in self._pile):
            return
        while self._pile:
            ouvert, _ = self._pile.pop()
            if ouvert == tag:
                return

    def handle_data(self, data: str) -> None:
        for _, roles in self._pile:
            for nature, nom in roles:
                if nature == "cause":
                    self.causes[nom].append(data)


@dataclass
class Page:
    generees: Path
    jouees: Path
    github: Path
    construction: Path
    statuts: dict[str, str]
    causes: dict[str, str]
    valeurs: dict[str, str | None]


@dataclass
class Observabilite:
    dossier: Path
    plantee: Path | None = None
    regeneration: subprocess.CompletedProcess[str] | None = None
    generees: dict[int, Path] = field(default_factory=dict)
    jouees: Path | None = None
    github: dict[str, Any] | None = None
    construction: dict[str, Any] | None = None
    pages: list[Page] = field(default_factory=list)
    tunables: Any = None
    evenements: list[Any] = field(default_factory=list)
    metriques: Any = None
    compteur: int = 0

    def nouveau(self, prefixe: str) -> Path:
        self.compteur += 1
        chemin = self.dossier / f"{prefixe}-{self.compteur}"
        chemin.mkdir(parents=True)
        return chemin


@pytest.fixture
def observabilite(tmp_path: Path) -> Observabilite:
    return Observabilite(dossier=tmp_path / "observabilite")


def dossier_du_serveur(serveur: Serveur) -> Path:
    dossiers = sorted(p for p in serveur.dossier.iterdir() if p.is_dir())
    assert len(dossiers) == 1, dossiers
    return dossiers[0]


def dossier_vise(serveur: Serveur, observabilite: Observabilite, quelle: str) -> Path:
    if quelle == "plantée":
        assert observabilite.plantee is not None
        return observabilite.plantee
    assert quelle == "du serveur", quelle
    return dossier_du_serveur(serveur)


def segments(dossier: Path) -> list[Path]:
    return sorted(dossier.rglob("*.parquet"))


def temporaires(dossier: Path) -> list[Path]:
    return sorted(dossier.rglob("*.tmp"))


def lancer(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        cwd=RACINE,
        capture_output=True,
        text=True,
        check=False,
        timeout=DELAI_S,
    )


def donnees_github(variante: str) -> dict[str, Any]:
    instant = maintenant()
    ci, nuit, age_nuit, erreur = "success", "success", timedelta(hours=1), None
    if variante == "le résultat net de ci.yml est failure":
        ci = "failure"
    elif variante == "illisibles, de cause « réseau injoignable »":
        erreur = "réseau injoignable"
    elif variante == "la dernière exécution de nuit, réussie, date de 49 h":
        age_nuit = timedelta(hours=49)
    else:
        assert variante == "tous les contrôles après fusion ont réussi", variante
    workflows: dict[str, Any] = {}
    if erreur is None:
        workflows = {
            "ci.yml": {
                "net_conclusion": ci,
                "net_run_at": iso(instant - timedelta(minutes=30)),
            },
            "nuit.yml": {"net_conclusion": nuit, "net_run_at": iso(instant - age_nuit)},
        }
    return {
        "read_at": iso(instant),
        "error": erreur,
        "workflows": workflows,
        "milestone": "M2",
        "open_pulls": [],
        "merged": [],
    }


def etat_de_construction(echec: str | None = None) -> dict[str, Any]:
    instant = iso(maintenant())
    return {
        "commit": "0" * 40,
        "steps": [
            {
                "name": nom,
                "ok": nom != echec,
                "cause": "échec de test" if nom == echec else None,
                "at": instant,
            }
            for nom in ETAPES_DE_CONSTRUCTION
        ],
    }


def copier_partie(source: Path, racine: Path, events_seulement: bool = False) -> Path:
    """Copie un dossier de partie dans `racine`, sous le même nom ; au besoin, son seul events/."""
    cible = racine / source.name
    if events_seulement:
        cible.mkdir(parents=True)
        shutil.copytree(source / "events", cible / "events")
    else:
        shutil.copytree(source, cible)
    return cible


def construire_page(observabilite: Observabilite, generees: Path, jouees: Path) -> Page:
    assert observabilite.github is not None and observabilite.construction is not None
    entrees = observabilite.nouveau("entrees")
    github = entrees / "github.json"
    github.write_text(json.dumps(observabilite.github, ensure_ascii=False), encoding="utf-8")
    construction = entrees / "construction.json"
    construction.write_text(
        json.dumps(observabilite.construction, ensure_ascii=False), encoding="utf-8"
    )
    sortie = observabilite.dossier / f"page-{observabilite.compteur}"
    resultat = lancer(
        "-m",
        "fourx.tools.homepage",
        "--sortie",
        str(sortie),
        "--parties-generees",
        str(generees),
        "--parties",
        str(jouees),
        "--github",
        str(github),
        "--construction",
        str(construction),
    )
    assert resultat.returncode == 0, resultat.stdout + resultat.stderr
    lecteur = LecteurDePage()
    lecteur.feed((sortie / "index.html").read_text(encoding="utf-8"))
    lecteur.close()
    page = Page(
        generees=generees,
        jouees=jouees,
        github=github,
        construction=construction,
        statuts=lecteur.statuts,
        causes={d: " ".join("".join(t).split()) for d, t in lecteur.causes.items()},
        valeurs=lecteur.valeurs,
    )
    observabilite.pages.append(page)
    return page


def valeurs_de_page(page: Page) -> dict[str, int | None]:
    homepage = importer("fourx.tools.homepage")
    status = importer("fourx.tools.status")
    github = msgspec.json.decode(page.github.read_bytes(), type=status.GithubState)
    build = msgspec.json.decode(page.construction.read_bytes(), type=status.BuildState)
    generees = sorted(p for p in page.generees.iterdir() if p.is_dir())
    assert len(generees) == 1, generees
    return dict(homepage.page_values(generees[0], page.jouees, github, build))


def vente(tunables: Any, tick: int, seq: int, ore: str, quantite: int, prix: int) -> list[Any]:
    """Les événements d'une vente construits à la main, à la version des événements du code : la
    vente, et, avec l'amendement 1 de J1, l'exécution publique (`Trade`) qui l'accompagne."""
    events = importer("fourx.schema.events")
    actors = importer("fourx.schema.actors")
    ids = importer("fourx.schema.ids")
    visibility = importer("fourx.schema.visibility")
    version = importer("fourx.core.version")
    ore_id = ord(ore[4]) - ord("a") + 1
    taxe = -(-quantite * prix * tunables.tax_rate_bp // 10_000)
    privee = events.Event(
        tick=tick,
        seq=seq,
        event_schema_version=events.EVENT_SCHEMA_VERSION,
        rules_version=version.rules_version(tunables),
        actor_id=1,
        actor_kind=actors.ActorKind.NPC,
        policy_id="scripted_miner",
        policy_version=2,
        causation_id=ids.OrderId(actor_id=1, tick=tick, number=1),
        visibility=visibility.Visibility.PRIVATE,
        payload=compat_j1.evenement_de_vente(ore_id, quantite, prix, taxe),
    )
    echange = compat_j1.echange_de_vente(ore_id, quantite, prix)
    if echange is None:
        return [privee]
    publique = msgspec.structs.replace(
        privee,
        seq=seq + 1,
        actor_id=None,
        actor_kind=None,
        policy_id=None,
        policy_version=None,
        causation_id=None,
        visibility=visibility.Visibility.PUBLIC,
        payload=echange,
    )
    return [publique, privee]


def nouvelle_vente(
    observabilite: Observabilite, quantite: int, ore: str, prix: int, tick: int
) -> None:
    assert observabilite.tunables is not None
    seq = sum(1 for e in observabilite.evenements if e.tick == tick)
    observabilite.evenements.extend(vente(observabilite.tunables, tick, seq, ore, quantite, prix))


# --- Étant donné


@given(
    parsers.re(
        r"une partie plantée : (?P<ticks>\d+) ticks sur les réglages "
        r"(?P<reglages>de test|de tunables\.toml), graine (?P<graine>\d+), avec un PNJ, "
        r"dans un processus arrêté sans fermer la partie"
    )
)
def partie_plantee(observabilite: Observabilite, ticks: str, reglages: str, graine: str) -> None:
    racine = observabilite.nouveau("plantees")
    resultat = lancer("-c", PARTIE_PLANTEE, str(racine), reglages, graine, ticks)
    assert resultat.returncode == 3, resultat.stdout + resultat.stderr
    dossiers = sorted(p for p in racine.iterdir() if p.is_dir())
    assert len(dossiers) == 1, dossiers
    observabilite.plantee = dossiers[0]


@given(parsers.re(r"une partie générée de (?P<ticks>\d+) ticks, jouée par play"))
def partie_generee(observabilite: Observabilite, ticks: str) -> None:
    generated_game = importer("fourx.tools.generated_game")
    tunables_loader = importer("fourx.server.tunables_loader")
    racine = observabilite.nouveau("generees")
    dossier = generated_game.play(racine, tunables_loader.load_tunables(), seed=1, ticks=int(ticks))
    observabilite.generees[int(ticks)] = Path(dossier)


@given(
    parsers.re(r"une copie de la partie générée de (?P<ticks>\d+) ticks parmi les parties jouées")
)
def copie_parmi_les_jouees(observabilite: Observabilite, ticks: str) -> None:
    racine = observabilite.nouveau("jouees")
    copier_partie(observabilite.generees[int(ticks)], racine)
    observabilite.jouees = racine


@given(parsers.re(r"des données GitHub de test où (?P<variante>.+)"))
def github_de_test(observabilite: Observabilite, variante: str) -> None:
    observabilite.github = donnees_github(variante)


@given("un état de construction de test où toutes les étapes ont réussi")
def construction_reussie(observabilite: Observabilite) -> None:
    observabilite.construction = etat_de_construction()


@given("les réglages de tunables.toml")
def reglages_reels(observabilite: Observabilite) -> None:
    tunables_loader = importer("fourx.server.tunables_loader")
    observabilite.tunables = tunables_loader.load_tunables()


@given(
    parsers.re(
        r"une vente de (?P<quantite>\d+) (?P<ore>ore_[a-z]) à (?P<prix>\d+) au tick (?P<tick>\d+), "
        r"en événement construit à la main"
    )
)
def vente_donnee(
    observabilite: Observabilite, quantite: str, ore: str, prix: str, tick: str
) -> None:
    nouvelle_vente(observabilite, int(quantite), ore, int(prix), int(tick))


# --- Quand


@when("on ferme la partie du serveur")
def fermer(serveur: Serveur) -> None:
    serveur.jeu.close()


@when(
    parsers.re(
        r"on lance la régénération des segments sur la partie (?P<quelle>plantée|du serveur)"
        r"(?:, toujours en cours)?"
    )
)
def regenerer(serveur: Serveur, observabilite: Observabilite, quelle: str) -> None:
    importer("fourx.tools.segments")  # en attente : échoue ici tant que le module n'existe pas
    dossier = dossier_vise(serveur, observabilite, quelle)
    observabilite.regeneration = lancer("-m", "fourx.tools.segments", "regenerer", str(dossier))


@when(parsers.re(r"on construit la page avec la partie générée de (?P<ticks>\d+) ticks"))
def page_avec_la_partie(observabilite: Observabilite, ticks: str) -> None:
    generees = observabilite.nouveau("generees-page")
    copier_partie(observabilite.generees[int(ticks)], generees)
    jouees = observabilite.jouees or observabilite.nouveau("jouees-vides")
    construire_page(observabilite, generees, jouees)


@when(
    "on construit une seconde page avec des copies des mêmes dossiers, "
    "qui ne contiennent que leur dossier events"
)
def seconde_page_events_seulement(observabilite: Observabilite) -> None:
    premiere = observabilite.pages[-1]
    generees = observabilite.nouveau("generees-events")
    for partie in sorted(p for p in premiere.generees.iterdir() if p.is_dir()):
        copier_partie(partie, generees, events_seulement=True)
    jouees = observabilite.nouveau("jouees-events")
    for partie in sorted(p for p in premiere.jouees.iterdir() if p.is_dir()):
        copier_partie(partie, jouees, events_seulement=True)
    construire_page(observabilite, generees, jouees)


@when(
    parsers.re(
        r"on construit la page avec une copie de la partie générée de (?P<ticks>\d+) ticks "
        r"(?P<defaut>dont invariants\.jsonl contient une violation de l'invariant (?P<inv>\d+) "
        r"au tick (?P<tick>\d+)|sans son segment (?P<segment>[a-z_]+))"
    )
)
def page_avec_une_copie_abimee(
    observabilite: Observabilite,
    ticks: str,
    defaut: str,
    inv: str | None,
    tick: str | None,
    segment: str | None,
) -> None:
    generees = observabilite.nouveau("generees-abimees")
    copie = copier_partie(observabilite.generees[int(ticks)], generees)
    if segment is not None:
        fichier_du_segment = copie / "events" / f"{segment}.parquet"
        assert fichier_du_segment.is_file(), fichier_du_segment
        fichier_du_segment.unlink()
    else:
        assert inv is not None and tick is not None
        violation = {"invariant": int(inv), "tick": int(tick), "detail": "violation de test"}
        with (copie / "invariants.jsonl").open("a", encoding="utf-8") as fichier:
            fichier.write(json.dumps(violation, ensure_ascii=False) + "\n")
    construire_page(observabilite, generees, observabilite.nouveau("jouees-vides"))


@when(parsers.re(r"l'état de construction de test indique que l'étape (?P<etape>[a-z_]+) a échoué"))
def construction_en_echec(observabilite: Observabilite, etape: str) -> None:
    assert etape in ETAPES_DE_CONSTRUCTION, etape
    observabilite.construction = etat_de_construction(echec=etape)


@when(parsers.re(r"les données GitHub de test deviennent : (?P<variante>.+)"))
def github_change(observabilite: Observabilite, variante: str) -> None:
    observabilite.github = donnees_github(variante)
    if observabilite.github["error"] is not None:
        observabilite.construction = etat_de_construction(echec="github")


@when(
    parsers.re(
        r"on ajoute une vente de (?P<quantite>\d+) (?P<ore>ore_[a-z]) à (?P<prix>\d+) "
        r"au tick (?P<tick>\d+), en événement construit à la main"
    )
)
def ajouter_vente(
    observabilite: Observabilite, quantite: str, ore: str, prix: str, tick: str
) -> None:
    nouvelle_vente(observabilite, int(quantite), ore, int(prix), int(tick))


@when("on calcule les métriques des événements avec compute")
def calculer(observabilite: Observabilite) -> None:
    metrics = importer("fourx.tools.metrics")
    evenements = tuple(sorted(observabilite.evenements, key=lambda e: (e.tick, e.seq)))
    observabilite.metriques = metrics.compute(evenements, observabilite.tunables, same_rules=True)


# --- Alors


@then("la partie du serveur est en cours, et son dossier ne contient aucun segment")
def serveur_en_cours(serveur: Serveur) -> None:
    seg = importer("fourx.tools.segments")
    dossier = dossier_du_serveur(serveur)
    assert seg.locked(dossier)
    assert seg.run_state(dossier) == seg.RunState.IN_PROGRESS
    assert segments(dossier) == []


@then(
    "le dossier events de la partie du serveur contient exactement un segment par type "
    "d'événement, pour chaque type"
)
def un_segment_par_type(serveur: Serveur) -> None:
    types = [t.name for t in importer("fourx.schema.events").event_columns()]
    dossier = dossier_du_serveur(serveur) / "events"
    assert sorted(p.name for p in dossier.iterdir()) == sorted(f"{t}.parquet" for t in types)


@then("le dossier de la partie du serveur ne contient aucun fichier temporaire")
def sans_temporaire(serveur: Serveur) -> None:
    assert temporaires(dossier_du_serveur(serveur)) == []


@then("la partie du serveur est complète, et n'est plus verrouillée")
def serveur_complete(serveur: Serveur) -> None:
    seg = importer("fourx.tools.segments")
    dossier = dossier_du_serveur(serveur)
    assert seg.complete(dossier)
    assert not seg.locked(dossier)
    assert seg.run_state(dossier) == seg.RunState.COMPLETE


@then(
    "read_events rend, sur le dossier de la partie du serveur, les événements de Game.events, "
    "dans le même ordre"
)
def lus_comme_game_events(serveur: Serveur) -> None:
    seg = importer("fourx.tools.segments")
    attendus = tuple(serveur.jeu.events())
    assert attendus, "la partie n'a produit aucun événement"
    assert tuple(seg.read_events(dossier_du_serveur(serveur))) == attendus


@then(
    "la partie plantée n'est pas verrouillée, son état est NO_SEGMENTS, et son dossier "
    "ne contient aucun segment"
)
def plantee_sans_segments(observabilite: Observabilite) -> None:
    seg = importer("fourx.tools.segments")
    assert observabilite.plantee is not None
    assert not seg.locked(observabilite.plantee)
    assert seg.run_state(observabilite.plantee) == seg.RunState.NO_SEGMENTS
    assert segments(observabilite.plantee) == []


@then(parsers.re(r"la régénération finit avec (?P<code>le code 0|un code différent de 0)"))
def code_de_regeneration(observabilite: Observabilite, code: str) -> None:
    resultat = observabilite.regeneration
    assert resultat is not None
    sortie = resultat.stdout + resultat.stderr
    if code == "le code 0":
        assert resultat.returncode == 0, sortie
    else:
        assert resultat.returncode != 0, sortie
        assert "Traceback" not in resultat.stderr, sortie


@then("la partie plantée est complète, et son dossier ne contient aucun fichier temporaire")
def plantee_complete(observabilite: Observabilite) -> None:
    seg = importer("fourx.tools.segments")
    assert observabilite.plantee is not None
    assert seg.complete(observabilite.plantee)
    assert seg.run_state(observabilite.plantee) == seg.RunState.COMPLETE
    assert temporaires(observabilite.plantee) == []


@then(
    "read_events rend, sur le dossier de la partie plantée, les événements du rejeu de son "
    "journal des ordres par replay_orders, dans le même ordre"
)
def lus_comme_le_rejeu(observabilite: Observabilite) -> None:
    seg = importer("fourx.tools.segments")
    replay = importer("fourx.tools.replay")
    snapshot = importer("fourx.core.snapshot")
    order_log = importer("fourx.server.order_log")
    tunables_loader = importer("fourx.server.tunables_loader")
    dossier = observabilite.plantee
    assert dossier is not None
    initial = snapshot.decode((dossier / "snapshot.msgpack").read_bytes())
    journal = order_log.OrderLog(dossier / "orders.sqlite")
    try:
        ordres = journal.orders_by_tick()
    finally:
        journal.close()
    _, attendus = replay.replay_orders(
        initial.state, ordres, initial.world_seed, tunables_loader.load_tunables()
    )
    assert attendus, "le rejeu n'a produit aucun événement"
    assert tuple(seg.read_events(dossier)) == tuple(attendus)


@then("l'état de la partie plantée est OTHER_RULES, et son dossier ne contient aucun segment")
def plantee_autres_regles(observabilite: Observabilite) -> None:
    seg = importer("fourx.tools.segments")
    assert observabilite.plantee is not None
    assert seg.run_state(observabilite.plantee) == seg.RunState.OTHER_RULES
    assert segments(observabilite.plantee) == []


SECTIONS_RECALCULEES = ("economie", "parties")


def recalculees(page: Page) -> dict[str, int | None]:
    """Les métriques de `page_values` des sections « économie et jeu » et « parties jouées »."""
    return {
        cle: valeur
        for cle, valeur in valeurs_de_page(page).items()
        if cle.split("/", 1)[0] in SECTIONS_RECALCULEES
    }


@then(
    "page_values rend les mêmes métriques pour les deux pages, dans les sections économie et jeu "
    "et parties jouées, dont au moins une mesurable dans chacune"
)
def memes_valeurs(observabilite: Observabilite) -> None:
    assert len(observabilite.pages) >= 2
    complete = recalculees(observabilite.pages[-2])
    events_seulement = recalculees(observabilite.pages[-1])
    assert complete == events_seulement
    for section in SECTIONS_RECALCULEES:
        mesurables = [
            v for c, v in complete.items() if c.startswith(section + "/") and v is not None
        ]
        assert mesurables, (
            f"aucune métrique mesurable dans la section {section} : {sorted(complete)}"
        )


@then(
    "l'index.html de chaque page affiche chacune de ces métriques dans l'attribut data-valeur "
    "d'un élément data-cle"
)
def cles_dans_la_page(observabilite: Observabilite) -> None:
    for page in observabilite.pages[-2:]:
        for cle, valeur in recalculees(page).items():
            assert cle in page.valeurs, f"clé absente de index.html : {cle}"
            lue = page.valeurs[cle]
            assert lue is not None, f"attribut data-valeur absent pour la clé {cle}"
            attendu = "non mesurable" if valeur is None else str(valeur)
            assert lue == attendu, (cle, lue, attendu)


@then(
    parsers.re(
        r"le domaine (?P<domaine>économie et jeu|avancement du projet) est "
        r"(?P<statut>vert|orange|rouge)"
        r"(?P<suite>, avec une cause(?: qui contient « (?P<a>[^»]+) »(?: et « (?P<b>[^»]+) »)?)?)?"
    )
)
def statut_du_domaine(
    observabilite: Observabilite,
    domaine: str,
    statut: str,
    suite: str | None,
    a: str | None,
    b: str | None,
) -> None:
    page = observabilite.pages[-1]
    cle = DOMAINES[domaine]
    assert cle in page.statuts, f"domaine absent de index.html : {cle} ({sorted(page.statuts)})"
    cause = page.causes[cle]
    assert page.statuts[cle] == STATUTS[statut], (page.statuts[cle], cause)
    if suite:
        assert cause, "aucune cause écrite dans un élément data-cause"
    for attendu in (a, b):
        if attendu is not None:
            assert attendu in cause, (attendu, cause)


@then(
    parsers.re(
        r"la partie générée de (?P<ticks>\d+) ticks ne contient aucune vente : l'émission de vente "
        r"de sa fenêtre est nulle, sous sa fourchette"
    )
)
def sans_vente(observabilite: Observabilite, ticks: str) -> None:
    """La fourchette de l'émission de vente va de 1 à emission_max (Technical Plan, point 6) :
    une émission nulle est dessous. Seul le motif de la vente compte : avec l'amendement 1 de J1,
    la dotation des PNJ (`STARTING_GRANT`) est aussi une émission."""
    seg = importer("fourx.tools.segments")
    economy = importer("fourx.tools.economy")
    metrics = importer("fourx.tools.metrics")
    tunables_loader = importer("fourx.server.tunables_loader")
    evenements = tuple(seg.read_events(observabilite.generees[int(ticks)]))
    assert not any(compat_j1.est_vente(e.payload) for e in evenements)
    metriques = metrics.compute(evenements, tunables_loader.load_tunables(), same_rules=True)
    assert len(metriques.windows) == 1, [f.first_tick for f in metriques.windows]
    vente = economy.MOTIFS.index(compat_j1.motif_de_vente())
    assert metriques.windows[0].issued_by_reason[vente] == 0


@then("l'indice de prix est non mesurable sur chaque fenêtre et sur la partie entière")
def indice_jamais_mesurable(observabilite: Observabilite) -> None:
    metriques = observabilite.metriques
    assert metriques is not None
    assert metriques.windows, "aucune fenêtre"
    assert all(f.price_index is None for f in metriques.windows)
    assert metriques.whole.price_index is None


def fenetre(metriques: Any, premier_tick: int) -> Any:
    trouvees = [f for f in metriques.windows if f.first_tick == premier_tick]
    assert len(trouvees) == 1, [f.first_tick for f in metriques.windows]
    return trouvees[0]


@then(
    parsers.re(r"l'indice de prix est non mesurable sur la fenêtre qui commence au tick (?P<t>\d+)")
)
def indice_non_mesurable_sur(observabilite: Observabilite, t: str) -> None:
    assert fenetre(observabilite.metriques, int(t)).price_index is None


@then(
    parsers.re(
        r"l'indice de prix vaut (?P<v>\d+) sur la fenêtre qui commence au tick (?P<t>\d+) "
        r"et sur la partie entière"
    )
)
def indice_vaut(observabilite: Observabilite, v: str, t: str) -> None:
    assert fenetre(observabilite.metriques, int(t)).price_index == int(v)
    assert observabilite.metriques.whole.price_index == int(v)
