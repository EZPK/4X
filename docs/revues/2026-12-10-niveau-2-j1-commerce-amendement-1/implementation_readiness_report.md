# Revue « Implementation Readiness » (étape 9) : amendement 1 du niveau 2 de J1

*   **Cible :** `docs/designs/niveau-2-j1-commerce.md`, plan détaillé (lignes 736 à 1338), dossier de travail de la branche `amendement-1-j1`, non commité au moment de la revue. Passages revus : la préface « (amendement 1) » (lignes 742-744), « Interfaces (amendement 1) » (lignes 811-949), les paliers 3 bis, 3 ter et 3 quater (points 8 bis à 8 decies, lignes 1129-1320) et la partie « (amendement 1, précisé) » du point 9 (lignes 1330-1334). Le plan d'origine (points 1 à 8, livrés) sert de contexte.
*   **Question posée :** un ingénieur peut-il réaliser les points 8 bis à 8 decies à partir de ce seul texte, sans prendre de décision qui pèse ? Chaque fichier du changement est-il listé, avec sa raison ?
*   **Relecteurs :** `egm-implementation-readiness` (persona `agents/implementation_readiness.md`, standard `implementation-readiness-standard.md`), `egm-codebase-details` (persona `agents/codebase_details.md`, même standard), `egm-style` (persona `agents/style.md`). Une instance chacun, sans contexte.
*   **Liste de lecture :** `CLAUDE.md`, `docs/glossaire.md`, `docs/feuille-de-route.md`, `.github/chemins-proteges.txt`, puis les fichiers cités par la cible (ADR 0014 à 0017 notamment). `egm-style` a lu aussi `docs/termes-interdits.md` et `docs/noms-valides.md`. Les deux premiers relecteurs ont confronté le plan au code de `src/fourx/`, `tests/` et `.github/`.
*   **Date :** 2026-12-10.

## Statut des relecteurs

| Relecteur | Statut |
| --- | --- |
| `egm-implementation-readiness` | terminé |
| `egm-codebase-details` | terminé |
| `egm-style` | terminé |

**Bilans bruts des relecteurs :** `egm-implementation-readiness` : 2 bloquants, 18 majeurs, 10 mineurs ; `egm-codebase-details` : 4 bloquants, 21 majeurs, 5 mineurs ; `egm-style` : 0 bloquant, 26 majeurs, 37 mineurs.

**Bilan après dédoublonnage :** 5 bloquants, 32 majeurs, 29 mineurs.

**Verdict commun :** pas prêt. Les deux relecteurs de fond concluent de la même façon, chacun de son côté : le plan est riche et ordonné, mais il ne passe pas la règle « aucune décision ». Trois problèmes reviennent :
1. **Les tests protégés.** La stratégie `compat_j1.py` ne couvre qu'une partie des tests protégés que l'amendement casse. Plusieurs fichiers protégés manquent aux points 8 quater et 8 quinquies. Une pull request de fonctionnalité ne peut pas les corriger après coup, donc le point 8 septies ne peut pas réussir ses contrôles obligatoires.
2. **Les règles ouvertes.** Plusieurs règles du noyau restent ouvertes, et elles changent le comportement du jeu ou les empreintes : moment des contrôles, ordre des refus, tirage du rapprochement, libération du séquestre, unité des frais, files croisées, rythme du minage.
3. **Les PNJ.** Les politiques, le transporteur surtout, ne sont pas exécutables telles qu'écrites. Leur mémoire n'a pas de place dans l'hôte actuel.

Le relecteur de style ne relève aucun terme interdit et aucun nom propre inventé.

**Vérifications du synthétiseur.** Six affirmations des relecteurs ont été contrôlées dans le dépôt. Toutes sont exactes :
- `Station`, `Actor`, `Ship` et `State` sont des `msgspec.Struct` sans valeur par défaut (`src/fourx/core/state.py`, lignes 35-73) : leurs nouveaux champs cassent toute construction directe.
- `tests/rejeu/test_partie_reference.py` (protégé) emploie `mining_rate` (ligne 27), `deposit_stock` (lignes 93 et 164) et `regen_ticks` (ligne 164), que l'amendement retire.
- `tests/outillage/test_canaris.py`, lignes 174-179 (`test_les_ancres_des_canaris_du_depot_s_appliquent`), vérifie à chaque pull request que chaque ancre de canari s'applique au code.
- `tests/scenarios/noyau.feature` attend 90 unités minées en 9 ticks (ligne 28), et `SUPERSEDED` pour une seconde vente du même vaisseau dans un tick (lignes 77-84).
- `.importlinter`, lignes 48-56 : `fourx.clients` ne peut pas importer `fourx.core`.
- `tests/clients/test_analysis.py` n'existe pas.

---

## Constats classés (bloquants, puis majeurs, puis mineurs)

### B1. Des étapes protégées construisent l'état, les réglages et les événements hors de la portée de `compat_j1.py` - Gravité : bloquant
* **Relecteurs :** `egm-implementation-readiness` (B1), `egm-codebase-details` (B3)
* **Passages :** lignes 744, 1166-1172, 1209
* **Écart :**
  - `tests/scenarios/steps/steps_noyau.py` (lignes 114-177) construit directement `state.Ship`, `state.Actor`, `state.State` et `state.Deposit`. Après l'amendement, ces structures gagnent des champs obligatoires : `module_id`, `docked_station_id`, `withdraw_only`, `orders`, `hangars`. `Station` gagne `coefficients_bp` et `trades`, que `compat_j1.station()` (lignes 68-79) ignore.
  - `steps_noyau.py` (lignes 33-53 et 320-322) et `compat_j1.construire_tunables` (lignes 39-48) passent `deposit_stock`, `regen_ticks`, `mining_rate`, `deposits_min/max`, `npc_min/max` et `base_prices` à `Tunables(**valeurs)`. Ces réglages sont retirés ou renommés.
  - `Item` exige `kind`, `mining_period`, `consumed`, `extracts` et `start_stock_*`. La liste de test ne contient aucun module, alors qu'un vaisseau sans `module_ore` ne peut plus miner (`WRONG_MODULE`).
  - Des étapes lisent `events.Sale`, `vente.payment` et `vente.tax` : `steps_partie.py`, lignes 564, 582, 595, 610, 627-629, 729 ; `steps_ecrans.py`, ligne 203 ; `steps_observabilite.py`, ligne 759. `Trade` n'a ni `payment`, ni `tax`, ni `ship_id`.
  - `steps_noyau.py` (lignes 68-72) lit les clés avec l'expression régulière `ore_([a-z])`, et `libelle_minerai` (`steps_ecrans.py`, lignes 48-49) rend `ore_a`.
  - Le réglage « de test à 12 systèmes » (`steps_partie.py`, lignes 221-228) ne peut pas placer 37 gisements : `_placer` (`src/fourx/core/world.py`, lignes 58-66) manque de systèmes libres, et `keyed_below` lève `ValueError` pour n = 0 (`src/fourx/core/keyed_random.py`, lignes 42-43).
  - Le plan ne nomme que cinq aides : `ordre_de_vente`, `evenement_de_vente`, `construire_tunables`, `prix_de_base` et `a_quai`. Il limite leur emploi aux endroits qui « construisent une vente, un achat, un objet ou un événement de vente » (ligne 1172). Il ne tranche pas l'approche : valeurs par défaut sur les champs nouveaux, ou fonctions de construction dans `compat_j1.py`.
* **Recommandation :**
  - Fixer la règle explicitement. Option 1 : des valeurs par défaut sur les champs nouveaux, toutes données (`docked_station_id=None`, `withdraw_only=False`, `orders=()`, `hangars=()`, coefficient 10 000, `trades` = tous les objets, module monté par défaut). Option 2 : dans `compat_j1.py`, les aides `vaisseau`, `acteur`, `etat`, `gisement` et `station`, une traduction de `mining_rate`, `deposit_stock` et `regen_ticks` vers les champs des objets, l'ajout des trois modules aux réglages de test, une lecture des exécutions du vendeur (quantité, montant, taxe recalculée) et un libellé de minerai.
  - Lister chaque étape touchée, et décider du sort du réglage « à 12 systèmes ».

