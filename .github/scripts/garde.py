"""Logique du contrôle de garde.

Niveau 2 de M0 : Technical Plan, point 8 ; plan détaillé, point 18.
Niveau 2 de M1 : plan détaillé, point 11 (étiquette « références régénérées »,
montée de RULES_REVISION de un quand les références changent).
Niveau 2 de M2 : Technical Plan, point 7 ; plan détaillé, point 12 (étiquettes « version
changée » et « fourchettes changées », bloc des versions changées ; les versions sont lues par
`versions.py`, sans exécuter le code de la branche).

Aucun appel réseau : le workflow fournit les données et applique le résultat.
Codes de sortie : 0 analyse faite, 2 erreur d'entrée.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motifs import est_couvert, lire_fichier_motifs  # noqa: E402
from versions import VERSIONS, lire_textes, lire_version  # noqa: E402

ETIQUETTE = "fichiers protégés modifiés"
ETIQUETTE_REFERENCES = "références régénérées"
ETIQUETTE_VERSION = "version changée"
ETIQUETTE_FOURCHETTES = "fourchettes changées"
DOSSIER_REFERENCES = "tests/references/"
FICHIER_FOURCHETTES = "src/fourx/tools/ranges.py"
NOM_REVISION = "RULES_REVISION"
FICHIER_REVISION = next(chemin for chemin, nom in VERSIONS if nom == NOM_REVISION)
DEBUT = "<!-- garde:debut -->"
FIN = "<!-- garde:fin -->"
DEBUT_VERSIONS = "<!-- garde-versions:debut -->"
FIN_VERSIONS = "<!-- garde-versions:fin -->"
RENVOI_PANNEAU = "L'écart est dans le résumé de la tâche panneau."


class ErreurEntree(Exception):
    pass


def lire_fichiers_modifies(texte: str) -> list[tuple[str, str | None]]:
    """Lit un objet JSON par ligne : {"filename": …, "previous_filename": … ou null}."""
    fichiers: list[tuple[str, str | None]] = []
    for numero, ligne in enumerate(texte.splitlines(), start=1):
        if not ligne.strip():
            continue
        try:
            objet = json.loads(ligne)
        except json.JSONDecodeError as erreur:
            raise ErreurEntree(f"ligne {numero} : JSON invalide") from erreur
        if not isinstance(objet, dict) or not isinstance(objet.get("filename"), str):
            raise ErreurEntree(f"ligne {numero} : champ filename manquant")
        ancien = objet.get("previous_filename")
        fichiers.append((objet["filename"], ancien if isinstance(ancien, str) else None))
    return fichiers


def echapper(nom: str) -> str:
    return "`" + nom.replace("`", "\\u0060").replace("\n", "\\n").replace("\r", "\\r") + "`"


def retirer_bloc(description: str, debut_bloc: str = DEBUT, fin_bloc: str = FIN) -> str:
    """Retire chaque bloc délimité par `debut_bloc` et `fin_bloc`, pour qu'il n'y en ait jamais
    deux."""
    while True:
        debut = description.find(debut_bloc)
        fin = description.find(fin_bloc, debut + 1)
        if debut == -1 or fin == -1:
            return description
        description = (description[:debut] + description[fin + len(fin_bloc) :]).lstrip("\n")


def construire_bloc(lignes: list[str], debut_bloc: str = DEBUT, fin_bloc: str = FIN) -> str:
    return "\n".join([debut_bloc, *lignes, fin_bloc])


def bloc_des_proteges(proteges: list[str]) -> str:
    lignes = ["**Fichiers protégés modifiés (contrôle de garde) :**", ""]
    return construire_bloc(lignes + [f"- {echapper(nom)}" for nom in proteges])


def versions_changees(
    versions_base: dict[str, str], versions_tete: dict[str, str]
) -> list[tuple[str, int | None, int | None]]:
    """Les versions qui diffèrent entre la base et la tête : (nom, base, tête). Les noms viennent
    de `VERSIONS` et les valeurs sont des entiers : aucun texte de la branche."""
    changees = []
    for chemin, nom in VERSIONS:
        base = lire_version(versions_base.get(chemin, ""), nom)
        tete = lire_version(versions_tete.get(chemin, ""), nom)
        if base != tete:
            changees.append((nom, base, tete))
    return changees


def bloc_des_versions(changees: list[tuple[str, int | None, int | None]]) -> str:
    def valeur(v: int | None) -> str:
        return "illisible" if v is None else str(v)

    lignes = ["**Versions changées (contrôle de garde) :**", ""]
    lignes += [f"- `{nom}` : {valeur(base)} → {valeur(tete)}" for nom, base, tete in changees]
    lignes += ["", RENVOI_PANNEAU]
    return construire_bloc(lignes, DEBUT_VERSIONS, FIN_VERSIONS)


def controler_revision(
    fichiers: list[tuple[str, str | None]],
    versions_base: dict[str, str],
    versions_tete: dict[str, str],
    references_tete: list[str],
) -> str:
    """Renvoie un message d'erreur, ou une chaîne vide si la règle « plus un » est tenue."""
    if not touche_references(fichiers):
        return ""
    base = lire_version(versions_base.get(FICHIER_REVISION, ""), NOM_REVISION)
    tete = lire_version(versions_tete.get(FICHIER_REVISION, ""), NOM_REVISION)
    if base is None or tete is None:
        return "RULES_REVISION illisible dans la base ou dans la tête"
    if tete != base + 1:
        return f"RULES_REVISION doit passer de {base} à {base + 1}, pas à {tete}"
    dossiers = sorted(n for n in references_tete if n.startswith("rules-"))
    if dossiers != [f"rules-{tete}"]:
        return f"tests/references/ doit contenir le seul dossier rules-{tete}, pas {dossiers}"
    return ""


