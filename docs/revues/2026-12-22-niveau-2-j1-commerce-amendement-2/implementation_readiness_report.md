# Étape 9 : revue de préparation à l'implémentation de l'amendement 2

- **Cible :** /home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md, lignes 1037 à 1935 (plan détaillé). Seuls les passages de l'amendement 2 sont relus :
  - la préface ;
  - « Interfaces (amendement 2) » ;
  - les points 8 decies à 8 novodecies ;
  - le palier 4.
- **Version relue :** commit 9fbe3b4.
- **Relecteurs, tous terminés :**

  | Relecteur | Norme | Bloquants | Majeurs | Détails |
  | :-- | :-- | --: | --: | --: |
  | egm-implementation-readiness (R) | implementation-readiness-standard | 4 | 12 | 4 |
  | egm-codebase-details (B, M, N) | implementation-readiness-standard | 4 | 13 | 6 |
  | egm-style (ST) | persona | 1 | 12 | 6 groupes |

- **Après fusion des doublons :** 4 bloquants, 24 majeurs, une vingtaine de détails.
- **Verdict commun :** le plan n'est pas prêt.

## Vérification de l'agent

J'ai vérifié dans le code les preuves des bloquants. Elles sont exactes :

| Fichier | Ce qu'il contient |
| :-- | :-- |
| `tests/economie/test_prix.py:127` | `assert not any(any(s.stocks) for s in initial.stations), "le calcul part de stocks nuls"` |
| `tests/rejeu/test_partie_reference.py:27` | `COURTS = {"jump_ticks": 5, "mining_rate": 50}` |
| `tests/rejeu/test_partie_reference.py:93` et `:164` | `deposit_stock` et `regen_ticks`, remplacés au niveau du monde |
| `tests/scenarios/partie.feature:5`, `:31`, `:39` | `mining_rate` |
| `tests/economie/test_bornes.py:95`, `:151`, `:177` | `mining_rate` |
| `tests/economie/test_bornes.py:101` | `emission_max = 1_748_000` |
| `tests/economie/test_bornes.py:163` | `o.base_prices` |
| `setup.cfg` | `do_not_mutate` exclut les vues de `clients/`, dont `market_view.py` |

Tous ces fichiers sont des chemins protégés (/home/ezpk/Projects/4X/.github/chemins-proteges.txt).

## La cause commune

Les lots A et C retirent ou déplacent des noms que des tests protégés emploient encore :
- au lot A : `base_prices`, `start_stock`, `deposit_stock`, `regen_ticks`, les clés `ore_a` et `ore_b` ;
- au lot C : `mining_rate`, `full_stock`, `ladder_block`.

Une pull request de fonctionnalité n'a pas le droit de toucher ces tests. Le plan doit donc, pour chaque lot :
- les inscrire dans une pull request protégée ou de scénarios ;
- dire comment ils restent valables avant et après le code.

Le point 8 duodecies bis retire `compat_j1.py` dès le lot B. Il retire ainsi le moyen que l'amendement 1 avait choisi pour ce problème, sans le remplacer.

## 🔴 Bloquants

**I1 (R1, B4). Rien ne garantit que les tests protégés restent valables avant et après chaque lot.**
- **La couche de compatibilité :** `compat_j1.py` est retiré au lot B. Or :
  - le lot A retire `Item.base_prices` et `Item.start_stock`, et déplace les réglages de gisement vers chaque objet ;
  - `steps_noyau.py` construit `Tunables` et `Ship` champ par champ (lignes 39 à 54, 112 et 143), et `tests/aide_monde.py:121` construit `Station`.
- **Le renommage des clés :** le point 8 sexdecies renomme `ore_a` en `ore_1` dans les scénarios. Mais `tunables.toml` garde `ore_a` jusqu'au point 8 septdecies. Entre les deux, `partie.feature` et `ecrans.feature`, qui jouent sur `tunables.toml`, échouent sur `main`.
- **Le lot C :** `Mine` est refusé sans module. Les vaisseaux construits par les étapes, qui n'ont pas de `module_ids`, ne minent plus.
- **Les champs nouveaux** n'ont pas de valeur par défaut : `Item.kind`, `deposits`, `consumed`, `stations_trading`, `start_stock_min` et `start_stock_max`, `Station.traded`, `Station.price_coefficients_bp`, `Ship.module_ids`. L'amendement 1 avait réglé ce cas par des valeurs par défaut (ligne 1046). L'amendement 2 n'a pas de « Difficulté principale ».

**I2 (B1, B2, B3, R2, R3, R16). Des tests protégés qui cassent ne sont dans aucune pull request du plan.**

| Fichier | Lot où il casse | Cause |
| :-- | :-- | :-- |
| `tests/economie/test_bornes.py` | B, A, C | il fige le monde de la graine 1 ; il lit `base_prices` et `mining_rate` |
| `tests/economie/test_prix.py` | A, C | stocks de départ nuls ; `full_stock` global |
| `tests/rejeu/test_partie_reference.py` | A, C | `deposit_stock`, `regen_ticks`, `mining_rate` |
| `partie.feature`, `ecrans.feature`, `steps_partie.py`, `steps_observabilite.py`, `steps_ecrans.py` | C | `mining_rate` = 10 pour accélérer, et « minage = cargo_capacity ÷ mining_rate » |
| `tests/tools/test_ranges.py` (non protégé, mais absent du lot B) | B | `velocity=(0, 3780)` sur la graine 1 |

