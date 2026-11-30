# Étape 9 : test de préparation à l'implémentation, tour 1

**Cible :** `docs/designs/niveau-2-m2-observabilite.md`, lignes 676 à 833 (DetailedRange, version du commit `bfa4187`) ; spécification (lignes 1 à 675) en contexte.
**Relecteurs, sans contexte, en parallèle :**
- prêt à coder (`agents/implementation_readiness.md`, standard `implementation-readiness-standard.md`) : 6 Blocker, 10 Major, 9 Nit ;
- exactitude par rapport au code (`agents/codebase_details.md`, même standard) : 10 Blocker (dont un bilan), 15 Major, 9 Nit ;
- style (`agents/style.md`) : 0 Blocker, 9 Major, 22 Nit.

**Verdict :** le plan n'est pas prêt. Constats dédoublonnés ci-dessous ; la source est entre crochets (PC = prêt à coder, EX = exactitude, ST = style).

**Vérifications de l'agent de code :** `step` écrit `event_schema_version=EVENT_SCHEMA_VERSION` dans chaque événement (`src/fourx/core/step.py:89`) ; les événements entrent dans `State.last_tick` (`core/state.py:60-62`), qui entre dans l'empreinte (`core/fingerprints.py:40`) ; `tests/core/test_monde_version_empreintes.py:208` fixe `RULES_REVISION == 1`. Le canari `vente-sans-taxe-ecrite` attend le texte « compteur de destruction et écritures du tick différents », produit par `verifier_invariants` (`tests/scenarios/steps/steps_noyau.py:287`). Le niveau 1, §7 (ligne 333), dit pour les événements : « régénérés par rejeu ; ajouts seulement dans une version majeure » ; la règle « changement incompatible = montée de version » (ligne 331) vise le journal des ordres.

---

## 🔴 Blocker

- **B1. Monter `EVENT_SCHEMA_VERSION` change les empreintes du noyau**, donc le rejeu de M1, les références et `rules_version`, contre « M2 ne change pas `rules_version` ». Décision du propriétaire nécessaire : (a) `RULES_REVISION` à 2 et références régénérées ; (b) garder `event_schema_version` à 0, seule la forme de stockage changeant. [EX-B1]
- **B2. Les étapes protégées lisent les événements en cours de partie** (`Serveur.evenements()`, `steps_partie.py:204-210`, appelé dans `steps_partie.py`, `steps_ecrans.py`, `steps_rejeu.py`) ; après le passage au Parquet, rien n'est écrit avant la fermeture. Fixer au point 6 un accès aux événements gardés en mémoire (`Game.events()`, par exemple) ; corriger la liste des fichiers ; citer `steps_ecrans.py`. [PC-B2, EX-B2]
- **B3. marimo n'est pas installé en CI**, alors que les tests du point 10 exportent les notebooks ; `ci.yml` et `mutation.py` font `uv sync --locked` sans le groupe `notebooks`. À décider au palier 2. [PC-B3, EX-B6]
- **B4. Un test protégé créé par une pull request de fonctionnalité** : `tests/outillage/test_unites_accueil.py` au point 11. [PC-B1, EX-B7]
- **B5. Des scénarios sortent de la liste d'attente avant que leur code existe** (statuts « économie et jeu » au point 8 ; « les scénarios de la page » non nommés). Numéroter les scénarios et citer leurs titres exacts à chaque retrait. [PC-B4, ST-M6]
- **B6. Interfaces et formats non fixés**, partagés entre pull requests et figés par les étapes protégées du point 4 : fonctions de métriques et de statut, états d'une partie, champs de `Violation`, `grandeurs.json`, `invariants.jsonl`, `github.json`, `construction.json`, fichier de réponses GitHub de test, fonction de test du verrou. [PC-B5, EX-M11]
- **B7. `garde.yml` manque au plan** : `garde.py` ne fait aucun appel réseau, ne reçoit que `core/version.py`, et la base est `github.base_ref` (imposé par `tests/outillage/test_workflows.py:87-101`). Ajouter `garde.yml`, nommer les options de `garde.py`, fixer le bloc de la description ; corriger l'affirmation « mêmes deux commits ». [PC-B6, EX-B4]
- **B8. La tâche `panneau` lance dans sa propre pull request un script que `main` n'a pas encore.** Découper le palier 5 ou écrire un repli. [PC-M5, EX-B5]
- **B9. `InvariantChecker` doit garder le contrôle des compteurs du registre** (texte attendu par le canari `vente-sans-taxe-ecrite`) ; les contrôles propres à `test_proprietes.py` (soutes, budget, `seq`) restent locaux. [EX-B8]
- **B10. Un quatrième endroit tient la liste des contrôles obligatoires** : `OBLIGATOIRES` dans `tests/outillage/test_workflows.py`. [EX-B9]
- **B11. Le déplacement de `creer_pnj` casse `mypy --strict`** (réexportation implicite, importé par `tests/rejeu/partie_reference.py`, protégé). Réexportation explicite au point 9. [PC-M2, EX-B3]

