# Étape 6 : test de compréhension, second tour

**Persona :** comprehension, mode REVIEW, sans contexte. Aucun standard de document appliqué à cette étape.
**Cible :** `docs/designs/niveau-2-m2-observabilite.md` (version du commit `b737164`, après les corrections des étapes 5 et 6) ; FeatureRange : lignes 1 à 377, DetailedRange : lignes 378 à la fin ; et `docs/adr/0008-tools-importe-clients-et-policies.md`.
**Contexte fourni :** `CLAUDE.md`, `docs/glossaire.md`, `.github/chemins-proteges.txt`.
**Fichiers lus par le relecteur :** la persona, la cible (lignes 1 à 513), l'ADR 0008, le contexte fourni ; pour vérifier des renvois : le niveau 1 (§4, §6, §9), `src/fourx/schema/events.py` et `pyproject.toml`.

C'est la seule relecture supplémentaire permise pour cette étape (une au plus).

---

## What this proposes

M2 construit une page d'accueil statique de l'observabilité. Une tâche planifiée la produit chaque jour sur le portable, à partir du code de `main`. La page a trois sections :
- « économie et jeu » : son statut vient d'une partie générée, jouée par les seuls PNJ (graine 1, 100 000 ticks). Elle passe au rouge sur une violation d'invariant et à l'orange quand une métrique sort de sa fourchette.
- « parties jouées » : les parties du propriétaire, sans statut.
- « avancement du projet » : son statut vient de l'API GitHub. Elle passe au rouge quand une tâche de nuit ou la CI de `main` échoue, et à l'orange quand les données ont plus de 48 h ou que GitHub est indisponible.

Chaque chiffre renvoie au notebook marimo exporté qui le calcule. Un bandeau signale une page vieille de plus de 48 h.

Les événements passent en v1. On obtient un fichier Parquet par type et par partie, soit neuf segments. DuckDB les écrit à la fermeture de la partie sous un nom temporaire, puis les renomme. La fonction de lecture de `tools` n'accepte une partie que si ses neuf fichiers sont présents.

Six métriques économiques sont calculées en entiers, en pour mille. Leurs fourchettes vivent dans `ranges.py`, qui n'est pas protégé.

Un nouveau contrôle obligatoire, `panneau` (le 13e), joue la partie générée sur la branche et sur `main`. Il compare cinq grandeurs et exige l'égalité exacte, sauf si une version change.

L'ADR 0008 permet à `tools` d'importer `clients` et `policies`, pour que la partie générée vive dans `tools`. `tests/rejeu/partie_reference.py` réutilisera cette même fonction.

## How the existing system works, per this document

À la fin de M1, le serveur écrit les événements v0 ligne à ligne dans un fichier JSONL par partie (`EventsWriter`). Rien ne marque qu'un fichier est complet.

`fourx.tools.economy.window_stats` calcule l'émission, la destruction et la masse monétaire par fenêtre de 10 000 ticks. Il ne sert que dans les tests (bornes de `tests/economie/`) et dans un notebook qu'on ouvre à la main.

Les trois invariants du registre ne sont vérifiés que dans les tests, par deux copies de la même logique. `step` n'en vérifie aucun.

La partie de référence (graine 1, 100 000 ticks) vit sous `tests/rejeu/`, parce que `tools` ne peut importer que `core`, `schema` et `server`.

La protection de `main` exige 12 contrôles. Leur liste est tenue à trois endroits : `.github/protection-main.json`, la tâche `protection` de `nuit.yml` et une copie dans le hook Claude Code. La tâche de nuit lance aussi `canari` et `mutation-complete`. Seuls des courriels de GitHub Actions signalent leurs échecs.

Le propriétaire joue avec `make jouer`, depuis un worktree `.worktrees/stable` détaché sur le dernier `main`.

Toutes les sections ont pu être paraphrasées : aucun Blocker.

---

## Constats

### Major

**1. Les trois invariants ne sont jamais énoncés.**
- Portée : Technical Plan, point 5 (l. 183 à 188) ; point 4, ligne masse monétaire (l. 168) ; Goal 4 (l. 50).
- Le statut rouge du domaine « économie et jeu » repose sur « les trois invariants du niveau 1, §4 », que le document n'énonce nulle part. « Soute comprise » (l. 186) et « l'invariant 2 » (l. 168) ne se comprennent pas sans le niveau 1. La l. 188 énumère trois vérifications qu'un lecteur prend pour les trois invariants, alors que deux d'entre elles n'en sont pas.
- Correction : citer les trois invariants au début du point 5, une ligne chacun ; préciser à la l. 188 que ces vérifications à partir des événements sont distinctes, et lesquelles correspondent à l'invariant 1.

**2. La date et la graine d'une partie jouée n'ont pas de source, et l'objectif 3 les exclut de fait.**
- Portée : Goal 3 (l. 48 et 49) ; point 8, section « parties jouées » (l. 219).
- L'enveloppe ne porte ni graine ni date, et le noyau n'a pas d'horloge. Le test « dossier `events/` seul » ne peut pas les retrouver.
- Correction : préciser leur source (nom du dossier, instantané initial) ; dire à l'objectif 3 que ce sont des identifiants de la partie, exclus du test de recalcul ; sinon, les retirer.

