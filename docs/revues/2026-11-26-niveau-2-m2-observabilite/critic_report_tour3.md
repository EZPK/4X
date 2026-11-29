# Étape 7 : revue critique, tour 3

**Cible :** `docs/designs/niveau-2-m2-observabilite.md`, lignes 1 à 533 (FeatureRange, version du commit `4976977`), et `docs/adr/0008-tools-importe-clients-et-policies.md`.
**Relecteurs, sans contexte, en parallèle (nouveaux agents) :**
- conception (`agents/design_critic.md`, standard `feature-spec-standard.md`) : 1 Blocker, 6 Major, 7 Nit ;
- structure (`agents/structural.md`, standard `feature-spec-standard.md`) : 0 Blocker, 1 Major, 5 Nit ;
- style (`agents/style.md`) : 0 Blocker, 6 Major, 22 Nit (dont 4 sur l'ADR).

Les trois relecteurs ont rendu leur rapport. **Le tour n'est pas propre.** **Instabilité (« churn ») constatée** : deux constats portent sur des corrections du tour 2 (l'isolement du service, B1 ; la formule de l'indice, M3), et les annuler les ferait disparaître.

**Vérifications de l'agent de code :**
- `git remote get-url origin` donne `git@github.com:EZPK/4X.git` : le dépôt distant passe par SSH (B1) ;
- contre-exemple de l'indice (fenêtre : paiements 20 et 15 pour une unité chacun ; base : 10 pour une unité et 45 pour trois) : la formule du document donne 1 181 ‰, la somme des prix moyens 1 400 ‰ (M3).

---

## 🔴 Blocker

**B1. La construction quotidienne ne peut pas tourner sous l'isolement décrit.** [conception-B1]
- `ProtectHome=read-only` interdit à `git fetch` et aux commandes de worktree d'écrire dans le `.git/` du dépôt principal ; `InaccessiblePaths=%h/.ssh` retire la clé SSH alors que `origin` passe par SSH ; la régénération des parties jouées écrit dans `.worktrees/stable/runs/`, hors de `ReadWritePaths=`. Ouvrir `.git/` en écriture laisserait le code de `main` écrire des hooks exécutés ensuite dans les sessions du propriétaire.
- Correction : un clone dédié hors du dépôt de travail (`~/.local/share/fourx/depot/`), récupéré anonymement en HTTPS (dépôt public) ; pour les parties jouées, ou bien `.worktrees/stable/runs` en écriture, ou bien des segments régénérés écrits dans `~/.local/share/fourx/regenerees/` ; un premier lancement réel de l'unité, avec un `construction.json` vert, cité au compte rendu.

## 🟡 Major

**M1. Isolement non vérifié, risque résiduel sous-estimé.** [conception-M1] Le reste du dossier personnel (identifiants de Claude Code, profils de navigateur, `~/.git-credentials`) reste lisible, et rien ne prouve que les directives s'appliquent dans une unité utilisateur. Correction : `ProtectHome=tmpfs` avec des montages explicites ; une première étape qui échoue si `~/.ssh`, `~/.config/gh` ou `~/.claude` sont lisibles ; `systemd-analyze --user security` au compte rendu ; vérifier les écritures de `uv`, marimo et DuckDB.

**M2. Les résultats de GitHub ne sont pas tous couverts, et des tâches sont ignorées sur `main` par construction.** [conception-M2] `mutation` (et bientôt `panneau`) est toujours ignorée sur un push vers `main` : orange permanent ; `timed_out`, `startup_failure`… donnent le vert. Correction : vert seulement sur `success` ; rouge sur `failure`, `timed_out`, `startup_failure` ; orange sinon ; lire le résultat du workflow pour la CI de `main`, ou exclure les tâches réservées aux pull requests ; un test par résultat.

**M3. La formule de l'indice de prix ne calcule pas ce que le texte annonce.** [conception-M3] Vérifiée fausse pour deux minerais (1 181 ‰ au lieu de 1 400 ‰). Correction : `1000 × Πqb × Σₘ(Pₘ × Qₘ) // (Πq × Σₘ(PBₘ × QBₘ))`, avec `Qₖ = Π_{j≠k} qⱼ` et `QBₖ = Π_{j≠k} qbⱼ` ; test sur le contre-exemple.

**M4. Le verrou ne protège pas la régénération contre elle-même, et laisse une fenêtre au démarrage.** [conception-M4] Correction : le serveur prend `run.lock` juste après la création du dossier ; `regenerer` prend le verrou sans attendre et saute le dossier s'il est pris ; un verrou global sérialise les constructions ; test de deux régénérations concurrentes.

**M5. La mesure contre l'élargissement des fourchettes ne repose sur aucun contrôle.** [conception-M5] Correction : le contrôle de garde pose une étiquette « fourchettes changées » quand `ranges.py` change ; test dans `tests/outillage/` ; ligne de risque.

**M6. Le code de la tâche `panneau` est modifiable par la pull request qu'il juge.** [conception-M6] Correction : ligne de risque (canari de nuit, détection après fusion) ; alternative : verdict rendu par le code de `main`, la branche ne faisant que jouer sa partie.

**M7. Le tableau des métriques est cassé sur GitHub à la ligne de l'inégalité.** [structure-M1] Les `|` de la formule du Gini coupent la cellule. Correction : `\|xᵢ − xⱼ\|` ou `abs(xᵢ − xⱼ)`.

**M8. « Chiffre » et « métrique » employés l'un pour l'autre.** [style-M1] Correction : « métrique » aux lignes 14, 53 et 57 ; renvoi à l'objectif 4 à la ligne 270.

**M9. « Une seule fonction » de lecture, alors que le document en fixe trois.** [style-M2, structure-N5] Correction : « un seul module (`tools/segments.py`) » ; « connexion ouverte par `connect` » ; définition de `complete` alignée (neuf fichiers et partie non verrouillée).

**M10. Budget de stockage : trois noms, deux unités.** [style-M3] Correction : « budget : 52 Mo par partie générée (mesure plus 50 %), une partie par jour ; parties jouées non comptées » ; « au-delà du budget ».

**M11. Sujet qui change en cours de phrase (ligne 190).** [style-M4] Correction : « La commande, comme le serveur, ne touche qu'au dossier de sa partie : deux parties rangées dans le même dossier parent ne se gênent pas. »

**M12. Phrase la plus longue de l'Overview (ligne 22).** [style-M5] Correction : une sous-liste pour les contrôles après fusion.

**M13. Cellule de l'indice trop dense.** [style-M6] Correction : le sens d'abord, la formule ensuite (sous le tableau si besoin).

## 🟢 Nit

- **Invariant 3 en forme incrémentale** pour `check_invariants(before, after, events)` ; accès de `play` aux états et événements de chaque tick. [conception-N1]
- **`order_id` n'est pas facultatif** dans `order_refused` ; seul `causation_id` (et `entry.cause`) peut manquer. [conception-N2]
- **Indice non mesurable** pour une partie d'une autre `rules_version` (panier venu des réglages). [conception-N3]
- **Constantes de version :** motif `^NOM = \d+$` ; échec si introuvable ; entiers seulement ; « change » partout. [conception-N4]
- **`main` comparé :** `pull_request.base.sha` pour la tâche et pour le garde. [conception-N5]
- **ADR 0008 :** la raison de ne pas importer le lanceur est le cycle d'imports, pas Textual ; éventuel contrat interdisant `fourx.clients.textual_app` depuis `tools`. [conception-N6] « Le code livré par M2 joue… » ; raison non répétée entre (c) et la décision ; « il n'en existe qu'une définition » ; `creer_pnj` est un identifiant français existant, non renommé. [style-A1 à A4]
- **Retour arrière vers M1** : ne vaut que pour les parties antérieures à M2. [conception-N7]
- **Convention des renvois** (« point N » seul, « palier 5 ») ; étiquettes Given / When / Then et puces des CUJ ; en-tête : §1, §2 et alternative J du niveau 1 ; colonne « Identifiant » sans « commande », ligne pour `Violation`. [structure-N1 à N4]
- **Style :** signal du garde décrit une fois (point 7) et renvoyé ailleurs ; « augmenter » partout ; « bornes » à un seul sens ; « passage » défini à la première occurrence ; `gh`, clés SSH, « arbre », « lockfile » glosés ; « plantée » défini ; négation de la ligne 37 ; « jetables » ; « grandeurs » défini dans l'Overview ; « Il suit le modèle » ; ponctuation de la liste de la tâche `panneau` ; « contrôle de garde » en entier ; « toujours signalée » au lieu de « jamais en silence » ; « contrôles obligatoires » ; « écriture de la page » pour la dernière étape ; mesures en liste ; jargon et tournures des Alternatives ; autres tournures (l. 197, 230, 287, 297, 311, 277) ; « palier 5 du plan détaillé ». [style-N1 à N22]
