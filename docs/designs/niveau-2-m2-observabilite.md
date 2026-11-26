# M2 : observabilité (document de niveau 2)

*   **Auteur :** Thomas (thom.bruyer)
*   **Statut :** Proposed
*   **Date :** 2026-11-26
*   **Niveau 1 :** [architecture-niveau-1.md](./architecture-niveau-1.md) (CUJ 5, §3, §6, §7, §9, §9bis, §10, §11 ligne M2, objectif 6)
*   **Jalon précédent :** [niveau 2 de M1](./niveau-2-m1-noyau.md), livré le 2026-11-26. Le niveau 1 fait foi en cas d'écart.
*   **ADR liée :** [0008](../adr/0008-tools-importe-clients-et-policies.md), `tools` importe `clients` et `policies` (proposée).

Les titres de section (`##`), le statut et les intitulés du gabarit du plan suivent le gabarit de conception d'EGM, en anglais, comme le document de M1. Le reste est en français (convention de langue du glossaire).

## Overview

M2 donne au propriétaire **un seul endroit où voir si le projet va bien** : la page d'accueil de l'observabilité. Elle affiche, pour chaque domaine disponible à ce jalon, un statut vert, orange ou rouge, une phrase d'explication, et pour chaque chiffre un lien vers le notebook qui le calcule (CUJ 5).

Deux domaines sont disponibles à M2 (niveau 1, §9) :
- **économie et jeu**, calculé à partir des événements ;
- **avancement du projet**, calculé à partir de l'API GitHub, contrôles de nuit compris.

Pour que les chiffres de jeu et d'économie soient fiables, M2 change aussi la forme des événements : ils passent de la version 0, en fichiers JSONL jetables, à la **version 1, en segments Parquet** ajoutés par le serveur et lus par DuckDB (niveau 1, §3).

Enfin, M2 ajoute un **contrôle obligatoire** sur chaque pull request : un panneau de 3 à 5 métriques, calculées sur des parties générées à graine fixe et comparées à celles de `main` (niveau 1, §10 et §9bis).

M2 ne change pas les règles du jeu, ni l'écran du client.

## The Problem

*   **Aucune vue d'ensemble.** Pour savoir si le projet va bien aujourd'hui, le propriétaire doit croiser lui-même :
    - les courriels d'échec de GitHub Actions, seul signal des contrôles de nuit avant M2 (niveau 1, §9) ;
    - l'état des pull requests et des jalons sur GitHub ;
    - les mesures d'économie, qui n'existent que dans des tests et dans le compte rendu de M1.
*   **Les événements ne sont pas faits pour l'analyse.** Les événements v0 sont des fichiers JSONL d'un dossier de partie, écrits ligne à ligne par `EventsWriter` : rien ne signale à un lecteur qu'un fichier est complet, ni qu'une partie s'est arrêtée proprement. Rien ne les rassemble d'une partie à l'autre, et aucune requête ne les lit directement.
*   **Les calculs d'économie sont enfermés dans des tests.** `fourx.tools.economy` calcule les émissions, destructions et masse monétaire par fenêtre de 10 000 ticks, mais il ne sert que dans les tests : ses propres tests, et les fourchettes de la partie de référence (`tests/economie/`). Aucun chiffre n'est visible hors de la CI, et rien ne montre au propriétaire qu'un chiffre affiché vient bien des événements (objectif 6 du niveau 1).
*   **Un changement de code peut déplacer l'économie sans que personne ne le voie.** Les contrôles de M1 vérifient la conservation et les fourchettes de la partie de référence. Ils ne montrent pas, sur une pull request, de combien un changement fait bouger les grandeurs du jeu par rapport à `main`. Le propriétaire, qui ne lit pas le code, n'a pas de chiffre à regarder avant de fusionner.

## Goals

Chaque objectif est vérifiable par un contrôle automatique, ou validé explicitement par le propriétaire quand le document le dit.

1. **Les événements passent en version 1, en segments Parquet.** Le serveur écrit les événements en segments Parquet, avec `event_schema_version` = 1. Les événements v0 ne sont pas convertis : ils sont régénérés par rejeu (niveau 1, §7).
   *Vérification :* des tests d'écriture et de lecture des segments, et un test qui régénère les segments d'une partie à partir de son journal et retrouve les mêmes événements.
2. **DuckDB ne lit jamais un segment incomplet** (niveau 1, §3 : moyen à fixer ici).
   *Vérification :* un test qui interrompt l'écriture d'un segment à plusieurs moments, puis vérifie que la lecture ne voit que les segments complets.
3. **Chaque chiffre de jeu ou d'économie de la page d'accueil se recalcule à partir des événements** (objectif 6 du niveau 1, critère de sortie de M2).
   *Vérification :* un test recalcule chaque chiffre de ces domaines à partir des seuls segments d'événements, et le compare à celui de la page.
4. **La page d'accueil répond au CUJ 5.** Pour chaque domaine disponible, elle affiche un statut, une phrase d'explication, et pour chaque chiffre un lien vers le notebook qui le calcule. Un domaine est rouge si un invariant est violé ou si un contrôle après fusion échoue sur `main`, orange si une métrique sort de sa fourchette, vert sinon (niveau 1, §9).
   *Vérification :* des tests de la règle des statuts, cas par cas ; un scénario qui construit la page à partir d'événements et d'un état GitHub de test ; le verdict du propriétaire sur la page réelle, consigné dans le compte rendu de M2.
5. **Les fourchettes des métriques sont fixées et justifiées dans ce document** (niveau 1, §9 : « Les fourchettes sont fixées au niveau 2 de M2 »).
   *Vérification :* chaque métrique de la page a une fourchette écrite dans le Technical Plan, avec sa source (mesure ou raisonnement).
6. **La page dit de quand datent ses données.** Elle est produite par une tâche planifiée sur le portable (niveau 1, §9bis), qui n'est pas toujours allumé. Sans date visible, une page vieille de plusieurs jours aurait l'air à jour.
   *Vérification :* un test de la page : l'heure de construction y est écrite, avec le script du bandeau et son seuil de 48 h ; le propriétaire ouvre une page construite avec une heure ancienne et confirme le bandeau (compte rendu de M2). Le script ne s'exécute pas dans les tests, qui n'ont pas de navigateur.
7. **Le panneau de métriques devient un contrôle obligatoire.** Sur chaque pull request, la CI calcule 3 à 5 métriques sur des parties générées à graine fixe, les compare à celles de `main`, et publie le panneau. La protection de `main` l'exige (niveau 1, §10).
   *Vérification :* la protection de `main` relue par la tâche de nuit ; un essai, sur le modèle des essais E1 à E5 de M1, avec un changement qui déplace une métrique hors de sa tolérance : le contrôle échoue et la fusion est refusée.