### B2. Des fichiers protégés qui vont casser manquent aux points 8 quater et 8 quinquies - Gravité : bloquant
* **Relecteurs :** `egm-implementation-readiness` (B2), `egm-codebase-details` (M4, M12, synthèse des fichiers à ajouter)
* **Passages :** lignes 1172-1185
* **Écart :**
  - `tests/rejeu/test_partie_reference.py` emploie `mining_rate`, `deposit_stock` et `regen_ticks` (vérifié). Il construit aussi `Fingerprints(...)` avec la liste exacte des composants (lignes 30-40), que l'ajout de `orders` et `hangars` change (voir M4). Seul `partie_reference.py` est listé.
  - `tests/scenarios/rejeu.feature` (« l'ordre de miner ore_a ») et `tests/scenarios/observabilite.feature` (« une vente de 3 ore_b… ») ne sont pas listés. Or le point 8 quater renomme `ore_a` en `ore_1` dans `noyau.feature`, `partie.feature` et `ecrans.feature`. L'étape partagée de `steps_partie.py` attend `ore_[a-z]`, et `rang_minerai` exige une clé de cinq caractères. Changer l'étape casse `rejeu.feature`, ne pas la changer casse les trois autres.
  - Le plan ne dit pas comment `ore_1` se lit sur le code de J1, dont les clés sont `ore_a` et `ore_b`. Les scénarios existants doivent pourtant rester verts sur la pull request de scénarios.
  - `tests/outillage/test_workflows.py` (lignes 118-135) exige dans la tâche `panneau` les lignes `timeout-minutes: 10`, `if: github.event_name == 'pull_request'` et `panneau_local.py --base HEAD^1`. `test_panneau.py` et `test_panneau_local.py` testent ces scripts. Le découpage de `panneau` en trois tâches les casse, et aucun n'est listé.
* **Recommandation :**
  - Ajouter ces fichiers aux points 8 quater et 8 quinquies, avec le changement attendu dans chacun.
  - Fixer dans `compat_j1.py` la correspondance entre les clés de J1 et celles de l'amendement, par exemple une fonction `cle_minerai(rang)` qui rend la clé déclarée par le code.

### B3. Les scénarios protégés exigent 10 unités minées par tick, ce que `mining_period` rend impossible - Gravité : bloquant
* **Relecteur :** `egm-codebase-details` (B2)
* **Passages :** lignes 823, 843-844, 1166-1173
* **Écart :**
  - Les scénarios supposent un débit de 10 unités par tick :
    - `tests/scenarios/noyau.feature` : 90 unités en 9 ticks (ligne 28, vérifié), 25 unités en 3 ticks (lignes 52-64), « reçoit 10 unités de ore_a et l'autre 5 » (lignes 66-73) ;
    - `partie.feature`, lignes 31 et 39 : « le jump_ticks et le mining_rate de tunables.toml », « a duré cargo_capacity ÷ mining_rate ticks » ;
    - `steps_noyau.py`, lignes 33-53 : `REGLAGES_M1` fixe `mining_rate: 10` ;
    - `steps_partie.py`, lignes 221 et 536-555 ; `steps_ecrans.py`, ligne 306 : lecture de `publics.mining_rate`.
  - L'amendement retire `mining_rate` (lignes 843 et 929). Le débit le plus rapide devient 1 unité par tick (`mining_period` = 1).
  - Le point 8 quater ne change dans ces fichiers que les noms et le verbe « vendre » (ligne 1173). `compat_j1.py` ne peut pas reproduire un débit de 10 par tick. Après le point 8 septies, la tâche `tests` échoue sur des scénarios qu'une pull request de fonctionnalité ne peut pas toucher.
* **Recommandation :** décider comment ces scénarios gardent leur sens, et lister chaque changement au point 8 quater. Trois options : de nouvelles quantités attendues avec un `mining_period` de test ; un réglage par objet qui permette plusieurs unités par tick ; une réécriture des étapes `mining_rate`.

### B4. Le scénario protégé « Deux ventes du même vaisseau dans un tick, seule la première est examinée » contredit la nouvelle règle - Gravité : bloquant
* **Relecteur :** `egm-codebase-details` (B4)
* **Passages :** lignes 899, 1173 ; Technical Plan, ligne 330
* **Écart :**
  - `tests/scenarios/noyau.feature`, lignes 77-84 (vérifié), attend `SUPERSEDED` pour le second ordre. Aujourd'hui, la clé « un ordre par (acteur, vaisseau) » de `_examiner` couvre `Sell` (`src/fourx/core/step.py`, lignes 373-378).
  - L'amendement dit que seuls `Move`, `Mine`, `Dock` et `Undock` comptent pour l'ordre unique du vaisseau, et que « les ordres du marché ne sont bornés que par le budget d'actions ». Le second `PlaceOrder` ne sera donc plus `SUPERSEDED`.
  - Le point 8 quater ne change ce scénario que par le verbe. Le scénario échouera.
* **Recommandation :** au point 8 quater, réécrire ce scénario (résultat attendu du second ordre, cargaison finale), ou le retirer en le disant.

### B5. Le point 8 septies fait échouer `tests-outillage`, donc l'ordre « 8 septies puis 8 octies » est impossible - Gravité : bloquant
* **Relecteurs :** `egm-codebase-details` (B1), `egm-implementation-readiness` (M10)
* **Passages :** lignes 1213-1222, 1233, 1263-1265
* **Écart :**
  - L'ancre du canari `.github/canaris/vente-sans-taxe-ecrite.json` (lignes 7-13) vise `fonction: _commerce`, `appel: t.passer`, `contient: Reason.SALE_TAX`.
  - `tests/outillage/test_canaris.py` (lignes 174-179, vérifié) exige à chaque pull request que chaque ancre s'applique. La tâche `tests-outillage` qui le lance est un contrôle obligatoire (`.github/workflows/ci.yml`, lignes 106-117 ; `.github/protection-main.json`, ligne 5).
  - Le point 8 septies supprime `_commerce` (ligne 1233). Le test échoue donc dès la pull request de fonctionnalité, et pas seulement la nuit, comme le dit la ligne 1265. Le point 8 octies, qui suit la fusion du point 8 septies, ne peut jamais venir.
  - Le texte inséré par le canari suppose une variable `taxe`, un objet `t` qui porte `ledger`, et `msgspec` importé. Le plan n'impose ni le nom de la fonction d'exécution de `core/market/matching.py`, ni cette forme. J1 l'avait fait pour `_commerce` (ligne 1027). L'emplacement de `_Tick`, aujourd'hui dans `step.py` (ligne 64), n'est pas dit non plus. S'il reste dans `step.py`, `core/market/` doit l'importer alors que `step.py` importe `core/market/` : un import circulaire.
* **Recommandation :**
  - Placer la modification du canari avant le point 8 septies, dans la pull request protégée du point 8 quinquies. Il faut pour cela une ancre qui s'applique avant et après le changement : deux modifications, ou une fonction gardée.
  - Fixer le nom de la fonction d'exécution, la forme exacte de l'écriture de la taxe et l'emplacement de `_Tick`.

---

### M1. Le moment des contrôles, et la clé de l'ordre unique, ne sont pas fixés - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M1), `egm-codebase-details` (M19)
* **Passages :** lignes 1224-1233 ; Technical Plan, ligne 330
* **Écart :**
  - Aujourd'hui, `_examiner` fait les contrôles sur l'état du début du tick (`src/fourx/core/step.py`, lignes 199-240 et 357-383). J1 avait écrit un second contrôle explicite pour l'achat (ligne 1025).
  - Le plan donne l'ordre des phases, mais pas le moment des contrôles : à l'examen, ou au moment de la phase ?
  - Il ne dit pas si `INSUFFICIENT_FUNDS`, `TOO_MANY_ORDERS` et `QUANTITY_EXCEEDS_*` sont refaits à l'étape 4. Or plusieurs `PlaceOrder` d'un même acteur passent l'un après l'autre, et un `Transfer` du même tick change le hangar.
  - Il ne dit pas si un `Dock` et un `PlaceOrder` du même tick sont compatibles, ni quand l'action est dépensée.
  - Il ne demande pas de modifier la clé (acteur, vaisseau) de `_examiner`, et ne dit pas si `Transfer` et `FitModule` sont des « ordres du marché ». Le rattachement aux phases (`Phase`) n'est pas donné.
* **Recommandation :** écrire la règle. Par exemple : contrôles sans effet faits à l'examen sur l'état du début du tick ; second contrôle de `NOT_AT_STATION`, `QUANTITY_EXCEEDS_*`, `INSUFFICIENT_FUNDS`, `TOO_MANY_ORDERS` et `WITHDRAW_ONLY` à la phase ; action dépensée à l'examen ; seuls `Move`, `Mine`, `Dock` et `Undock` dans la clé de `_examiner`.

### M2. L'ordre des refus manque pour six ordres, et deux cas n'ont pas de règle - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M2), `egm-codebase-details` (M19)
* **Passages :** lignes 916, 1233
* **Écart :**
  - Seul `PlaceOrder` a un ordre de refus. Rien pour `Dock`, `Undock`, `CancelOrder`, `Transfer` et `FitModule`. Rien non plus sur la place de `SHIP_DOCKED` et `WRONG_MODULE` dans `Move` et `Mine`, face à `NO_DEPOSIT_FOR_ORE`, `DEPOSIT_EMPTY` et `CARGO_FULL`.
  - Le code de refus entre dans les résultats, les empreintes (`last_tick`) et les scénarios.
  - Deux cas n'ont pas de règle : le vendeur qui ne peut pas payer les frais de mise en file (l'ordre de vente ne contrôle pas `INSUFFICIENT_FUNDS`), et un `FitModule` en « retrait seulement », alors que le module démonté va au hangar.
