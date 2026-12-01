"""Comparaison du panneau de métriques (docs/designs/niveau-2-m2-observabilite.md, Technical Plan,
points 7 et 13 ; plan détaillé, point 12).

Chemin protégé, bibliothèque standard seulement. Lancé depuis la copie de `main` :

    panneau.py <partie main> <partie branche> <code main> <code branche>

1. lit les quatre versions dans les deux versions du code (`versions.py`) ;
2. lit les deux `grandeurs.json` et le `invariants.jsonl` de la branche ;
3. écrit le panneau en Markdown sur sa sortie : les versions changées, la partie entière, les
   seules fenêtres en écart, les violations d'invariants de la branche.

Codes de sortie :
- 1 « violation d'invariant dans la partie de la branche », quelles que soient les versions ;
- 1 « grandeurs différentes sans changement de version » : une grandeur diffère (une clé présente
  d'un seul côté est un écart) et aucune version n'a changé ;
- 0 sinon (un écart avec une version changée est affiché, et le contrôle réussit) ;
- 2 sur une entrée manquante ou illisible : `grandeurs.json` ou `invariants.jsonl` absent ou
  mal formé, constante de version introuvable.

Les textes venus de la branche (clés, détails des violations) sont affichés en code, échappés.
"""

import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from versions import VERSIONS, lire_textes, lire_versions  # noqa: E402

GRANDEURS = "grandeurs.json"
INVARIANTS = "invariants.jsonl"
PARTIE = "partie"
ORDRE = ("money_supply", "issued", "destroyed", "inequality", "velocity")
VIOLATION = "violation d'invariant dans la partie de la branche"
SANS_VERSION = "grandeurs différentes sans changement de version"

Grandeurs = dict[str, int | None]


class ErreurEntree(Exception):
    pass


def echapper(texte: str) -> str:
    """Un texte venu de la branche, affiché en code sur une seule ligne."""
    propre = texte.replace("`", "\\u0060").replace("\n", "\\n").replace("\r", "\\r")
    return "`" + propre.replace("|", "\\|") + "`"


def est_entier(valeur: Any) -> bool:
    return isinstance(valeur, int) and not isinstance(valeur, bool)


def lire_grandeurs(partie: Path) -> Grandeurs:
    chemin = partie / GRANDEURS
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as erreur:
        raise ErreurEntree(f"{chemin} illisible : {erreur}") from erreur
    if not isinstance(donnees, dict) or not all(
        isinstance(cle, str) and (valeur is None or est_entier(valeur))
        for cle, valeur in donnees.items()
    ):
        raise ErreurEntree(f"{chemin} : un objet de clés textes et de valeurs entières ou null")
    return donnees


def lire_violations(partie: Path) -> list[tuple[int, int, str]]:
    chemin = partie / INVARIANTS
    try:
        lignes = chemin.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as erreur:
        raise ErreurEntree(f"{chemin} illisible : {erreur}") from erreur
    violations = []
    for numero, ligne in enumerate(lignes, start=1):
        if not ligne.strip():
            continue
        try:
            objet = json.loads(ligne)
        except json.JSONDecodeError as erreur:
            raise ErreurEntree(f"{chemin}, ligne {numero} : JSON invalide") from erreur
        if not (
            isinstance(objet, dict)
            and est_entier(objet.get("invariant"))
            and est_entier(objet.get("tick"))
            and isinstance(objet.get("detail"), str)
        ):
            raise ErreurEntree(f"{chemin}, ligne {numero} : violation mal formée")
        violations.append((objet["invariant"], objet["tick"], objet["detail"]))
    return violations


def lire_les_versions(code: Path, cote: str) -> dict[str, int]:
    versions = lire_versions(lire_textes(code))
    manquantes = [nom for nom, valeur in versions.items() if valeur is None]
    if manquantes:
        noms = ", ".join(manquantes)
        raise ErreurEntree(f"constante de version introuvable côté {cote} : {noms}")
    return {nom: valeur for nom, valeur in versions.items() if valeur is not None}


def texte_de(valeur: int | None, presente: bool) -> str:
    if not presente:
        return "absente"
    return "non mesurable" if valeur is None else str(valeur)


def ecart_de(cle: str, main: Grandeurs, branche: Grandeurs) -> str:
    """L'écart d'une clé, ou une chaîne vide si les deux côtés sont égaux."""
    if (cle in main) != (cle in branche):
        return "clé d'un seul côté"
    a, b = main[cle], branche[cle]
    if a == b:
        return ""
    if a is None or b is None:
        return "mesurable d'un seul côté"
    return f"{b - a:+d}"