## Non-Goals

*   **Les autres domaines de l'observabilité.** Joueurs IA (MLflow) à M4, santé technique (télémétrie) à M5 (niveau 1, §9).
*   **Le disjoncteur et l'arrêt d'urgence** d'un joueur IA : M5 (niveau 1, §9).
*   **Grafana, Prometheus, ou toute autre pile d'observabilité.** Grafana n'arrive qu'avec un serveur qui tourne 24 h/24, et seulement pour la santé technique (niveau 1, §9 ; alternative J).
*   **Une page d'accueil publiée sur Internet.** Elle est produite et lue sur le portable (niveau 1, §9bis).
*   **L'historique public** tiré des événements de classe « public » : il sert le monde en ligne, à partir de M5.
*   **Les migrations d'événements entre versions.** Avant M5, un changement incompatible fait monter la version, et les événements sont régénérés par rejeu (niveau 1, §7).
*   **L'écran du client.** La suite du verdict sur l'objectif 18 de M1 (cadre « Prochaine étape ») et la conception du cadre modulaire ne font pas partie de M2.
*   **Les règles du jeu.** M2 ne change ni `step`, ni les réglages, ni `rules_version`.

## Open Questions

*   **Nom de `T_inactif`.** Le glossaire attend son nom définitif de ce document. Proposé : `idle_threshold_ticks`, valeur 10 000 ticks (Technical Plan, point 4). À confirmer à l'approbation.
*   **Heure de la tâche planifiée.** Proposé : 06 h 00, heure locale, avec rattrapage au démarrage. À confirmer par le propriétaire, selon ses horaires d'usage du portable.
*   **Dossier de sortie de la page.** Proposé : `~/.local/share/fourx/accueil/`, hors du dépôt. À confirmer.

## Critical User Journeys (CUJs)

### CUJ 5 : le propriétaire vérifie la santé du projet (niveau 1, repris)

*   **Given :** la tâche planifiée a tourné depuis `main` dans les 48 dernières heures ; au moins une partie jouée a ses neuf segments.
*   **When :** le propriétaire ouvre `index.html` dans son navigateur.
*   **Then :**
    - la section « économie et jeu » affiche un statut vert, orange ou rouge et une phrase qui en donne la cause ;
    - la section « avancement du projet » affiche un statut et sa cause, puis le jalon en cours, les pull requests ouvertes et les fusions des sept derniers jours ;
    - la section « parties jouées » liste les parties, sans statut ;
    - chaque chiffre est un lien vers le notebook exporté qui le calcule, et ce notebook affiche le même chiffre ;
    - l'heure de construction est écrite en tête ; aucun bandeau n'apparaît.

### CUJ B : un changement déplace l'économie sans l'annoncer

*   **Given :** une pull request modifie le comportement des PNJ sans augmenter leur `policy_version`.
*   **When :** la CI tourne sur la pull request.
*   **Then :** la tâche `panneau` échoue ; son résumé montre, pour chaque métrique, la valeur sur `main`, celle de la branche et l'écart ; la fusion est refusée tant que la tâche est rouge.

## Technical Plan (Architecture)

```text
  Portable (tâche planifiée, chaque jour, depuis main)        CI GitHub (chaque pull request)
  +-------------------------------------------------+        +-------------------------------+
  | partie générée : graine 1, 100 000 ticks, PNJ   |        | partie générée sur la branche |
  |   (tools : server + clients + policies)         |        | partie générée sur main       |
  |        |                                        |        |        |              |       |
  |        v                                        |        |        v              v       |
  | runs/<partie>/events/<type>.parquet  (v1)       |        |   5 métriques     5 métriques |
  |        |                                        |        |        \______  ______/       |
  |        v                                        |        |               v               |
  | tools : métriques (DuckDB) + invariants         |        |  égalité exacte, sauf version |
  |        |                       parties jouées --+--+     |  de règles ou de PNJ changée  |
  |        v                       (sans statut)    |  |     |  -> résumé de la tâche        |
  | page d'accueil statique  <---------------------+---+     +-------------------------------+
  |   économie et jeu | parties jouées | avancement |
  |   chaque chiffre -> notebook marimo exporté     |
  |        ^                                        |
  |        | API GitHub (authentification de gh)    |
  +-------------------------------------------------+
```

### 1. Décisions prises pour M2

Toutes prises par le propriétaire, en session, le 2026-11-26, après présentation des options (voir Alternatives Considered).

| Question | Décision |
| :-- | :-- |
| Forme des événements dans Parquet | une table par type d'événement |
| Complétude des segments | un segment est un seul fichier d'un seul type, écrit sous un nom temporaire puis renommé |
| Parties mesurées par la page | les parties générées donnent le statut ; les parties jouées sont affichées à part, sans statut |
| Découpage des segments | un segment par type et par partie, écrit à la fin de la partie |
| Métriques de l'économie | les six métriques du niveau 1, §9 |
| Règle d'échec du panneau | égalité exacte avec `main`, sauf si `rules_version` ou une `policy_version` change |
| Métriques du panneau | cinq : masse monétaire, émission, destruction, inégalité, vitesse de circulation |
| Parties générées | une seule : graine 1, 100 000 ticks, la partie de référence de M1 |
| Domaine « avancement du projet » | contrôles de nuit, fraîcheur, et travail en cours sans statut |
| Données anciennes | date affichée, et bandeau orange au-delà de 48 h, calculé à l'ouverture |
| Écriture des segments | DuckDB, qui devient une dépendance du jeu |
| Code des parties générées | `tools` peut importer `clients` et `policies` : ADR 0008, proposée |

### 2. Les événements v1

- `EVENT_SCHEMA_VERSION` passe à 1. Les types d'événements, leurs champs et leurs classes de visibilité ne changent pas : seule la forme de stockage change, ce qui suffit à monter la version (niveau 1, §7 : « changement incompatible = montée de version »).
- **Une table par type.** Chacun des neuf types (`character_created`, `order_refused`, `departed`, `arrived`, `mining_started`, `mining_ended`, `sale`, `deposit_regenerated`, `ledger_entry_recorded`) a sa table. Ses colonnes sont :
  - les champs de l'enveloppe (niveau 1, §6) : `tick`, `seq`, `event_schema_version`, `rules_version`, `actor_id`, `actor_kind`, `policy_id`, `policy_version`, `causation_id`, `visibility` ;
  - les champs de la charge utile du type, à plat. Un champ composé est déplié avec un préfixe : l'écriture du registre (`entry`) donne `entry_debit_account_id`, `entry_credit_account_id`, `entry_amount`, `entry_reason`, `entry_cause`. Une cause d'ordre (`OrderId`) est dépliée de la même façon.
