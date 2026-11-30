# Étape 8 : prise de recul intermédiaire

**Cible :** `docs/designs/niveau-2-m2-observabilite.md`, fichier entier (838 lignes ; version du commit `b21ec42`), et `docs/adr/0008-tools-importe-clients-et-policies.md`.
**Relecteur, sans contexte :** `agents/zoom_out.md` (Skeptical Architect), standard `zoom-out-standard.md` ; rapport de l'étape 5 (`zoom_out_report.md`) fourni en contexte.
**Verdict :** CHANGEMENTS RECOMMANDÉS — 0 Blocker, 5 Major, 5 Nit. ADR 0008 : aucun constat.

**Diagnostic.** Le cœur du document reste à la bonne taille : segments écrits sous un nom temporaire, `fsync` puis renommage ; une table par type ; un seul chemin de calcul, en entiers ; un seul vérificateur d'invariants ; `PYTHONHASHSEED` fixé ; préfixe `payload_` des seuls homonymes. La croissance depuis l'étape 5 se concentre en périphérie, à trois endroits : la concurrence autour des parties jouées, l'architecture du juge de la tâche `panneau` et du signal des versions, le durcissement de la construction quotidienne. Beaucoup de précautions n'existent que pour en faire tenir une autre, et plusieurs dépassent le modèle « erreurs » que le document se donne.

---

## 🟡 Major

**M1. La régénération automatique des parties jouées entraîne un échafaudage de verrous.** Verrou exclusif, dossier `.init` et son nettoyage, verrou partagé en lecture, `connect()` qui garde le verrou, écriture du service dans `.worktrees/stable/runs/` (dans le dépôt de travail, contre la raison du clone dédié), tests de concurrence. Les parties jouées sont rares, l'utilisateur est seul, la course traitée par `.init` dure quelques microsecondes, et un notebook ouvert bloquerait toute régénération.
- *Proposition :* régénération des parties jouées manuelle (la commande existe), construction en lecture seule sur `.worktrees/stable/runs/`. Garder l'écriture atomique des segments et `complete()` (« neuf fichiers présents »). Facultatif : le serveur tient `run.lock` pour afficher « en cours », et `regenerer` refuse un dossier verrouillé. Retirer `.init`, le verrou partagé, l'écriture dans le dépôt de travail, les tests de concurrence, les alternatives AB et V. La page affiche « sans segments : en cours, ou à régénérer », avec la commande.
- *Perdu :* une partie jouée plantée demande une commande manuelle ; une lecture pendant une régénération manuelle peut voir des types mélangés (limite déjà acceptée).

**M2. Le juge « code de `main` » relit les segments de la branche.** Il ouvre le cas « comparaison impossible » (la tâche obligatoire réussit sans comparer, précisément quand le format change), et ne protège que partiellement : segments et `invariants.jsonl` sont produits par le code de la branche. Dans le modèle « erreurs », une erreur de métrique de la branche produit un écart, donc un échec visible.
- *Proposition :* chaque côté joue avec son propre code et écrit un `grandeurs.json` (entiers) et `invariants.jsonl` ; un script de la bibliothèque standard, lancé depuis la copie de `main`, compare les deux JSON. L'alternative Y et le cas « comparaison impossible » disparaissent. Une correction de métrique apparaît comme un écart et demande `PANEL_REVISION` + 1.
- *Perdu :* une ligne de plus pour une correction de métrique ; une erreur qui compenserait exactement un changement de comportement passerait (invraisemblable sans intention). Décisions W et Y à présenter de nouveau au propriétaire.

**M3. Le signal « version changée » est construit trois fois.** `tools/versions.py` et sa copie dans `garde.py` avec un test d'identité ; étiquette et bloc dans la description ; canari `version-sans-signal` avec une commande dédiée ; essai E7.
- *Proposition :* (a) un seul lecteur, dans `.github/scripts/`, en bibliothèque standard, que le workflow appelle avant de passer la liste des versions changées à `panel comparer` ; retirer `tools/versions.py`, la copie et le test d'identité ; (b) garder l'étiquette ; (c) retirer le canari `version-sans-signal` et sa commande, ou l'essai E7, pas les deux.
- *Perdu :* la revérification de l'étiquette chaque nuit (restent les tests protégés de `test_garde.py`).

**M4. La construction quotidienne empile des garde-fous opérationnels.** Fichier témoin à chaque lancement, détection de « configuration à réinstaller », script de secours et son unité, `construction.lock` (systemd ne lance déjà pas deux fois la même unité), contrôle après `clean -fdx` (ne peut pas se déclencher), page écrite avec l'ancien code quand la mise à jour échoue (d'où la métrique « âge du code »).
- *Proposition :* garder `ProtectHome` et `ReadWritePaths`, `systemd-analyze verify`, le fichier témoin à l'installation et au premier lancement réel, et le refus par la conservation de tout chemin hors de sa racine. Retirer le reste. Un échec de mise à jour du clone devient un échec de la construction.
- *Perdu :* un échec d'installation ne se voit que par le bandeau (au pire 48 h ; seuil ramenable à 26-30 h) ; une unité ancienne n'est plus signalée.

**M5. L'avancement utilise un jeton et trois métriques.**
- (a) Le dépôt est public : exécutions, pull requests et fusions se lisent sans authentification (60 requêtes par heure suffisent). Retirer le jeton, son expiration, l'alerte et la cause 401. Sans identifiant, une erreur ne peut rien faire sur le dépôt. *Perdu :* la marge de requêtes. *À vérifier à la mise en œuvre.*
- (b) Fraîcheur = âge de la dernière exécution de `nuit.yml` au résultat net ; la métrique « exécutions sans résultat net » disparaît. *Perdu :* une annulation isolée ne passe plus à l'orange tout de suite.
- (c) « Âge du code de la construction » disparaît avec M4.

## 🟢 Nit

- **N1.** Le Technical Plan descend jusqu'aux options de commande et à un en-tête HTTP : garder la règle, renvoyer le reste au plan détaillé.
- **N2.** Nouveaux essais au démarrage : `Restart=on-failure`, `RestartSec=`, `StartLimitBurst=` plutôt que deux boucles écrites à la main.
- **N3.** La liste manuelle des fourchettes changées n'est vérifiée par rien : l'étiquette suffit.
- **N4.** Échappement : préciser `html.escape` ou un moteur de gabarits qui échappe par défaut.
- **N5.** Si M1 à M5 sont retenus, retirer les alternatives et risques devenus sans objet (AB, V, Y, option (a) de S, une partie de Q).

## À garder

Le modèle de menace explicite ; l'écriture atomique des segments et une table par type ; `read_events` comme seule entrée ; l'extension de `window_stats` ; les entiers ; `InvariantChecker` ; `PYTHONHASHSEED` et son test ; le clone dédié en HTTPS anonyme ; `ProtectHome=read-only` ; l'étiquette « fourchettes changées » ; le canari `metrique-sans-version` et l'essai E6 ; la conservation des 7 dernières parties générées et le budget mesuré.