- **Correction :** inscrire chaque fichier dans la pull request protégée de son lot (8 quindecies, 8 septdecies bis, 8 novodecies bis) ou dans sa pull request de scénarios (8 sexdecies, 8 octodecies).
- **Le minage des scénarios :** sans `mining_rate`, il faut aussi dire comment ils restent rapides.

**I3 (R4, M10, ST3, M1). « Interfaces (amendement 2) » se réduit à une liste de noms.**
- **Ce qui manque :** tout ce que l'amendement 1 fixait (lignes 1128 à 1272) :
  - les champs, étiquettes msgspec, types et visibilités de `FitModule`, `UnfitModule`, `ModuleFitted`, `ModuleUnfitted` et `ItemGranted`, avec l'énumération de son lieu, et sa station quand le lieu est le hangar ;
  - les membres de `ItemKind` ;
  - les types de `Ship.module_ids`, `Station.traded` et `Station.price_coefficients_bp` ;
  - les champs et défauts de `Item` et de `Tunables` ;
  - la fonction du prix de base par coefficient ;
  - la fonction de `schema/roles.py` et son énumération des métiers. `schema` ne peut pas importer `Tunables`, qui vit dans `core`. Les arguments doivent donc être des entiers ;
  - la signature de `decide_for`. Celle de la spécification, `decide_for(npc_ids, tunables, npc_count)`, ferait importer `core` par `policies`, ce que `.importlinter` interdit ;
  - les champs nouveaux de l'observation ;
  - le type rendu par `observe_public` ;
  - les méthodes de `ClientModel` ;
  - les noms retirés et le lot de chaque entrée.
- **Pourquoi c'est bloquant :** les pull requests de scénarios sont écrites avant le code. Les noms qu'elles emploient ne pourront plus changer dans la pull request de fonctionnalité.

**I4 (ST1, R5). Le point 8 duodecies attend de `rejeu` et `panneau` une preuve qu'ils ne peuvent pas donner.**
- L'allègement est versé dans la pull request du point 8 quaterdecies, qui régénère les empreintes de référence.
- `rejeu` rejoue le journal des ordres, sans les politiques : une observation fausse n'y change rien.
- **Correction :**
  - la preuve vient du test d'égalité de `test_observe.py` ;
  - sur la branche, les références sont régénérées avant les commits d'allègement, puis la partie générée est rejouée à l'identique, octet pour octet ;
  - les lignes 1704 et 1929 sont corrigées.

## 🟡 Majeurs

### Les fichiers qui manquent

- **`decide_for` (M1, R6, ST13) :**
  - ses appelants manquent au point 8 novodecies : `__main__.py:69` et `:98`, `tools/generated_game.py:50`, `tests/tools/test_essai.py`, `tests/test_point_d_entree.py`, `tests/tools/test_generated_game.py` ;
  - la provenance de `npc_count` dans `core` n'est pas dite (`world.npc_count`).
- **Les versions (M2, R11) :** `core/version.py`, `core/snapshot.py`, `schema/protocol.py`, `server/order_log.py`, `schema/events.py`, `POLICY_VERSION` et `HAULER_POLICY_VERSION` n'ont pas de valeur cible par lot. Les tests qui figent ces valeurs ne sont pas listés : `tests/core/test_versions.py`, `test_monde_version_empreintes.py`, `tests/schema/test_schema.py`, `tests/server/test_versions_journal.py`.
- **Les aides de test (M3) :** `tests/aide_monde.py`, `tests/aide_observation.py`, `tests/aide_evenements.py`.
- **Les lecteurs d'objets du lot A (M6, R7, M8) :**
  - `clients/market.py:67-68` (`base_price`) et `clients/analysis.py:41` (couleur `ore_a`) manquent ;
  - `texts.minerai(ore_id)` n'a pas d'observation. Il faut réutiliser `texts.objet` et lister ses appelants : `current.py`, `frames.py`, `model.py` ;
  - le plan cite `MINERAIS = 2`, qui n'existe pas. Le code réel est `("a", "b")`, dans `textual_app.py:1056-1060`.
- **Les lecteurs du lot C (M5, M7, R7) :**
  - `full_stock` et `ladder_block` : `core/step.py:1105`, `core/market/ladder.py`, `core/tunables.py:61-65`, `core/observe.py`, `clients/market.py`, `price_history.py`, `texts.py`, `tools/ranges.py` ;
  - `mining_rate` : `clients/model.py:302-310`, `clients/texts.py:224`, `schema/observation.py:108`.
  - Il faut aussi trancher : les champs globaux restent-ils, et comme valeurs par défaut ?
- **L'ADR 0004 (M11, R10) :** le fichier et sa ligne dans `docs/adr/README.md` manquent au point 8 undecies.
- **Les références (R18) :** il faut ajouter `rules-<n-1>/` (Delete) à côté de `rules-<n>/` (Create).

