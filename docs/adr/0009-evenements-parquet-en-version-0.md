# ADR 0009 — Les événements passent au Parquet sans changer de version

- **Numéro :** 0009
- **Titre :** Les événements passent au Parquet sans changer de version
- **Statut :** acceptée
- **Date :** 2026-11-30 ; acceptée le même jour, avec l'approbation du niveau 2 de M2
- **Décideur :** le propriétaire
- **Contexte :**
  - *Le cadre.* Le niveau 1 annonce pour M2 des « événements v1, Parquet » (§9, tableau des domaines ; §11, ligne M2). Sa règle de version des événements (§7) est : « régénérés par rejeu ; ajouts seulement dans une version majeure ».
  - *Le constat.* La revue EGM du [niveau 2 de M2](../designs/niveau-2-m2-observabilite.md) (étape 9) a relevé que `step` écrit `event_schema_version` dans chaque événement (`src/fourx/core/step.py`), et que les événements du tick entrent dans l'état (`State.last_tick`), donc dans son empreinte (`src/fourx/core/fingerprints.py`). Monter la version changerait toutes les empreintes de référence.
  - *Le changement de M2.* Seule la forme de stockage change (fichiers JSONL, puis segments Parquet) ; les types d'événements, leurs champs et leurs classes de visibilité ne changent pas.
- **Options :**
  - **(a) Version 1, et `RULES_REVISION` à 2 :** la version dit aussi la forme de stockage ; mais toutes les empreintes changent, les références de M1 sont régénérées, M2 change `rules_version`, et les parties jouées de M1 ne se régénèrent plus.
  - **(b) Version 0 :** la forme se reconnaît aux fichiers (`events.jsonl` ou `events/*.parquet`) ; aucune empreinte ne change, les parties de M1 se régénèrent ; mais le niveau 1 doit être corrigé.
- **Décision :** l'option (b), choisie par le propriétaire le 2026-11-30. `event_schema_version` ne monte que lorsque les événements eux-mêmes changent, comme le dit déjà le §7 du niveau 1.
- **Conséquences :**
  - le niveau 1 est modifié dans la pull request qui accepte cette ADR : au §9, « M2 (v1, Parquet) » devient « M2 (v0, segments Parquet) » ; au §11, « Événements v1, Parquet » devient « Événements en segments Parquet » ;
  - le niveau 2 de M2 (Technical Plan, point 2 ; alternative AE) suit déjà cette décision.
- **Condition de révision :** si un changement de la forme de stockage doit un jour être distingué par une version, on crée une version de format propre aux segments, distincte de `event_schema_version`, plutôt que de monter celle-ci.
- **Section du niveau 1 modifiée :** §9 et §11, dans la pull request qui accepte cette ADR.