- **Types des colonnes :** tous les entiers en `BIGINT` (64 bits signés, niveau 1, §2) ; les énumérations en texte, par leur valeur ; un champ facultatif absent en `NULL`.
- Les types `msgspec` restent la référence. Une fonction de `schema` donne, pour chaque type, la liste ordonnée de ses colonnes et de leurs types, déduite des types `msgspec`. L'écriture et la lecture s'en servent toutes les deux, et un test vérifie qu'un événement écrit puis relu est identique à l'original.

### 3. Les segments et leur complétude

- **Un segment** est un fichier Parquet qui contient tous les événements d'un type pour une partie : `runs/<partie>/events/<type>.parquet`.
- **Écriture :** pendant la partie, le serveur garde les événements en mémoire, rangés par type. À la fermeture de la partie (`Game.close`), il écrit chaque type avec DuckDB dans `<type>.parquet.tmp`, puis le renomme en `<type>.parquet` (`os.replace`, instantané sur un même disque sous Linux). Un type sans événement donne un fichier vide, avec ses colonnes : ainsi, les neuf fichiers présents signifient que la partie s'est fermée normalement.
- **Lecture :** les lecteurs ne lisent que les fichiers `*.parquet`, jamais les `.tmp`. Un fichier visible est donc toujours complet : c'est le moyen demandé par le niveau 1, §3.
- **Limite acceptée** (décision du propriétaire) : les neuf fichiers d'une partie sont renommés l'un après l'autre. Un lecteur qui tombe entre deux renommages voit une partie avec certains types seulement, et un chiffre qui croise plusieurs types peut alors être faux. La page ne lit que les parties dont les neuf fichiers sont présents ; le cas restant (lecture pendant les renommages) est rangé dans Risks & Mitigations.
- **Plantage :** une partie qui s'arrête sans fermeture ne laisse aucun segment, seulement ses `.tmp` éventuels, que le serveur supprime au démarrage suivant. Ses segments se régénèrent en rejouant son journal (niveau 1, §3 : « les événements non publiés sont régénérés »), par une commande de `tools`.
- **Parties de M1 :** leurs fichiers `events.jsonl` (v0) ne sont pas convertis. La même commande régénère leurs segments v1 à partir de leur journal, si besoin (niveau 1, §7).

### 4. Les métriques de l'économie

Les six métriques du niveau 1, §9, calculées par `tools` à partir des seuls segments, avec DuckDB. Toutes sont des **entiers** : les rapports sont exprimés en pour mille, arrondis vers zéro, pour que la comparaison exacte du panneau ne dépende pas d'un arrondi de nombre flottant. Elles sont calculées par fenêtre de 10 000 ticks (les fenêtres de M1) et sur la partie entière.

