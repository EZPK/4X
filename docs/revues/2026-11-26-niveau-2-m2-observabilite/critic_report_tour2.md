# Étape 7 : revue critique, tour 2

**Cible :** `docs/designs/niveau-2-m2-observabilite.md`, lignes 1 à 460 (FeatureRange, version du commit `ac5c728`), et `docs/adr/0008-tools-importe-clients-et-policies.md`.
**Relecteurs, sans contexte, en parallèle (nouveaux agents, sans mémoire du tour 1) :**
- conception (`agents/design_critic.md`, standard `feature-spec-standard.md`) : 0 Blocker, 8 Major, 10 Nit ;
- structure (`agents/structural.md`, standard `feature-spec-standard.md`) : 0 Blocker, 5 Major, 11 Nit ;
- style (`agents/style.md`) : 0 Blocker, 7 Major, 27 Nit.

Les trois relecteurs ont rendu leur rapport ; aucun n'est « non exécuté ». Aucun constat du tour 1 n'est rouvert à l'identique. **Le tour n'est pas propre** : il reste des Major non tranchés.

**Vérifications de l'agent de code :**
- borne de la vitesse : calcul exhaustif sur les prix des stations (`station_ore_prices` = [[10, 15], [12, 12], [8, 18]], `tax_rate_bp` = 1000) et les quantités de 1 à 2 000 : maximum 200 ‰, pour une vente d'une unité à 12 (taxe 2, net 10). La borne de 142 ‰ du tour 1 est fausse (conception-2) ;
- `garde.yml` se déclenche bien sur `pull_request_target` (conception-1) ;
- `tests/server/test_partie.py` (lignes 53 et 138) et `tests/tools/test_economy.py` (ligne 117) lisent bien `events.jsonl` (remarque de structure).

---

## 🟡 Major

**M1. Le contrôle de garde ne peut pas écrire « l'écart du panneau ».** [conception-1]
- Lignes 100 (CUJ A), 233, 433 ; plan, ligne 575. Le garde tourne depuis `main` en `pull_request_target` ; l'écart n'existe que dans le résumé de la tâche `panneau`, un autre workflow, qui finit après lui. Le plan ne fait écrire au garde que la liste des versions.
- Correction : (a) aligner la spécification sur le plan : étiquette et liste des versions par le garde, écart dans le résumé de `panneau` ; ou (b) un workflow `workflow_run` après `panneau` qui lit un artefact traité comme une donnée non fiable (nombres seulement, validés), avec sa ligne de risque.

