# Rapport de résolution de l'étape 9 (préparation à l'implémentation)

Statut : appliqué le 2026-12-23 (« accepte tout »).

**Cible :** `docs/designs/niveau-2-j1-commerce.md`, du plan détaillé (ligne 1037) à la fin, passages de l'amendement 2.

**Constats :** ceux de `implementation_readiness_report.md`, avec ses identifiants.

**Catégories :**

| Catégorie | Sens |
| :-- | :-- |
| CORRIGER | le constat est juste, et la correction n'a qu'une réponse défendable |
| DÉCISION | plusieurs réponses défendables : c'est au propriétaire de choisir |
| ÉCARTER | détail noté, sans correction |

Aucun constat n'est contesté : j'ai vérifié les preuves des bloquants dans le code.

## Décisions demandées au propriétaire

### Q1 (I1) : comment les tests protégés restent valables d'un lot à l'autre

**Le problème.** Les étapes des scénarios et les tests protégés construisent `Tunables`, `Item`, `Station` et `Ship` champ par champ, et emploient les clés `ore_a` et `ore_b`. La pull request de scénarios d'un lot est fusionnée avant le code du lot. Ses fichiers doivent donc marcher avec le code d'avant et avec celui d'après.

**Option a.** Garder `compat_j1.py` jusqu'à la fin du lot C, et l'étendre.
- Chaque lot y ajoute les fonctions qui lisent ou construisent un objet sous ses deux formes : `Item`, `Station`, `Ship`, les clés d'objet, les réglages de gisement et de minage.
- Les étapes et les tests protégés n'appellent que ces fonctions.
- Le fichier est retiré après le lot C, par la pull request de scénarios qui suit (comme au point 9 de J1).
- Un seul endroit à relire.
- La couche vit trois lots.

**Option b.** Retirer `compat_j1.py` au lot B, comme prévu.
- Chaque pull request de scénarios écrit ses étapes sous les deux formes, sur place (`getattr` avec une valeur par défaut, et une correspondance de clés `ore_1` ou `ore_a`).
- Chaque pull request de scénarios suivante enlève l'ancienne forme.
- Pas de module de compatibilité.
- Le code de compatibilité est réparti dans une dizaine de fichiers d'étapes, plus difficiles à relire.

Dans les deux cas :
- les champs nouveaux de l'état ont une valeur par défaut (voir les corrections) ;
- toute la suite passe, avant la fusion de chaque pull request de scénarios, sur une branche locale qui contient le code du lot.

### Q2 (R13) : `consumption_bp` et les stocks de départ, réglés à chaque lot

**Le problème.** Le plan dit que le lot « règle `consumption_bp` par la mesure de stabilité », sans procédure. J1 demandait que l'agent de code propose de nouveaux réglages au propriétaire (ligne 1345).

**Option a.** L'agent de code mesure, puis te propose la valeur avant de demander la fusion.
- Graines 1 à 3, 100 000 ticks.
- Il essaie une liste fixe de valeurs.
- Il te propose la plus petite qui tient la règle des 25 %.

**Option b.** La règle choisit seule.
- La même mesure.
- La plus petite valeur de la liste qui tient la règle est retenue et écrite dans la description.
- Tu la vois à la relecture de la pull request.

### Q3 (R17) : les choix d'interface du lot C

**Le problème.** Les icônes des sortes, les touches du service Équipement et la forme de la barre de la soute sont renvoyés à la charte, que la même pull request écrit.

**Option a.** Le plan les fixe maintenant :
- un glyphe par sorte, avec son symbole simple ;
- les touches du service Équipement, choisies dans la charte actuelle ;
- la barre de la soute.

**Option b.** L'agent de code propose dans le prototype du lot. Ton essai (`make essai NOM=equipement`) tranche, et la charte prend ce que tu as validé.

### Q4 (M4, R19) : les noms `ore_id` du minage

**Le problème.** `Mine.ore_id`, `Deposit.ore_id` et `MiningStarted.ore_id` portent désormais aussi du gaz et du plasma. La ligne 1116 dit qu'ils « ne concernent que les minerais ».

**Option a.** Garder `ore_id`. La ligne 1116 dit que le nom vient de J1 et désigne toute ressource.
- Pas de changement de protocole pour un nom.

**Option b.** Renommer en `resource_id` au lot A, dans les ordres, les événements et l'état.
- Le nom dit vrai.
- Tous les scénarios, les étapes et le journal qui les emploient changent, dans la pull request de scénarios du lot A.

## Corrections proposées (CORRIGER)

### Bloquants

