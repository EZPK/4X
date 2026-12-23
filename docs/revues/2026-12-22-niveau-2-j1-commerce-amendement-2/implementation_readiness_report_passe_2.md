# Étape 9, seconde passe : revue de préparation à l'implémentation de l'amendement 2

- **Cible :** /home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md, lignes 1037 à 2107, version f6d41f5. Seuls les passages de l'amendement 2 sont relus :
  - la préface ;
  - « Interfaces (amendement 2) » ;
  - les paliers 3 quinquies à 3 octies bis ;
  - le palier 4 ;
  - le Technical Plan, point 6.
- **Relecteurs :** les mêmes trois qu'à la première passe.

  | Relecteur | Bloquants | Majeurs | Détails |
  | :-- | --: | --: | --: |
  | egm-implementation-readiness | 1 | 9 | 12 |
  | egm-codebase-details | 2 | 10 | 8 |
  | egm-style | 1 | 14 | 9 |

- **Après fusion des doublons :** 3 bloquants, 17 majeurs, une vingtaine de détails.
- **Limite atteinte :** c'est la seule seconde passe permise par l'étape 9. Il n'y en aura pas de troisième.

## Ce que les corrections ont réglé

Les relecteurs reconnaissent comme résolus ou presque :
- l'inscription de chaque test protégé dans la pull request de son lot ;
- les tables d'interfaces ;
- `decide_for` et le contrat d'imports ;
- les tirages de `world.generate` ;
- l'ADR 0004 et les `rules-<n-1>/` ;
- la procédure de `consumption_bp` ;
- les situations d'essai ;
- l'ordre d'exécution ;
- S9, S11 et S12.

Pour S9, le coefficient tombe juste : 30 × 10 000 ÷ 20 = 15 000 (`marche.feature:187`). La réserve des « Écarts à l'application » est donc sans objet.

## Vérification de l'agent

J'ai vérifié dans le code les preuves des bloquants :
- `src/fourx/clients/analysis.py:41` : `COULEURS_DES_STATIONS = ("accent", "station", "ore_a", "succes")`. Le tuple a 4 couleurs, lues par rang de station aux lignes 80, 113 et 131.
- `tests/scenarios/steps/steps_noyau.py:39` : `"mining_rate": 10`.
- `tests/scenarios/noyau.feature:27-30` : 90, puis 100 unités de `ore_a` après 9, puis 10 ticks.
- `tests/aide_monde.py:36` : `deposits_min=4`.

## 🔴 Bloquants

**J1. Le lot B fait planter la fenêtre d'analyse dès 5 stations** (egm-codebase-details).
- **La cause :** `analysis.py` lit `COULEURS_DES_STATIONS[rang]`, et le tuple n'a que 4 couleurs. Le lot B tire 4 à 6 stations, ce qui contredit « chaque lot laisse le jeu jouable ».
- **Correction :** ajouter au point 8 quaterdecies `clients/analysis.py`, son test et `palette.py` (Modify), avec une règle fixée. Deux règles possibles :
  - la couleur est prise au rang modulo 4 ;
  - six couleurs, avec leurs couples de contraste dans `GRAPHIC_PAIRS` et `test_palette.py`.

**J2. Au lot C, les scénarios du noyau et les réglages de test n'ont pas de module à monter** (les relecteurs de préparation et du code).
- **Le minage du noyau :** `noyau.feature` attend 10 unités par tick (`mining_rate` = 10 dans `steps_noyau.py`). Avec au plus 2 modules d'une unité par tick, ce rythme est impossible. Ces scénarios ne sont pas dans le point 8 octodecies.
- **Les réglages de test :** ceux de `compat_j1.py`, `steps_noyau.py` et `tests/aide_monde.py` n'ont que deux minerais, sans aucun objet module. Le plan compte pourtant sur un `module_mine_ore` monté par `compat_j1.py`, et par `step` à la création d'un vaisseau.
- **Le plan ne dit pas :**
  - quels modules entrent dans les réglages de test, avec quelles valeurs, et à quel rang (après `objets_en_plus` et `item_c`, à cause de la règle « ressources avant modules ») ;
  - comment les soutes et les stocks à deux objets des aides s'allongent ;
  - ce que fait `step` quand la clé `module_mine_ore` est absente.
- **Le cas de `test_bornes.py` :** `test_bornes.py:151` et `:177` (`mining_rate` = 3 et 5000) n'ont pas de remplacement possible avec des modules.
- **Correction :** au point 8 octodecies :
  - ajouter `noyau.feature`, et recenser les nombres de minage de `observabilite.feature` et `rejeu.feature` ;
  - fixer l'objet module de test dans `compat_j1.py` et dans les aides ;
  - fixer le sort de `test_bornes.py:151` et `:177`.

**J3. La preuve de l'allègement et le retrait de `compat_j1.py` se contredisent d'une partie du plan à l'autre** (les trois relecteurs).
- **La preuve :**
  - la ligne 2101 dit encore « aucune empreinte de référence ne change ; c'est la preuve… » ;
  - cela contredit la ligne 1812, où la preuve est le test d'égalité de `tests/core/test_observe.py`.
