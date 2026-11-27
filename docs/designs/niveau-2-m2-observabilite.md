# M2 : observabilité (document de niveau 2)

*   **Auteur :** Thomas (thom.bruyer)
*   **Statut :** Proposed
*   **Date :** 2026-11-26 ; mis à jour le 2026-11-27 (corrections des étapes 5 et 6 de la revue EGM, et décisions du propriétaire du même jour)
*   **Niveau 1 :** [architecture-niveau-1.md](./architecture-niveau-1.md) (CUJ 5, §3, §6, §7, §9, §9bis, §10, §11 ligne M2, objectif 6)
*   **Jalon précédent :** [niveau 2 de M1](./niveau-2-m1-noyau.md), livré le 2026-11-26. Le niveau 1 fait foi en cas d'écart.
*   **ADR liée :** [0008](../adr/0008-tools-importe-clients-et-policies.md), `tools` importe `clients` et `policies` (proposée).

Les titres de section (`##`), le statut et les intitulés du gabarit du plan suivent le gabarit de conception d'EGM, en anglais, comme le document de M1. Le reste est en français (convention de langue du glossaire).

## Overview

M2 donne au propriétaire **un seul endroit où voir si le projet va bien** : la page d'accueil de l'observabilité. Elle affiche, pour chaque domaine disponible à ce jalon, un statut vert, orange ou rouge, une phrase d'explication, et pour chaque chiffre un lien vers le notebook qui le calcule (CUJ 5).

Deux domaines sont disponibles à M2 (niveau 1, §9) :
- **économie et jeu**, calculé à partir des événements ;
- **avancement du projet**, calculé à partir de l'API GitHub, contrôles de nuit compris.

Pour que les chiffres de jeu et d'économie soient fiables, M2 change aussi la forme des événements : ils passent de la version 0, en fichiers JSONL jetables, à la **version 1, en segments Parquet** écrits par le serveur à la fermeture de chaque partie et lus par DuckDB (niveau 1, §3).

Enfin, M2 ajoute un **contrôle obligatoire** sur chaque pull request : un panneau de cinq grandeurs, calculées sur une partie générée à graine fixe et comparées à celles de `main` (niveau 1, §10 et §9bis).

Deux sortes de parties sont mesurées :
- une **partie générée** est jouée par les seuls PNJ, à graine fixe (graine 1, 100 000 ticks : la partie de référence de M1), lancée par le code lui-même, en CI ou par la tâche planifiée ;
- une **partie jouée** est lancée par le propriétaire avec `make jouer`, qui lance la *version stable* : le dernier `main` de GitHub, dans le worktree `.worktrees/stable`. Ses dossiers sont rangés dans `.worktrees/stable/runs/`.

M2 ne change pas les règles du jeu, ni l'écran du client.

## The Problem

*   **Aucune vue d'ensemble.** Pour savoir si le projet va bien aujourd'hui, le propriétaire doit croiser lui-même :
    - les courriels d'échec de GitHub Actions, seul signal des contrôles de nuit avant M2 (niveau 1, §9) ;
    - l'état des pull requests et des jalons sur GitHub ;
    - les mesures d'économie, qui n'existent que dans des tests et dans le compte rendu de M1.
*   **Les événements ne sont pas faits pour l'analyse.** Les événements v0 sont des fichiers JSONL d'un dossier de partie, écrits ligne à ligne par `EventsWriter` : rien ne signale à un lecteur qu'un fichier est complet, ni qu'une partie s'est arrêtée proprement. Rien ne les rassemble d'une partie à l'autre, et aucune requête ne les lit directement.
*   **Les calculs d'économie sont enfermés dans des tests.** `fourx.tools.economy` calcule les émissions, destructions et masse monétaire par fenêtre de 10 000 ticks, mais il ne sert que dans les tests (ses propres tests, et les fourchettes de la partie de référence, `tests/economie/`) et dans le notebook `notebooks/economie_m1.py`, qu'il faut ouvrir à la main sur un fichier choisi. Aucun chiffre n'est produit sans intervention, ni comparé à une fourchette hors de la CI, et rien ne montre au propriétaire qu'un chiffre affiché vient bien des événements (objectif 6 du niveau 1).
*   **Un changement de code peut déplacer l'économie sans que personne ne le voie.** Les contrôles de M1 vérifient la conservation et les fourchettes de la partie de référence. Ils ne montrent pas, sur une pull request, de combien un changement fait bouger les grandeurs du jeu par rapport à `main`. Le propriétaire, qui ne lit pas le code, n'a pas de chiffre à regarder avant de fusionner.

## Goals

Chaque objectif est vérifiable par un contrôle automatique, ou validé explicitement par le propriétaire quand le document le dit.

1. **Les événements passent en version 1, en segments Parquet.** Le serveur écrit les événements en segments Parquet, avec `event_schema_version` = 1. Les événements v0 ne sont pas convertis : ils sont régénérés par rejeu (niveau 1, §7).
   *Vérification :* des tests d'écriture et de lecture des segments, et un test qui régénère les segments d'une partie à partir de son journal et retrouve les mêmes événements.
2. **DuckDB ne lit jamais un segment incomplet** (niveau 1, §3 : moyen à fixer ici).
   *Vérification :* un test qui interrompt l'écriture d'un segment à plusieurs moments, puis vérifie que la lecture ne voit que les segments complets.
3. **Chaque chiffre de jeu ou d'économie de la page d'accueil se recalcule à partir des événements** (objectif 6 du niveau 1, critère de sortie de M2). Les chiffres visés sont ceux des sections « économie et jeu » et « parties jouées ».
   *Vérification :* un test copie le seul dossier `events/` d'une partie dans un dossier neuf, sans instantané ni journal, construit la page à partir de ce dossier, et compare chaque chiffre à celui de la page construite à partir du dossier complet ; un second test fait de même sur des événements construits à la main, dont les valeurs attendues sont écrites dans le test.
4. **La page d'accueil répond au CUJ 5.** Pour chaque domaine disponible, elle affiche un statut, une phrase d'explication, et pour chaque chiffre un lien vers le notebook qui le calcule. Un domaine est rouge si un invariant est violé ou si un contrôle après fusion échoue sur `main`, orange si une métrique sort de sa fourchette, vert sinon (niveau 1, §9).
   *Vérification :* des tests de la règle des statuts, cas par cas ; un scénario qui construit la page à partir d'événements et d'un état GitHub de test ; le verdict du propriétaire sur la page réelle, consigné dans le compte rendu de M2.
5. **Les fourchettes des métriques sont fixées et justifiées dans ce document** (niveau 1, §9 : « Les fourchettes sont fixées au niveau 2 de M2 »).
   *Vérification :* chaque métrique de la page a une fourchette écrite dans le Technical Plan, avec sa source (mesure ou raisonnement).
