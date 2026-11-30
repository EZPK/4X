# Goldfish Annotated Review Report (étape 7, tour 5)

**Status: resolved** — le 2026-11-29. Le plafond de cinq tours est atteint sans convergence. Le propriétaire a choisi de résoudre les constats sans nouveau tour de l'étape 7, puis de passer à l'étape 8. Il a tranché la règle des colonnes homonymes : préfixe `payload_` devant les seuls champs qui portent le nom d'un champ de l'enveloppe.

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (lignes 1 à 637, version du commit `acb9856`) et `docs/adr/0008-tools-importe-clients-et-policies.md`
**Constats :** ceux de `critic_report_tour5.md`.

## Résolution, constat par constat

- **B1 (colonnes en double)** — PROPOSE FIX : règle des champs homonymes (`payload_actor_id`, `payload_actor_kind` pour `character_created`), test d'unicité des noms ; alternative AA (tout préfixer), écartée.
- **M1 (rattrapage sans réseau)** — PROPOSE FIX : nouveaux essais avec délai croissant pendant 10 minutes au plus ; causes distinctes ; commande de relance affichée ; ligne de risque.
- **M2 (limite d'écriture non vérifiée)** — PROPOSE FIX : fichier témoin dont l'écriture doit être refusée, à chaque lancement ; `systemd-analyze --user verify` à l'installation ; ligne de risque.
- **M3 (causes hors de la règle du niveau 1)** — PROPOSE FIX : « écart entre la destruction et les taxes » (fourchette 0 à 0) et « âge du code de la construction » (0 à 48 h) deviennent des métriques avec fourchette.
- **M4 (objectif 4)** — PROPOSE FIX : complété.
- **M5 (renvoi)** — PROPOSE FIX : « plan détaillé, point 7 ».
- **M6 (origine des décisions)** — PROPOSE FIX : introduction des alternatives et raison de J complétées ; `PYTHONHASHSEED` noté « sans alternative pesée ».
- **M7 (objectif 10)** — PROPOSE FIX : limité au dossier personnel, dossiers d'`uv` cités.
- **M8 (budget)** — PROPOSE FIX : « 52 Mo par partie générée, soit 52 Mo par jour » partout.
- **M9 à M11 (style)** — PROPOSE FIX : « sans qu'aucune version ne couvre ce changement » ; jargon expliqué (`PYTHONHASHSEED`, échappé, code 401, exécution, sans horloge, contrat d'imports, identifiants enregistrés, clone modifié, ensemble de textes) ; émission de motif `ORE_SALE`.
- **Nits de conception** — PROPOSE FIX : verrou partagé pendant la lecture et pendant la vie de `connect` ; renommage du dossier `.init` avant tout autre fichier, nettoyage des `.init` abandonnés ; mêmes commits comparés par la tâche et le contrôle de garde (`head.sha`, `base.sha`) ; une seule règle de lecture des constantes (`read_version_constant`, deux formes), recopiée à l'identique dans le contrôle de garde et testée ; préfixe `-`, chemin du dépôt de travail, comparaison au modèle complété, installation depuis la version stable, limites du script de secours ; échappement de toute chaîne non constante, texte brut dans le notebook ; jeton passé à la seule étape GitHub, droits 600 ; autre `event_schema_version` marquée « à régénérer » ; fourchettes liées aux réglages par `RULES_REVISION` ; alternatives AB, AC et AD pour les trois décisions sans alternative ; ligne exacte du §1 dans l'ADR 0008 ; décision sur le dernier résultat net.
- **Nits de structure et de style** — PROPOSE FIX pour tous, sauf « pyarrow » (déjà présenté à l'alternative L ; une glose ajoutée au point 3 serait redondante : DECLINE).