- **Le retrait de `compat_j1.py` :**
  - les lignes 2089 et 2095 imposent toujours le retrait « par les premières pull requests de tests du prochain amendement », ce qui contredit Q1 ;
  - la ligne 1077 n'en prévoit qu'une. Or il en faut deux, la protégée puis celle de scénarios, car `tests/economie/bornes.py:43` importe `compat_j1`.
- **Correction :**
  - réécrire la ligne 2101 ;
  - ajouter au palier 4, « amendement 2, précisé », une phrase qui remplace la règle de 2095 ;
  - aligner la ligne 1077.

## 🟡 Majeurs

### Compatibilité et valeurs par défaut

- **K1. Deux défauts ne gardent pas le comportement de l'amendement 1.**
  - **`traded_per_station` à 0 :** les tirages 3 et 4 ne donnent alors qu'une station par objet. Il faut écrire « 0 : tirages 3 à 5 sautés, `traded_items` contient tous les objets ».
  - **`Item.deposits` à 0 :** aucun gisement sur les réglages faits à la main. `aide_monde.py`, `steps_noyau.py`, `test_monde_version_empreintes.py` et `test_entiers_64_bits.py` doivent donner `deposits` à chaque objet.
- **K2. `compat_j1.construire_tunables` doit ignorer les réglages retirés** (`deposits_min`, `deposits_max`, puis `mining_rate`). Il ne doit garder que les clés de `_champs(Tunables)`. Sinon, `TypeError`.
- **K3. Au lot A, les scénarios joués sur `tunables.toml` cassent.**
  - `partie.feature` vend `ore_b` « à la station 2 », qui peut ne pas l'échanger.
  - Le `deposit_stock` global de « gisements vides » n'agit plus.
  - **Correction :** `compat_j1.a_prix_fixes`, ou une fonction voisine, met `traded_per_station` à 0 et donne `deposit_stock` à chaque objet.
- **K4. Des champs de l'observation et des événements n'ont pas de défaut.**
  - `OwnShipView.module_ids` vient après un champ à défaut : il faut `()`.
  - `MiningStarted.period` doit avoir un défaut.
  - `observe` doit remplacer `None` par les valeurs complètes dans `StationView`.
  - `PublicView` est un `msgspec.Struct`.
  - `GrantPlace` est déclaré dans `schema/events.py`.
- **K5. L'accélération du minage de `partie.feature` et `ecrans.feature` n'est pas définie.**
  - Un vaisseau créé ne reçoit qu'un module, et aucun moyen n'est donné pour en monter un second.
  - La capacité de la « soute réduite » n'est pas chiffrée.

### Listes de fichiers

- **K6. Tests non protégés absents des listes :**

  | Lot | Fichiers |
  | :-- | :-- |
  | B | `tests/server/test_partie.py:443-451` (le monde de la graine 1) |
  | A | `tests/schema/test_schema.py:237` (`PROTOCOL_VERSION`) ; `tests/core/test_entiers_64_bits.py:45` ; `tests/server/test_partie.py:446` (`deposit_stock` global) |
  | C | `tests/core/test_observe.py:213`, `:217`, `:275` ; `tests/clients/test_model.py:369`, `:473` ; `test_texts.py:422` ; `test_force_layout.py:206` ; `test_textual_app.py:984` ; `tests/core/test_monde_version_empreintes.py:184` ; `tests/server/test_partie.py:446` ; `tests/tools/test_economy.py:128` ; `tests/aide_observation.py:29` ; `tests/mesure/test_indicateur_avance.py` (`RoleCounts`) |

- **K7. La table des versions est incomplète.**
  - Tests à ajouter : `tests/schema/test_schema.py:208` et `:237`, `tests/core/test_monde_version_empreintes.py:215` et `:268`.
  - Constante à ajouter : `PANEL_REVISION` (`tools/generated_game.py:28`), suivie par `.github/scripts/versions.py`.
  - La raison donnée pour `test_monde_version_empreintes.py` au lot B est fausse : il emploie les réglages d'`aide_monde`. Seule sa ligne 215 change.
- **K8. Lecteurs et appelants manquants.**
  - `texts.minerai` est aussi appelé par `system_view.py:39`, `:41`, `:45`, `:53` et `textual_app.py:704`. `texts.objet` demande une observation, dont `model.py:80` et `:407` ne disposent pas.
  - `base_prices` est lu par `texts.py:87` et `price_history.py:62`.
  - `full_stock` est lu par `ranges.py:150`.
- **K9. L'indice de prix « sur les seuls minerais » passe de 2 à 10 minerais au lot A.**
  - Ce qui casse : `observabilite.feature:76-85` et `tests/observabilite/test_recalcul.py:61` (protégé).
  - Correction : définir l'ensemble de l'indice, et inscrire `test_recalcul.py` au point 8 septdecies bis.