* **Recommandation :** donner pour chaque ordre la liste ordonnée de ses refus, comme à la ligne 1233, et trancher les deux cas.

### M3. Identifiant d'ordre, rang de départage et entité du tirage `rapprochement` - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M3), `egm-codebase-details` (M8), `egm-style` (M23)
* **Passages :** lignes 881-885, 1229
* **Écart :**
  - « L'identifiant […] ne revient jamais » : calculé par `max(existants) + 1`, comme pour les acteurs, il revient après une sortie de file. Le plan ne prévoit pas de compteur persistant dans `State`.
  - `rank` (public) n'est pas défini : valeur du tirage, ou position ? Il est peut-être redondant avec l'identifiant, déjà attribué dans l'ordre de passage.
  - Le tirage a pour entité « le numéro de l'ordre soumis », choisi par l'acteur. Pour les PNJ, ce numéro vaut `tick × 100 + rang`, le même pour tous dans un tick (`src/fourx/policies/scripted_miner.py`, ligne 94). L'entité de `keyed_draw` est un seul entier (`src/fourx/core/keyed_random.py`, ligne 33). Les tirages sont alors égaux, et le départage retombe sur l'identifiant du vaisseau, contre l'objectif 8.
* **Recommandation :** ajouter un compteur (par exemple `State.next_order_id`), définir ou supprimer `rank`, et prendre pour entité une valeur unique, avec la formule : identifiant du vaisseau, ou combinaison codée (acteur, numéro).

### M4. Les empreintes ne couvrent pas les nouvelles tables `orders` et `hangars` - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M4), `egm-codebase-details` (M4)
* **Passages :** lignes 883, 1207-1211, 1260
* **Écart :**
  - `src/fourx/core/fingerprints.py` (lignes 16-41) fige ses composants : de `systems` à `last_tick`. Il n'est pas listé.
  - Les files et les hangars échapperaient au rejeu et à l'outil de divergence, alors que `CLAUDE.md` exige une empreinte par composant de l'état.
  - L'étendre casse le test protégé `tests/rejeu/test_partie_reference.py` (voir B2). `tools/divergence.py`, `tests/tools/test_divergence.py` et `test_replay.py` peuvent aussi fixer la liste des composants.
* **Recommandation :** lister au point 8 septies `core/fingerprints.py` (composants `orders` et `hangars`) et les tests concernés, et au point 8 quinquies `test_partie_reference.py`.

### M5. Frais de mise en file : unité, plancher et part exécutée tout de suite - Gravité : majeur
* **Relecteurs :** `egm-style` (M1), `egm-implementation-readiness` (M5), `egm-codebase-details` (M16)
* **Passages :** lignes 813, 869, 1169 ; Technical Plan, ligne 351
* **Écart :**
  - La ligne 813 dit les montants « en unités d'argent entières ». La ligne 351 dit « au moins 1 centième ». La ligne 869 dit « au moins 1 », sans unité, et calcule la valeur de l'ordre (en centièmes) × `fee_bp` ÷ 10 000. Le résultat change d'un facteur 100 selon la lecture.
  - `construire_tunables` « fixe à 0 les frais » (ligne 1169), mais le plancher de 1 s'applique même avec `fee_bp` = 0. Les montants attendus de `noyau.feature` (lignes 35-50 : 1350 et 40) seraient alors faux d'une unité.
  - Le plan ne dit pas si un ordre exécuté en entier tout de suite paie des frais « de mise en file ».
* **Recommandation :** écrire la formule complète, avec son unité. Par exemple : quantité × prix limite × `fee_bp` ÷ 1 000 000, en unités d'argent, arrondi au-dessus ; au moins 1 si `fee_bp` > 0, 0 sinon. Dire sur quelle part les frais portent. Aligner la ligne 351.

### M6. Séquestre et écritures du registre : libération, motifs, émission d'une station - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M5), `egm-codebase-details` (M14)
* **Passages :** lignes 860-872, 914
* **Écart :**
  - `escrow_amount` arrondit au-dessus sur l'ordre entier, et `execution_amount` arrondit au-dessous à chaque exécution. La règle de libération n'est pas écrite. Lue naïvement, une différence rendue à chaque exécution peut rendre le séquestre négatif. Exemple : 3 unités à 1 centième bloquent 1 ; deux exécutions d'une unité libèrent chacune 1.
  - Le motif d'un achat par une station (émission vers le vendeur : `ITEM_SALE` ?) n'est pas fixé, ni le sort d'`ITEM_PURCHASE`, que remplace `ESCROW_PAYMENT` vers la destruction. Les métriques, `bornes.py` et `Fabrique.vente` (`tests/tools/test_metrics.py`, appelé par le test protégé `tests/observabilite/test_recalcul.py`) en dépendent.
* **Recommandation :** donner une table des écritures pour chaque cas : acteur contre bloc de station, des deux côtés ; acteur contre acteur ; libération ; frais ; loyer. Écrire la règle du séquestre : par exemple, chaque exécution débite `execution_amount`, et le reste n'est rendu qu'à l'exécution complète, à l'annulation ou à l'expiration.

### M7. Calculs de `schema/market.py` : fonctions existantes, formule des blocs, unités des prix - Gravité : majeur
* **Relecteurs :** `egm-codebase-details` (M10), `egm-implementation-readiness` (M5), `egm-style` (M2, M3, M24)
* **Passages :** lignes 813, 822, 860-872 ; Technical Plan, ligne 305
* **Écart :**
  - **Fonctions existantes.** `posted_price`, `sale_amount`, `purchase_cost` et `_diviseur` existent (`src/fourx/schema/market.py`, lignes 38-73) et attendent une base entière. L'étape protégée `steps_marche.py` (ligne 48) appelle `posted_price`. Le plan ne dit pas s'il faut les garder, les modifier ou les remplacer pour une base en dix-millièmes.
  - **Formule des blocs.** On ne sait pas si le coût de la tranche est arrondi avant le « × 100 ÷ quantité ».
  - **Unités.** La ligne 813 met les prix unitaires en centièmes, mais `base_price` est en unités d'argent (ligne 822).
  - **Contradictions.** La ligne 872 donne `base_price × coef_bp ÷ 10 000`, puis dit la valeur « gardée en dix-millièmes ». « `PriceRules`, inchangé, auquel s'ajoutent » se contredit dans la même phrase.
  - **Modules.** L'arrondi de `module_ask` n'est pas dit. Ce bloc unique contredit la « marche du même genre » de la ligne 305.
