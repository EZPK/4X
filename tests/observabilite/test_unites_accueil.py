"""Tests des unités systemd de la construction quotidienne et de `outils/accueil.sh`
(docs/designs/niveau-2-m2-observabilite.md, Technical Plan, point 9 ; plan détaillé, point 11) :
étapes, relance, écriture limitée, aucun chemin en écriture dans le dépôt de travail hors
d'`observabilite/`, `GIT_CEILING_DIRECTORIES`, vérification de la racine du clone, marqueurs,
minuteur. Le script est aussi lancé, avec de faux `git` et `make`."""

import os
import re
import stat
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SERVICE = RACINE / "outils" / "systemd" / "fourx-accueil.service"
MINUTEUR = RACINE / "outils" / "systemd" / "fourx-accueil.timer"
SCRIPT = RACINE / "outils" / "accueil.sh"
# Le contrôle de mutation copie le projet dans `mutants/`, sans le Makefile (`also_copy` de
# setup.cfg) : le Makefile est lu à la racine du dépôt git, qui contient `mutants/`.
MAKEFILE = (
    Path(
        subprocess.run(
            ["git", "-C", str(RACINE), "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    )
    / "Makefile"
)
MARQUEURS = {"@FOURX_DIR@", "@FOURX_PARTIES@", "@UV_DIR@", "@PYTHON@"}
DEPOT_ANONYME = "https://github.com/EZPK/4X.git"
ECRITURE_PERMISE = ["@FOURX_DIR@", "%h/.cache/uv", "%h/.local/share/uv/python"]


def directives(chemin: Path) -> dict[str, list[tuple[str, str]]]:
    """Les directives d'une unité, par section, dans l'ordre ; une clé peut se répéter."""
    sections: dict[str, list[tuple[str, str]]] = {}
    courante = ""
    for ligne in chemin.read_text(encoding="utf-8").splitlines():
        if not ligne.strip() or ligne.startswith("#"):
            continue
        if ligne.startswith("["):
            courante = ligne.strip("[]")
            sections[courante] = []
            continue
        cle, _, valeur = ligne.partition("=")
        sections[courante].append((cle, valeur))
    return sections


def valeurs(section: list[tuple[str, str]], cle: str) -> list[str]:
    return [v for c, v in section if c == cle]


def test_service_un_seul_passage_dans_observabilite() -> None:
    service = directives(SERVICE)["Service"]
    assert valeurs(service, "Type") == ["oneshot"]
    assert valeurs(service, "WorkingDirectory") == ["@FOURX_DIR@"]


def test_service_environnement() -> None:
    assert valeurs(directives(SERVICE)["Service"], "Environment") == [
        "FOURX_DIR=@FOURX_DIR@",
        "FOURX_PARTIES=@FOURX_PARTIES@",
        "PATH=@UV_DIR@:/usr/bin:/bin",
        "UV_PYTHON=@PYTHON@",
        "UV_PYTHON_DOWNLOADS=never",
        "GIT_TERMINAL_PROMPT=0",
        "GIT_CEILING_DIRECTORIES=@FOURX_DIR@",
    ]


def test_service_etapes_clone_anonyme_puis_script_du_clone() -> None:
    service = directives(SERVICE)["Service"]
    assert valeurs(service, "ExecStartPre") == [
        "/bin/sh -c 'test -d @FOURX_DIR@/depot/.git || git -c credential.helper= clone "
        f"--quiet {DEPOT_ANONYME} @FOURX_DIR@/depot'"
    ]
    assert valeurs(service, "ExecStart") == ["/bin/sh @FOURX_DIR@/depot/outils/accueil.sh"]


def test_service_relance_dix_fois_au_plus() -> None:
    unite = directives(SERVICE)
    assert valeurs(unite["Service"], "Restart") == ["on-failure"]
    assert valeurs(unite["Service"], "RestartSec") == ["60"]
    assert valeurs(unite["Unit"], "StartLimitIntervalSec") == ["15min"]
    assert valeurs(unite["Unit"], "StartLimitBurst") == ["10"]


def test_service_ecriture_limitee_a_observabilite_et_au_cache_d_uv() -> None:
    service = directives(SERVICE)["Service"]
    assert valeurs(service, "ProtectHome") == ["read-only"]
    [permis] = valeurs(service, "ReadWritePaths")
    assert permis.split() == ECRITURE_PERMISE
    assert not [c for c, _ in service if c in {"ReadWriteDirectories", "BindPaths"}]


def test_installation_verifie_les_memes_limites_que_le_service() -> None:
    """Les témoins d'écriture sont lancés avec les directives lues dans l'unité installée."""
    makefile = MAKEFILE.read_text(encoding="utf-8")
    assert 'installe="$(UNITES_SYSTEMD)/fourx-accueil.service"' in makefile
    assert "protection=$$(grep '^ProtectHome=' \"$$installe\")" in makefile
    assert 'ecriture=$$(grep \'^ReadWritePaths=\' "$$installe" | sed "s|%h|$(HOME)|g")' in (
        makefile
    )
    assert makefile.count('-p "$$protection" -p "$$ecriture"') == 2
    assert "OBSERVABILITE := $(RACINE)/observabilite" in makefile


def test_marqueurs_tous_remplaces_a_l_installation() -> None:
    trouves = set()
    for unite in (SERVICE, MINUTEUR):
        trouves |= set(re.findall(r"@[A-Z_]+@", unite.read_text(encoding="utf-8")))
    assert trouves == MARQUEURS
    makefile = MAKEFILE.read_text(encoding="utf-8")
    for marqueur in MARQUEURS:
        assert f'-e "s|{marqueur}|' in makefile


def test_minuteur_chaque_jour_a_3_h_avec_rattrapage() -> None:
    minuteur = directives(MINUTEUR)
    assert valeurs(minuteur["Timer"], "OnCalendar") == ["*-*-* 03:00:00"]
    assert valeurs(minuteur["Timer"], "Persistent") == ["true"]
    assert valeurs(minuteur["Install"], "WantedBy") == ["timers.target"]


def test_script_commandes_dans_l_ordre() -> None:
    lignes = SCRIPT.read_text(encoding="utf-8").splitlines()
    texte = "\n".join(ligne for ligne in lignes if not ligne.lstrip().startswith("#"))
    ordre = [
        "set -eu",
        "git rev-parse --show-toplevel",
        'if [ "$racine" != "$clone" ]; then',
        f"git -c credential.helper= fetch --quiet {DEPOT_ANONYME} main",
        "git checkout --quiet --force --detach FETCH_HEAD",
        "git clean --quiet -fdx -e .venv",
        "make accueil",
    ]
    positions = [texte.index(commande) for commande in ordre]
    assert positions == sorted(positions)


# --- Le script lancé, avec de faux git et make


@pytest.fixture
def clone(tmp_path: Path) -> Path:
    """Un faux clone, qui contient une copie du script."""
    dossier = tmp_path / "observabilite" / "depot"
    (dossier / "outils").mkdir(parents=True)
    (dossier / "outils" / "accueil.sh").write_bytes(SCRIPT.read_bytes())
    return dossier


def faux_outils(tmp_path: Path, racine_git: Path, echec: str = "") -> tuple[Path, Path]:
    """De faux `git` et `make` qui notent leurs arguments ; `git rev-parse` rend `racine_git` ;
    la sous-commande `echec` de git échoue."""
    outils = tmp_path / "bin"
    outils.mkdir()
    journal = tmp_path / "journal"
    faux = {
        "git": f"""#!/bin/sh
echo "git $*" >> {journal}
case "$*" in
  *rev-parse*) echo {racine_git} ;;
  *{echec or "@@@"}*) exit 1 ;;
esac
""",
        "make": f'#!/bin/sh\necho "make $*" >> {journal}\n',
    }
    for nom, contenu in faux.items():
        chemin = outils / nom
        chemin.write_text(contenu, encoding="utf-8")
        chemin.chmod(chemin.stat().st_mode | stat.S_IXUSR)
    return outils, journal


def lancer(clone: Path, outils: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["/bin/sh", str(clone / "outils" / "accueil.sh")],
        cwd="/",
        env={**os.environ, "PATH": f"{outils}:/usr/bin:/bin"},
        capture_output=True,
        text=True,
        check=False,
    )


def test_script_met_a_jour_le_clone_puis_lance_make_accueil(tmp_path: Path, clone: Path) -> None:
    outils, journal = faux_outils(tmp_path, clone.resolve())
    resultat = lancer(clone, outils)
    assert resultat.returncode == 0, resultat.stderr
    assert journal.read_text(encoding="utf-8").splitlines() == [
        "git rev-parse --show-toplevel",
        f"git -c credential.helper= fetch --quiet {DEPOT_ANONYME} main",
        "git checkout --quiet --force --detach FETCH_HEAD",
        "git clean --quiet -fdx -e .venv",
        "make accueil",
    ]


def test_script_refuse_une_racine_git_qui_n_est_pas_le_clone(tmp_path: Path, clone: Path) -> None:
    outils, journal = faux_outils(tmp_path, tmp_path.resolve())
    resultat = lancer(clone, outils)
    assert resultat.returncode == 1
    assert "racine git inattendue" in resultat.stderr
    assert journal.read_text(encoding="utf-8").splitlines() == ["git rev-parse --show-toplevel"]


@pytest.mark.parametrize("echec", ["fetch", "checkout", "clean"])
def test_script_s_arrete_si_la_mise_a_jour_echoue(tmp_path: Path, clone: Path, echec: str) -> None:
    outils, journal = faux_outils(tmp_path, clone.resolve(), echec=echec)
    resultat = lancer(clone, outils)
    assert resultat.returncode != 0
    assert "make accueil" not in journal.read_text(encoding="utf-8")


def test_script_sort_en_erreur_si_make_echoue(tmp_path: Path, clone: Path) -> None:
    outils, _ = faux_outils(tmp_path, clone.resolve())
    (outils / "make").write_text("#!/bin/sh\nexit 2\n", encoding="utf-8")
    assert lancer(clone, outils).returncode == 2
