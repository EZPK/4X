# Étape 5 : prise de recul initiale

**Persona :** Skeptical Architect (zoom_out), mode REVIEW, sans contexte.
**Standard appliqué :** `(plugin EGM) resources/document_standards/zoom-out-standard.md`
**Cible :** `docs/designs/niveau-2-m2-observabilite.md` (fichier entier, version du commit `61ed4d4`) et `docs/adr/0008-tools-importe-clients-et-policies.md`.
**Contexte fourni :** `CLAUDE.md`, `docs/glossaire.md`, `.github/chemins-proteges.txt`, et les fichiers liés par le document.

**Fichiers lus par le relecteur :**
- documents : `CLAUDE.md`, `docs/glossaire.md`, `.github/chemins-proteges.txt`, `docs/designs/architecture-niveau-1.md` (Overview à §2 début, §3 à §11), `docs/feuille-de-route.md` ; `docs/designs/niveau-2-m1-noyau.md` par recherche ciblée (M2, Parquet, DuckDB, segment) ;
- code du jeu : `src/fourx/schema/events.py`, `src/fourx/server/events_writer.py`, `src/fourx/server/game.py`, `src/fourx/tools/economy.py`, `src/fourx/tools/replay.py`, `src/fourx/__main__.py`, `src/fourx/core/ledger.py` ;
- tests : `tests/rejeu/partie_reference.py`, `tests/economie/bornes.py`, `tests/scenarios/steps/steps_noyau.py` (l. 260 à 309), `tests/proprietes/test_proprietes.py` (l. 1 à 120) ;
- outillage et CI : `notebooks/economie_m1.py`, `.importlinter`, `pyproject.toml`, `Makefile`, `.github/protection-main.json`, `.github/workflows/nuit.yml`, `.github/canaris/vente-sans-taxe-ecrite.json`, `.github/scripts/canaris.py` (l. 1 à 72, et une recherche ciblée) ; pour `.github/workflows/ci.yml`, les noms des tâches seulement.

Aucun fichier demandé n'est resté illisible. `README.md` et `context.md`, cités par le standard, n'ont pas été fournis : l'alignement sur le projet a été jugé d'après le niveau 1 et `CLAUDE.md`.

---

## Verdict : CHANGEMENTS REQUIS

Le contexte suffit : l'objectif et sa raison sont clairs, et le périmètre est bien borné. Le document reprend du code existant (`replay_orders`, `window_stats`, le modèle de la cible `stable` du Makefile) et fait des choix simples : une seule graine, un segment par type à la fermeture. En revanche :
- un point du plan contredit le circuit des pull requests (bloquant) ;
- l'ADR 0008 n'examine pas une option plus simple ;
- la règle du panneau n'a pas de sortie pour certains changements légitimes ;
- la section des invariants affirme un fait faux sur `step` et prévoit des vérifications qui ne peuvent jamais échouer.

## Bloquant

**B1. Les tests protégés de `tests/observabilite/` sont créés par des pull requests de fonctionnalité.**
- Où : lignes 343, 370, 422, 431.
- Constat : le point 3 (palier 2) ajoute `tests/observabilite/**` aux chemins protégés. Ensuite, les points 9 et 10, des pull requests de fonctionnalité, créent `tests/observabilite/test_panneau.py` et `test_recalcul.py`. Or la ligne 343 rappelle elle-même qu'« une pull request de fonctionnalité ne touche aucun chemin protégé » (CLAUDE.md, §10 du niveau 1). Tel quel, le plan ne peut pas s'exécuter sans enfreindre ce circuit.
- Correction : protéger `tests/observabilite/**` dans la pull request protégée du palier 5 (point 12), une fois les tests fusionnés, et retirer cette ligne du point 3. Autre voie : faire de ces tests des scénarios, qui ont un circuit prévu pour les tests encore en échec. Mettre à jour la mention « chemin protégé depuis le point 3 » de la ligne 422.

## Majeur

**M1. ADR 0008 : il existe une option plus simple que d'élargir les imports de `tools`.**
- Où : lignes 131, 218, 302 à 306, 420 et 421 ; ADR 0008, lignes 10 à 15.
- Constat : `python -m fourx` (`src/fourx/__main__.py`) relie déjà `server`, `clients` (`NpcHost`) et `policies` (`decide`). Sa docstring en fait « le seul » module qui relie serveur et client. Et `tests/rejeu/partie_reference.py` importe déjà `creer_pnj` depuis `fourx.__main__` : ce lanceur sert donc déjà de point d'assemblage réutilisé.
- Option manquante : ajouter au lanceur un mode sans client, par exemple `python -m fourx --partie-generee --ticks 100000 --runs <dossier>`, qui joue la partie de référence comme `partie_reference.jouer`. `tools` reste alors un pur lecteur de dossiers de parties :
  - `panel.py` prend deux dossiers de parties déjà jouées, au lieu de « jouer la partie générée dans chaque dossier de code » ;
  - la CI et la cible `accueil` lancent la partie avec le code de chaque côté, puis `tools` compare.