def ligne_du_tableau(cle: str, main: Grandeurs, branche: Grandeurs) -> str:
    valeur_main = texte_de(main.get(cle), cle in main)
    valeur_branche = texte_de(branche.get(cle), cle in branche)
    ecart = ecart_de(cle, main, branche) or "—"
    return f"| {echapper(cle)} | {valeur_main} | {valeur_branche} | {ecart} |"


def ordre_des_cles(cles: set[str]) -> list[str]:
    """Les clés par fenêtre (premier tick croissant), la partie entière à part, chaque grandeur
    dans l'ordre du document ; une clé d'une autre forme vient à la fin."""

    def rang(cle: str) -> tuple[int, int, int, str]:
        fenetre, _, grandeur = cle.partition("/")
        if fenetre == PARTIE:
            position = 0
        elif fenetre.isdigit():
            position = 1
        else:
            position = 2
        numero = int(fenetre) if fenetre.isdigit() else 0
        indice = ORDRE.index(grandeur) if grandeur in ORDRE else len(ORDRE)
        return (position, numero, indice, cle)

    return sorted(cles, key=rang)


def panneau(
    versions_main: dict[str, int],
    versions_branche: dict[str, int],
    main: Grandeurs,
    branche: Grandeurs,
    violations: list[tuple[int, int, str]],
) -> tuple[str, int]:
    """Le panneau en Markdown et le code de sortie."""
    lignes = ["## Panneau de métriques", ""]
    changees = [
        (nom, versions_main[nom], versions_branche[nom])
        for _, nom in VERSIONS
        if versions_main[nom] != versions_branche[nom]
    ]
    if changees:
        lignes += ["**Versions changées :**", ""]
        lignes += [f"- `{nom}` : {avant} → {apres}" for nom, avant, apres in changees]
    else:
        lignes.append("Aucune version changée.")
    cles = ordre_des_cles(set(main) | set(branche))
    entiere = [c for c in cles if c.partition("/")[0] == PARTIE]
    fenetres = [c for c in cles if c.partition("/")[0] != PARTIE and ecart_de(c, main, branche)]
    lignes += ["", "### Partie entière", "", "| Grandeur | main | branche | écart |"]
    lignes.append("| :-- | --: | --: | :-- |")
    lignes += [ligne_du_tableau(cle, main, branche) for cle in entiere]
    if fenetres:
        lignes += ["", "### Fenêtres en écart", "", "| Clé | main | branche | écart |"]
        lignes.append("| :-- | --: | --: | :-- |")
        lignes += [ligne_du_tableau(cle, main, branche) for cle in fenetres]
    else:
        lignes += ["", "Aucune fenêtre en écart."]
    if violations:
        lignes += ["", "### Violations d'invariants de la branche", ""]
        lignes += [
            f"- invariant {invariant}, tick {tick} : {echapper(detail)}"
            for invariant, tick, detail in violations
        ]
    ecarts = any(ecart_de(c, main, branche) for c in cles)
    if violations:
        verdict, code = VIOLATION, 1
    elif ecarts and not changees:
        verdict, code = SANS_VERSION, 1
    elif ecarts:
        verdict, code = "grandeurs différentes, version changée : écart annoncé", 0
    else:
        verdict, code = "grandeurs identiques", 0
    lignes += ["", f"**Résultat :** {verdict}"]
    return "\n".join(lignes) + "\n", code


def principal(arguments: list[str]) -> int:
    if len(arguments) != 4:
        print(
            "usage : panneau.py <partie main> <partie branche> <code main> <code branche>",
            file=sys.stderr,
        )
        return 2
    partie_main, partie_branche, code_main, code_branche = (Path(a) for a in arguments)
    try:
        versions_main = lire_les_versions(code_main, "main")
        versions_branche = lire_les_versions(code_branche, "branche")
        main = lire_grandeurs(partie_main)
        branche = lire_grandeurs(partie_branche)
        violations = lire_violations(partie_branche)
    except ErreurEntree as erreur:
        print(f"erreur d'entrée : {erreur}", file=sys.stderr)
        return 2
    texte, code = panneau(versions_main, versions_branche, main, branche, violations)
    print(texte, end="")
    return code


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
