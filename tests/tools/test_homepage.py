"""Tests de la page d'accueil et du statut d'avancement (docs/designs/niveau-2-m2-observabilite.md,
Technical Plan, points 8, 8 bis et 11 ; plan détaillé, points 10 et 12 sexies ; objectifs 11 à 15).
Aucun appel réseau. Les tests de la page n'exportent pas les notebooks (`exporter` remplacé), et
ne portent pas la marque `lent`, pour que le contrôle de mutation les voie."""

import html
import re
import shutil
from datetime import UTC, datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path

import msgspec
import msgspec.json
import plotly.offline
import pytest

from fourx.server.tunables_loader import load_tunables
from fourx.tools import homepage
from fourx.tools.figures import CARTES, SERIES
from fourx.tools.generated_game import play
from fourx.tools.homepage import (
    construire,
    date_du_dossier,
    date_locale_du_dossier,
    index_html,
    page_values,
    principal,
    pulls_html,
    readable_size,
    readable_text,
    valeur_affichee_html,
    values_html,
)
from fourx.tools.invariants import write_violations
from fourx.tools.metrics import run_metrics
from fourx.tools.ranges import Ranges
from fourx.tools.status import (
    BuildState,
    BuildStep,
    GithubState,
    MergedPull,
    MilestoneState,
    NightState,
    OpenPull,
    OutOfRange,
    Status,
    WorkflowState,
    freshness,
    generated_game_ranges,
    progress_status,
)
from tests.observabilite.aide_page import partie_a_la_main

LUE = datetime(2026, 12, 1, 3, 0, tzinfo=UTC)
FOURCHETTES = generated_game_ranges()


def iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def github(
    ci: str = "success",
    nuit: str = "success",
    age_nuit: timedelta = timedelta(hours=2),
    erreur: str | None = None,
    titre: str = "une pull request",
) -> GithubState:
    workflows = {
        "ci.yml": WorkflowState(net_conclusion=ci, net_run_at=iso(LUE - timedelta(hours=1))),
        "nuit.yml": WorkflowState(net_conclusion=nuit, net_run_at=iso(LUE - age_nuit)),
    }
    return GithubState(
        read_at=iso(LUE),
        error=erreur,
        workflows={} if erreur else workflows,
        milestone="M2",
        open_pulls=(OpenPull(number=70, title=titre, created_at=iso(LUE - timedelta(days=3))),),
        merged=(MergedPull(number=69, title="fusionnée", merged_at="2026-11-30T22:00:00Z"),),
    )


def construction(echec: str | None = None, cause: str | None = None) -> BuildState:
    return BuildState(
        commit="0" * 40,
        steps=tuple(
            BuildStep(name=n, ok=n != echec, cause=cause if n == echec else None, at=iso(LUE))
            for n in ("partie_generee", "conservation", "github", "page")
        ),
    )


# --- Statut d'avancement


def test_avancement_vert() -> None:
    assert progress_status(github(), LUE, FOURCHETTES) == Status(
        level="green", cause="contrôles après fusion réussis, contrôles de nuit frais"
    )


@pytest.mark.parametrize("echec", ["failure", "timed_out", "startup_failure"])
@pytest.mark.parametrize("fichier", ["ci", "nuit"])
def test_avancement_rouge_sur_un_resultat_net_en_echec(fichier: str, echec: str) -> None:
    etat = github(ci=echec) if fichier == "ci" else github(nuit=echec)
    assert progress_status(etat, LUE, FOURCHETTES) == Status(
        level="red", cause=f"contrôle après fusion en échec : {fichier}.yml ({echec})"
    )


@pytest.mark.parametrize(
    "cause",
    [
        "réseau injoignable",
        "API GitHub en erreur",
        "aucun résultat net dans les 50 dernières exécutions",
    ],
)
def test_avancement_rouge_quand_l_etat_est_illisible(cause: str) -> None:
    assert progress_status(github(erreur=cause), LUE, FOURCHETTES) == Status(
        level="red", cause=f"état des contrôles après fusion illisible : {cause}"
    )


def test_avancement_rouge_quand_un_fichier_n_a_pas_de_resultat_net() -> None:
    etat = msgspec.structs.replace(github(), workflows={"ci.yml": github().workflows["ci.yml"]})
    assert progress_status(etat, LUE, FOURCHETTES) == Status(
        level="red",
        cause="état des contrôles après fusion illisible : aucun résultat net pour nuit.yml",
    )