- Ce que cela évite : l'ADR, la modification du §1 du niveau 1, du contrat `.importlinter` et du glossaire, et la question de savoir quel code joue la partie de `main` (la ligne 421 ne le dit pas).
- Doublon : l'option retenue double elle aussi `tests/rejeu/partie_reference.py`, alors que c'est un reproche fait aux options écartées (ligne 305, ADR ligne 12). Le point 6 ne modifie ce fichier que pour la lecture.
- Correction : présenter cette option au propriétaire, dans l'Alternative M et dans les options de l'ADR ; quelle que soit l'option retenue, faire appeler la fonction commune par `partie_reference.jouer` (point 6), pour qu'il n'existe qu'une seule définition de la partie générée.

**M2. Règle d'échec du panneau : certains changements légitimes n'ont aucune issue.**
- Où : lignes 125, 193, 268, 421.
- Constat : le panneau n'accepte un écart que si `rules_version` ou une `policy_version` change. Deux cas légitimes font varier les chiffres sans toucher à ces versions :
  - une correction de la définition d'une métrique, si chaque côté calcule avec son propre code ;
  - un changement des événements seuls (`event_schema_version`), qui ne modifie pas les empreintes et n'oblige donc pas à monter `rules_version`.

  Le panneau échouerait alors pour toujours, sauf à monter une version à tort. C'est justement le contournement nommé dans Risks & Mitigations (ligne 322).
- Correction : écrire que le code de la branche calcule les métriques des deux côtés, à partir des segments de chaque partie ; ajouter `event_schema_version` aux versions qui autorisent un écart (le lecteur de la branche peut ne pas savoir lire les segments de `main`) ; dans ce cas, afficher l'écart et réussir.

**M3. Invariants recalculés (point 5) : une affirmation fausse et des vérifications sans pouvoir de détection.**
- Où : lignes 171 à 174 et 412.
- Affirmation fausse : « Les invariants du §4 sont vérifiés par `step` à chaque tick » et « cette partie de l'invariant 3 reste vérifiée par `step` seul » sont faux. `step` ne vérifie aucun invariant (`src/fourx/core/step.py`). Les invariants sont vérifiés dans les tests (`verifier_invariants` dans `tests/scenarios/steps/steps_noyau.py` ligne 270, et `tests/proprietes/test_proprietes.py` ligne 81), une logique écrite deux fois. Dans la partie générée de la page, le stock en soute n'est donc vérifié par personne.
- Vérifications sans pouvoir de détection :
  - la somme des soldes reconstitués à partir des écritures vaut zéro par construction : ce test ne peut jamais échouer ;
  - « montant positif, comptes différents » est déjà refusé par `post` (`src/fourx/core/ledger.py`, lignes 81 à 84) ;
  - l'invariant 2 recalculé se réduit à une règle par écriture : aucune écriture ne crédite le compte d'émission ni ne débite celui de destruction.
- Correction, plus simple et plus forte : une seule fonction de `tools` qui vérifie les trois invariants sur les états (avant, après, événements du tick), appelée à chaque tick par la partie générée ; les deux copies de test l'importent ; le domaine passe au rouge sur ses violations ; si l'on garde une vérification à partir des événements, la limiter aux règles par écriture et le dire. Corriger les lignes 171 et 174.

**M4. Règle des statuts : deux écarts au niveau 1, §9.**
- Où : lignes 46, 200, 203 et 382.
- Premier écart : la ligne 200 fait passer « économie et jeu » au rouge quand `canari` ou `mutation-complete` échoue. Le niveau 1, §9 (ligne 385), attribue ces échecs au domaine « avancement du projet », que la ligne 203 fait déjà passer au rouge. Une baisse du score de mutation colorerait ainsi l'économie, avec une phrase d'explication trompeuse.
- Second écart : la ligne 203 met l'échec de la CI du dernier commit de `main` à l'orange. Or c'est un contrôle qui tourne sur `main` sans bloquer de fusion, donc un « contrôle après fusion » au sens du glossaire. La règle du §9 le met au rouge.
- Correction : retirer `canari` et `mutation-complete` du statut de l'économie ; mettre l'échec de la CI de `main` au rouge, ou justifier l'orange par une ADR, puisque le niveau 1 fait foi.