### Décisions laissées à l'agent de code

- **K10. Les couleurs et les icônes des sortes, au lot A.**
  - `palette.role_objet(key)` cherche la clé de l'objet dans la palette. Avec `ore_1` et les suivants, les 14 ressources perdent leur couleur.
  - Les tests de contraste figent `ore_a` et `ore_b`.
  - Le constat sur `analysis.py:41` était mal posé : c'est un rôle de couleur, pas une clé d'objet.
  - Q3 ne tranche que le lot C, alors que les icônes arrivent au lot A.
- **K11. Les fonctions partagées du lot C n'ont pas de nom.** Il en faut deux :
  - le nombre d'unités extraites par un équipement ;
  - `full_stock` et `ladder_block` par objet, à défaut ceux de `Tunables`.

  Elles servent à `core`, à `policies` et à `clients` : elles vont dans `schema/market.py`, avec leur signature.
- **K12. Les six prix de base par minerai du lot B ne sont pas donnés.** Aujourd'hui il y en a trois par minerai, et `tunables.py` en exige un par station jusqu'à `stations_max`.
- **K13. `ClientModel.fit_module(ship_id, item_id)` rompt la convention des méthodes du modèle, qui n'ont pas de `ship_id`.** Il faut `fit_module(item_id)` et `unfit_module(item_id)`, qui rendent `SubmitOrders | None`.

### Rédaction

- **K14. La préface ne décrit pas les paliers réels.**
  - Ligne 1053 : « si besoin, une pull request protégée pour les tests d'outillage ».
  - Ligne 1059 : « la mesure du rejeu ».
  - Ligne 1077 : « chaque pull request de scénarios l'étend », alors que le lot B ne l'étend pas.
- **K15. Termes à deux sens.**
  - `traded_items` désigne à la fois le motif de tirage et le champ `Station.traded_items`. Le motif peut devenir `traded_fill`.
  - « prix de base » désigne `base_price` et aussi le prix en station.
  - « objet » est employé pour une structure Python.
  - « reconstitution » au lieu de « régénération ».
  - « dotations » employé seul.
  - « module » employé pour un fichier Python.
- **K16. Le glossaire.** « stock de station », « liste des objets » et « dotation des PNJ » deviennent faux au lot A, et ne sont pas corrigés au point 8 undecies.
- **K17. Le palier 4.**
  - La session de test ne compte pas les trois situations nouvelles (`monde`, `ressources`, `equipement`).
  - Le critère de S8 ne reprend ni le gaz des transporteurs, ni le stock de modules.
  - On ne sait pas si la procédure de `consumption_bp` vaut aussi au lot C.

## 🟢 Détails

- « Technical Plan, point N » à écrire aux lignes 1057, 1813, 1885, 1945, 1963 et 1973.
- Fichiers cités deux fois au point 8 novodecies : `tunables.py`, `step.py`, `texts.py`, `model.py`. Au point 8 undecies : `docs/adr/README.md`.
- Une marque « (Modify) » dans une table d'interfaces ; « retirés » et « gardés » placés dans la colonne « Défaut ».
- Repères relatifs : « aujourd'hui », la colonne « Aujourd'hui ». `rules_version` est une chaîne : écrire `RULES_REVISION` + 1.
- Phrases longues aux lignes 1858, 1945 et 1975. « circuit complet » n'est pas nommé à la ligne 1976. `start_stock_min` à `max` à la ligne 1889.
- Ordre des champs msgspec : `Item.base_price`, obligatoire, avant les champs à défaut. La colonne `kind` manque dans la table des 14 ressources.
- `npc_count` n'est pas un tirage de `generate`, mais une fonction à part (lignes 609 et 1901).
- 8 novodecies ter : garder la condition `is_file()` pour `schema/roles.py`, et ajouter à la fin de la liste de `setup.cfg`.
- 8 duodecies : rappeler l'ancre du canari dans `observe.py`. « les fichiers ci-dessous » et « aucun autre test n'est modifié » ignorent `test_indicateur_avance.py`.
- `tests/test_point_d_entree.py` et `tests/tools/test_generated_game.py` n'appellent pas `decide_for` : c'est `tests/tools/test_essai.py:39` qui l'appelle.
- `world.label("ore", n)` rend `ore_a`, et `steps_ecrans.py:45` tire la clé de l'identifiant : à suivre au lot A.
- D6 : la position d'un PNJ compte à partir de 0, parmi les seuls PNJ. D8 : `PublicView.deposits` est la vue publique ; `observe` y remplace les gisements à portée.
- S9 : écrire 15 000, et retirer la réserve.

## Verdict

Le plan n'est pas prêt. La première passe avait des trous de structure : interfaces, pull requests manquantes, compatibilité. La seconde trouve surtout des fichiers et des valeurs que les listes ont oubliés.

Deux points restent de vraies décisions de conception :
- J2, le module dans les réglages de test et le minage rapide des scénarios ;
- K10, les couleurs des sortes.
