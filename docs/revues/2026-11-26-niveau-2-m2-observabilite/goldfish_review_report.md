# Goldfish Annotated Review Report (étape 7, tour 1)

**Status: resolved** — le propriétaire a répondu « auto accept » le 2026-11-29 : toutes les corrections proposées sont appliquées ; pour les sept décisions, la première option citée est retenue (7 dernières parties générées entières ; signal par le contrôle de garde et `PANEL_REVISION` ; un fichier par segment, raisons réécrites ; jeton à grain fin en lecture seule ; invariants dans `tools` ; comparaison par fenêtre). Le Nit « historique des décisions » est écarté (DECLINE). Aucun constat contesté ni remonté.

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (lignes 1 à 377, version du commit `b737164`) et `docs/adr/0008-tools-importe-clients-et-policies.md`
**Constats :** ceux de `critic_report.md` (B1, B2, M1 à M21, Nits).

**Mesures faites par l'agent de code pour cette résolution (2026-11-29, portable, hors dépôt) :**
- Dossier d'une partie générée (graine 1, 100 000 ticks) : 34 897 801 octets au total, dont `orders.sqlite` 34 340 864, `events.jsonl` 556 039, `snapshot.msgpack` 841, `speed.jsonl` 57.
- Essai avec les versions du lockfile (DuckDB 2.0.0, marimo 0.25.2, Python 3.15.2, pyarrow absent) : écriture par `COPY … TO '….parquet.tmp' (FORMAT PARQUET)` puis renommage, relue avec ses `NULL` ; fichier vide avec colonnes relu (0 ligne) ; `mo.cli_args()` présent ; `marimo export html carnet.py -- --partie runs/test-123` donne un HTML qui contient la sortie calculée (« dossier recu : runs/test-123 ; valeur-test : 2468 »).

Légende des suggestions : CONTEST (constat inexact, preuve lisible), ESCALATE (preuve hors des fichiers lisibles), PROPOSE FIX (constat fondé, correction proposée), DECLINE (Nit noté sans correction). Une correction marquée **[décision]** a plusieurs réponses défendables : le propriétaire choisit.

---

## Prioritized Findings & AI Suggestions

### [B1] [`conception`, `structure`] - Severity: High
*   **Affected Scope:** Goals, Technical Plan, Non-Functional Requirements, Risks.
*   **Discrepancy Description:** le budget de stockage et la politique de conservation, confiés à M2 par le niveau 1 (NFR, ligne 625), manquent.
*   **Rationale:** le niveau 1 fait foi ; la tâche planifiée crée un dossier par jour sans règle.
*   ***AI Suggestion:*** PROPOSE FIX **[décision]**
*   ***Justification:*** constat vérifié (niveau 1, ligne 625). Mesure : 35 Mo par partie générée, dont 34 Mo de journal ; sans règle, environ 1 Go par mois. Une partie jouée d'une heure (environ 1 200 ticks à 3 s) produit un journal de l'ordre de 0,4 Mo (proportion de la mesure).
*   ***Proposed Edit:***
    *   Location : nouvel objectif 8 ; nouveau point 11 du Technical Plan « Stockage et conservation » ; NFR ; ligne de risque « disque plein ».
    *   Change : budget mesuré (35 Mo par partie générée, 0,4 Mo par heure de partie jouée) ; dossier des parties générées : `~/.local/share/fourx/parties-generees/` ; règle de conservation à choisir par le propriétaire parmi : (a) garder les 7 dernières parties générées entières (environ 245 Mo) ; (b) garder les 30 dernières, mais supprimer le journal et l'instantané d'une partie générée dès la page construite (la partie est déterministe et se rejoue) ; ne jamais supprimer une partie jouée ; en CI, les dossiers disparaissent avec la machine. Seuil de révision : budget dépassé de plus de 50 %.

### [B2] [`conception`] - Severity: High
*   **Affected Scope:** Technical Plan, point 7 ; Risks (ligne « Une PR augmente une version »).
*   **Discrepancy Description:** le panneau se contourne par une montée de version que rien ne signale ; la parade écrite est fausse.
*   **Rationale:** `tunables.toml`, `POLICY_VERSION` (`policies/scripted_miner.py`) et `EVENT_SCHEMA_VERSION` (`schema/events.py`) ne sont pas protégés.
*   ***AI Suggestion:*** PROPOSE FIX **[décision]**
*   ***Justification:*** constat vérifié. La correction doit garder une voie pour les changements voulus (M1) tout en rendant chaque usage visible.
*   ***Proposed Edit:***
    *   Location : point 7 ; ligne de risque ; plan détaillé, point 12.
    *   Change : le contrôle de garde (lancé depuis `main`, sans exécuter la branche) lit comme du texte `RULES_REVISION`, `POLICY_VERSION`, `EVENT_SCHEMA_VERSION` et le nouveau numéro du panneau (M1), et, si l'un change, pose une étiquette « version changée » et écrit en tête de la description la liste des versions changées avec l'écart du panneau. Un canari vérifie le signal. Ligne de risque corrigée en conséquence. Variante à choisir : protéger les fichiers qui portent ces versions (toute montée passe alors par une pull request protégée).