**M5. Deux moteurs de calcul et deux définitions de la masse monétaire.**
- Où : lignes 151 à 158, 165 et 411.
- Constat : les métriques sont dites calculées « avec DuckDB » à partir des segments, mais le point 8 réutilise `window_stats`, une fonction Python sur des objets `Event`. La masse monétaire est définie comme une somme de soldes reconstitués (ligne 157), alors que `window_stats` la calcule comme l'émission cumulée moins la destruction cumulée.
- Pourquoi c'est un problème : avec 1 814 événements par partie, deux moteurs (SQL et Python) n'apportent rien. Ils créent un risque d'écart entre « la » fonction d'une métrique et son double, et compliquent l'arithmétique entière arrondie vers zéro. En SQL DuckDB, `/` rend un nombre flottant.
- Correction : un seul chemin de données. `read_events(run_dir)` lit les segments avec DuckDB, à la frontière des entrées-sorties ; toutes les métriques sont des fonctions Python sur les événements, et `window_stats` est étendue plutôt que doublée. DuckDB reste l'outil d'exploration des notebooks. Choisir une seule définition de la masse.

**M6. Le test de recalcul (critère de sortie) peut devenir une tautologie.**
- Où : lignes 45, 165, 431 et 465.
- Constat : si la page et le test appellent la même fonction sur les mêmes données, le test prouve seulement que la page affiche ce que rend la fonction. Il ne prouve pas que le chiffre vient des seuls événements.
- Correction : préciser que le test copie seulement `events/` dans un dossier neuf (sans instantané ni journal), construit la page à partir de ce dossier, et compare à des valeurs connues (événements construits à la main) ou au calcul de la page complète.

**M7. Le canari du panneau ne peut pas tourner tel que le plan est écrit.**
- Où : ligne 446.
- Constat : `.github/scripts/canaris.py` refuse tout contrôle absent de son dictionnaire `COMMANDES` (« contrôle inconnu », lignes 44 à 56 et 82). Le point 12 crée `metrique-sans-version.json` (`controle` : `panneau`) sans modifier `canaris.py`. La tâche de nuit `canari` échouerait dès le lendemain, et le domaine « avancement » passerait au rouge.
- Correction : ajouter `.github/scripts/canaris.py` (Modify) au point 12, avec une commande `panneau` qui joue la partie de `{base}` et celle du clone modifié, puis compare.

## Mineur (Nit)

- **N1.** Lignes 148, 217 et 394 : la suppression des `*.parquet.tmp` dans tous les dossiers de parties à chaque démarrage du serveur est inutile, puisque les lecteurs ignorent les `.tmp` et que la régénération écrase. Elle est aussi risquée : deux parties dans le même `runs/` peuvent se supprimer leurs fichiers en cours de renommage. Correction : retirer ce nettoyage, et laisser la commande de régénération nettoyer son seul dossier cible.
- **N2.** Lignes 147 et 320 : la règle « la page ne lit que les parties dont les neuf fichiers sont présents » supprime déjà, pour la page, le risque de lecture entre deux renommages. Ce risque ne subsiste que pour un notebook qui lirait sans cette vérification. Correction : le dire, et alléger la ligne de risque.
- **N3.** Ligne 159 : le niveau 1, §9 parle d'un « indice de prix sur un panier fixe ». Le panier défini ici (les minerais vendus dans la fenêtre) varie d'une fenêtre à l'autre. Correction : aligner la définition, ou justifier l'écart.
- **N4.** Lignes 126 et 181 : dans la tranche 0, la vitesse de circulation de la partie entière se déduit de la destruction et de la masse, déjà dans le panneau ; elle n'ajoute donc rien à la détection. C'est la décision du propriétaire : à signaler seulement.
- **N5.** Lignes 130, 300, 332 et 392 : le moyen d'écrire du Parquet avec DuckDB à partir d'objets Python, sans pyarrow ni pandas, n'est pas précisé, et l'essai de la ligne 332 avait pyarrow installé. Correction : écrire la voie retenue (table en mémoire puis `COPY ... TO`) et la tester dans un environnement sans pyarrow, pour que pyarrow ne revienne pas par la bande.
- **N6.** Lignes 199, 427 et 436 : il manque deux précisions : comment un notebook exporté reçoit le dossier de partie à afficher (aujourd'hui, `economie_m1.py` le lit dans un champ de saisie) ; la cible `accueil` doit installer le groupe `notebooks` (marimo).
- **N7.** Lignes 343 et 390 à 407 : la période de double écriture (JSONL et Parquet) pourrait être évitée en créant d'abord `read_events` sur le JSONL, puis en basculant les tests protégés vers elle, et enfin en passant au Parquet en une fois. Le nombre de pull requests ne change pas. Facultatif.
- **N8.** Ligne 188 : `ci.yml` tourne aussi sur les pushes vers `main`. Préciser que la tâche `panneau` est sautée, ou réussit d'office, hors pull request.

## Points forts, à garder

- Régénération des segments par `replay_orders` existant (ligne 395), et reprise de `window_stats` et du modèle `stable` du Makefile.
- Une seule graine, un segment par type écrit à la fermeture, résumé de tâche plutôt que commentaire de pull request : aucune permission d'écriture, et un minimum de pièces.
- Non-Goals nets : pas de Grafana, pas de publication sur Internet, pas de migrations.