| Métrique | Définition à partir des événements |
| :-- | :-- |
| masse monétaire | somme des soldes des comptes de portefeuille, de corporation et de séquestre en fin de fenêtre, reconstitués à partir des écritures du registre (niveau 1, §4) |
| émission et destruction par motif | somme des écritures dont le compte débité est le compte d'émission, et de celles dont le compte crédité est le compte de destruction, par motif (calcul de `window_stats`, M1) |
| indice de prix | pour chaque minerai vendu : prix moyen de vente de la fenêtre (paiements ÷ quantités vendues), rapporté à celui de la première fenêtre où ce minerai s'est vendu, en pour mille ; l'indice du panier est la moyenne de ces indices sur les minerais vendus dans la fenêtre. Avec des prix fixes, il varie selon les stations où se font les ventes (de 12 à 15 par unité d'`ore_b` sur la partie de référence) |
| vitesse de circulation | argent sorti des portefeuilles pendant la fenêtre (écritures dont le compte débité est un portefeuille), rapporté à la masse monétaire de fin de fenêtre, en pour mille |
| part de l'argent inactif | somme des soldes des portefeuilles sans aucune écriture depuis plus de `T_inactif` ticks, rapportée à la masse monétaire, en pour mille |
| inégalité des portefeuilles | coefficient de Gini des soldes des portefeuilles personnels en fin de fenêtre, en pour mille |

- **`T_inactif`** reçoit son nom définitif ici (glossaire : « nom définitif au niveau 2 de M2 ») : `idle_threshold_ticks` (proposé), avec la valeur de 10 000 ticks, la taille d'une fenêtre : de l'argent qui n'a pas bougé pendant toute une fenêtre est inactif. C'est un réglage d'analyse, pas une règle du jeu : il vit avec les fourchettes (point 6), hors de `tunables.toml`, et ne change pas `rules_version`.
- Une seule fonction par métrique. La page, les notebooks, le panneau de CI et le test de recalcul (objectif 3) l'appellent tous.
- **Type des comptes.** Les événements ne portent pas le type d'un compte. Dans la tranche 0, les comptes d'émission et de destruction ont des identifiants fixes (`ISSUANCE_ACCOUNT_ID`, `DESTRUCTION_ACCOUNT_ID`), et tous les autres sont des portefeuilles personnels. Les métriques s'appuient sur cette règle, vérifiée par un test. Quand un autre type de compte apparaîtra (corporation, séquestre), un événement devra annoncer l'ouverture de chaque compte avec son type (Future Improvements).
- **Mesures sur la partie de référence** (graine 1, 100 000 ticks, 2026-11-26, script exploratoire hors dépôt) : 1 814 événements, dont 318 écritures et 159 ventes, toutes d'`ore_b` ; masse monétaire de 415 800 à 3 824 217 ; vitesse de circulation de 111 ‰ à 7 ‰ ; argent inactif 0 ‰ sur chaque fenêtre ; inégalité de 7 ‰ à 32 ‰ sur 5 portefeuilles.

### 5. Les invariants recalculés à partir des événements

Le domaine « économie et jeu » est rouge si un invariant est violé (niveau 1, §9). Les invariants du §4 sont vérifiés par `step` à chaque tick ; la page les recalcule à partir des seuls événements de la partie générée, dans la mesure où les événements le permettent :
1. partie double : pour chaque écriture, le montant est positif et les deux comptes diffèrent ; la somme des soldes reconstitués de tous les comptes vaut zéro à chaque tick ;
2. masse monétaire : à chaque tick, sa variation est égale à l'émission moins la destruction du tick ;
3. biens : pour chaque vaisseau et chaque minerai, la quantité vendue cumulée ne dépasse jamais la quantité extraite cumulée, et aucun solde de portefeuille n'est négatif. Le stock en soute n'est pas dans les événements : cette partie de l'invariant 3 reste vérifiée par `step` seul.

### 6. Les fourchettes

Chaque métrique a une fourchette par fenêtre, écrite dans un fichier de `tools` (et non dans `tunables.toml`). Elles sont dérivées de la partie générée (graine 1, ses PNJ, les réglages), selon la même méthode que les bornes de M1 : par raisonnement quand c'est possible, sinon par mesure avec une marge écrite. Le Detailed Implementation Plan donne les valeurs, et pour chacune son calcul :
- masse monétaire, émission, destruction : les bornes de M1 (plan détaillé de M1, point 27), reprises sans changement ;
- indice de prix : pour chaque minerai, entre le prix le plus bas et le prix le plus haut des stations, lus dans les réglages, rapportés l'un à l'autre (pour l'`ore_b` : de 12/18 à 18/12, soit 666 ‰ à 1 500 ‰) ; avec des prix fixes, il ne peut en sortir que si les réglages changent ;
- vitesse de circulation : entre 0 et taxe ÷ (1 − taxe), car la taxe est le seul flux qui sort des portefeuilles dans la tranche 0, et la masse de fin de fenêtre contient au moins les paiements nets de la fenêtre (111 ‰ avec la taxe de 10 %, atteint à la première fenêtre) ;
- argent inactif et inégalité : mesurés sur la partie de référence, avec une marge écrite.

Une fourchette qui change modifie le fichier de `tools`, donc passe par une pull request de fonctionnalité visible.

### 7. Le panneau de métriques en CI

- Une nouvelle tâche de `ci.yml`, `panneau`, sur chaque pull request :
  1. elle joue la partie générée (graine 1, 100 000 ticks) avec le code de la branche ;
  2. elle récupère `main` dans un dossier à part et y joue la même partie ;
  3. elle calcule les cinq métriques sur la partie entière, des deux côtés ;
  4. elle écrit un tableau (métrique, `main`, branche, écart) dans le résumé de la tâche ;
  5. elle échoue si une métrique diffère et qu'aucune version n'a changé entre `main` et la branche : ni `rules_version`, ni la `policy_version` d'un PNJ. Si une version a changé, elle affiche l'écart et réussit.
- Elle écrit dans le résumé de la tâche, pas dans un commentaire de pull request : aucune permission d'écriture n'est nécessaire.
- Elle devient obligatoire quand le propriétaire l'ajoute à la protection de `main` : l'agent de code ne modifie jamais la protection (CLAUDE.md). La tâche de nuit, qui relit la protection, exige alors 13 contrôles au lieu de 12.

### 8. La page d'accueil

- **Production :** une commande de `tools` construit un dossier statique : `index.html`, et les notebooks marimo exportés en HTML (`marimo export html`), un par domaine. Chaque chiffre de la page est un lien vers le notebook qui le calcule, avec la même fonction (point 4).
- **Section « économie et jeu » (avec statut) :** la dernière partie générée. Rouge si un invariant du point 5 est violé, ou si la tâche de nuit `canari` ou `mutation-complete` a échoué sur `main` ; orange si une métrique sort de sa fourchette sur une fenêtre ; vert sinon. La phrase d'explication nomme la cause (invariant, ou métrique et fenêtre).
- **Section « parties jouées » (sans statut) :** pour chaque partie jouée dont les neuf segments sont présents, sa date, sa graine, sa durée en ticks et les six métriques sur la partie entière. Les dossiers de parties lus sont passés à la commande (par exemple `runs/` de la version stable).
- **Section « avancement du projet » :**
  - statut : rouge si le dernier passage de `nuit.yml` sur `main` a échoué ; orange s'il date de plus de 48 h, ou si la CI du dernier commit de `main` a échoué ; vert sinon ;
  - sans statut : le jalon en cours (lu dans `docs/feuille-de-route.md`), les pull requests ouvertes (âge, état des contrôles), et les fusions des sept derniers jours ;
  - les données viennent de l'API GitHub, par `gh` et l'authentification déjà présente sur le portable. Aucun jeton n'entre dans le dépôt.
- **Ancienneté :** l'heure de construction est écrite dans la page. Un petit script dans la page la compare à l'heure d'ouverture et affiche, au-delà de 48 h, un bandeau orange « Données de plus de 48 h ». Les statuts des domaines ne changent pas.

### 9. La tâche planifiée

- Un minuteur systemd de l'utilisateur, sur le portable, une fois par jour, avec rattrapage au démarrage si le portable était éteint à l'heure prévue (`Persistent=true`). Les fichiers d'unité vivent dans le dépôt ; le propriétaire les installe une fois.
- La tâche met à jour un worktree dédié, détaché sur `origin/main` (sur le modèle de la cible `stable` du `Makefile`), puis y joue la partie générée, construit la page et l'écrit dans un dossier hors du dépôt.
- Elle ne pousse rien, ne modifie aucun réglage du dépôt, et n'exécute que le code de `main`.

### 10. Ce qui change dans les paquets

- `schema` : version 1, et la description des colonnes de chaque type (point 2).
- `server` : l'écriture des segments remplace l'écriture JSONL ; nettoyage des `.tmp` au démarrage.
- `tools` : métriques, invariants recalculés, fourchettes, régénération des segments, partie générée, panneau, page. Il peut importer `clients` et `policies` (ADR 0008, proposée) : le contrat d'imports de `tools` et le §1 du niveau 1 changent quand l'ADR est acceptée.
- `core`, `policies`, `clients` : aucun changement. `rules_version` ne change pas.
- Dépendances : DuckDB passe du groupe `notebooks` aux dépendances du jeu ; marimo reste dans le groupe `notebooks`.

## Alternatives Considered

Chaque choix du Technical Plan, point 1, a été présenté au propriétaire avec ses options, leurs avantages, leurs inconvénients et les conditions où elles échouent, sans recommandation. Les options écartées, et la raison de chaque rejet, sont rangées ci-dessous, une entrée par choix.

### Alternative A : une seule table pour tous les types d'événements

*   **Options écartées :** (a) une table large, avec toutes les colonnes de tous les types, vides quand elles ne concernent pas l'événement ; (b) une table avec l'enveloppe en colonnes et la charge utile dans une colonne imbriquée.
*   **Avantages :** un seul fichier par segment, et l'ordre global des événements conservé sans réunir plusieurs tables.
*   **Inconvénients :** (a) une vingtaine de colonnes, en majorité vides, dont certaines changent de sens selon le type (`quantity`) ; (b) des requêtes moins courantes dans les notebooks, et un aller-retour entre pyarrow et DuckDB sur des colonnes imbriquées à types multiples qui restait à essayer.
*   **Raison du rejet :** le propriétaire a choisi une table par type : des colonnes typées sans trous et des requêtes simples, au prix de neuf familles de fichiers.

### Alternative B : un dossier par segment, renommé d'un coup

*   **Avantages :** tous les types d'un segment apparaissent ensemble ou pas du tout, avec une lecture directe par motif de noms.
*   **Inconvénients :** repose sur le renommage instantané d'un dossier, garanti sous Linux sur un même disque seulement ; des dossiers `.tmp` à nettoyer après un plantage.
*   **Raison du rejet :** le propriétaire a choisi le renommage de chaque fichier. Présenté une seconde fois, avec l'écart qu'il crée au niveau 1, ce choix a été maintenu en redéfinissant le segment comme un seul fichier (Technical Plan, point 3).

### Alternative C : un manifeste des segments complets, ou une règle de lecture par plage de ticks

*   **Avantages :** cohérence entre les types d'une même partie, sans dépendre du système de fichiers.
*   **Inconvénients :** un fichier de plus à tenir juste, ou une plage de ticks commune à tous les types avec des fichiers vides ; dans les deux cas, chaque lecteur, notebooks compris, doit passer par une fonction du projet.
*   **Raison du rejet :** plus de code de lecture pour un risque (une lecture pendant les renommages) que le propriétaire accepte.

### Alternative D : ne mesurer que les parties jouées, ou que les parties générées

*   **Avantages :** les parties jouées seules parlent du jeu réel ; les parties générées seules donnent un seul chemin de calcul.
*   **Inconvénients :** les parties jouées sont rares et toutes différentes, ce qui rend les fourchettes sans objet et la page souvent vide ; les parties générées seules ne disent rien des parties réelles.
*   **Raison du rejet :** le propriétaire a choisi les deux : le statut sur les parties générées, les parties jouées affichées à part, sans statut.

### Alternative E : des segments par tranche de ticks (10 000 ou 1 000)

*   **Avantages :** les événements d'une partie en cours deviennent lisibles au fil de la partie, et un plantage ne fait perdre que la tranche en cours.
*   **Inconvénients :** plus de fichiers (jusqu'à 900 pour une partie de 100 000 ticks avec des tranches de 1 000) ; avec 10 000 ticks, plus de 8 h de retard à la période nominale.
*   **Raison du rejet :** le propriétaire a choisi un segment par partie, le plus simple, en acceptant qu'une partie plantée se régénère par rejeu et que ce découpage soit revu pour le serveur persistant de M5 (Future Improvements).

### Alternative F : ne garder que les métriques qui ont un sens dans la tranche 0

*   **Options écartées :** (a) masse monétaire, émission et destruction, inégalité, plus des métriques de jeu (ventes, refus, épuisement), les trois autres métriques du §9 étant reportées ; (b) le minimum déjà calculé à M1.
*   **Avantages :** aucune fourchette sans fondement ; (a) une vue du jeu, pas seulement de l'argent.
*   **Inconvénients :** un écart à la liste du §9 pour M2 ; (b) rien sur le jeu lui-même.
*   **Raison du rejet :** le propriétaire a choisi les six métriques du §9. Les fourchettes des métriques peu variables dans la tranche 0 sont dérivées par raisonnement (Technical Plan, point 6).

### Alternative G : un panneau qui n'échoue qu'hors fourchette, ou au-delà d'une tolérance

*   **Avantages :** hors fourchette, une seule règle pour la page et le panneau ; avec une tolérance, un déplacement notable est attrapé même dans les fourchettes.
*   **Inconvénients :** hors fourchette, un grand déplacement dans des fourchettes larges passe sans bloquer ; la tolérance est un chiffre arbitraire, et une petite dérive répétée s'accumule sous elle.
*   **Raison du rejet :** les parties générées sont déterministes : sans changement de règles ni de PNJ, tout écart est un changement de comportement caché. Le propriétaire a choisi l'égalité exacte.

### Alternative H : un panneau de trois métriques, ou avec deux métriques de jeu

*   **Avantages :** trois métriques sont déjà calculées par `window_stats` ; deux métriques de jeu montreraient l'effet d'un changement sur la façon de jouer.
*   **Inconvénients :** trois métriques ne disent rien de la répartition de l'argent ; des métriques de jeu absentes de la page feraient diverger la page et le panneau.
*   **Raison du rejet :** le propriétaire a choisi les cinq métriques économiques, sans l'indice de prix. Ce choix a été présenté avec un argument faux (« l'indice est constant tant que les prix sont fixes ») : la mesure montre qu'il varie selon les stations où se font les ventes. Après cette correction, le propriétaire a maintenu les cinq métriques (2026-11-26) : l'indice de prix reste sur la page seulement.

### Alternative I : plusieurs graines pour les parties générées

*   **Options écartées :** cinq graines de 100 000 ticks ; vingt graines de 20 000 ticks.
*   **Avantages :** plusieurs mondes, donc des écarts qui n'apparaissent que dans certains mondes.
*   **Inconvénients :** deux à trois minutes de calcul pour cinq graines, des fourchettes à dériver pour chaque monde ; des parties de 20 000 ticks trop courtes pour les phénomènes lents.
*   **Raison du rejet :** le propriétaire a choisi la seule partie de référence de M1 (graine 1, environ 30 s d'après une mesure sur le portable : 2,8 s pour 10 000 ticks). La limite d'un seul monde est rangée dans Risks & Mitigations.

### Alternative J : un domaine « avancement du projet » limité aux contrôles de nuit

*   **Options écartées :** les contrôles de nuit seuls ; les contrôles de nuit plus la fraîcheur, sans le travail en cours.
*   **Avantages :** exactement le niveau 1, sans seuil à inventer.
*   **Inconvénients :** la page ne dit rien de l'avancement réel ; avec les contrôles de nuit seuls, une tâche de nuit qui ne tourne plus laisse la page verte.
*   **Raison du rejet :** le propriétaire a choisi la fraîcheur et le travail en cours, affiché sans statut.

### Alternative K : des données anciennes sans signal, ou qui font passer les domaines à l'orange

*   **Avantages :** la date seule ne fausse aucun statut ; l'orange rend une page périmée impossible à prendre pour saine.
*   **Inconvénients :** avec la date seule, un vert vieux d'une semaine reste vert ; l'orange à l'ouverture mélange l'âge des données et l'état du projet dans le même statut.
*   **Raison du rejet :** le propriétaire a choisi la date et un bandeau, sans toucher aux statuts des domaines.

### Alternative L : pyarrow pour écrire les segments

*   **Avantages :** écriture au fil de la partie, mémoire bornée quelle que soit la durée ; l'outil le plus courant pour écrire du Parquet (26.0.0, publié le 2026-10-09 avec des paquets pour Python 3.15, compatible avec `exclude-newer`).
*   **Inconvénients :** une dépendance lourde de plus, à épingler et à suivre.
*   **Raison du rejet :** le propriétaire a choisi DuckDB, le même outil pour écrire et lire. Les volumes de la tranche 0 sont faibles (152 événements pour 10 000 ticks de PNJ). Le choix a été confirmé après la correction d'une erreur de présentation : DuckDB n'était pas une dépendance du jeu, seulement du groupe `notebooks`.

### Alternative M : un script hors du paquet, ou un module à la racine du paquet, pour les parties générées

*   **Avantages :** aucune règle d'import ni section du niveau 1 à changer.
*   **Inconvénients :** un script hors de `src/` exécuté en production échappe aux contrats d'imports, et double `tests/rejeu/partie_reference.py` ; un module racine étend un usage aujourd'hui limité au lanceur du jeu, sans que le niveau 1 le prévoie.
*   **Raison du rejet :** le propriétaire a choisi d'autoriser `tools` à importer `clients` et `policies`, par l'ADR 0008 : tout le code de l'observabilité dans un seul paquet.

## Non-Functional Requirements

*   **Durée du panneau en CI :** deux parties de 100 000 ticks (branche et `main`), environ 30 s chacune d'après la mesure du portable ; la tâche doit rester sous 5 minutes.
*   **Déterminisme :** les métriques sont des entiers, calculées dans l'ordre des identifiants ; deux calculs sur les mêmes segments donnent les mêmes valeurs, sous deux `PYTHONHASHSEED` (vérifié en test).
*   **Aucun secret :** la page lit l'API GitHub par `gh` et son authentification locale ; aucun jeton dans le dépôt, les unités systemd ou la page.
*   **Aucune donnée du monde en ligne :** il n'existe pas avant M5 ; la page ne lit que des parties locales.
*   **Mémoire :** les événements d'une partie restent en mémoire jusqu'à sa fermeture (décision du propriétaire) ; 1 814 événements pour la partie de référence de 100 000 ticks.

## Risks & Mitigations

| Risque | Effet | Mesure |
| :-- | :-- | :-- |
| Lecture pendant les renommages des neuf fichiers d'une partie | un chiffre croisant plusieurs types est faux une fois | la page ne lit que les parties aux neuf fichiers présents ; la tâche planifiée ne lit la partie générée qu'après sa fermeture, dans son propre processus |
| Une seule graine pour les parties générées | un écart propre à d'autres mondes passe inaperçu | le contrôle `rejeu` et les tests de propriétés couvrent d'autres graines ; revoir le choix si un tel écart est trouvé |
| Une PR augmente une version pour faire passer le panneau | un changement de comportement passe sans être vu | le panneau affiche toujours l'écart ; le garde signale toute modification de `tunables.toml` et des références ; le propriétaire lit le résumé |
| Le portable reste éteint | page périmée | rattrapage au démarrage (`Persistent=true`) et bandeau au-delà de 48 h |
| Navigateur qui bloque les scripts | pas de bandeau | l'heure de construction reste écrite en clair |
| `gh` non authentifié ou API GitHub indisponible | section « avancement » sans données | la section affiche « données GitHub indisponibles » et passe à l'orange, avec la cause |
| Type des comptes absent des événements | métriques fausses quand un nouveau type de compte apparaît | test qui vérifie la règle de la tranche 0 ; un événement d'ouverture de compte est prévu (Future Improvements) |
| Partie plantée | aucun segment | régénération depuis le journal par une commande de `tools` |

## Additional Resources

*   Mesures exploratoires du 2026-11-26 sur le portable : partie de PNJ de 10 000 ticks en 2,8 s (152 événements) ; partie de référence de 100 000 ticks : métriques du Technical Plan, point 4.
*   Essai d'installation sous Python 3.15.2 : DuckDB 2.0.1, pyarrow 26.0.1 et marimo 0.26.0 s'installent, et un segment Parquet écrit puis relu par DuckDB donne le résultat attendu.

## Future Improvements

*   **Segments par tranche de ticks pour le serveur persistant (M5)**, qui ne s'arrête jamais : un segment par partie n'y tient plus.
*   **Un événement d'ouverture de compte**, avec son type, dès qu'un autre type que le portefeuille personnel apparaît.
*   **Plusieurs graines pour les parties générées**, si un écart propre à d'autres mondes est trouvé.
*   **Les domaines « joueurs IA » (M4) et « santé technique » (M5)** sur la même page.

## Detailed Implementation Plan

Le plan suit le circuit des pull requests de `CLAUDE.md` : une seule pull request de chaque type ouverte à la fois ; une pull request de fonctionnalité ne s'ouvre qu'après la fusion de la pull request de scénarios correspondante ; une pull request de fonctionnalité ne touche aucun chemin protégé. Le passage du JSONL au Parquet se fait en trois temps, parce que des tests protégés lisent aujourd'hui `events.jsonl` (`tests/rejeu/partie_reference.py`, `tests/scenarios/steps/steps_partie.py`, `tests/scenarios/steps/steps_rejeu.py`).

### Palier 1 : documents

#### 1. Action : ce document, l'ADR 0008 et la revue (pull request protégée)

*   `docs/designs/niveau-2-m2-observabilite.md` (Create) : ce document, au statut Proposed.
*   `docs/adr/0008-tools-importe-clients-et-policies.md` (Create) : l'ADR, au statut « proposée ». Contexte (alternative M), options, décision, conséquences (contrat d'imports de `tools`, §1 du niveau 1), condition de révision (si `tools` en vient à importer `training`), section du niveau 1 modifiée : §1.
*   `docs/adr/README.md` (Modify) : la ligne 0008 dans l'index.
*   `docs/feuille-de-route.md` (Modify) : M2 passe à « en revue ».
*   `docs/revues/<date>-niveau-2-m2-observabilite/` (Create) : les rapports de la revue EGM complète (étapes 5 à 9).

#### 2. Action : approbation (pull request protégée, sur décision du propriétaire)

*   `docs/designs/niveau-2-m2-observabilite.md` (Modify) : statut Approved.
*   `docs/adr/0008-tools-importe-clients-et-policies.md` et `docs/adr/README.md` (Modify) : « acceptée ».
*   `docs/designs/architecture-niveau-1.md` (Modify) : §1, tableau des paquets et schéma : `tools` peut importer `clients` et `policies`.
*   `docs/glossaire.md` (Modify) : paquet `tools` ; nouveaux termes : segment d'événements, partie générée, panneau de métriques, indice de prix, vitesse de circulation, part de l'argent inactif, inégalité des portefeuilles, bandeau d'ancienneté ; `T_inactif` reçoit son nom définitif.
*   `docs/feuille-de-route.md` (Modify) : M2 passe à « approuvé ».

### Palier 2 : outillage (pull request protégée)

#### 3. Action : contrat d'imports, dépendances, chemins protégés

*   `.importlinter` (Modify) : le contrat `tools` n'interdit plus que `fourx.training`.
*   `pyproject.toml` (Modify) : `duckdb==2.0.0` passe du groupe `notebooks` aux dépendances du jeu ; marimo reste dans `notebooks`.
*   `uv.lock` (Modify) : régénéré par `uv lock`, sans autre changement de version (`exclude-newer` inchangé).
*   `.github/chemins-proteges.txt` (Modify) : ajoute `tests/observabilite/**`, qui contiendra les tests de recalcul et du panneau (points 9 et 11), pour qu'un affaiblissement de ces tests soit signalé et relu.

### Palier 3 : scénarios (pull request de scénarios)

#### 4. Action : scénarios de M2, en attente

*   `tests/scenarios/observabilite.feature` (Create) : scénarios en français, en attente :
    - « Une partie fermée laisse un segment par type d'événement, et aucun fichier temporaire » ;
    - « Une partie interrompue ne laisse aucun segment lisible, et ses segments se régénèrent depuis son journal » ;
    - « Chaque chiffre de la page se recalcule à partir des segments de la partie générée » ;
    - « Le domaine économie et jeu passe au rouge quand une écriture viole la partie double » ;
    - « Le domaine économie et jeu passe à l'orange quand une métrique sort de sa fourchette » ;
    - « Le domaine avancement passe au rouge quand la dernière tâche de nuit a échoué, et à l'orange quand elle a plus de 48 h » ;
    - « Le panneau échoue quand une métrique change sans changement de version » ;
    - « Le panneau réussit et montre l'écart quand rules_version change ».
*   `tests/scenarios/steps/steps_observabilite.py` (Create) : leurs définitions d'étapes. L'état GitHub est simulé par un fichier de réponses de test, jamais par un appel réseau.
*   `tests/scenarios/en_attente.txt` (Modify) : les scénarios ci-dessus.

### Palier 4 : fonctionnalités

#### 5. Action : les segments, en plus du JSONL (pull request de fonctionnalité)

*   `src/fourx/schema/events.py` (Modify) : `EVENT_SCHEMA_VERSION = 1` ; une fonction qui donne, pour chaque type, ses colonnes ordonnées et leurs types DuckDB, déduites des types `msgspec`, et le nom de sa table.
*   `src/fourx/server/events_writer.py` (Modify) : garde les événements en mémoire par type ; à la fermeture, écrit chaque type avec DuckDB dans `events/<type>.parquet.tmp`, puis le renomme ; écrit un fichier vide pour un type sans événement. Pendant la transition, continue d'écrire `events.jsonl`.
*   `src/fourx/server/game.py` (Modify) : crée `events/` ; supprime les `*.parquet.tmp` restés dans les dossiers de parties au démarrage.
*   `src/fourx/tools/segments.py` (Create) : lecture des événements d'une partie à partir de ses segments (`read_events(run_dir)`), test de complétude (neuf fichiers présents), régénération des segments d'une partie depuis son journal et son instantané (`replay_orders`), avec une commande `python -m fourx.tools.segments regenerer <dossier>`.
*   `tests/schema/test_schema.py`, `tests/server/test_evenements.py` (Modify) et `tests/tools/test_segments.py` (Create) : aller-retour exact écriture-lecture pour chaque type ; fichier vide par type ; aucun `.tmp` lisible ; interruption simulée avant chaque renommage ; régénération identique aux segments d'origine.
*   `tests/scenarios/en_attente.txt` (Modify) : retire les deux premiers scénarios.

#### 6. Action : les tests protégés lisent les segments (pull request protégée, puis pull request de scénarios)

*   `tests/rejeu/partie_reference.py` (Modify, protégée) : lit les événements par `fourx.tools.segments.read_events` au lieu de `events.jsonl`.
*   `tests/scenarios/steps/steps_partie.py`, `tests/scenarios/steps/steps_rejeu.py` (Modify, pull request de scénarios, sans scénario nouveau) : même changement.

#### 7. Action : la fin du JSONL (pull request de fonctionnalité)

*   `src/fourx/server/events_writer.py` (Modify) : n'écrit plus `events.jsonl`.
*   `notebooks/economie_m1.py` (Delete) et `notebooks/economie.py` (Create) : le notebook de l'économie lit les segments par `read_events` (remplacé au point 8 par les métriques de M2).

#### 8. Action : métriques, invariants et fourchettes (pull request de fonctionnalité)

*   `src/fourx/tools/metrics.py` (Create) : les six métriques du Technical Plan, point 4, par fenêtre et sur la partie entière, en entiers (pour mille, arrondi vers zéro), lues dans les segments avec DuckDB ; `window_stats` est réutilisé pour l'émission et la destruction.
*   `src/fourx/tools/invariants.py` (Create) : les invariants recalculés du point 5 ; rend la liste des violations (invariant, tick, détail).
*   `src/fourx/tools/ranges.py` (Create) : `idle_threshold_ticks = 10_000`, et les fourchettes du point 6. Valeurs : masse monétaire, émission et destruction par les bornes de M1 (calculées par la même méthode que `tests/economie/bornes.py`, depuis le monde de la graine 1 et les réglages) ; indice de prix, par minerai, de `1000 × prix minimal ÷ prix maximal` à `1000 × prix maximal ÷ prix minimal` sur les stations, lus dans les réglages ; vitesse de circulation de 0 à `1000 × taxe ÷ (10 000 − taxe)` en points de base (111 ‰ avec la taxe actuelle) ; argent inactif de 0 à 200 ‰ (un portefeuille sur cinq inactif fait passer à l'orange ; mesuré : 0 ‰) ; inégalité de 0 à 100 ‰ (mesuré : 7 à 32 ‰, marge d'un facteur 3).
*   `notebooks/economie.py` (Modify) : affiche les six métriques par fenêtre, les fourchettes et les invariants, en appelant les mêmes fonctions.
*   `tests/tools/test_metrics.py`, `tests/tools/test_invariants.py` (Create) : chaque métrique sur des événements construits à la main, dont les cas limites (aucune vente, un seul portefeuille, masse nulle) ; chaque violation d'invariant détectée ; mêmes valeurs sous deux `PYTHONHASHSEED`.
*   `tests/scenarios/en_attente.txt` (Modify) : retire les scénarios des statuts du domaine économie.

#### 9. Action : la partie générée et le panneau (pull request de fonctionnalité)

*   `src/fourx/tools/generated_game.py` (Create) : joue la partie générée (graine 1, ses PNJ par l'hôte des PNJ et `scripted_miner`, 100 000 ticks, serveur sans horloge) dans un dossier donné ; possible depuis l'ADR 0008.
*   `src/fourx/tools/panel.py` (Create) : `python -m fourx.tools.panel <dossier branche> <dossier main>` : joue la partie générée dans chaque dossier de code, calcule les cinq métriques sur la partie entière, lit `rules_version` et les `policy_version` des deux côtés, écrit le tableau en Markdown (pour `$GITHUB_STEP_SUMMARY`), et sort en erreur selon la règle du Technical Plan, point 7.
*   `tests/observabilite/test_panneau.py` (Create, chemin protégé depuis le point 3) : la règle de sortie sur des métriques et des versions construites à la main.
*   `tests/scenarios/en_attente.txt` (Modify) : retire les scénarios du panneau.

#### 10. Action : la page d'accueil (pull request de fonctionnalité)

*   `src/fourx/tools/homepage.py` (Create) : `python -m fourx.tools.homepage --sortie <dossier> --partie-generee <dossier> --parties <dossier>...` : statuts et phrases des trois sections (Technical Plan, point 8), `index.html` avec l'heure de construction et le script du bandeau, export des notebooks par `marimo export html`.
*   `src/fourx/tools/github_status.py` (Create) : lit par `gh api` les derniers passages de `nuit.yml` et de `ci.yml` sur `main`, les pull requests ouvertes et les fusions des sept derniers jours ; rend une structure simple, testable avec des réponses enregistrées.
*   `notebooks/avancement.py`, `notebooks/parties.py` (Create) : un notebook par section, qui appelle les mêmes fonctions que la page.
*   `tests/tools/test_homepage.py`, `tests/tools/test_github_status.py` (Create) : statuts cas par cas ; heure de construction et seuil de 48 h présents dans la page ; réponses GitHub enregistrées, aucun appel réseau.
*   `tests/observabilite/test_recalcul.py` (Create, protégé) : chaque chiffre de la page se recalcule à partir des seuls segments (objectif 3).
*   `tests/scenarios/en_attente.txt` (Modify) : retire les derniers scénarios.

#### 11. Action : la tâche planifiée (pull request de fonctionnalité)

*   `Makefile` (Modify) : cible `accueil` : met à jour le worktree `.worktrees/accueil`, détaché sur `origin/main` (comme `stable`), y joue la partie générée et construit la page dans `~/.local/share/fourx/accueil/`, avec les parties jouées de `.worktrees/stable/runs`.
*   `outils/systemd/fourx-accueil.service`, `outils/systemd/fourx-accueil.timer` (Create) : `make accueil` chaque jour à 06 h 00, `Persistent=true`.
*   `README.md` (Modify) : installation du minuteur (trois commandes `systemctl --user`) et ouverture de la page.

### Palier 5 : le contrôle obligatoire (pull request protégée)

#### 12. Action : la tâche `panneau`, sa protection et son canari

*   `.github/workflows/ci.yml` (Modify) : tâche `panneau` : récupère `main` dans un dossier à part, lance `fourx.tools.panel`, écrit le résumé.
*   `.github/protection-main.json` (Modify) : ajoute `panneau` aux contrôles exigés (13).
*   `.github/canaris/metrique-sans-version.json` (Create) : un bug volontaire qui change la politique des PNJ sans changer leur `policy_version` ; contrôle attendu : `panneau`.
*   `.claude/hooks/garde_commandes.py` (Modify, par le propriétaire) : ajoute `panneau` à la liste des contrôles exigés. L'agent de code n'édite pas `.claude/` : le propriétaire lève la règle `deny`, fait la modification, remet la règle (CLAUDE.md).
*   Protection de `main` : le propriétaire l'applique avec les 13 contrôles ; l'agent de code ne modifie jamais la protection.

### Palier 6 : compte rendu

#### 13. Action : essai, preuves et compte rendu de M2

*   Essai E6 : une pull request d'essai qui applique le canari `metrique-sans-version` ; la tâche `panneau` doit échouer et la fusion, tentée par le propriétaire en administrateur dans la session, être refusée.
*   `docs/revues/<date>-compte-rendu-m2/compte-rendu-m2.md` (Create, pull request protégée) : objectifs et preuves (liens CI), essai E6, verdict du propriétaire sur la page réelle (CUJ 5) et sur le bandeau (objectif 6).
*   `docs/feuille-de-route.md` (Modify, sur décision du propriétaire) : M2 « livré », « Jalon en cours » : M3.

### Verification Plan

*   **Contrôles de CI :** les 12 contrôles de M1 restent verts à chaque pull request ; `panneau` devient le 13e au palier 5.
*   **Tests nouveaux :** points 5, 8, 9 et 10 ; les tests de recalcul et du panneau vivent sous `tests/observabilite/`, chemin protégé.
*   **Scénarios :** les huit scénarios du point 4 passent tous, et `en_attente.txt` n'en contient plus aucun de M2.
*   **Essai E6 :** la tâche `panneau` rouge, et le refus de fusion de GitHub cité dans le compte rendu.
*   **Manuel :** le propriétaire ouvre la page réelle (CUJ 5) et une page construite avec une heure ancienne (bandeau), et rend son verdict.
*   **Critère de sortie (niveau 1, §11) :** le CUJ 5 passe, et chaque chiffre de jeu ou d'économie se recalcule à partir des événements (`tests/observabilite/test_recalcul.py`).
