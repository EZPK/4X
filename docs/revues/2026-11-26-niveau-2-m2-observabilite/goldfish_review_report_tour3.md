# Goldfish Annotated Review Report (étape 7, tour 3)

**Status: resolved** — le propriétaire a répondu « B1 dans run, M6 a » le 2026-11-29 : les segments régénérés des parties jouées sont écrits dans leur propre dossier sous `.worktrees/stable/runs/`, que le service a en écriture (option b) ; le verdict de la tâche `panneau` est rendu par le code de `main` (option a). Toutes les autres corrections proposées sont appliquées. Le Nit « renommer `creer_pnj` » est écarté (DECLINE). Aucun constat contesté ni remonté.

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (lignes 1 à 533, version du commit `4976977`) et `docs/adr/0008-tools-importe-clients-et-policies.md`
**Constats :** ceux de `critic_report_tour3.md` (B1, M1 à M13, Nits).

Légende : voir le rapport du tour 1. **[décision]** : le propriétaire choisit ; la première option citée est la proposition par défaut.

Aucun constat n'est contesté ni remonté. Vérifiés : `origin` en SSH (`git@github.com:EZPK/4X.git`) ; contre-exemple de l'indice (1 181 ‰ au lieu de 1 400 ‰).

**Cause de l'instabilité.** Le tour 2 a ajouté un isolement du service sans vérifier les écritures dont la construction a besoin (dépôt git, SSH, parties jouées), et une formule de l'indice sans la tester sur deux minerais. Les corrections ci-dessous retirent la construction du dépôt de travail : elle n'écrit plus que dans `~/.local/share/fourx/`, ce qui rend l'isolement simple et vérifiable.

---

## Prioritized Findings & AI Suggestions

### [B1] [`conception`] - Severity: High
*   ***AI Suggestion:*** PROPOSE FIX **[décision pour les parties jouées]**
*   ***Proposed Edit:***
    *   La construction ne touche plus au dépôt de travail. Elle tient un **clone dédié** dans `~/.local/share/fourx/depot/`, récupéré **anonymement en HTTPS** (`https://github.com/EZPK/4X.git`, dépôt public), sans aucune authentification (`GIT_TERMINAL_PROMPT=0`, aucun assistant d'identifiants) ; elle le remet sur `origin/main` (`fetch`, `checkout --force --detach`, `clean -fdx -e .venv`, refus si le clone n'est pas propre), puis lance `make -C ~/.local/share/fourx/depot accueil`.
    *   L'unité n'est plus liée au dépôt de travail : elle est installée par copie (`make installer-accueil`, lancée par le propriétaire depuis `main`).
    *   Parties jouées, au choix : (a) **les segments régénérés sont écrits dans `~/.local/share/fourx/regenerees/<partie>/events/`**, et la page les lit de là ; `.worktrees/stable/runs/` reste en lecture seule pour la construction ; (b) `.worktrees/stable/runs/` est ouvert en écriture au service, qui y écrit les segments régénérés.
    *   Vérification ajoutée : un premier lancement réel de l'unité (`systemctl --user start fourx-accueil.service`) avec un `construction.json` entièrement vert, cité au compte rendu.

### [M1] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** l'unité remplace le dossier personnel par un dossier vide (`ProtectHome=tmpfs`) et n'y monte que : le clone dédié et `~/.local/share/fourx/` en écriture ; le cache et les Python de `uv` en écriture ; `~/.config/fourx/gh-token` et `.worktrees/stable/runs/` en lecture seule. Première étape du service : échec si `~/.ssh`, `~/.config/gh` ou `~/.claude` sont lisibles. Sortie de `systemd-analyze --user security fourx-accueil.service` au compte rendu. Les dossiers de configuration et de cache de marimo et de DuckDB sont redirigés vers `~/.local/share/fourx/`. Risque résiduel écrit : le réseau reste ouvert.