**3. Rien n'est prévu pour un changement légitime qui ne touche aucune version.**
- Portée : point 7, étape 5 (l. 209) ; Alternative G (l. 288) ; CUJ B (l. 89 à 93).
- Un changement voulu dans `server`, dans `clients` (ordre de service de l'hôte des PNJ) ou dans `tools/generated_game.py` peut déplacer les grandeurs sans qu'aucune des trois versions s'applique. Le lecteur conclut que la fusion est impossible.
- Correction : un paragraphe « changement voulu sans version » au point 7 : quelle version monter, ou quel autre moyen, et qui en décide.

**4. On ne sait pas depuis quel dossier la tâche planifiée lance `make accueil`, ni donc quel code elle exécute.**
- Portée : point 9 (l. 230 à 232) ; point 11 (l. 478 et 479).
- Si l'unité lance `make accueil` depuis la copie de travail principale, le `Makefile` exécuté est celui de la branche extraite, pas forcément `main`.
- Correction : donner le `WorkingDirectory` de l'unité, et expliquer comment le `Makefile` exécuté est celui de `main` (par exemple : mettre à jour `.worktrees/accueil`, puis `make -C .worktrees/accueil accueil`).

**5. La mesure contre « une PR augmente une version pour faire passer le panneau » ne se rattache à rien de vérifiable.**
- Portée : Risks & Mitigations, l. 359.
- `tunables.toml` n'est pas un chemin protégé : le garde ne le signale que par la chaîne implicite (nouvelle empreinte, `rules_version` change, régénération de `tests/references/**`). Les montées de `policy_version` et d'`event_schema_version` ne sont couvertes par aucun signal.
- Correction : écrire la chaîne pour `rules_version` ; reconnaître que les deux autres montées ne sont signalées que par le résumé du panneau, et dire si le résumé met en évidence une version changée.

### Nit

6. **« Partie générée » employé avant d'être défini** (l. 22, définition l. 25). Correction : placer la liste « Deux sortes de parties » avant le paragraphe du contrôle obligatoire.
7. **Règle des statuts générique à l'objectif 4, répartie autrement au point 8** (l. 50, 218, 221). Correction : écrire la règle par domaine à l'objectif 4, ou renvoyer au point 8.
8. **Sens de « débité »** (l. 169 et 171). Correction : « dans ce registre, le compte débité est celui que l'argent quitte ».
9. **Modèle de prix des stations non expliqué** (l. 195, 295). Correction : une phrase sur la fixation des prix par station dans la tranche 0, lien vers le niveau 2 de M1, liste des minerais du panier (`ore_a`, `ore_b`).
10. **Les notebooks contournent-ils la fonction de lecture ?** (l. 154 contre l. 162). Correction : l'exploration DuckDB lit aussi à travers `complete(run_dir)`, ou ce cas s'ajoute à la limite acceptée.
11. **« Les deux fichiers » ambigu après « trois éléments »** (l. 213). Correction : nommer `.github/protection-main.json` et `.claude/hooks/garde_commandes.py` ; `nuit.yml` ne change pas.
12. **Source des versions et cohérence du notebook d'avancement** (l. 209, 463, 86, 217). Correction : dire où `panel comparer` lit les versions (le niveau 1, §6, ne garantit `policy_version` dans l'enveloppe que pour les joueurs IA) ; passer au notebook d'avancement les données GitHub déjà lues (fichier en argument).
13. **Emplacement de la partie générée** (l. 218, 478, 104). Correction : donner le dossier et la règle de conservation (par exemple : une seule partie, remplacée chaque jour).
14. **Noms internes non définis** (`rejeu`, `tests-outillage`, `COMMANDES`, `{base}`, « étape 5 », « étape 6 »). Correction : une glose courte à la première occurrence.
15. **Lettres des options différentes entre le document et l'ADR** (Alternative M contre ADR 0008). Correction : aligner les lettres, ou nommer les options.
16. **Versions citées divergentes** (point 3 : `duckdb==2.0.0` ; essai : DuckDB 2.0.1 ; pyarrow 26.0.0 contre 26.0.1). Correction : indiquer la version essayée ou refaire l'essai avec 2.0.0, et harmoniser pyarrow.

---

## Bilan du relecteur

Aucun Blocker. Le document se paraphrase de bout en bout. Cinq Major : invariants non énoncés ; date et graine d'une partie jouée sans source compatible avec l'objectif 3 ; aucun chemin pour un changement voulu qui ne touche aucune version ; code exécuté par la tâche planifiée ambigu ; mesure contre la montée de version opportuniste non vérifiable. L'ADR 0008 est claire et autonome, sauf les lettres d'options (constat 15) et la mention « étape 5 » (constat 14).