| N° | Constat | Correction |
| :-- | :-- | :-- |
| 1 | I1, en partie | Une « Difficulté principale (amendement 2) » dans la préface du plan. Les valeurs par défaut des champs nouveaux sont fixées. Elles gardent le comportement de l'amendement 1 : `Station.traded` (tous les objets), `Station.price_coefficients_bp` (10 000 pour chacun), `Item.kind` (`ore`), `consumed` (vrai), `stations_trading` (0). Au lot C, `Ship.module_ids` n'a pas de défaut : `step` crée le module de départ. Les vaisseaux construits à la main par les étapes reçoivent un `module_mine_ore` par la fonction de compatibilité (suivant Q1). Le lien des clés : la pull request de scénarios du lot A cherche `ore_1` ou, à défaut, `ore_a`. Le reste suit Q1. |
| 2 | I2 | Chaque fichier du tableau de I2 est inscrit dans la pull request protégée ou de scénarios de son lot, avec ce qui change. Lot B : `test_bornes.py` (valeurs de la graine 1, mesurées sur la branche locale) et `tests/tools/test_ranges.py` (dans la pull request de fonctionnalité). Lot A : `test_prix.py` (part du stock de départ tiré), `test_partie_reference.py` et `test_bornes.py` (réglages par objet). Lot C : `test_prix.py` (`full_stock` par objet), `test_partie_reference.py` et `test_bornes.py` (sans `mining_rate`). Les scénarios de `partie.feature` et `ecrans.feature` sont accélérés par deux modules de minerai et une soute réduite, au lieu de `mining_rate` = 10. |
| 3 | I3 | « Interfaces (amendement 2) » est réécrite au format de l'amendement 1, avec des tables par catégorie et une colonne « lot ». Les noms existants sont lus dans le code. La fonction des métiers de `schema/roles.py` ne prend que des entiers : position, `npc_count`, `hauler_count`, `switcher_count`, `plasma_miner_count`, `gas_miner_bp`. `decide_for(npc_ids, npc_count, roles)` reçoit ces comptes en entiers, lus dans la vue publique des réglages. `policies` n'importe donc pas `core`. La spécification (Technical Plan, point 6) est alignée. |
| 4 | I4 | La preuve est le test d'égalité de `test_observe.py`. Sur la branche, les références du lot B sont régénérées avant les commits d'allègement. Ces commits ne changent ni les empreintes, ni la partie générée, rejouée octet pour octet. Les lignes 1704 et 1929 sont corrigées. |

### Majeurs

| N° | Constat | Correction |
| :-- | :-- | :-- |
| 5 | M1, R6, ST13 | Point 8 novodecies : `__main__.py`, `tools/generated_game.py`, `tests/tools/test_essai.py`, `tests/test_point_d_entree.py`, `tests/tools/test_generated_game.py`, `tests/policies/test_roles.py` (Modify). `core` lit `npc_count` par `world.npc_count(world_seed, tunables)`. |
| 6 | M2, R11 | Une table des versions par lot : fichier, constante, valeur cible lue dans le code, et test qui l'affirme. |
| 7 | M3 | `tests/aide_monde.py`, `aide_observation.py`, `aide_evenements.py` (Modify) aux lots A et C. Ils sont hors des chemins protégés : je le vérifie. |
| 8 | M5, M6, M7, M8, R7 | Les lecteurs relevés par les relecteurs sont ajoutés aux listes des lots A et C, avec leur remplacement. `full_stock` et `ladder_block` restent dans `Tunables` comme valeurs par défaut d'un objet sans valeur propre. Ils sortent de `PublicTunablesView`, et chaque objet de la vue porte ses valeurs. `texts.minerai` est remplacé par `texts.objet`. La référence à `MINERAIS = 2` est corrigée. |
| 9 | M9, R12 | Un tableau des tirages de `world.generate` au lot A : motif, entité, candidats triés, nombre tiré. Le placement réutilise `_placer`, et les gisements sont donnés aux ressources dans l'ordre des objets. Le sort de `GISEMENTS_PAR_MINERAI`, `NOMBRE_DE_MINERAIS` et `deposit_count` est écrit. Les canaris de `world.py` et `observe.py` sont gardés (N6). |
| 10 | M4 (`rate`) | `MiningStarted.rate` devient le nombre d'unités extraites par période la plus courte de l'équipement ; un champ nouveau porte cette période. Les noms des champs suivent Q4. |
| 11 | M11, R10 | Point 8 undecies : `docs/adr/0004-fourchettes-de-la-tranche-0.md` et `docs/adr/README.md` (Modify), à la demande du propriétaire, dans la pull request d'acceptation. |
| 12 | M12, R14 | Les plafonds des situations existantes sont remesurés à chaque lot (`src/fourx/tools/essai.py`, `tests/tools/test_essai.py`). Au lot C, les pilotes visent le gisement le plus proche d'une sorte que l'équipement extrait. |
| 13 | M13, ST11, ST9, ST10, R15 | S8, S9, S11 et S12 sont réécrits en entier, comme le proposent les relecteurs. S9 fixe les coefficients de deux stations par l'étape, et garde ses montants. |
| 14 | R8 | Une pull request protégée, avant le point 8 novodecies, étend `tests/core/test_determinisme_statique.py` à `schema/roles.py` (précédent : point 4 de J1). |
| 15 | R9 | `clients/equipment_view.py` est exclu des tests de mutation, comme les autres vues. `setup.cfg` et `tests/outillage/test_mutation.py` passent par la même pull request protégée que le n° 14. |
| 16 | R16, N1 | Lot B : `ranges.py` ne change pas, car la formule lit déjà le monde. `test_ranges.py` est mis à jour, et la validation de `tunables.py` reste telle quelle. |
| 17 | R18 | `rules-<n-1>/` (Delete) à chaque lot. |
| 18 | ST2, R20 | Un ordre d'exécution explicite dans la préface de l'amendement 2. |
| 19 | ST4 | Le motif de tirage s'appelle `traded_items`, et le champ `Station.traded_items`. « motif de tirage » remplace « motif » quand il ne s'agit pas de `Reason`. |
| 20 | ST5 | « Technical Plan, point N » partout dans le plan. |
| 21 | ST6, ST7, ST8, ST12 | Les réécritures proposées par le relecteur. |
| 22 | N2 à N6, ST13 à ST19 | Les réécritures proposées, sauf ce qui est écarté ci-dessous. |