* **Recommandation :**
  - Pour chaque fonction existante, écrire Keep, Modify ou Delete.
  - Donner la formule exacte des blocs à partir de ces fonctions, avec ses arrondis, et réécrire C(q) pour une base en dix-millièmes.
  - Distinguer les montants et les prix de base (en unités) des prix d'ordres, de blocs et d'exécutions (en centièmes).
  - Corriger la ligne 305 : un seul bloc pour tout le stock de modules.

### M8. Les files peuvent se croiser sans jamais s'exécuter - Gravité : majeur
* **Relecteur :** `egm-implementation-readiness` (M6)
* **Passages :** ligne 1217 ; Technical Plan, points 2 bis et 3
* **Écart :**
  - Seul un ordre nouveau déclenche le rapprochement. Or la marche d'une station bouge sans ordre nouveau : la consommation, ou une exécution contre un autre côté, change son stock.
  - Un ordre d'acteur au repos peut donc se retrouver de l'autre côté d'un bloc de station sans être exécuté. Le carnet affiché est alors croisé.
* **Recommandation :** trancher. Soit les ordres au repos qui croisent la marche s'exécutent après chaque changement de stock, au prix de l'ordre au repos et dans l'ordre de priorité. Soit le croisement est accepté, et le plan dit comment l'écran l'affiche.

### M9. L'enveloppe de l'événement public `Trade` révèle le propriétaire de l'ordre - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M7), `egm-codebase-details` (M7)
* **Passages :** lignes 905, 914, 1217 ; Technical Plan, ligne 388
* **Écart :**
  - `emettre` remplit `actor_id`, `actor_kind`, `policy_id`, `policy_version` et `causation_id` (`src/fourx/core/step.py`, lignes 82-104). Un événement public est copié en entier pour tous les acteurs (`src/fourx/core/observe.py`, lignes 111-118).
  - Émis comme `Sale` aujourd'hui, `Trade` montrerait à tous qui a passé l'ordre. Cela contredit « Le propriétaire d'un ordre n'est jamais montré, sauf à lui-même ».
  - Si la cause est vide, les étapes protégées qui attribuent les ventes par `e.actor_id` perdent leur moyen de le faire.
  - On ne sait pas non plus à quel acteur va l'écriture `ESCROW_PAYMENT` vers le vendeur.
* **Recommandation :** fixer l'enveloppe de `Trade` (`actor_id`, `policy_*` et `causation_id` à `None`). Si nécessaire, ajouter un événement privé qui dit à chaque partie ce qu'elle a exécuté. Dire à quels acteurs vont les écritures d'un échange entre acteurs.

### M10. Le minage par objet est sous-spécifié - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M8), `egm-codebase-details` (M11)
* **Passages :** lignes 823, 843, 1226
* **Écart :**
  - « Une unité tous les `mining_period` ticks » : à quels ticks ? Multiples du tick global, ou compteur par vaisseau, absent de `Ship` ?
  - `MiningStarted.rate` vaut aujourd'hui `mining_rate` (`src/fourx/schema/events.py`, lignes 48-51 ; `step.py`, lignes 330 et 421) : que devient-il ?
  - `Mine.ore_id`, `Deposit.ore_id` et `mining_ore_id` gardent-ils ces noms pour un gaz ou un plasma ? J1 les justifiait par « ils ne concernent que les minerais » (ligne 799).
  - Un système peut-il porter plusieurs gisements ? `_placer` (`src/fourx/core/world.py`, lignes 58-92) en met un par système libre, et `t.gisement` ne rend que le premier.
* **Recommandation :** écrire la règle de comptage et le champ qui la porte, remplacer `MiningStarted.rate` (par exemple par `mining_period`), trancher les noms et fixer la règle de placement des gisements.

### M11. Les politiques de PNJ ne sont pas exécutables telles qu'écrites - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M9), `egm-codebase-details` (M20)
* **Passages :** lignes 1164, 1237-1240 ; Technical Plan, point 6
* **Écart :**
  - **Mémoire.** Le transporteur doit retenir son voyage, son prix visé et ses replacements (« au plus deux fois »). Le mineur doit retenir le module qu'il va acheter. Or `NpcHost` ne garde qu'un `frozenset[int]` (`src/fourx/clients/npc_host.py`, lignes 16-26). Le canari protégé `metrique-sans-version.json` (ligne 12) insère `return (), mettre_a_jour(observation, seen_empty)` dans `decide` : changer cette signature le casse.
  - **Transporteur.** Quantité achetée, prix limite et durée de l'achat ne sont pas fixés. Le « prix visé », la conduite après un achat partiel et les égalités non plus.
  - **Contradiction.** « Il l'annule, décharge le reste au hangar (`Transfer`) » : un ordre de vente annulé rend déjà ses objets au hangar, et la soute est vide. Le `Transfer` UNLOAD exigé par S9 n'est alors jamais joué.
  - **Mineur.** Le sort du reste d'une vente qui expire dans un hangar où il ne revient pas n'est pas dit.
  - **S9.** `CancelOrder`, UNLOAD et `FitModule` (seuil de 20 %) sont conditionnels, et la graine n'est pas fixée. Le scénario peut être impossible ou fragile. Sa durée (30 000 ticks) dans la tâche `tests` n'est pas évaluée.
* **Recommandation :**
  - Fixer l'interface de mémoire de l'hôte, en gardant `decide(observation, seen_empty)`, ou prévoir la modification du canari au point 8 quinquies.
  - Écrire la règle complète du transporteur, comme celle du mineur version 3 (lignes 1035-1039), et corriger la contradiction sur le déchargement.
  - Fixer la graine de S9, et vérifier sur cette graine que chaque ordre est joué.

### M12. `npc_host.py` ne peut pas appeler `world.npc_roles` : le contrat d'imports l'interdit - Gravité : majeur
* **Relecteur :** `egm-codebase-details` (M1)
* **Passages :** lignes 938, 1239
* **Écart :**
  - `.importlinter` (lignes 48-56, vérifié) interdit à `fourx.clients` d'importer `fourx.core`. Or `npc_roles` vit dans `core/world.py`. La tâche obligatoire `imports` échouerait.
  - `npc_roles` ne peut rendre que des `policy_id` (chaînes), pas des fonctions de `policies`. Son type de retour n'est pas fixé.
* **Recommandation :** faire la correspondance entre `policy_id` et politique dans `tools/generated_game.py` et `__main__.py`, qui en ont le droit, et garder `NpcHost(actor_id, policy)` sans import de `core`. Fixer la signature et le type de retour de `npc_roles`.

### M13. Les fonctions de `core/market/` n'ont pas de signature - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M10), `egm-codebase-details` (B1)
* **Passages :** lignes 1213-1222
* **Écart :**
  - Aucune signature n'est donnée pour `ladder.py`, `matching.py`, `fees.py`, `expiry.py`, `hangar.py`, `docking.py` et `modules.py`. Reçoivent-elles le `_Tick` privé de `step.py`, ou des tuples ? Que rendent-elles ?
  - L'objectif 22 (une fonction remplaçable seule) dépend de ce choix. L'arithmétique doit passer par `core/arith.py` (`mul_div_ceil`, `div_trunc`) : le plan ne le rappelle pas.
* **Recommandation :** donner la signature de chaque fonction et l'emplacement de l'état partagé du tick (voir B5).

### M14. Le découpage de la tâche `panneau` est sous-spécifié, et décrit mal le code actuel - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M11), `egm-codebase-details` (M12)
* **Passages :** ligne 1182
* **Écart :**
  - **Ce qui reste ouvert.** Le contenu et le nom de l'artefact. Les actions de dépôt et de récupération, et leur SHA (`test_workflows.py`, lignes 149-152, exige des actions épinglées). Le commit extrait par `panneau-base`. Le code de `panneau.py` lancé par la comparaison : celui de `main`, comme aujourd'hui ? L'artefact de la branche est une donnée non sûre. L'écriture exacte du `if:`, qui combine `always()`, `pull_request` et `needs.<tâche>.result`. Ce qui change dans `panneau.py`.
  - **Code mal décrit.** « `panneau_local.py` garde son interface et joue les deux parties l'une après l'autre » présente comme un acquis un changement de comportement. Aujourd'hui, les deux parties sont jouées en même temps (`.github/scripts/panneau_local.py`, lignes 10-11 et 68-108), et `panneau.py` reçoit aussi les deux dossiers de code (lignes 31-35).