### [M2] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** le statut se lit au niveau de l'exécution du workflow (`conclusion` du run), pas des tâches : pour `nuit.yml`, la dernière exécution terminée sur `main` ; pour `ci.yml`, l'exécution du dernier commit de `main` (les tâches réservées aux pull requests y sont ignorées sans effet sur la conclusion). Vert seulement sur `success` ; rouge sur `failure`, `timed_out`, `startup_failure` ; orange sur tout autre résultat (`cancelled`, `skipped`, `action_required`, `neutral`, `stale`). Un test par résultat. La métrique « passages sans résultat » devient « exécutions sans résultat net ».

### [M3] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** formule exacte, une seule division finale : `1000 × Πqb × Σₘ (Pₘ × Qₘ) // (Πq × Σₘ (PBₘ × QBₘ))`, où `Pₘ`, `qₘ` sont les paiements et quantités du minerai `m` (dernière fenêtre où il s'est vendu), `PBₘ`, `qbₘ` ceux de la base, `Qₖ = Π_{j≠k} qⱼ`, `QBₖ = Π_{j≠k} qbⱼ`. Le sens est donné en premier dans la cellule, la formule sous le tableau. Test sur le contre-exemple (1 400 ‰).

### [M4] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** le serveur prend `run.lock` juste après la création du dossier de partie, avant tout autre fichier ; `regenerer` prend ce verrou sans attendre pour toute sa durée et saute le dossier s'il est pris ; un verrou global (`~/.local/share/fourx/construction.lock`) sérialise les constructions ; test de deux régénérations concurrentes.

### [M5] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** le contrôle de garde pose aussi une étiquette « fourchettes changées » quand `src/fourx/tools/ranges.py` change (il lit déjà la liste des fichiers modifiés) ; test dans `tests/outillage/test_garde.py` ; ligne de risque mise à jour. La décision O (fichier non protégé) ne change pas.

### [M6] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX **[décision]**
*   ***Proposed Edit:*** au choix : (a) **le verdict est rendu par le code de `main`** : la branche ne fait que jouer sa partie ; le code de `main` lit les segments des deux parties, calcule les grandeurs et décide. Une pull request ne peut donc pas modifier le juge. Si `EVENT_SCHEMA_VERSION` a changé, le code de `main` ne sait pas lire les segments de la branche : la tâche l'écrit et réussit, et le contrôle de garde signale la version changée. (b) Garder le calcul par le code de la branche, et ajouter la ligne de risque (canari de nuit, détection après fusion).

### [M7] [`structure`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — formule du Gini écrite avec `abs(xᵢ − xⱼ)`, hors de toute barre verticale.

### [M8] à [M13] [`style`, `structure`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — « métrique » aux lignes 14, 53 et 57 ; « un seul module de lecture (`tools/segments.py`) », connexion par `connect`, `complete` = neuf fichiers et partie non verrouillée, partout ; budget : « 52 Mo par partie générée (mesure plus 50 %), une partie par jour ; parties jouées non comptées », « au-delà du budget » ; phrase de la ligne 190 réécrite ; contrôles après fusion en sous-liste dans l'Overview ; cellule de l'indice réécrite (sens d'abord).

### Nits [`conception`, `structure`, `style`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX — tous les Nits de `critic_report_tour3.md`, dont : invariant 3 en forme incrémentale et accès de la partie générée aux états et événements de chaque tick (une fonction de rappel de `Game`, appelée à chaque tick) ; `order_id` non facultatif ; indice non mesurable pour une autre `rules_version` ; motif strict des constantes de version ; `pull_request.base.sha` pour la tâche et le garde ; raison du cycle d'imports dans l'ADR ; retour arrière limité aux parties antérieures à M2 ; convention des renvois et en-tête complétés ; tableau des identifiants sans « commande », avec `Violation` ; corrections de style.
*   ***Exception (DECLINE) :*** renommer `creer_pnj` en anglais [style-A4] : identifiant existant depuis M1, déplacé sans être renommé ; un renommage relèverait d'une décision du propriétaire hors de M2.
