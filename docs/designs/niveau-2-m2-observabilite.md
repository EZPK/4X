# M2 : observabilité (document de niveau 2)

*   **Auteur :** Thomas (thom.bruyer)
*   **Statut :** Proposed
*   **Date :** 2026-11-26 ; mis à jour le 2026-11-27 (corrections des étapes 5 et 6 de la revue EGM, et décisions du propriétaire du même jour) et le 2026-11-29 (corrections des cinq tours de l'étape 7, acceptées par le propriétaire)
*   **Niveau 1 :** [architecture-niveau-1.md](./architecture-niveau-1.md) (CUJ 5 ; §1, à modifier par l'ADR 0008, proposée ; §2, §3, §4, §6, §7, §9, §9bis, §10 ; §11, ligne M2 ; objectif 6 ; Non-Functional Requirements, « Stockage » ; alternative J)
*   **Jalon précédent :** [niveau 2 de M1](./niveau-2-m1-noyau.md), livré le 2026-11-26. Le niveau 1 fait foi en cas d'écart.
*   **ADR liée :** [0008](../adr/0008-tools-importe-clients-et-policies.md), `tools` importe `clients` et `policies` (proposée).

Les titres de section (`##`), le statut, les étiquettes Given / When / Then des CUJ et les intitulés du gabarit du plan suivent le gabarit de conception d'EGM, en anglais, comme le document de M1. « Risks & Mitigations », « Additional Resources » et « Future Improvements » sont des sections `##`, au même niveau que le Technical Plan. Le reste est en français (convention de langue du glossaire). Les décisions du propriétaire sont datées : c'est la trace que demande le circuit des documents de niveau 2. Les renvois s'écrivent « Technical Plan, point N », « plan détaillé, point N » ou « plan détaillé, palier N » ; « point N » seul renvoie à la même partie que le passage qui le cite. Le plan détaillé découpe le travail en *paliers*, suites de pull requests.

## Overview

M2 donne au propriétaire **un seul endroit où voir si le projet va bien** : la page d'accueil de l'observabilité. Elle affiche, pour chaque domaine disponible à ce jalon, un statut vert, orange ou rouge, une phrase d'explication, et pour chaque métrique un lien vers le notebook qui la calcule (CUJ 5). Un *notebook* est une page de calcul, écrite ici avec l'outil marimo et exportée en HTML, qui montre comment un chiffre est obtenu.

Deux sortes de parties sont mesurées :
- une **partie générée** est jouée par les seuls PNJ, à graine fixe (graine 1, 100 000 ticks : c'est la partie de référence de M1 ; ce document ne l'appelle que « partie générée »). Elle est lancée automatiquement, en CI ou par la construction quotidienne de la page (Technical Plan, point 12) ;
- une **partie jouée** est lancée par le propriétaire avec `make jouer`, qui lance la *version stable* : le dernier commit de `main` sur GitHub, dans le worktree `.worktrees/stable` (une seconde copie du dépôt, extraite à part). Ses dossiers sont rangés dans `.worktrees/stable/runs/`.

Deux domaines sont disponibles à M2 (niveau 1, §9) :
- **économie et jeu**, calculé à partir des événements de la partie générée ;
- **avancement du projet**, calculé à partir de l'API GitHub. Son statut couvre les *contrôles après fusion*, qui tournent sur `main` sans bloquer de fusion :
  - la CI du dernier commit de `main` ;
  - les trois *contrôles de nuit* de `nuit.yml` :
    - `canari` : des bugs volontaires que les contrôles doivent attraper ;
    - `mutation-complete` : des erreurs introduites exprès dans le noyau, que les tests doivent attraper ;
    - `protection` : la relecture de la protection de `main`.

Pour qu'aucun chiffre ne soit calculé sur un fichier incomplet, M2 change la forme des événements. Ils passent de la version 0, en fichiers JSONL provisoires (du texte, un événement par ligne), à la **version 1, en segments Parquet**. Parquet est un format de fichier en colonnes, fait pour l'analyse ; un *segment* est le fichier d'un type d'événement pour une partie. Le serveur les écrit à la fermeture de chaque partie ; DuckDB, un outil qui interroge ces fichiers, les lit (niveau 1, §3).

Enfin, M2 ajoute un **contrôle obligatoire** sur chaque pull request : la tâche `panneau`, qui publie un panneau de cinq métriques (les *grandeurs du panneau*), calculées sur la partie générée et comparées à celles de `main` (niveau 1, §10 et §9bis).

**Modèle de menace** (décision du propriétaire, 2026-11-29). Comme les autres garde-fous du projet (niveau 1, §10 ; `CLAUDE.md`), les mécanismes de M2 protègent contre les **erreurs**, y compris celles du code écrit par l'agent de code, et non contre un code délibérément malveillant. Ce document n'affirme aucune protection contre un contournement délibéré.

M2 ne change pas les règles du jeu, ni l'écran du client.

## The Problem

- **Aucune vue d'ensemble.** Pour savoir si le projet va bien aujourd'hui, le propriétaire doit croiser lui-même :
  - les courriels d'échec de GitHub Actions, seul signal des contrôles de nuit avant M2 (niveau 1, §9) ;
  - l'état des pull requests et des jalons sur GitHub ;
  - les mesures d'économie, qui n'existent que dans des tests et dans le compte rendu de M1.
- **Les événements ne sont pas faits pour l'analyse.** Les événements v0 sont des fichiers JSONL d'un dossier de partie, écrits ligne à ligne par `EventsWriter`. Rien ne signale à un programme de lecture qu'un fichier est complet, ni qu'une partie s'est arrêtée proprement. Aucun outil ne lit les événements de plusieurs parties à la fois.
- **Les calculs d'économie sont enfermés dans des tests.** `fourx.tools.economy` calcule l'émission, la destruction et la masse monétaire par fenêtre de 10 000 ticks. Il ne sert que dans les tests (ses propres tests, et les fourchettes de la partie générée, `tests/economie/`) et dans le notebook `notebooks/economie_m1.py`, qu'il faut ouvrir à la main sur un fichier choisi. Hors de la CI, aucun chiffre n'est produit automatiquement, aucun n'est comparé à une fourchette, et rien ne montre au propriétaire qu'un chiffre affiché vient bien des événements (objectif 6 du niveau 1).
- **Un changement de code peut déplacer l'économie sans que personne ne le voie.** Les contrôles de M1 vérifient la conservation et les fourchettes de la partie générée. Le contrôle `rejeu` rejoue le journal enregistré : il n'attrape pas un changement de comportement des PNJ. Rien ne montre, sur une pull request, de combien un changement fait bouger les chiffres du jeu par rapport à `main`. Le propriétaire, qui ne lit pas le code, n'a pas de chiffre à regarder avant de fusionner.

## Goals

Chaque objectif est vérifiable par un contrôle automatique, ou validé explicitement par le propriétaire quand le document le dit.

1. **Les événements passent en version 1, en segments Parquet.** Le serveur écrit les événements en segments Parquet, avec `event_schema_version` = 1. Les événements v0 ne sont pas convertis : ils sont régénérés par rejeu (niveau 1, §7).

   *Vérification :* des tests d'écriture et de lecture des segments ; un test qui régénère les segments d'une partie à partir de son journal et retrouve les mêmes événements.
2. **DuckDB ne lit jamais un segment incomplet** (niveau 1, §3 : moyen à fixer ici).

   *Vérification :* un test qui interrompt l'écriture à plusieurs moments, puis vérifie que la lecture ne voit que des segments complets ; un test de deux régénérations concurrentes ; un test d'un segment illisible, marqué « à régénérer » sans interrompre la page.
3. **Chaque métrique de jeu ou d'économie de la page d'accueil se recalcule à partir des événements** (objectif 6 du niveau 1, critère de sortie de M2). Les métriques visées sont celles des sections « économie et jeu » et « parties jouées ». Ne sont pas visées : les métadonnées d'une partie (date, graine, durée) et de la page (heure de construction, place occupée), lues hors des événements (Technical Plan, point 8) ; et le panier de l'indice de prix, qui vient des réglages du code (Technical Plan, point 4).

   *Vérification :* un test copie uniquement le dossier `events/` d'une partie dans un dossier neuf, sans instantané ni journal, construit la page à partir de ce dossier, et compare chaque métrique à celle de la page construite à partir du dossier complet. Un second test fait de même sur des événements construits à la main, dont les valeurs attendues sont écrites dans le test.
4. **La page d'accueil répond au CUJ 5.** Pour chaque domaine, elle affiche un statut, une phrase d'explication, et pour chaque métrique un lien vers le notebook qui la calcule. La règle du niveau 1, §9, s'applique domaine par domaine (Technical Plan, point 8) :
   - « économie et jeu » : rouge si un invariant est violé ou ne peut pas être vérifié, ou si la construction a échoué en jouant la partie générée ; orange si une métrique sort de sa fourchette ; vert sinon ;
   - « avancement du projet » : rouge si un contrôle après fusion échoue sur `main` ou si leur état ne peut pas être lu ; orange si l'une de ses trois métriques sort de sa fourchette (la *fraîcheur des contrôles de nuit* ; les *exécutions sans résultat net*, c'est-à-dire ni réussies ni en échec, par exemple annulées ; l'*âge du code de la construction*) ; vert sinon.

   *Vérification :* des tests de la règle des statuts, cas par cas ; un test qui vérifie que chaque métrique de la page figure dans le notebook exporté qui la calcule ; un scénario qui construit la page à partir d'événements et d'un état GitHub de test ; le verdict du propriétaire sur la page réelle, consigné dans le compte rendu de M2.
5. **Les fourchettes des métriques sont fixées et justifiées dans ce document** (niveau 1, §9 : « Les fourchettes sont fixées au niveau 2 de M2 »).

   *Vérification :* chaque métrique mesurable de la page a une fourchette écrite dans le Technical Plan, avec sa source (mesure ou raisonnement).
6. **La page dit de quand datent ses données, et affiche un bandeau orange si elle a plus de 48 h.** Elle est construite sur le portable (niveau 1, §9bis), qui n'est pas toujours allumé. Sans date visible, une page vieille de plusieurs jours aurait l'air à jour.

   *Vérification :* un test de la page : l'heure de construction y est écrite, avec le script du bandeau et son seuil de 48 h ; le propriétaire ouvre une page construite avec une heure ancienne et confirme le bandeau (compte rendu de M2). Le script ne s'exécute pas dans les tests, qui n'ont pas de navigateur.
7. **Le panneau de métriques devient un contrôle obligatoire.** Sur chaque pull request, la tâche `panneau` compare cinq grandeurs de la partie générée entre la branche et `main`, avec le code de `main` comme juge, vérifie les invariants de la partie de la branche, et publie le panneau. La protection de `main` l'exige (niveau 1, §10).

   *Vérification :* la protection de `main`, relue chaque nuit. Un essai E6 : une pull request d'essai change le comportement des PNJ sans changer de version (canari `metrique-sans-version`) ; la tâche doit échouer et la fusion être refusée. Il suit le modèle des essais E1 à E5 de M1 ([niveau 2 de M1](./niveau-2-m1-noyau.md), plan détaillé, point 32 bis).
8. **Le stockage a un budget mesuré et une règle de conservation** (niveau 1, Non-Functional Requirements, « Stockage » : « un budget de volume d'événements par jour est mesuré et fixé au niveau 2 de M2, avec une politique de conservation du journal, des instantanés et des segments »).

   *Vérification :* le budget et la règle sont écrits au Technical Plan, point 11, à partir d'une mesure ; un test de la règle de conservation sur des dossiers de test ; la place occupée est affichée sur la page.
9. **Toute version changée, et toute fourchette changée, est signalée au propriétaire.** Le contrôle de garde pose l'étiquette « version changée » sur une pull request qui change une version que lit la tâche `panneau`, et « fourchettes changées » sur une pull request qui modifie le fichier des fourchettes (Technical Plan, point 7).

   *Vérification :* `tests/outillage/test_garde.py` ; le canari `version-sans-signal`, attrapé chaque nuit ; un essai E7, où une pull request d'essai augmente `POLICY_VERSION`.
10. **Dans le dossier personnel, la construction quotidienne n'écrit que dans ses propres dossiers, dans ceux des parties jouées et dans ceux d'`uv`.** Une erreur de son code (dans la règle de conservation, par exemple) ne peut pas effacer ni modifier les autres fichiers du dossier personnel (Technical Plan, point 9).

    *Vérification :* à chaque lancement, une étape du service tente d'écrire un fichier témoin hors des dossiers permis et exige un refus ; `systemd-analyze --user verify` sur les unités installées, pour attraper une directive inconnue ; un test du contenu des unités ; un premier lancement réel sur le portable, avec un `construction.json` où toutes les étapes ont réussi, cité au compte rendu de M2.

## Non-Goals

- **Les autres domaines de l'observabilité.** Joueurs IA (MLflow) à M4, santé technique (télémétrie) à M5 (niveau 1, §9).
- **Le disjoncteur et l'arrêt d'urgence** d'un joueur IA : M5 (niveau 1, §9).
- **Grafana, Prometheus, ou toute autre pile d'observabilité.** Grafana n'arrive qu'avec un serveur qui tourne 24 h/24, et seulement pour la santé technique (niveau 1, §9, et alternative J du document de niveau 1, qui écarte une pile complète).
- **Une page d'accueil publiée sur Internet.** Elle est construite et lue sur le portable (niveau 1, §9bis).
- **L'historique public** tiré des événements de classe « public » : il sert le monde en ligne, à partir de M5.
- **Les migrations d'événements entre versions.** Avant M5, un changement incompatible fait monter la version, et les événements sont régénérés par rejeu (niveau 1, §7).
- **Une protection contre un code délibérément malveillant** (modèle de menace, Overview).
- **L'écran du client.** À la fin de M1, le propriétaire a jugé défavorablement le cadre « Prochaine étape », qui conseille au joueur son action suivante (objectif 18 de M1, [compte rendu de M1](../revues/2026-11-25-compte-rendu-m1/compte-rendu-m1.md), section 7), et a reporté la suite à donner à ce jugement (même compte rendu, section 10). Cette suite, et la conception d'un écran fait de cadres interchangeables, ne font pas partie de M2.
- **Les règles du jeu.** M2 ne change ni `step`, ni les réglages, ni `rules_version`.

## Open Questions

Ces questions sont tranchées à l'approbation (plan détaillé, point 2) ; le plan utilise les valeurs proposées.

- **Nom de `T_inactif`.** Le glossaire attend son nom définitif de ce document. Proposé : `idle_threshold_ticks`, valeur 10 000 ticks (Technical Plan, point 4).
- **Heure de la construction quotidienne.** Proposé : 06 h 00, heure locale, avec rattrapage au démarrage.
- **Dossiers hors du dépôt.** Proposés : `~/.local/share/fourx/` (clone dédié, page, parties générées, état, données GitHub), `~/.config/fourx/gh-token` (le jeton en lecture seule).

## Critical User Journeys (CUJs)

Le CUJ 5 reprend celui du niveau 1 ; le CUJ A est propre à ce document.

### CUJ 5 : le propriétaire vérifie la santé du projet (niveau 1, repris)

*   **Given :** la construction quotidienne a tourné depuis `main` dans les 48 dernières heures ; au moins une partie jouée a ses neuf segments (un par type d'événement, Technical Plan, points 2 et 3).
*   **When :** le propriétaire ouvre `index.html` dans son navigateur.
*   **Then :**
    - la section « économie et jeu » affiche un statut vert, orange ou rouge et une phrase qui en donne la cause ;
    - la section « avancement du projet » affiche un statut et sa cause, puis le jalon en cours, les pull requests ouvertes et les fusions des sept derniers jours ;
    - la section « parties jouées » liste les parties, sans statut, y compris celles qui sont en cours ou à régénérer ;
    - chaque métrique est un lien vers le notebook exporté qui la calcule, et ce notebook affiche le même chiffre ;
    - l'heure de construction et la place occupée sont écrites en tête de la page ; aucun bandeau n'apparaît.

### CUJ A : un changement déplace l'économie sans l'annoncer

*   **Given :** une pull request modifie le comportement des PNJ sans augmenter leur `policy_version`.
*   **When :** la CI tourne sur la pull request.
*   **Then :** la tâche `panneau` échoue ; son résumé montre, pour chaque grandeur, la valeur sur `main`, celle de la branche et l'écart ; la fusion est refusée tant que la tâche est rouge. Si l'auteur augmente une version pour faire réussir la tâche, le contrôle de garde signale la version changée (Technical Plan, point 7) : le propriétaire le voit avant de fusionner.

## Technical Plan (Architecture)

```text
  Portable : construction quotidienne (clone dédié de main)    CI GitHub (chaque pull request)
  +---------------------------------------------------+        +--------------------------------+
  | mise à jour du clone ; construction.json          |        | partie générée, code branche   |
  | partie générée : graine 1, 100 000 ticks, PNJ     |        | partie générée, code de main   |
  |        |                                          |        |        |               |       |
  |        v                                          |        |        v               v       |
  | parties-generees/<partie>/events/<type>.parquet   |        |   segments        segments     |
  | parties-generees/<partie>/invariants.jsonl        |        |        \_______  _______/      |
  |        v                                          |        |   5 grandeurs, code de main ;  |
  | tools : lecture (DuckDB), métriques, statuts <----+--+     |   invariants de la branche     |
  |        |       régénération, conservation         |  |     |   -> résumé de la tâche        |
  |        v                                          |  |     +--------------------------------+
  | page d'accueil statique                           |  |     contrôle de garde (depuis main) :
  |   économie et jeu | parties jouées | avancement   |  |     « version changée »,
  |   chaque métrique -> notebook marimo exporté      |  |     « fourchettes changées »
  |        ^                                          |  |
  |        | API GitHub (jeton en lecture seule)      |  +-- .worktrees/stable/runs/
  +---------------------------------------------------+        (parties jouées, lues et
                                                               régénérées, sans statut)
```

### 1. Décisions prises pour M2

Chaque décision a été prise ou acceptée par le propriétaire, en session. Les lettres des alternatives suivent l'ordre de rédaction, pas celui du tableau. La colonne « Origine » dit si elle vient d'un choix du propriétaire entre plusieurs options, d'une proposition de l'agent de code, ou du niveau 1 ; la colonne « Alternative » renvoie aux options écartées.

| Question | Décision | Origine | Date | Alternative |
| :-- | :-- | :-- | :-- | :-- |
| Modèle de menace | se protéger des erreurs, pas d'un code délibérément malveillant | choix du propriétaire | 2026-11-29 | X |
| Forme des événements dans Parquet | une table par type d'événement | choix du propriétaire | 2026-11-26 | A |
| Complétude des segments | un segment est un seul fichier d'un seul type, écrit sous un nom temporaire puis renommé | choix du propriétaire | 2026-11-26, maintenue le 2026-11-29 | B, C |
| Verrou de partie | un verrou de fichier exclusif tenu pendant toute la partie et toute régénération, partagé pendant une lecture | proposition de l'agent de code, acceptée | 2026-11-29 | AB |
| Noms des colonnes homonymes | un champ de la charge utile qui porte le nom d'un champ de l'enveloppe est préfixé par `payload_` | choix du propriétaire | 2026-11-29 | AA |
| Parties mesurées par la page | les parties générées donnent le statut ; les parties jouées sont affichées à part, sans statut | choix du propriétaire | 2026-11-26 | D |
| Découpage des segments | un segment par type et par partie, écrit à la fin de la partie | choix du propriétaire | 2026-11-26 | E |
| Métriques de l'économie | les six métriques du niveau 1, §9 | choix du propriétaire | 2026-11-26 | F |
| Règle d'échec de la tâche `panneau` | égalité exacte avec `main`, par fenêtre et sur la partie entière, sauf si une version change ; échec aussi si la partie de la branche viole un invariant (point 7) | choix du propriétaire ; invariants proposés par l'agent de code, acceptés | 2026-11-26 ; par fenêtre et invariants le 2026-11-29 | G |
| Comparaison impossible (`EVENT_SCHEMA_VERSION` changé) | la tâche `panneau` réussit en le disant ; le contrôle de garde signale la version changée | proposition de l'agent de code, acceptée | 2026-11-29 | Y |
| Grandeurs du panneau | cinq : masse monétaire, émission totale, destruction totale, inégalité, vitesse de circulation ; l'indice de prix et la part de l'argent inactif en sont exclus | choix du propriétaire | 2026-11-26, confirmée le 2026-11-27 | H |
| Parties générées | une seule : graine 1, 100 000 ticks, avec `PYTHONHASHSEED` fixé | choix du propriétaire ; `PYTHONHASHSEED` proposé par l'agent de code, accepté, sans alternative pesée | 2026-11-26 ; 2026-11-29 | I |
| Domaine « avancement du projet » | contrôles après fusion, lus sur les exécutions ; trois métriques (fraîcheur des contrôles de nuit, exécutions sans résultat net, âge du code de la construction) ; état illisible au rouge ; travail en cours sans statut | choix du propriétaire ; lecture par exécution et état illisible au rouge proposés par l'agent de code, acceptés | 2026-11-26 ; 2026-11-29 | J |
| Invariant non vérifiable | compté comme violé (rouge) | proposition de l'agent de code, acceptée | 2026-11-29 | AC |
| Âge de la page | date affichée, et bandeau orange au-delà de 48 h, calculé à l'ouverture | choix du propriétaire | 2026-11-26 | K |
| Écriture des segments | DuckDB, qui devient une dépendance du jeu | choix du propriétaire | 2026-11-26 | L |
| Code des parties générées | `tools` peut importer `clients` et `policies` : ADR 0008, proposée | choix du propriétaire | 2026-11-26, maintenue le 2026-11-27 | M |
| Panier de l'indice de prix | fixe : une unité de chaque minerai du jeu ; « non mesurable » tant qu'au moins un minerai n'a jamais été vendu | choix du propriétaire | 2026-11-27 | N |
| Fichier des fourchettes | non protégé : modifié dans une pull request de fonctionnalité ordinaire, signalé par une étiquette | choix du propriétaire ; étiquette proposée par l'agent de code, acceptée | 2026-11-27 ; étiquette le 2026-11-29 | O |
| Vérification des invariants | un vérificateur de `tools`, appelé à chaque tick de la partie générée | proposition de l'agent de code, acceptée | 2026-11-29 | P |
| Versions changées | signalées par le contrôle de garde (étiquette et liste en tête de la pull request) ; l'écart reste dans le résumé de la tâche `panneau` ; un numéro `PANEL_REVISION` pour les changements voulus sans version | choix du propriétaire | 2026-11-29 | Q |
| Conservation | les 7 dernières parties générées, entières ; jamais de suppression d'une partie jouée | choix du propriétaire | 2026-11-29 | R |
| Budget de stockage | 52 Mo par partie générée, soit 52 Mo par jour : la mesure de 35 Mo, plus 50 % de marge | proposition de l'agent de code, acceptée | 2026-11-29 | AD |
| Accès de la construction | un jeton limité à la lecture de ce seul dépôt, rangé hors du dépôt, sans repli ; écriture limitée à ses dossiers | choix du propriétaire | 2026-11-29 | S |
| Construction quotidienne | un minuteur systemd de l'utilisateur, avec rattrapage | proposition de l'agent de code, acceptée | 2026-11-29 | T |
| Lieu de la construction | un clone dédié de `main`, hors du dépôt de travail, récupéré anonymement en HTTPS | proposition de l'agent de code, acceptée | 2026-11-29 | U |
| Segments régénérés des parties jouées | dans le dossier de chaque partie, sous `.worktrees/stable/runs/`, que le service a en écriture | choix du propriétaire | 2026-11-29 | V |
| Juge de la tâche `panneau` | le code de `main` : la branche ne fait que jouer sa partie | choix du propriétaire | 2026-11-29 | W |
| Forme de la page | page statique et notebooks marimo exportés | niveau 1, §9 | — | — |

### 2. Les événements v1

- `EVENT_SCHEMA_VERSION` passe à 1. Les types d'événements, leurs champs et leurs classes de visibilité ne changent pas : seule la forme de stockage change, ce qui suffit à monter la version (niveau 1, §7 : « changement incompatible = montée de version »).
- **Une table par type.** Chacun des neuf types (`character_created`, `order_refused`, `departed`, `arrived`, `mining_started`, `mining_ended`, `sale`, `deposit_regenerated`, `ledger_entry_recorded`) a sa table. Ses colonnes sont, dans cet ordre :
  - les champs de l'*enveloppe*, communs à tous les événements (niveau 1, §6) : `tick`, `seq`, `event_schema_version`, `rules_version`, `actor_id`, `actor_kind`, `policy_id`, `policy_version`, `causation_id_actor_id`, `causation_id_tick`, `causation_id_number`, `visibility` ;
  - les champs de la *charge utile*, propres au type, à plat.
- **Dépliage des champs composés.** Un champ composé est remplacé par ses champs, préfixés par son nom :
  - un identifiant d'ordre (`OrderId` : `actor_id`, `tick`, `number`) donne trois colonnes, `<champ>_actor_id`, `<champ>_tick`, `<champ>_number`. C'est le cas de `causation_id` (enveloppe), de `order_id` (`order_refused`) et de `entry.cause` (écriture du registre). Seuls `causation_id` et `entry.cause` peuvent être absents ;
  - l'écriture du registre (`entry`, dans `ledger_entry_recorded`) donne `entry_debit_account_id`, `entry_credit_account_id`, `entry_amount`, `entry_reason`, `entry_cause_actor_id`, `entry_cause_tick`, `entry_cause_number`.
- **Champs homonymes** (décision du propriétaire, 2026-11-29) : un champ de la charge utile qui porte le nom d'un champ de l'enveloppe est préfixé par `payload_`. Dans la tranche 0, c'est le cas de `character_created`, qui a ses propres `actor_id` et `actor_kind` : ses colonnes sont `payload_actor_id`, `payload_actor_kind` et `ship_id`. Un test vérifie que les noms de colonnes de chaque table sont uniques.
- **Types des colonnes :** tous les entiers en entiers signés de 64 bits (niveau 1, §2) ; les énumérations en texte, par leur valeur ; un champ facultatif absent est laissé vide (valeur nulle), sur toutes ses colonnes.
- Les types `msgspec` restent la référence. La fonction `event_columns` de `schema/events.py` donne, pour chaque type, le nom de sa table et la liste ordonnée de ses colonnes et de leurs types, déduite des types `msgspec` par les règles de dépliage et de préfixe ci-dessus. L'écriture et la lecture s'en servent toutes les deux, et un test vérifie qu'un événement écrit puis relu est identique à l'original.

### 3. Les segments et leur complétude

- **Un segment** est un fichier Parquet qui contient tous les événements d'un type pour une partie : `<dossier de partie>/events/<type>.parquet`. Une partie fermée normalement a donc neuf segments.
- **Création du dossier et verrou :** le serveur crée le dossier de la partie sous un nom temporaire (`<horodatage>.init`), y prend un verrou exclusif sur `run.lock` (verrou de fichier du système), puis le renomme sous son nom définitif, avant d'y créer tout autre fichier (instantané, journal) ; il garde le verrou pendant toute la partie. La règle de conservation supprime les dossiers `.init` non verrouillés de plus d'un jour, laissés par un plantage. Une partie en cours n'est donc jamais visible sans verrou. Le verrou distingue une partie en cours d'une partie arrêtée sans fermeture (plantée) : ni l'une ni l'autre n'a de segments. Les dossiers `.init` sont ignorés par la lecture et la régénération.
- **Écriture :** pendant la partie, le serveur garde les événements en mémoire, rangés par type. À la fermeture de la partie (`Game.close`), pour chaque type, il :
  1. écrit le fichier avec DuckDB sous un nom temporaire (`<type>.parquet.tmp`) ; DuckDB écrit le Parquet seul, sans pyarrow (essai du 2026-11-29 avec la version fixée par `uv.lock`, Additional Resources) ;
  2. force l'écriture du fichier sur le disque (`fsync`) ;
  3. le renomme en `<type>.parquet` (`os.replace`) : sur un même disque sous Linux, ce renommage est *atomique*, c'est-à-dire que le fichier apparaît d'un coup, entier ou pas du tout ;
  4. force l'écriture du dossier `events/` sur le disque, pour qu'une coupure de courant ne laisse pas un segment visible mais incomplet.

  Un type sans événement donne un fichier vide, avec ses colonnes.
- **Lecture :** un seul module de `tools`, `tools/segments.py`, lit les segments, et seulement les fichiers `*.parquet`, jamais les `.tmp`. Une partie est *complète* (`complete(run_dir)`) si ses neuf fichiers sont présents et qu'elle n'est pas verrouillée ; le module ne lit que les parties complètes. Pendant une lecture, il tient le verrou de la partie en mode partagé (sans attendre) : une régénération, qui le veut exclusif, ne peut pas remplacer les fichiers en cours de lecture. Si un fichier est illisible, ou si sa colonne `event_schema_version` diffère de la version du code, il marque la partie « segments illisibles : à régénérer » sans interrompre la construction de la page.
- **Le niveau 1 et le segment.** Le niveau 1, §3, exige que « DuckDB ne lit jamais un segment d'événements incomplet » et renvoie le moyen au niveau 2 de M2, sans définir le segment. Ce document le définit comme un seul fichier : le renommage atomique respecte l'exigence à la lettre, sans ADR.
- **Limite acceptée** (décision du propriétaire) : les neuf fichiers d'une partie sont renommés l'un après l'autre. Un programme qui lirait la partie entre deux renommages verrait certains types seulement. La page, la tâche `panneau` et les notebooks passent tous par le module de lecture, qui exige une partie complète. Un notebook qui explore avec DuckDB reçoit une connexion ouverte par `connect(run_dir)`, du même module, sur les seuls segments d'une partie complète, avec le verrou partagé tenu tant que la connexion est ouverte.
- **Régénération :** une partie plantée ne laisse aucun segment visible, et une partie aux segments illisibles ne peut pas être lue. Dans les deux cas, ses segments se régénèrent en rejouant son journal (niveau 1, §3 : « les événements non publiés sont régénérés »), par la commande de régénération de `tools`, qui remplace les fichiers existants. La commande :
  - prend le verrou de la partie en mode exclusif, sans attendre, et le garde pendant toute sa durée ; elle saute le dossier si le verrou est déjà pris (partie en cours, lecture, ou autre régénération) ;
  - supprime les `.tmp` de ce seul dossier ;
  - refuse un journal dont la `rules_version` diffère de celle du code (niveau 1, §3 : rejouer « avec le code de la même `rules_version` ») ;
  - comme le serveur, ne touche qu'au dossier de sa partie : deux parties rangées dans le même dossier parent ne se gênent pas.
- **Parties de M1 :** leurs fichiers `events.jsonl` (v0) ne sont pas convertis. La même commande régénère leurs segments v1 à partir de leur journal, si leur `rules_version` est celle du code (niveau 1, §7).

### 4. Les métriques de l'économie

Les six métriques du niveau 1, §9.

- **Un seul chemin de calcul.** Pour les métriques, DuckDB ne sert qu'à lire les segments, dans le module de lecture (`read_events`), qui rend des objets `Event` triés par (`tick`, `seq`). Toutes les métriques sont des fonctions Python sur ces objets. `window_stats` (M1) est étendue, sans être recopiée.
- **Des entiers.** Les rapports sont exprimés en pour mille, par une seule division entière (`//`) finale sur des entiers positifs ou nuls : la comparaison exacte de la tâche `panneau` ne dépend d'aucun arrondi de nombre flottant.
- **Non mesurable.** Une métrique dont le dénominateur est nul (aucune masse, aucun portefeuille) est « non mesurable », comme l'indice de prix tant qu'un minerai n'a jamais été vendu : elle est affichée ainsi, sans fourchette ni statut.
- **Fenêtres et fin de partie.** Les métriques sont calculées par fenêtre de 10 000 ticks (les fenêtres de M1) et sur la partie entière. La *fin de partie* est la fin de la fenêtre du dernier événement : la durée réelle d'une partie est une métadonnée, hors des événements. Un nombre de fenêtres différent entre deux parties est un écart.
- **Le registre.** Le compte *débité* est celui que l'argent quitte, et le compte *crédité* celui qu'il rejoint (`LedgerEntry`, `schema/ledger.py`).
- **Les portefeuilles comptés** sont les portefeuilles personnels qui ont au moins une écriture : les événements n'annoncent pas l'ouverture d'un compte. Dans la tranche 0, les comptes d'émission et de destruction ont des identifiants fixes (`ISSUANCE_ACCOUNT_ID`, `DESTRUCTION_ACCOUNT_ID`), et tous les autres sont des portefeuilles personnels ; un test vérifie cette règle. Quand un autre type de compte apparaîtra, un événement devra annoncer l'ouverture de chaque compte avec son type (Future Improvements).
- **Les prix.** Dans la tranche 0, chaque station rachète chacun des deux minerais (`ore_a`, `ore_b`) à un prix fixe, écrit dans les réglages (`station_ore_prices`, [niveau 2 de M1](./niveau-2-m1-noyau.md), Technical Plan, point 2) : `ore_a` de 8 à 12, `ore_b` de 12 à 18 selon la station. Le panier de l'indice vient de ces réglages, et non de la partie : pour une partie dont la `rules_version` diffère de celle du code, l'indice est « non mesurable ».

| Métrique | Par fenêtre | Sur la partie entière |
| :-- | :-- | :-- |
| masse monétaire (en unités de monnaie du jeu) | émission cumulée moins destruction cumulée en fin de fenêtre (définition de `window_stats`) ; par l'invariant 2 (point 5), elle est égale à la somme des comptes de portefeuille, de corporation et de séquestre. Sa *croissance* sur la fenêtre est affichée à côté : c'est elle qui a une fourchette (point 6) | valeur en fin de partie |
| émission et destruction par motif | somme des écritures dont le compte débité est le compte d'émission, et de celles dont le compte crédité est le compte de destruction, par motif (`window_stats`) | totaux de la partie, par motif et tous motifs confondus |
| indice de prix | somme des prix moyens des minerais, rapportée à celle de la fenêtre de base, en pour mille. Base : première fenêtre où chaque minerai a au moins une vente. Prix moyen d'un minerai : paiements bruts (avant taxe) ÷ quantités, sur la dernière fenêtre où il s'est vendu. Formule exacte sous le tableau. Non mesurable tant qu'au moins un minerai n'a jamais été vendu | valeur de la dernière fenêtre |
| vitesse de circulation | argent sorti des portefeuilles pendant la fenêtre (écritures dont le compte débité est un portefeuille), rapporté à la masse monétaire de fin de fenêtre, en pour mille | argent sorti des portefeuilles sur toute la partie, rapporté à la masse de fin de partie |
| part de l'argent inactif | somme des soldes des portefeuilles sans aucune écriture depuis plus de `T_inactif` ticks, rapportée à la masse monétaire, en pour mille | valeur en fin de partie |
| inégalité des portefeuilles | coefficient de Gini des soldes en fin de fenêtre, en pour mille : 0 ‰ si tous les soldes sont égaux, et au plus `1000 × (n − 1) ÷ n` ‰ quand un seul des `n` portefeuilles détient tout (800 ‰ pour 5 portefeuilles). Formule sous le tableau | valeur en fin de partie |

- **Formule exacte de l'indice.** Pour chaque minerai `m` du panier, on note `Pₘ` et `qₘ` les paiements bruts et les quantités de la dernière fenêtre où il s'est vendu, `PBₘ` et `qbₘ` ceux de la fenêtre de base. On note `Qₘ` le produit des `q` des autres minerais, `QBₘ` le produit des `qb` des autres minerais, `Π q` le produit des `q` de tous les minerais, et `Π qb` celui des `qb`.
  L'indice vaut alors `1000 × Π qb × Σₘ (Pₘ × Qₘ) // (Π q × Σₘ (PBₘ × QBₘ))`, avec une seule division finale, pour que le résultat ne dépende d'aucun arrondi intermédiaire. Exemple de test : minerai A, 20 pour 1 unité (base : 10 pour 1 unité) ; minerai B, 15 pour 1 unité (base : 45 pour 3 unités) ; la somme des prix moyens vaut 35 contre 25, et l'indice 1 400 ‰.
- **Formule du Gini :** `Σᵢ Σⱼ abs(xᵢ − xⱼ) × 1000 // (2 × n × Σ x)`, sur les `n` portefeuilles comptés, de soldes `x`.
- **Indice non mesurable dans la tranche 0.** Sur la partie générée, seul l'`ore_b` se vend : l'indice y est toujours « non mesurable ». Il deviendra mesurable quand tous les minerais se vendront.
- **`T_inactif`** reçoit ici un nom proposé, définitif à l'approbation (Open Questions) : `idle_threshold_ticks`, avec la valeur de 10 000 ticks, la taille d'une fenêtre. De l'argent qui n'a pas bougé pendant toute une fenêtre est inactif. C'est un paramètre d'analyse, pas un réglage du jeu : il vit avec les fourchettes (point 6), hors de `tunables.toml`, et ne change pas `rules_version`.
- Une seule fonction par métrique. La page, les notebooks, la tâche `panneau` et le test de recalcul (objectif 3) l'appellent tous.
- **Mesures sur la partie générée** (graine 1, 100 000 ticks, 2026-11-26, par un script exploratoire hors dépôt) :
  - 1 814 événements, dont 318 écritures et 159 ventes, toutes d'`ore_b`, à un prix moyen de 12 à 15 par unité selon les fenêtres ;
  - masse monétaire de 415 800 (première fenêtre) à 3 824 217 (dernière fenêtre) ;
  - vitesse de circulation de 111 ‰ (première fenêtre) à 7 ‰ (dernière fenêtre), parce que l'argent s'accumule et que seule la taxe sort des portefeuilles ;
  - argent inactif : 0 ‰ sur chaque fenêtre ;
  - inégalité : de 7 ‰ à 32 ‰ sur 5 portefeuilles.

  Ces mesures sont provisoires : elles sont refaites par `python -m fourx.tools.metrics <dossier>` au plan détaillé, point 9, écrites au compte rendu de M2, et les fourchettes mesurées sont revues si elles diffèrent.

### 5. Les invariants de la partie générée

Les trois invariants du niveau 1, §4 :
1. la somme de tous les comptes vaut zéro (partie double) ;
2. la masse monétaire d'un tick est égale à celle du tick précédent, plus l'émission du tick, moins la destruction du tick ;
3. les biens se conservent : aucune quantité n'est négative, et le minerai extrait est égal au minerai stocké, plus le minerai transporté (en soute), plus le minerai vendu (termes du niveau 1, §4).

- **À la fin de M1,** `step` ne vérifie aucun invariant. Ils sont vérifiés dans les tests, par deux copies de la même logique : `verifier_invariants` dans `tests/scenarios/steps/steps_noyau.py`, et `tests/proprietes/test_proprietes.py`.
- **À M2,** un seul vérificateur de `tools`, `InvariantChecker`, vérifie les trois invariants. On le crée sur l'état initial de la partie ; à chaque tick, `check(before, after, events)` reçoit l'état avant et après le tick et les événements du tick, et rend les violations trouvées. Le vérificateur tient des totaux cumulés depuis le début de la partie. L'invariant 3 y est vérifié sur ces totaux, comme dans `verifier_invariants` : la soute initiale, plus le minerai des fins de minage, plus le minerai des minages en cours, est égale à la soute actuelle plus le minerai vendu ; le minerai extrait se lit ainsi dans les fins de minage et les minages en cours, pas dans la seule soute. Les deux copies de test appellent ce vérificateur à la place de leur propre logique.
- **Accès aux états de chaque tick.** `Game` reçoit une fonction de rappel facultative, `on_tick(before, after, events)`, appelée à chaque tick avec l'état avant, l'état après et les événements du tick. La partie générée s'en sert pour appeler le vérificateur, et écrit les violations (invariant, tick, détail) dans `invariants.jsonl`, dans le dossier de la partie ; le fichier est vide s'il n'y en a pas, et il n'est écrit qu'à la fin de la partie.
- **Pourquoi :** la tâche `panneau` vérifie ainsi les invariants de la partie de la branche avant la fusion (point 7), et la partie générée de chaque jour vérifie le code de `main` du jour.
- **Invariant non vérifiable :** si `invariants.jsonl` manque, ou si la partie générée n'est pas complète, les invariants n'ont pas pu être vérifiés ; la page les compte comme violés (rouge). C'est l'interprétation retenue de la règle du niveau 1, §9.
- **Pas de vérification à partir des seuls événements.** Le registre refuse déjà un montant nul ou négatif, et une écriture dont le compte débité est aussi le compte crédité (`post`, `core/ledger.py`) ; et la somme des soldes reconstitués à partir des écritures vaut toujours zéro, puisque chaque écriture débite et crédite le même montant. Vérifiées à partir des événements, ces règles ne pourraient jamais échouer.

### 6. Les fourchettes

Chaque métrique mesurable de l'économie a une *fourchette de métrique* par fenêtre ; les trois métriques de l'avancement ont la leur, sans fenêtre (point 8). Toutes vivent dans `src/fourx/tools/ranges.py` (et non dans `tunables.toml`), extrémités incluses. Ce sens du mot diffère des fourchettes de génération du monde de l'ADR 0004, qui sont des réglages. Les fourchettes de l'économie sont dérivées de la partie générée (graine 1, ses PNJ, les réglages), selon la méthode de M1 : par raisonnement quand c'est possible, sinon par mesure avec une marge écrite. `ranges.py` n'importe que les réglages et les types. Une fourchette calculée à partir des réglages change avec eux : ce changement passe par `RULES_REVISION`, donc par l'étiquette « version changée » (point 7).

- **Masse monétaire et émission :** les fourchettes de M1 ([niveau 2 de M1](./niveau-2-m1-noyau.md), plan détaillé, point 27 ; fichier `tests/economie/bornes.py`), reprises sans changement. Celle de la masse porte sur sa *croissance* par fenêtre, de 0 à l'émission maximale `emission_max` de M1, et non sur sa valeur, qui croît sans plafond. Celle de l'émission porte sur l'émission d'une fenêtre dont le motif est la vente de minerai (`ORE_SALE`), au-dessus de 0 et jusqu'à `emission_max`. Un test, créé au plan détaillé, point 10, et protégé au plan détaillé, point 12, vérifie qu'elles restent égales à celles de `tests/economie/bornes.py`.
- **Destruction :** M1 n'a pas de fourchette mais une règle : la destruction d'une fenêtre est égale à la somme des taxes des ventes de la fenêtre. M2 la reprend comme une métrique, l'*écart entre la destruction et les taxes* d'une fenêtre, de fourchette 0 à 0 : la règle violée est ainsi une métrique hors fourchette, au sens du niveau 1, §9.
- **Indice de prix :** la somme des prix moyens d'une fenêtre est comprise entre la somme des prix minimaux des stations et celle des prix maximaux. La fourchette va donc de `1000 × Σ prix minimaux ÷ Σ prix maximaux` à `1000 × Σ prix maximaux ÷ Σ prix minimaux`, les sommes portant sur les minerais du panier. Réglages actuels : somme des prix minimaux 8 + 12 = 20, somme des prix maximaux 12 + 18 = 30, donc de 1000 × 20 ÷ 30 = 666 ‰ à 1000 × 30 ÷ 20 = 1 500 ‰. Sans objet tant qu'il est non mesurable.
- **Vitesse de circulation :** de 0 au plus grand rapport `1000 × t ÷ (q × p − t)`, pris sur les prix `p` des stations et sur les quantités `q` de 1 à la capacité de la soute (`cargo_capacity`), avec `t = ⌈q × p × tax_rate_bp ÷ 10 000⌉`.
  - `⌈ ⌉` désigne l'arrondi vers le haut, comme le fait `step` (`mul_div_ceil`) ; la taxe est exprimée en points de base (1 000 points = 10 %).
  - Raison : la taxe est le seul flux qui sort des portefeuilles dans la tranche 0, et la masse de fin de fenêtre contient au moins les paiements nets de taxe de la fenêtre ; la vitesse est donc au plus le plus grand rapport taxe ÷ paiement net d'une seule vente.
  - Réglages actuels (`tax_rate_bp` = 1000) : 200 ‰, atteint pour une vente d'une unité à 12 (taxe 2, net 10). `ranges.py` calcule cette borne à partir des réglages.
- **Part de l'argent inactif :** de 0 à 100 ‰. Mesurée : 0 ‰. Elle détecte un PNJ qui s'arrête après avoir vendu, tant que la part de son solde dans la masse reste au-dessus de 100 ‰ ; comme la masse croît, cette part baisse avec le temps. Elle ne détecte pas un PNJ qui n'a jamais vendu, dont le portefeuille n'a aucune écriture (Risks & Mitigations).
- **Inégalité :** de 0 à 100 ‰. Mesurée : de 7 à 32 ‰ ; marge d'un facteur 3 environ.

`ranges.py` n'est pas un chemin protégé (décision du propriétaire, 2026-11-27) : une fourchette se modifie dans une pull request de fonctionnalité ordinaire. Le contrôle de garde pose alors l'étiquette « fourchettes changées » (point 7), et l'agent de code met en tête du résumé de la pull request la liste des fourchettes changées, avec l'ancienne et la nouvelle valeur.

### 7. Le panneau de métriques en CI

- **Les cinq grandeurs.** Une *grandeur du panneau* est une métrique comparée entre la branche et `main` : masse monétaire, émission totale, destruction totale, inégalité et vitesse de circulation, chacune par fenêtre et sur la partie entière. Deux métriques de la page en sont exclues : l'indice de prix, non mesurable dans la tranche 0, et la part de l'argent inactif, nulle sur la partie générée. Toutes deux restent sur la page (décision du propriétaire, confirmée le 2026-11-27).
- **Les deux versions du code comparées.** Côté branche, la tête de la pull request (`pull_request.head.sha`) ; côté `main`, le commit de base de la pull request (`pull_request.base.sha`). Le contrôle de garde compare les mêmes deux commits, pour que la tâche et le contrôle voient les mêmes versions.
- **La tâche `panneau`** de `ci.yml` ne tourne que sur les pull requests, pas après un push vers `main`, avec une durée maximale de 10 minutes et `PYTHONHASHSEED` fixé à 0 (point 12). Le code de `main` est récupéré dans un dossier à part, avec son propre environnement Python :
  1. elle joue la partie générée (point 12) avec le code de la branche (`python -m fourx.tools.panel jouer <dossier>`) ;
  2. elle joue la même partie avec le code de `main`, par la même commande lancée dans le dossier de `main` ;
  3. **avec le code de `main`**, elle lit les segments et les fichiers `invariants.jsonl` des deux parties, calcule les cinq grandeurs et décide (`python -m fourx.tools.panel comparer …`) ;
  4. elle écrit le *panneau* dans le résumé de la tâche : un tableau de la partie entière (grandeur, `main`, branche, écart), puis les seules fenêtres en écart, puis les violations d'invariants de la branche s'il y en a ;
  5. elle échoue si la partie de la branche viole un invariant (ou si son `invariants.jsonl` manque), quelles que soient les versions ;
  6. elle échoue si une grandeur diffère, sur une fenêtre ou sur la partie entière, et qu'aucune version n'a changé entre `main` et la branche ; si une version a changé, elle affiche l'écart et réussit ;
  7. si `EVENT_SCHEMA_VERSION` a changé et que le code de `main` ne sait pas lire les segments de la branche, elle écrit que la comparaison est impossible et réussit ; le contrôle de garde signale la version changée. Toute autre erreur de lecture la fait échouer.
- **Ce que garantit le juge.** Comme le code de `main` juge, une erreur dans le code de la branche (dans `tools/panel.py` ou les métriques) n'altère pas le verdict, et une correction d'une métrique n'entre en vigueur qu'une fois fusionnée. Les deux parties sont jouées dans la même tâche : ce n'est pas une protection contre un code de branche délibérément conçu pour tromper le juge (modèle de menace, Overview).
- **Les versions.** La tâche lit quatre constantes dans le texte du code des deux versions, sans l'exécuter : `RULES_REVISION` (`core/version.py`, qui entre dans `rules_version`), `POLICY_VERSION` (`policies/scripted_miner.py`), `EVENT_SCHEMA_VERSION` (`schema/events.py`) et `PANEL_REVISION` (`tools/generated_game.py`). Une seule fonction de lecture, partagée avec le contrôle de garde, accepte une ligne de la forme `NOM = <entier>` ou `NOM: int = <entier>` (la forme que lit déjà le contrôle de garde pour `RULES_REVISION`), et échoue si une constante est introuvable.
- **Un changement voulu sans version.** Un changement de l'hôte des PNJ, du serveur (la séquence dans laquelle il soumet les ordres à `step`) ou de l'assemblage de la partie générée peut déplacer les grandeurs sans qu'aucune de ces versions ne couvre ce changement. L'auteur augmente alors `PANEL_REVISION` de un.
- **Signal du contrôle de garde** (objectif 9). Le contrôle de garde est lancé depuis le code de `main`, sans exécuter la branche, comme à M0. Il lit les quatre constantes par la même fonction que la tâche, et n'écrit dans la description que leurs valeurs entières, jamais un texte venu de la branche.
  - Si l'une a changé, il pose l'étiquette « version changée » et écrit en tête de la description la liste des versions changées, avec un renvoi au résumé de la tâche `panneau`, qui montre l'écart. Il n'écrit pas l'écart lui-même : celui-ci est produit par une autre tâche, qui finit après le contrôle de garde.
  - Si `src/fourx/tools/ranges.py` a changé, il pose l'étiquette « fourchettes changées ».
- **Deux canaris** de la suite de nuit vérifient ces mécanismes. `metrique-sans-version` change le comportement des PNJ sans changer de version : la tâche `panneau` doit échouer. `version-sans-signal` augmente `POLICY_VERSION` : la commande `versions` de `canaris.py`, qui lance le signal des versions du contrôle de garde sur la base et sur le clone modifié, doit le signaler. Si le signal cesse de fonctionner, ce canari échoue la nuit suivante.
- La tâche écrit dans son résumé, pas dans un commentaire : aucune permission d'écriture n'est nécessaire.
- **Devenir obligatoire.** À la fin de M1, la liste des contrôles obligatoires compte 12 contrôles, dont `rejeu` (le rejeu de la partie générée) et `tests-outillage` (les tests de l'outillage). Elle est tenue à trois endroits :
  - `.github/protection-main.json`, le fichier de référence ;
  - la tâche `protection` de `nuit.yml`, qui compare chaque nuit la protection réelle à ce fichier ;
  - la copie `REFERENCE_PROTECTION` du hook Claude Code (`.claude/hooks/garde_commandes.py`), que le hook compare à ce même fichier.

  Passer à 13 contrôles demande de modifier `.github/protection-main.json` et `.claude/hooks/garde_commandes.py` dans la même pull request protégée ; `nuit.yml` ne change pas. Le propriétaire modifie lui-même la copie du hook, car il est seul à éditer `.claude/`. La durée de la tâche est mesurée en CI dans cette même pull request : si elle dépasse 5 minutes, la tâche `panneau` n'est pas ajoutée aux contrôles obligatoires et le choix des parties générées est revu. Sinon, le propriétaire applique la protection ; l'agent de code ne la modifie jamais (CLAUDE.md).

### 8. La page d'accueil

- **Production :** une commande de `tools` écrit un dossier statique : `index.html`, et un notebook marimo exporté en HTML par section (trois : `notebooks/economie.py`, `notebooks/parties.py`, `notebooks/avancement.py`). Chaque notebook reçoit ses entrées en paramètres : les dossiers de parties, ou, pour l'avancement, le fichier `github.json` des données GitHub déjà lues pour la page. L'export contient les sorties calculées (Additional Resources). Chaque métrique de la page est un lien vers le notebook qui la calcule, avec la même fonction (Technical Plan, point 4). Les notebooks n'appellent que des fonctions de `tools` ; ils vivent hors du paquet, et un test vérifie qu'ils n'importent rien d'autre du projet.
- **Métadonnées,** lues hors des événements et donc hors de l'objectif 3 et de la règle de l'objectif 4 sur les notebooks : pour une partie, la date (nom horodaté du dossier), la graine (instantané) et la durée en ticks (dernier tick du journal) ; pour la page, l'heure de construction et la place occupée.
- **Textes affichés.** Toute chaîne qui n'est pas écrite dans le code de la page est *échappée*, c'est-à-dire transformée pour s'afficher comme du texte sans être interprétée comme du HTML ou un script : titres de pull request (écrits par n'importe qui sur un dépôt public), causes d'échec lues dans `construction.json` (messages d'erreur, sortie de `git`), chemins. Le notebook d'avancement affiche les textes venus de GitHub en texte brut, jamais en Markdown.
- **Section « économie et jeu » (avec statut) :** la dernière partie générée.
  - rouge si `invariants.jsonl` contient une violation, ou si les invariants n'ont pas pu être vérifiés (point 5), ou si la construction a échoué en jouant la partie générée (point 9). La cause est écrite : invariant et tick, « partie générée incomplète » ou « construction en échec » ;
  - orange si une métrique mesurable sort de sa fourchette sur une fenêtre (l'écart entre la destruction et les taxes compris) ;
  - vert sinon. Les contrôles de nuit ne comptent pas ici : le niveau 1, §9, les rattache à l'avancement du projet.
- **Section « parties jouées » (sans statut) :** pour chaque partie de `.worktrees/stable/runs/`, ses métadonnées et les six métriques sur la partie entière. Une partie incomplète est marquée « en cours » (verrou pris), « segments absents : à régénérer », « segments illisibles : à régénérer » ou « régénération impossible : `rules_version` différente ».
- **Section « avancement du projet » :**
  - le statut se lit sur l'*exécution* (le passage complet d'un fichier de CI, `ci.yml` ou `nuit.yml`, sur GitHub Actions), pas sur chaque tâche : pour `nuit.yml`, les exécutions terminées sur la branche `main` ; pour `ci.yml`, l'exécution du dernier commit de `main`, dont les tâches réservées aux pull requests, sautées par GitHub après un push vers `main`, ne comptent pas ;
  - le *résultat net* d'un fichier de CI est celui de sa dernière exécution terminée qui a réussi ou échoué (`success`, `failure`, `timed_out` (durée dépassée), `startup_failure` (échec au démarrage)) ; les exécutions plus récentes sans résultat net (annulées, par exemple) sont comptées à part et ne masquent pas un échec ;
  - rouge si un résultat net est `failure`, `timed_out` ou `startup_failure` : c'est un contrôle après fusion en échec ;
  - rouge aussi si l'état des contrôles après fusion ne peut pas être lu, avec sa cause : « jeton expiré » (une réponse « non autorisé », code 401), « réseau injoignable » ou « API GitHub en erreur ». Comme un invariant non vérifiable (point 5), un contrôle illisible compte comme en échec ;
  - orange si l'une de ses trois métriques sort de sa fourchette : *fraîcheur des contrôles de nuit* (âge de la dernière exécution terminée de `nuit.yml`, de 0 à 48 h) ; *exécutions sans résultat net* depuis le dernier résultat net (aucune tolérée) ; *âge du code de la construction* (temps écoulé depuis la dernière mise à jour réussie du clone de construction, lu dans `construction.json`, de 0 à 48 h) ;
  - vert sinon : les résultats nets sont `success`, et aucune métrique ne sort de sa fourchette ; une exécution en cours fait lire l'exécution terminée précédente ;
  - sans statut : le jalon en cours (lu dans `docs/feuille-de-route.md`), les pull requests ouvertes (âge, état des contrôles), et les fusions des sept derniers jours ;
  - **jeton :** la date d'expiration du jeton est lue dans les réponses de l'API (en-tête `github-authentication-token-expiration`) ; la page affiche une alerte sept jours avant l'échéance.
- **Relancer :** quand une section n'est pas verte, la page affiche la commande qui relance la construction (`systemctl --user start fourx-accueil.service`).
- **Âge de la page :** l'heure de construction est écrite en tête de la page. Un script dans la page la compare à l'heure d'ouverture et affiche, au-delà de 48 h, un bandeau orange « Données de plus de 48 h ». Les statuts des domaines ne changent pas.
- **Place occupée :** écrite en tête de la page, sans statut, pour les parties générées et pour les parties jouées (point 11). Si la dernière partie générée dépasse 52 Mo, la page écrit « budget dépassé » à côté.
- **Configuration installée :** `make installer-accueil` complète un modèle des unités avec les chemins de la machine. Si les unités installées diffèrent du modèle du clone complété des mêmes chemins (point 9), la page l'écrit en tête : « configuration de la construction à réinstaller ».

### 9. La construction quotidienne

- **Unités systemd.** La construction est lancée par systemd, le gestionnaire de services de Linux, à partir de deux fichiers de configuration (des *unités*) : le *service*, qui dit quoi lancer, et le *minuteur*, qui dit quand le lancer. Le minuteur lance le service une fois par jour, à l'heure fixée par la question ouverte (proposée : 06 h 00), avec rattrapage au démarrage si le portable était éteint à l'heure prévue (`Persistent=true`). Les deux fichiers vivent dans le dépôt. Le propriétaire les installe une fois, par copie, avec `make installer-accueil` lancé depuis la version stable (`.worktrees/stable`, une copie de `main`), et non par un lien qui suivrait la branche ouverte dans le dépôt de travail. `make installer-accueil` relève les chemins propres à la machine (dépôt de travail, `uv`, interpréteur Python du projet) et les écrit dans les unités installées.
- **Clone dédié.** La construction ne touche pas au dépôt de travail : une erreur ne peut pas l'abîmer. Elle tient son propre clone dans `~/.local/share/fourx/depot/`, récupéré **anonymement en HTTPS** (`https://github.com/EZPK/4X.git`, dépôt public), sans invite (`GIT_TERMINAL_PROMPT=0`) et sans aucun mot de passe ni clé enregistrés pour git. Le service, dans cet ordre :
  1. prend le verrou de construction (`~/.local/share/fourx/construction.lock`) sans attendre : une seconde construction lancée en même temps s'arrête ;
  2. tente d'écrire un fichier témoin hors des dossiers permis, et note dans `construction.json` que l'écriture a bien été refusée ; si elle ne l'est pas, la construction s'arrête en échec ;
  3. met à jour le clone : `git clone` s'il n'existe pas, sinon récupération de `main`, puis remise du clone exactement sur ce commit, avec suppression de tout fichier ajouté, sauf l'environnement Python (`checkout --force --detach`, `clean -fdx -e .venv`) ; il s'arrête s'il reste dans le clone un fichier modifié ;
  4. lance `make -C ~/.local/share/fourx/depot accueil`.

  Le code exécuté est celui de `main` : ni le `Makefile` du dépôt de travail, ni une modification locale.
- **Réseau au démarrage.** Au rattrapage du démarrage, le réseau n'est souvent pas encore connecté. La mise à jour du clone et la lecture de GitHub font donc de nouveaux essais, avec un délai croissant, pendant 10 minutes au plus, avant de déclarer l'échec ; la cause écrite distingue « réseau injoignable » d'une panne durable (« jeton expiré »).
- **Étapes de `make accueil` :** installer les dépendances avec le groupe `notebooks` (marimo) ; jouer la partie générée dans `~/.local/share/fourx/parties-generees/`, avec `PYTHONHASHSEED` fixé à 0 ; régénérer les parties jouées incomplètes ou aux segments illisibles, non verrouillées, dont la `rules_version` est celle du code, dans leur propre dossier sous `.worktrees/stable/runs/` (décision du propriétaire, 2026-11-29) ; appliquer la règle de conservation (point 11) ; lire GitHub et écrire `github.json` ; écrire la page dans `~/.local/share/fourx/accueil/`.
- **Échec d'une étape.** Chaque étape écrit son résultat dans un fichier d'état (`construction.json`). L'écriture de la page s'exécute toujours, même après l'échec d'une étape précédente, et la page affiche l'échec (point 8). Si la mise à jour du clone échoue, le service écrit quand même la page avec le code déjà présent. Si le code du projet ne peut pas tourner du tout (installation des dépendances en échec), un script de secours, en Python de la bibliothèque standard seulement (`outils/accueil_secours.py`), lancé par systemd en cas d'échec du service (`OnFailure=`), écrit un `index.html` rouge « construction en échec », avec la cause lue dans `construction.json`, échappée. Ce script tourne avec les mêmes limites d'écriture que le service ; il n'écrit que dans `~/.local/share/fourx/accueil/`.
- **Accès à GitHub.** La construction lit l'API GitHub avec un jeton dont les droits sont limités à la lecture de ce seul dépôt (contenu, actions, pull requests, métadonnées), que le propriétaire crée une fois, en notant sa date d'expiration, et range hors du dépôt (`~/.config/fourx/gh-token`, lisible par le seul propriétaire : droits 600). Le jeton n'est passé, par `GH_TOKEN`, qu'à l'étape qui lit GitHub, avec `GH_CONFIG_DIR` pointant vers un dossier vide. Une erreur du code ne peut donc pas agir sur le dépôt avec l'authentification habituelle de `gh` (l'outil de GitHub en ligne de commande, connecté avec tous les droits du propriétaire).
- **Écriture limitée.** Pour qu'une erreur (dans la règle de conservation, par exemple) ne puisse pas effacer d'autres fichiers du dossier personnel, le service met le dossier personnel en lecture seule (`ProtectHome=read-only`) et n'autorise l'écriture que dans `~/.local/share/fourx/`, le cache d'`uv` (`~/.cache/uv`) et ses versions de Python (`~/.local/share/uv/python`), et `.worktrees/stable/runs/` (pour régénérer les parties jouées). Les chemins qui peuvent manquer (`.worktrees/stable/runs/`, si le propriétaire n'a jamais joué) sont marqués facultatifs (préfixe `-`), pour que le service démarre quand même. Le service a accès en lecture à `uv` (`~/.local/bin/uv`) et à l'interpréteur Python 3.15.2 du projet, installé sur le portable par l'outil `mise`, qui gère les versions de Python. Ce n'est pas un bac à sable contre un code malveillant (modèle de menace, Overview).
- **Vérification.** L'étape du fichier témoin (ci-dessus) vérifie à chaque lancement que l'écriture est bien limitée ; `systemd-analyze --user verify` signale à l'installation une directive que systemd ne reconnaîtrait pas. Avant la livraison, un premier lancement réel (`systemctl --user start fourx-accueil.service`) doit donner un `construction.json` où toutes les étapes ont réussi ; il est cité au compte rendu de M2.
- La construction ne pousse rien et ne modifie aucun réglage du dépôt.

### 10. Ce qui change dans les paquets

- `schema` : version 1, et `event_columns` (point 2).
- `server` : l'écriture des segments remplace l'écriture JSONL ; la création du dossier sous un nom temporaire et le verrou de partie ; la fonction de rappel `on_tick` (point 5).
- `tools` : lecture et régénération des segments, métriques, vérificateur d'invariants, fourchettes, partie générée et `PANEL_REVISION`, panneau, page, données GitHub, conservation, lecture des constantes de version. Il peut importer `clients` et `policies` si l'ADR 0008 est acceptée : le *contrat d'imports* de `tools` (la règle, vérifiée en CI, qui dit quels paquets il peut importer) et le §1 du niveau 1 changent alors. `creer_pnj` passe de `fourx/__main__.py` à `tools`, et le lanceur l'importe de là : `tools` n'importe pas le lanceur, ce qui créerait un cycle d'imports.
- `core`, `policies`, `clients` : aucun changement. `rules_version` ne change pas.
- Hors du paquet : les trois notebooks (`notebooks/`) et le script de secours (`outils/accueil_secours.py`).
- Dépendances : DuckDB passe du groupe `notebooks` aux dépendances du jeu ; marimo reste dans le groupe `notebooks`.

### 11. Le stockage et la conservation

- **Mesures** (2026-11-29, portable) : le dossier d'une partie générée pèse 34 897 801 octets, soit environ 35 Mo, dont 34 340 864 pour le journal des ordres (`orders.sqlite`, une ligne par tick) et 556 039 pour les événements v0. La taille des segments v1 est mesurée au plan détaillé, point 7, et écrite au compte rendu de M2. Une partie jouée d'une heure (environ 1 200 ticks à 3 s par tick) en ferait environ 0,4 Mo (estimation, extrapolée de la mesure).
- **Budget et lecture du niveau 1.** Le niveau 1 demande un budget de volume d'événements par jour, avec une politique de conservation du journal, des instantanés et des segments. Le budget est de **52 Mo par partie générée, soit 52 Mo par jour** (une partie par jour) : la mesure de 35 Mo, plus 50 % de marge. Il englobe les événements (les segments v1, dont la taille est mesurée au plan détaillé, point 7) avec le journal et l'instantané, parce que la conservation porte sur les trois et que le journal en fait l'essentiel. Les parties jouées ne sont pas comptées : leur volume dépend du temps de jeu du propriétaire, pas de la construction ; leur place est affichée à part.
- **Conservation** (décision du propriétaire, 2026-11-29) : la construction garde les 7 dernières parties générées, entières (journal, instantané, segments, `invariants.jsonl`), soit environ 245 Mo, et supprime les plus anciennes. Elle supprime aussi les dossiers `.init` non verrouillés de plus d'un jour (point 3). Elle ne supprime jamais une partie jouée. En CI, les dossiers disparaissent avec la machine.
- **Au-delà du budget :** si une partie générée dépasse 52 Mo, la page écrit « budget dépassé » (point 8), et le propriétaire décide, avec l'agent de code, de revoir le budget ou la règle.

### 12. La partie générée

- **Ce que c'est :** la partie de référence de M1, rejouée par ses PNJ : la graine 1, le monde qu'elle génère et les réglages de `tunables.toml`, les `npc_count` PNJ de ce monde (créés par `creer_pnj`), chacun piloté par l'hôte des PNJ (`NpcHost`, paquet `clients`) avec la politique `scripted_miner` (paquet `policies`), à travers le serveur sans horloge (les ticks s'enchaînent sans attendre la période de 3 s), pendant 100 000 ticks.
- **Fonction :** `play(runs_dir, tunables, seed=1, ticks=100_000)` de `tools/generated_game.py`, possible si l'ADR 0008 est acceptée. Elle crée un dossier de partie horodaté dans `runs_dir` (avec ses neuf segments à la fermeture), appelle le vérificateur d'invariants à chaque tick par `on_tick` (point 5) et écrit `invariants.jsonl` à la fin.
- **Déterminisme :** la règle d'égalité exacte de la tâche `panneau` suppose que la partie générée donne les mêmes résultats d'un lancement à l'autre. Les invariants de déterminisme du projet ne couvrent que `core` ; la partie passe aussi par `server`, `clients` et `policies`. Elle est donc toujours jouée avec `PYTHONHASHSEED` fixé à 0. `PYTHONHASHSEED` est la valeur qui fixe l'ordre dans lequel Python parcourt certains ensembles de textes ; fixée, elle rend cet ordre identique d'un lancement à l'autre. Un test joue une partie générée courte (10 000 ticks) sous deux valeurs de `PYTHONHASHSEED` et compare ses grandeurs.
- **Révision :** `PANEL_REVISION`, dans le même module, augmente quand un changement voulu modifie la partie sans qu'une autre version le couvre (point 7).
- **Appelants :** la tâche `panneau` (`panel jouer`), la construction quotidienne (`make accueil`) et `tests/rejeu/partie_reference.py`, qui l'appelle au lieu de la refaire : il n'en existe qu'une définition.

### 13. Les identifiants fixés par M2

| Terme | Identifiant | Module ou fichier | Forme |
| :-- | :-- | :-- | :-- |
| colonnes d'un type d'événement | `event_columns` | `schema/events.py` | nom de la table, colonnes ordonnées et leurs types DuckDB, pour chaque type |
| préfixe des champs homonymes | `payload_` | `schema/events.py` | devant un champ de la charge utile qui porte le nom d'un champ de l'enveloppe |
| lecture des événements d'une partie | `read_events` | `tools/segments.py` | `read_events(run_dir) -> tuple[Event, ...]`, triés par (`tick`, `seq`), sous verrou partagé |
| lecture des constantes de version | `read_version_constant` | `tools/versions.py` | `read_version_constant(path, name) -> int`, partagée avec le contrôle de garde |
| partie complète | `complete` | `tools/segments.py` | `complete(run_dir) -> bool` : neuf fichiers présents et partie non verrouillée |
| connexion d'exploration | `connect` | `tools/segments.py` | `connect(run_dir)` : connexion DuckDB sur les segments d'une partie complète, verrou partagé tenu tant qu'elle est ouverte |
| régénération des segments | `fourx.tools.segments` | `tools/segments.py` | `python -m fourx.tools.segments regenerer <dossier>` |
| métriques d'une partie | `fourx.tools.metrics` | `tools/metrics.py` | `python -m fourx.tools.metrics <dossier>` |
| vérificateur d'invariants | `InvariantChecker` | `tools/invariants.py` | `InvariantChecker(initial)` ; `check(before, after, events) -> tuple[Violation, ...]` |
| violation d'invariant | `Violation` | `tools/invariants.py` | invariant, tick, détail |
| rappel de chaque tick | `on_tick` | `server/game.py` | paramètre facultatif de `Game` : `on_tick(before, after, events)` |
| seuil d'inactivité (`T_inactif`) | `idle_threshold_ticks` | `tools/ranges.py` | entier, 10 000 (proposé) |
| fourchettes de métrique | `ranges` | `tools/ranges.py` | module ; extrémités incluses |
| partie générée | `play` | `tools/generated_game.py` | `play(runs_dir, tunables, seed=1, ticks=100_000)` |
| révision du panneau | `PANEL_REVISION` | `tools/generated_game.py` | entier, 1 au départ |
| création des PNJ | `creer_pnj` | `tools/generated_game.py` | déplacée depuis `fourx/__main__.py`, sans être renommée |
| panneau | `fourx.tools.panel` | `tools/panel.py` | `jouer <dossier>` ; `comparer <dossier main> <dossier branche> <code main> <code branche>`, lancé avec le code de `main` |
| page d'accueil | `fourx.tools.homepage` | `tools/homepage.py` | `--sortie … --partie-generee … --parties … --github …` |
| données GitHub | `fourx.tools.github_status` | `tools/github_status.py` | écrit `github.json` |
| fichier des données GitHub | `github.json` | `~/.local/share/fourx/` | lu par la page et par le notebook d'avancement |
| conservation | `fourx.tools.retention` | `tools/retention.py` | règle du point 11 |
| notebooks | `economie.py`, `parties.py`, `avancement.py` | `notebooks/` | un par section de la page |
| script de secours | `accueil_secours.py` | `outils/` | bibliothèque standard seulement |
| tâche obligatoire | `panneau` | `.github/workflows/ci.yml` | 13e contrôle obligatoire |
| étiquettes | « version changée », « fourchettes changées » | `.github/scripts/garde.py` | posées par le contrôle de garde |
| canaris | `metrique-sans-version`, `version-sans-signal` | `.github/canaris/` | commandes attendues de `canaris.py` : `panneau`, `versions` |
| unités systemd | `fourx-accueil.service`, `fourx-accueil.timer` | `outils/systemd/` | installées par copie ; minuteur à 06 h 00 (proposé) |
| cibles `make` | `accueil`, `installer-accueil` | `Makefile` | construction ; installation des unités |
| dossiers de la construction | `depot/`, `parties-generees/`, `accueil/` | `~/.local/share/fourx/` | clone dédié, parties générées, page (proposés) |
| jeton de la construction | `gh-token` | `~/.config/fourx/` | lecture seule de ce seul dépôt, droits 600 (proposé) |
| tests protégés | `tests/observabilite/` | dépôt | protégé au plan détaillé, point 12 |
| verrou de partie | `run.lock` | dossier de partie | verrou exclusif |
| dossier de partie en création | `<horodatage>.init` | dossier des parties | renommé une fois le verrou pris |
| verrou de construction | `construction.lock` | `~/.local/share/fourx/` | verrou exclusif |
| violations d'invariants | `invariants.jsonl` | dossier de partie | une ligne par violation, vide sinon |
| état de la construction | `construction.json` | `~/.local/share/fourx/` | résultat de chaque étape |

## Alternatives Considered

Chaque choix du Technical Plan, point 1, qui a des options pesées a été présenté au propriétaire avec ses options écartées, leurs avantages et leurs inconvénients, sans recommandation, sauf les propositions de l'agent de code : P, T, U, Y, AB, AC et AD, l'étiquette de O, les invariants de G, `PYTHONHASHSEED` de I, la lecture par exécution et l'état illisible au rouge de J. Une entrée par choix ; la complétude des segments en a deux (B et C). Les lettres suivent l'ordre de rédaction, pas celui du tableau du point 1.

### Alternative A : une seule table pour tous les types d'événements

- **Options écartées :** (a) une table large, avec toutes les colonnes de tous les types, vides quand elles ne concernent pas l'événement ; (b) une table avec l'enveloppe en colonnes et la charge utile dans une colonne imbriquée.
- **Avantages :** un seul fichier par partie, et l'ordre global des événements conservé sans réunir plusieurs tables.
- **Inconvénients :** (a) une vingtaine de colonnes, en majorité vides, dont certaines changent de sens selon le type (`quantity`) ; (b) des requêtes moins courantes dans les notebooks, et l'écriture puis la relecture d'une colonne qui mêle des types différents n'ont pas été essayées.
- **Raison du rejet :** le propriétaire a choisi une table par type : des colonnes typées sans trous et des requêtes simples, au prix de neuf fichiers par partie.

### Alternative B : un dossier d'événements par partie, renommé d'un coup

- **Options écartées :** (a) écrire les neuf fichiers dans `events.tmp/`, puis renommer le dossier en `events/` ; (b) un lien symbolique `events` qui pointe vers un dossier versionné, remplacé d'un coup par `os.replace`.
- **Avantages :** les neuf types d'une partie apparaissent ensemble ou pas du tout, sans limite acceptée ; avec (b), même lors d'une régénération.
- **Inconvénients :** (a) sous Linux, on ne peut pas renommer un dossier par-dessus un dossier non vide : régénérer une partie qui a déjà des segments obligerait à supprimer `events/` avant de renommer, ce qui ouvre un moment sans aucun segment ; (b) un lien symbolique et des dossiers versionnés à nettoyer, pour un enjeu faible : une lecture tient le verrou de la partie en mode partagé, et une régénération ne peut pas commencer pendant ce temps.
- **Raison du rejet :** le renommage fichier par fichier remplace chaque segment de façon atomique, y compris lors d'une régénération. Le propriétaire a choisi le renommage fichier par fichier (2026-11-26, maintenu le 2026-11-29).

### Alternative C : un manifeste des segments complets, ou une plage de ticks commune

- **Options écartées :** (a) un fichier manifeste qui liste les segments complets, réécrit après chaque segment ; (b) une plage de ticks commune à tous les types, chaque type écrivant un fichier par plage, même vide.
- **Avantages :** cohérence entre les types d'une même partie, sans dépendre du système de fichiers.
- **Inconvénients :** (a) un fichier de plus à écrire et à tenir à jour sans erreur ; (b) des fichiers vides et un découpage par plage.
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

### Alternative G : une tâche `panneau` qui n'échoue qu'hors fourchette, au-delà d'une tolérance, ou sur la partie entière seulement

- **Options écartées :** échec seulement hors fourchette ; échec au-delà d'une tolérance relative ; comparaison sur la partie entière seulement.
- **Avantages :** hors fourchette, une seule règle pour la page et le panneau ; avec une tolérance, un déplacement notable est attrapé même dans les fourchettes ; la partie entière seule donne un tableau plus court.
- **Inconvénients :** hors fourchette, un grand déplacement dans des fourchettes larges passe sans bloquer ; la tolérance est un chiffre arbitraire, et une petite dérive répétée s'accumule sous elle ; sur la partie entière seule, deux écarts de sens opposé entre fenêtres se compensent.
- **Raison du rejet :** la partie générée est déterministe (Technical Plan, point 12) : tout écart non annoncé par une version est un changement de comportement caché. Le propriétaire a choisi l'égalité exacte (2026-11-26), par fenêtre et sur la partie entière (2026-11-29).

### Alternative H : un autre choix de grandeurs pour le panneau

- **Options écartées :** trois grandeurs (masse, émission, destruction) ; deux grandeurs de jeu (ventes, refus) à la place de l'inégalité et de la vitesse ; l'indice de prix à la place de la vitesse ou de l'inégalité ; la part de l'argent inactif à la place de la vitesse ou de l'inégalité.
- **Avantages :** trois grandeurs sont déjà calculées par `window_stats` ; des grandeurs de jeu montreraient l'effet d'un changement sur la façon de jouer ; l'argent inactif nommerait un PNJ bloqué. Pour les options qui retirent la vitesse : dans la tranche 0, elle se déduit de la destruction et de la masse, et la retirer ne fait rien perdre à la détection.
- **Inconvénients :** trois grandeurs ne disent rien de la répartition de l'argent ; des grandeurs de jeu absentes de la page feraient diverger la page et le panneau ; remplacer l'inégalité ferait perdre la répartition.
- **Raison du rejet :** le propriétaire a choisi masse monétaire, émission totale, destruction totale, inégalité et vitesse (2026-11-26, confirmé le 2026-11-27, après avoir appris que l'indice de prix est non mesurable sur la partie générée, et que la part de l'argent inactif, nulle sur cette partie, en serait exclue elle aussi). La vitesse est gardée parce qu'elle mesurera la circulation quand les joueurs échangeront entre eux.

### Alternative I : plusieurs graines pour les parties générées

- **Options écartées :** cinq graines de 100 000 ticks ; vingt graines de 20 000 ticks.
- **Avantages :** plusieurs mondes, donc des écarts qui n'apparaissent que dans certains mondes.
- **Inconvénients :** deux à trois minutes de calcul pour cinq graines, des fourchettes à dériver pour chaque monde ; des parties de 20 000 ticks trop courtes pour les phénomènes lents.
- **Raison du rejet :** le propriétaire a choisi la seule graine 1 (environ 30 s par partie, estimation extrapolée d'une mesure de 2,8 s pour 10 000 ticks sur le portable). La limite d'un seul monde est rangée dans Risks & Mitigations.

### Alternative J : un domaine « avancement du projet » limité aux contrôles de nuit

- **Options écartées :** les contrôles de nuit seuls ; les contrôles de nuit plus leur fraîcheur, sans le travail en cours ; un état GitHub illisible à l'orange.
- **Avantages :** au plus près du niveau 1, sans seuil à fixer ; l'orange pour un état illisible signale une panne de lecture plutôt qu'un échec.
- **Inconvénients :** la page ne dit rien de l'avancement réel ; avec les contrôles de nuit seuls, un contrôle de nuit qui ne tourne plus laisse la page verte ; un état illisible à l'orange masquerait un canari rouge pendant une panne du jeton.
- **Raison du rejet :** le propriétaire a choisi la fraîcheur et le travail en cours, affiché sans statut (2026-11-26) ; l'état illisible au rouge, proposé par l'agent de code, a été accepté le 2026-11-29. La fraîcheur est une métrique avec sa fourchette, ce qui reste dans la règle des statuts du niveau 1, §9.

### Alternative K : un âge de la page sans signal, ou qui fait passer les domaines à l'orange

- **Options écartées :** (a) la date seule ; (b) les domaines verts passent à l'orange au-delà de 48 h.
- **Avantages :** (a) ne fausse aucun statut ; (b) rend une page périmée impossible à prendre pour saine.
- **Inconvénients :** (a) un vert vieux d'une semaine reste vert ; (b) mélange l'âge de la page et l'état du projet dans le même statut.
- **Raison du rejet :** le propriétaire a choisi la date et un bandeau, sans toucher aux statuts des domaines.

### Alternative L : pyarrow pour écrire les segments

- **Options écartées :** pyarrow, qui écrit le Parquet au fil de la partie.
- **Avantages :** mémoire bornée quelle que soit la durée de la partie ; une version compatible avec la date limite de résolution des dépendances (`exclude-newer` de `pyproject.toml`) existe.
- **Inconvénients :** une dépendance de plus, à épingler et à suivre.
- **Raison du rejet :** le propriétaire a choisi DuckDB, le même outil pour écrire et lire (2026-11-26). Les volumes de la tranche 0 sont faibles (152 événements pour 10 000 ticks de PNJ).

### Alternative M : un script, un module racine, ou un mode du lanceur, pour les parties générées

- **Options écartées** (lettres de l'ADR 0008) : (a) un script hors du paquet ; (b) un module à la racine du paquet ; (d) un mode « partie générée » du lanceur du jeu (`python -m fourx --partie-generee`), sans écran, `tools` ne faisant que lire des dossiers de parties déjà jouées. L'option (c) est l'option retenue.
- **Avantages :** aucune règle d'import ni section du niveau 1 à changer ; avec (d), `src/fourx/__main__.py` assemble déjà serveur, PNJ et politiques.
- **Inconvénients :** (a) du code exécuté chaque jour échappe aux contrats d'imports, et fait doublon avec `tests/rejeu/partie_reference.py` ; (b) le dossier racine du paquet, qui ne contient à la fin de M1 que le lanceur, reçoit un second module, sans que le niveau 1 le prévoie ; (d) le lanceur, prévu pour jouer, gagne un second usage.
- **Raison du rejet :** le propriétaire a maintenu l'ADR 0008 (2026-11-26, puis 2026-11-27, après la présentation de (d)) : tout le code de l'observabilité dans un seul paquet, les notebooks n'appelant que des fonctions de ce paquet. `tests/rejeu/partie_reference.py` appellera la fonction de `tools` qui joue la partie générée (Technical Plan, point 12).

### Alternative N : un autre panier pour l'indice de prix

- **Options écartées :** (a) un panier variable, fait des minerais vendus dans chaque fenêtre ; (b) un panier fixe pour une partie, fait des minerais vendus au moins une fois dans la partie, avec report du dernier prix connu.
- **Avantages :** l'indice est calculable sur la partie générée, où seul l'`ore_b` se vend.
- **Inconvénients :** (a) s'écarte du « panier fixe » du niveau 1, §9, et l'indice change quand un minerai entre ou sort du panier sans aucun changement de prix ; (b) le panier dépend de la partie, et deux parties ne sont pas comparables.
- **Raison du rejet :** le propriétaire a choisi un panier fixe absolu, une unité de chaque minerai du jeu (2026-11-27), en acceptant que l'indice soit « non mesurable » dans la tranche 0. Les prix affichés par les stations ne sont pas dans les événements : un indice qui les utiliserait ne se recalculerait pas à partir des événements (objectif 3).

### Alternative O : protéger le fichier des fourchettes

- **Options écartées :** ajouter `ranges.py` aux chemins protégés.
- **Avantages :** aucune fourchette ne bougerait sans une pull request protégée, une revue EGM et un résumé pour le propriétaire, comme les fourchettes de M1 sous `tests/economie/`.
- **Inconvénients :** changer une fourchette coûterait une pull request protégée, et une pull request de fonctionnalité qui en a besoin devrait l'attendre.
- **Raison du rejet :** le propriétaire a choisi de ne pas protéger `ranges.py` (2026-11-27). Une modification est signalée par l'étiquette « fourchettes changées », proposée par l'agent de code et acceptée le 2026-11-29.

### Alternative P : vérifier les invariants ailleurs

- **Options écartées :** dans le serveur, pour toute partie, parties jouées comprises ; en fin de partie seulement ; à partir des seuls événements.
- **Avantages :** dans le serveur, les parties jouées seraient vérifiées aussi ; en fin de partie, le coût serait nul pendant la partie.
- **Inconvénients :** dans le serveur, une vérification à chaque tick ralentirait le jeu réel ; en fin de partie, l'invariant 2, qui porte sur chaque tick, ne se vérifie pas ; à partir des événements, les vérifications ne peuvent pas échouer (Technical Plan, point 5).
- **Raison du rejet :** proposition de l'agent de code après l'étape 5 de la revue, acceptée par le propriétaire le 2026-11-29 : un seul vérificateur, appelé par les tests et par la partie générée.

### Alternative Q : rendre les versions changées visibles autrement

- **Options écartées :** (a) protéger les fichiers qui portent les versions (toute montée passerait par une pull request protégée) ; (b) pas de numéro pour les changements voulus sans version ; (c) recopier l'écart du panneau dans la description de la pull request, par une tâche lancée après la tâche `panneau`.
- **Avantages :** (a) une revue EGM à chaque montée ; (b) une version de moins à tenir ; (c) l'écart visible directement dans la description.
- **Inconvénients :** (a) une pull request de fonctionnalité qui change le comportement des PNJ devrait attendre une pull request protégée ; (b) un changement voulu hors des versions ne pourrait jamais faire réussir la tâche `panneau` ; (c) une tâche de plus, et une donnée venue de la branche écrite dans la description d'un dépôt public, à valider contre l'injection.
- **Raison du rejet :** le propriétaire a choisi le signal par le contrôle de garde, avec un renvoi au résumé de la tâche `panneau`, et le numéro `PANEL_REVISION` (2026-11-29).

### Alternative R : une autre règle de conservation

- **Options écartées :** garder les 30 dernières parties générées, en supprimant leur journal et leur instantané une fois la page écrite (une partie générée se rejoue à l'identique) ; aucune suppression.
- **Avantages :** 30 parties donnent un mois d'historique pour environ 30 Mo d'événements.
- **Inconvénients :** une partie sans journal ne se rejoue plus pour l'outil de divergence sans la refaire ; sans suppression, environ 1 Go par mois.
- **Raison du rejet :** le propriétaire a choisi les 7 dernières parties entières (2026-11-29).

### Alternative S : un accès plus ou moins restreint pour la construction

- **Options écartées :** (a) l'authentification habituelle de `gh`, avec l'acceptation écrite du risque ; (b) un bac à sable complet, qui remplace le dossier personnel par un dossier vide et n'y rend visibles que quelques chemins ; (c) aucune limite d'écriture.
- **Avantages :** (a) rien à créer ; (b) une protection contre un code qui lirait des secrets du dossier personnel ; (c) aucune configuration.
- **Inconvénients :** (a) une erreur du code pourrait agir sur le dépôt avec tous les droits du propriétaire, fusion et réglages compris ; (b) chaque montage oublié casse la construction, et la protection reste incomplète tant que des dossiers partagés (cache d'`uv`) sont ouverts en écriture : les tours 2 à 4 de la revue ont chacun relevé une nouvelle faille après correction ; (c) une erreur de la règle de conservation pourrait effacer d'autres fichiers.
- **Raison du rejet :** le propriétaire a choisi le modèle « erreurs » (2026-11-29) : jeton restreint sans repli, et écriture limitée aux dossiers de la construction.

### Alternative T : une construction lancée à la main

- **Options écartées :** une commande que le propriétaire lance lui-même, ou une ligne `cron`.
- **Avantages :** aucune unité à installer.
- **Inconvénients :** à la main, la page n'est construite que si le propriétaire y pense ; `cron` ne rattrape pas un passage manqué quand le portable était éteint.
- **Raison du rejet :** proposition de l'agent de code, acceptée le 2026-11-29 : le minuteur systemd rattrape les passages manqués.

### Alternative U : construire depuis le dépôt de travail

- **Options écartées :** un worktree du dépôt de travail (`.worktrees/accueil`), mis à jour depuis le dépôt distant habituel.
- **Avantages :** pas de second clone ; même mécanisme que la version stable.
- **Inconvénients :** les commandes `git` de la construction écriraient dans le `.git/` du dépôt de travail, qu'une erreur pourrait abîmer ; le dépôt distant habituel passe par SSH, avec la clé du propriétaire, alors qu'un dépôt public se lit sans authentification.
- **Raison du rejet :** proposition de l'agent de code après le tour 3 de la revue, acceptée le 2026-11-29 : un clone dédié, récupéré anonymement en HTTPS.

### Alternative V : écrire les segments régénérés ailleurs

- **Options écartées :** écrire les segments régénérés des parties jouées dans `~/.local/share/fourx/regenerees/<partie>/events/`, `.worktrees/stable/runs/` restant en lecture seule pour le service.
- **Avantages :** une erreur du code ne peut pas modifier les parties jouées.
- **Inconvénients :** les segments d'une partie vivent alors à deux endroits ; la page et les notebooks doivent les chercher dans les deux.
- **Raison du rejet :** le propriétaire a choisi d'écrire les segments dans le dossier de chaque partie (2026-11-29), en acceptant que le service ait ce dossier en écriture.

### Alternative W : le code de la branche comme juge de la tâche `panneau`

- **Options écartées :** (a) la branche joue sa partie et calcule elle-même les grandeurs des deux côtés ; (b) deux tâches séparées, la branche téléversant ses seuls segments, le juge ne l'exécutant jamais.
- **Avantages :** (a) une correction d'une métrique s'applique dès la pull request qui la propose ; (b) le code de la branche ne peut pas influencer l'environnement du juge.
- **Inconvénients :** (a) une erreur dans le code de la branche (`tools/panel.py`, les métriques) altérerait le verdict ; (b) deux tâches et un transfert de fichiers, pour une protection contre un code délibérément trompeur, hors du modèle de menace.
- **Raison du rejet :** le propriétaire a choisi le code de `main` comme juge, dans une seule tâche (2026-11-29).

### Alternative X : se protéger aussi d'un code délibérément malveillant

- **Options écartées :** concevoir la construction quotidienne et la tâche `panneau` pour résister à un code de `main` ou de branche délibérément malveillant.
- **Avantages :** une protection plus forte des secrets du portable et du verdict de la tâche.
- **Inconvénients :** un bac à sable complet et deux tâches séparées, dans lesquels les tours 2 à 4 de la revue ont chacun relevé une nouvelle faille après correction ; une exigence que le niveau 1, §10, et `CLAUDE.md` ne posent pas (« aucun mécanisme technique n'empêche un script de fusionner une pull request aux contrôles verts »).
- **Raison du rejet :** le propriétaire a choisi le modèle « erreurs » (2026-11-29).

### Alternative Y : faire échouer la tâche `panneau` quand la comparaison est impossible

- **Options écartées :** échec de la tâche quand le code de `main` ne sait pas lire les segments de la branche après un changement de `EVENT_SCHEMA_VERSION`.
- **Avantages :** aucun cas où le contrôle obligatoire laisse passer sans comparer.
- **Inconvénients :** une pull request qui change le format des événements ne pourrait jamais être fusionnée, puisque le juge est le code de `main`, qui ne connaît pas encore le nouveau format.
- **Raison du rejet :** proposition de l'agent de code, acceptée le 2026-11-29 : la tâche réussit en écrivant que la comparaison est impossible, et le contrôle de garde signale la version changée.

### Alternative AA : préfixer tous les champs de la charge utile

- **Options écartées :** le préfixe `payload_` devant chaque champ de la charge utile, homonyme ou non.
- **Avantages :** une seule règle, sans aucune collision possible quand de nouveaux types apparaissent.
- **Inconvénients :** des noms plus longs dans toutes les requêtes et tous les notebooks (`payload_ship_id`, `payload_quantity`…).
- **Raison du rejet :** le propriétaire a choisi de ne préfixer que les champs homonymes (2026-11-29) ; un test d'unicité des noms attrape une collision future.

### Alternative AB : un fichier marqueur au lieu d'un verrou de partie

- **Options écartées :** un fichier marqueur contenant le numéro du processus du serveur, supprimé à la fermeture.
- **Avantages :** visible avec un simple listage du dossier.
- **Inconvénients :** un marqueur laissé par un plantage fait croire à une partie en cours, et il faut vérifier que le processus existe encore ; un verrou de fichier du système disparaît de lui-même avec le processus.
- **Raison du rejet :** proposition de l'agent de code, acceptée le 2026-11-29 : le verrou de fichier.

### Alternative AC : un invariant non vérifiable à l'orange, ou dans un état à part

- **Options écartées :** l'orange ; un état « inconnu », gris, hors des trois statuts.
- **Avantages :** l'orange distingue une vérification impossible d'une violation ; l'état à part le dit encore plus clairement.
- **Inconvénients :** l'orange laisserait une partie générée plantée moins grave qu'une métrique hors fourchette ; un état à part sort des trois statuts du niveau 1, §9.
- **Raison du rejet :** proposition de l'agent de code, acceptée le 2026-11-29 : un invariant non vérifiable compte comme violé, comme l'état illisible des contrôles après fusion (alternative J).

### Alternative AD : un budget limité aux seuls segments

- **Options écartées :** un budget de volume portant sur les seuls segments d'événements v1.
- **Avantages :** au plus près du texte du niveau 1 (« un budget de volume d'événements »).
- **Inconvénients :** il laisse hors budget le journal, qui fait l'essentiel de la place (34 Mo sur 35), alors que la politique de conservation demandée par le même passage porte sur lui.
- **Raison du rejet :** proposition de l'agent de code, acceptée le 2026-11-29 : un budget par dossier de partie générée, qui englobe les segments (Technical Plan, point 11).

## Non-Functional Requirements

- **Durée de la tâche `panneau` en CI :** deux parties de 100 000 ticks (branche et `main`) ; estimation : environ 30 s chacune, extrapolée d'une mesure de 10 000 ticks sur le portable, sans le vérificateur d'invariants ni la seconde installation des dépendances. Mesurée en local au plan détaillé, point 9, puis en CI au plan détaillé, point 12, avant que la protection soit appliquée. La tâche doit rester sous 5 minutes ; sa durée maximale est fixée à 10 minutes.
- **Déterminisme :** les métriques sont des entiers, calculées dans l'ordre des identifiants ; deux calculs sur les mêmes segments donnent les mêmes valeurs. La partie générée est jouée avec `PYTHONHASHSEED` fixé, et un test vérifie qu'elle donne les mêmes grandeurs sous deux valeurs de `PYTHONHASHSEED` (Technical Plan, point 12).
- **Aucun secret :** le jeton de la construction vit hors du dépôt ; aucun jeton dans le dépôt, les unités systemd ou la page.
- **Aucune donnée du monde en ligne :** il n'existe pas avant M5 ; la page ne lit que des parties locales.
- **Mémoire :** les événements d'une partie restent en mémoire jusqu'à sa fermeture (décision du propriétaire) ; 1 814 événements pour la partie générée de 100 000 ticks.
- **Durabilité :** un segment visible est complet, même après une coupure de courant (`fsync` du fichier et du dossier, Technical Plan, point 3).
- **Stockage :** budget et conservation au Technical Plan, point 11.
- **Mise à jour et retour arrière :** le passage de v0 à v1 est incompatible. Après la mise à jour, les parties jouées de M1 n'apparaissent qu'après régénération de leurs segments, si leur `rules_version` est celle du code. Un retour arrière vers le code de M1 relit les `events.jsonl` des parties antérieures à M2, qui ne sont pas supprimés ; les parties jouées après M2 n'en ont pas, et le code de M1 n'a pas d'outil pour les régénérer en v0.

## Risks & Mitigations

| Risque | Effet | Mesure |
| :-- | :-- | :-- |
| Lecture pendant les renommages des neuf fichiers d'une partie | un chiffre croisant plusieurs types peut être faux pour cette lecture | la page, la tâche `panneau` et les notebooks lisent par le module de lecture, qui exige une partie complète ; seul un programme qui le contourne reste exposé |
| La partie générée cesse d'être déterministe (un ensemble de textes, dont Python change l'ordre d'un lancement à l'autre, ou une horloge dans une politique) | la tâche `panneau` échoue au hasard, ou laisse passer par chance | `PYTHONHASHSEED` fixé ; test de deux lancements sous deux valeurs de `PYTHONHASHSEED` |
| Une pull request augmente une version pour faire réussir la tâche `panneau` | un changement de comportement passe | le contrôle de garde signale la version changée (étiquette et liste) ; le canari `version-sans-signal` vérifie ce signal chaque nuit |
| Une erreur dans le code du panneau ou des métriques de la branche | le verdict est faux | le juge est le code de `main` : une modification n'entre en vigueur qu'une fois fusionnée |
| Une partie de la branche viole un invariant | une violation fusionnée | la tâche `panneau` échoue sur les violations de la partie de la branche |
| Une fourchette élargie dans une pull request de fonctionnalité | une dérive passe sans orange | étiquette « fourchettes changées » ; liste des fourchettes changées en tête du résumé ; `ranges.py` n'importe que les réglages et les types ; les fourchettes de M1 sont gardées égales à celles de `tests/economie/bornes.py` par un test protégé ; `ranges.py` reste non protégé (décision du propriétaire) |
| Un PNJ qui n'a jamais vendu | invisible pour l'argent inactif et l'inégalité | l'émission plus faible apparaît dans les métriques et dans le panneau ; une grandeur « PNJ sans vente » est en Future Improvements |
| Une régénération ou la construction touche une partie en cours, ou deux régénérations visent la même partie | chiffres d'une partie inachevée, fermeture cassée, ou segment visible incomplet | dossier créé sous un nom temporaire et verrouillé avant d'apparaître ; verrou tenu par toute régénération ; verrou de construction ; test de deux régénérations concurrentes |
| La construction échoue | la page verte de la veille reste affichée | l'écriture de la page s'exécute toujours ; script de secours si le code du projet ne peut pas tourner ; « économie et jeu » rouge (« construction en échec ») |
| Le rattrapage au démarrage tombe avant que le réseau soit connecté | un faux rouge ou un faux orange pour toute la journée | nouveaux essais avec délai croissant pendant 10 minutes ; causes distinctes (« réseau injoignable », « jeton expiré ») ; commande de relance affichée sur la page |
| Une directive de systemd sans effet (mal écrite, ou non prise en charge) | l'écriture n'est pas limitée sans que personne le voie | fichier témoin dont l'écriture doit être refusée à chaque lancement ; `systemd-analyze --user verify` à l'installation |
| Coupure de courant pendant l'écriture des segments | un segment visible mais incomplet | `fsync` du fichier et du dossier ; un segment illisible marque la partie « à régénérer », que la construction régénère |
| Une erreur du code de la construction efface ou modifie des fichiers | perte de données du dossier personnel | écriture limitée aux dossiers de la construction, à `uv` et aux parties jouées, vérifiée à chaque lancement ; clone dédié, hors du dépôt de travail |
| Une erreur du code de la construction agit sur le dépôt GitHub | fusion ou réglage modifié | jeton limité à la lecture de ce seul dépôt, sans repli sur l'authentification habituelle de `gh` |
| Jeton expiré ou API GitHub injoignable | « avancement du projet » sans données | rouge, avec la cause (« jeton expiré », « réseau injoignable ») ; alerte sept jours avant l'échéance |
| Fichiers de configuration de systemd installés devenus anciens | la construction tourne avec une ancienne configuration | la page signale une configuration à réinstaller |
| Texte venu de tiers ou d'une erreur dans la page | du HTML ou un script injecté | toute chaîne non constante est échappée, dans `index.html`, dans le notebook exporté et dans la page de secours ; textes de GitHub en texte brut dans le notebook ; test d'un titre de pull request qui contient des balises |
| Les tests de `tests/observabilite/` modifiés avant leur protection | un test affaibli entre sa création et sa protection (plan détaillé, point 12, palier 5) | ils ne sont créés qu'au plan détaillé, points 9 et 10, et protégés au plan détaillé, point 12 ; le propriétaire relit leur création |
| Une seule graine pour les parties générées | un écart propre à d'autres mondes passe inaperçu | le contrôle `rejeu` et les tests de propriétés (qui tirent au hasard des mondes et des graines) couvrent d'autres graines ; revoir le choix si un tel écart est trouvé |
| Disque plein | parties ou page perdues | conservation des 7 dernières parties générées ; place occupée affichée ; « budget dépassé » au-delà de 52 Mo par partie |
| Le portable reste éteint | page périmée | rattrapage au démarrage (`Persistent=true`) et bandeau au-delà de 48 h |
| Navigateur qui bloque les scripts | pas de bandeau | l'heure de construction reste écrite en clair |
| Type des comptes absent des événements | métriques fausses quand un nouveau type de compte apparaît | test qui vérifie la règle de la tranche 0 ; un événement d'ouverture de compte est prévu (Future Improvements) |
| Partie plantée | aucun segment | partie générée : rouge, « partie générée incomplète » ; partie jouée : listée « à régénérer », et régénérée par la construction si sa `rules_version` est celle du code |

## Additional Resources

- Mesures exploratoires du 2026-11-26 sur le portable : partie de PNJ de 10 000 ticks en 2,8 s (152 événements) ; partie générée de 100 000 ticks : métriques du Technical Plan, point 4.
- Mesure du 2026-11-29 : taille d'un dossier de partie générée (Technical Plan, point 11).
- Calculs du 2026-11-29 : borne de la vitesse de circulation sur tous les prix des stations et les quantités de 1 à 2 000 (200 ‰, pour une vente d'une unité à 12) ; contre-exemple de l'indice de prix (une formule pondérée par les quantités donne 1 181 ‰ au lieu de 1 400 ‰ : d'où la formule exacte du Technical Plan, point 4).
- Essai du 2026-11-29 avec les versions fixées par `uv.lock` (DuckDB 2.0.0, marimo 0.25.2, Python 3.15.2, pyarrow absent) : écriture par `COPY … TO '….parquet.tmp' (FORMAT PARQUET)` puis renommage, relue avec ses valeurs nulles ; fichier vide avec colonnes relu (0 ligne) ; un notebook reçoit ses paramètres par `mo.cli_args()`, et `marimo export html carnet.py -- --partie runs/test-123` donne un HTML qui contient la sortie calculée (« dossier recu : runs/test-123 ; valeur-test : 2468 »).
- Emplacements relevés sur le portable le 2026-11-29 : `uv` dans `~/.local/bin/uv`, ses Python dans `~/.local/share/uv/python`, son cache dans `~/.cache/uv` ; Python 3.15.2 du projet installé par `mise` ; dépôt distant habituel en SSH (`git@github.com:EZPK/4X.git`).

## Future Improvements

- **Segments par tranche de ticks pour le serveur persistant (M5)**, qui ne s'arrête jamais : un segment par partie n'y tient plus.
- **Un événement d'ouverture de compte**, avec son type, dès qu'un autre type que le portefeuille personnel apparaît.
- **Une grandeur « PNJ sans vente sur la fenêtre »**, si un PNJ qui ne vend jamais doit être détecté directement.
- **Plusieurs graines pour les parties générées**, si un écart propre à d'autres mondes est trouvé.
- **Les domaines « joueurs IA » (M4) et « santé technique » (M5)** sur la même page.

## Detailed Implementation Plan

Le plan suit le circuit des pull requests de `CLAUDE.md` : une seule pull request de chaque type ouverte à la fois ; une pull request de fonctionnalité ne s'ouvre qu'après la fusion de la pull request de scénarios correspondante ; une pull request de fonctionnalité ne touche aucun chemin protégé (la liste qui fait foi est `.github/chemins-proteges.txt`). Deux conséquences :
- le passage du JSONL au Parquet se fait en trois temps, parce que des tests protégés lisent à la fin de M1 `events.jsonl` (`tests/rejeu/partie_reference.py`, `tests/scenarios/steps/steps_partie.py`, `tests/scenarios/steps/steps_rejeu.py`) : d'abord la fonction de lecture sur le JSONL, puis les tests protégés passent à cette fonction, enfin l'écriture passe au Parquet. Deux tests non protégés lisent aussi `events.jsonl` (`tests/server/test_partie.py`, `tests/tools/test_economy.py`) : ils changent au point 7 ;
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
- `docs/glossaire.md` (Modify) : paquet `tools` ; les termes et identifiants du Technical Plan, point 13, et : modèle de menace, segment d'événements, renommage atomique, partie complète, partie générée, partie jouée, version stable, construction quotidienne, clone dédié, contrôle après fusion (précisé), contrôles de nuit, exécution, panneau, grandeur du panneau, fourchette de métrique, écart entre la destruction et les taxes, champ homonyme et préfixe `payload_`, indice de prix, vitesse de circulation, part de l'argent inactif, inégalité des portefeuilles, fraîcheur des contrôles de nuit, exécutions sans résultat net, résultat net, âge du code de la construction, âge de la page, place occupée, budget de stockage ; `T_inactif` reçoit son nom définitif.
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
  - « La régénération refuse un journal d'une autre rules_version, et saute une partie verrouillée » ;
  - « Chaque métrique de la page se recalcule à partir des seuls segments de la partie générée » ;
  - « Le domaine économie et jeu passe au rouge quand la partie générée a relevé une violation d'invariant, quand elle est incomplète, ou quand la construction a échoué » ;
  - « Le domaine économie et jeu passe à l'orange quand une métrique sort de sa fourchette » ;
  - « L'indice de prix est non mesurable tant qu'au moins un minerai n'a jamais été vendu, et n'a alors pas de statut » ;
  - « Le domaine avancement passe au rouge quand une exécution des contrôles de nuit ou de la CI de main a échoué, ou quand l'état des contrôles ne peut pas être lu, et à l'orange quand la dernière nuit a plus de 48 h » ;
  - « Le panneau échoue quand une grandeur change sans changement de version, ou quand la partie de la branche viole un invariant » ;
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

- `src/fourx/schema/events.py` (Modify) : `EVENT_SCHEMA_VERSION = 1` ; `event_columns`, qui donne, pour chaque type, le nom de sa table et ses colonnes ordonnées avec leurs types DuckDB, déduites des types `msgspec` par les règles de dépliage et du préfixe `payload_` du Technical Plan, point 2.
- `src/fourx/server/events_writer.py` (Modify) : garde les événements en mémoire par type ; à la fermeture, pour chaque type, charge une table DuckDB en mémoire, l'écrit par `COPY … TO 'events/<type>.parquet.tmp' (FORMAT PARQUET)`, fait un `fsync` du fichier, le renomme, puis fait un `fsync` du dossier ; écrit un fichier vide pour un type sans événement ; n'écrit plus `events.jsonl`.
- `src/fourx/server/game.py` (Modify) : crée le dossier de la partie sous le nom `<horodatage>.init`, y prend le verrou exclusif `run.lock`, puis le renomme, avant de créer l'instantané, le journal ou tout autre fichier ; garde le verrou jusqu'à la fermeture ; crée le dossier `events/`. Aucun nettoyage d'autres dossiers.
- `src/fourx/tools/segments.py` (Modify) : `read_events` lit les neuf segments avec DuckDB, sous le verrou de la partie pris en mode partagé sans attendre, et refuse une partie incomplète ; `complete(run_dir)` dit si les neuf fichiers sont présents et la partie non verrouillée ; `connect(run_dir)` rend une connexion DuckDB sur les seuls segments d'une partie complète, et tient le verrou partagé tant qu'elle est ouverte ; une erreur de lecture Parquet, ou une colonne `event_schema_version` différente de la version du code, est rendue comme « segments illisibles » ; les dossiers `.init` sont ignorés ; régénération des segments d'une partie depuis son journal et son instantané (`replay_orders`), qui remplace les fichiers existants, prend le verrou de la partie en mode exclusif sans attendre et le garde, saute le dossier si le verrou est pris, supprime d'abord les `.tmp` de ce seul dossier, et refuse un journal d'une autre `rules_version` : `python -m fourx.tools.segments regenerer <dossier>`.
- `notebooks/economie_m1.py` (Delete) et `notebooks/economie.py` (Create) : le notebook de l'économie lit les segments par `read_events` et `connect` ; son dossier de partie lui arrive en paramètre (`mo.cli_args()`).
- `tests/schema/test_schema.py`, `tests/server/test_evenements.py`, `tests/server/test_partie.py`, `tests/tools/test_economy.py` (Modify) et `tests/tools/test_segments.py` (Modify) : aller-retour exact écriture-lecture pour chaque type, identifiants d'ordre absents compris ; fichier vide par type ; aucun `.tmp` lisible ; interruption simulée avant chaque renommage ; segment illisible ; régénération identique aux segments d'origine, y compris par-dessus des segments illisibles ; refus d'une autre `rules_version` ; dossier verrouillé sauté ; dossier `.init` ignoré ; deux régénérations concurrentes du même dossier ; une régénération pendant une lecture ; noms de colonnes uniques dans chaque table (`payload_actor_id` et `payload_actor_kind` pour `character_created`) ; une partie d'une autre `event_schema_version` marquée « à régénérer ». Ces tests tournent dans l'environnement de la CI, où pyarrow n'est pas installé.
- La pull request mesure la taille des segments v1 de la partie générée et la note dans sa description.
- `tests/scenarios/en_attente.txt` (Modify) : retire les trois premiers scénarios.

#### 8. Action : métriques, invariants et fourchettes (pull request de fonctionnalité)

- `src/fourx/tools/economy.py` (Modify) : `window_stats` est étendue (argent sorti des portefeuilles, soldes de fin de fenêtre, dernière écriture de chaque portefeuille, paiements et quantités par minerai, taxes des ventes), sans changer ses grandeurs existantes, que les fourchettes de M1 utilisent.
- `src/fourx/tools/metrics.py` (Create) : les six métriques du Technical Plan, point 4, par fenêtre et sur la partie entière, et la croissance de la masse, en fonctions Python sur les objets `Event`, en entiers avec une seule division finale ; « non mesurable » quand le dénominateur est nul, pour l'indice tant qu'au moins un minerai n'a jamais été vendu, et pour l'indice d'une partie d'une autre `rules_version` ; indice et Gini par les formules du point 4 ; commande `python -m fourx.tools.metrics <dossier>`, qui affiche les métriques d'une partie.
- `src/fourx/tools/invariants.py` (Create) : `Violation` et `InvariantChecker`, les trois invariants du niveau 1, §4, sur les états, avec les totaux cumulés de l'invariant 3 ; rend la liste des violations.
- `tests/proprietes/test_proprietes.py` (Modify, chemin non protégé) : appelle `InvariantChecker` au lieu de sa copie.
- `src/fourx/tools/ranges.py` (Create) : `idle_threshold_ticks = 10_000`, et les fourchettes du Technical Plan, points 6 et 8, extrémités incluses : croissance de la masse et émission par les fourchettes de M1, calculées par la même méthode que `tests/economie/bornes.py` depuis le monde de la graine 1 et les réglages ; écart entre la destruction et les taxes, de 0 à 0 ; indice de prix de `1000 × Σ prix minimaux ÷ Σ prix maximaux` à `1000 × Σ prix maximaux ÷ Σ prix minimaux` ; vitesse de circulation de 0 au plus grand `1000 × t ÷ (q × p − t)` sur les prix des stations et les quantités de 1 à `cargo_capacity` ; argent inactif de 0 à 100 ‰ ; inégalité de 0 à 100 ‰ ; pour l'avancement : fraîcheur de 0 à 48 h, exécutions sans résultat net à 0, âge du code de la construction de 0 à 48 h. N'importe que les réglages et les types.
- `notebooks/economie.py` (Modify) : affiche les six métriques par fenêtre, la croissance de la masse, les fourchettes et les violations d'invariants, en appelant les mêmes fonctions.
- `tests/tools/test_metrics.py`, `tests/tools/test_invariants.py`, `tests/tools/test_ranges.py` (Create) : chaque métrique sur des événements construits à la main, dont les cas limites (aucune vente, un minerai jamais vendu, un seul portefeuille, masse nulle, vente d'une seule unité à 12, nombres de fenêtres différents) ; l'indice sur le contre-exemple du Technical Plan, point 4 (1 400 ‰) ; le maximum du Gini pour 5 portefeuilles (800 ‰) ; la règle « tout compte autre que l'émission et la destruction est un portefeuille personnel » ; chaque violation d'invariant détectée ; la borne de la vitesse égale à 200 ‰ avec les réglages actuels ; les imports de `ranges.py` limités aux réglages et aux types ; mêmes valeurs sous deux `PYTHONHASHSEED`.
- `tests/scenarios/en_attente.txt` (Modify) : retire les scénarios des statuts du domaine économie et de l'indice.

#### 9. Action : la partie générée et le panneau (pull request de fonctionnalité)

- `src/fourx/server/game.py` (Modify) : paramètre facultatif `on_tick(before, after, events)`, appelé à chaque tick.
- `src/fourx/tools/generated_game.py` (Create) : `PANEL_REVISION = 1` ; `creer_pnj`, déplacée depuis `fourx/__main__.py` ; `play(runs_dir, tunables, seed=1, ticks=100_000)`, la partie générée du Technical Plan, point 12, qui appelle `InvariantChecker` à chaque tick par `on_tick` et écrit `invariants.jsonl` à la fin ; possible depuis l'ADR 0008.
- `src/fourx/__main__.py` (Modify) : importe `creer_pnj` depuis `fourx.tools.generated_game`.
- `src/fourx/tools/versions.py` (Create) et `tests/tools/test_versions.py` (Create) : `read_version_constant(path, name)`, la lecture d'une constante de version dans le texte d'un fichier, sans l'exécuter ; testée sur les deux formes acceptées et sur une constante introuvable.
- `src/fourx/tools/panel.py` (Create) : `python -m fourx.tools.panel jouer <dossier>` joue la partie générée avec le code de l'arbre courant ; `python -m fourx.tools.panel comparer <dossier main> <dossier branche> <code main> <code branche>`, lancé avec le code de `main`, lit les segments et `invariants.jsonl` des deux parties, calcule les cinq grandeurs par fenêtre et sur la partie entière, lit comme du texte les quatre versions dans les deux versions du code par `read_version_constant` (formes `NOM = <entier>` et `NOM: int = <entier>`, échec si introuvable), écrit le tableau en Markdown et sort en erreur selon la règle du Technical Plan, point 7.
- `tests/observabilite/test_panneau.py` (Create) : la règle de sortie, cas par cas, sur des grandeurs, des versions et des violations construites à la main ; un écart sur une seule fenêtre ; une violation d'invariant de la branche ; des segments de la branche illisibles par le code de `main`, avec et sans changement de `EVENT_SCHEMA_VERSION` ; une constante de version introuvable.
- `tests/observabilite/test_determinisme_partie_generee.py` (Create) : une partie générée de 10 000 ticks, jouée sous deux valeurs de `PYTHONHASHSEED`, donne les mêmes grandeurs.
- La pull request mesure en local la durée de `panel jouer`, refait les mesures de référence par `python -m fourx.tools.metrics`, et note les deux dans sa description.
- `tests/scenarios/en_attente.txt` (Modify) : retire les scénarios du panneau.

#### 10. Action : la page d'accueil (pull request de fonctionnalité)

- `src/fourx/tools/homepage.py` (Create) : `python -m fourx.tools.homepage --sortie <dossier> --partie-generee <dossier> --parties <dossier>... --github <fichier>` : statuts et phrases des trois sections (Technical Plan, point 8), métadonnées des parties et de la page, place occupée et « budget dépassé », lecture de `construction.json` et calcul de l'âge du code de la construction, comparaison des unités installées avec le modèle du clone complété des mêmes chemins, commande de relance affichée quand une section n'est pas verte, `index.html` avec l'heure de construction et le script du bandeau, échappement de toute chaîne non constante, export des trois notebooks par `marimo export html … -- <paramètres>`.
- `src/fourx/tools/github_status.py` (Create) : lit par l'API GitHub, avec le jeton passé dans `GH_TOKEN` et `GH_CONFIG_DIR` vers un dossier vide, la dernière exécution terminée de `nuit.yml` sur la branche `main` et l'exécution de `ci.yml` du dernier commit de `main`, les pull requests ouvertes et les fusions des sept derniers jours ; relève la date d'expiration du jeton ; détermine le résultat net de chaque fichier de CI et compte les exécutions sans résultat net survenues depuis (Technical Plan, point 8) ; fait de nouveaux essais avec délai croissant pendant 10 minutes au plus si le réseau est injoignable ; distingue les causes « jeton expiré », « réseau injoignable » et « API GitHub en erreur » ; écrit ces données dans `github.json`, relu par la page et par le notebook ; état « illisible », avec sa cause, si l'appel échoue ou si le jeton manque ou a expiré.
- `notebooks/avancement.py`, `notebooks/parties.py` (Create) : un notebook par section, avec `notebooks/economie.py`, qui appellent les mêmes fonctions que la page ; le notebook d'avancement affiche les textes venus de GitHub en texte brut.
- `tests/tools/test_homepage.py`, `tests/tools/test_github_status.py` (Create) : statuts cas par cas, avec un test par résultat d'exécution possible (`success`, `failure`, `timed_out`, `startup_failure`, `cancelled`, `skipped`, `action_required`, `neutral`, `stale`), une exécution en cours, une exécution sur une autre branche, une exécution annulée après un échec (le rouge reste), un état illisible pour chacune des trois causes, un jeton expiré (réponse 401) et proche de l'échéance, un âge du code de la construction au-delà de 48 h, une construction en échec, des unités installées différentes ; heure de construction et seuil de 48 h présents dans la page ; un titre de pull request qui contient des balises, et une cause d'échec qui en contient, sont échappés, dans la page et dans le notebook exporté ; réponses GitHub enregistrées, aucun appel réseau.
- `tests/observabilite/test_recalcul.py` (Create) : les deux tests de l'objectif 3 (dossier `events/` seul, et événements construits à la main).
- `tests/observabilite/test_notebooks.py` (Create) : exporte les trois notebooks sur un dossier de test et vérifie que chaque métrique de la page figure dans le notebook lié ; vérifie que les notebooks n'importent du projet que des modules de `tools`.
- `tests/observabilite/test_bornes_m1.py` (Create) : les fourchettes de `ranges.py` pour la croissance de la masse et l'émission, sur la graine 1, égalent celles de `tests/economie/bornes.py`.
- `tests/scenarios/en_attente.txt` (Modify) : retire les derniers scénarios.

#### 11. Action : la construction quotidienne (pull request de fonctionnalité)

- `Makefile` (Modify) :
  - cible `accueil`, lancée dans le clone dédié : `uv sync --locked --group notebooks` ; partie générée dans `~/.local/share/fourx/parties-generees/`, avec `PYTHONHASHSEED=0` ; régénération des parties jouées incomplètes ou aux segments illisibles, non verrouillées, de `.worktrees/stable/runs/` dont la `rules_version` est celle du code, dans leur propre dossier ; conservation des 7 dernières parties générées et suppression des dossiers `.init` abandonnés ; lecture de GitHub avec le jeton de `~/.config/fourx/gh-token`, passé à cette seule étape, écriture de `github.json` ; écriture de la page dans `~/.local/share/fourx/accueil/`. Chaque étape écrit son résultat dans `construction.json`, et l'écriture de la page s'exécute toujours ;
  - cible `installer-accueil`, lancée par le propriétaire depuis la version stable (`.worktrees/stable`) : relève les chemins du dépôt de travail, de `uv`, de ses versions de Python, de son cache et de l'interpréteur Python 3.15.2 du projet (`uv python find`), les écrit dans une copie des deux unités, place cette copie dans `~/.config/systemd/user/`, lance `systemd-analyze --user verify` sur elle, puis recharge systemd.
- `src/fourx/tools/retention.py` (Create) et `tests/tools/test_retention.py` (Create) : la règle de conservation (7 dernières parties générées, aucune partie jouée, dossiers `.init` non verrouillés de plus d'un jour), testée sur des dossiers de test.
- `outils/accueil_secours.py` (Create) et `tests/outillage/test_accueil_secours.py` (Create) : le script de secours, en bibliothèque standard seulement, qui écrit un `index.html` rouge « construction en échec » avec la cause lue dans `construction.json`, échappée ; testé sans le paquet du projet.
- `outils/systemd/fourx-accueil.service` (Create) : dossier de travail `~/.local/share/fourx/` ; les étapes du Technical Plan, point 9 (verrou de construction, fichier témoin dont l'écriture doit être refusée, `git clone` ou récupération anonyme en HTTPS avec `GIT_TERMINAL_PROMPT=0` et sans identifiants enregistrés, nouveaux essais pendant 10 minutes au plus, `checkout --force --detach`, `clean -fdx -e .venv`, arrêt s'il reste un fichier modifié, `make -C ~/.local/share/fourx/depot accueil`), l'écriture de la page lancée même si la mise à jour échoue ; `OnFailure=` vers une unité du script de secours, avec les mêmes limites d'écriture ; écriture limitée : `ProtectHome=read-only` et `ReadWritePaths=` (`~/.local/share/fourx`, cache et versions de Python d'`uv`, `-` devant `.worktrees/stable/runs`, qui peut manquer).
- `outils/systemd/fourx-accueil.timer` (Create) : chaque jour à 06 h 00, avec `Persistent=true`.
- `tests/outillage/test_unites_accueil.py` (Create) : le contenu des unités (étapes, fichier témoin, écriture limitée, absence de tout chemin vers le dépôt de travail en écriture hors de `.worktrees/stable/runs`, unité de secours, minuteur).
- `README.md` (Modify) : création du jeton (lecture seule sur ce seul dépôt : contenu, actions, pull requests, métadonnées) et note de sa date d'expiration, `make installer-accueil`, activation du minuteur (`systemctl --user enable --now fourx-accueil.timer`), premier lancement et vérification, ouverture de la page.

### Palier 5 : le contrôle obligatoire, les signaux et les protections (pull request protégée, puis pull request de scénarios)

#### 12. Action : la tâche `panneau`, le signal du contrôle de garde, les canaris, et les fichiers protégés

- `.github/workflows/ci.yml` (Modify) : tâche `panneau`, seulement sur `pull_request`, avec `timeout-minutes: 10` et `PYTHONHASHSEED: 0` : récupère `pull_request.head.sha` pour la branche et `pull_request.base.sha` dans un dossier à part, avec son propre environnement Python, pour `main` ; lance `panel jouer` dans chaque version du code, puis `panel comparer` avec le code de `main`, et écrit le résumé.
- `.github/scripts/garde.py` (Modify) : compare `pull_request.head.sha` à `pull_request.base.sha`, comme la tâche `panneau` ; lit, dans les deux versions du code, `RULES_REVISION`, `POLICY_VERSION`, `EVENT_SCHEMA_VERSION` et `PANEL_REVISION` avec la même règle que `read_version_constant` (formes `NOM = <entier>` et `NOM: int = <entier>`), recopiée à l'identique puisque le contrôle de garde n'exécute pas le paquet, et vérifiée identique par un test ; si l'une a changé, pose l'étiquette « version changée » et écrit en tête de la description la liste des versions changées (des entiers seulement), avec un renvoi au résumé de la tâche `panneau` ; si `src/fourx/tools/ranges.py` a changé, pose l'étiquette « fourchettes changées ».
- `tests/outillage/test_garde.py` (Modify) : les deux signaux, cas par cas, et une constante introuvable.
- `.github/protection-main.json` (Modify) : ajoute `panneau` aux contrôles obligatoires (13).
- `.claude/hooks/garde_commandes.py` (Modify, par le propriétaire, dans la même pull request) : ajoute `panneau` à `REFERENCE_PROTECTION`, sans quoi le hook et `tests-outillage` refusent la nouvelle `protection-main.json`. L'agent de code n'édite pas `.claude/` : le propriétaire lève la règle `deny`, fait la modification, remet la règle (CLAUDE.md).
- `.github/scripts/canaris.py` (Modify) : ajoute à `COMMANDES` deux commandes : `panneau`, qui joue la partie générée dans la base (`{base}`) et dans le clone modifié, puis compare avec le code de la base ; `versions`, qui lance le signal des versions du contrôle de garde sur la base et le clone modifié.
- `.github/canaris/metrique-sans-version.json` (Create) : un bug volontaire qui change la politique des PNJ sans changer leur `policy_version` ; contrôle attendu : `panneau`.
- `.github/canaris/version-sans-signal.json` (Create) : une montée de `POLICY_VERSION` ; contrôle attendu : `versions`, qui doit la signaler.
- `.github/chemins-proteges.txt` (Modify) : ajoute `tests/observabilite/**`, désormais fusionnés.
- `tests/rejeu/partie_reference.py` (Modify) : `jouer` appelle `fourx.tools.generated_game.play`, pour qu'il n'existe qu'une définition de la partie générée.
- La pull request mesure en CI la durée de la tâche `panneau` et la note dans sa description. Au-delà de 5 minutes, la tâche n'est pas ajoutée aux contrôles obligatoires et le choix des parties générées est revu (Technical Plan, point 7).
- `tests/scenarios/steps/steps_noyau.py` (Modify, pull request de scénarios séparée, sans scénario nouveau) : `verifier_invariants` appelle `InvariantChecker`.
- Protection de `main` : le propriétaire l'applique avec les 13 contrôles ; l'agent de code ne modifie jamais la protection.

### Palier 6 : compte rendu

#### 13. Action : essais, preuves et compte rendu de M2

- Essai E6 : une pull request d'essai qui applique le canari `metrique-sans-version` ; la tâche `panneau` doit échouer et la fusion, tentée par le propriétaire en administrateur dans la session, être refusée.
- Essai E7 : une pull request d'essai qui augmente `POLICY_VERSION` ; le contrôle de garde doit poser l'étiquette « version changée ».
- Premier lancement réel de la construction sur le portable (`systemctl --user start fourx-accueil.service`) : `construction.json` entièrement vert.
- `docs/revues/<date>-compte-rendu-m2/compte-rendu-m2.md` (Create, pull request protégée) : objectifs et preuves (liens CI), essais E6 et E7, premier lancement de la construction, durée mesurée de la tâche `panneau` en CI, taille des segments v1, mesures de référence refaites, place occupée après une semaine de construction, verdict du propriétaire sur la page réelle (CUJ 5) et sur le bandeau (objectif 6).
- `docs/feuille-de-route.md` (Modify, sur décision du propriétaire) : M2 « livré », « Jalon en cours » : M3.

### Verification Plan

- **Contrôles de CI :** les 12 contrôles de M1 restent verts à chaque pull request ; `panneau` devient le 13e au palier 5, après la mesure de sa durée en CI.
- **Tests nouveaux :** points 5 et 7 à 11 ; les tests de recalcul, des notebooks, des fourchettes de M1, du déterminisme de la partie générée et du panneau vivent sous `tests/observabilite/`, protégé au point 12.
- **Scénarios :** les dix scénarios du point 4 passent tous, et `en_attente.txt` n'en contient plus aucun de M2.
- **Canaris :** la tâche de nuit `canari` attrape `metrique-sans-version` et `version-sans-signal` dès le palier 5.
- **Essais E6 et E7 :** la tâche `panneau` rouge et le refus de fusion de GitHub ; l'étiquette « version changée » posée ; tous deux cités dans le compte rendu (objectifs 7 et 9).
- **Construction :** premier lancement réel vert, cité au compte rendu (objectif 10).
- **Manuel :** le propriétaire ouvre la page réelle (CUJ 5) et une page construite avec une heure ancienne (bandeau), et rend son verdict.
- **Critère de sortie (niveau 1, §11) :** le CUJ 5 passe, et chaque métrique de jeu ou d'économie se recalcule à partir des événements (`tests/observabilite/test_recalcul.py`).