### [M1] [`conception`] - Severity: Medium
*   **Affected Scope:** point 7 ; Alternative G ; CUJ B.
*   **Discrepancy Description:** un changement voulu hors des trois versions n'a aucun moyen de passer.
*   ***AI Suggestion:*** PROPOSE FIX **[décision]**
*   ***Justification:*** fondé : `clients/npc_host.py` (mémoire `seen_empty`), l'assemblage de la partie générée et l'ordre de soumission des ordres du serveur changent la partie sans version.
*   ***Proposed Edit:*** un numéro `PANEL_REVISION` dans `tools/generated_game.py`, que toute pull request qui change volontairement la partie générée sans changer de règle ni de politique augmente de un ; le panneau l'ajoute à ses versions ; le garde le signale (B2). L'Alternative G est corrigée : « tout écart non annoncé ».

### [M2] [`conception`] - Severity: Medium
*   **Affected Scope:** point 6, vitesse de circulation.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** vérifié (`core/step.py`, ligne 395 : `mul_div_ceil`). La masse de fin de fenêtre contient au moins les paiements nets de la fenêtre ; la vitesse est donc au plus le plus grand rapport taxe ÷ net d'une vente, atteint pour la plus petite vente possible (une unité au prix le plus bas, 8) : taxe 1, net 7, soit 142 ‰.
*   ***Proposed Edit:*** borne haute = `1000 × t ÷ (p − t)` avec `p` le plus petit prix des stations et `t = ⌈p × tax_rate_bp ÷ 10 000⌉`, soit 142 ‰ avec les réglages actuels ; test d'une vente d'une unité.

### [M3] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** une métrique dont le dénominateur est nul est « non mesurable » (sans fourchette ni statut), comme l'indice ; Gini : `Σᵢ Σⱼ |xᵢ − xⱼ| × 1000 // (2 × n × Σx)` sur les portefeuilles personnels ayant au moins une écriture (M4).

### [M4] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** fondé : un portefeuille sans écriture est invisible, et la part d'un PNJ bloqué baisse à mesure que la masse croît.
*   ***Proposed Edit:*** population écrite (« portefeuilles ayant au moins une écriture ») ; l'argumentaire du point 6 corrigé : l'argent inactif détecte un PNJ qui s'arrête après avoir vendu, tant que sa part reste au-dessus de 100 ‰, et ne détecte pas un PNJ qui n'a jamais vendu ; cette limite va dans Risks. Aucune métrique nouvelle n'est ajoutée : le propriétaire a retenu les six du §9 (une grandeur « PNJ sans vente » reste possible, voir Future Improvements).

### [M5] [`conception`, `structure`] - Severity: Medium
*   **Affected Scope:** point 3 ; Alternatives B et C.
*   ***AI Suggestion:*** PROPOSE FIX **[décision]**
*   ***Justification:*** fondé : les inconvénients cités de B (renommage garanti sur un même disque, `.tmp` après plantage) valent aussi pour l'option retenue ; C impose une fonction de lecture, comme l'option retenue. La seule différence réelle : B rend les neuf types visibles d'un coup, au même coût.
*   ***Proposed Edit:*** au choix du propriétaire, avec ces faits : (a) garder un fichier par segment, et réécrire les raisons de B et C honnêtement (mêmes contraintes ; choix du propriétaire) ; (b) passer à B : `events.tmp/` écrit puis renommé en `events/`, ce qui supprime la limite acceptée.

### [M6] [`structure`, `conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** les notebooks n'ouvrent DuckDB que par une fonction de `tools` qui vérifie d'abord la partie (`complete(run_dir)`) et rend une connexion sur ses seuls segments ; la ligne 162 et la ligne de risque le disent.

### [M7] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** la date (nom du dossier), la graine (instantané) et la durée en ticks (journal) sont des métadonnées de la partie, lues hors des événements, et exclues de l'objectif 3 ; la section « parties jouées » le dit.

### [M8] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** « économie et jeu » rouge si la dernière partie générée est incomplète ou si `invariants.jsonl` manque (cause écrite) ; les parties jouées incomplètes sont listées « segments absents : à régénérer » ; la tâche planifiée lance la régénération des parties jouées incomplètes ; la commande de régénération refuse un journal dont la `rules_version` diffère de celle du code, et le dit.

### [M9] [`conception`, `structure`, `style`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** fondé : deux cas d'orange ne sont pas « une métrique hors fourchette ». On peut rester dans la règle du niveau 1 sans ADR en les exprimant comme des métriques.
*   ***Proposed Edit:*** domaine « avancement » : deux métriques, « âge du dernier passage de `nuit.yml` » (fourchette de 0 à 48 h) et « appels GitHub en échec » (fourchette de 0 à 0) ; orange hors fourchette ; rouge si un contrôle après fusion a échoué ; objectif 4 réécrit domaine par domaine ; équivalence « contrôles après fusion = trois tâches de `nuit.yml` + CI du dernier commit de `main` » posée une fois.