def touche_references(fichiers: list[tuple[str, str | None]]) -> bool:
    return any(
        nom.startswith(DOSSIER_REFERENCES) or (ancien or "").startswith(DOSSIER_REFERENCES)
        for nom, ancien in fichiers
    )


def touche_fourchettes(fichiers: list[tuple[str, str | None]]) -> bool:
    return any(FICHIER_FOURCHETTES in (nom, ancien) for nom, ancien in fichiers)


def decision(present: bool, voulu: bool) -> str:
    if voulu:
        return "rien" if present else "poser"
    return "retirer" if present else "rien"


def analyser(
    motifs: list[str],
    fichiers: list[tuple[str, str | None]],
    evenement: dict[str, Any],
    versions_base: dict[str, str] | None = None,
    versions_tete: dict[str, str] | None = None,
    references_tete: list[str] | None = None,
) -> dict[str, Any]:
    """`versions_base` et `versions_tete` : le texte des fichiers des versions, par chemin."""
    versions_base = versions_base or {}
    versions_tete = versions_tete or {}
    pull_request = evenement.get("pull_request")
    if not isinstance(pull_request, dict):
        raise ErreurEntree("l'événement ne contient pas de pull request")
    description = str(pull_request.get("body") or "")
    presentes = {
        str(etiquette.get("name"))
        for etiquette in pull_request.get("labels") or []
        if isinstance(etiquette, dict)
    }
    proteges: list[str] = []
    for nom, ancien in fichiers:
        if est_couvert(nom, motifs) or (ancien is not None and est_couvert(ancien, motifs)):
            if nom not in proteges:
                proteges.append(nom)
    sans_bloc = retirer_bloc(retirer_bloc(description), DEBUT_VERSIONS, FIN_VERSIONS)
    changees = versions_changees(versions_base, versions_tete)
    blocs = ([bloc_des_proteges(proteges)] if proteges else []) + (
        [bloc_des_versions(changees)] if changees else []
    )
    if blocs:
        nouvelle = "\n\n".join(blocs) + ("\n\n" + sans_bloc if sans_bloc else "\n")
    else:
        nouvelle = sans_bloc
    choix = decision(ETIQUETTE in presentes, bool(proteges))
    resume = bloc_des_proteges(proteges) if proteges else "Aucun chemin protégé modifié."
    if changees:
        resume += "\n\n" + bloc_des_versions(changees)
    references = touche_references(fichiers)
    erreur = controler_revision(fichiers, versions_base, versions_tete, references_tete or [])
    if erreur:
        resume += f"\n\n**Révision des règles :** {erreur}"
    return {
        "etiquette": choix,
        "etiquettes": [
            {"nom": ETIQUETTE, "decision": choix},
            {
                "nom": ETIQUETTE_REFERENCES,
                "decision": decision(ETIQUETTE_REFERENCES in presentes, references),
            },
            {
                "nom": ETIQUETTE_VERSION,
                "decision": decision(ETIQUETTE_VERSION in presentes, bool(changees)),
            },
            {
                "nom": ETIQUETTE_FOURCHETTES,
                "decision": decision(
                    ETIQUETTE_FOURCHETTES in presentes, touche_fourchettes(fichiers)
                ),
            },
        ],
        "description": nouvelle,
        "resume": resume,
        "erreur": erreur,
    }


def lire_facultatif(chemin: str | None) -> str:
    """Contenu d'un fichier fourni par le workflow ; vide si l'option manque."""
    return Path(chemin).read_text(encoding="utf-8") if chemin else ""


def lire_dossier_des_versions(dossier: str | None) -> dict[str, str]:
    """Le texte des fichiers des versions, rangés à leur chemin sous `dossier` par le workflow ;
    vide si l'option manque."""
    return lire_textes(Path(dossier)) if dossier else {}


def principal(arguments: list[str]) -> int:
    analyseur = argparse.ArgumentParser(description="Contrôle de garde")
    analyseur.add_argument("--chemins", required=True)
    analyseur.add_argument("--fichiers", required=True)
    analyseur.add_argument("--evenement", required=True)
    analyseur.add_argument("--sortie", required=True)
    analyseur.add_argument("--versions-base", help="fichiers des versions de la base")
    analyseur.add_argument("--versions-tete", help="fichiers des versions de la tête")
    analyseur.add_argument("--references-tete", help="noms du dossier tests/references/ de la tête")
    options = analyseur.parse_args(arguments)
    try:
        motifs = lire_fichier_motifs(Path(options.chemins))
        fichiers = lire_fichiers_modifies(Path(options.fichiers).read_text(encoding="utf-8"))
        evenement = json.loads(Path(options.evenement).read_text(encoding="utf-8"))
        if not isinstance(evenement, dict):
            raise ErreurEntree("événement invalide")
        resultat = analyser(
            motifs,
            fichiers,
            evenement,
            lire_dossier_des_versions(options.versions_base),
            lire_dossier_des_versions(options.versions_tete),
            lire_facultatif(options.references_tete).splitlines(),
        )
        Path(options.sortie).write_text(json.dumps(resultat, ensure_ascii=False), encoding="utf-8")
    except (ErreurEntree, OSError, json.JSONDecodeError) as erreur:
        print(f"erreur d'entrée : {erreur}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