def test_avancement_orange_au_dela_de_48_h_et_vert_a_48_h() -> None:
    assert progress_status(github(age_nuit=timedelta(hours=49)), LUE, FOURCHETTES) == Status(
        level="orange", cause="contrôles de nuit vieux de 49 h, au-delà de 48 h"
    )
    assert progress_status(github(age_nuit=timedelta(hours=48)), LUE, FOURCHETTES).level == "green"


def test_fraicheur() -> None:
    assert freshness(github(age_nuit=timedelta(hours=3)), LUE) == 10_800
    assert freshness(github(erreur="réseau injoignable"), LUE) is None


# --- Page


FINE = "\N{NARROW NO-BREAK SPACE}"
LARGES = Ranges(
    money_supply_growth=(-(10**12), 10**12),
    issued_by_reason=(-(10**12), 10**12),
    destruction_tax_gap=(-(10**12), 10**12),
    price_index=(-(10**12), 10**12),
    velocity=(-(10**12), 10**12),
    idle_share=(-(10**12), 10**12),
    inequality=(-(10**12), 10**12),
    freshness=(0, 172_800),
)


@pytest.fixture(scope="module")
def generee(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Une partie générée courte, jouée une fois pour le module."""
    racine = tmp_path_factory.mktemp("generees")
    play(racine, load_tunables(), ticks=30)
    return racine


@pytest.fixture
def a_la_main(tmp_path: Path) -> Path:
    """La racine d'une partie générée faite d'événements à la main : deux fenêtres, des ventes
    des deux minerais, un écart de 5 entre la destruction et les taxes, invariants vérifiés."""
    racine = tmp_path / "a-la-main"
    write_violations(partie_a_la_main(racine), ())
    return racine


def page(generee: Path, tmp_path: Path, **options: object) -> str:
    etat = options.pop("github", github())
    build = options.pop("build", construction())
    jouees = options.pop("jouees", tmp_path / "jouees")
    assert isinstance(etat, GithubState) and isinstance(build, BuildState)
    assert isinstance(jouees, Path)
    return index_html(generee, jouees, etat, build, LUE + timedelta(minutes=5))


def statut(contenu: str, domaine: str) -> str:
    trouve = re.search(rf'data-domaine="{domaine}" data-statut="(\w+)"', contenu)
    assert trouve is not None
    return trouve.group(1)


class Elements(HTMLParser):
    """Les éléments `data-cle` (valeur brute et texte), les tuiles et leurs attributs, et les
    balises ouvertes de la page."""

    def __init__(self) -> None:
        super().__init__()
        self.valeurs: dict[str, tuple[str | None, str]] = {}
        self.balises: list[str] = []
        self.tuiles: list[dict[str, str | None]] = []
        self.dans_les_tuiles = 0
        self._cle: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributs = dict(attrs)
        self.balises.append(tag)
        if attributs.get("class") == "tuile":
            self.tuiles.append(attributs)
        if self.tuiles and tag == "span" and len(self.tuiles) <= 3:
            for nom in ("data-domaine", "data-cause", "data-cle"):
                assert nom not in attributs or attributs.get("class") != "tuile"
        cle = attributs.get("data-cle")
        if cle is not None:
            assert cle not in self.valeurs, cle
            self.valeurs[cle] = (attributs.get("data-valeur"), "")
            self._cle = cle

    def handle_endtag(self, tag: str) -> None:
        if tag in ("span", "td"):
            self._cle = None

    def handle_data(self, data: str) -> None:
        if self._cle is not None:
            valeur, texte = self.valeurs[self._cle]
            self.valeurs[self._cle] = (valeur, texte + data)


def lire(contenu: str) -> Elements:
    lecteur = Elements()
    lecteur.feed(contenu)
    return lecteur


def tuiles(contenu: str) -> str:
    debut = contenu.index('<div class="tuiles">')
    return contenu[debut : contenu.index("<section", debut)]


def test_page_heure_de_construction_bandeau_et_seuil(generee: Path, tmp_path: Path) -> None:
    contenu = page(generee, tmp_path)
    assert (
        '<time id="construction" datetime="2026-12-01T03:05:00Z">'
        f"1er décembre 2026 à 4{FINE}h{FINE}05</time>"
    ) in contenu
    assert (
        '<div id="bandeau" hidden>Données de plus de 48 h : la construction quotidienne n\'a pas '
        "tourné, ou a échoué. Lancez <code>systemctl --user start fourx-accueil.service</code> ; "
        "en cas d'échec, <code>journalctl --user -u fourx-accueil.service</code> en donne la "
        "cause.</div>"
    ) in contenu
    assert "if (ecart > 48 * 3600 * 1000)" in contenu
    assert statut(contenu, "economie") == "orange"
    assert statut(contenu, "avancement") == "green"
    assert (
        "Relancer la construction : <code>systemctl --user start fourx-accueil.service" in contenu
    )


def test_page_construction_en_echec(generee: Path, tmp_path: Path) -> None:
    contenu = page(generee, tmp_path, build=construction("partie_generee", "<i>panne</i>"))
    assert statut(contenu, "economie") == "red"
    assert "Économie et jeu : En échec</h2>" in contenu
    assert '<p class="cause" data-cause>construction en échec : &lt;i&gt;panne&lt;/i&gt;' in contenu
    assert "<i>panne</i>" not in contenu


def test_page_echappe_les_titres_de_pull_request(generee: Path, tmp_path: Path) -> None:
    etat = msgspec.structs.replace(
        github(titre='<script>alert("x")</script>'),
        merged=(MergedPull(number=69, title="<u>fusionnée</u>", merged_at="2026-11-30T22:00:00Z"),),
    )
    contenu = page(generee, tmp_path, github=etat)
    assert (
        "<li>#70 &lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt; (ouverte depuis 3 j)</li>"
        in contenu
    )
    assert "<script>alert" not in contenu and "<u>" not in contenu
    assert '<li><span class="jour">lun. 30</span> #69 &lt;u&gt;fusionnée&lt;/u&gt;</li>' in contenu
    assert "<p>Jalon en cours : M2</p>" in contenu


def test_page_place_occupee_et_budget(
    generee: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    contenu = page(generee, tmp_path)
    place = readable_size(homepage.taille(generee))
    assert (
        f"place occupée : parties générées <strong>{place}</strong>, "
        f"parties jouées <strong>0,0\N{NO-BREAK SPACE}Mo</strong> · "
    ) in contenu
    assert "budget dépassé" not in contenu
    monkeypatch.setattr(homepage, "BUDGET_OCTETS", 10)
    assert '· <strong class="depasse">budget dépassé</strong>' in page(generee, tmp_path)


def test_page_parties_jouees_et_regeneration(generee: Path, tmp_path: Path) -> None:
    jouees = tmp_path / "jouees"
    (partie,) = generee.iterdir()
    complete = shutil.copytree(partie, jouees / "20261130-100000-000000")
    plantee = shutil.copytree(partie, jouees / "20261130-110000-000000")
    (plantee / "events" / "trade.parquet").unlink()
    contenu = page(generee, tmp_path, jouees=jouees)
    assert contenu.index(plantee.name) < contenu.index(complete.name)
    assert (
        f"<tr><td>30 nov. à 12{FINE}h{FINE}00</td><td>1</td><td>30</td>"
        '<td class="barre"><div class="piste"><i style="width:100%"></i></div></td>'
        '<td class="etat"><span class="badge no_segments">à régénérer</span>'
        "<br>sans segments : à régénérer<br>"
        f'<code class="regenerer">uv run python -m fourx.tools.segments regenerer {plantee}</code>'
        "</td>" + "<td>—</td>" * 8 + "</tr>"
    ) in contenu
    assert (
        f'<td class="etat"><span class="badge complete">complète</span></td>'
        f'<td data-cle="parties/{complete.name}/money_supply" data-valeur="300000">'
        f"300{FINE}000</td>"
    ) in contenu
    for nom, libelle in homepage.LIBELLES_DES_COLONNES.items():
        assert f'<th><a href="parties.html">{html.escape(libelle)}</a></th>' in contenu, nom
    assert "1 complète ; 1 sans segments : à régénérer" in tuiles(contenu)
    assert "2 parties" in tuiles(contenu)


def test_page_sans_partie_jouee(generee: Path, tmp_path: Path) -> None:
    contenu = page(generee, tmp_path)
    assert "<p>Aucune partie jouée.</p>" in contenu
    assert "0 partie</span>" in tuiles(contenu) and "aucune partie jouée" in tuiles(contenu)


def test_page_sans_partie_generee(tmp_path: Path) -> None:
    (tmp_path / "vide").mkdir()
    contenu = page(tmp_path / "vide", tmp_path)
    assert statut(contenu, "economie") == "red"
    assert "<p>Partie générée : aucune partie générée.</p>" in contenu
    assert '<p class="vide">aucune métrique : partie générée incomplète</p>' in contenu
    assert 'class="carte" id="carte-' not in contenu


def test_page_partie_generee_incomplete(generee: Path, tmp_path: Path) -> None:
    (partie,) = generee.iterdir()
    copie = shutil.copytree(partie, tmp_path / "incomplete" / partie.name)
    (copie / "events" / "trade.parquet").unlink()
    contenu = page(tmp_path / "incomplete", tmp_path)
    assert f"Partie générée : <strong>{partie.name}</strong>, commencée le " in contenu
    assert '<p class="vide">aucune métrique : partie générée incomplète</p>' in contenu


LIBELLES_ATTENDUS = {
    "green": ("Bon", "✓"),
    "orange": ("À surveiller", "!"),
    "red": ("En échec", "✕"),
}


@pytest.mark.parametrize("level", ["green", "orange", "red"])
@pytest.mark.parametrize("domaine", ["economie", "avancement"])
def test_libelle_et_pastille_de_chaque_statut(
    generee: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, domaine: str, level: str
) -> None:
    fonction = "economy_status" if domaine == "economie" else "progress_status"
    monkeypatch.setattr(homepage, fonction, lambda *_: Status(level=level, cause="la cause"))  # type: ignore[arg-type]
    contenu = page(generee, tmp_path)
    libelle, symbole = LIBELLES_ATTENDUS[level]
    titre = "Économie et jeu" if domaine == "economie" else "Avancement du projet"
    pastille = f'<span class="pastille {level}" aria-hidden="true">{symbole}</span>'
    assert (
        f'<section id="{domaine}" data-domaine="{domaine}" data-statut="{level}">'
        f"<h2>{pastille}{titre} : {libelle}</h2>"
        '<p class="cause" data-cause>la cause</p>'
    ) in contenu
    assert (
        f'<a class="tuile" href="#{domaine}"><span class="nom">{titre}</span>'
        f'<span class="statut">{pastille}{libelle}</span><span class="cause">la cause</span></a>'
    ) in contenu
    section = contenu.split(f'data-domaine="{domaine}"')[1].split("</section>")[0]
    assert ("Relancer la construction" in section) is (level != "green")
    bloc = tuiles(contenu)
    assert "data-domaine" not in bloc and "data-cause" not in bloc and "data-cle" not in bloc


def test_chaque_valeur_porte_sa_valeur_brute_et_sa_forme_lisible(
    a_la_main: Path, tmp_path: Path
) -> None:
    (partie,) = a_la_main.iterdir()
    jouees = tmp_path / "jouees"
    shutil.copytree(partie, jouees / partie.name)
    contenu = page(a_la_main, tmp_path, jouees=jouees)
    lus = lire(contenu).valeurs
    attendues = page_values(partie, jouees, github(), construction())
    for cle, valeur in attendues.items():
        assert lus[cle][0] == ("non mesurable" if valeur is None else str(valeur)), cle
    metriques = run_metrics(partie)
    par_fenetre = {
        f"economie/{partie.name}/{serie}/{f.first_tick}": SERIES[serie](f)
        for carte in CARTES
        for serie in carte.series
        for f in metriques.windows
    }
    assert set(lus) == set(attendues) | set(par_fenetre)
    for cle, valeur in par_fenetre.items():
        assert lus[cle][0] == ("non mesurable" if valeur is None else str(valeur)), cle
    for cle, (brute, texte) in lus.items():
        assert brute is not None
        assert texte == readable_text(cle, None if brute == "non mesurable" else int(brute)), cle
    assert lus[f"economie/{partie.name}/destruction_tax_gap/1"] == ("5", "5")
    assert lus[f"economie/{partie.name}/destroyed_sale_tax/1"][0] == "165"


@pytest.mark.parametrize(
    ("cle", "valeur", "texte"),
    [
        ("economie/p/money_supply", 0, "0"),
        ("economie/p/money_supply", 999, "999"),
        ("economie/p/issued", 1000, f"1{FINE}000"),
        ("parties/p/destroyed", 3_824_217, f"3{FINE}824{FINE}217"),
        ("economie/p/destruction_tax_gap", -5, "\N{MINUS SIGN}5"),
        ("economie/p/destruction_tax_gap", -1234, f"\N{MINUS SIGN}1{FINE}234"),
        ("economie/p/price_index", None, "non mesurable"),
        ("economie/p/velocity", 7, f"7{FINE}‰"),
        ("economie/p/idle_share/1", 1000, f"1{FINE}000{FINE}‰"),
        ("economie/p/inequality", 12, f"12{FINE}‰"),
        ("economie/p/money_supply_growth/1", 415_800, f"415{FINE}800"),
        ("economie/p/issued_ore_sale/10001", 462_000, f"462{FINE}000"),
        ("economie/p/destroyed_sale_tax/1", 46_200, f"46{FINE}200"),
        ("avancement/github/freshness", 100_964, f"28{FINE}h{FINE}02"),
        ("avancement/github/freshness", 360_000, f"100{FINE}h{FINE}00"),
        ("avancement/github/freshness", 59, f"0{FINE}h{FINE}00"),
        ("avancement/github/freshness", -120, f"\N{MINUS SIGN}0{FINE}h{FINE}02"),
    ],
)
def test_readable_text(cle: str, valeur: int | None, texte: str) -> None:
    assert readable_text(cle, valeur) == texte


@pytest.mark.parametrize("cle", ["economie/p/autre", "economie/p", "money_supply", ""])
def test_readable_text_cle_inconnue(cle: str) -> None:
    with pytest.raises(ValueError, match="clé sans unité connue"):
        readable_text(cle, None)


@pytest.mark.parametrize(
    ("octets", "texte"),
    [
        (103_130_226, "103,1"),
        (103_150_000, "103,2"),
        (103_149_999, "103,1"),
        (1_234_500_000, f"1{FINE}234,5"),
        (0, "0,0"),
        (49_999, "0,0"),
        (50_000, "0,1"),
    ],
)
def test_readable_size(octets: int, texte: str) -> None:
    assert readable_size(octets) == f"{texte}\N{NO-BREAK SPACE}Mo"


def test_valeur_affichee_html() -> None:
    assert valeur_affichee_html("a/b/velocity", 7) == (
        f'<span data-cle="a/b/velocity" data-valeur="7">7{FINE}‰</span>'
    )
    assert valeur_affichee_html("a/<b>/price_index", None) == (
        '<span data-cle="a/&lt;b&gt;/price_index" data-valeur="non mesurable">non mesurable</span>'
    )


def test_mention_section_orange_et_verte(
    a_la_main: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    orange = page(a_la_main, tmp_path)
    assert statut(orange, "economie") == "orange"
    assert (
        '<p class="mention hors"><span aria-hidden="true">!</span> '
        "hors fourchette sur la fenêtre 1-10000</p>"
    ) in orange
    assert "dans la fourchette sur les 2 fenêtres</p>" in orange
    monkeypatch.setattr(homepage, "generated_game_ranges", lambda tunables=None: LARGES)
    verte = page(a_la_main, tmp_path)
    assert statut(verte, "economie") == "green"
    assert "hors fourchette" not in verte
    assert verte.count("dans la fourchette sur les 2 fenêtres</p>") == 7


def test_mention_singulier_et_pluriel() -> None:
    hors = (
        OutOfRange(first_tick=10_001, last_tick=20_000, value=5, minimum=0, maximum=0),
        OutOfRange(first_tick=30_001, last_tick=40_000, value=5, minimum=0, maximum=0),
    )
    assert homepage.mention(hors[:1], 3).endswith("hors fourchette sur la fenêtre 10001-20000</p>")
    assert homepage.mention(hors, 3).endswith(
        "hors fourchette sur les fenêtres 10001-20000, 30001-40000</p>"
    )
    assert homepage.mention((), 1) == (
        '<p class="mention dans"><span aria-hidden="true">✓</span> '
        "dans la fourchette sur la fenêtre</p>"
    )
    assert homepage.mention((), 4).endswith("dans la fourchette sur les 4 fenêtres</p>")


def test_cartes_non_mesurables_et_carte_de_l_ecart(generee: Path, tmp_path: Path) -> None:
    contenu = page(generee, tmp_path)
    (partie,) = generee.iterdir()
    lus = lire(contenu).valeurs
    assert 'id="figure-economie-price_index"' not in contenu
    assert (
        '<p class="raison">Non mesurable : au moins un minerai n\'a jamais été vendu.</p>'
        in contenu.replace("&#x27;", "'")
    )
    assert lus[f"economie/{partie.name}/price_index"] == ("non mesurable", "non mesurable")
    assert lus[f"economie/{partie.name}/price_index/1"] == ("non mesurable", "non mesurable")
    assert 'id="figure-economie-destruction_tax_gap"' not in contenu
    assert 'id="carte-destruction_tax_gap"' in contenu
    assert 'id="figure-economie-money_supply"' in contenu
    carte = contenu.split('id="carte-price_index"')[1].split('<div class="carte"')[0]
    assert "mention" not in carte


def test_ordre_des_cartes_noms_questions_et_liens(a_la_main: Path, tmp_path: Path) -> None:
    contenu = page(a_la_main, tmp_path)
    positions = [contenu.index(f'id="carte-{c.cle}"') for c in CARTES]
    assert positions == sorted(positions)
    for carte in CARTES:
        nom = carte.nom[0].upper() + carte.nom[1:]
        assert (
            f'<h3><a href="economie.html">{html.escape(nom)}</a></h3>'
            f'<p class="question">{html.escape(carte.question)}</p>'
        ) in contenu, carte.cle
    assert contenu.count('<a href="economie.html">') == len(CARTES)
    assert (
        '<p><a href="avancement.html">Fraîcheur des contrôles de nuit</a> : '
        f'<span data-cle="avancement/github/freshness" data-valeur="7200">2{FINE}h{FINE}00</span>'
    ) in contenu
    (partie,) = a_la_main.iterdir()
    assert (
        '<div class="chiffre"><span class="valeur">émission '
        f'<span data-cle="economie/{partie.name}/issued" data-valeur="1840">1{FINE}840</span>'
        "</span>"
    ) in contenu
    assert "unités de monnaie sur la partie entière, tous motifs</span>" in contenu
    assert "<th>croissance (unités de monnaie)</th>" in contenu


def jalons(*couples: tuple[str, str]) -> tuple[MilestoneState, ...]:
    return tuple(MilestoneState(id=i, status=s) for i, s in couples)


def test_frise_des_jalons() -> None:
    etat = msgspec.structs.replace(
        github(),
        milestones=jalons(("M0", "livré"), ("M1", "livré"), ("M2", "approuvé"), ("M3", "à écrire")),
    )
    assert homepage.frise_des_jalons(etat) == (
        '<ol class="jalons"><li class="fait"><b>M0</b><span>livré</span></li>'
        '<li class="fait"><b>M1</b><span>livré</span></li>'
        '<li class="encours"><b>M2</b><span>approuvé</span></li>'
        '<li class="avenir"><b>M3</b><span>à écrire</span></li></ol>'
    )
    livre_en_cours = msgspec.structs.replace(etat, milestone="M1")
    assert '<li class="fait"><b>M1</b>' in homepage.frise_des_jalons(livre_en_cours)
    sans_ligne = msgspec.structs.replace(etat, milestone=None)
    assert "encours" not in homepage.frise_des_jalons(sans_ligne)


def test_etats_degrades_de_l_avancement(generee: Path, tmp_path: Path) -> None:
    avec_jalons = jalons(("M0", "livré"), ("M2", "approuvé"))
    illisible = msgspec.structs.replace(
        github(erreur="<réseau> injoignable"), milestones=avec_jalons
    )
    contenu = page(generee, tmp_path, github=illisible)
    assert '<ol class="jalons">' in contenu
    assert contenu.count("données GitHub illisibles : &lt;réseau&gt; injoignable") == 3
    assert 'id="figure-avancement-merged"' not in contenu
    sans_jalons = page(generee, tmp_path, github=github(erreur="réseau injoignable"))
    assert sans_jalons.count("données GitHub illisibles : réseau injoignable") == 4
    assert '<ol class="jalons">' not in sans_jalons
    assert '<p class="vide">nuits inconnues</p>' in page(generee, tmp_path)
    feuille_illisible = msgspec.structs.replace(github(), milestone=None)
    assert '<p class="vide">feuille de route illisible</p>' in page(
        generee, tmp_path, github=feuille_illisible
    )
    assert "liste tronquée" not in page(generee, tmp_path)
    tronquee = msgspec.structs.replace(github(), merged_truncated=True)
    assert '<p class="tronquee">liste tronquée</p>' in page(generee, tmp_path, github=tronquee)


def test_nuits_et_fusions_de_l_avancement(generee: Path, tmp_path: Path) -> None:
    nuits = (
        NightState(date="2026-11-30", result="success"),
        NightState(date="2026-12-01", result="failure"),
        NightState(date="2026-12-02", result="none"),
        NightState(date="2026-12-03", result="pending"),
    )
    etat = msgspec.structs.replace(
        github(),
        nights=nuits,
        merged=(
            MergedPull(number=72, title="du jour", merged_at="2026-12-01T01:00:00Z"),
            MergedPull(number=69, title="veille", merged_at="2026-11-30T22:00:00Z"),
        ),
    )
    contenu = page(generee, tmp_path, github=etat)
    assert (
        '<ol class="nuits"><li class="success" title="réussi"><b>✓</b><span>30 nov.</span></li>'
        '<li class="failure" title="échoué"><b>✕</b><span>1er déc.</span></li>'
        '<li class="none" title="aucun passage abouti"><b>–</b><span>2 déc.</span></li>'
        '<li class="pending" title="pas encore passé"><b>…</b><span>3 déc.</span></li></ol>'
        '<p class="legende">✓ réussi · ✕ échoué · – aucun passage abouti · … pas encore passé</p>'
    ) in contenu
    assert "1 fusion sur les sept jours complets ; 1 aujourd'hui" in contenu
    assert (
        '<ul class="pr"><li><span class="jour">aujourd&#x27;hui, en cours</span> #72 du jour</li>'
        '<li><span class="jour">lun. 30</span> #69 veille</li></ul>'
    ) in contenu
    assert 'id="figure-avancement-merged"' in contenu
    assert "aujourd'hui,\\u003cbr\\u003een cours" in contenu


def test_echappement_dans_la_page_et_les_figures(generee: Path, tmp_path: Path) -> None:
    titre = "</script><img src=x onerror=alert(1)> l'a %{x}"
    etat = msgspec.structs.replace(
        github(titre=titre),
        merged=(MergedPull(number=69, title=titre, merged_at="2026-11-30T22:00:00Z"),),
    )
    contenu = page(
        generee, tmp_path, github=etat, build=construction("partie_generee", "<img src=y>")
    )
    elements = lire(contenu)
    assert "img" not in elements.balises
    assert elements.balises.count("script") == contenu.count("</script>")
    assert contenu.count("<script") == contenu.count("</script>")
    assert html.unescape("&lt;/script&gt;&lt;img src=x onerror=alert(1)&gt; l&#x27;a %{x}") in (
        html.unescape(contenu)
    )
    assert "l&#x27;a %{x}" in contenu
    assert "l'a %{x}" in contenu.split('id="figure-avancement-merged"')[1]
    assert "innerHTML" not in homepage.SCRIPT


def test_deux_constructions_identiques(a_la_main: Path, tmp_path: Path) -> None:
    assert page(a_la_main, tmp_path) == page(a_la_main, tmp_path)


@pytest.mark.usefixtures("fuseau_new_york")
def test_dates_a_l_heure_de_paris_sous_un_autre_fuseau(generee: Path, tmp_path: Path) -> None:
    contenu = index_html(
        generee,
        tmp_path / "jouees",
        github(),
        construction(),
        datetime(2026, 12, 1, 23, 30, tzinfo=UTC),
    )
    assert f">2 décembre 2026 à 0{FINE}h{FINE}30</time>" in contenu
    assert date_locale_du_dossier(Path("20261130-232319-143250")) == f"1er déc. à 0{FINE}h{FINE}23"
    assert date_locale_du_dossier(Path("20260801-120000-000000")) == f"1er août à 14{FINE}h{FINE}00"
    assert date_locale_du_dossier(Path("autre")) == "autre"


def test_construire_ecrit_plotly_et_la_page(
    generee: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    exportes: list[str] = []
    monkeypatch.setattr(
        homepage, "exporter", lambda notebook, sortie, parametres: exportes.append(notebook)
    )
    fichier = tmp_path / "github.json"
    fichier.write_bytes(msgspec.json.encode(github()))
    build = tmp_path / "construction.json"
    build.write_bytes(msgspec.json.encode(construction()))
    sortie = tmp_path / "page"
    construire(sortie, generee, tmp_path / "jouees", fichier, build, LUE)
    assert exportes == ["economie", "parties", "avancement"]
    assert sorted(p.name for p in sortie.iterdir()) == ["index.html", "plotly.min.js"]
    assert (sortie / "plotly.min.js").read_text(encoding="utf-8") == str(
        plotly.offline.get_plotlyjs()
    )
    contenu = (sortie / "index.html").read_text(encoding="utf-8")
    assert contenu.count('<script src="plotly.min.js"></script>') == 1
    assert contenu.index('<script src="plotly.min.js">') < contenu.index("</head>")
    for adresse in ("http://", "https://", "https:\\u002f\\u002f", "http:\\u002f\\u002f"):
        assert adresse not in contenu, adresse


def test_page_values_cles_et_valeurs(generee: Path, tmp_path: Path) -> None:
    (partie,) = generee.iterdir()
    valeurs = page_values(partie, tmp_path / "jouees", github(), construction())
    # Les dotations des PNJ : 5 PNJ de la graine 1, 60 000 chacun.
    assert valeurs[f"economie/{partie.name}/money_supply"] == 300_000
    # Aucune sortie sur une masse non nulle : une vitesse de 0.
    assert valeurs[f"economie/{partie.name}/velocity"] == 0
    assert valeurs["avancement/github/freshness"] == 7200
    assert {c.split("/")[0] for c in valeurs} == {"economie", "avancement"}
    assert page_values(None, tmp_path, github(erreur="x"), construction()) == {
        "avancement/github/freshness": None
    }


def test_values_html_et_pulls_html() -> None:
    assert values_html({"a/b/velocity": 7, "a/b/price_index": None}, "x.html") == (
        '<ul><li><a href="x.html">vitesse de circulation (‰)</a> : '
        '<span data-cle="a/b/velocity">7</span></li>'
        '<li><a href="x.html">indice de prix (‰)</a> : '
        '<span data-cle="a/b/price_index">non mesurable</span></li></ul>'
    )
    assert "<li>aucune</li>" in pulls_html(
        msgspec.structs.replace(github(), open_pulls=(), merged=())
    )


def test_date_du_dossier() -> None:
    assert date_du_dossier(Path("20261130-202319-143250")) == "2026-11-30 20:23:19 UTC"
    assert date_du_dossier(Path("autre")) == "autre"


@pytest.mark.lent
def test_commande_echappe_aussi_dans_le_notebook_exporte(generee: Path, tmp_path: Path) -> None:
    fichier = tmp_path / "github.json"
    fichier.write_bytes(msgspec.json.encode(github(titre="<b>titre</b>")))
    build = tmp_path / "construction.json"
    build.write_bytes(msgspec.json.encode(construction()))
    sortie = tmp_path / "page"
    arguments = [
        "--sortie", str(sortie), "--parties-generees", str(generee),
        "--parties", str(tmp_path / "jouees"), "--github", str(fichier),
        "--construction", str(build),
    ]  # fmt: skip
    assert principal(arguments) == 0
    assert sorted(p.name for p in sortie.iterdir()) == [
        "avancement.html",
        "economie.html",
        "index.html",
        "parties.html",
        "plotly.min.js",
    ]
    assert "&lt;b&gt;titre&lt;/b&gt;" in (sortie / "index.html").read_text(encoding="utf-8")
    exporte = (sortie / "avancement.html").read_text(encoding="utf-8")
    assert "&lt;b&gt;titre&lt;/b&gt;" in exporte.replace("\\u0026", "&")
    assert "\\u003Cb\\u003Etitre" not in exporte