* **Recommandation :** décrire les trois tâches : étapes, artefacts, commit extrait, commande de comparaison, contrôle de `needs`. Corriger la phrase sur `panneau_local.py`. Lister les tests de l'outillage (voir B2).

### M15. Tests économiques protégés : le changement attendu manque ou contredit le reste - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M12), `egm-codebase-details` (M13, M14), `egm-style` (M16, M17)
* **Passages :** lignes 1179-1181, 1187, 1245
* **Écart :**
  - **`tests/economie/test_prix.py`.** Il affirme que « le calcul part de stocks nuls », et recalcule les stocks à partir de `Sale` et `Purchase`. Les stocks de départ et `Trade` le cassent, et le plan dit seulement « ajoute ».
  - **Une mesure, trois noms.** L'objectif 9 dit file « vide », la ligne 1180 file « sans vente », les lignes 1187 et 527 file « pleine ». Aucun de ces termes n'est défini.
  - **`tests/economie/bornes.py`.** Il importe `Sale` en tête (ligne 25), lit `base_prices` (ligne 63) et `mining_rate` (ligne 76). Il exige « destruction = taxes + achats » (lignes 109-131) et une croissance positive. Les frais, le loyer et les paiements aux stations cassent ces règles. « La plus grande quantité vendable en 10 000 ticks » ne dit ni par qui, ni comment la calculer. J1 donnait une valeur vérifiable sur la graine 1.
  - **`tools/ranges.py`.** `tests/observabilite/test_bornes_m1.py` (protégé, lignes 11-18) exige que l'émission de `metric_ranges` égale `bornes(...).emission_max`. Le point 8 septies dit pourtant ses fourchettes « recalculées sur la nouvelle partie de référence ».
  - **`tests/rejeu/partie_reference.py`.** Ce fichier ne crée aucun PNJ (lignes 72-75), contrairement à ce qu'écrit le plan. Il associe chaque entité tirée à un vaisseau et suppose un gisement par système (lignes 94-131). Relever le motif `rapprochement`, dont l'entité n'est pas un vaisseau, le fait planter. Il espionne `fourx.core.step._minage`, ce qui oblige le minage à rester dans `step.py`.
* **Recommandation :**
  - Écrire les formules communes à `bornes.py` et `ranges.py` : stocks recalculés depuis l'état initial ; « destruction = taxes + frais + loyers + paiements aux stations » ; borne de croissance ; quantité vendable maximale, avec sa valeur sur la graine 1.
  - Définir un seul terme pour la mesure de l'objectif 9.
  - Dire ce qui change vraiment dans `partie_reference.py`, et fixer les contraintes sur `step.py` et `world.py`.

### M16. Le client minimal du point 8 septies, et l'amarrage dans les scénarios qui passent par le serveur - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M13), `egm-codebase-details` (M15, M18)
* **Passages :** lignes 1171-1173, 1247
* **Écart :**
  - `src/fourx/clients/analysis.py` (ligne 40) emploie la couleur `"ore_a"`, que le point 8 septies renomme. Il n'est modifié qu'au point 8 decies.
  - `textual_app.py` importe `Draft`, `offers` et `station_here` de `market.py`, mais n'est pas listé au point 8 septies.
  - « Reste jouable » : vendre exige d'être amarré, et l'écran n'a pas de touche d'amarrage avant le point 8 nonies.
  - `a_quai(etat, …)` rend un état, et ne sert qu'aux étapes qui appellent `step`. Les étapes qui passent par `Game` (`steps_ecrans.py`, lignes 95-99 ; `ecrans.feature`, lignes 50-66) n'ont aucun moyen d'amarrer : `sell_all` y recevra `NOT_AT_STATION`.
  - Ce que fait `a_quai` sans station dans le système n'est pas dit (`noyau.feature`, lignes 94-99, attend `NOT_AT_STATION`). Le comportement de `ClientModel.sell_all` n'est pas fixé : amarrage, prix limite, durée, source.
* **Recommandation :** ajouter `analysis.py`, `textual_app.py` et leurs tests au point 8 septies. Fixer le chemin de vente du client minimal et la règle de `sell_all`. Ajouter à `compat_j1.py` une aide qui envoie `Dock` par le serveur quand l'ordre existe, et fixer son comportement hors d'une station.

### M17. L'écran du point 8 nonies laisse des choix d'interface ouverts - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M14), `egm-codebase-details` (M20), `egm-style` (M22, Nit 7)
* **Passages :** lignes 940-949, 1269-1313 ; Technical Plan, ligne 477
* **Écart :**
  - Le service Équipement (`e`, `FitModule`) n'a aucun fichier. Marché et Hangar ont le leur.
  - **Touches manquantes :** choisir l'ordre que `x` annule ; choisir la source (soute ou hangar) d'une vente ; choisir l'objet dans le marché consulté de loin, où `↑` et `↓` choisissent la station.
  - **Valeurs non fixées :** le pas de `←`/`→` et de PgUp/PgDn ; le prix limite et la durée par défaut.
  - **Types non nommés :** celui de `layout.SCREENS`, et le lien entre un nom de cadre et son composant, dont dépend l'objectif 22. Les énumérations `BUY`/`SELL`, `CARGO`/`HANGAR` et `LOAD`/`UNLOAD`, et leur module. Le type rendu par `public_view`, `books_for` et `draft_order`.
  - **Signature absente :** celle de `ClientModel.transfer(...)`. Le sort de `Draft`, `offers` et `Offer` (`src/fourx/clients/market.py`, lignes 22-176) n'est pas dit.
  - `force_layout.py` est modifié, mais `test_force_layout.py` n'est pas listé.
  - Le point 7 justifie l'absence d'ADR en mettant le registre des icônes « dans le même module » (`units.py`). Le point 8 nonies crée pourtant `icons.py`.
* **Recommandation :** ajouter le fichier du service Équipement, compléter la table des touches et des valeurs par défaut, nommer chaque type et chaque signature. Aligner le point 7 et le point 8 nonies sur l'emplacement du registre.

### M18. Points 8 bis et 8 ter : feuille de route, statut des ADR et documents oubliés - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M15), `egm-codebase-details` (M21), `egm-style` (M12, M13)
* **Passages :** lignes 1135-1140, 1145-1148 ; Technical Plan, lignes 507-509
* **Écart :**
  - « `docs/feuille-de-route.md` : J2 ne garde que la fabrication » (ligne 1140) modifie une ligne qui n'existe pas (`docs/feuille-de-route.md`, lignes 7-17 : pas de J2, M6 présent). L'ADR 0017 (lignes 21-25) demande que la feuille de route nomme J2 à J4 et retire M6. Aucun point ne le fait.
  - Le point 8 bis ne dit « déjà rédigée » que de l'ADR 0014. Le point 9 du Technical Plan dit les ADR 0015 à 0017 « à rédiger », alors qu'elles existent au statut « proposée », comme le dit l'en-tête (ligne 9).
  - `docs/designs/niveau-2-m2-observabilite.md` (définition de `destruction_tax_gap`) n'est pas listé. Le statut des ADR 0004 et 0011, que les ADR 0015 et 0016 remplacent en partie, n'est pas dit.
* **Recommandation :** ajouter au point 8 ter les lignes J2 à J4 et le retrait de M6, le niveau 2 de M2 et le statut des ADR 0004 et 0011. Écrire « déjà rédigée, proposée » pour les quatre ADR au point 8 bis, et « (proposée) » au point 9.

### M19. La liste des mises à jour du glossaire est incomplète - Gravité : majeur
* **Relecteurs :** `egm-style` (M10), `egm-implementation-readiness` (M15), `egm-codebase-details` (M17)
* **Passages :** ligne 1148
* **Écart :**
  - **Termes du plan absents de la liste :** rapprochement, prix limite, côté, rang de départage, état de stockage, détenteur (`Holder`), partie publique de l'observation.
  - **Nom en conflit :** le plan dit « liste des cadres » (lignes 944, 1269), la liste prévoit « registre des cadres ».
  - **Entrées devenues fausses, non corrigées :** vente et achat (`Sell`, `Buy`, `Sale`, `Purchase`, `STOCK_TOO_LOW`) ; prix affiché ; calcul du prix ; motif ; réglages publics (`mining_rate`) ; historique des prix (`delivered`) ; onglet Marché (`offers`, `Offer`, `ClientModel.trade`) ; référence scriptée (version 4) ; gisement (`deposit_stock`, `regen_ticks`) ; destruction et écart entre la destruction et les taxes ; séquestre ; lecteur des versions ; mentions « M6 » de corporation et de rang, que l'ADR 0017 fait passer à J4.
