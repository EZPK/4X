# Goldfish Annotated Review Report (étape 7, tour 4)

**Status: resolved** — le 2026-11-29, après que l'agent de code a signalé la poursuite de l'instabilité sur l'isolement de la construction quotidienne, le propriétaire a choisi le **modèle « erreurs »** : les mécanismes de M2 protègent contre les erreurs, pas contre un code délibérément malveillant (niveau 1, §10 ; `CLAUDE.md`). Il a aussi fixé deux identifiants : `event_columns` (`schema/events.py`) et `github.json` (`~/.local/share/fourx/`).

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (lignes 1 à 588, version du commit `80113bc`) et `docs/adr/0008-tools-importe-clients-et-policies.md`
**Constats :** ceux de `critic_report_tour4.md`.

## Résolution, constat par constat

- **B1 (fuite par le cache d'`uv`)** — PROPOSE FIX, appliqué sous le modèle « erreurs » : le bac à sable complet est retiré (alternative S, option b ; alternative X). Le service garde ce qui protège contre les erreurs : clone dédié en HTTPS anonyme, jeton en lecture seule sans repli, écriture limitée à ses dossiers, au cache et aux Python d'`uv` et aux parties jouées (`ProtectHome=read-only`, `ReadWritePaths=`). Le cache partagé n'est plus une contradiction : aucune protection contre la malveillance n'est affirmée.
- **M1 (juge dans la même tâche)** — PROPOSE FIX : une seule tâche, avec un environnement Python propre au code de `main` ; l'affirmation est ramenée à ce que garantit le juge (une erreur de la branche n'altère pas le verdict) ; l'option des deux tâches est rangée dans l'alternative W.
- **M2 (déterminisme)** — PROPOSE FIX : `PYTHONHASHSEED` fixé dans la tâche et la construction ; test d'une partie générée courte sous deux valeurs ; ligne de risque.
- **M3 (fourchette de la masse)** — PROPOSE FIX : la fourchette de M1 porte sur la croissance de la masse, affichée à côté de sa valeur.
- **M4 (jeton expiré)** — PROPOSE FIX : état illisible au rouge (« état des contrôles inconnu »), date d'expiration lue, « jeton expiré » et alerte avant l'échéance ; la métrique « appels GitHub en échec » disparaît (deux métriques d'avancement).
- **M5 (invariants de la branche ignorés)** — PROPOSE FIX : la tâche `panneau` échoue sur une violation d'invariant de la partie de la branche.
- **M6 (partie générée sans section)** — PROPOSE FIX : Technical Plan, point 12 ; le tableau des identifiants passe au point 13 ; l'ADR renvoie au point 12.
- **M7 (identifiants)** — PROPOSE FIX : tableau complété ; `event_columns` et `github.json`, noms fixés par le propriétaire.
- **M8 (décisions absentes)** — PROPOSE FIX : lignes ajoutées au tableau du point 1 (modèle de menace, verrou, invariant non vérifiable, comparaison impossible, budget, `PYTHONHASHSEED`, lecture par exécution) ; alternatives X et Y ; « sans alternative pesée » écrit quand c'est le cas.
- **M9 (budget)** — PROPOSE FIX : la lecture de l'exigence du niveau 1 est écrite (budget par jour et par dossier, qui englobe les événements ; parties jouées hors budget, avec la raison).
- **M10 à M14 (style)** — PROPOSE FIX : `mise` présenté comme outil ; « unités » définies (service et minuteur) ; « toujours signalée » remplacé par le rôle du canari ; « exécutions sans résultat net » défini à la première mention ; raison de la décision H reformulée (indice non mesurable).
- **Nits** — PROPOSE FIX pour tous, sauf : « code qui survit dans `.git/` et `.venv` du clone » (DECLINE : hors du modèle « erreurs ») et « contrôle d'écriture du cache d'`uv` au démarrage » (DECLINE : même raison). La forme par tick de l'invariant 3 devient un vérificateur à totaux cumulés (`InvariantChecker`), sur le modèle de `verifier_invariants`.
