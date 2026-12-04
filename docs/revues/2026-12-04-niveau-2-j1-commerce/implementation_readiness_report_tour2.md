# Revue « Implementation Readiness » : J1, le marché des stations

**Document :** `/home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md`
**Verdict : pas prêt à coder.** 1 Blocker, 5 Major. Chacun se corrige par quelques lignes dans le document.

Revue faite par lecture seule : aucun test ni aucune commande n'a été lancé. Le contre-exemple du point 2 est calculé à la main. Les numéros de ligne sont ceux du document tel que relu juste avant ce rapport.

## 1. Blocker : modifier `setup.cfg` fait échouer un contrôle obligatoire

- **Lignes :** 376 (point 4).
- **Problème :** le plan ajoute les deux nouveaux écrans aux fichiers exclus des tests de mutation. Or un test protégé exige que cette liste soit exactement celle des trois fichiers actuels. Ce test n'est pas dans le plan. La pull request du point 4 sera donc rouge.
- **Preuve :** `/home/ezpk/Projects/4X/tests/outillage/test_mutation.py:26-30` (liste `EXCLUS`) et `:54` (égalité stricte avec `setup.cfg`). Le contrôle est lancé par `/home/ezpk/Projects/4X/.github/workflows/ci.yml:106-117`.
- **Correction :** ajouter au point 4 « `tests/outillage/test_mutation.py` (Modify) : `EXCLUS` reçoit `src/fourx/clients/market_view.py` et `src/fourx/clients/analysis.py`, dans le même ordre que `setup.cfg` ».

## 2. Major : la formule du prix contredit l'objectif 3

- **Lignes :** 39-40, 133, 287-294, et 427 (le test de propriétés).
- **Problème :** l'achat et la vente sont des différences de sommes arrondies vers le bas. Acheter une unité puis la revendre au tick suivant peut rapporter 1. Le test de propriétés de l'objectif 3 sera donc rouge, ou vert par chance.
- **Preuve, avec les réglages du document :** prix de base 8 (`/home/ezpk/Projects/4X/src/fourx/core/tunables.toml:8`), donc C(q) = 12q − q²/4000. Le stock est de 10 190, et on achète 1 unité à un tick de consommation.

  | Étape | Calcul | Résultat |
  | :-- | :-- | --: |
  | Achat | C(10190) − C(10189) = 96320 − 96314 | coût 6 |
  | Consommation | 10189 × 273 ÷ 10000, arrondi au-dessus = 279 | stock 9 910 |
  | Revente | C(9911) − C(9910) = 94375 − 94367 | 8, taxe 1, net 7 |
  | Bilan | 7 − 6 | **+1** |

- **Correction :** arrondir le coût d'un achat **au-dessus**, sur la différence exacte : une seule division de numérateur(q) − numérateur(q − n), au lieu de C(q) − C(q − n). D'après mon calcul à la main, cela supprime le gain avec les réglages prévus. Ajouter ce contre-exemple comme cas fixe dans `tests/proprietes/test_marche.py`.

## 3. Major : le second contrôle refuse un achat fait avec la dernière action

- **Lignes :** 397-398.
- **Problème :** « `step` refait ces contrôles » comprend `NO_ACTION_LEFT`. Mais l'action est déjà dépensée à l'examen de l'ordre. Un joueur à qui il reste 1 action passe à 0, et son achat valable est refusé.
- **Preuve :** `/home/ezpk/Projects/4X/src/fourx/core/step.py:186-187` (contrôle du budget), `:244-247` (dépense à l'examen) et `:438-442` (recharge en fin de tick seulement).
- **Correction :** écrire que le second contrôle ne refait que `STOCK_TOO_LOW`, `CARGO_FULL` et `INSUFFICIENT_FUNDS`. Ajouter un test avec un budget de 1.

## 4. Major : les durées de l'aide se heurtent à un scénario protégé

- **Lignes :** 168, 451-452.
- **Problème :** le plan veut des durées sans ticks, une aide qui passe par `units.py`, et `texts.duration_text` qui « reste ». Or une étape protégée exige que l'aide contienne le texte exact de `duration_text`, aujourd'hui « 400 ticks (≈ 20 min à 3 s) ». Si cette fonction ne change pas, l'aide garde les ticks, ou le contrôle `tests` est rouge au point 6.
- **Preuve :** `/home/ezpk/Projects/4X/tests/scenarios/steps/steps_ecrans.py:340-352` ; `/home/ezpk/Projects/4X/src/fourx/clients/texts.py:53-65`.
- **Correction :** préciser que `duration_text` garde son nom mais rend des heures et minutes, sans ticks ni icône, et que `units.duration(ticks)` vaut icône + deux espaces + `duration_text(ticks)`.

## 5. Major : des noms dont les scénarios S5 à S7 ont besoin ne sont pas fixés

- **Lignes :** 261, 313-319, 353-355.
- **Problème :** les étapes de S5 à S7 sont écrites avant le code, puis protégées. Une pull request de fonctionnalité ne pourra pas les corriger. Il manque :
  - les champs d'une ligne de `market.offers` ;
  - les valeurs de `period` et les champs d'une tranche de `PriceHistory.slices` ;
  - le type accepté et le type rendu par `ClientModel.trade`.
- **Preuve :** `/home/ezpk/Projects/4X/CLAUDE.md:63` demande de s'arrêter et d'interroger le propriétaire quand un identifiant n'est pas fixé. `sell_all`, le modèle de `trade`, rend `SubmitOrders | None` (`/home/ezpk/Projects/4X/src/fourx/clients/model.py:126`).
- **Correction :** ajouter ces types au tableau, par exemple :
  - `Offer(station_id, price, stock, jumps, ticks)` ;
  - `Slice(first, high, low, last, delivered)` ;
  - `Period.DAY`, `Period.WEEK` ;
  - `trade(orders: tuple[Sell | Buy, ...]) -> SubmitOrders | None`.

## 6. Major : la règle des PNJ laisse des choix qui changent la partie

- **Lignes :** 406-412, surtout 410 (étape 3).
- **Problème :** deux points ont plusieurs lectures. Chacune donne une autre partie de référence, d'autres empreintes, et un autre résultat pour la limite de 25 % (objectif 9).
  - **Le « montant net » :** celui du seul minerai à extraire, ou de toute la soute après le minage ? Et la quantité minée est-elle limitée par le stock connu du gisement ?
  - **La « meilleure station » :** selon le critère de l'étape 2 (net ÷ (trajet + remplissage)), ou selon celui de `guide.py`, que `gain.py` doit reprendre (valeur ÷ (trajet + 1)) ?
- **Preuve :** `/home/ezpk/Projects/4X/src/fourx/clients/guide.py:43-64` (critère de la station) et `:113-141` (valeur de toute la soute).
- **Correction :** écrire la formule complète de l'étape 3 :
  - quantité = min(place libre, stock connu), employée aussi pour la durée du minage ;
  - montant net du minerai extrait seul **ou** de toute la soute, un seul des deux ;
  - le critère de choix de la station, nommé.