## 🟡 Major

- Point d'entrée des scénarios : `tests/scenarios/test_scenarios.py` à modifier au point 4. [PC-M1, EX-M6]
- Lignes de commande à fixer : `panel jouer` (dossier des parties ou de la partie, chemin rendu), `homepage` (options, `construction.json`, racine des parties générées), `retention`, commande qui joue la partie dans `make accueil`, fonction des métriques affichées pour le test de recalcul, format des nombres. [PC-M3, EX-M8, EX-M10]
- Construction : chemin des parties jouées jusqu'à `make accueil`, gabarit des unités, mise à jour du clone (script ou `ExecStart`), `mkdir -p` des dossiers permis, codes de sortie de `make accueil` face à `Restart=on-failure`, écrivain de `construction.json`, `%h` dans les unités, `.PHONY` et `aide`. [PC-M4, EX-M10, EX-N5]
- Canari `metrique-sans-version` : JSON complet, chaîne de `COMMANDES["panneau"]` (worktree de `{base}`, réutiliser `mutation.py`), codes de sortie et message de `panneau.py` ; `tests/outillage/test_canaris.py` à mettre à jour. [PC-M6, EX-M1, EX-M7]
- Verrou : `fcntl.flock(LOCK_EX | LOCK_NB)` ; sonde en lecture seule, sans création ; `run.lock` absent = non verrouillé ; fonction nommée. [PC-M7, EX-M11]
- `ranges.py` : signature (état initial reçu ou monde généré), liste exacte des imports permis, source des prix. [PC-M8, EX-M5]
- Contrôle de mutation (plancher de 80 %, règle de la base) sur les modules créés ou modifiés ; exclusions éventuelles au palier 2. [PC-M9, EX-M15]
- `github_status` : aucun résultat net trouvé, pagination, dépôt interrogé, lecture du jalon, coût en requêtes de l'état des pull requests. [PC-M10, EX-M11]
- Étiquettes « version changée » et « fourchettes changées » à ajouter à `ETIQUETTES_DU_GARDE` du hook (par le propriétaire). [EX-M2]
- `tests/core/test_versions.py` (et, selon B1, `test_monde_version_empreintes.py`) à lister. [EX-M3]
- `window_stats` : champs nouveaux à nommer ; `tests/tools/test_economy.py` à lister au point 8 ; lecture des événements `Sale`. [EX-M4]
- Sémantique de `versions.py` face aux fichiers vides (404) et aux doubles occurrences. [EX-M9]
- Moteur de gabarit non choisi : nommer une dépendance épinglée, ou `html.escape` de la bibliothèque standard. [EX-M12]
- `play(...) -> Path` et corps de `partie_reference.jouer`. [EX-M13]
- Marques des tests lents et sous-processus pour deux valeurs de `PYTHONHASHSEED`. [EX-M14, PC-N]
- Style : deux renvois « point N » vers la mauvaise partie ; titres de scénarios alignés sur la spécification (« partie plantée », « tâche `panneau` », « de jeu ou d'économie », « résultat net », noms complets des domaines) ; phrases surchargées en sous-listes ; ordre « verrou puis `.tmp` » ; « grandeurs » hors de son sens. [ST-M1 à M9]

## 🟢 Nit

`test_evenements.py` à citer au préambule ; docstrings v0 de `schema/events.py` ; `steps_rejeu.py` (docstring seulement) ; type rendu par `check` ; unité de la fraîcheur ; mesure des segments au point 7 sans `play` ; repli si l'ADR 0008 est refusée ; sortie de `panneau.py` vers `$GITHUB_STEP_SUMMARY` ; `PYTHONHASHSEED` imposé ou non par `panel jouer` ; essai E7 et `tests/policies/test_scripted_miner.py:107` ; chemins des notebooks hors du paquet ; réutilisations (`protection.py` pour `urllib`, `charger_script`, `tests/aide_monde.py`, `money_supply`, `OrderLog.en_tete`, `first_divergence`) ; nits de style ST-1 à ST-22. [PC-N, EX-N1 à N9, ST-N]
