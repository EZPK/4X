# M2 : observabilité (document de niveau 2)

*   **Auteur :** Thomas (thom.bruyer)
*   **Statut :** Proposed
*   **Date :** 2026-11-26 ; mis à jour le 2026-11-27 (corrections des étapes 5 et 6 de la revue EGM, et décisions du propriétaire du même jour) et le 2026-11-29 (corrections des deux tours de l'étape 7, acceptées par le propriétaire)
*   **Niveau 1 :** [architecture-niveau-1.md](./architecture-niveau-1.md) (CUJ 5, §3, §4, §6, §7, §9, §9bis, §10, §11 ligne M2, objectif 6, Non-Functional Requirements « Stockage »)
*   **Jalon précédent :** [niveau 2 de M1](./niveau-2-m1-noyau.md), livré le 2026-11-26. Le niveau 1 fait foi en cas d'écart.
*   **ADR liée :** [0008](../adr/0008-tools-importe-clients-et-policies.md), `tools` importe `clients` et `policies` (proposée).

Les titres de section (`##`), le statut et les intitulés du gabarit du plan suivent le gabarit de conception d'EGM, en anglais, comme le document de M1. « Risks & Mitigations », « Additional Resources » et « Future Improvements » sont des sections `##`, au même niveau que le Technical Plan. Le reste est en français (convention de langue du glossaire). Les décisions du propriétaire sont datées : c'est la trace que demande le circuit des documents de niveau 2. Les renvois s'écrivent « Technical Plan, point N » ou « plan détaillé, point N ».

## Overview

M2 donne au propriétaire **un seul endroit où voir si le projet va bien** : la page d'accueil de l'observabilité. Elle affiche, pour chaque domaine disponible à ce jalon, un statut vert, orange ou rouge, une phrase d'explication, et pour chaque chiffre un lien vers le notebook qui le calcule (CUJ 5). Un *notebook* est une page de calcul, écrite ici avec l'outil marimo et exportée en HTML, qui montre comment un chiffre est obtenu.

Deux sortes de parties sont mesurées :
- une **partie générée** est jouée par les seuls PNJ, à graine fixe (graine 1, 100 000 ticks : c'est la partie de référence de M1 ; ce document ne l'appelle que « partie générée »). Elle est lancée par le code lui-même, en CI ou par la construction quotidienne de la page ;
- une **partie jouée** est lancée par le propriétaire avec `make jouer`, qui lance la *version stable* : le dernier `main` de GitHub, dans le worktree `.worktrees/stable` (une seconde copie de travail du dépôt, extraite à part). Ses dossiers sont rangés dans `.worktrees/stable/runs/`.

Deux domaines sont disponibles à M2 (niveau 1, §9) :
- **économie et jeu**, calculé à partir des événements de la partie générée ;
- **avancement du projet**, calculé à partir de l'API GitHub. Il comprend les *contrôles après fusion*, qui tournent sur `main` sans bloquer de fusion : les trois *contrôles de nuit* de `nuit.yml` (`canari`, la suite canari, faite de bugs volontaires que les contrôles doivent attraper ; `mutation-complete`, la mutation complète du noyau, qui vérifie que les tests attrapent des erreurs introduites exprès ; `protection`, la relecture de la protection de `main`), et la CI du dernier commit de `main`.

Pour qu'aucun chiffre ne soit calculé sur un fichier incomplet, M2 change la forme des événements. Ils passent de la version 0, en fichiers JSONL jetables (du texte, un événement par ligne), à la **version 1, en segments Parquet**. Parquet est un format de fichier en colonnes, fait pour l'analyse ; un *segment* est le fichier d'un type d'événement pour une partie. Le serveur les écrit à la fermeture de chaque partie ; DuckDB, un outil qui interroge ces fichiers, les lit (niveau 1, §3).

Enfin, M2 ajoute un **contrôle obligatoire** sur chaque pull request : la tâche `panneau`, qui publie un panneau de cinq grandeurs calculées sur la partie générée et comparées à celles de `main` (niveau 1, §10 et §9bis).

M2 ne change pas les règles du jeu, ni l'écran du client.

## The Problem

- **Aucune vue d'ensemble.** Pour savoir si le projet va bien aujourd'hui, le propriétaire doit croiser lui-même :
  - les courriels d'échec de GitHub Actions, seul signal des contrôles de nuit avant M2 (niveau 1, §9) ;
  - l'état des pull requests et des jalons sur GitHub ;
  - les mesures d'économie, qui n'existent que dans des tests et dans le compte rendu de M1.
- **Les événements ne sont pas faits pour l'analyse.** Les événements v0 sont des fichiers JSONL d'un dossier de partie, écrits ligne à ligne par `EventsWriter`. Rien ne signale à un programme de lecture qu'un fichier est complet, ni qu'une partie s'est arrêtée proprement. Rien ne les rassemble d'une partie à l'autre.
- **Les calculs d'économie sont enfermés dans des tests.** `fourx.tools.economy` calcule l'émission, la destruction et la masse monétaire par fenêtre de 10 000 ticks. Il ne sert que dans les tests (ses propres tests, et les fourchettes de la partie générée, `tests/economie/`) et dans le notebook `notebooks/economie_m1.py`, qu'il faut ouvrir à la main sur un fichier choisi. Hors de la CI, aucun chiffre n'est produit sans intervention ni comparé à une fourchette, et rien ne montre au propriétaire qu'un chiffre affiché vient bien des événements (objectif 6 du niveau 1).
- **Un changement de code peut déplacer l'économie sans que personne ne le voie.** Les contrôles de M1 vérifient la conservation et les fourchettes de la partie générée. Ils ne montrent pas, sur une pull request, de combien un changement fait bouger les chiffres du jeu par rapport à `main`. Le propriétaire, qui ne lit pas le code, n'a pas de chiffre à regarder avant de fusionner.

## Goals

Chaque objectif est vérifiable par un contrôle automatique, ou validé explicitement par le propriétaire quand le document le dit.

1. **Les événements passent en version 1, en segments Parquet.** Le serveur écrit les événements en segments Parquet, avec `event_schema_version` = 1. Les événements v0 ne sont pas convertis : ils sont régénérés par rejeu (niveau 1, §7).

   *Vérification :* des tests d'écriture et de lecture des segments ; un test qui régénère les segments d'une partie à partir de son journal et retrouve les mêmes événements.
2. **DuckDB ne lit jamais un segment incomplet** (niveau 1, §3 : moyen à fixer ici).

   *Vérification :* un test qui interrompt l'écriture à plusieurs moments, puis vérifie que la lecture ne voit que des segments complets ; un test d'un segment illisible, rangé « à régénérer » sans interrompre la page.
3. **Chaque chiffre de jeu ou d'économie de la page d'accueil se recalcule à partir des événements** (objectif 6 du niveau 1, critère de sortie de M2). Les chiffres visés sont les métriques des sections « économie et jeu » et « parties jouées ». La date, la graine et la durée d'une partie sont des métadonnées de la partie ; l'heure de construction et la place occupée sont des métadonnées de la page : elles sont lues hors des événements (Technical Plan, point 8) et ne sont pas visées.

   *Vérification :* un test copie uniquement le dossier `events/` d'une partie dans un dossier neuf, sans instantané ni journal, construit la page à partir de ce dossier, et compare chaque métrique à celle de la page construite à partir du dossier complet. Un second test fait de même sur des événements construits à la main, dont les valeurs attendues sont écrites dans le test.
4. **La page d'accueil répond au CUJ 5.** Pour chaque domaine, elle affiche un statut, une phrase d'explication, et pour chaque chiffre un lien vers le notebook qui le calcule. La règle du niveau 1, §9, s'applique domaine par domaine (Technical Plan, point 8) :
   - « économie et jeu » : rouge si un invariant est violé ou ne peut pas être vérifié, orange si une métrique sort de sa fourchette, vert sinon ;
   - « avancement du projet » : rouge si un contrôle après fusion échoue sur `main`, orange si l'une de ses trois métriques (fraîcheur des contrôles de nuit, appels GitHub en échec, passages sans résultat) sort de sa fourchette, vert sinon.

   *Vérification :* des tests de la règle des statuts, cas par cas ; un test qui vérifie que chaque chiffre de la page figure dans le notebook exporté qui le calcule ; un scénario qui construit la page à partir d'événements et d'un état GitHub de test ; le verdict du propriétaire sur la page réelle, consigné dans le compte rendu de M2.
5. **Les fourchettes des métriques sont fixées et justifiées dans ce document** (niveau 1, §9 : « Les fourchettes sont fixées au niveau 2 de M2 »).

   *Vérification :* chaque métrique mesurable de la page a une fourchette écrite dans le Technical Plan, avec sa source (mesure ou raisonnement).
6. **La page dit de quand datent ses données, et affiche un bandeau orange si elle a plus de 48 h.** Elle est construite sur le portable (niveau 1, §9bis), qui n'est pas toujours allumé. Sans date visible, une page vieille de plusieurs jours aurait l'air à jour.

   *Vérification :* un test de la page : l'heure de construction y est écrite, avec le script du bandeau et son seuil de 48 h ; le propriétaire ouvre une page construite avec une heure ancienne et confirme le bandeau (compte rendu de M2). Le script ne s'exécute pas dans les tests, qui n'ont pas de navigateur.
7. **Le panneau de métriques devient un contrôle obligatoire.** Sur chaque pull request, la tâche `panneau` calcule cinq grandeurs sur la partie générée, les compare à celles de `main`, et publie le panneau. La protection de `main` l'exige (niveau 1, §10).

   *Vérification :* la protection de `main`, relue chaque nuit. Un essai E6 : une pull request d'essai modifie une grandeur sans changer de version ; la tâche doit échouer et la fusion être refusée. C'est le modèle des essais E1 à E5 de M1 ([niveau 2 de M1](./niveau-2-m1-noyau.md), plan détaillé, point 32 bis).
8. **Le stockage a un budget mesuré et une règle de conservation** (niveau 1, Non-Functional Requirements, « Stockage » : « un budget de volume d'événements par jour est mesuré et fixé au niveau 2 de M2, avec une politique de conservation du journal, des instantanés et des segments »).

   *Vérification :* le budget et la règle sont écrits au Technical Plan, point 11, à partir d'une mesure ; un test de la règle de conservation sur des dossiers de test ; la place occupée est affichée sur la page.
9. **Toute version changée est signalée au propriétaire.** Une pull request qui augmente une version que lit la tâche `panneau` reçoit du contrôle de garde l'étiquette « version changée », et la liste des versions changées en tête de sa description.

   *Vérification :* `tests/outillage/test_garde.py` ; le canari `version-sans-signal`, attrapé chaque nuit ; un essai E7, où une pull request d'essai augmente `POLICY_VERSION`.

## Non-Goals

- **Les autres domaines de l'observabilité.** Joueurs IA (MLflow) à M4, santé technique (télémétrie) à M5 (niveau 1, §9).
- **Le disjoncteur et l'arrêt d'urgence** d'un joueur IA : M5 (niveau 1, §9).
- **Grafana, Prometheus, ou toute autre pile d'observabilité.** Grafana n'arrive qu'avec un serveur qui tourne 24 h/24, et seulement pour la santé technique (niveau 1, §9, et alternative J du document de niveau 1, qui écarte une pile complète).
- **Une page d'accueil publiée sur Internet.** Elle est construite et lue sur le portable (niveau 1, §9bis).
- **L'historique public** tiré des événements de classe « public » : il sert le monde en ligne, à partir de M5.
- **Les migrations d'événements entre versions.** Avant M5, un changement incompatible fait monter la version, et les événements sont régénérés par rejeu (niveau 1, §7).
- **L'écran du client.** À la fin de M1, le propriétaire a jugé défavorablement le cadre « Prochaine étape », qui conseille au joueur son action suivante (objectif 18 de M1, [compte rendu de M1](../revues/2026-11-25-compte-rendu-m1/compte-rendu-m1.md), section 7). La suite à donner à ce jugement, et la conception d'un écran fait de cadres interchangeables, ne font pas partie de M2.
- **Les règles du jeu.** M2 ne change ni `step`, ni les réglages, ni `rules_version`.

## Open Questions

Ces questions sont tranchées à l'approbation (plan détaillé, point 2) ; le plan utilise les valeurs proposées.

- **Nom de `T_inactif`.** Le glossaire attend son nom définitif de ce document. Proposé : `idle_threshold_ticks`, valeur 10 000 ticks (Technical Plan, point 4).
- **Heure de la construction quotidienne.** Proposé : 06 h 00, heure locale, avec rattrapage au démarrage.
- **Dossiers hors du dépôt.** Proposés : `~/.local/share/fourx/accueil/` (la page), `~/.local/share/fourx/parties-generees/` (les parties générées), `~/.config/fourx/gh-token` (le jeton en lecture seule).

## Critical User Journeys (CUJs)

Le CUJ 5 reprend celui du niveau 1 ; le CUJ A est propre à ce document.

### CUJ 5 : le propriétaire vérifie la santé du projet (niveau 1, repris)

- **Given :** la construction quotidienne a tourné depuis `main` dans les 48 dernières heures ; au moins une partie jouée a ses neuf segments (un par type d'événement, Technical Plan, points 2 et 3).
- **When :** le propriétaire ouvre `index.html` dans son navigateur.
- **Then :**
  - la section « économie et jeu » affiche un statut vert, orange ou rouge et une phrase qui en donne la cause ;
  - la section « avancement du projet » affiche un statut et sa cause, puis le jalon en cours, les pull requests ouvertes et les fusions des sept derniers jours ;
  - la section « parties jouées » liste les parties, sans statut, y compris celles qui sont en cours ou à régénérer ;
  - chaque métrique est un lien vers le notebook exporté qui la calcule, et ce notebook affiche le même chiffre ;
  - l'heure de construction et la place occupée sont écrites en tête de la page ; aucun bandeau n'apparaît.

### CUJ A : un changement déplace l'économie sans l'annoncer

- **Given :** une pull request modifie le comportement des PNJ sans augmenter leur `policy_version`.
- **When :** la CI tourne sur la pull request.
- **Then :** la tâche `panneau` échoue ; son résumé montre, pour chaque grandeur, la valeur sur `main`, celle de la branche et l'écart ; la fusion est refusée tant que la tâche est rouge. Si l'auteur augmente une version pour faire réussir la tâche, le contrôle de garde pose l'étiquette « version changée » et écrit en tête de la description la liste des versions changées, avec un renvoi au résumé de la tâche `panneau`, qui montre l'écart. Le propriétaire le voit avant de fusionner.

## Technical Plan (Architecture)

```text
  Portable : construction quotidienne, depuis main            CI GitHub (chaque pull request)
  +--------------------------------------------------+        +--------------------------------+
  | partie générée : graine 1, 100 000 ticks, PNJ    |        | partie générée, code branche   |
  |   (tools : server + clients + policies)          |        | partie générée, code main      |
  |        |                                         |        |        |               |       |
  |        v                                         |        |        v               v       |
  | parties-generees/<partie>/events/<type>.parquet  |        |   segments        segments     |
  | parties-generees/<partie>/invariants.jsonl       |        |        \_______  _______/      |
  |        v                                         |        |   5 grandeurs (code branche)   |
  | tools : lecture (DuckDB), métriques, statuts     |        |   égalité exacte, sauf version |
  |        |       .worktrees/stable/runs/ ----------+--+     |   changée -> résumé de tâche   |
  |        v       (parties jouées, sans statut)     |  |     +--------------------------------+
  | page d'accueil statique  <-----------------------+--+     contrôle de garde (depuis main) :
  |   économie et jeu | parties jouées | avancement  |        étiquette « version changée »
  |   chaque métrique -> notebook marimo exporté     |        et liste des versions changées
  |        ^                                         |
  |        | API GitHub (jeton en lecture seule)     |
  +--------------------------------------------------+
```

### 1. Décisions prises pour M2

Chaque décision a été prise ou acceptée par le propriétaire, en session. La colonne « Origine » dit si elle vient d'un choix du propriétaire entre plusieurs options, d'une proposition de l'agent de code, ou du niveau 1 ; la colonne « Alternative » renvoie aux options écartées.

| Question | Décision | Origine | Date | Alternative |
| :-- | :-- | :-- | :-- | :-- |
| Forme des événements dans Parquet | une table par type d'événement | choix du propriétaire | 2026-11-26 | A |
| Complétude des segments | un segment est un seul fichier d'un seul type, écrit sous un nom temporaire puis renommé | choix du propriétaire | 2026-11-26, maintenue le 2026-11-29 | B, C |
| Parties mesurées par la page | les parties générées donnent le statut ; les parties jouées sont affichées à part, sans statut | choix du propriétaire | 2026-11-26 | D |
| Découpage des segments | un segment par type et par partie, écrit à la fin de la partie | choix du propriétaire | 2026-11-26 | E |
| Métriques de l'économie | les six métriques du niveau 1, §9 | choix du propriétaire | 2026-11-26 | F |
| Règle d'échec de la tâche `panneau` | égalité exacte avec `main`, par fenêtre et sur la partie entière, sauf si une version change (point 7) | choix du propriétaire | 2026-11-26 ; par fenêtre le 2026-11-29 | G |
| Grandeurs du panneau | cinq : masse monétaire, émission totale, destruction totale, inégalité, vitesse de circulation ; l'indice de prix et la part de l'argent inactif en sont exclus | choix du propriétaire | 2026-11-26, confirmée le 2026-11-27 | H |
| Parties générées | une seule : graine 1, 100 000 ticks | choix du propriétaire | 2026-11-26 | I |
| Domaine « avancement du projet » | contrôles après fusion ; trois métriques (fraîcheur des contrôles de nuit, appels GitHub en échec, passages sans résultat) ; travail en cours sans statut | choix du propriétaire | 2026-11-26 | J |
| Âge de la page | date affichée, et bandeau orange au-delà de 48 h, calculé à l'ouverture | choix du propriétaire | 2026-11-26 | K |
| Écriture des segments | DuckDB, qui devient une dépendance du jeu | choix du propriétaire | 2026-11-26 | L |
| Code des parties générées | `tools` peut importer `clients` et `policies` : ADR 0008, proposée | choix du propriétaire | 2026-11-26, maintenue le 2026-11-27 | M |
| Panier de l'indice de prix | fixe : une unité de chaque minerai du jeu ; « non mesurable » tant qu'au moins un minerai n'a jamais été vendu | choix du propriétaire | 2026-11-27 | N |
| Fichier des fourchettes | non protégé : modifié dans une pull request de fonctionnalité ordinaire | choix du propriétaire | 2026-11-27 | O |
| Vérification des invariants | une fonction de `tools`, appelée à chaque tick de la partie générée | proposition de l'agent de code, acceptée | 2026-11-29 | P |
| Versions changées | signalées par le contrôle de garde (étiquette et liste en tête de la pull request) ; l'écart reste dans le résumé de la tâche `panneau` ; un numéro `PANEL_REVISION` pour les changements voulus sans version | choix du propriétaire | 2026-11-29 | Q |
| Conservation | les 7 dernières parties générées, entières ; jamais de suppression d'une partie jouée | choix du propriétaire | 2026-11-29 | R |
| Accès à GitHub de la construction | un jeton dont les droits sont limités à la lecture de ce seul dépôt, rangé hors du dépôt ; service isolé de la configuration de `gh` et des clés SSH | choix du propriétaire | 2026-11-29 | S |
| Construction quotidienne | un minuteur systemd de l'utilisateur, avec rattrapage | proposition de l'agent de code, acceptée | 2026-11-29 | T |
| Forme de la page | page statique et notebooks marimo exportés | niveau 1, §9 | — | — |

### 2. Les événements v1

- `EVENT_SCHEMA_VERSION` passe à 1. Les types d'événements, leurs champs et leurs classes de visibilité ne changent pas : seule la forme de stockage change, ce qui suffit à monter la version (niveau 1, §7 : « changement incompatible = montée de version »).
- **Une table par type.** Chacun des neuf types (`character_created`, `order_refused`, `departed`, `arrived`, `mining_started`, `mining_ended`, `sale`, `deposit_regenerated`, `ledger_entry_recorded`) a sa table. Ses colonnes sont, dans cet ordre :
  - les champs de l'*enveloppe*, communs à tous les événements (niveau 1, §6) : `tick`, `seq`, `event_schema_version`, `rules_version`, `actor_id`, `actor_kind`, `policy_id`, `policy_version`, `causation_id_actor_id`, `causation_id_tick`, `causation_id_number`, `visibility` ;
  - les champs de la *charge utile*, propres au type, à plat.
- **Dépliage des champs composés.** Un champ composé est remplacé par ses champs, préfixés par son nom :
  - un identifiant d'ordre (`OrderId` : `actor_id`, `tick`, `number`) donne trois colonnes, `<champ>_actor_id`, `<champ>_tick`, `<champ>_number` ; un identifiant d'ordre absent laisse les trois colonnes vides (valeur nulle). C'est le cas de `causation_id` dans l'enveloppe, et de `order_id` dans `order_refused` ;
  - l'écriture du registre (`entry`, dans `ledger_entry_recorded`) donne `entry_debit_account_id`, `entry_credit_account_id`, `entry_amount`, `entry_reason`, `entry_cause_actor_id`, `entry_cause_tick`, `entry_cause_number`.
- **Types des colonnes :** tous les entiers en entiers signés de 64 bits (niveau 1, §2) ; les énumérations en texte, par leur valeur ; un champ facultatif absent est laissé vide.
- Les types `msgspec` restent la référence. Une fonction de `schema` donne, pour chaque type, la liste ordonnée de ses colonnes et de leurs types, déduite des types `msgspec` par la règle de dépliage ci-dessus. L'écriture et la lecture s'en servent toutes les deux, et un test vérifie qu'un événement écrit puis relu est identique à l'original.

### 3. Les segments et leur complétude

- **Un segment** est un fichier Parquet qui contient tous les événements d'un type pour une partie : `<dossier de partie>/events/<type>.parquet`. Une partie fermée normalement a donc neuf segments.
- **Écriture :** pendant la partie, le serveur garde les événements en mémoire, rangés par type. À la fermeture de la partie (`Game.close`), pour chaque type, il :
  1. écrit le fichier avec DuckDB sous un nom temporaire (`<type>.parquet.tmp`) ; DuckDB écrit le Parquet seul, sans pyarrow (essai du 2026-11-29 avec la version du lockfile, Additional Resources) ;
  2. force l'écriture du fichier sur le disque (`fsync`) ;
  3. le renomme en `<type>.parquet` (`os.replace`) : sur un même disque sous Linux, ce renommage est *atomique*, c'est-à-dire que le fichier apparaît d'un coup, entier ou pas du tout ;
  4. force l'écriture du dossier `events/` sur le disque, pour qu'une coupure de courant ne laisse pas un segment visible mais incomplet.

  Un type sans événement donne un fichier vide, avec ses colonnes.
- **Verrou de partie :** le serveur tient un verrou exclusif sur `<partie>/run.lock` (verrou de fichier du système) pendant toute la partie. Ce verrou distingue une partie en cours d'une partie plantée, qui n'ont ni l'une ni l'autre de segments.
- **Lecture :** une seule fonction de `tools` lit les segments, et seulement les fichiers `*.parquet`, jamais les `.tmp`. Elle saute une partie verrouillée (« en cours »). Si un fichier est illisible, elle range la partie « segments illisibles : à régénérer » sans interrompre la construction de la page.
- **Le niveau 1 et le segment.** Le niveau 1, §3, exige que « DuckDB ne lit jamais un segment d'événements incomplet » et renvoie le moyen au niveau 2 de M2, sans définir le segment. Ce document le définit comme un seul fichier : le renommage atomique respecte l'exigence à la lettre, sans ADR.
- **Limite acceptée** (décision du propriétaire) : les neuf fichiers d'une partie sont renommés l'un après l'autre. Un programme qui lirait la partie entre deux renommages verrait certains types seulement. La fonction de lecture ne lit une partie que si ses neuf fichiers sont présents (`complete(run_dir)`), et la page, la tâche `panneau` et les notebooks passent tous par elle (point 8). Un notebook qui explore avec DuckDB reçoit une connexion ouverte par cette fonction, sur les seuls segments d'une partie complète.
- **Plantage :** une partie qui s'arrête sans fermeture ne laisse aucun segment visible. Ses segments se régénèrent en rejouant son journal (niveau 1, §3 : « les événements non publiés sont régénérés »), par une commande de `tools`. La commande saute un dossier verrouillé, supprime d'abord les `.tmp` de ce seul dossier, et refuse un journal dont la `rules_version` diffère de celle du code (niveau 1, §3 : rejouer « avec le code de la même `rules_version` »). Le serveur ne touche à aucun autre dossier : deux parties dans le même dossier ne se gênent pas.
- **Parties de M1 :** leurs fichiers `events.jsonl` (v0) ne sont pas convertis. La même commande régénère leurs segments v1 à partir de leur journal, si leur `rules_version` est celle du code (niveau 1, §7).

### 4. Les métriques de l'économie

Les six métriques du niveau 1, §9.

- **Un seul chemin de calcul.** DuckDB ne sert qu'à lire les segments, dans la fonction de lecture de `tools` (`read_events`), qui rend des objets `Event` triés par (`tick`, `seq`). Toutes les métriques sont des fonctions Python sur ces objets. `window_stats` (M1) est étendue, pas doublée.
- **Des entiers.** Les rapports sont exprimés en pour mille, par une seule division entière (`//`) finale sur des entiers positifs ou nuls : la comparaison exacte de la tâche `panneau` ne dépend d'aucun arrondi de nombre flottant.
- **Non mesurable.** Une métrique dont le dénominateur est nul (aucune masse, aucun portefeuille) est « non mesurable », comme l'indice de prix tant qu'un minerai n'a jamais été vendu : elle est affichée ainsi, sans fourchette ni statut.
- **Le registre.** Le compte *débité* est celui que l'argent quitte, et le compte *crédité* celui qu'il rejoint (`LedgerEntry`, `schema/ledger.py`).
- **Les portefeuilles comptés** sont les portefeuilles personnels qui ont au moins une écriture : les événements n'annoncent pas l'ouverture d'un compte. Dans la tranche 0, les comptes d'émission et de destruction ont des identifiants fixes (`ISSUANCE_ACCOUNT_ID`, `DESTRUCTION_ACCOUNT_ID`), et tous les autres sont des portefeuilles personnels ; un test vérifie cette règle. Quand un autre type de compte apparaîtra, un événement devra annoncer l'ouverture de chaque compte avec son type (Future Improvements).
- **Les prix.** Dans la tranche 0, chaque station rachète chacun des deux minerais (`ore_a`, `ore_b`) à un prix fixe, écrit dans les réglages (`station_ore_prices`, [niveau 2 de M1](./niveau-2-m1-noyau.md), Technical Plan, point 2) : `ore_a` de 8 à 12, `ore_b` de 12 à 18 selon la station. La liste des minerais du panier de l'indice vient de ces réglages, et non de la partie.
- Les métriques sont calculées par fenêtre de 10 000 ticks (les fenêtres de M1) et sur la partie entière.

| Métrique | Par fenêtre | Sur la partie entière |
| :-- | :-- | :-- |
| masse monétaire (en unités de monnaie du jeu) | émission cumulée moins destruction cumulée en fin de fenêtre (définition de `window_stats`) ; par l'invariant 2 (point 5), elle est égale à la somme des comptes de portefeuille, de corporation et de séquestre | valeur en fin de partie |
| émission et destruction par motif | somme des écritures dont le compte débité est le compte d'émission, et de celles dont le compte crédité est le compte de destruction, par motif (`window_stats`) | totaux de la partie, par motif et tous motifs confondus |
| indice de prix | panier fixe : une unité de chaque minerai des réglages. Pour chaque minerai, on retient les paiements bruts (avant taxe) et les quantités vendues de la dernière fenêtre où il s'est vendu. Indice : `1000 × Σₘ (paiementsₘ × quantité_baseₘ)` divisé, en une seule division entière finale, par `Σₘ (paiement_baseₘ × quantitéₘ)`, où la base est la première fenêtre où tous les minerais avaient une vente (la formule revient à rapporter la somme des prix moyens à celle de la base, sans arrondir chaque prix). Non mesurable tant qu'au moins un minerai n'a jamais été vendu | valeur de la dernière fenêtre |
| vitesse de circulation | argent sorti des portefeuilles pendant la fenêtre (écritures dont le compte débité est un portefeuille), rapporté à la masse monétaire de fin de fenêtre, en pour mille | argent sorti des portefeuilles sur toute la partie, rapporté à la masse de fin de partie |
| part de l'argent inactif | somme des soldes des portefeuilles sans aucune écriture depuis plus de `T_inactif` ticks, rapportée à la masse monétaire, en pour mille | valeur en fin de partie |
| inégalité des portefeuilles | coefficient de Gini des soldes en fin de fenêtre, en pour mille (0 ‰ si tous les soldes sont égaux ; il approche 1 000 ‰ quand un seul portefeuille détient presque tout) : `Σᵢ Σⱼ |xᵢ − xⱼ| × 1000 // (2 × n × Σx)` sur les `n` portefeuilles comptés | valeur en fin de partie |

- **Indice non mesurable dans la tranche 0.** Sur la partie générée, seul l'`ore_b` se vend : l'indice y est toujours « non mesurable ». Il deviendra mesurable quand tous les minerais se vendront.
- **`T_inactif`** reçoit ici un nom proposé, définitif à l'approbation (Open Questions) : `idle_threshold_ticks`, avec la valeur de 10 000 ticks, la taille d'une fenêtre. De l'argent qui n'a pas bougé pendant toute une fenêtre est inactif. C'est un réglage d'analyse, pas une règle du jeu : il vit avec les fourchettes (point 6), hors de `tunables.toml`, et ne change pas `rules_version`.
- Une seule fonction par métrique. La page, les notebooks, la tâche `panneau` et le test de recalcul (objectif 3) l'appellent tous.
- **Mesures sur la partie générée** (graine 1, 100 000 ticks, 2026-11-26, par un script exploratoire hors dépôt) : 1 814 événements, dont 318 écritures et 159 ventes, toutes d'`ore_b`, à un prix moyen de 12 à 15 par unité selon les fenêtres ; masse monétaire de 415 800 (première fenêtre) à 3 824 217 (dernière fenêtre) ; vitesse de circulation de 111 ‰ (première fenêtre) à 7 ‰ (dernière fenêtre), parce que l'argent s'accumule et que seule la taxe sort des portefeuilles ; argent inactif 0 ‰ sur chaque fenêtre ; inégalité de 7 ‰ à 32 ‰ sur 5 portefeuilles. Ces mesures sont provisoires : elles sont refaites par `python -m fourx.tools.metrics <dossier>` au plan détaillé, point 9, écrites au compte rendu de M2, et les fourchettes mesurées sont revues si elles diffèrent.

### 5. Les invariants de la partie générée

Les trois invariants du niveau 1, §4 :
1. la somme de tous les comptes vaut zéro (partie double) ;
2. la masse monétaire d'un tick est égale à celle du tick précédent, plus l'émission du tick, moins la destruction du tick ;
3. les biens se conservent : aucune quantité n'est négative, et le minerai extrait est égal au minerai stocké, plus le minerai transporté (en soute), plus le minerai vendu (termes du niveau 1, §4).

- **Aujourd'hui,** `step` ne vérifie aucun invariant. Ils sont vérifiés dans les tests, par deux copies de la même logique : `verifier_invariants` dans `tests/scenarios/steps/steps_noyau.py`, et `tests/proprietes/test_proprietes.py`.
- **À M2,** une seule fonction de `tools`, `check_invariants(before, after, events)`, vérifie les trois invariants sur les états avant et après un tick, et sur les événements de ce tick, soute comprise. Les deux copies de test l'appellent. La partie générée l'appelle à chaque tick et écrit les violations trouvées (invariant, tick, détail) dans `invariants.jsonl`, dans le dossier de la partie ; le fichier est vide s'il n'y en a pas, et il n'est écrit qu'à la fin de la partie.
- **Pourquoi :** la partie générée de chaque jour tourne avec le code de `main` du jour. Une violation que les tests n'auraient pas provoquée apparaît sur la page le lendemain.
- **Invariant non vérifiable :** si `invariants.jsonl` manque, ou si la partie générée n'a pas ses neuf segments, les invariants n'ont pas pu être vérifiés ; la page les compte comme violés (rouge). C'est l'interprétation retenue de la règle du niveau 1, §9.
- **Pas de vérification à partir des seuls événements.** Le registre refuse déjà un montant nul ou négatif, et une écriture dont le compte débité est aussi le compte crédité (`post`, `core/ledger.py`) ; et la somme des soldes reconstitués à partir des écritures vaut zéro par construction. Vérifiées à partir des événements, ces règles ne pourraient jamais échouer.

### 6. Les fourchettes

Chaque métrique mesurable de l'économie a une *fourchette de métrique* par fenêtre ; les trois métriques de l'avancement ont la leur, sans fenêtre (point 8). Toutes vivent dans `src/fourx/tools/ranges.py` (et non dans `tunables.toml`), **bornes incluses**. Ce sens du mot diffère des fourchettes de génération du monde de l'ADR 0004, qui sont des réglages. Les fourchettes de l'économie sont dérivées de la partie générée (graine 1, ses PNJ, les réglages), selon la méthode des bornes de M1 : par raisonnement quand c'est possible, sinon par mesure avec une marge écrite.

- **Masse monétaire et émission :** les bornes de M1 ([niveau 2 de M1](./niveau-2-m1-noyau.md), plan détaillé, point 27), reprises sans changement. Un test, créé au plan détaillé, point 10, et protégé au point 12, vérifie qu'elles restent égales à celles de `tests/economie/bornes.py`.
- **Destruction :** M1 n'a pas de fourchette mais une règle, que M2 reprend sous le nom de *contrôle de la destruction* : la destruction d'une fenêtre est égale à la somme des taxes des ventes de la fenêtre. Ce contrôle en échec fait passer à l'orange, comme une métrique hors fourchette.
- **Indice de prix :** de `1000 × Σ prix minimaux ÷ Σ prix maximaux` à `1000 × Σ prix maximaux ÷ Σ prix minimaux`, les sommes portant sur les minerais du panier, avec les prix extrêmes des stations. Réglages actuels : somme des prix minimaux 8 + 12 = 20 ; somme des prix maximaux 12 + 18 = 30 ; bornes 1000 × 20 ÷ 30 = 666 ‰ et 1000 × 30 ÷ 20 = 1 500 ‰. Avec des prix fixes, l'indice ne peut en sortir que si les réglages changent. Sans objet tant qu'il est non mesurable.
- **Vitesse de circulation :** de 0 au plus grand rapport `1000 × t ÷ (q × p − t)`, pris sur les prix `p` des stations et sur les quantités `q` de 1 à la capacité de la soute (`cargo_capacity`), avec `t = ⌈q × p × tax_rate_bp ÷ 10 000⌉`. La taxe est exprimée en points de base (1 000 points = 10 %) et arrondie vers le haut par `step` (`mul_div_ceil`). Raison : la taxe est le seul flux qui sort des portefeuilles dans la tranche 0, et la masse de fin de fenêtre contient au moins les paiements nets de taxe de la fenêtre ; la vitesse est donc au plus le plus grand rapport taxe ÷ paiement net d'une seule vente. Réglages actuels (`tax_rate_bp` = 1000) : 200 ‰, atteint pour une vente d'une unité à 12 (taxe 2, net 10). `ranges.py` calcule cette borne à partir des réglages.
- **Part de l'argent inactif :** de 0 à 100 ‰. Mesurée : 0 ‰. Elle détecte un PNJ qui s'arrête après avoir vendu, tant que la part de son solde dans la masse reste au-dessus de 100 ‰ ; comme la masse croît, cette part baisse avec le temps. Elle ne détecte pas un PNJ qui n'a jamais vendu, dont le portefeuille n'a aucune écriture (Risks & Mitigations).
- **Inégalité :** de 0 à 100 ‰. Mesurée : de 7 à 32 ‰ ; marge d'un facteur 3 environ.

`ranges.py` n'est pas un chemin protégé (décision du propriétaire, 2026-11-27) : une fourchette se modifie dans une pull request de fonctionnalité ordinaire. Pour que le propriétaire, qui ne lit pas le code, le voie, l'agent de code met en tête du résumé de toute pull request qui modifie `ranges.py` la liste des fourchettes changées, avec l'ancienne et la nouvelle valeur.

### 7. Le panneau de métriques en CI

- **Les cinq grandeurs.** Une *grandeur du panneau* est une métrique comparée entre la branche et `main` : masse monétaire, émission totale, destruction totale, inégalité et vitesse de circulation, chacune par fenêtre et sur la partie entière. Deux métriques de la page en sont exclues : l'indice de prix, non mesurable dans la tranche 0, et la part de l'argent inactif, nulle sur la partie générée. Toutes deux restent sur la page (décision du propriétaire, confirmée le 2026-11-27).
- **La tâche `panneau`** de `ci.yml` ne tourne que sur les pull requests, pas sur les pushes vers `main`, avec une durée maximale de 10 minutes :
  1. elle joue la partie générée (graine 1, 100 000 ticks) avec le code de la branche (`python -m fourx.tools.panel jouer <dossier>`) ;
  2. elle récupère `main` dans un dossier à part et y joue la même partie avec le code de `main`, par la même commande ;
  3. avec le code de la branche, elle lit les segments des deux parties et calcule les cinq grandeurs ;
  4. elle écrit le *panneau* dans le résumé de la tâche : un tableau de la partie entière (grandeur, `main`, branche, écart), puis les seules fenêtres en écart ;
  5. elle échoue si une grandeur diffère, sur une fenêtre ou sur la partie entière, et qu'aucune version n'a changé entre `main` et la branche. Si une version a changé, elle affiche l'écart et réussit.
  6. Si `EVENT_SCHEMA_VERSION` diffère entre les deux arbres et que le code de la branche ne sait pas lire les segments de `main`, elle écrit que la comparaison est impossible et réussit. Toute autre erreur de lecture la fait échouer.
- **Les versions.** La tâche lit quatre constantes dans le texte du code des deux arbres, sans l'exécuter : `RULES_REVISION` (`core/version.py`, qui entre dans `rules_version`), `POLICY_VERSION` (`policies/scripted_miner.py`), `EVENT_SCHEMA_VERSION` (`schema/events.py`) et `PANEL_REVISION` (`tools/generated_game.py`).
- **Un changement voulu sans version.** Un changement de l'hôte des PNJ, du serveur (ordre de soumission des ordres) ou de l'assemblage de la partie générée peut déplacer les grandeurs sans relever d'aucune de ces versions. L'auteur augmente alors `PANEL_REVISION` de un.
- **Toute version changée est signalée** (objectif 9). Le contrôle de garde est lancé depuis le code de `main`, sans exécuter la branche, comme à M0. Il lit ces quatre constantes dans la branche et dans `main`. Si l'une a changé, il pose l'étiquette « version changée » et écrit en tête de la description la liste des versions changées, avec un renvoi au résumé de la tâche `panneau`, qui montre l'écart. Il n'écrit pas l'écart lui-même : celui-ci est produit par une autre tâche, qui finit après le garde, et le recopier ferait entrer dans la description une donnée venue de la branche. Un canari vérifie le signal (plan détaillé, point 12). Augmenter une version ne fait donc jamais passer un changement en silence.
- Comme les grandeurs des deux côtés sont calculées par le même code, une correction de la définition d'une métrique ne crée pas d'écart.
- La tâche écrit dans son résumé, pas dans un commentaire : aucune permission d'écriture n'est nécessaire.
- **Devenir obligatoire.** La liste des contrôles exigés compte aujourd'hui 12 contrôles, dont `rejeu` (le rejeu de la partie générée) et `tests-outillage` (les tests de l'outillage). Elle est tenue à trois endroits :
  - `.github/protection-main.json`, le fichier de référence ;
  - la tâche `protection` de `nuit.yml`, qui compare chaque nuit la protection réelle à ce fichier ;
  - la copie `REFERENCE_PROTECTION` du hook Claude Code (`.claude/hooks/garde_commandes.py`), que le hook compare à ce même fichier.

  Passer à 13 contrôles demande de modifier `.github/protection-main.json` et `.claude/hooks/garde_commandes.py` dans la même pull request protégée ; `nuit.yml` ne change pas. Le propriétaire modifie lui-même la copie du hook, car il est seul à éditer `.claude/`. La durée de la tâche est mesurée en CI dans cette même pull request : si elle dépasse 5 minutes, la protection n'est pas appliquée et le choix des parties générées est revu. Sinon, le propriétaire applique la protection ; l'agent de code ne la modifie jamais (CLAUDE.md).

### 8. La page d'accueil

- **Production :** une commande de `tools` construit un dossier statique : `index.html`, et un notebook marimo exporté en HTML par section (trois : économie et jeu, parties jouées, avancement). Chaque notebook reçoit ses entrées en paramètres : les dossiers de parties, ou, pour l'avancement, le fichier des données GitHub déjà lues pour la page. L'export contient les sorties calculées (Additional Resources). Chaque métrique de la page est un lien vers le notebook qui la calcule, avec la même fonction (point 4).
- **Métadonnées,** lues hors des événements et donc hors de l'objectif 3 et de la règle « chaque métrique a son notebook » : pour une partie, la date (nom horodaté du dossier), la graine (instantané) et la durée en ticks (dernier tick du journal) ; pour la page, l'heure de construction et la place occupée.
- **Section « économie et jeu » (avec statut) :** la dernière partie générée.
  - rouge si `invariants.jsonl` contient une violation, ou si les invariants n'ont pas pu être vérifiés (point 5), ou si la construction a échoué en jouant la partie générée (point 9). La cause est écrite : invariant et tick, « partie générée incomplète » ou « construction en échec » ;
  - orange si une métrique mesurable sort de sa fourchette sur une fenêtre, ou si le contrôle de la destruction échoue ;
  - vert sinon. Les contrôles de nuit ne comptent pas ici : le niveau 1, §9, les rattache à l'avancement du projet.
- **Section « parties jouées » (sans statut) :** pour chaque partie de `.worktrees/stable/runs/`, ses métadonnées et les six métriques sur la partie entière. Une partie sans ses neuf segments est listée « en cours » (verrou pris), « segments absents : à régénérer », « segments illisibles : à régénérer » ou « régénération impossible : `rules_version` différente ».
- **Section « avancement du projet » :**
  - rouge si un contrôle après fusion a échoué sur `main` : le dernier passage terminé (une exécution de la tâche sur GitHub Actions) de l'un des trois contrôles de nuit, ou de la CI du dernier commit de `main`, a le résultat `failure` ;
  - orange si l'une de ses trois métriques sort de sa fourchette : *fraîcheur des contrôles de nuit* (âge du dernier passage terminé de `nuit.yml`, de 0 à 48 h) ; *appels GitHub en échec* (aucun toléré) ; *passages sans résultat* (dernier passage annulé ou ignoré : aucun toléré) ; ou si la mise à jour du worktree de construction a échoué (point 9) ;
  - vert sinon ; un passage en cours fait lire le passage terminé précédent ; seuls les passages de la branche `main` sont lus ;
  - sans statut : le jalon en cours (lu dans `docs/feuille-de-route.md`), les pull requests ouvertes (âge, état des contrôles), et les fusions des sept derniers jours ;
  - les données viennent de l'API GitHub, avec le jeton du point 9. Tout texte venu de GitHub (titres de pull request, écrits par n'importe qui sur un dépôt public) est échappé avant d'entrer dans `index.html` comme dans le notebook exporté.
- **Âge de la page :** l'heure de construction est écrite en tête de la page. Un script dans la page la compare à l'heure d'ouverture et affiche, au-delà de 48 h, un bandeau orange « Données de plus de 48 h ». Les statuts des domaines ne changent pas.
- **Place occupée :** écrite en tête de la page, sans statut, pour les parties générées et pour les parties jouées (point 11). Au-delà du seuil de révision, la page écrit « budget dépassé » à côté.

### 9. La construction quotidienne

- **Minuteur.** Un minuteur systemd de l'utilisateur (un service de Linux qui lance une commande à heure fixe) lance la construction une fois par jour, avec rattrapage au démarrage si le portable était éteint à l'heure prévue (`Persistent=true`). Les deux fichiers d'unité (le service et le minuteur) vivent dans le dépôt ; le propriétaire les installe une fois, par copie depuis `main` (`make installer-accueil`), et non par un lien qui suivrait la branche extraite.
- **Code exécuté.** Le service a la racine du dépôt pour dossier de travail. Il lance, dans cet ordre, des commandes écrites dans l'unité elle-même :
  1. `git fetch origin main` ;
  2. la mise à jour du worktree `.worktrees/accueil` : `git -C .worktrees/accueil checkout --force --detach origin/main`, puis `git -C .worktrees/accueil clean -fdx -e .venv` (création par `git worktree add --detach` s'il n'existe pas) ;
  3. un refus de continuer si `git -C .worktrees/accueil status --porcelain` n'est pas vide ;
  4. `make -C .worktrees/accueil accueil`.

  Le code exécuté est donc exactement celui de `main` : ni le `Makefile` de la branche extraite dans la copie de travail, ni une modification locale du worktree.
- **Étapes de `make accueil` :** installer les dépendances avec le groupe `notebooks` (marimo) ; jouer la partie générée dans `~/.local/share/fourx/parties-generees/` ; régénérer les parties jouées incomplètes et non verrouillées dont la `rules_version` est celle du code ; appliquer la règle de conservation (point 11) ; lire GitHub et écrire le fichier des données ; construire la page dans `~/.local/share/fourx/accueil/`.
- **Échec d'une étape.** Chaque étape écrit son résultat dans un fichier d'état (`construction.json`). La construction de la page s'exécute toujours, même après l'échec d'une étape précédente, et la page affiche l'échec (point 8). Si la mise à jour du worktree échoue (réseau absent, par exemple), le service lance quand même la construction de la page avec le code déjà présent, qui signale l'échec.
- **Accès à GitHub.** La construction lit l'API GitHub avec un jeton dont les droits sont limités à la lecture de ce seul dépôt (contenu, actions, pull requests, métadonnées), que le propriétaire crée une fois et range hors du dépôt (`~/.config/fourx/gh-token`). Aucun repli : le jeton est passé par `GH_TOKEN`, et `GH_CONFIG_DIR` pointe vers un dossier vide ; si le jeton manque, la section « avancement » reste sans données et passe à l'orange.
- **Isolement.** Le service tourne sous le compte du propriétaire. Pour que le code de `main`, qui tourne chaque jour sans surveillance, ne puisse pas lire l'authentification habituelle de `gh` (qui a tous les droits) ni les clés SSH, l'unité est isolée par systemd : `ProtectHome=read-only`, `ReadWritePaths=` limité au worktree, au dossier `~/.local/share/fourx/` et au cache de `uv`, et `InaccessiblePaths=%h/.config/gh %h/.ssh`. Risque résiduel : le code peut lire le reste du dossier personnel en lecture seule.
- La construction ne pousse rien et ne modifie aucun réglage du dépôt.

### 10. Ce qui change dans les paquets

- `schema` : version 1, et la description des colonnes de chaque type (point 2).
- `server` : l'écriture des segments remplace l'écriture JSONL ; le verrou de partie.
- `tools` : lecture et régénération des segments, métriques, fonction des invariants, fourchettes, partie générée et `PANEL_REVISION`, panneau, page, construction. Il peut importer `clients` et `policies` (ADR 0008, proposée) : le contrat d'imports de `tools` et le §1 du niveau 1 changent quand l'ADR est acceptée. `creer_pnj` passe de `fourx/__main__.py` à `tools`, et le lanceur l'importe de là : `tools` n'importe pas le lanceur, qui dépend de l'écran.
- `core`, `policies`, `clients` : aucun changement. `rules_version` ne change pas.
- Dépendances : DuckDB passe du groupe `notebooks` aux dépendances du jeu ; marimo reste dans le groupe `notebooks`.

### 11. Le stockage et la conservation

- **Mesures** (2026-11-29, portable) : le dossier d'une partie générée pèse 34 897 801 octets, soit environ 35 Mo, dont 34 340 864 pour le journal des ordres (`orders.sqlite`, une ligne par tick) et 556 039 pour les événements v0. La taille des segments v1 est mesurée au plan détaillé, point 7, et écrite au compte rendu de M2 ; le budget du dossier englobe celui des événements. Une partie jouée d'une heure (environ 1 200 ticks à 3 s par tick) en ferait environ 0,4 Mo (estimation, extrapolée de la mesure).
- **Budget :** une partie générée par jour, soit 35 Mo par jour avant conservation ; les parties jouées s'ajoutent selon le temps de jeu.
- **Conservation** (décision du propriétaire, 2026-11-29) : la construction garde les 7 dernières parties générées, entières (journal, instantané, segments, `invariants.jsonl`), soit environ 245 Mo, et supprime les plus anciennes. Elle ne supprime jamais une partie jouée. En CI, les dossiers disparaissent avec la machine.
- **Révision :** si une partie générée dépasse de plus de 50 % la mesure (plus de 52 Mo), la page écrit « budget dépassé » (point 8), et le propriétaire décide, avec l'agent de code, de revoir le budget ou la règle.

### 12. Les identifiants fixés par M2

| Terme | Identifiant | Module ou fichier | Forme |
| :-- | :-- | :-- | :-- |
| lecture des événements d'une partie | `read_events` | `tools/segments.py` | `read_events(run_dir) -> tuple[Event, ...]`, triés par (`tick`, `seq`) |
| partie complète | `complete` | `tools/segments.py` | `complete(run_dir) -> bool` |
| connexion d'exploration | `connect` | `tools/segments.py` | `connect(run_dir)` : connexion DuckDB sur les segments d'une partie complète |
| régénération des segments | commande `regenerer` | `tools/segments.py` | `python -m fourx.tools.segments regenerer <dossier>` |
| métriques d'une partie | commande | `tools/metrics.py` | `python -m fourx.tools.metrics <dossier>` |
| vérification des invariants | `check_invariants` | `tools/invariants.py` | `check_invariants(before, after, events) -> tuple[Violation, ...]` |
| seuil d'inactivité (`T_inactif`) | `idle_threshold_ticks` | `tools/ranges.py` | entier, 10 000 (proposé) |
| fourchettes de métrique | — | `tools/ranges.py` | bornes incluses |
| partie générée | `play` | `tools/generated_game.py` | `play(runs_dir, tunables, seed=1, ticks=100_000)` |
| révision du panneau | `PANEL_REVISION` | `tools/generated_game.py` | entier, 1 au départ |
| création des PNJ | `creer_pnj` | `tools/generated_game.py` | déplacée depuis `fourx/__main__.py` |
| panneau | commandes `jouer`, `comparer` | `tools/panel.py` | `python -m fourx.tools.panel jouer <dossier>` ; `comparer <dossier main> <dossier branche> <arbre main> <arbre branche>` |
| page d'accueil | commande | `tools/homepage.py` | `python -m fourx.tools.homepage --sortie … --partie-generee … --parties … --github …` |
| données GitHub | commande | `tools/github_status.py` | écrit le fichier des données lu par la page et le notebook |
| conservation | commande | `tools/retention.py` | règle du point 11 |
| tâche obligatoire | `panneau` | `.github/workflows/ci.yml` | 13e contrôle exigé |
| étiquette | « version changée » | `.github/scripts/garde.py` | posée par le contrôle de garde |
| verrou de partie | `run.lock` | dossier de partie | verrou exclusif tenu par le serveur |
| violations d'invariants | `invariants.jsonl` | dossier de partie | une ligne par violation, vide sinon |
| état de la construction | `construction.json` | dossier de la page | résultat de chaque étape |

## Alternatives Considered

Chaque choix du Technical Plan, point 1, a été présenté au propriétaire avec ses options, leurs avantages, leurs inconvénients et les conditions où elles échouent, sans recommandation, sauf P et T, proposées par l'agent de code. Une entrée par choix ; la complétude des segments en a deux (B et C).

### Alternative A : une seule table pour tous les types d'événements

- **Options écartées :** (a) une table large, avec toutes les colonnes de tous les types, vides quand elles ne concernent pas l'événement ; (b) une table avec l'enveloppe en colonnes et la charge utile dans une colonne imbriquée.
- **Avantages :** un seul fichier par partie, et l'ordre global des événements conservé sans réunir plusieurs tables.
- **Inconvénients :** (a) une vingtaine de colonnes, en majorité vides, dont certaines changent de sens selon le type (`quantity`) ; (b) des requêtes moins courantes dans les notebooks, et une écriture suivie d'une relecture, non essayée, pour une colonne qui contient des valeurs de types différents.
- **Raison du rejet :** le propriétaire a choisi une table par type : des colonnes typées sans trous et des requêtes simples, au prix de neuf fichiers par partie.

### Alternative B : un dossier d'événements par partie, renommé d'un coup

- **Options écartées :** écrire les neuf fichiers dans `events.tmp/`, puis renommer le dossier en `events/`.
- **Avantages :** les neuf types d'une partie apparaissent ensemble ou pas du tout, sans limite acceptée.
- **Inconvénients :** sous Linux, on ne peut pas renommer un dossier par-dessus un dossier non vide. Régénérer une partie qui a déjà des segments obligerait donc à supprimer `events/` avant de renommer, ce qui ouvre un moment sans aucun segment ; Python n'offre pas l'échange atomique de deux dossiers.
- **Raison du rejet :** le renommage fichier par fichier remplace chaque segment de façon atomique, y compris lors d'une régénération. Le propriétaire a choisi le renommage fichier par fichier (2026-11-26, maintenu le 2026-11-29).

### Alternative C : un manifeste des segments complets, ou une plage de ticks commune

- **Options écartées :** (a) un fichier manifeste qui liste les segments complets, réécrit après chaque segment ; (b) une plage de ticks commune à tous les types, chaque type écrivant un fichier par plage, même vide.
- **Avantages :** cohérence entre les types d'une même partie, sans dépendre du système de fichiers.
- **Inconvénients :** (a) un fichier de plus à écrire et à tenir juste ; (b) des fichiers vides et un découpage par plage. La fonction de lecture du projet, elle, est commune à toutes les options.
- **Raison du rejet :** un fichier ou un découpage de plus, pour un risque (une lecture pendant les renommages) que le propriétaire accepte.

### Alternative D : ne mesurer que les parties jouées, ou que les parties générées

- **Options écartées :** (a) les parties jouées seules ; (b) les parties générées seules.
- **Avantages :** (a) parle du jeu réel ; (b) donne un seul chemin de calcul.
- **Inconvénients :** (a) les parties jouées sont rares et toutes différentes, ce qui rend les fourchettes sans objet et la page souvent vide ; (b) ne dit rien des parties réelles.
- **Raison du rejet :** le propriétaire a choisi les deux : le statut sur les parties générées, les parties jouées affichées à part, sans statut.

### Alternative E : des segments par tranche de ticks (10 000 ou 1 000)

- **Options écartées :** des segments fermés tous les 10 000 ticks, ou tous les 1 000 ticks, et à la fin de la partie.
- **Avantages :** les événements d'une partie en cours deviennent lisibles au fil de la partie, et un plantage ne fait perdre que la tranche en cours.
- **Inconvénients :** plus de fichiers (jusqu'à 900 pour une partie de 100 000 ticks avec des tranches de 1 000) ; avec des tranches de 10 000 ticks, un événement n'est lisible qu'après plus de 8 h de jeu (3 s par tick).
- **Raison du rejet :** le propriétaire a choisi un segment par partie (neuf fichiers par partie, aucune règle de lecture de plus), en acceptant qu'une partie plantée se régénère par rejeu et que ce découpage soit revu pour le serveur persistant de M5 (Future Improvements).

### Alternative F : ne garder que les métriques qui ont un sens dans la tranche 0

- **Options écartées :** (a) masse monétaire, émission et destruction, inégalité, plus des métriques de jeu (ventes, refus, épuisement), les trois autres métriques du §9 étant reportées ; (b) le minimum déjà calculé à M1.
- **Avantages :** aucune fourchette sans fondement ; (a) une vue du jeu, pas seulement de l'argent.
- **Inconvénients :** un écart à la liste du §9 pour M2 ; (b) rien sur le jeu lui-même.
- **Raison du rejet :** le propriétaire a choisi les six métriques du §9. Les fourchettes des métriques peu variables dans la tranche 0 sont dérivées par raisonnement (Technical Plan, point 6).

### Alternative G : une tâche `panneau` qui n'échoue qu'hors fourchette, ou au-delà d'une tolérance

- **Options écartées :** échec seulement hors fourchette ; échec au-delà d'une tolérance relative ; comparaison sur la partie entière seulement.
- **Avantages :** hors fourchette, une seule règle pour la page et le panneau ; avec une tolérance, un déplacement notable est attrapé même dans les fourchettes ; la partie entière seule donne un tableau plus court.
- **Inconvénients :** hors fourchette, un grand déplacement dans des fourchettes larges passe sans bloquer ; la tolérance est un chiffre arbitraire, et une petite dérive répétée s'accumule sous elle ; sur la partie entière seule, deux écarts de sens opposé entre fenêtres se compensent.
- **Raison du rejet :** les parties générées sont déterministes : tout écart non annoncé par une version est un changement de comportement caché. Le propriétaire a choisi l'égalité exacte (2026-11-26), par fenêtre et sur la partie entière (2026-11-29).

### Alternative H : un autre choix de grandeurs pour le panneau

- **Options écartées :** trois grandeurs (masse, émission, destruction) ; deux grandeurs de jeu (ventes, refus) à la place de l'inégalité et de la vitesse ; l'indice de prix à la place de la vitesse ou de l'inégalité ; la part de l'argent inactif à la place de la vitesse ou de l'inégalité.
- **Avantages :** trois grandeurs sont déjà calculées par `window_stats` ; des grandeurs de jeu montreraient l'effet d'un changement sur la façon de jouer ; l'argent inactif nommerait un PNJ bloqué. Pour les options qui retirent la vitesse : dans la tranche 0, elle se déduit de la destruction et de la masse, et la retirer ne fait rien perdre à la détection.
- **Inconvénients :** trois grandeurs ne disent rien de la répartition de l'argent ; des grandeurs de jeu absentes de la page feraient diverger la page et le panneau ; remplacer l'inégalité ferait perdre la répartition.
- **Raison du rejet :** le propriétaire a choisi masse monétaire, émission totale, destruction totale, inégalité et vitesse (2026-11-26, confirmé le 2026-11-27, après correction de deux présentations). La vitesse est gardée parce qu'elle mesurera la circulation quand les joueurs échangeront entre eux.

### Alternative I : plusieurs graines pour les parties générées

- **Options écartées :** cinq graines de 100 000 ticks ; vingt graines de 20 000 ticks.
- **Avantages :** plusieurs mondes, donc des écarts qui n'apparaissent que dans certains mondes.
- **Inconvénients :** deux à trois minutes de calcul pour cinq graines, des fourchettes à dériver pour chaque monde ; des parties de 20 000 ticks trop courtes pour les phénomènes lents.
- **Raison du rejet :** le propriétaire a choisi la seule graine 1 (environ 30 s par partie, estimation extrapolée d'une mesure de 2,8 s pour 10 000 ticks sur le portable). La limite d'un seul monde est rangée dans Risks & Mitigations.

### Alternative J : un domaine « avancement du projet » limité aux contrôles de nuit

- **Options écartées :** les contrôles de nuit seuls ; les contrôles de nuit plus leur fraîcheur, sans le travail en cours.
- **Avantages :** au plus près du niveau 1, sans seuil à fixer.
- **Inconvénients :** la page ne dit rien de l'avancement réel ; avec les contrôles de nuit seuls, un contrôle de nuit qui ne tourne plus laisse la page verte.
- **Raison du rejet :** le propriétaire a choisi la fraîcheur et le travail en cours, affiché sans statut. La fraîcheur est une métrique avec sa fourchette, ce qui reste dans la règle des statuts du niveau 1, §9.

### Alternative K : un âge de la page sans signal, ou qui fait passer les domaines à l'orange

- **Options écartées :** (a) la date seule ; (b) les domaines verts passent à l'orange au-delà de 48 h.
- **Avantages :** (a) ne fausse aucun statut ; (b) rend une page périmée impossible à prendre pour saine.
- **Inconvénients :** (a) un vert vieux d'une semaine reste vert ; (b) mélange l'âge de la page et l'état du projet dans le même statut.
- **Raison du rejet :** le propriétaire a choisi la date et un bandeau, sans toucher aux statuts des domaines.

### Alternative L : pyarrow pour écrire les segments

- **Options écartées :** pyarrow, qui écrit le Parquet au fil de la partie.
- **Avantages :** mémoire bornée quelle que soit la durée de la partie ; une version compatible avec la date limite du lockfile existe.
- **Inconvénients :** une dépendance lourde de plus, à épingler et à suivre.
- **Raison du rejet :** le propriétaire a choisi DuckDB, le même outil pour écrire et lire (2026-11-26, confirmé après correction d'une présentation). Les volumes de la tranche 0 sont faibles (152 événements pour 10 000 ticks de PNJ).

### Alternative M : un script, un module racine, ou un mode du lanceur, pour les parties générées

- **Options écartées** (lettres de l'ADR 0008) : (a) un script hors du paquet ; (b) un module à la racine du paquet ; (d) un mode « partie générée » du lanceur du jeu (`python -m fourx --partie-generee`), sans écran, `tools` ne faisant que lire des dossiers de parties déjà jouées. L'option (c) est l'option retenue.
- **Avantages :** aucune règle d'import ni section du niveau 1 à changer ; avec (d), `src/fourx/__main__.py` assemble déjà serveur, PNJ et politiques.
- **Inconvénients :** (a) du code exécuté chaque jour échappe aux contrats d'imports, et fait doublon avec `tests/rejeu/partie_reference.py` ; (b) le dossier racine du paquet, qui ne contient aujourd'hui que le lanceur, reçoit un second module, sans que le niveau 1 le prévoie ; (d) le lanceur, prévu pour jouer, gagne un second usage.
- **Raison du rejet :** le propriétaire a maintenu l'ADR 0008 (2026-11-26, puis 2026-11-27, après la présentation de (d)) : tout le code de l'observabilité dans un seul paquet. Pour éviter un doublon, `tests/rejeu/partie_reference.py` appellera la fonction de `tools` qui joue la partie générée (plan détaillé, point 12).

### Alternative N : un autre panier pour l'indice de prix

- **Options écartées :** (a) un panier variable, fait des minerais vendus dans chaque fenêtre ; (b) un panier fixe pour une partie, fait des minerais vendus au moins une fois dans la partie, avec report du dernier prix connu.
- **Avantages :** l'indice est calculable sur la partie générée, où seul l'`ore_b` se vend.
- **Inconvénients :** (a) s'écarte du « panier fixe » du niveau 1, §9, et l'indice change quand un minerai entre ou sort du panier sans aucun changement de prix ; (b) le panier dépend de la partie, et deux parties ne sont pas comparables.
- **Raison du rejet :** le propriétaire a choisi un panier fixe absolu, une unité de chaque minerai du jeu (2026-11-27), en acceptant que l'indice soit « non mesurable » dans la tranche 0. Les prix affichés par les stations ne sont pas dans les événements : un indice qui les utiliserait ne se recalculerait pas à partir des événements (objectif 3).

### Alternative O : protéger le fichier des fourchettes

- **Options écartées :** ajouter `ranges.py` aux chemins protégés.
- **Avantages :** aucune fourchette ne bougerait sans une pull request protégée, une revue EGM et un résumé pour le propriétaire, comme les bornes de M1 sous `tests/economie/`.
- **Inconvénients :** changer une fourchette coûterait une pull request protégée, et une pull request de fonctionnalité qui en a besoin devrait l'attendre.
- **Raison du rejet :** le propriétaire a choisi de ne pas protéger `ranges.py` (2026-11-27). Le risque d'une fourchette élargie sans signal est rangé dans Risks & Mitigations.

### Alternative P : vérifier les invariants ailleurs

- **Options écartées :** dans le serveur, pour toute partie, parties jouées comprises ; en fin de partie seulement ; à partir des seuls événements.
- **Avantages :** dans le serveur, les parties jouées seraient vérifiées aussi ; en fin de partie, le coût serait nul pendant la partie.
- **Inconvénients :** dans le serveur, une vérification à chaque tick ralentirait le jeu réel ; en fin de partie, l'invariant 2, qui porte sur chaque tick, ne se vérifie pas ; à partir des événements, les vérifications ne peuvent pas échouer (Technical Plan, point 5).
- **Raison du rejet :** proposition de l'agent de code après l'étape 5 de la revue, acceptée par le propriétaire le 2026-11-29 : une seule fonction, appelée par les tests et par la partie générée.

### Alternative Q : rendre les versions changées visibles autrement

- **Options écartées :** (a) protéger les fichiers qui portent les versions (toute montée passerait par une pull request protégée) ; (b) pas de numéro pour les changements voulus sans version ; (c) recopier l'écart du panneau dans la description de la pull request, par une tâche lancée après la tâche `panneau`.
- **Avantages :** (a) une revue EGM à chaque montée ; (b) une version de moins à tenir ; (c) l'écart visible directement dans la description.
- **Inconvénients :** (a) une pull request de fonctionnalité qui change le comportement des PNJ devrait attendre une pull request protégée ; (b) un changement voulu hors des versions ne pourrait jamais faire réussir la tâche `panneau` ; (c) une tâche de plus, et une donnée venue de la branche écrite dans la description d'un dépôt public, à valider contre l'injection.
- **Raison du rejet :** le propriétaire a choisi le signal par le contrôle de garde, avec un renvoi au résumé de la tâche `panneau`, et le numéro `PANEL_REVISION` (2026-11-29).

### Alternative R : une autre règle de conservation

- **Options écartées :** garder les 30 dernières parties générées, en supprimant leur journal et leur instantané une fois la page construite (une partie générée se rejoue à l'identique) ; aucune suppression.
- **Avantages :** 30 parties donnent un mois d'historique pour environ 30 Mo d'événements.
- **Inconvénients :** une partie sans journal ne se rejoue plus pour l'outil de divergence sans la refaire ; sans suppression, environ 1 Go par mois.
- **Raison du rejet :** le propriétaire a choisi les 7 dernières parties entières (2026-11-29).

### Alternative S : un accès à GitHub moins restreint

- **Options écartées :** (a) l'authentification habituelle de `gh`, avec l'acceptation écrite du risque ; (b) le jeton restreint, sans isoler le service.
- **Avantages :** (a) rien à créer ; (b) rien à configurer dans l'unité.
- **Inconvénients :** (a) le code de `main`, écrit par l'agent de code, tournerait chaque jour sans surveillance avec tous les droits du propriétaire, fusion et réglages compris ; (b) le code pourrait encore lire l'authentification habituelle de `gh` et les clés SSH dans le dossier personnel.
- **Raison du rejet :** le propriétaire a choisi le jeton restreint et l'isolement du service (2026-11-29).

### Alternative T : une construction lancée à la main

- **Options écartées :** une commande que le propriétaire lance lui-même, ou une ligne `cron`.
- **Avantages :** aucune unité à installer.
- **Inconvénients :** à la main, la page n'est construite que si le propriétaire y pense ; `cron` ne rattrape pas un passage manqué quand le portable était éteint.
- **Raison du rejet :** proposition de l'agent de code, acceptée le 2026-11-29 : le minuteur systemd rattrape les passages manqués.

## Non-Functional Requirements

- **Durée de la tâche `panneau` en CI :** deux parties de 100 000 ticks (branche et `main`) ; estimation : environ 30 s chacune, extrapolée d'une mesure de 10 000 ticks sur le portable, sans `check_invariants` ni la seconde installation des dépendances. Mesurée en local au plan détaillé, point 9, puis en CI au point 12, avant que la protection soit appliquée. La tâche doit rester sous 5 minutes ; sa durée maximale est fixée à 10 minutes.
- **Déterminisme :** les métriques sont des entiers, calculées dans l'ordre des identifiants ; deux calculs sur les mêmes segments donnent les mêmes valeurs sous deux valeurs de `PYTHONHASHSEED` (la graine de hachage de Python), vérifié en test.
- **Aucun secret :** le jeton de la construction vit hors du dépôt ; aucun jeton dans le dépôt, les unités systemd ou la page.
- **Aucune donnée du monde en ligne :** il n'existe pas avant M5 ; la page ne lit que des parties locales.
- **Mémoire :** les événements d'une partie restent en mémoire jusqu'à sa fermeture (décision du propriétaire) ; 1 814 événements pour la partie générée de 100 000 ticks.
- **Durabilité :** un segment visible est complet, même après une coupure de courant (`fsync` du fichier et du dossier, Technical Plan, point 3).
- **Stockage :** budget et conservation au Technical Plan, point 11.
- **Mise à jour et retour arrière :** le passage de v0 à v1 est incompatible. Après la mise à jour, les parties jouées de M1 n'apparaissent qu'après régénération de leurs segments, si leur `rules_version` est celle du code. Un retour arrière vers le code de M1 relit les `events.jsonl`, qui ne sont pas supprimés.

## Risks & Mitigations

| Risque | Effet | Mesure |
| :-- | :-- | :-- |
| Lecture pendant les renommages des neuf fichiers d'une partie | un chiffre croisant plusieurs types peut être faux pour cette lecture | la page, la tâche `panneau` et les notebooks lisent par la fonction de `tools`, qui exige les neuf fichiers ; seul un programme qui la contourne reste exposé |
| Une pull request augmente une version pour faire réussir la tâche `panneau` | un changement de comportement passe | le contrôle de garde pose l'étiquette « version changée » et écrit la liste des versions changées en tête de la pull request, avec un renvoi à l'écart dans le résumé de la tâche ; un canari vérifie ce signal |
| Une fourchette élargie dans une pull request de fonctionnalité | une dérive passe sans orange | l'agent de code met la liste des fourchettes changées en tête du résumé de la pull request ; les bornes de M1 sont gardées égales à celles de `tests/economie/bornes.py` par un test protégé ; `ranges.py` reste non protégé (décision du propriétaire) |
| Un PNJ qui n'a jamais vendu | invisible pour l'argent inactif et l'inégalité | l'émission plus faible apparaît dans les métriques et dans le panneau ; une grandeur « PNJ sans vente » est en Future Improvements |
| La construction régénère une partie en cours | chiffres d'une partie inachevée affichés comme complets, ou fermeture de la partie cassée | verrou de partie tenu par le serveur ; la régénération et la suppression des `.tmp` sautent un dossier verrouillé ; test |
| La construction échoue | la page verte de la veille reste affichée | la construction de la page s'exécute toujours ; « économie et jeu » rouge (« construction en échec »), « avancement » orange si la mise à jour du worktree a échoué |
| Coupure de courant pendant l'écriture des segments | un segment visible mais incomplet | `fsync` du fichier et du dossier ; un segment illisible range la partie « à régénérer » sans interrompre la page |
| Un fichier modifié localement dans le worktree de construction | du code qui n'est pas celui de `main` exécuté chaque jour | `checkout --force` et `clean` avant chaque construction ; refus si le worktree n'est pas propre ; unités installées par copie |
| Le code de `main` tourne chaque jour sans surveillance | un code fautif agit avec des droits sur le dépôt ou lit des secrets | jeton limité à la lecture de ce seul dépôt, sans repli ; service isolé de la configuration de `gh` et des clés SSH ; risque résiduel : lecture du reste du dossier personnel |
| Texte venu de tiers dans la page | du HTML ou un script injecté | tout texte venu de GitHub est échappé, dans `index.html` et dans le notebook exporté ; test d'un titre de pull request qui contient des balises |
| Les tests de `tests/observabilite/` modifiés avant leur protection | un test affaibli entre sa création et le palier 5 | ils ne sont créés qu'aux points 9 et 10 du plan détaillé, et protégés au point 12 ; le propriétaire relit leur création |
| Une seule graine pour les parties générées | un écart propre à d'autres mondes passe inaperçu | le contrôle `rejeu` et les tests de propriétés couvrent d'autres graines ; revoir le choix si un tel écart est trouvé |
| Disque plein | parties ou page perdues | conservation des 7 dernières parties générées ; place occupée affichée ; « budget dépassé » au-delà de 52 Mo par partie |
| Le portable reste éteint | page périmée | rattrapage au démarrage (`Persistent=true`) et bandeau au-delà de 48 h |
| Navigateur qui bloque les scripts | pas de bandeau | l'heure de construction reste écrite en clair |
| Jeton absent ou API GitHub indisponible | section « avancement » sans données | métrique « appels GitHub en échec » hors fourchette : orange, avec la cause |
| Type des comptes absent des événements | métriques fausses quand un nouveau type de compte apparaît | test qui vérifie la règle de la tranche 0 ; un événement d'ouverture de compte est prévu (Future Improvements) |
| Partie plantée | aucun segment | partie générée : rouge, « partie générée incomplète » ; partie jouée : listée « à régénérer », et régénérée par la construction si sa `rules_version` est celle du code |

## Additional Resources

- Mesures exploratoires du 2026-11-26 sur le portable : partie de PNJ de 10 000 ticks en 2,8 s (152 événements) ; partie générée de 100 000 ticks : métriques du Technical Plan, point 4.
- Mesure du 2026-11-29 : taille d'un dossier de partie générée (Technical Plan, point 11).
- Calcul du 2026-11-29 : borne de la vitesse de circulation sur tous les prix des stations et les quantités de 1 à 2 000 : 200 ‰, pour une vente d'une unité à 12.
- Essai du 2026-11-29 avec les versions du lockfile (DuckDB 2.0.0, marimo 0.25.2, Python 3.15.2, pyarrow absent) : écriture par `COPY … TO '….parquet.tmp' (FORMAT PARQUET)` puis renommage, relue avec ses valeurs nulles ; fichier vide avec colonnes relu (0 ligne) ; un notebook reçoit ses paramètres par `mo.cli_args()`, et `marimo export html carnet.py -- --partie runs/test-123` donne un HTML qui contient la sortie calculée (« dossier recu : runs/test-123 ; valeur-test : 2468 »).

## Future Improvements

- **Segments par tranche de ticks pour le serveur persistant (M5)**, qui ne s'arrête jamais : un segment par partie n'y tient plus.
- **Un événement d'ouverture de compte**, avec son type, dès qu'un autre type que le portefeuille personnel apparaît.
- **Une grandeur « PNJ sans vente sur la fenêtre »**, si un PNJ qui ne vend jamais doit être détecté directement.
- **Plusieurs graines pour les parties générées**, si un écart propre à d'autres mondes est trouvé.
- **Les domaines « joueurs IA » (M4) et « santé technique » (M5)** sur la même page.

## Detailed Implementation Plan

Le plan suit le circuit des pull requests de `CLAUDE.md` : une seule pull request de chaque type ouverte à la fois ; une pull request de fonctionnalité ne s'ouvre qu'après la fusion de la pull request de scénarios correspondante ; une pull request de fonctionnalité ne touche aucun chemin protégé (la liste qui fait foi est `.github/chemins-proteges.txt`). Deux conséquences :
- le passage du JSONL au Parquet se fait en trois temps, parce que des tests protégés lisent aujourd'hui `events.jsonl` (`tests/rejeu/partie_reference.py`, `tests/scenarios/steps/steps_partie.py`, `tests/scenarios/steps/steps_rejeu.py`) : d'abord la fonction de lecture sur le JSONL, puis les tests protégés passent à cette fonction, enfin l'écriture passe au Parquet. Deux tests non protégés lisent aussi `events.jsonl` (`tests/server/test_partie.py`, `tests/tools/test_economy.py`) : ils changent au point 7 ;
- les tests de `tests/observabilite/` sont créés par des pull requests de fonctionnalité, puis protégés au palier 5, une fois fusionnés.

### Palier 1 : documents

#### 1. Action : ce document, l'ADR 0008 et la revue (pull request protégée)

- `docs/designs/niveau-2-m2-observabilite.md` (Create) : ce document, au statut Proposed.
- `docs/adr/0008-tools-importe-clients-et-policies.md` (Create) : l'ADR, au statut « proposée ».
- `docs/adr/README.md` (Modify) : la ligne 0008 dans l'index.
- `docs/feuille-de-route.md` (Modify) : M2 passe à « en revue ».
- `docs/revues/2026-11-26-niveau-2-m2-observabilite/` (Create) : les rapports de la revue EGM complète (étapes 5 à 9).

#### 2. Action : approbation (pull request protégée, sur décision du propriétaire)

- `docs/designs/niveau-2-m2-observabilite.md` (Modify) : statut Approved ; les questions ouvertes tranchées.
- `docs/adr/0008-tools-importe-clients-et-policies.md` et `docs/adr/README.md` (Modify) : « acceptée ».
- `docs/designs/architecture-niveau-1.md` (Modify) : §1, tableau des paquets et schéma : `tools` peut importer `clients` et `policies`.
- `docs/glossaire.md` (Modify) : paquet `tools` ; les termes et identifiants du Technical Plan, point 12, et : segment d'événements, renommage atomique, partie générée, partie jouée, version stable, construction quotidienne, contrôle après fusion (précisé), contrôles de nuit, panneau, grandeur du panneau, fourchette de métrique, contrôle de la destruction, indice de prix, vitesse de circulation, part de l'argent inactif, inégalité des portefeuilles, fraîcheur des contrôles de nuit, âge de la page, place occupée ; `T_inactif` reçoit son nom définitif.
- `docs/feuille-de-route.md` (Modify) : M2 passe à « approuvé ».

### Palier 2 : outillage (pull request protégée)

#### 3. Action : contrat d'imports et dépendances

- `.importlinter` (Modify) : le contrat `tools` n'interdit plus que `fourx.training`.
- `pyproject.toml` (Modify) : `duckdb==2.0.0` passe du groupe `notebooks` aux dépendances du jeu ; marimo reste dans `notebooks`.
- `uv.lock` (Modify) : régénéré par `uv lock`, sans autre changement de version (`exclude-newer` inchangé). pyarrow n'y entre pas.

### Palier 3 : scénarios (pull request de scénarios)

#### 4. Action : scénarios de M2, en attente

- `tests/scenarios/observabilite.feature` (Create) : scénarios en français, en attente :
  - « Une partie fermée laisse un segment par type d'événement, et aucun fichier temporaire » ;
  - « Une partie interrompue ne laisse aucun segment lisible, et ses segments se régénèrent depuis son journal » ;
  - « La régénération refuse un journal d'une autre rules_version, et saute une partie en cours » ;
  - « Chaque chiffre de la page se recalcule à partir des seuls segments de la partie générée » ;
  - « Le domaine économie et jeu passe au rouge quand la partie générée a relevé une violation d'invariant, quand elle est incomplète, ou quand la construction a échoué » ;
  - « Le domaine économie et jeu passe à l'orange quand une métrique sort de sa fourchette » ;
  - « L'indice de prix est non mesurable tant qu'au moins un minerai n'a jamais été vendu, et n'a alors pas de statut » ;
  - « Le domaine avancement passe au rouge quand un contrôle de nuit ou la CI de main a échoué, et à l'orange quand la dernière nuit a plus de 48 h » ;
  - « Le panneau échoue quand une grandeur change sans changement de version » ;
  - « Le panneau réussit et montre l'écart quand PANEL_REVISION augmente ».
- `tests/scenarios/steps/steps_observabilite.py` (Create) : leurs définitions d'étapes. L'état GitHub est simulé par un fichier de réponses de test, jamais par un appel réseau.
- `tests/scenarios/en_attente.txt` (Modify) : les scénarios ci-dessus.

### Palier 4 : fonctionnalités

#### 5. Action : la fonction de lecture, sur le JSONL (pull request de fonctionnalité)

- `src/fourx/tools/segments.py` (Create) : `read_events(run_dir)`, qui lit pour l'instant `events.jsonl` et rend les objets `Event` triés par (`tick`, `seq`).
- `tests/tools/test_segments.py` (Create) : lecture d'un dossier de partie de test.

#### 6. Action : les tests protégés lisent par `read_events` (pull request protégée, puis pull request de scénarios)

- `tests/rejeu/partie_reference.py` (Modify, protégée) : lit les événements par `fourx.tools.segments.read_events` au lieu de `events.jsonl`.
- `tests/scenarios/steps/steps_partie.py`, `tests/scenarios/steps/steps_rejeu.py` (Modify, pull request de scénarios, sans scénario nouveau) : même changement.

#### 7. Action : le passage au Parquet (pull request de fonctionnalité)

- `src/fourx/schema/events.py` (Modify) : `EVENT_SCHEMA_VERSION = 1` ; une fonction qui donne, pour chaque type, le nom de sa table et ses colonnes ordonnées avec leurs types DuckDB, déduites des types `msgspec` par la règle de dépliage du Technical Plan, point 2.
- `src/fourx/server/events_writer.py` (Modify) : garde les événements en mémoire par type ; à la fermeture, pour chaque type, charge une table DuckDB en mémoire, l'écrit par `COPY … TO 'events/<type>.parquet.tmp' (FORMAT PARQUET)`, fait un `fsync` du fichier, le renomme, puis fait un `fsync` du dossier ; écrit un fichier vide pour un type sans événement ; n'écrit plus `events.jsonl`.
- `src/fourx/server/game.py` (Modify) : crée le dossier `events/` ; prend le verrou exclusif `run.lock` à l'ouverture de la partie et le relâche à la fermeture. Aucun nettoyage d'autres dossiers.
- `src/fourx/tools/segments.py` (Modify) : `read_events` lit les neuf segments avec DuckDB et refuse une partie incomplète ; `complete(run_dir)` dit si les neuf fichiers sont présents et la partie non verrouillée ; `connect(run_dir)` rend une connexion DuckDB sur les seuls segments d'une partie complète ; une erreur de lecture Parquet est rendue comme « segments illisibles » ; régénération des segments d'une partie depuis son journal et son instantané (`replay_orders`), qui saute un dossier verrouillé, supprime d'abord les `.tmp` de ce seul dossier et refuse un journal d'une autre `rules_version` : `python -m fourx.tools.segments regenerer <dossier>`.
- `notebooks/economie_m1.py` (Delete) et `notebooks/economie.py` (Create) : le notebook de l'économie lit les segments par `read_events` et `connect` ; son dossier de partie lui arrive en paramètre (`mo.cli_args()`).
- `tests/schema/test_schema.py`, `tests/server/test_evenements.py`, `tests/server/test_partie.py`, `tests/tools/test_economy.py` (Modify) et `tests/tools/test_segments.py` (Modify) : aller-retour exact écriture-lecture pour chaque type, identifiants d'ordre absents compris ; fichier vide par type ; aucun `.tmp` lisible ; interruption simulée avant chaque renommage ; segment illisible ; régénération identique aux segments d'origine ; refus d'une autre `rules_version` ; dossier verrouillé sauté. Ces tests tournent dans l'environnement de la CI, où pyarrow n'est pas installé.
- La pull request mesure la taille des segments v1 de la partie générée et la note dans sa description.
- `tests/scenarios/en_attente.txt` (Modify) : retire les trois premiers scénarios.

#### 8. Action : métriques, invariants et fourchettes (pull request de fonctionnalité)

- `src/fourx/tools/economy.py` (Modify) : `window_stats` est étendue (argent sorti des portefeuilles, soldes de fin de fenêtre, dernière écriture de chaque portefeuille, paiements et quantités par minerai, taxes des ventes), sans changer ses grandeurs existantes, que les bornes de M1 utilisent.
- `src/fourx/tools/metrics.py` (Create) : les six métriques du Technical Plan, point 4, par fenêtre et sur la partie entière, en fonctions Python sur les objets `Event`, en entiers avec une seule division finale ; « non mesurable » quand le dénominateur est nul et pour l'indice tant qu'au moins un minerai n'a jamais été vendu ; Gini par la formule du point 4 ; commande `python -m fourx.tools.metrics <dossier>`, qui affiche les métriques d'une partie.
- `src/fourx/tools/invariants.py` (Create) : `check_invariants(before, after, events)`, les trois invariants du niveau 1, §4, sur les états ; rend la liste des violations.
- `tests/proprietes/test_proprietes.py` (Modify, chemin non protégé) : appelle `check_invariants` au lieu de sa copie.
- `src/fourx/tools/ranges.py` (Create) : `idle_threshold_ticks = 10_000`, et les fourchettes du Technical Plan, points 6 et 8, bornes incluses : masse monétaire et émission par les bornes de M1, calculées par la même méthode que `tests/economie/bornes.py` depuis le monde de la graine 1 et les réglages ; contrôle de la destruction ; indice de prix de `1000 × Σ prix minimaux ÷ Σ prix maximaux` à `1000 × Σ prix maximaux ÷ Σ prix minimaux` ; vitesse de circulation de 0 au plus grand `1000 × t ÷ (q × p − t)` sur les prix des stations et les quantités de 1 à `cargo_capacity` ; argent inactif de 0 à 100 ‰ ; inégalité de 0 à 100 ‰ ; pour l'avancement : fraîcheur de 0 à 48 h, appels en échec et passages sans résultat à 0.
- `notebooks/economie.py` (Modify) : affiche les six métriques par fenêtre, les fourchettes et les violations d'invariants, en appelant les mêmes fonctions.
- `tests/tools/test_metrics.py`, `tests/tools/test_invariants.py`, `tests/tools/test_ranges.py` (Create) : chaque métrique sur des événements construits à la main, dont les cas limites (aucune vente, un minerai jamais vendu, un seul portefeuille, masse nulle, vente d'une seule unité à 12) ; la règle « tout compte autre que l'émission et la destruction est un portefeuille personnel » ; chaque violation d'invariant détectée ; la borne de la vitesse égale à 200 ‰ avec les réglages actuels ; mêmes valeurs sous deux `PYTHONHASHSEED`.
- `tests/scenarios/en_attente.txt` (Modify) : retire les scénarios des statuts du domaine économie et de l'indice.

#### 9. Action : la partie générée et le panneau (pull request de fonctionnalité)

- `src/fourx/tools/generated_game.py` (Create) : `PANEL_REVISION = 1` ; `creer_pnj`, déplacée depuis `fourx/__main__.py` ; `play(runs_dir, tunables, seed=1, ticks=100_000)` joue la partie générée (ses PNJ par l'hôte des PNJ et `scripted_miner`, serveur sans horloge), appelle `check_invariants` à chaque tick et écrit `invariants.jsonl` à la fin ; possible depuis l'ADR 0008.
- `src/fourx/__main__.py` (Modify) : importe `creer_pnj` depuis `fourx.tools.generated_game`.
- `src/fourx/tools/panel.py` (Create) : `python -m fourx.tools.panel jouer <dossier>` joue la partie générée avec le code de l'arbre courant ; `python -m fourx.tools.panel comparer <dossier main> <dossier branche> <arbre main> <arbre branche>` lit les segments des deux parties avec le code de l'arbre courant, calcule les cinq grandeurs par fenêtre et sur la partie entière, lit comme du texte les quatre versions dans les deux arbres, écrit le tableau en Markdown et sort en erreur selon la règle du Technical Plan, point 7.
- `tests/observabilite/test_panneau.py` (Create) : la règle de sortie, cas par cas, sur des grandeurs et des versions construites à la main ; un écart sur une seule fenêtre ; le cas des segments de `main` illisibles par la branche, avec et sans changement de `EVENT_SCHEMA_VERSION`.
- La pull request mesure en local la durée de `panel jouer`, refait les mesures de référence par `python -m fourx.tools.metrics`, et note les deux dans sa description.
- `tests/scenarios/en_attente.txt` (Modify) : retire les scénarios du panneau.

#### 10. Action : la page d'accueil (pull request de fonctionnalité)

- `src/fourx/tools/homepage.py` (Create) : `python -m fourx.tools.homepage --sortie <dossier> --partie-generee <dossier> --parties <dossier>... --github <fichier>` : statuts et phrases des trois sections (Technical Plan, point 8), métadonnées des parties et de la page, place occupée et « budget dépassé », lecture de `construction.json`, `index.html` avec l'heure de construction et le script du bandeau, échappement de tout texte venu de GitHub, export des trois notebooks par `marimo export html … -- <paramètres>`.
- `src/fourx/tools/github_status.py` (Create) : lit par l'API GitHub, avec le jeton passé dans `GH_TOKEN` et `GH_CONFIG_DIR` vers un dossier vide, le dernier passage terminé de chacun des trois contrôles de nuit et celui de `ci.yml` sur la branche `main`, les pull requests ouvertes et les fusions des sept derniers jours ; calcule les trois métriques de l'avancement ; écrit ces données dans un fichier, relu par la page et par le notebook ; état « indisponible » si l'appel échoue ou si le jeton manque.
- `notebooks/avancement.py`, `notebooks/parties.py` (Create) : un notebook par section, avec `notebooks/economie.py`, qui appellent les mêmes fonctions que la page ; le notebook d'avancement échappe le texte venu de GitHub.
- `tests/tools/test_homepage.py`, `tests/tools/test_github_status.py` (Create) : statuts cas par cas, dont `failure`, `cancelled`, un passage en cours, un passage sur une autre branche, une construction en échec ; heure de construction et seuil de 48 h présents dans la page ; un titre de pull request qui contient des balises est échappé, dans la page et dans le notebook exporté ; réponses GitHub enregistrées, aucun appel réseau.
- `tests/observabilite/test_recalcul.py` (Create) : les deux tests de l'objectif 3 (dossier `events/` seul, et événements construits à la main).
- `tests/observabilite/test_notebooks.py` (Create) : exporte les trois notebooks sur un dossier de test et vérifie que chaque métrique de la page figure dans le notebook lié.
- `tests/observabilite/test_bornes_m1.py` (Create) : les fourchettes de `ranges.py` pour la masse et l'émission, sur la graine 1, égalent celles de `tests/economie/bornes.py`.
- `tests/scenarios/en_attente.txt` (Modify) : retire les derniers scénarios.

#### 11. Action : la construction quotidienne (pull request de fonctionnalité)

- `Makefile` (Modify) :
  - cible `accueil`, lancée dans `.worktrees/accueil` : `uv sync --locked --group notebooks` ; partie générée dans `~/.local/share/fourx/parties-generees/` ; régénération des parties jouées incomplètes et non verrouillées de `.worktrees/stable/runs/` dont la `rules_version` est celle du code ; conservation des 7 dernières parties générées ; lecture de GitHub avec le jeton de `~/.config/fourx/gh-token` ; construction de la page dans `~/.local/share/fourx/accueil/`. Chaque étape écrit son résultat dans `construction.json`, et la construction de la page s'exécute toujours, même après l'échec d'une étape ;
  - cible `installer-accueil` : copie les deux fichiers d'unité de `outils/systemd/` dans `~/.config/systemd/user/`, puis recharge systemd.
- `src/fourx/tools/retention.py` (Create) et `tests/tools/test_retention.py` (Create) : la règle de conservation (7 dernières parties générées, aucune partie jouée), testée sur des dossiers de test.
- `outils/systemd/fourx-accueil.service` (Create) : la racine du dépôt comme dossier de travail ; les commandes du Technical Plan, point 9 (`git fetch origin main`, `checkout --force --detach origin/main`, `clean -fdx -e .venv`, refus si le worktree n'est pas propre, `make -C .worktrees/accueil accueil`), la construction de la page lancée même si la mise à jour échoue ; isolement : `ProtectHome=read-only`, `ReadWritePaths=` (worktree, `~/.local/share/fourx/`, cache de `uv`), `InaccessiblePaths=%h/.config/gh %h/.ssh`.
- `outils/systemd/fourx-accueil.timer` (Create) : chaque jour à 06 h 00, avec `Persistent=true`.
- `tests/outillage/test_unites_accueil.py` (Create) : le contenu des deux unités (commandes, isolement, minuteur).
- `README.md` (Modify) : création du jeton (lecture seule sur ce seul dépôt : contenu, actions, pull requests, métadonnées), `make installer-accueil`, activation du minuteur (`systemctl --user enable --now fourx-accueil.timer`), ouverture de la page.

### Palier 5 : le contrôle obligatoire, les signaux et les protections (pull request protégée, puis pull request de scénarios)

#### 12. Action : la tâche `panneau`, le signal des versions, les canaris, et les fichiers protégés

- `.github/workflows/ci.yml` (Modify) : tâche `panneau`, seulement sur `pull_request`, avec `timeout-minutes: 10` : récupère `main` dans un dossier à part, lance `panel jouer` dans chaque arbre, puis `panel comparer` avec le code de la branche, et écrit le résumé.
- `.github/scripts/garde.py` (Modify) : lit comme du texte, dans la branche et dans `main`, `RULES_REVISION`, `POLICY_VERSION`, `EVENT_SCHEMA_VERSION` et `PANEL_REVISION` ; si l'une a changé, pose l'étiquette « version changée » et écrit en tête de la description la liste des versions changées, avec un renvoi au résumé de la tâche `panneau`.
- `tests/outillage/test_garde.py` (Modify) : le signal des versions, cas par cas.
- `.github/protection-main.json` (Modify) : ajoute `panneau` aux contrôles exigés (13).
- `.claude/hooks/garde_commandes.py` (Modify, par le propriétaire, dans la même pull request) : ajoute `panneau` à `REFERENCE_PROTECTION`, sans quoi le hook et `tests-outillage` refusent la nouvelle `protection-main.json`. L'agent de code n'édite pas `.claude/` : le propriétaire lève la règle `deny`, fait la modification, remet la règle (CLAUDE.md).
- `.github/scripts/canaris.py` (Modify) : ajoute à `COMMANDES` deux commandes : `panneau`, qui joue la partie générée dans la base (`{base}`) et dans le clone modifié, puis compare ; `versions`, qui lance le signal des versions du garde sur la base et le clone modifié.
- `.github/canaris/metrique-sans-version.json` (Create) : un bug volontaire qui change la politique des PNJ sans changer leur `policy_version` ; contrôle attendu : `panneau`.
- `.github/canaris/version-sans-signal.json` (Create) : une montée de `POLICY_VERSION` ; contrôle attendu : `versions`, qui doit la signaler.
- `.github/chemins-proteges.txt` (Modify) : ajoute `tests/observabilite/**`, désormais fusionnés.
- `tests/rejeu/partie_reference.py` (Modify) : `jouer` appelle `fourx.tools.generated_game.play`, pour qu'il n'existe qu'une seule définition de la partie générée.
- La pull request mesure en CI la durée de la tâche `panneau` et la note dans sa description. Au-delà de 5 minutes, la protection n'est pas appliquée et le choix des parties générées est revu (Technical Plan, point 7).
- `tests/scenarios/steps/steps_noyau.py` (Modify, pull request de scénarios séparée, sans scénario nouveau) : `verifier_invariants` appelle `check_invariants`.
- Protection de `main` : le propriétaire l'applique avec les 13 contrôles ; l'agent de code ne modifie jamais la protection.

### Palier 6 : compte rendu

#### 13. Action : essais, preuves et compte rendu de M2

- Essai E6 : une pull request d'essai qui applique le canari `metrique-sans-version` ; la tâche `panneau` doit échouer et la fusion, tentée par le propriétaire en administrateur dans la session, être refusée.
- Essai E7 : une pull request d'essai qui augmente `POLICY_VERSION` ; le contrôle de garde doit poser l'étiquette « version changée ».
- `docs/revues/<date>-compte-rendu-m2/compte-rendu-m2.md` (Create, pull request protégée) : objectifs et preuves (liens CI), essais E6 et E7, durée mesurée de la tâche `panneau` en CI, taille des segments v1, mesures de référence refaites, place occupée après une semaine de construction, verdict du propriétaire sur la page réelle (CUJ 5) et sur le bandeau (objectif 6).
- `docs/feuille-de-route.md` (Modify, sur décision du propriétaire) : M2 « livré », « Jalon en cours » : M3.

### Verification Plan

- **Contrôles de CI :** les 12 contrôles de M1 restent verts à chaque pull request ; `panneau` devient le 13e au palier 5, après la mesure de sa durée en CI.
- **Tests nouveaux :** points 5 et 7 à 11 ; les tests de recalcul, des notebooks, des bornes de M1 et du panneau vivent sous `tests/observabilite/`, protégé au point 12.
- **Scénarios :** les dix scénarios du point 4 passent tous, et `en_attente.txt` n'en contient plus aucun de M2.
- **Canaris :** la tâche de nuit `canari` attrape `metrique-sans-version` et `version-sans-signal` dès le palier 5.
- **Essais E6 et E7 :** la tâche `panneau` rouge et le refus de fusion de GitHub ; l'étiquette « version changée » posée ; tous deux cités dans le compte rendu (objectifs 7 et 9).
- **Manuel :** le propriétaire ouvre la page réelle (CUJ 5) et une page construite avec une heure ancienne (bandeau), et rend son verdict.
- **Critère de sortie (niveau 1, §11) :** le CUJ 5 passe, et chaque chiffre de jeu ou d'économie se recalcule à partir des événements (`tests/observabilite/test_recalcul.py`).