### Les décisions laissées à l'agent de code

- **`MiningStarted.rate` et `ore_id` (M4, R19) :** que porte `rate` sans `mining_rate` ? `Mine.ore_id`, `Deposit.ore_id` et `mining_ore_id` gardent-ils leur nom, alors qu'ils portent aussi du gaz et du plasma ? La ligne 1116 devient fausse.
- **Les tirages de `world.generate` (M9, R12) :** il faut fixer :
  - l'entité et les candidats de chaque motif ;
  - le tirage sans remise ;
  - la ressource de chaque gisement (aujourd'hui, la parité de l'identifiant) ;
  - le sort de `GISEMENTS_PAR_MINERAI`, `NOMBRE_DE_MINERAIS` et du motif `deposit_count` ;
  - la réutilisation de `_placer`.
- **Le contrôle du déterminisme (R8) :** `tests/core/test_determinisme_statique.py`, un fichier protégé, n'analyse que `core/` et `schema/market.py`. `schema/roles.py` y échappe. Il faut une pull request protégée, ou placer la règle dans `schema/market.py`.
- **Les tests de mutation (R9) :** `clients/equipment_view.py` doit-il être exclu, comme les autres vues ? Si oui, `setup.cfg` et `tests/outillage/test_mutation.py`, deux fichiers protégés, demandent une pull request protégée.
- **`consumption_bp` (R13) :** il manque les graines, la durée, l'outil, la règle d'arrêt, et l'accord du propriétaire sur la valeur. J1 le demandait (ligne 1345).
- **Les situations d'essai (M12, R14) :**
  - les plafonds des sept situations existantes sont à remesurer à chaque lot ;
  - au lot C, le gisement visé par les pilotes doit être d'une sorte que l'équipement extrait.
- **Les choix d'interface (R17) :** icônes, teintes, touches du service Équipement et forme de la barre de la soute sont renvoyés à une charte que la même pull request écrit. Il faut les donner, ou dire que ton essai les tranche.
- **`ranges.py` au lot B (R16, N1) :** « si la formule dépend… » laisse la décision à l'agent de code. Il faut trancher.

### Les scénarios

- **S8 précisé (R15, ST11) :** il ne reprend pas l'absence de `NO_MODULE_FOR_RESOURCE` pour un PNJ, que demande l'objectif 28. Le palier 4 ne compte pas les échanges de gaz des transporteurs, ni ce qu'il reste du stock de modules.
- **S9 précisé (M13, ST11) :**
  - les montants 870 et 1251 dépendent de deux prix de base par station ;
  - « un carnet dans chaque station » contredit `stations_trading` ;
  - il faut le réécrire en entier.
- **S11 (ST9) :** « le plasma par deux » se lit de deux façons, et on ne sait pas si `traded_per_station` compte le plasma.
- **S12 (ST10) :** la définition du prix de base est circulaire, et le texte emploie « placer » au lieu de « présenter ».

### La rédaction

- **ST2, R20 :** l'ordre d'exécution ne suit pas les numéros, et la préface dit le contraire (ligne 1039). Il faut une liste d'exécution explicite.
- **ST4 :** `traded` a trois sens (`Slice.traded`, un motif, `Station.traded`), et « motif » se confond avec `Reason`.
- **ST5 :** « point N » est ambigu dans le plan. Il faut écrire « Technical Plan, point N ».
- **ST6 :** « tests d'outillage » ne désigne pas les fichiers visés.
- **ST7 :** la phrase sur l'ébauche du 2026-12-10 lui prête 4 à 6 stations, alors qu'elle en prévoyait 11 à 13.
- **ST8 :** la liste du glossaire est incomplète, et l'entrée « invariant 3 » n'existe pas.
- **ST12 :** la phrase sur la borne d'émission se lit de deux façons. Il faut la découper en trois puces.

## 🟢 Détails

- **ST13 :** `station_view.py` est cité deux fois, et les marques Create et Modify sont mélangées (aussi N4).
- **N2 :** « un gisement au plus par système » est déjà vrai par `world._placer`.
- **N3 :** le brouillon à supprimer n'existe pas, et l'ADR 0019 existe déjà.
- **N5 :** la mesure ne compte ni le vérificateur d'invariants, ni les empreintes, ni le journal.
- **N6 :** les canaris `portefeuille-d-un-autre-acteur` et `taille-du-monde-par-hash` cherchent des ancres dans `observe.py` et `world.py`.
- **ST14 à ST19 :** termes, repères relatifs, phrases longues, en-tête `start_stock_min` à `max`, « circuit complet », palier 4.

## Ce qui est en ordre

- L'ordre des types de pull request.
- Aucune pull request de fonctionnalité ne touche un chemin protégé, sauf `tests/references/`.
- La table des contrôles de `FitModule`, `UnfitModule` et `Mine`.
- La règle des métiers et le changeur.
- Les décomptes et chemins vérifiés par egm-codebase-details : les 101 occurrences de `ore_a` et `ore_b`, `observe` et `game.py`, `ci.yml:195`, les cinq versions de `versions.py`.
