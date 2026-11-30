# Goldfish Annotated Review Report (étape 7, tour 2)

**Status: resolved** — le propriétaire a répondu « 1. A 2. A » le 2026-11-29 : option (a) pour M1 (le garde signale les versions et renvoie au résumé de la tâche `panneau`) et pour M8 (isolement du service) ; toutes les autres corrections proposées sont appliquées. Le Nit « historique de revue réduit à une date » est écarté (DECLINE), les phrases concernées raccourcies. Aucun constat contesté ni remonté.

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (lignes 1 à 460, version du commit `ac5c728`) et `docs/adr/0008-tools-importe-clients-et-policies.md`
**Constats :** ceux de `critic_report_tour2.md` (M1 à M19, Nits).

Légende : CONTEST, ESCALATE, PROPOSE FIX, DECLINE (voir le rapport du tour 1). **[décision]** : plusieurs réponses défendables, le propriétaire choisit ; en « auto accept », la première option citée est retenue.

Aucun constat n'est contesté ni remonté : ceux qui touchent au code ont été vérifiés (borne de la vitesse recalculée : 200 ‰ ; `garde.yml` en `pull_request_target` ; deux tests non protégés qui lisent `events.jsonl`).

---

## Prioritized Findings & AI Suggestions

### [M1] [`conception`] - Severity: Medium
*   **Discrepancy Description:** le contrôle de garde ne peut pas écrire l'écart du panneau.
*   ***AI Suggestion:*** PROPOSE FIX **[décision]**
*   ***Proposed Edit:*** (a) aligner la spécification sur le plan : le garde pose l'étiquette « version changée » et écrit la liste des versions changées en tête de la description ; l'écart reste dans le résumé de la tâche `panneau`, que la mention du garde renvoie à ouvrir (CUJ A, point 7, ligne de risque). Option (b), plus lourde : un workflow `workflow_run` après `panneau` qui recopie l'écart depuis un artefact validé (nombres seulement), avec sa ligne de risque d'injection.

### [M2] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** vérifié : 200 ‰ pour une vente d'une unité à 12 (taxe 2, net 10).
*   ***Proposed Edit:*** borne haute de la vitesse = le plus grand `1000 × ⌈q·p·r⌉ ÷ (q·p − ⌈q·p·r⌉)` sur les prix `p` des stations et les quantités `q` de 1 à la soute (`cargo_capacity`), calculé dans `ranges.py` à partir des réglages ; 200 ‰ aujourd'hui ; test d'une vente d'une unité à 12.

### [M3] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** le serveur tient un verrou exclusif (`<partie>/run.lock`, verrou de fichier du système) pendant toute la partie ; la régénération et la suppression des `.tmp` sautent un dossier verrouillé ; la page liste une telle partie « en cours » ; ligne de risque ; test.

### [M4] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** chaque étape de la construction écrit son résultat dans un fichier d'état ; la construction de la page s'exécute toujours, même après l'échec d'une étape ; « économie et jeu » passe au rouge (« construction en échec : <étape> ») si la partie générée a échoué, et « avancement » à l'orange si la mise à jour du worktree a échoué ; ligne de risque.

### [M5] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** commandes écrites : `git fetch origin main` ; `git -C .worktrees/accueil checkout --force --detach origin/main` ; `git -C .worktrees/accueil clean -fdx -e .venv` ; refus de continuer si `git -C .worktrees/accueil status --porcelain` n'est pas vide. Unités installées par copie depuis `main` (`make installer-accueil`, qui copie les fichiers), testées sur leur contenu.

### [M6] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** `fsync` du `.tmp` après l'écriture, renommage, `fsync` du dossier `events/` ; une erreur de lecture Parquet range la partie « segments illisibles : à régénérer » sans interrompre la page.

### [M7] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** la raison est vraie et départage les options : `rename(2)` d'un dossier vers un dossier non vide échoue (`ENOTEMPTY`), et Python n'expose pas l'échange atomique de deux dossiers.
*   ***Proposed Edit:*** « Raison du rejet » de B : régénérer une partie qui a déjà des segments obligerait à supprimer `events/` avant de renommer, ce qui ouvre un moment sans aucun segment ; le renommage fichier par fichier remplace chaque segment de façon atomique. Le propriétaire a choisi le renommage fichier par fichier.

### [M8] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX **[décision]**
*   ***Proposed Edit:*** risque résiduel écrit ; aucun repli : `GH_TOKEN` lu du fichier du jeton, `GH_CONFIG_DIR` vers un dossier vide, section sans données (orange) si le jeton manque ; isolement de l'unité systemd : `ProtectHome=read-only`, `ReadWritePaths=` limité aux dossiers de sortie et au worktree, `InaccessiblePaths=%h/.config/gh %h/.ssh`. Variante : écrire le risque sans isoler l'unité.

### [M9] [`structure`, `conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — un `OrderId` est déplié en `<champ>_actor_id`, `<champ>_tick`, `<champ>_number` ; un `OrderId` absent laisse les trois colonnes nulles ; listes corrigées (`causation_id_…`, `entry_cause_…`, `order_id_…`).

### [M10] [`structure`, `style`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — les trois métriques de l'avancement à l'objectif 4, au tableau du point 1 et au point 8 ; leurs fourchettes dans `ranges.py`, avec celles de l'économie ; le point 6 distingue les deux domaines.

### [M11] [`structure`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — mesure locale au point 9 ; mesure en CI dans la pull request protégée du point 12, avant que le propriétaire applique la protection ; `timeout-minutes: 10` sur la tâche ; si la mesure dépasse 5 minutes, la protection n'est pas appliquée et le choix des parties générées est revu.

### [M12] [`structure`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — nouveau point « 12. Les identifiants fixés par M2 » : terme français, identifiant, module, signature (`read_events(run_dir)`, `complete(run_dir)`, `connect(run_dir)`, `check_invariants(before, after, events)`, `play(runs_dir, tunables, seed, ticks)`, `idle_threshold_ticks`, `PANEL_REVISION`, les commandes `panel jouer|comparer` et `segments regenerer`, la tâche `panneau`, l'étiquette « version changée », les fichiers `run.lock`, `invariants.jsonl`, `construction.json`).

### [M13] [`structure`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — objectif 9 : toute version changée est signalée par le contrôle de garde ; vérification : `tests/outillage/test_garde.py`, canari `version-sans-signal`, essai E7.

### [M14] à [M19] [`style`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — « renommage atomique » au lieu d'« instantané » ; phrase de la ligne 207 réécrite ; colonne « Origine » au tableau du point 1 et phrases d'introduction nuancées ; JSONL, Parquet, DuckDB et segment glosés dans l'Overview ; mesures de référence refaites par `python -m fourx.tools.metrics <dossier>` au point 9 du plan et écrites au compte rendu ; l'agent de code met en tête du résumé de toute pull request qui touche `ranges.py` la liste des fourchettes modifiées, avec l'ancienne et la nouvelle valeur.

### Nits [`conception`, `structure`, `style`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX — tous les Nits de `critic_report_tour2.md`, sauf un.
*   ***Exception (DECLINE) :*** « historique de revue réduit à une date » [style-N27] : même raison qu'au tour 1 (trace exigée par le circuit des documents) ; les phrases sont seulement raccourcies.