## Écartés

- **N5 :** la mesure ne compte ni les invariants, ni les empreintes, ni le journal. C'est voulu : l'arbre du point 5 ne compare que `step`, `observe` et les politiques. Le reste est payé par `panneau` des deux côtés.

## Décisions du propriétaire (2026-12-23)

- **Q1 :** garder `compat_j1.py` jusqu'à la fin du lot C, et l'étendre à chaque lot (option a). Le point 8 duodecies bis est retiré.
- **Q2 :** l'agent de code mesure, puis propose la valeur de `consumption_bp` au propriétaire avant la fusion (option a).
- **Q3 :** l'agent de code propose les icônes, les touches et la barre de la soute, et l'essai du propriétaire tranche (option b).
- **Q4 :** garder `ore_id` (option a).

## Écarts à l'application

Ce qui suit diffère de la table ci-dessus. Le document fait foi.
- **N° 1 :** `Ship.module_ids` a le défaut `()`, au lieu de n'en avoir aucun. Un vaisseau sans module ne mine pas, et `compat_j1.py` monte un `module_mine_ore` sur les vaisseaux que les étapes construisent. Le choix suit le moyen retenu pour les autres champs : un état construit sans le champ reste valable.
- **N° 8 :** `full_stock` et `ladder_block` restent dans `PublicTunablesView` (dans `price_rules`, et `ladder_block` seul), comme valeurs d'un objet sans valeur propre. Ils n'en sortent pas.
- **Ajouts :**
  - `tests/core/test_monde_version_empreintes.py` (non protégé), aux lots B et A. Il fige la taille du monde de la graine 1 et deux gisements par minerai ;
  - un palier 3 octies bis pour la table des versions ;
  - un point 8 novodecies ter pour la pull request protégée des n° 14 et 15.
- **N° 13, S9 :** le coefficient de la station 2 vaut 15 000 (30 × 10 000 ÷ 20). La réserve est retirée à la seconde passe.
- **N° 20 :** « Technical Plan, point N » n'est corrigé que dans les lignes réécrites. Les autres renvois du plan restent tels quels.

## Seconde passe (2026-12-23)

Rapport : `implementation_readiness_report_passe_2.md`. Il compte 3 bloquants (J1 à J3), 17 majeurs (K1 à K17) et une vingtaine de détails. Le propriétaire a choisi « Corriger avec l'agent ».

### Décisions du propriétaire

- **J2, le minage des scénarios :** on réécrit les nombres, sans réglage nouveau.
  - Sur un état construit à la main, un vaisseau mine 2 unités par tick : `mining_rate` = 2 avec l'ancien code, deux modules avec le nouveau.
  - Dans une partie jouée par le serveur, il mine 1 unité par tick, avec une soute de 20.
- **J1 et K10, les couleurs :** le plan fixe seulement la règle qui évite le plantage.
  - Aux lots B et A, la couleur d'une station est prise au rang modulo le nombre de couleurs, et un objet prend par défaut la couleur de sa sorte.
  - L'agent de code propose la palette, et les essais `monde` et `ressources` la tranchent.

### Ce qui est appliqué

- **J1 à J3 :** corrigés.
- **K1 à K17 :** corrigés. Pour K12, les six prix de base par minerai sont les trois prix actuels répétés : le prix le plus haut ne change pas, ni les bornes.

### Ce qui n'est pas corrigé (compromis acceptés)

- Les doublons de fichiers du point 8 novodecies (`tunables.py`, `step.py`, `texts.py`, `model.py`).
- « `rules_version` + 1 », au lieu de « `RULES_REVISION` + 1 ».
- Les renvois « point N » de la ligne 1813 et ceux qui restent aux points 8 novodecies et 8 novodecies bis.
- La découpe des lignes 1945 et 1975.

La limite d'une seule seconde passe est atteinte : ces corrections n'ont pas été relues.