### [M10] [`conception`, `structure`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX **[décision]**
*   ***Proposed Edit:*** (1) la tâche planifiée lit l'API GitHub avec un jeton à grain fin, en lecture seule sur ce seul dépôt, rangé hors du dépôt (`~/.config/fourx/gh-token`), créé par le propriétaire ; à défaut, acceptation explicite du risque par le propriétaire, écrite ; (2) tout texte venu de GitHub est échappé avant d'entrer dans `index.html`. Deux lignes de risque.

### [M11] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** un test protégé (`tests/observabilite/test_bornes_m1.py`) exige que les fourchettes de `ranges.py` pour la masse et l'émission égalent celles de `tests/economie/bornes.py` pour la graine 1 ; la destruction n'a pas de fourchette mais une règle : égale à la somme des taxes des ventes de la fenêtre, orange sinon.

### [M12] [`conception`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** l'essai montre que l'export HTML de marimo 0.25.2 contient les sorties calculées.
*   ***Proposed Edit:*** un test exporte les trois notebooks sur un dossier de test et vérifie que chaque chiffre de la page figure dans le notebook lié ; le notebook d'avancement reçoit les données GitHub déjà lues dans un fichier passé en argument.

### [M13] [`structure`, `conception`, `style`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** Additional Resources : l'essai refait avec DuckDB 2.0.0 et marimo 0.25.2 (versions du lockfile), sans pyarrow ; pyarrow cité une seule fois (26.0.0, la version compatible avec `exclude-newer`).

### [M14] [`structure`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX **[décision pour les invariants]**
*   ***Proposed Edit:*** tableau du point 1 : « vérification des invariants » (proposée par l'agent après l'étape 5 : dans `tools`, à chaque tick de la partie générée ; options écartées : dans le serveur pour toute partie, parties jouées comprises ; en fin de partie seulement), à confirmer par le propriétaire ; « forme de la page » imposée par le niveau 1, §9 (page statique, notebooks marimo) ; « minuteur systemd » (option écartée : une commande lancée à la main, sans rattrapage) ; « `idle_threshold_ticks` » (options écartées : 5 000, 20 000).

### [M15] [`comprehension`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — énoncer les trois invariants au début du point 5.

### [M16] [`comprehension`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — l'unité met d'abord à jour `.worktrees/accueil` sur `origin/main`, puis lance `make -C .worktrees/accueil accueil` (`WorkingDirectory` : la racine du dépôt) : le `Makefile` exécuté est celui de `main`.

### [M17] [`style`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — « segment » au seul sens d'un fichier (Alternatives A et B réécrites) ; « grandeur du panneau = métrique sur la partie entière », puis « grandeur » pour le seul panneau ; le minuteur du portable devient « la construction quotidienne » (« tâche » réservée à GitHub) ; « fraîcheur des contrôles de nuit » (statut) et « âge de la page » (bandeau).

### [M18] à [M21] [`style`, `structure`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX — lettres de l'Alternative M alignées sur l'ADR (ou options nommées) ; les deux fichiers nommés (`.github/protection-main.json`, `.claude/hooks/garde_commandes.py`) ; l'argument sur la vitesse sorti des « Avantages » de l'Alternative H, avec la raison du maintien ; renvois qualifiés (« alternative J du niveau 1 », « plan détaillé, palier 5, points 9, 10 et 12 »).

### [N-panneau] [`conception`] - Severity: Low
*   **Discrepancy Description:** des écarts de signe opposé se compensent sur la partie entière.
*   ***AI Suggestion:*** PROPOSE FIX **[décision]** — comparer les cinq grandeurs par fenêtre et sur la partie entière (mêmes fonctions, coût nul) ; le tableau du résumé ne montre que les fenêtres en écart.

### [N-historique] [`style`] - Severity: Low
*   ***AI Suggestion:*** DECLINE — les décisions datées du propriétaire, et les présentations corrigées qui les ont précédées, sont la trace qu'exige le circuit des documents de niveau 2 (le niveau 2 de M1 fait de même) ; les raisons du rejet resteront en tête de chaque entrée.

### [N-puces], [N-schéma] [`structure`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX — un seul marqueur de liste au premier niveau ; « + » du schéma recalé et boucle « parties jouées » étiquetée `.worktrees/stable/runs/`.

### Autres Nits [`conception`, `structure`, `style`, `comprehension`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX — durée du panneau à remesurer en CI (`check_invariants` compris) ; raison de la décision dans l'ADR 0008 et formulations vagues de l'ADR ; sens de « échoué » (`failure` seul donne le rouge ; `cancelled` ou sans résultat donne l'orange ; un passage en cours fait lire le précédent) ; CUJ B renommé CUJ A ; colonnes « Alternative » et « Date » au tableau du point 1 ; champ « Options écartées » partout ; `T_inactif` « proposé, à confirmer » ; NFR « mise à jour et retour arrière » ; « fourchette (de métrique) » au glossaire ; jargon glosé ; ordre des définitions ; formulations relevées par le style ; unités et calculs détaillés ; sens de « débité » ; modèle de prix des stations et minerais du panier.
