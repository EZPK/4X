# Goldfish Annotated Review Report (étape 9, tour 1)

**Status: resolved** — le 2026-11-30. Le propriétaire a choisi de garder `event_schema_version` à 0 (seule la forme de stockage change) et de résoudre les constats avec l'agent de code, puis de relancer l'étape 9 une fois.

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (plan détaillé, et les points de la spécification touchés ; version du commit `bfa4187`)
**Constats :** ceux de `implementation_readiness_report.md`.

## Résolution

- **B1 (version des événements)** — décision du propriétaire : la version reste 0 ; spécification corrigée (Overview, objectif 1, point 2, retour arrière) ; alternative AE.
- **B2 (événements en cours de partie)** — PROPOSE FIX : `Game.events()` au point 5 ; au point 6, `Serveur.evenements()` passe par lui, docstrings de `steps_partie.py` et `steps_rejeu.py` mises à jour, `steps_ecrans.py` cité.
- **B3 (marimo en CI)** — PROPOSE FIX : `default-groups = ["dev", "notebooks"]` au point 3.
- **B4 (test protégé dans une pull request de fonctionnalité)** — PROPOSE FIX : `tests/observabilite/test_unites_accueil.py`.
- **B5 (scénarios sortis trop tôt)** — PROPOSE FIX : scénarios numérotés S1 à S10, titres alignés sur la spécification, chaque retrait au point où le code existe.
- **B6 (interfaces et formats)** — PROPOSE FIX : Technical Plan, point 13, complété (`RunState`, `run_state`, `IncompleteRun`, `locked`, `Game.events`, `compute`, `Metrics`, `Status`, `economy_status`, `progress_status`, `metric_ranges`, champs de `Violation`, formats de `grandeurs.json`, `invariants.jsonl`, `github.json`, `construction.json`, lignes de commande).
- **B7 (`garde.yml`)** — PROPOSE FIX : `garde.yml` et nouvelles options de `garde.py` au point 12 ; bloc délimité de la description ; la limite d'une branche en retard est écrite.
- **B8 (amorçage de la tâche)** — PROPOSE FIX : palier 5 en deux pull requests protégées (points 12 et 12 bis).
- **B9 (canari `vente-sans-taxe-ecrite`)** — PROPOSE FIX : `InvariantChecker` garde le contrôle des compteurs du registre avec ses textes exacts.
- **B10 (`OBLIGATOIRES`)** — PROPOSE FIX : `tests/outillage/test_workflows.py` au point 12 bis.
- **B11 (`creer_pnj` et `mypy`)** — PROPOSE FIX : réexportation explicite au point 9.
- **Major** — PROPOSE FIX pour tous : `test_scenarios.py` ; commandes ; construction (`fourx.tools.construction`, `outils/accueil.sh`, jetons des unités, `%h`, `mkdir`, codes de sortie) ; canari `metrique-sans-version` et `COMMANDES["panneau"]` par `panneau_local.py` ; `test_canaris.py` ; `fcntl.flock` ; `metric_ranges` et ses imports ; mutation (aucune exclusion nécessaire, expliqué) ; `github_status` (quatre appels, aucun résultat net, jalon lu localement) ; étiquettes du hook ; `window_stats` laissée inchangée ; `versions.py` rend `None` ; `html.escape` ; `play -> Path` ; marque `lent` et sous-processus ; corrections de style.
- **Nits** — PROPOSE FIX pour la plupart ; `tests/core/test_versions.py` reste juste (version 0 conservée).