* **Recommandation :** compléter les deux listes, et employer « liste des cadres ».

### M20. La version de la politique `hauler` n'est suivie par aucun contrôle - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M16), `egm-codebase-details` (M3)
* **Passages :** lignes 933-936, 1238 ; point 8 quinquies (absence)
* **Écart :**
  - `.github/scripts/versions.py` (lignes 22-27) ne lit que `("src/fourx/policies/scripted_miner.py", "POLICY_VERSION")`.
  - Un changement du transporteur, avec ou sans montée de version, échapperait au panneau et au contrôle de garde.
  - Les tests protégés liés ne sont pas listés : `tests/outillage/test_versions.py` (ligne 70), `test_panneau.py` (ligne 14), `test_panneau_local.py` (ligne 17), `test_garde.py` (ligne 295).
* **Recommandation :** ajouter au point 8 quinquies l'entrée de `hauler.py` dans `versions.py` et ces tests, et mettre à jour l'entrée « lecteur des versions » du glossaire.

### M21. Les réglages : valeurs incomplètes, réglages retirés et contrôles non décidés - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M17), `egm-codebase-details` (M9), `egm-style` (Nit 4)
* **Passages :** lignes 815-858, 1206, 1208
* **Écart :**
  - **Valeurs manquantes :** les prix de base exacts des 10 minerais (« de 10 à 15 ») et des 3 gaz (« de 24 à 32 ») ; le prix de base et le volume des modules ; le volume des ressources ; le coefficient d'un objet que la station n'échange pas, et celui des modules.
  - **Réglages retirés ou gardés :** le sort de `deposits_min/max` et `npc_min/max` n'est pas dit. Les noms « `systems_min`…`npc_max` » (ligne 846) laissent croire qu'ils restent.
  - **Constante :** par quoi remplacer `NOMBRE_DE_MINERAIS = 2` (`src/fourx/schema/market.py`, ligne 17) ? Elle est employée par `clients/frames.py` (ligne 104), `clients/map_view.py` (ligne 351), `tools/metrics.py` (ligne 93) et `tools/ranges.py` (ligne 66). L'indice de prix doit porter sur les minerais.
  - **Contrôles existants** (`src/fourx/core/tunables.py`, lignes 18, 33-42, 59-83) : on ne sait pas lesquels restent, ni comment ils intègrent `station_coef_min_bp`.
  - **Contrôles à ajouter :** `coef_min ≤ coef_max`, `miners_min ≤ miners_max`, `resources_per_station ≤ 13`, `plasma_stations ≤ stations_min`, nombre total de gisements ≤ `systems_min`.
* **Recommandation :** donner la liste des 17 objets avec toutes leurs valeurs, chaque réglage retiré ou gardé, chaque contrôle, et le remplaçant de `NOMBRE_DE_MINERAIS` avec ses appelants.

### M22. Bornes de temps de l'expiration, du loyer et du retrait seulement - Gravité : majeur
* **Relecteur :** `egm-implementation-readiness` (M18)
* **Passages :** lignes 881, 1231 ; Technical Plan, point 5 bis
* **Écart :**
  - Un ordre expire-t-il au tick `expiry_tick` ou après ? `expiry_tick` vaut-il tick d'arrivée + durée ?
  - Le retour à la normale « dès que tous ses hangars repassent sous leur part gratuite » est contrôlé quand : après chaque `Transfer`, à chaque règlement, ou au loyer suivant ? Le moment où `StorageChanged` est émis en dépend.
  - `RentCharged` est-il émis par acteur ou par hangar ? L'est-il quand le loyer est nul ?
  - S4 et S5 sont écrits avant le code.
* **Recommandation :** fixer ces trois règles.

### M23. `server/game.py` (`create_character`) et plusieurs tests appelants manquent - Gravité : majeur
* **Relecteur :** `egm-codebase-details` (M2)
* **Passages :** lignes 897, 1240, 1255-1258
* **Écart :**
  - `Game.create_character(self, kind)` construit `CreateCharacter(actor_kind=kind)` (`src/fourx/server/game.py`, lignes 137-150). Pour créer les PNJ avec leur module, il faut le changer, mais il n'est listé qu'au point 8 sexies, pour une autre raison.
  - Les étapes protégées l'appellent avec un seul argument : `steps_partie.py`, ligne 123 ; `steps_observabilite.py`, ligne 104.
  - Le plan ne dit pas si `module_id` est obligatoire, quel module reçoit un humain par défaut, ni si un transporteur a un module.
  - Deux tests non protégés ne sont pas listés : `tests/mesure/test_indicateur_avance.py` (lignes 36-49) et `tests/test_point_d_entree.py` (ligne 61, `npc_min`).
* **Recommandation :**
  - Ajouter `server/game.py` au point 8 septies, en gardant `create_character(kind)` utilisable par les étapes protégées (paramètre par défaut fixé).
  - Fixer le type de `module_id` (`Id` ou `Id | None`).
  - Lister les deux tests.

### M24. `StorageChanged.withdraw_only` (booléen) n'a pas de colonne de segment - Gravité : majeur
* **Relecteur :** `egm-codebase-details` (M5)
* **Passages :** lignes 912, 1209, 1211
* **Écart :** `TYPES_DUCKDB` ne connaît que les entiers, les chaînes et les énumérations (`src/fourx/schema/events.py`, lignes 143-147). Un autre type lève `TypeError` (lignes 194-196 ; `src/fourx/server/events_writer.py`, ligne 52). Le plan ne donne pas les types des champs d'événements.
* **Recommandation :** fixer le type de chaque champ nouveau. Ajouter `msgspec.inspect.BoolType: "BOOLEAN"`, ou prendre un entier, et le tester dans `tests/tools/test_segments.py`.

### M25. `Docked`, `Undocked` et `ModuleFitted` n'ont pas de système de référence dans `observe` - Gravité : majeur
* **Relecteur :** `egm-codebase-details` (M6)
* **Passages :** lignes 909-910, 1210
* **Écart :** `systeme_de_reference` lève `ValueError` hors de `DepositRegenerated`, `Departed` et `Arrived` (`src/fourx/core/observe.py`, lignes 101-108). `Docked` et `Undocked` n'ont pas de `system_id`. Sans changement, `observe` plante au premier amarrage.
* **Recommandation :** décrire l'extension de `systeme_de_reference`, avec sa règle exacte, ou ajouter `system_id` aux charges utiles.

### M26. Collisions de noms : `order_id`, `State.orders`, « dépôt », « ordre » - Gravité : majeur
* **Relecteurs :** `egm-codebase-details` (M17), `egm-style` (M5, M6)
* **Passages :** lignes 868, 881-885, 892, 899, 905, 914, 1148, 1229, 1233, 1251, 1253
* **Écart :**
  - `order_id` est déjà un `OrderId`, l'identifiant d'un ordre soumis (`src/fourx/schema/ids.py`, lignes 12-15 ; `OrderRefused`, `OrderResult`). `CancelOrder.order_id` et `OrderPlaced.order_id` désignent pourtant un ordre en file, de type entier.
  - `State.orders` reprend le nom du paramètre `orders` de `step`.
  - Le glossaire nomme déjà `AccountKind.ESCROW` « séquestre ». « Dépôt » désigne aussi le dépôt Git, et le point 8 ter veut l'ajouter au glossaire.
  - « Ordre » a trois sens : l'ordre du protocole (« Chaque ordre coûte une action »), l'ordre en file (« son premier ordre d'achat ») et la séquence (« dans l'ordre de passage »). `Holder` reprend les valeurs d'`ActorKind`.