6. **La page dit de quand datent ses données.** Elle est produite par une tâche planifiée sur le portable (niveau 1, §9bis), qui n'est pas toujours allumé. Sans date visible, une page vieille de plusieurs jours aurait l'air à jour.
   *Vérification :* un test de la page : l'heure de construction y est écrite, avec le script du bandeau et son seuil de 48 h ; le propriétaire ouvre une page construite avec une heure ancienne et confirme le bandeau (compte rendu de M2). Le script ne s'exécute pas dans les tests, qui n'ont pas de navigateur.
7. **Le panneau de métriques devient un contrôle obligatoire.** Sur chaque pull request, la CI calcule cinq grandeurs sur la partie générée, les compare à celles de `main`, et publie le panneau. La protection de `main` l'exige (niveau 1, §10).
   *Vérification :* la protection de `main` relue par la tâche de nuit ; un essai E6, sur le modèle des essais E1 à E5 de M1 (des pull requests d'essai qui vérifient qu'une fusion aux contrôles rouges est refusée : [niveau 2 de M1](./niveau-2-m1-noyau.md), point 32 bis), avec un changement qui modifie une grandeur sans changer de version : le contrôle échoue et la fusion est refusée.

## Non-Goals

*   **Les autres domaines de l'observabilité.** Joueurs IA (MLflow) à M4, santé technique (télémétrie) à M5 (niveau 1, §9).
*   **Le disjoncteur et l'arrêt d'urgence** d'un joueur IA : M5 (niveau 1, §9).
*   **Grafana, Prometheus, ou toute autre pile d'observabilité.** Grafana n'arrive qu'avec un serveur qui tourne 24 h/24, et seulement pour la santé technique (niveau 1, §9 ; alternative J).
*   **Une page d'accueil publiée sur Internet.** Elle est produite et lue sur le portable (niveau 1, §9bis).
*   **L'historique public** tiré des événements de classe « public » : il sert le monde en ligne, à partir de M5.
*   **Les migrations d'événements entre versions.** Avant M5, un changement incompatible fait monter la version, et les événements sont régénérés par rejeu (niveau 1, §7).
*   **L'écran du client.** À la fin de M1, le propriétaire a jugé défavorablement le cadre « Prochaine étape », qui conseille au joueur son action suivante (objectif 18 de M1, [compte rendu de M1](../revues/2026-11-25-compte-rendu-m1/compte-rendu-m1.md), section 7). Sa suite, et la conception d'un écran fait de cadres interchangeables, ne font pas partie de M2.
*   **Les règles du jeu.** M2 ne change ni `step`, ni les réglages, ni `rules_version`.

## Open Questions

*   **Nom de `T_inactif`.** Le glossaire attend son nom définitif de ce document. Proposé : `idle_threshold_ticks`, valeur 10 000 ticks (Technical Plan, point 4). À confirmer à l'approbation.
*   **Heure de la tâche planifiée.** Proposé : 06 h 00, heure locale, avec rattrapage au démarrage. À confirmer par le propriétaire, selon ses horaires d'usage du portable.
*   **Dossier de sortie de la page.** Proposé : `~/.local/share/fourx/accueil/`, hors du dépôt. À confirmer.

## Critical User Journeys (CUJs)

### CUJ 5 : le propriétaire vérifie la santé du projet (niveau 1, repris)

