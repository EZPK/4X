"""Lanceur du panneau de métriques (docs/designs/niveau-2-m2-observabilite.md, Technical Plan,
points 7 et 13 ; plan détaillé, point 12).

Chemin protégé, bibliothèque standard seulement. Lancé à la racine du code de la branche :

    panneau_local.py --base <commit>

1. extrait la base (le commit côté `main`) dans un worktree temporaire et y installe les
   dépendances (`uv sync --locked`, même procédé que `mutation.py`) ;
2. joue la partie générée de chaque côté (`panel jouer`, `PYTHONHASHSEED=0`), les deux en même
   temps, en gardant leur sortie pour lui ;
3. lance `panneau.py` de la base sur les deux dossiers de partie, n'affiche que sa sortie et rend
   son code ;
4. retire le worktree.

Rend 2 si une installation ou une partie échoue. Les commandes sont injectables
(`main(argv, commandes)`), comme dans `canaris.main`, pour les tests.
"""

import argparse
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

COMMANDES = {
    "installer": "uv sync --locked",
    "jouer": "uv run --locked python -m fourx.tools.panel jouer {parties}",
    "comparer": (
        "{python} .github/scripts/panneau.py {partie_main} {partie_branche} {code_main} "
        "{code_branche}"
    ),
}
FIN_DE_SORTIE = 4000


class ErreurEntree(Exception):
    pass


def environnement() -> dict[str, str]:
    return os.environ | {"PYTHONHASHSEED": "0"}


def lancer(commande: str, dossier: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", "-c", commande],
        cwd=dossier,
        env=environnement(),
        capture_output=True,
        text=True,
        check=False,
    )


def signaler(titre: str, stdout: str, stderr: str) -> None:
    print(titre, file=sys.stderr)
    print(stdout[-FIN_DE_SORTIE:], stderr[-FIN_DE_SORTIE:], sep="\n", file=sys.stderr)


def git(dossier: Path, *arguments: str) -> None:
    subprocess.run(["git", *arguments], cwd=dossier, check=True, capture_output=True, text=True)


def jouer_les_deux(commande: str, cotes: dict[str, tuple[Path, Path]]) -> dict[str, Path]:
    """Joue la partie générée de chaque côté, en même temps : `cotes` donne, par côté, le dossier
    du code et le dossier des parties. Rend le dossier de partie de chaque côté, lu sur la
    dernière ligne de sa sortie."""
    processus = {
        cote: subprocess.Popen(
            ["bash", "-c", commande.format(parties=shlex.quote(str(parties)))],
            cwd=code,
            env=environnement(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        for cote, (code, parties) in cotes.items()
    }
    sorties = {cote: p.communicate() for cote, p in processus.items()}
    dossiers: dict[str, Path] = {}
    echecs = []
    for cote, (stdout, stderr) in sorties.items():
        lignes = stdout.strip().splitlines()
        dossier = Path(lignes[-1]) if lignes else None
        if processus[cote].returncode != 0 or dossier is None or not dossier.is_dir():
            signaler(f"la partie générée côté {cote} a échoué", stdout, stderr)
            echecs.append(cote)
        else:
            dossiers[cote] = dossier
    if echecs:
        raise ErreurEntree(f"partie générée en échec côté {' et '.join(echecs)}")
    return dossiers


def comparer(base: str, branche: Path, temporaire: Path, commandes: dict[str, str]) -> int:
    copie = temporaire / "base"
    git(branche, "worktree", "add", "--detach", str(copie), base)
    try:
        installation = lancer(commandes["installer"], copie)
        if installation.returncode != 0:
            signaler("l'installation de la base a échoué", installation.stdout, installation.stderr)
            raise ErreurEntree("installation de la base en échec")
        parties = jouer_les_deux(
            commandes["jouer"],
            {
                "main": (copie, temporaire / "parties-main"),
                "branche": (branche, temporaire / "parties-branche"),
            },
        )
        comparaison = lancer(
            commandes["comparer"].format(
                python=shlex.quote(sys.executable),
                partie_main=shlex.quote(str(parties["main"])),
                partie_branche=shlex.quote(str(parties["branche"])),
                code_main=shlex.quote(str(copie)),
                code_branche=shlex.quote(str(branche)),
            ),
            copie,
        )
        print(comparaison.stdout, end="")
        print(comparaison.stderr, end="", file=sys.stderr)
        return comparaison.returncode
    finally:
        git(branche, "worktree", "remove", "--force", str(copie))


def main(argv: list[str] | None = None, commandes: dict[str, str] | None = None) -> int:
    analyseur = argparse.ArgumentParser(description="Lanceur du panneau de métriques")
    analyseur.add_argument("--base", required=True)
    options = analyseur.parse_args(argv)
    try:
        with tempfile.TemporaryDirectory(prefix="panneau-") as temporaire:
            return comparer(options.base, Path.cwd(), Path(temporaire), commandes or COMMANDES)
    except (ErreurEntree, OSError, subprocess.CalledProcessError) as erreur:
        print(f"erreur : {erreur}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