**M2. La borne de la vitesse de circulation (142 ‰) est fausse.** [conception-2]
- Ligne 216. Vérifié : 200 ‰ pour une vente d'une unité à 12.
- Correction : borne exacte calculée dans `ranges.py` à partir des réglages, `max` sur les prix `p` des stations et les quantités `q ≥ 1` de `⌈q·p·r⌉ ÷ (q·p − ⌈q·p·r⌉)` (200 ‰ aujourd'hui), avec un test ; ou une borne fermée plus large.

**M3. La construction quotidienne peut régénérer une partie en cours.** [conception-3]
- Lignes 168, 260, 445. Rien ne distingue une partie en cours d'une partie plantée. Le rattrapage au démarrage tombe quand le propriétaire lance `make jouer` : la régénération peut rejouer un journal en cours d'écriture, et la suppression des `.tmp` peut casser la fermeture de la partie.
- Correction : un verrou exclusif tenu par le serveur pendant la partie (`<partie>/run.lock`) ; la régénération et la suppression des `.tmp` sautent un dossier verrouillé ; ligne de risque et test.

**M4. Un échec de la construction laisse la page verte de la veille.** [conception-4]
- Lignes 206, 243, 260. Si la partie générée plante, ou si `git fetch` échoue au démarrage, la page n'est pas reconstruite et reste verte, sans bandeau pendant 48 h ; systemd ne prévient personne.
- Correction : la construction de la page s'exécute même après l'échec d'une étape ; l'étape en échec est notée dans un fichier d'état, et « économie et jeu » passe au rouge (« construction en échec ») ; ligne de risque.

**M5. « Seul le code de `main` est exécuté » n'est pas garanti dans `.worktrees/accueil`.** [conception-5]
- Lignes 259, 262. `git checkout --detach origin/main` garde les modifications locales ; un fichier modifié dans le worktree serait exécuté chaque jour. L'installation des unités n'est pas décrite (un lien suivrait la branche extraite).
- Correction : écrire les commandes (`checkout --force --detach origin/main`, `clean -fd`, refus si `git status --porcelain` n'est pas vide) ; unités installées par copie depuis `main`.

**M6. Après une coupure de courant, un segment visible peut être incomplet.** [conception-6]
- Lignes 164 et 165. Le renommage est atomique mais pas durable sans `fsync`.
- Correction : `fsync` du `.tmp`, renommage, `fsync` du dossier `events/` ; une erreur de lecture Parquet range la partie « segments illisibles : à régénérer » au lieu d'interrompre la page.

**M7. L'alternative B est rejetée sans raison technique, alors qu'il en existe une.** [conception-7]
- Lignes 290 à 295. Sous Linux, renommer un dossier vers un dossier non vide échoue : la régénération d'une partie qui a déjà des segments devrait supprimer `events/` puis renommer, ce qui rouvre une fenêtre sans aucun segment. Le renommage fichier par fichier remplace chaque segment de façon atomique.
- Correction : écrire cette raison dans « Raison du rejet », si le propriétaire la reprend.

**M8. Le jeton en lecture seule ne protège pas autant que la ligne de risque l'annonce.** [conception-8]
- Lignes 261, 408, 438. Le service tourne sous le compte du propriétaire : le code peut lire `~/.config/gh/` et les clés SSH.
- Correction : écrire le risque résiduel ; aucun repli sur l'authentification de `gh` (`GH_TOKEN` imposé, `GH_CONFIG_DIR` vers un dossier vide) ; isoler l'unité (`InaccessiblePaths=%h/.config/gh %h/.ssh`, `ProtectHome=read-only` avec exception pour les dossiers de sortie).

**M9. Le dépliage de `OrderId` contredit la liste des colonnes.** [structure-1, conception-12]
- Lignes 156-157. `causation_id`, `entry_cause` et `order_id` sont des `OrderId` composés (`actor_id`, `tick`, `number`).
- Correction : règle explicite (`<champ>_actor_id`, `<champ>_tick`, `<champ>_number` ; trois colonnes nulles pour un `OrderId` absent) et listes corrigées.

**M10. Les métriques de l'avancement diffèrent entre l'objectif 4, le point 1 et le point 8 ; leurs fourchettes n'ont pas de place fixée.** [structure-2, style-M4]
- Correction : les trois métriques partout ; le point 6 ne vise que l'économie par fenêtre, et dit où vivent les trois fourchettes de l'avancement.

**M11. La durée de `panneau` ne peut pas être mesurée en CI au point 9.** [structure-3]
- Le point 9 est une pull request de fonctionnalité, qui ne touche pas `ci.yml` ; la tâche n'y entre qu'au point 12.
- Correction : mesure locale au point 9, puis en CI dans la pull request protégée du point 12, avant que le propriétaire applique la protection ; un `timeout-minutes` sur la tâche [conception-17].

**M12. Il manque un tableau des identifiants fixés par M2.** [structure-4]
- Le document de M1 en avait un (§12, §13). M2 disperse `read_events`, `complete`, `connect`, `check_invariants`, `idle_threshold_ticks`, `PANEL_REVISION`, `play`, les modules, la tâche `panneau`, l'étiquette « version changée ».
- Correction : un point « 12. Les identifiants fixés par M2 », avec les signatures publiques en anglais (`check_invariants(before, after, events)`) [structure-N5, style-N19].

**M13. Le signal des versions changées n'a pas d'objectif.** [structure-5]
- Correction : compléter l'objectif 7, ou un objectif 9 : « toute version changée est signalée par le contrôle de garde », vérifié par `tests/outillage/test_garde.py`, le canari `version-sans-signal` et l'essai E7.

**M14. « Instantané » a deux sens.** [style-M1]
- Correction : « renommage atomique (le fichier apparaît d'un coup, entier ou pas du tout) » ; « instantané » réservé au `Snapshot`.

**M15. Phrase qui dit le contraire de son sens (ligne 207).** [style-M2]
- Correction : « Le registre refuse déjà un montant nul ou négatif, et une écriture dont le compte débité est aussi le compte crédité (`post`). Vérifiées à partir des événements, ces deux règles ne pourraient jamais échouer. »

**M16. La provenance des décisions contredit le tableau.** [style-M3, structure-N1]
- P et T sont des propositions de l'agent de code ; la forme de la page est imposée par le niveau 1 ; la colonne « Date » contient de la prose.
- Correction : nuancer les phrases d'introduction ; ajouter une colonne « Origine ».

**M17. Le changement principal est écrit en jargon non expliqué (Overview).** [style-M5]
- Correction : gloser JSONL, Parquet, DuckDB et segment à leur première occurrence ; « pour qu'aucun chiffre ne soit calculé sur un fichier incomplet ».

**M18. Les mesures qui fondent les fourchettes ne sont pas refaisables.** [style-M6]
- Correction : nommer la commande qui les refait après M2, ou les déclarer provisoires et remesurées par une étape nommée du plan.

**M19. La parade de `ranges.py` suppose que le propriétaire lit du code.** [style-M7]
- Correction : l'agent de code met en tête du résumé de toute pull request qui touche `ranges.py` la liste des fourchettes modifiées (ancienne et nouvelle valeur) ; sinon, dire que le changement passe sans signal.

## 🟢 Nit

- **Échappement** étendu au notebook « avancement ». [conception-9]
- **Réussite sur segments illisibles** limitée au cas où `EVENT_SCHEMA_VERSION` diffère. [conception-10]
- **Ordre de `read_events`** : trié par (`tick`, `seq`). [conception-11]
- **Indice de prix** : formule entière avec une seule division finale ; la liste des minerais vient des réglages du code. [conception-13]
- **Rouge pour un invariant non vérifiable** (fichier absent, partie incomplète) : écrire l'interprétation. [conception-14]
- **Heure de construction et place occupée** : métadonnées de la page, hors de la règle « chaque chiffre a son notebook ». [conception-15]
- **Passages de `nuit.yml`** : ne lire que ceux de la branche `main`. [conception-16]
- **Dépassement du budget** sans détecteur : une métrique « taille de la dernière partie générée » avec fourchette. [conception-17]
- **ADR 0008** : l'argument « deux commandes au lieu d'une » ne départage pas ; dire que `creer_pnj` passe dans `tools` et que `__main__.py` l'importe. [conception-18]
- **Alternatives** : « Options écartées » partout (C, D, K, L, O). [structure-N2, style-N27]
- **Renvois** : une seule forme (« Technical Plan, point N », « plan détaillé, point N »), ancres vers M1. [structure-N3]
- **Ligne 10** : « des sections `##` au même niveau que Technical Plan » ; « comme le document de M1 » une seule fois. [structure-N4, style-N27]
- **Mise en forme des « Vérification »** homogène. [structure-N6]
- **Étapes de la construction** : la lecture de GitHub ; place occupée « en tête de la page ». [structure-N7]
- **Questions ouvertes** : « tranchées à l'approbation ; le plan utilise les valeurs proposées ». [structure-N8]
- **Option (a)** : texte de l'ADR repris dans l'Alternative M (« code exécuté chaque jour », doublon). [structure-N9, style-N7]
- **Budget d'événements v1** : taille des segments mesurée au point 7 du plan et écrite au compte rendu. [structure-N10]
- **« Test protégé »** : « créé au point 10, protégé au point 12 ». [structure-N11]
- **Tests non protégés qui lisent `events.jsonl`** (`tests/server/test_partie.py`, `tests/tools/test_economy.py`) à citer au point 7 du plan. [structure, remarque hors périmètre]
- **Termes** : « panneau » (tableau) et « tâche `panneau` » (contrôle) ; « contrôles de nuit » seul ; « place occupée » partout ; « augmenter » une version ; « contrôle de la destruction » ; « partie générée » seul ; « en production » remplacé ; « alternative J du document de niveau 1 (Grafana) ». [style-N1 à N8]
- **Jargon à gloser** : worktree, détaché sur `origin/main`, mutation complète, notebook, marimo, fichiers d'unité, jeton à grain fin, passage, canari ; détails d'outil (`mo.cli_args()`) renvoyés aux Additional Resources ; colonnes imbriquées ; palier. [style-N9 à N12]
- **Phrases** : « uniquement le dossier `events/` » ; « la suite à donner à ce jugement » ; « Dans le registre » ; « positifs ou nuls » ; « nom proposé, définitif à l'approbation » ; « minerai stocké » à préciser ; valeur de `tax_rate_bp` ; « elle écrit que la comparaison est impossible » ; phrase sans verbe ; paragraphe « Devenir obligatoire » en liste ; « aucun toléré » ; « peut être faux pour cette lecture » ; qui révise le budget. [style-N13 à N26]
- **Estimations** marquées comme telles (0,4 Mo, 30 s) ; historique de revue réduit à une date ; pyarrow sans détails de version dans « Avantages » ; deux phrases de l'ADR reprises. [style-N27]