* **Recommandation :** renommer, par exemple `open_order_id` et `State.open_orders`. Employer « séquestre » partout. Dire « ordre en file » pour un ordre de marché.

### M27. Visibilité des champs de `OpenOrder` illisible, et tri de `State` ambigu - Gravité : majeur
* **Relecteur :** `egm-style` (M9)
* **Passages :** lignes 881, 883
* **Écart :**
  - Ligne 881 : certaines classes de visibilité suivent un groupe de champs, d'autres un seul champ. On ne sait pas si `station_id`, `limit_price` ou `arrival_tick` sont publics.
  - Ligne 883 : « triés par identifiant, puis par (acteur, station) » se lit comme une clé secondaire, alors qu'il s'agit de deux tables triées différemment.
* **Recommandation :** écrire « publics : … ; privés : … ». Puis : « `orders`, trié par identifiant, et `hangars`, trié par (acteur, station) ».

### M28. Le suffixe `_bp` est détourné dans `rent_per_volume_bp` - Gravité : majeur
* **Relecteurs :** `egm-style` (M4), `egm-implementation-readiness` (N6)
* **Passages :** lignes 842, 870
* **Écart :** partout ailleurs, `_bp` veut dire « dix-millièmes ». Ici, le réglage est en centièmes d'unité d'argent, et `rent_due` divise par 100.
* **Recommandation :** renommer le réglage, par exemple `rent_per_volume_cents`, ou l'exprimer en dix-millièmes (valeur 100, division par 10 000).

### M29. Paragraphes de l'amendement sans marque, et « J1 » employé pour « le plan d'origine » - Gravité : majeur
* **Relecteur :** `egm-style` (M7, M8)
* **Passages :** lignes 744, 813, 914, 1154, 1187, 1206, 1334
* **Écart :**
  - **Marques manquantes.** Le second « **Difficulté principale :** » (ligne 744) et la phrase sur le retrait de `compat_j1.py` (ligne 1334) ne portent pas de marque. Ils se lisent comme du texte d'origine (convention, ligne 14).
  - **« J1 » ambigu.** « comme à J1 », « les trois de J1 », « la limite de J1 », « en plus de J1 » : l'amendement fait lui-même partie de J1.
* **Recommandation :** écrire « **Difficulté principale (amendement 1) :** », et rattacher la ligne 1334 à la marque du point 9. Définir au préambule « J1 d'origine » (points 1 à 8), et l'employer partout.