*   **Given :** la tâche planifiée a tourné depuis `main` dans les 48 dernières heures ; au moins une partie jouée a ses neuf segments (un par type d'événement, Technical Plan, points 2 et 3).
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
  | runs/<partie>/events/<type>.parquet  (v1)       |        |  segments         segments    |
  | runs/<partie>/invariants.jsonl                  |        |        \______  ______/       |
  |        v                                        |        |  5 grandeurs (code branche)   |
  | tools : lecture (DuckDB), métriques, statuts    |        |  égalité exacte, sauf version |
  |        |                       parties jouées --+--+     |  changée (règles, PNJ, évén.) |
  |        v                       (sans statut)    |  |     |  -> résumé de la tâche        |
  | page d'accueil statique  <---------------------+---+     +-------------------------------+
  |   économie et jeu | parties jouées | avancement |
  |   chaque chiffre -> notebook marimo exporté     |
  |        ^                                        |
  |        | API GitHub (authentification de gh)    |
  +-------------------------------------------------+
```

### 1. Décisions prises pour M2

Toutes prises par le propriétaire, en session, après présentation des options (voir Alternatives Considered) : le 2026-11-26 pendant la rédaction, le 2026-11-27 après les étapes 5 et 6 de la revue EGM.

| Question | Décision |
| :-- | :-- |
| Forme des événements dans Parquet | une table par type d'événement |
| Complétude des segments | un segment est un seul fichier d'un seul type, écrit sous un nom temporaire puis renommé |
| Parties mesurées par la page | les parties générées donnent le statut ; les parties jouées sont affichées à part, sans statut |
| Découpage des segments | un segment par type et par partie, écrit à la fin de la partie |
| Métriques de l'économie | les six métriques du niveau 1, §9 |
| Panier de l'indice de prix (2026-11-27) | fixe : une unité de chaque minerai du jeu ; « non mesurable » tant qu'un minerai ne s'est jamais vendu |
| Règle d'échec du panneau | égalité exacte avec `main`, sauf si une version change (point 7) |
| Grandeurs du panneau | cinq : masse monétaire, émission totale, destruction totale, inégalité, vitesse de circulation ; l'indice de prix et la part de l'argent inactif en sont exclus (confirmé le 2026-11-27) |
| Parties générées | une seule : graine 1, 100 000 ticks, la partie de référence de M1 |
| Domaine « avancement du projet » | contrôles après fusion, fraîcheur, et travail en cours sans statut |
| Données anciennes | date affichée, et bandeau orange au-delà de 48 h, calculé à l'ouverture |
| Écriture des segments | DuckDB, qui devient une dépendance du jeu |
| Code des parties générées | `tools` peut importer `clients` et `policies` : ADR 0008, proposée (maintenue le 2026-11-27, après présentation d'un mode « partie générée » du lanceur) |
| Fichier des fourchettes (2026-11-27) | non protégé : modifié dans une pull request de fonctionnalité ordinaire |

### 2. Les événements v1

- `EVENT_SCHEMA_VERSION` passe à 1. Les types d'événements, leurs champs et leurs classes de visibilité ne changent pas : seule la forme de stockage change, ce qui suffit à monter la version (niveau 1, §7 : « changement incompatible = montée de version »).
- **Une table par type.** Chacun des neuf types (`character_created`, `order_refused`, `departed`, `arrived`, `mining_started`, `mining_ended`, `sale`, `deposit_regenerated`, `ledger_entry_recorded`) a sa table. Ses colonnes sont :
  - les champs de l'enveloppe (niveau 1, §6) : `tick`, `seq`, `event_schema_version`, `rules_version`, `actor_id`, `actor_kind`, `policy_id`, `policy_version`, `causation_id`, `visibility` ;
  - les champs de la charge utile du type, à plat. Un champ composé est déplié avec un préfixe : l'écriture du registre (`entry`) donne `entry_debit_account_id`, `entry_credit_account_id`, `entry_amount`, `entry_reason`, `entry_cause`. Une cause d'ordre (`OrderId`) est dépliée de la même façon.
- **Types des colonnes :** tous les entiers en `BIGINT` (64 bits signés, niveau 1, §2) ; les énumérations en texte, par leur valeur ; un champ facultatif absent en `NULL`.
- Les types `msgspec` restent la référence. Une fonction de `schema` donne, pour chaque type, la liste ordonnée de ses colonnes et de leurs types, déduite des types `msgspec`. L'écriture et la lecture s'en servent toutes les deux, et un test vérifie qu'un événement écrit puis relu est identique à l'original.

### 3. Les segments et leur complétude

- **Un segment** est un fichier Parquet qui contient tous les événements d'un type pour une partie : `runs/<partie>/events/<type>.parquet`. Une partie fermée normalement a donc neuf segments.
- **Écriture :** pendant la partie, le serveur garde les événements en mémoire, rangés par type. À la fermeture de la partie (`Game.close`), il charge chaque type dans une table DuckDB en mémoire, l'écrit par `COPY … TO '<type>.parquet.tmp' (FORMAT PARQUET)`, puis renomme le fichier en `<type>.parquet` (`os.replace`, instantané sur un même disque sous Linux). Aucune autre bibliothèque n'est utilisée : pyarrow n'est pas dans le lockfile, et les tests d'écriture tournent sans lui. Un type sans événement donne un fichier vide, avec ses colonnes.
- **Lecture :** les lecteurs ne lisent que les fichiers `*.parquet`, jamais les `.tmp`. Un fichier visible est donc toujours complet.
- **Le niveau 1 et le segment.** Le niveau 1, §3, exige que « DuckDB ne lit jamais un segment d'événements incomplet » et renvoie le moyen au niveau 2 de M2 ; il ne définit pas le segment. Ce document le définit comme un seul fichier : le renommage tient donc l'exigence à la lettre, sans ADR.
- **Limite acceptée** (décision du propriétaire) : les neuf fichiers d'une partie sont renommés l'un après l'autre. Un lecteur qui lirait la partie entre deux renommages verrait certains types seulement. La page, le panneau et les notebooks passent tous par la fonction de lecture de `tools`, qui ne lit une partie que si ses neuf fichiers sont présents ; seul un lecteur qui contourne cette fonction reste exposé.
- **Plantage :** une partie qui s'arrête sans fermeture ne laisse aucun segment visible. Ses segments se régénèrent en rejouant son journal (niveau 1, §3 : « les événements non publiés sont régénérés »), par une commande de `tools`, qui commence par supprimer les `.tmp` de ce seul dossier. Le serveur ne nettoie aucun autre dossier : deux parties dans le même `runs/` ne se gênent pas.
- **Parties de M1 :** leurs fichiers `events.jsonl` (v0) ne sont pas convertis. La même commande régénère leurs segments v1 à partir de leur journal, si besoin (niveau 1, §7).

### 4. Les métriques de l'économie

Les six métriques du niveau 1, §9.

- **Un seul chemin de calcul.** DuckDB ne sert qu'à lire les segments, dans la fonction de lecture de `tools` (`read_events`), qui rend des objets `Event`. Toutes les métriques sont des fonctions Python sur ces objets. `window_stats` (M1) est étendue, pas doublée. Les notebooks gardent DuckDB pour explorer, sans calcul propre.
- **Des entiers.** Les rapports sont exprimés en pour mille, par division entière (`//`) sur des entiers positifs, pour que la comparaison exacte du panneau ne dépende d'aucun arrondi de nombre flottant.
- Elles sont calculées par fenêtre de 10 000 ticks (les fenêtres de M1) et sur la partie entière.

| Métrique | Par fenêtre | Sur la partie entière |
| :-- | :-- | :-- |
| masse monétaire | émission cumulée moins destruction cumulée en fin de fenêtre (définition de `window_stats`) ; par l'invariant 2 du niveau 1, §4, elle est égale à la somme des comptes de portefeuille, de corporation et de séquestre | valeur en fin de partie |
| émission et destruction par motif | somme des écritures dont le compte débité est le compte d'émission, et de celles dont le compte crédité est le compte de destruction, par motif (`window_stats`) | totaux de la partie, par motif et tous motifs confondus |
| indice de prix | panier fixe : une unité de chaque minerai du jeu. Prix d'un minerai dans la fenêtre : paiements bruts (avant taxe) ÷ quantités vendues, ou, sans vente dans la fenêtre, son dernier prix connu. Indice : prix du panier rapporté à son prix dans la première fenêtre où tous les minerais avaient un prix, en pour mille. **Non mesurable** tant qu'un minerai ne s'est jamais vendu | valeur de la dernière fenêtre |
| vitesse de circulation | argent sorti des portefeuilles pendant la fenêtre (écritures dont le compte débité est un portefeuille), rapporté à la masse monétaire de fin de fenêtre, en pour mille | argent sorti des portefeuilles sur toute la partie, rapporté à la masse de fin de partie |
| part de l'argent inactif | somme des soldes des portefeuilles sans aucune écriture depuis plus de `T_inactif` ticks, rapportée à la masse monétaire, en pour mille | valeur en fin de partie |
| inégalité des portefeuilles | coefficient de Gini des soldes des portefeuilles personnels en fin de fenêtre, en pour mille | valeur en fin de partie |

- **Indice non mesurable dans la tranche 0.** Sur la partie de référence, seul l'`ore_b` se vend : l'indice y est toujours « non mesurable ». Il est alors affiché ainsi, sans fourchette ni statut. Il deviendra mesurable quand les PNJ ou les joueurs vendront tous les minerais.
- **`T_inactif`** reçoit son nom définitif ici (glossaire : « nom définitif au niveau 2 de M2 ») : `idle_threshold_ticks` (proposé), avec la valeur de 10 000 ticks, la taille d'une fenêtre : de l'argent qui n'a pas bougé pendant toute une fenêtre est inactif. C'est un réglage d'analyse, pas une règle du jeu : il vit avec les fourchettes (point 6), hors de `tunables.toml`, et ne change pas `rules_version`.
- Une seule fonction par métrique. La page, les notebooks, le panneau de CI et le test de recalcul (objectif 3) l'appellent tous.
- **Type des comptes.** Les événements ne portent pas le type d'un compte. Dans la tranche 0, les comptes d'émission et de destruction ont des identifiants fixes (`ISSUANCE_ACCOUNT_ID`, `DESTRUCTION_ACCOUNT_ID`), et tous les autres sont des portefeuilles personnels. Les métriques s'appuient sur cette règle, vérifiée par un test. Quand un autre type de compte apparaîtra (corporation, séquestre), un événement devra annoncer l'ouverture de chaque compte avec son type (Future Improvements).
- **Mesures sur la partie de référence** (graine 1, 100 000 ticks, 2026-11-26, script exploratoire hors dépôt) : 1 814 événements, dont 318 écritures et 159 ventes, toutes d'`ore_b`, à un prix moyen de 12 à 15 par unité selon les fenêtres ; masse monétaire de 415 800 à 3 824 217 ; vitesse de circulation de 111 ‰ à 7 ‰ ; argent inactif 0 ‰ sur chaque fenêtre ; inégalité de 7 ‰ à 32 ‰ sur 5 portefeuilles.

### 5. Les invariants de la partie générée

Le domaine « économie et jeu » est rouge si un invariant est violé (niveau 1, §9).

- **Aujourd'hui,** `step` ne vérifie aucun invariant. Les trois invariants du niveau 1, §4, sont vérifiés dans les tests, par deux copies de la même logique : `verifier_invariants` dans `tests/scenarios/steps/steps_noyau.py`, et `tests/proprietes/test_proprietes.py`.
- **À M2,** une seule fonction de `tools`, `check_invariants(avant, après, événements du tick)`, vérifie les trois invariants sur les états, soute comprise. Les deux copies de test l'appellent. La partie générée l'appelle à chaque tick et écrit les violations trouvées (invariant, tick, détail) dans `invariants.jsonl`, dans le dossier de la partie ; le fichier est vide s'il n'y en a pas.
- **Pourquoi :** la partie générée de chaque jour tourne avec le code de `main` du jour. Une violation que les tests n'auraient pas provoquée apparaît sur la page le lendemain.
- Les vérifications à partir des seuls événements sont abandonnées : la somme des soldes reconstitués vaut zéro par construction, et le montant positif et les comptes distincts sont déjà refusés par le registre (`post`). Elles ne pourraient jamais échouer.

### 6. Les fourchettes

Chaque métrique mesurable a une fourchette par fenêtre, **bornes incluses**, écrite dans `src/fourx/tools/ranges.py` (et non dans `tunables.toml`). Elles sont dérivées de la partie générée (graine 1, ses PNJ, les réglages), selon la même méthode que les bornes de M1 : par raisonnement quand c'est possible, sinon par mesure avec une marge écrite.

- **Masse monétaire, émission, destruction :** les bornes de M1 (plan détaillé de M1, point 27), reprises sans changement.
- **Indice de prix :** de `1000 × Σ prix minimaux ÷ Σ prix maximaux` à `1000 × Σ prix maximaux ÷ Σ prix minimaux`, les sommes portant sur les minerais du panier, avec les prix extrêmes des stations lus dans les réglages. Réglages actuels : `ore_a` de 8 à 12, `ore_b` de 12 à 18, soit 20 et 30, donc de 666 ‰ à 1 500 ‰. Avec des prix fixes, l'indice ne peut en sortir que si les réglages changent. Sans objet tant qu'il est non mesurable.
- **Vitesse de circulation :** de 0 à `1000 × taxe ÷ (10 000 − taxe)`, la taxe étant en points de base (`tax_rate_bp` = 1000, soit 111 ‰, atteint à la première fenêtre). La taxe est le seul flux qui sort des portefeuilles dans la tranche 0, et la masse de fin de fenêtre contient au moins les paiements nets de taxe de la fenêtre.
- **Part de l'argent inactif :** de 0 à 100 ‰. Mesuré : 0 ‰. Les soldes des PNJ sont proches (inégalité au plus 32 ‰) : un PNJ bloqué sur cinq représente environ 200 ‰ de la masse, et fait passer à l'orange.
- **Inégalité :** de 0 à 100 ‰. Mesuré : de 7 à 32 ‰ ; marge d'un facteur 3 environ.

`ranges.py` n'est pas un chemin protégé (décision du propriétaire, 2026-11-27) : une fourchette se modifie dans une pull request de fonctionnalité ordinaire, et seule la relecture du propriétaire rend ce changement visible.

### 7. Le panneau de métriques en CI

- Une nouvelle tâche de `ci.yml`, `panneau`, qui ne tourne que sur les pull requests (pas sur les pushes vers `main`) :
  1. elle joue la partie générée (graine 1, 100 000 ticks) avec le code de la branche (`python -m fourx.tools.panel jouer <dossier>`) ;
  2. elle récupère `main` dans un dossier à part et y joue la même partie avec le code de `main`, par la même commande ;
  3. avec le code de la branche, elle lit les segments des deux parties et calcule les cinq grandeurs sur la partie entière ;
  4. elle écrit un tableau (grandeur, `main`, branche, écart) dans le résumé de la tâche ;
  5. elle échoue si une grandeur diffère et qu'aucune version n'a changé entre `main` et la branche : ni `rules_version`, ni la `policy_version` d'un PNJ, ni `event_schema_version`. Si une version a changé, elle affiche l'écart et réussit. Si le code de la branche ne sait pas lire les segments de `main` (changement de `event_schema_version`), elle l'écrit et réussit.
- **Les cinq grandeurs :** masse monétaire en fin de partie, émission totale, destruction totale, inégalité et vitesse de circulation. Deux métriques de la page en sont exclues : l'indice de prix, non mesurable dans la tranche 0, et la part de l'argent inactif, nulle sur la partie de référence. Toutes deux restent sur la page (décision du propriétaire, confirmée le 2026-11-27).
- Comme les métriques des deux côtés sont calculées par le même code, une correction de la définition d'une métrique ne crée pas d'écart.
- Elle écrit dans le résumé de la tâche, pas dans un commentaire de pull request : aucune permission d'écriture n'est nécessaire.
- **Devenir obligatoire.** Trois éléments de M1 tiennent la liste des contrôles exigés, aujourd'hui 12 : `.github/protection-main.json` (référence), la tâche `protection` de `nuit.yml` (qui compare la protection réelle à ce fichier chaque nuit), et la copie `REFERENCE_PROTECTION` du hook Claude Code (`.claude/hooks/garde_commandes.py`), que le hook compare à ce même fichier. Passer à 13 demande de modifier les deux fichiers dans la même pull request ; la copie du hook est modifiée par le propriétaire, qui seul édite `.claude/`. Le propriétaire applique ensuite la protection : l'agent de code ne la modifie jamais (CLAUDE.md).

### 8. La page d'accueil

- **Production :** une commande de `tools` construit un dossier statique : `index.html`, et un notebook marimo exporté en HTML par section (trois : économie et jeu, parties jouées, avancement), par `marimo export html … -- <arguments>`. Chaque notebook reçoit ses dossiers de parties par ses arguments de ligne de commande (`mo.cli_args()`), et non par un champ de saisie. Chaque chiffre de la page est un lien vers le notebook qui le calcule, avec la même fonction (point 4).
- **Section « économie et jeu » (avec statut) :** la dernière partie générée. Rouge si `invariants.jsonl` contient une violation ; orange si une métrique mesurable sort de sa fourchette sur une fenêtre ; vert sinon. La phrase d'explication nomme la cause (invariant et tick, ou métrique et fenêtre). Les contrôles de nuit ne comptent pas ici : le niveau 1, §9, les rattache à l'avancement du projet.
- **Section « parties jouées » (sans statut) :** pour chaque partie jouée dont les neuf segments sont présents, sa date, sa graine, sa durée en ticks et les six métriques sur la partie entière. Les dossiers lus sont passés à la commande (`.worktrees/stable/runs/` pour la tâche planifiée).
- **Section « avancement du projet » :**
  - statut rouge si un contrôle après fusion a échoué sur `main` (niveau 1, §9) : le dernier passage de l'une des trois tâches de `nuit.yml` (`canari`, la suite canari ; `mutation-complete`, la mutation complète du noyau ; `protection`, la relecture de la protection de `main`), ou la CI du dernier commit de `main` ;
  - orange si le dernier passage de `nuit.yml` date de plus de 48 h, ou si les données GitHub sont indisponibles (`gh` non authentifié, API injoignable), avec la cause ;
  - vert sinon ;
  - sans statut : le jalon en cours (lu dans `docs/feuille-de-route.md`), les pull requests ouvertes (âge, état des contrôles), et les fusions des sept derniers jours ;
  - les données viennent de l'API GitHub, par `gh` et l'authentification déjà présente sur le portable. Aucun jeton n'entre dans le dépôt.
- **Ancienneté :** l'heure de construction est écrite dans la page. Un petit script dans la page la compare à l'heure d'ouverture et affiche, au-delà de 48 h, un bandeau orange « Données de plus de 48 h ». Les statuts des domaines ne changent pas.

### 9. La tâche planifiée

- Un minuteur systemd de l'utilisateur, sur le portable, une fois par jour, avec rattrapage au démarrage si le portable était éteint à l'heure prévue (`Persistent=true`). Les fichiers d'unité vivent dans le dépôt ; le propriétaire les installe une fois.
- La tâche met à jour un worktree dédié, détaché sur `origin/main` (sur le modèle de la cible `stable` du `Makefile`), y installe les dépendances avec le groupe `notebooks` (marimo), puis y joue la partie générée, construit la page et l'écrit dans un dossier hors du dépôt.
- Elle ne pousse rien, ne modifie aucun réglage du dépôt, et n'exécute que le code de `main`.

### 10. Ce qui change dans les paquets

- `schema` : version 1, et la description des colonnes de chaque type (point 2).
- `server` : l'écriture des segments remplace l'écriture JSONL.
- `tools` : lecture et régénération des segments, métriques, fonction des invariants, fourchettes, partie générée, panneau, page. Il peut importer `clients` et `policies` (ADR 0008, proposée) : le contrat d'imports de `tools` et le §1 du niveau 1 changent quand l'ADR est acceptée.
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
*   **Raison du rejet :** le propriétaire a choisi le renommage de chaque fichier. Ce choix lui a été présenté une seconde fois, avec l'écart qu'il créait au niveau 1, §3 (« DuckDB ne lit jamais un segment d'événements incomplet ») tant qu'un segment désignait l'ensemble des fichiers d'une partie. Il l'a maintenu en définissant le segment comme un seul fichier. Le niveau 1 renvoie le moyen à M2 sans définir le segment : cette définition tient l'exigence à la lettre, sans ADR (Technical Plan, point 3).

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

### Alternative H : un autre choix de grandeurs pour le panneau

*   **Options écartées :** trois grandeurs (masse, émission, destruction) ; deux grandeurs de jeu (ventes, refus) à la place de l'inégalité et de la vitesse ; l'indice de prix à la place de la vitesse ou de l'inégalité ; la part de l'argent inactif à la place de la vitesse ou de l'inégalité.
*   **Avantages :** trois grandeurs sont déjà calculées par `window_stats` ; des grandeurs de jeu montreraient l'effet d'un changement sur la façon de jouer ; l'argent inactif nommerait directement un PNJ bloqué ; la vitesse, déductible de la destruction et de la masse dans la tranche 0, n'apporte rien à la détection.
*   **Inconvénients :** trois grandeurs ne disent rien de la répartition de l'argent ; des grandeurs de jeu absentes de la page feraient diverger la page et le panneau ; remplacer l'inégalité ferait perdre la répartition.
*   **Raison du rejet :** le propriétaire a choisi masse monétaire, émission totale, destruction totale, inégalité et vitesse. Deux présentations ont été corrigées en chemin. La première écartait l'indice de prix par un argument faux (« constant tant que les prix sont fixes ») : il varie selon les stations où se font les ventes. La seconde ne disait pas que la part de l'argent inactif était exclue elle aussi. Après ces corrections, le propriétaire a maintenu son choix (2026-11-26, puis 2026-11-27) : l'indice et l'argent inactif restent sur la page seulement.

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

### Alternative M : un script, un module racine, ou un mode du lanceur, pour les parties générées

*   **Options écartées :** (a) un script hors du paquet ; (b) un module à la racine du paquet ; (c) un mode « partie générée » du lanceur du jeu (`python -m fourx --partie-generee`), sans écran, `tools` ne faisant que lire des dossiers de parties déjà jouées. L'option (c) a été relevée par la revue EGM (étape 5) et présentée au propriétaire le 2026-11-27.
*   **Avantages :** aucune règle d'import ni section du niveau 1 à changer ; avec (c), `src/fourx/__main__.py` assemble déjà serveur, PNJ et politiques, et `tests/rejeu/partie_reference.py` réutilise déjà sa fonction `creer_pnj`.
*   **Inconvénients :** (a) du code exécuté en production échappe aux contrats d'imports ; (b) étend un usage aujourd'hui limité au lanceur, sans que le niveau 1 le prévoie ; (c) le lanceur, prévu pour jouer, gagne un second usage, et la CI enchaîne deux commandes au lieu d'une.
*   **Raison du rejet :** le propriétaire a maintenu l'ADR 0008 (2026-11-26, puis 2026-11-27) : tout le code de l'observabilité dans un seul paquet. Pour éviter un doublon, `tests/rejeu/partie_reference.py` appellera la fonction de `tools` qui joue la partie générée (plan détaillé, point 12).

### Alternative N : un autre panier pour l'indice de prix

*   **Options écartées :** (a) un panier variable, fait des minerais vendus dans chaque fenêtre ; (b) un panier fixe pour une partie, fait des minerais vendus au moins une fois dans la partie, avec report du dernier prix connu.
*   **Avantages :** l'indice est calculable sur la partie de référence, où seul l'`ore_b` se vend.
*   **Inconvénients :** (a) s'écarte du « panier fixe » du niveau 1, §9, et l'indice change quand un minerai entre ou sort du panier sans aucun changement de prix ; (b) le panier dépend de la partie, et deux parties ne sont pas comparables.
*   **Raison du rejet :** le propriétaire a choisi un panier fixe absolu, une unité de chaque minerai du jeu (2026-11-27), en acceptant que l'indice soit « non mesurable » dans la tranche 0. Les prix affichés par les stations ne sont pas dans les événements : un indice qui les utiliserait ne se recalculerait pas à partir des événements (objectif 3).

### Alternative O : protéger le fichier des fourchettes

*   **Avantages :** aucune fourchette ne bougerait sans une pull request protégée, une revue EGM et un résumé pour le propriétaire, comme les bornes de M1 sous `tests/economie/`.
*   **Inconvénients :** changer une fourchette coûterait une pull request protégée, et une pull request de fonctionnalité qui en a besoin devrait l'attendre.
*   **Raison du rejet :** le propriétaire a choisi de ne pas protéger `ranges.py` (2026-11-27). Le risque d'une fourchette élargie sans signal est rangé dans Risks & Mitigations.

## Non-Functional Requirements

*   **Durée du panneau en CI :** deux parties de 100 000 ticks (branche et `main`), environ 30 s chacune d'après la mesure du portable ; la tâche doit rester sous 5 minutes.
*   **Déterminisme :** les métriques sont des entiers, calculées dans l'ordre des identifiants ; deux calculs sur les mêmes segments donnent les mêmes valeurs, sous deux `PYTHONHASHSEED` (vérifié en test).
*   **Aucun secret :** la page lit l'API GitHub par `gh` et son authentification locale ; aucun jeton dans le dépôt, les unités systemd ou la page.
*   **Aucune donnée du monde en ligne :** il n'existe pas avant M5 ; la page ne lit que des parties locales.
*   **Mémoire :** les événements d'une partie restent en mémoire jusqu'à sa fermeture (décision du propriétaire) ; 1 814 événements pour la partie de référence de 100 000 ticks.

## Risks & Mitigations

| Risque | Effet | Mesure |
| :-- | :-- | :-- |
| Lecture pendant les renommages des neuf fichiers d'une partie | un chiffre croisant plusieurs types est faux une fois | la page, le panneau et les notebooks lisent par la fonction de `tools`, qui exige les neuf fichiers ; seul un lecteur qui la contourne reste exposé |
| Une fourchette élargie dans une pull request de fonctionnalité | une dérive passe sans orange | `ranges.py` n'est pas protégé (décision du propriétaire) : seule la relecture du diff le rend visible ; la description de toute pull request qui touche `ranges.py` le dit en tête |
| Les tests de `tests/observabilite/` modifiés avant leur protection | un test affaibli entre sa création et le palier 5 | ils ne sont créés qu'aux points 9 et 10, et protégés au point 12 ; le propriétaire relit leur création |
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

Le plan suit le circuit des pull requests de `CLAUDE.md` : une seule pull request de chaque type ouverte à la fois ; une pull request de fonctionnalité ne s'ouvre qu'après la fusion de la pull request de scénarios correspondante ; une pull request de fonctionnalité ne touche aucun chemin protégé (la liste qui fait foi est `.github/chemins-proteges.txt`). Deux conséquences :
- le passage du JSONL au Parquet se fait en trois temps, parce que des tests protégés lisent aujourd'hui `events.jsonl` (`tests/rejeu/partie_reference.py`, `tests/scenarios/steps/steps_partie.py`, `tests/scenarios/steps/steps_rejeu.py`) : d'abord la fonction de lecture sur le JSONL, puis les tests protégés passent à cette fonction, enfin l'écriture passe au Parquet ;
- les tests de `tests/observabilite/` sont créés par des pull requests de fonctionnalité, puis protégés au palier 5, une fois fusionnés.

### Palier 1 : documents

#### 1. Action : ce document, l'ADR 0008 et la revue (pull request protégée)

*   `docs/designs/niveau-2-m2-observabilite.md` (Create) : ce document, au statut Proposed.
*   `docs/adr/0008-tools-importe-clients-et-policies.md` (Create) : l'ADR, au statut « proposée ».
*   `docs/adr/README.md` (Modify) : la ligne 0008 dans l'index.
*   `docs/feuille-de-route.md` (Modify) : M2 passe à « en revue ».
*   `docs/revues/2026-11-26-niveau-2-m2-observabilite/` (Create) : les rapports de la revue EGM complète (étapes 5 à 9).

#### 2. Action : approbation (pull request protégée, sur décision du propriétaire)

*   `docs/designs/niveau-2-m2-observabilite.md` (Modify) : statut Approved.
*   `docs/adr/0008-tools-importe-clients-et-policies.md` et `docs/adr/README.md` (Modify) : « acceptée ».
*   `docs/designs/architecture-niveau-1.md` (Modify) : §1, tableau des paquets et schéma : `tools` peut importer `clients` et `policies`.
*   `docs/glossaire.md` (Modify) : paquet `tools` ; nouveaux termes : segment d'événements, partie générée, partie jouée, version stable, panneau de métriques, indice de prix, vitesse de circulation, part de l'argent inactif, inégalité des portefeuilles, bandeau d'ancienneté ; `T_inactif` reçoit son nom définitif.
*   `docs/feuille-de-route.md` (Modify) : M2 passe à « approuvé ».

### Palier 2 : outillage (pull request protégée)

#### 3. Action : contrat d'imports et dépendances

*   `.importlinter` (Modify) : le contrat `tools` n'interdit plus que `fourx.training`.
*   `pyproject.toml` (Modify) : `duckdb==2.0.0` passe du groupe `notebooks` aux dépendances du jeu ; marimo reste dans `notebooks`.
*   `uv.lock` (Modify) : régénéré par `uv lock`, sans autre changement de version (`exclude-newer` inchangé). pyarrow n'y entre pas.

### Palier 3 : scénarios (pull request de scénarios)

#### 4. Action : scénarios de M2, en attente

*   `tests/scenarios/observabilite.feature` (Create) : scénarios en français, en attente :
    - « Une partie fermée laisse un segment par type d'événement, et aucun fichier temporaire » ;
    - « Une partie interrompue ne laisse aucun segment lisible, et ses segments se régénèrent depuis son journal » ;
    - « Chaque chiffre de la page se recalcule à partir des seuls segments de la partie générée » ;
    - « Le domaine économie et jeu passe au rouge quand la partie générée a relevé une violation d'invariant » ;
    - « Le domaine économie et jeu passe à l'orange quand une métrique sort de sa fourchette » ;
    - « L'indice de prix est non mesurable tant qu'un minerai ne s'est jamais vendu, et n'a alors pas de statut » ;
    - « Le domaine avancement passe au rouge quand une tâche de nuit ou la CI de main a échoué, et à l'orange quand la dernière nuit a plus de 48 h » ;
    - « Le panneau échoue quand une grandeur change sans changement de version » ;
    - « Le panneau réussit et montre l'écart quand rules_version change ».
*   `tests/scenarios/steps/steps_observabilite.py` (Create) : leurs définitions d'étapes. L'état GitHub est simulé par un fichier de réponses de test, jamais par un appel réseau.
*   `tests/scenarios/en_attente.txt` (Modify) : les scénarios ci-dessus.

### Palier 4 : fonctionnalités

#### 5. Action : la fonction de lecture, sur le JSONL (pull request de fonctionnalité)

*   `src/fourx/tools/segments.py` (Create) : `read_events(run_dir)`, qui lit pour l'instant `events.jsonl` et rend les objets `Event` dans l'ordre (`tick`, `seq`).
*   `tests/tools/test_segments.py` (Create) : lecture d'un dossier de partie de test.

#### 6. Action : les tests protégés lisent par `read_events` (pull request protégée, puis pull request de scénarios)

*   `tests/rejeu/partie_reference.py` (Modify, protégée) : lit les événements par `fourx.tools.segments.read_events` au lieu de `events.jsonl`.
*   `tests/scenarios/steps/steps_partie.py`, `tests/scenarios/steps/steps_rejeu.py` (Modify, pull request de scénarios, sans scénario nouveau) : même changement.

#### 7. Action : le passage au Parquet (pull request de fonctionnalité)

*   `src/fourx/schema/events.py` (Modify) : `EVENT_SCHEMA_VERSION = 1` ; une fonction qui donne, pour chaque type, le nom de sa table et ses colonnes ordonnées avec leurs types DuckDB, déduites des types `msgspec`.
*   `src/fourx/server/events_writer.py` (Modify) : garde les événements en mémoire par type ; à la fermeture, charge chaque type dans une table DuckDB en mémoire, l'écrit par `COPY … TO 'events/<type>.parquet.tmp' (FORMAT PARQUET)`, puis le renomme ; écrit un fichier vide pour un type sans événement ; n'écrit plus `events.jsonl`.
*   `src/fourx/server/game.py` (Modify) : crée le dossier `events/`. Aucun nettoyage d'autres dossiers.
*   `src/fourx/tools/segments.py` (Modify) : `read_events` lit les neuf segments avec DuckDB et refuse une partie incomplète ; `complete(run_dir)` dit si les neuf fichiers sont présents ; régénération des segments d'une partie depuis son journal et son instantané (`replay_orders`), qui supprime d'abord les `.tmp` de ce seul dossier : `python -m fourx.tools.segments regenerer <dossier>`.
*   `notebooks/economie_m1.py` (Delete) et `notebooks/economie.py` (Create) : le notebook de l'économie lit les segments par `read_events` ; son dossier de partie lui arrive par ses arguments (`mo.cli_args()`).
*   `tests/schema/test_schema.py`, `tests/server/test_evenements.py` (Modify) et `tests/tools/test_segments.py` (Modify) : aller-retour exact écriture-lecture pour chaque type ; fichier vide par type ; aucun `.tmp` lisible ; interruption simulée avant chaque renommage ; régénération identique aux segments d'origine. Ces tests tournent dans l'environnement de la CI, où pyarrow n'est pas installé.
*   `tests/scenarios/en_attente.txt` (Modify) : retire les deux premiers scénarios.

#### 8. Action : métriques, invariants et fourchettes (pull request de fonctionnalité)

*   `src/fourx/tools/economy.py` (Modify) : `window_stats` est étendue (argent sorti des portefeuilles, soldes de fin de fenêtre, dernière écriture de chaque portefeuille, prix par minerai), sans changer ses grandeurs existantes, que les bornes de M1 utilisent.
*   `src/fourx/tools/metrics.py` (Create) : les six métriques du Technical Plan, point 4, par fenêtre et sur la partie entière, en fonctions Python sur les objets `Event`, en entiers (`//`) ; l'indice de prix rend « non mesurable » tant qu'un minerai du panier ne s'est jamais vendu.
*   `src/fourx/tools/invariants.py` (Create) : `check_invariants(avant, après, événements)`, les trois invariants du niveau 1, §4, sur les états ; rend la liste des violations.
*   `tests/proprietes/test_proprietes.py` (Modify, chemin non protégé) : appelle `check_invariants` au lieu de sa copie.
*   `src/fourx/tools/ranges.py` (Create) : `idle_threshold_ticks = 10_000`, et les fourchettes du Technical Plan, point 6, bornes incluses. Masse monétaire, émission et destruction : les bornes de M1, calculées par la même méthode que `tests/economie/bornes.py`, depuis le monde de la graine 1 et les réglages ; indice de prix : de `1000 × Σ prix minimaux ÷ Σ prix maximaux` à `1000 × Σ prix maximaux ÷ Σ prix minimaux` sur les stations, lus dans les réglages ; vitesse de circulation : de 0 à `1000 × tax_rate_bp ÷ (10 000 − tax_rate_bp)` ; argent inactif : de 0 à 100 ‰ ; inégalité : de 0 à 100 ‰.
*   `notebooks/economie.py` (Modify) : affiche les six métriques par fenêtre, les fourchettes et les violations d'invariants, en appelant les mêmes fonctions.
*   `tests/tools/test_metrics.py`, `tests/tools/test_invariants.py` (Create) : chaque métrique sur des événements construits à la main, dont les cas limites (aucune vente, un minerai jamais vendu, un seul portefeuille, masse nulle) ; la règle « tout compte autre que l'émission et la destruction est un portefeuille personnel » ; chaque violation d'invariant détectée ; mêmes valeurs sous deux `PYTHONHASHSEED`.
*   `tests/scenarios/en_attente.txt` (Modify) : retire les scénarios des statuts du domaine économie et de l'indice.

#### 9. Action : la partie générée et le panneau (pull request de fonctionnalité)

*   `src/fourx/tools/generated_game.py` (Create) : `play(runs_dir, tunables, seed=1, ticks=100_000)` joue la partie générée (ses PNJ par l'hôte des PNJ et `scripted_miner`, serveur sans horloge), appelle `check_invariants` à chaque tick et écrit `invariants.jsonl` ; possible depuis l'ADR 0008.
*   `src/fourx/tools/panel.py` (Create) : `python -m fourx.tools.panel jouer <dossier>` joue la partie générée avec le code de l'arbre courant ; `python -m fourx.tools.panel comparer <dossier main> <dossier branche>` lit les segments des deux parties avec le code de l'arbre courant, calcule les cinq grandeurs, lit les versions des deux côtés (`rules_version`, `policy_version` des PNJ, `event_schema_version`), écrit le tableau en Markdown et sort en erreur selon la règle du Technical Plan, point 7.
*   `tests/observabilite/test_panneau.py` (Create) : la règle de sortie, cas par cas, sur des grandeurs et des versions construites à la main ; le cas des segments de `main` illisibles par la branche.
*   `tests/scenarios/en_attente.txt` (Modify) : retire les scénarios du panneau.

#### 10. Action : la page d'accueil (pull request de fonctionnalité)

*   `src/fourx/tools/homepage.py` (Create) : `python -m fourx.tools.homepage --sortie <dossier> --partie-generee <dossier> --parties <dossier>...` : statuts et phrases des trois sections (Technical Plan, point 8), `index.html` avec l'heure de construction et le script du bandeau, export des trois notebooks par `marimo export html … -- <arguments>`.
*   `src/fourx/tools/github_status.py` (Create) : lit par `gh api` le dernier passage de chacune des trois tâches de `nuit.yml` et celui de `ci.yml` sur `main`, les pull requests ouvertes et les fusions des sept derniers jours ; rend une structure simple, avec un état « indisponible » si `gh` échoue.
*   `notebooks/avancement.py`, `notebooks/parties.py` (Create) : un notebook par section, avec `notebooks/economie.py`, qui appellent les mêmes fonctions que la page.
*   `tests/tools/test_homepage.py`, `tests/tools/test_github_status.py` (Create) : statuts cas par cas ; heure de construction et seuil de 48 h présents dans la page ; réponses GitHub enregistrées, aucun appel réseau.
*   `tests/observabilite/test_recalcul.py` (Create) : les deux tests de l'objectif 3 (dossier `events/` seul, et événements construits à la main).
*   `tests/scenarios/en_attente.txt` (Modify) : retire les derniers scénarios.

#### 11. Action : la tâche planifiée (pull request de fonctionnalité)

*   `Makefile` (Modify) : cible `accueil` : met à jour le worktree `.worktrees/accueil`, détaché sur `origin/main` (comme `stable`), y lance `uv sync --locked --group notebooks`, joue la partie générée et construit la page dans `~/.local/share/fourx/accueil/`, avec les parties jouées de `.worktrees/stable/runs/`.
*   `outils/systemd/fourx-accueil.service`, `outils/systemd/fourx-accueil.timer` (Create) : `make accueil` chaque jour à 06 h 00, `Persistent=true`.
*   `README.md` (Modify) : installation du minuteur (trois commandes `systemctl --user`) et ouverture de la page.

### Palier 5 : le contrôle obligatoire et les protections (pull request protégée, puis pull request de scénarios)

#### 12. Action : la tâche `panneau`, sa protection, son canari, et les fichiers protégés

*   `.github/workflows/ci.yml` (Modify) : tâche `panneau`, seulement sur `pull_request` : récupère `main` dans un dossier à part, lance `panel jouer` dans chaque arbre, puis `panel comparer` avec le code de la branche, et écrit le résumé.
*   `.github/protection-main.json` (Modify) : ajoute `panneau` aux contrôles exigés (13).
*   `.claude/hooks/garde_commandes.py` (Modify, par le propriétaire, dans la même pull request) : ajoute `panneau` à `REFERENCE_PROTECTION`, sans quoi le hook et `tests-outillage` refusent la nouvelle `protection-main.json`. L'agent de code n'édite pas `.claude/` : le propriétaire lève la règle `deny`, fait la modification, remet la règle (CLAUDE.md).
*   `.github/scripts/canaris.py` (Modify) : ajoute à `COMMANDES` une commande `panneau`, qui joue la partie générée dans `{base}` et dans le clone modifié, puis compare.
*   `.github/canaris/metrique-sans-version.json` (Create) : un bug volontaire qui change la politique des PNJ sans changer leur `policy_version` ; contrôle attendu : `panneau`.
*   `.github/chemins-proteges.txt` (Modify) : ajoute `tests/observabilite/**`, désormais fusionnés.
*   `tests/rejeu/partie_reference.py` (Modify) : `jouer` appelle `fourx.tools.generated_game.play`, pour qu'il n'existe qu'une seule définition de la partie générée.
*   `tests/scenarios/steps/steps_noyau.py` (Modify, pull request de scénarios séparée, sans scénario nouveau) : `verifier_invariants` appelle `check_invariants`.
*   Protection de `main` : le propriétaire l'applique avec les 13 contrôles ; l'agent de code ne modifie jamais la protection.

### Palier 6 : compte rendu

#### 13. Action : essai, preuves et compte rendu de M2

*   Essai E6 : une pull request d'essai qui applique le canari `metrique-sans-version` ; la tâche `panneau` doit échouer et la fusion, tentée par le propriétaire en administrateur dans la session, être refusée.
*   `docs/revues/<date>-compte-rendu-m2/compte-rendu-m2.md` (Create, pull request protégée) : objectifs et preuves (liens CI), essai E6, verdict du propriétaire sur la page réelle (CUJ 5) et sur le bandeau (objectif 6).
*   `docs/feuille-de-route.md` (Modify, sur décision du propriétaire) : M2 « livré », « Jalon en cours » : M3.

### Verification Plan

*   **Contrôles de CI :** les 12 contrôles de M1 restent verts à chaque pull request ; `panneau` devient le 13e au palier 5.
*   **Tests nouveaux :** points 5 et 7 à 10 ; les tests de recalcul et du panneau vivent sous `tests/observabilite/`, protégé au point 12.
*   **Scénarios :** les neuf scénarios du point 4 passent tous, et `en_attente.txt` n'en contient plus aucun de M2.
*   **Canari :** la tâche de nuit `canari` attrape `metrique-sans-version` dès le palier 5.
*   **Essai E6 :** la tâche `panneau` rouge, et le refus de fusion de GitHub cité dans le compte rendu.
*   **Manuel :** le propriétaire ouvre la page réelle (CUJ 5) et une page construite avec une heure ancienne (bandeau), et rend son verdict.
*   **Critère de sortie (niveau 1, §11) :** le CUJ 5 passe, et chaque chiffre de jeu ou d'économie se recalcule à partir des événements (`tests/observabilite/test_recalcul.py`).