### M30. Termes ambigus ou en collision avec le glossaire - Gravité : majeur
* **Relecteur :** `egm-style` (M11, M14, M18, M19, M20, M21)
* **Passages :** lignes 936, 946, 1147, 1161, 1173, 1182, 1215, 1222, 1238, 1247, 1265, 1286-1287, 1305
* **Écart :**
  - **Transporteur ou marchand ?** L'Overview et l'objectif 23 promettent un « PNJ marchand ». Le plan livre `hauler`, le « transporteur ». Le glossaire (entrée « métier ») distingue ces deux mots.
  - **`ore_a` et `ore_b` renommés de deux façons.** Ils deviennent `minerai` et `gaz` (couleurs, lignes 1147 et 1247), puis `ore_1` et `ore_2` (clés d'objet, ligne 1173), sans qualificatif.
  - **« meilleur achat, meilleure vente »** (lignes 946, 1161) : le point de vue n'est pas dit.
  - **« modules »** au sens Python (ligne 1215), à côté de « module » au sens du jeu (ligne 1222).
  - **« panneau »** désigne le tableau de métriques de la CI au glossaire, et des zones de l'écran aux lignes 1286, 1287 et 1305.
  - **« construction de nuit »** (ligne 1265) mêle les contrôles de nuit et la construction quotidienne.
* **Recommandation :**
  - Écrire « transporteur (`hauler`), le prototype de PNJ marchand de l'objectif 23 ».
  - Qualifier chaque renommage : « les couleurs… », « les clés d'objet… ».
  - Écrire « meilleur ordre d'achat (le plus haut), meilleur ordre de vente (le plus bas) ».
  - Écrire « n'exporte que les sous-modules Python ».
  - Écrire « cadre » pour les zones d'écran, et « la tâche `canari` des contrôles de nuit ».

### M31. Deux codes de refus pour « pas amarré » - Gravité : majeur
* **Relecteurs :** `egm-style` (M15), `egm-implementation-readiness` (N8)
* **Passages :** lignes 916, 1162, 1233
* **Écart :** `NOT_DOCKED` est ajouté, et `NOT_AT_STATION` prend le sens « pas amarré à une station ». S10 et les contrôles de `PlaceOrder` emploient `NOT_AT_STATION`. Le rôle de `NOT_DOCKED` n'est dit nulle part.
* **Recommandation :** écrire « `NOT_DOCKED` : `Undock` d'un vaisseau qui n'est pas amarré ; `NOT_AT_STATION` : tout autre ordre hors quai », ou supprimer l'un des deux codes.

### M32. Types de pull request mal nommés aux points 8 octies et 9 - Gravité : majeur
* **Relecteur :** `egm-style` (M25, M26)
* **Passages :** lignes 1189, 1263, 1334
* **Écart :**
  - Le palier 3 quater annonce des « pull requests de fonctionnalité », alors que le point 8 octies est une pull request protégée.
  - « les premières pull requests de tests de J2 » ne correspond à aucun des trois types de `CLAUDE.md`.
* **Recommandation :** écrire « code (pull requests de fonctionnalité, et une protégée au point 8 octies) ». Écrire « d'abord par la pull request protégée qui modifie `tests/economie/` et `tests/rejeu/`, puis par la pull request de scénarios ».

---

### Mineurs

- **N1. Ordre des scénarios** (lignes 1162-1164) : S10 est listé entre S7 et S8. Le remettre après S9. (`egm-implementation-readiness` N1, `egm-style` Nit 12)
- **N2. Fichier inexistant** (ligne 1319) : `tests/clients/test_analysis.py` est marqué Modify, mais il n'existe pas (vérifié). Écrire Create, ou désigner le fichier qui teste la fenêtre. (`egm-implementation-readiness` N2)
- **N3. Fichier et fonction mêlés** (ligne 1284) : « `frames.py`, `texte_bulle` (Modify) » mêle un fichier et une fonction, et `frames.py` revient à la ligne 1288. « Bulle » désigne au glossaire l'infobulle d'une figure de la page d'accueil. Écrire « `frames.py` (Modify), fonction `texte_bulle` : l'infobulle… ». (`egm-implementation-readiness` N3, `egm-style` Nit 33)
- **N4. Ordre des PNJ** (ligne 938) : l'ordre entre mineurs de gaz et de plasma n'est pas donné. « `npc_count` rend leur somme » est vague. (`egm-implementation-readiness` N4, `egm-style` Nit 6)
- **N5. `BookView`** (lignes 922-923) : y a-t-il un carnet pour chaque couple station-objet, même vide ? Selon quel critère les `holders` sont-ils triés ? (`egm-implementation-readiness` N5, `egm-style` Nit 11)
- **N6. Durée d'une partie** (ligne 1187) : rien n'est prévu si la partie générée dépasse 8 minutes. « Sur le portable » n'identifie pas la machine, et le lien avec la limite de 10 minutes de la CI n'est pas dit. (`egm-implementation-readiness` N7, `egm-style` Nit 20)
- **N7. Dossier de revue** (ligne 1141) : `<date>` reste, alors que `docs/revues/2026-12-10-niveau-2-j1-commerce-amendement-1/` existe. (`egm-implementation-readiness` N9)
- **N8. Comptage des modules** : le stock de modules d'une station compte-t-il dans « stock de départ » ou dans « créé avec le monde » (Technical Plan, points 2, 4 et 5 ter) ? Il ne doit pas être compté deux fois dans `tools/invariants.py`. (`egm-implementation-readiness` N10)
- **N9. Contrôle statique** (ligne 1183) : `tests/core/test_determinisme_statique.py` (ligne 140, `NOYAU.rglob("*.py")`) couvre déjà `core/market/`. Retirer cette ligne, ou en dire le vrai but. (`egm-codebase-details` N1)
- **N10. `test_scenarios.py`** (ligne 1174) : il importe déjà `steps_marche` (ligne 10). La modification est inutile. (`egm-codebase-details` N2)
- **N11. Liste `do_not_mutate`** (ligne 1184) : `setup.cfg` (lignes 26-31) et `tests/outillage/test_mutation.py` (lignes 26-32 et 56) exigent la même liste dans le même ordre. Donner la liste finale. (`egm-codebase-details` N3)
- **N12. `world.label("ore", …)`** rend encore `ore_a` (`src/fourx/core/world.py`, lignes 112-116 ; `tests/core/test_monde_version_empreintes.py`, lignes 166-167). Préciser son sort. (`egm-codebase-details` N4)
- **N13. `schema/actors.py` et canari de `world.py`** (lignes 1208-1209) : `schema/actors.py` est listé sans qu'aucun nom des Interfaces ne l'exige. La contrainte du canari `taille-du-monde-par-hash.json` (ancre `_graphe` / `_entre` / `MOTIF_TAILLE`) sur la réécriture de `world.py` n'est pas rappelée. (`egm-codebase-details` N5)
- **N14. Préambule redondant** (ligne 742) : les deux dernières phrases répètent la ligne 738. (`egm-style` Nit 1)
- **N15. Stocks de départ des modules** (ligne 827) : écrire « 5 pour `module_ore`, 3 pour `module_gas`, 1 pour `module_plasma` ». (`egm-style` Nit 2)
- **N16. `consumed`** (ligne 825) : écrire « vrai si les stations consomment l'objet ; faux pour le plasma et les modules ». (`egm-style` Nit 3)
- **N17. Répartition des mineurs** (ligne 856) : donner l'ordre du calcul (le mineur de plasma est-il retiré avant le « un sur cinq » ?). (`egm-style` Nit 5)
- **N18. `Slice.volume`** (ligne 949) : « volume » désigne déjà l'encombrement. Nommer le champ `quantity` ou `traded`. (`egm-style` Nit 8)
- **N19. Arrondis** (lignes 864-870 contre 777-781) : « arrondi au-dessous » et « arrondi vers le bas » alternent. Choisir une forme. (`egm-style` Nit 9)
- **N20. Rédaction des scénarios** (lignes 1163, 1164, 1167, 1173) : supprimer la répétition « à partir de » dans S8 ; alléger « envoie et voit accepter » dans S9 ; écrire « au prix limite le plus bas (1 centième) » ; dire si le titre du scénario « Vendre toute une cargaison mêlée… » change. (`egm-style` Nits 13 à 15, 17)
- **N21. Identifiants de test en français** (`a_quai`, `prix_de_base`, ligne 1171) : la convention de langue demande l'anglais, mais c'est le précédent de `compat_j1.py`. À signaler au propriétaire, sans plus. (`egm-style` Nit 16)
- **N22. Point 8 quinquies** (lignes 1182, 1185) : le paragraphe de la ligne 1182 fait 110 mots. Le découper. Écrire « contrôles obligatoires » (terme du glossaire), et dire que `panneau-tete` correspond à la branche et `panneau-base` à `main`. Remplacer « (Modify, si nécessaire) » par la liste des fichiers concernés. (`egm-style` Nits 18, 19)
- **N23. Rédaction du point 8 septies** (lignes 1206-1253), corrections proposées :
  - « une valeur de `module_stations` supérieure à `stations_min` » ;
  - « la station qui échange le moins de ressources ; à égalité, celle de plus petit identifiant » ;
  - préciser les possessifs sans antécédent de la ligne 1210 ;
  - garder un seul sujet à la ligne 1217 ;
  - découper l'étape 1 du tick et rattacher chaque étape à sa phase (`MOVEMENT`, `MINING`, `TRADE`, `SETTLEMENT`) ;
  - remplacer « la bonne politique » par « celle que rend `npc_roles` » ;
  - remplacer « compile » et « changements minimaux » par « passe les tests et reste jouable » ;
  - supprimer la double négation de la ligne 1253.

  (`egm-style` Nits 21 à 28)
- **N24. Puces sans description** (lignes 1254, 1257, 1258, 1319) : ces puces s'arrêtent à « (Modify). ». (`egm-style` Nit 29)
- **N25. « ancre »** (ligne 1265) : jargon non défini. Écrire « une ligne visée introuvable ». (`egm-style` Nit 30)
- **N26. Point 8 nonies** (lignes 1274-1308) :
  - la colonne « Icône Nerd Font » du système contient un glyphe et non un point de code : écrire « U+25C6 (hors Nerd Font) » ;
  - « couleur selon l'état » prête à confusion : renvoyer à la règle du point 7 ;
  - « la palette à seize » : écrire « à seize couleurs » ;
  - dans le tableau des touches, « (remplace « a ou b ») » n'est pas expliqué ;
  - « service Hangar » alterne avec « service Hangar et soute » ;
  - écrire « Pg préc, Pg suiv » au lieu de « PgUp PgDn » ;
  - dire si `?` ouvre l'aide partout.

  (`egm-style` Nits 31, 32, 34, 35)
- **N27. Point 9 précisé** (lignes 1330-1332) : la liste n'a qu'une puce. En faire une phrase. « en mode développement » (objectif 10) manque. (`egm-style` Nit 36)
- **N28. Hors périmètre, à signaler** (ligne 435, Technical Plan, point 6) : « S'il gagnerait plus » est une faute. Écrire « S'il peut gagner plus ». (`egm-style` Nit 37)
- **N29. Constat sans objet** : le Nit 10 de `egm-style` (`OrderCancelled`) ne demande aucune correction. Il est écarté.

---

## Cohérence entre le plan et le Technical Plan

Relevé par `egm-implementation-readiness`.

**Points concordants :**
- l'ordre du tick (lignes 1224-1231 et Technical Plan, point 3) ;
- les refus (ligne 916 et ligne 358) ;
- l'amarrage ;
- la visibilité du module et de la station d'amarrage ;
- les fourchettes de l'ADR 0015.

**Écarts :**
- point 9 du Technical Plan (« à rédiger ») face aux ADR déjà rédigées (M18) ;
- point 6 (le transporteur décharge après une annulation) face au point 3 (une annulation rend les objets au hangar) (M11) ;
- « les ordres du marché ne sont bornés que par le budget », sans traduction dans le plan détaillé (M1, B4) ;
- point 2 bis (une « marche » de modules) face à `module_ask` (un seul bloc) (M7) ;
- point 7 (registre « dans le même module ») face à la création d'`icons.py` (M17) ;
- `Transferred` et `StorageChanged`, ajoutés par les Interfaces mais absents du point 8 du Technical Plan (sans gravité, à aligner) ;
- conséquences de l'ADR 0017 sur la feuille de route, absentes du plan (M18).

## Fichiers à ajouter au plan (synthèse)

- **Fichiers protégés :**
  - au point 8 quater : `tests/scenarios/rejeu.feature`, `observabilite.feature`, et les changements de fond de `noyau.feature` (débits de minage, `SUPERSEDED`) et de `partie.feature` (`mining_rate`) ; `tests/scenarios/steps/steps_noyau.py`, `steps_partie.py`, `steps_ecrans.py` et `steps_observabilite.py`, au-delà de la portée annoncée ;
  - au point 8 quinquies : `tests/rejeu/test_partie_reference.py` ; `.github/scripts/versions.py` ; `tests/outillage/test_workflows.py`, `test_versions.py`, `test_panneau.py`, `test_panneau_local.py`, `test_garde.py` ; le canari `.github/canaris/vente-sans-taxe-ecrite.json`, avancé du point 8 octies (B5) ;
  - au point 8 ter : `docs/feuille-de-route.md` (lignes J2 à J4, retrait de M6) ; `docs/designs/niveau-2-m2-observabilite.md`.
- **Code (point 8 septies) :** `src/fourx/core/fingerprints.py`, `src/fourx/server/game.py`, `src/fourx/clients/analysis.py`, `src/fourx/clients/textual_app.py`.
- **Tests non protégés :** `tests/test_point_d_entree.py`, `tests/mesure/test_indicateur_avance.py`, `tests/clients/test_analysis.py` (Create), `tests/clients/test_force_layout.py`, `tests/tools/test_divergence.py` (à vérifier).
