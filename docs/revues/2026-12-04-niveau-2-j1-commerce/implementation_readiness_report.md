# Revue de style : /home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md, lignes 226-406

Lus en entier : le document, le persona et `/home/ezpk/Projects/4X/docs/glossaire.md`. Je n'ai ouvert ni le code, ni `CLAUDE.md`, ni les ADR, ni les maquettes.

**Bilan : 0 Blocker, 16 Major, 20 Nit.** Le ton est factuel, sans emphase ni jugement de valeur. Le défaut principal est l'inverse du remplissage : des phrases trop elliptiques, qui se lisent de deux façons.

## Major

**1. Ligne 326 : consommation à chaque tick, ou tous les 500 ticks ?**
- Raison : « chaque station consomme une part de ses stocks […] en fin de tick » se lit « à chaque tick ». Cela contredit la ligne 117.
- Proposition : « tous les `consumption_ticks` ticks, en fin de tick, chaque station consomme `consumption_bp` de chacun de ses stocks, arrondi à l'entier supérieur. »

**2. Lignes 302-308 : formule incomplète.**
- Raison : « recette = …, puis la taxe » ne dit pas si la taxe est retirée. `H` et `L` sont « les deux bornes de prix », sans dire laquelle est laquelle. « Recette cumulée » n'est pas défini.
- Proposition : « `H` = `price_high_bp`, `L` = `price_low_bp`. `C(q)` est la somme payée, avant taxe, pour faire passer le stock de 0 à `q`. » Puis : « vendre n : montant avant taxe = C(q + n) − C(q) ; le vendeur reçoit ce montant moins la taxe ».

**3. Ligne 310 : affirmation invérifiable, et trop forte.**
- Raison : « Vérifié sur 200 000 tirages » ne dit ni par quoi, ni sur quelles valeurs. « Toujours au moins 1 » n'est vrai que si les réglages sont valides (ligne 314). « Ne change rien » ne dit pas si la taxe est comprise.
- Proposition : « Un essai sur 200 000 cas tirés au hasard, avec des réglages valides, n'a trouvé aucun contre-exemple : découper une vente ne change pas le montant avant taxe, une unité vaut au moins 1, et l'aller-retour sur place ne rapporte jamais d'argent. `test_market.py` reprend ces vérifications. »

**4. Ligne 290 : calcul faux si on le lit à la lettre.**
- Raison : « le prix de base multiplié par `price_high_bp` » donne un prix 15 000 fois trop grand.
- Proposition : « le prix le plus haut devient 150 % du prix de base (`base_price × price_high_bp ÷ 10000`) ».

**5. Ligne 238 : « en points de base du prix de base ».**
- Raison : « base » a deux sens dans la même expression. Et ce n'est pas la station qui est vide, mais son stock de l'objet.
- Proposition : « prix quand le stock de l'objet est vide, puis plein, en dix-millièmes du prix de base (15000 = 150 %) ».

**6. Ligne 283 : « et la consommation 0 ».**
- Raison : deux réglages portent la consommation, `consumption_ticks` et `consumption_bp`. Mettre le premier à 0 n'a pas le même sens.
- Proposition : « `price_high_bp` et `price_low_bp` y valent 10000, et `consumption_bp` y vaut 0. »

**7. Ligne 317 : réglages publics non nommés.**
- Raison : « ce que demande le calcul du prix » est vague, alors que le glossaire définit les réglages publics comme une liste fermée. « Cette liste » peut aussi désigner la liste des objets.
- Proposition : « `PublicTunablesView` reçoit le taux de taxe, `price_high_bp`, `price_low_bp` et `full_stock`. L'ADR 0003 permet à un document de niveau 2 d'allonger la liste des réglages publics. »

**8. Ligne 323 : double contrôle de l'achat.**
- Raison : « à l'examen » n'est pas défini. « Ce second cas » renvoie à un cas qui n'a pas été présenté. « L'action est dépensée » suppose de penser au budget d'actions.
- Proposition : « `step` contrôle un achat deux fois : quand il examine les ordres, puis juste avant de l'exécuter, car un autre vaisseau a pu vider le stock entre-temps. Un achat refusé au second contrôle compte quand même dans le budget d'actions. »

**9. Lignes 314 et 350 : « le tableau » est ambigu, et le critère manque.**
- Raison : deux tableaux donnent des réglages (lignes 119-124 et 234-245). On ne « mesure » pas des réglages, mais leurs effets. Rien ne dit quand une valeur « doit changer ».
- Proposition, ligne 350 : « Avant de demander la fusion, l'agent de code refait sur le vrai code les mesures du Technical Plan, point 2. Si [critère chiffré à fixer], il propose de nouvelles valeurs au propriétaire. » Ligne 314 : « les réglages du tableau « Noms fixés par ce document » ».

**10. Ligne 332 (et objectif 9, ligne 43) : fourchettes annoncées, mais absentes.**
- Raison : l'objectif 9 parle de « fourchettes fixées par ce document ». Le plan dit seulement qu'elles sont « calculées avec les deux bornes de prix ». Aucune valeur ni formule n'est donnée.
- Proposition : écrire ici les fourchettes ou leur formule. Sinon, corriger l'objectif 9 : « dans les fourchettes calculées par `tools/ranges.py` ».

**11. Lignes 264 et 332 : « l'écart […], qui retire aussi les achats ».**
- Raison : on ne sait pas ce qui est retiré de quoi. Le terme du glossaire est « écart entre la destruction et les taxes ».
- Proposition : « l'écart entre la destruction et les taxes devient : destruction − taxes − argent payé pour les achats ».

**12. Lignes 393 et 396 : contradiction avec le glossaire.**
- Raison : `compat_j1.py` est dans `tests/scenarios/steps/`, et serait supprimé « dans la dernière des deux », donc dans la pull request protégée. Or, selon le glossaire, celle-ci ne contient que des chemins protégés « autres que les scénarios ».
- Proposition : inverser l'ordre. « Une pull request protégée, puis une de scénarios » ; `compat_j1.py` (Delete) va dans la pull request de scénarios. À vérifier avec `CLAUDE.md`.

**13. Ligne 265 : mise à jour du glossaire incomplète.**
- Raison : « les noms ci-dessus » est imprécis. De plus, des entrées existantes deviendront fausses : référence scriptée (version 2), réglages publics, motif (`ORE_SALE`), écart entre la destruction et les taxes. Enfin, « fenêtre » y désigne déjà une tranche de 10 000 ticks.
- Proposition : « ajoute les noms du tableau « Noms fixés par ce document » et les termes objet, liste des objets, stock de station, consommation, fenêtre d'analyse ; corrige les entrées référence scriptée, réglages publics, motif, et écart entre la destruction et les taxes ».

**14. Ligne 368 : « un ordre par objet et par tick ».**
- Raison : deux lectures. Soit tous les objets sont vendus au même tick, avec un ordre chacun. Soit un seul ordre part à chaque tick.
- Proposition, selon l'intention : « un ordre par objet, tous au même tick », ou « un ordre par objet, envoyés l'un après l'autre, un par tick ».

**15. Ligne 384 : « tant que la partie n'a pas dépassé la période précédente ».**
- Raison : « précédente » peut vouloir dire « la ligne du dessus » ou « le temps écoulé avant ». Le cas de « 1 jour » n'est pas dit. La ligne 62 parle de la longueur de l'historique, pas de celle de la partie.
- Proposition : « « 1 jour » n'est jamais grisé. « 1 semaine » l'est tant que l'historique couvre un jour ou moins, « 1 mois » une semaine ou moins, « 1 an » un mois ou moins. »

**16. Lignes 385-386 : contenu de la fenêtre d'analyse.**
- Raison : l'objectif 12 demande aussi l'écart entre stations, absent de la liste. « `o` outils » n'est expliqué nulle part. `◂` et `▸` ne sont pas des touches, alors que `↑` et `↓` en sont.
- Proposition : ajouter « l'écart entre stations » à la ligne 385. Écrire « `←` et `→` : changer de période ; `o` : [dire ce que la touche affiche ou masque] ».

## Nit

1. **Ligne 228** : « laisse verts les contrôles » est maladroit. « Les contrôles obligatoires réussissent sur chaque pull request. »
2. **Listes de fichiers (283, 316, 332, 336, 343-346, etc.)** : la convention n'est pas écrite. Ajouter après la ligne 228 : « Un fichier cité sans dossier est dans le même dossier que le précédent. »
3. **Ligne 240** : « rythme et part de la consommation ». « Tous les 500 ticks, la station consomme 6,7 % de son stock. »
4. **Ligne 245** : un seul sens pour trois codes. « Objet inconnu ; stock de la station insuffisant ; argent insuffisant. » Colonne « Où » : « codes de refus », le terme du glossaire.
5. **Ligne 254** : « Celle-ci les étend » a un antécédent flou. « L'ADR 0012 les autorise aussi pour les courbes, et permet… »
6. **Ligne 257** : remplacer `<date>` par `2026-12-04`, la date du dossier qui existe déjà.
7. **Lignes 261-262** : « les statuts » et « §4, invariant 3 » ne disent pas le changement. Donner les nouveaux statuts, et écrire « l'invariant 3 du §4 devient la formule du Technical Plan, point 4 ».
8. **Ligne 267** : rien n'est dit d'un refus de l'ADR 0012. Ajouter une phrase.
9. **Ligne 276 (S3)** : « rien ne change ». « Le stock, l'argent et la soute ne changent pas. »
10. **Ligne 284** : « cargaison mêlée ». « Le scénario qui vend une cargaison de plusieurs minerais est gardé. »
11. **Ligne 292** : « Seule la division entière y est permise » semble interdire l'addition. « La seule division permise y est la division entière. »
12. **Lignes 298 et 347** : « les références ». Employer « les empreintes de référence », comme à la ligne 166 et dans le glossaire.
13. **Ligne 325** : « la soute se remplit en volume ». « La place prise en soute se compte en volume. »
14. **Ligne 334** : « Le client, au plus court » est une tournure obscure. « Le client, changements minimaux ».
15. **Ligne 343** : « La docstring de `plans_vides` est corrigée au passage » ne dit pas quelle erreur corriger, et n'a pas de lien visible avec J1. Préciser l'erreur, ou retirer la phrase.
16. **Lignes 310, 314 et 352-356** : « unité » désigne un exemplaire d'un objet, puis une unité de mesure. Écrire « unité de mesure » au point 6. À la ligne 354, la fonction écrit « une valeur avec son icône », pas « une unité ».
17. **Ligne 355** : « il ne désignait que la meilleure station » est ambigu. « Son seul rôle était de désigner la meilleure station. »
18. **Lignes 363-369** :
    - « écran Marché », « onglet » et « cadre « Marché » » se mélangent. Garder « onglet Marché » pour l'ensemble.
    - « Aucun affichage, pour rester testable seul ». « Ce module n'affiche rien : il se teste sans l'écran. »
    - « les touches de la maquette » : les lister en texte, comme à la ligne 386.
    - « l'infobulle d'un objet » : dire ce qu'elle affiche.
19. **Lignes 375-377** :
    - « prix d'ouverture » et « prix de fin » ne vont pas ensemble. « Le premier prix, le plus haut, le plus bas et le dernier. »
    - « déduite de la hausse du stock » : un achat au même tick fausse le compte. « Estimée d'après la hausse du stock. »
    - En-têtes : « Durée d'une tranche » et « Nombre de tranches ».
    - La ligne 162 dit « point » pour la même chose. Garder « tranche ».
20. **Lignes 370, 387 et 388** :
    - Les lignes 370 et 388 n'ont pas de description, contrairement aux autres.
    - Ligne 387, « l'expliquent » a un antécédent flou. « `model.py` remplit l'historique, `textual_app.py` ouvre la fenêtre d'analyse, `texts.py` la décrit dans l'aide » (répartition à confirmer).


---

# Revue « Implementation Readiness » : `/home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md`, lignes 226-406

**Verdict : le plan n'est pas prêt.** Un ingénieur devrait prendre de nombreuses décisions importantes. Surtout, des tests protégés rendraient rouges les contrôles obligatoires des points 5 et 6, et une pull request de fonctionnalité ne peut pas les corriger.

La revue est faite par lecture du document, du code, des tests et de la CI. Rien n'a été exécuté.

## Blockers

### B1. Les interfaces que les tests protégés doivent appeler ne sont pas fixées
- **Lignes :** 232-245, 271-286, 302, 316-317, 354, 365-366, 375-386.
- **Constat :** les étapes de S1 à S7 sont écrites et protégées au point 3, avant le code des points 5, 7 et 8. Elles ont donc besoin de noms exacts. `CLAUDE.md` impose aussi de s'arrêter si un identifiant manque. M1 avait un point « Les interfaces » pour cela. Il manque :
  - les champs de `Purchase`, de `StationConsumed`, et du nouveau `Sale` ;
  - les fonctions de `schema/market.py` et leurs signatures ;
  - le paquet où vit `Item` (`schema` n'importe pas `core`), et les champs ajoutés à `Observation` et à `PublicTunablesView` ;
  - le motif et l'entité du tirage à clé, qui entrent dans les empreintes ;
  - les fonctions de `units.py`, `market.py`, `price_history.py`, et la méthode de `ClientModel` qui vend des quantités choisies.
- **Risque lié :** un scénario en attente doit échouer (`xfail(strict=True)`). S6 écrit avec de simples ordres `Sell` passe déjà aujourd'hui, donc la CI serait rouge.
- **Correction :** ajouter une section « Interfaces » avec champs, types et signatures. Dire que S5 à S7 passent par les nouvelles fonctions du client.

### B2. Deux nouveaux types d'événement cassent un scénario protégé
- **Lignes :** 243, 282-283, 316.
- **Constat :** `steps_observabilite.py` contient une liste `TYPES` de neuf types, et `neuf_segments` exige exactement ces fichiers. `Purchase` et `StationConsumed` en ajoutent deux : le contrôle `tests` devient rouge au point 5. `compat_j1.py`, tel que décrit, ne couvre pas cette liste.
- **Correction :** au point 3, déduire `TYPES` de `event_columns()`. Ajouter `observabilite.feature` aux fichiers modifiés (« pour les neuf types »).

### B3. Les scénarios de partie supposent un prix fixe
- **Ligne :** 283.
- **Constat :** seuls « les scénarios du noyau » gardent des prix fixes. Or `steps_partie.py` charge `tunables.toml` et vérifie `paiement = quantité × prix`. Trois scénarios de `partie.feature` échoueraient au point 5. Cette étape lit aussi `vente.price`, qui disparaît.
- **Correction :** choisir et écrire la règle : prix fixes aussi dans `reglages_de("de test")`, ou montant attendu calculé par `schema/market.py`. Demander que les points 3 et 4 soient essayés sur une branche locale du point 5 avant d'être fusionnés : sans cela, « valables avant et après » n'est vérifié par rien.

### B4. L'outil de régénération des références peut planter
- **Lignes :** 291, 325, 347.
- **Constat :** `relever_epuisement` (`tests/rejeu/partie_reference.py`, protégé) intercepte tous les `keyed_draw` de `core/step.py`. Il cherche ensuite le gisement du système du vaisseau. Un tirage pour une vente, dans une station sans gisement, lève `KeyError`. Dans les autres cas, il compte de faux départages. Les références du point 5 ne pourraient pas être régénérées. Le point 4 ne prévoit que « la même adaptation » de noms.
- **Correction :** au point 4, ne relever que les tirages de motif `"minage"`.

### B5. Les canaris sont liés au code que J1 réécrit
- **Lignes :** 322-330.
- **Constat :** `tests-outillage` (obligatoire) vérifie que chaque canari s'applique encore. Deux sont concernés :
  - `metrique-sans-version` exige, dans `_gisement_vise`, un seul appel à `min` contenant `dist[d.system_id]` ; la politique version 3 réécrit ce choix ;
  - `vente-sans-taxe-ecrite` exige, dans `_commerce`, un seul `t.passer` contenant `Reason.SALE_TAX`, et une variable `taxe`.

  `.github/` est protégé : le point 5 ne peut pas les corriger.
- **Correction :** au point 4, ancrer le premier canari sur une fonction stable (`decide`, en `debut_de_fonction`). Pour le second, imposer au point 5 de garder cette forme dans `_commerce`.

### B6. Les icônes du point 6 contredisent des textes protégés
- **Lignes :** 354-361.
- **Constat :** « toutes les unités passent par `units.py` », avec une icône devant le nombre. Or `steps_ecrans.py` exige au mot près « … est dans system_k (2 sauts) » et « fin de minage : ore_x q/capacité ». Il appelle aussi `texts.duration_text`. Le point 6 serait rouge.
- **Correction :** au choix, exclure de la règle les refus et les alertes, ou faire lire ces textes aux étapes par `texts.sauts(n)` dès le point 3. Écrire que `texts.duration_text` et `ClientModel.sell_all` sont conservés.

### B7. Le résultat d'un achat refusé à l'exécution n'est pas défini
- **Ligne :** 324.
- **Constat :** aujourd'hui, `_appliquer` écrit « ordre accepté » dès l'examen. Si l'achat échoue ensuite, le plan ne dit pas s'il y a un ou deux résultats, ni si `OrderRefused` est émis, ni avec quel code. Un test existant exige un seul résultat par ordre.
- **Correction :** par exemple, le résultat d'un `Buy` est écrit dans `_commerce` : un seul résultat, avec le code du premier contrôle en échec et l'événement `OrderRefused`.

### B8. La règle des PNJ n'est pas spécifiée
- **Lignes :** 151, 330.
- **Constat :** « qui rapportent le plus par tick, aux prix affichés » ne suffit pas. Il manque :
  - le gain (prix affiché × quantité, ou recette le long de la courbe ; avant ou après taxe) ;
  - la durée comptée, les égalités et les stocks inconnus ;
  - la cargaison mêlée, et le moment de vendre ou de changer de station en route.

  Cette règle fixe les empreintes, et les réglages de prix ont été choisis avec elle.
- **Correction :** écrire l'algorithme complet, comme l'en-tête de `scripted_miner.py`, en reprenant celui de la simulation.

## Majors

1. **Prix affiché absent (l. 302-308).** Seule la recette cumulée `C(q)` est donnée. Les PNJ, l'écran, l'historique et S1 emploient le prix affiché. *Correction :* par exemple `b × (H·F − (H−L)·m) ÷ (10000·F)`, arrondi vers le bas.

2. **Consommation incomplète (l. 326).** La phrase se lit « à chaque tick ». Il manque la condition (`tick` multiple de `consumption_ticks`), la place dans `_reglement`, le nombre d'événements, et le cas d'une quantité nulle (stock à 0, ou `consumption_bp` = 0 dans les scénarios). *Correction :* un événement par station et par objet, seulement si la quantité est positive, dans l'ordre des identifiants.

3. **Ordre des refus de `Buy` (l. 245, 324).** M1 fixe cet ordre pour chaque commande. *Correction :* après les contrôles communs, `NOT_AT_STATION`, `QUANTITY_NOT_POSITIVE`, `UNKNOWN_ITEM`, `STOCK_TOO_LOW`, `CARGO_FULL`, `INSUFFICIENT_FUNDS`, puis `NO_ACTION_LEFT`. Dire aussi quel code reçoit un `Sell` d'objet inconnu, et donner les textes français : `refusal_text` lève une erreur sur un code inconnu, et le texte de `CARGO_FULL` (« allez vendre ») ne convient pas à un achat.

4. **Objectif 9 non couvert (l. 290).** Il promet des fourchettes « fixées par ce document », prix compris, contrôlées en CI. Aucune n'y figure, et aucun test ne porte sur les prix. *Correction :* donner les fourchettes et le test protégé, au point 4.

5. **Fourchettes de la page d'accueil (l. 332).** « Calculées avec les deux bornes de prix » ne donne pas les formules de `price_index` et de `velocity`. Les seuils `inequality` et `idle_share` (100 ‰) ne sont pas revus, alors qu'un scénario protégé exige « économie et jeu » au vert sur 10 000 ticks. *Correction :* donner chaque formule et chaque seuil.

6. **Arrondi du prix le plus haut (l. 290, 332).** Sur la graine 1, 15 × 1,5 = 22,5. `test_bornes_m1.py` exige l'égalité entre `bornes.py` (point 4) et `ranges.py` (point 5). *Correction :* fixer l'arrondi, par exemple au-dessus. Dire comment les valeurs écrites en dur dans `test_bornes.py` (15 et 900 000) restent justes avant et après.

7. **Ordre du point 9 contraire au circuit (l. 393-396).** `compat_j1.py` est une définition d'étapes. Le supprimer dans la seconde pull request, dite protégée, est interdit par `CLAUDE.md`. *Correction :* inverser : d'abord la pull request protégée (`economie`, `rejeu`, `observabilite`), puis celle de scénarios, qui supprime le fichier.

8. **L'écran désigne encore la meilleure station (l. 355-356).** `frames.texte_stations` marque le meilleur prix d'une ★. La touche `d` présélectionne la destination conseillée par `next_step`. Le plan n'en parle pas, alors que l'objectif 10 l'interdit. *Correction :* retirer la ★, et fixer la ligne présélectionnée (le système du vaisseau, par exemple).

9. **Nouvelle mesure des réglages (l. 350).** Ni l'outil, ni les mesures, ni le seuil qui oblige à changer une valeur ne sont donnés. *Correction :* nommer le script et sa place, le nombre de graines et de ticks, et les limites acceptées.

10. **Soute en volume (l. 325).** Le minage et plusieurs tests emploient `sum(cargo) >= capacity`. Avec un volume supérieur à 1, il faut dire combien d'unités entrent et quand la soute est « pleine ». *Correction :* unités = volume libre ÷ volume de l'objet, arrondi vers le bas ; pleine si ce nombre vaut 0.

11. **`ore_id` ou `item_id` (l. 237).** Le tableau donne `item_id` pour « ordres, événements ». Rien ne dit si `Mine`, `MiningStarted`, `Deposit` et `mining_ore_id` changent. Des étapes protégées emploient `Mine(ore_id=…)`. *Correction :* écrire qu'ils gardent `ore_id`, si c'est le choix.

12. **Écran Marché (l. 365-369).** Manquent les seuils de « elle en a trop » et « elle en manque » (et le texte entre les deux), la règle de recherche, le pas de `◂ ▸`, les quantités de départ, et l'écran hors d'une station. L'infobulle de la maquette affiche « minerai », mais `Item` n'a pas de catégorie. *Correction :* fixer ces règles, ou retirer ce mot.

13. **Fenêtre d'analyse (l. 375-386).** L'« écart entre stations » de l'objectif 12 n'est dans aucun fichier du plan. Manquent aussi la longueur de la moyenne mobile, ce que fait `o`, et la référence du « ▲ 4 % » de la maquette. *Correction :* les ajouter.

14. **Icônes (l. 354, 357).** Ni les caractères Nerd Font ni les symboles simples ne sont donnés. Le chemin de l'option `--symboles-simples` jusqu'à `units.py` ne l'est pas non plus. *Correction :* un tableau unité / code Unicode / symbole simple, et le paramètre de `FourxApp`.

15. **Cas de test absents (l. 340-346, 359, 370, 388).** « Le calcul du prix » ou « les règles nouvelles » ne sont pas des cas. `schema/market.py`, fichier neuf, est en plus soumis au plancher de mutation de 80 %. *Correction :* lister les cas : stock à 0, à `F` et au-delà, vente qui franchit `F`, vente découpée, aller-retour, deux achats concurrents.

16. **Invariant des biens (l. 331).** Le plan ne dit pas si l'égalité est vérifiée au total ou par objet, ni comment compter un stock initial non nul, nécessaire à S4. `MiningEnded` ne porte pas le minerai : une vérification par objet demande plus de données. *Correction :* trancher, et ajouter les stocks initiaux au membre « extrait ».

## Nits

- **L. 343-346 :** deux tests à modifier manquent : `tests/core/test_entiers_64_bits.py` (qui fixe aussi `snapshot_schema_version=1`) et `tests/proprietes/test_proprietes.py`.
- **L. 291, 395 :** `test_recalcul.py` n'emploie aucun ancien nom : rien à y adapter. En revanche, `aide_page.py` (protégé) appelle `Fabrique.vente(minerai=, quantite=, prix=)` de `test_metrics.py` : garder cette signature au point 5.
- **L. 314 :** le type `PointsDeBase` est limité à 10 000, donc `price_high_bp` = 15000 serait refusé. Préciser le type, et le contrôle `price_low_bp ≤ price_high_bp`.
- **L. 244 :** fixer la place de `ITEM_PURCHASE` dans `Reason` (à la fin), car les compteurs du registre suivent cet ordre.
- **L. 377-382 :** donner les tranches en ticks (100, 600, 2 400, 28 800) : la vitesse du mode développement change la durée réelle.
- **L. 280 :** S7 sur un vrai jour joué demande 28 800 ticks dans la tâche `tests`. Dire que l'historique est rempli par des observations construites à la main.
- **L. 316 :** les commentaires « neuf segments » de `events_writer.py` et `segments.py` deviennent faux.

## Vérifié, sans défaut
- La formule `C(q)` correspond au prix en ligne droite du Technical Plan, et l'aller-retour sur place perd bien la taxe.
- Les points 5 à 8 ne touchent aucun chemin protégé, hors `tests/references/`, ce qui est permis.
- `rules-1` vers `rules-2` respecte la règle « plus un » du contrôle de garde.
- L'ordre général (documents, scénarios, autres tests protégés, code) respecte le circuit, sauf au point 9.


---

# Revue de `/home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md`, lignes 226-406

**Verdict : pas prêt à coder.** 5 Blocker, 22 Major et 8 Nit. Revue faite par lecture seule : je n'ai lancé ni test, ni CI, ni simulation.

Les chemins sont relatifs à `/home/ezpk/Projects/4X/`. « l. » désigne une ligne du plan.

## Blocker

**B1. Deux canaris protégés cassent au point 5** (l. 320-332)
- **Preuve :**
  - `.github/canaris/metrique-sans-version.json:7-14` exige dans `_gisement_vise` (`scripted_miner.py`) un appel `min` contenant `dist[d.system_id]`. La politique v3 choisit par gain, donc cette ancre disparaît.
  - `.github/canaris/vente-sans-taxe-ecrite.json:7-14` exige dans `_commerce` (`step.py`) un seul `t.passer` contenant `Reason.SALE_TAX`, une variable `taxe`, et `SALE_TAX` au rang 1 de `Reason`.
  - `tests/outillage/test_canaris.py:174-179` applique ces ancres au vrai code. Une PR de fonctionnalité ne peut pas modifier `.github/**`.
- **Correction :** au point 4, ancrer le premier canari sur un code que la v3 garde. Au point 5, imposer la forme de `_commerce` et ajouter `ITEM_PURCHASE` en fin de `Reason`.

**B2. `partie_reference.py` casse à cause du tirage des échanges** (l. 291)
- **Preuve :** `tests/rejeu/partie_reference.py:86-131` espionne tous les `keyed_draw` de `step`, sans filtrer le motif. Il cherche ensuite le gisement du système du vaisseau (l. 125-127). Un échange dans une station sans gisement donne un `KeyError`, sinon un faux départage. « La même adaptation » ne couvre pas ce cas : le seul ancien nom du fichier est un texte, l. 138.
- **Correction :** au point 4, ne garder que les tirages de motif `minage`.

**B3. L'affirmation sur `guide.py` est fausse** (l. 355 : « il ne désignait que la meilleure station »)
- **Preuve :** `src/fourx/clients/guide.py:189-217` affiche aussi l'attente du premier tick, l'absence de vaisseau, les alertes (« Entrée : acquitter »), les ordres envoyés, le trajet et le minage. `textual_app.py:321-324` s'en sert pour présélectionner la ligne de `d`. `frames.py:25,131-143,558-563` en dépend, et l'aide le cite (`texts.py:185`).
- **Correction :** garder ces états dans « En cours » et dire dans quel fichier. Fixer la présélection de `d` (par exemple le système du vaisseau) et le nouveau texte d'aide.

**B4. « Toutes les unités passent par `units.py` » casse des étapes protégées** (l. 354-356)
- **Preuve :** dans `tests/scenarios/steps/steps_ecrans.py` :
  - l. 55-56, 131-134 et 153-157 exigent le texte exact « (n saut(s)) » ;
  - l. 229 et 242 exigent « arrivée : system_k » et « fin de minage : ore_x q/capacité » ;
  - l. 336-352 appellent `texts.duration_text` et `texts.help_pages`.
- **Correction :** rendre ces étapes valables avant et après au point 3, ou exclure nommément ces textes et garder `texts.duration_text`.

**B5. Les interfaces ne sont pas fixées, alors que les étapes sont écrites avant le code** (l. 234-245, 281, 302, 317, 354, 365, 375-386)
- **Manquent :**
  - les signatures de `schema/market.py`, `clients/units.py`, `market.py`, `price_history.py` et `analysis.py` ;
  - les champs exacts de `Purchase`, `StationConsumed`, `Sale` et de l'observation.
- **Contraintes du code :**
  - `core/observe.py:54-65` copie les champs par nom depuis l'entité d'état. Un `base_prices` dans `StationView`, absent de `Station`, donne un `KeyError`.
  - `public_tunables` reste le dernier champ d'`Observation` (`schema/observation.py:78`).
- **Correction :** ajouter une section « Interfaces », comme le point 13 du Technical Plan de M1 et de M2.

## Major : tests et circuit des PR

**M1. Tests cassés et absents de la liste du point 5** (l. 338-346)
- **Preuve :** `tests/proprietes/test_proprietes.py:36-42` et `tests/core/test_entiers_64_bits.py:62` emploient `Sell(ore_id=…)`. `test_proprietes.py:211` liste les commandes sans `Buy`, et la ligne 88 compare `sum(cargo)` à la capacité.
- **Correction :** les ajouter à la liste.

**M2. `test_recalcul.py` est cité à tort** (l. 291, 395)
- **Preuve :** il n'emploie aucun ancien nom. Il passe par `tests/observabilite/aide_page.py:16,22-30`, qui importe `Fabrique` de `tests/tools/test_metrics.py:31-62`, un fichier non protégé modifié au point 5. `test_recalcul.py:56-69` exige aussi l'ensemble exact des métriques.
- **Correction :** le retirer des points 4 et 9. Garder la signature de `Fabrique.vente` et n'ajouter aucune clé à `page_values`.

**M3. Il y aura onze types d'événement, pas neuf** (l. 243, 283)
- **Preuve :** `tests/scenarios/observabilite.feature:15` et `steps_observabilite.py:64-74,590-592` disent « les neuf types ». Ce `.feature` n'est pas au point 3.
- **Correction :** l'y ajouter, avec une phrase sans nombre.

**M4. Les prix fixes ne couvrent que les scénarios du noyau** (l. 283)
- **Preuve :** `partie.feature:22,53,77` vérifie paiement = quantité × prix (`steps_partie.py:661-679`) sur les vrais réglages (`reglages_de`, l. 217-229).
- **Correction :** mettre aussi des prix fixes dans ces réglages de test. Supprimer les aides qui ne servaient qu'au scénario retiré (`conseil_du_plan`, `cycle_convient`).

**M5. L'ordre des PR du point 9 contredit `CLAUDE.md`** (l. 393-396)
- **Preuve :** la dernière PR est la protégée et supprime `tests/scenarios/steps/compat_j1.py`. `CLAUDE.md:37` interdit les scénarios dans une PR protégée.
- **Correction :** PR protégée d'abord, puis PR de scénarios qui supprime `compat_j1.py`.

**M6. Le typage des adaptations n'est pas traité** (l. 282, 290)
- **Preuve :** `mypy.ini:3-6` impose le mode strict sur `tests`. Un accès direct à un ancien ou à un nouveau nom échoue avant ou après le changement, et un `type: ignore` devient inutile, donc refusé.
- **Correction :** imposer `importer(...)` (`steps_partie.py`) et des valeurs `Any`, aussi dans `bornes.py`.

## Major : règles et données

**M7. `Mine.ore_id` devient-il `item_id` ?** (l. 237)
- **Preuve :** le tableau dit « ordres, événements » sans exception. `Mine`, `MiningStarted`, `Deposit` et `mining_ore_id` portent `ore_id` (`schema/orders.py:47,52`, `schema/events.py:50,61`, `core/state.py:31,56`). Si `Mine` change, `textual_app.py:433,439` casse, et ce fichier n'est pas au point 5.
- **Correction :** écrire que seuls `Sell`, `Buy`, `Sale`, `Purchase` et `StationConsumed` portent `item_id`.

**M8. Résultat d'un achat refusé à l'exécution** (l. 323)
- **Preuve :** `_appliquer` (`step.py:270-279`) ajoute tout de suite un résultat accepté, et un ordre n'a droit qu'à un seul résultat (`test_proprietes.py:200`, `steps_noyau.py:564-571`).
- **Correction :** différer le résultat de `Buy` à la phase de commerce. Fixer l'événement `OrderRefused`, son code, et l'ordre des contrôles.

**M9. Tirage des échanges non fixé** (l. 324)
- **Correction :** donner le motif et le départage, sur le modèle du minage (`step.py:361-365`) : `(keyed_draw(seed, tick, v.id, MOTIF), v.id)`.

**M10. La soute en volume n'a pas de fonction partagée** (l. 325)
- **Preuve :** `sum(cargo)` sert de volume dans `step.py:175,360,381`, `scripted_miner.py:80`, `model.py:162,244`, `frames.py:160,198-199` et `guide.py:118,218`. Avec un volume supérieur à 1 et un reste plus petit que ce volume, le minage ne s'arrête jamais.
- **Correction :** une fonction dans `schema`, et un arrêt quand une unité de plus ne tient pas.

**M11. `price_high_bp` = 15000 serait refusé au décodage** (l. 238)
- **Preuve :** `PointsDeBase` est borné à 10 000 (`core/tunables.py:14`).
- **Correction :** un autre type. Permettre aussi `consumption_bp` = 0, employé par les scénarios du noyau.

**M12. L'invariant des biens oublie le stock initial des stations** (l. 331)
- **Preuve :** `tools/invariants.py:43-47` ne compte que la soute initiale. S3 et S4 partent d'un stock en place, et l'invariant est vérifié à chaque tick (`steps_noyau.py:270-289`).
- **Correction :** ajouter ce stock à la quantité de départ.

**M13. Politique v3 sous-spécifiée** (l. 330)
- **Manquent :** la durée d'un cycle, les égalités, la soute partielle, les gisements vus vides, le moment de vendre.
- **Correction :** reprendre `guide.best_sale`, `_meilleur_gain` et `_candidats` (`guide.py:37-64,113-141`). `policies` ne peut pas importer `clients` et `guide.py` disparaît au point 6 : les déplacer dans `policies` au point 5.

**M14. Arrondi du prix le plus haut** (l. 290, 332)
- **Preuve :** 15 × 15000 ÷ 10000 = 22,5. `bornes.py` (point 4) et `ranges.py` (point 5) doivent donner la même valeur (`tests/observabilite/test_bornes_m1.py:11-18`). `test_bornes.py:84-98` fige `p_max` = 15.
- **Correction :** écrire la division par 10000 et le sens de l'arrondi.

**M15. L'indice de prix dépend de tous les objets** (l. 332)
- **Preuve :** `metrics.py:92` prend tous les rangs de `station_ore_prices[0]`, et `ranges.py:78-87` fait de même. Avec `items`, un objet jamais vendu rend l'indice non mesurable pour toujours.
- **Correction :** se limiter aux minerais (`NOMBRE_DE_MINERAIS`, `tunables.py:17`).

**M16. L'objectif 9 n'a pas de contrôle des prix** (objectif l. 43-44 ; l. 290)
- **Preuve :** `tests/economie/bornes.py:82-112` ne vérifie que l'émission, la destruction et la croissance.
- **Correction :** ajouter au point 4 une fourchette de prix, avec ses valeurs.

## Major : client

**M17. Un troisième objet fait planter le client** (objectif 4 ; l. 336)
- **Preuve :** `PALETTE` n'a que `ore_a` et `ore_b` (`palette.py:20-21`), d'où un `KeyError` dans `frames.py:203,235`. Voir aussi `range(2)` (`frames.py:228,239`) et `map_view.py:384`. `texts.py:35-36` fabrique le nom depuis le rang, pas depuis `Item.key`.
- **Correction :** fixer la couleur et le libellé des objets suivants.

**M18. Nouveaux refus et `Buy` non traités** (l. 245, 336)
- **Preuve :** `refusal_text` lève `ValueError` sur un code non prévu (`texts.py:154`), et `model.py:210` l'appelle à chaque mise à jour. `decrire` (`model.py:56-64`) prend toute autre commande pour une création de personnage.
- **Correction :** donner les trois textes français et le texte de `Buy`.

**M19. `sell_all` doit rester au point 7** (l. 367-368)
- **Preuve :** `ecrans.feature:50-66` et `steps_ecrans.py:98-102` l'appellent. La file est typée `list[Sell]` (`model.py:78`), alors que l'écran doit aussi acheter.
- **Correction :** l'écrire, et élargir le type de la file.

**M20. La saisie de la recherche entre en conflit avec les touches** (l. 365-367)
- **Preuve :** `textual_app.py:252-309` traite chaque lettre comme une commande (`h`, `q`, `d`, `m`, `v`, `z`, `x`, `c`, et `a`, `r`, `p` en développement). Taper « ore_a » peut changer la vitesse du jeu.
- **Correction :** définir un mode de saisie ouvert par `/` et fermé par Entrée ou Échap, où les lettres ne commandent rien.

**M21. Des choix d'affichage restent à l'implémenteur** (l. 354, 357, 365, 385-386)
- **Manquent :**
  - le caractère de chaque icône et de chaque symbole simple ;
  - les seuils de « elle en a trop » et « elle en manque » ;
  - la longueur de la moyenne mobile ;
  - la liste des outils de `o` et leur ordre ;
  - l'affichage de l'écart entre stations (objectif 12), absent du point 8.
- **Correction :** un tableau de valeurs.

**M22. Entrées du glossaire qui deviennent fausses** (l. 265)
- **Preuve :** `docs/glossaire.md:19,70,89,121,127,140,143` : politique v2, réglages publics, version des événements, `ORE_SALE`, écart, neuf segments.
- **Correction :** les citer au point 2.

## Nit

- **N1** (l. 358, 367) : `README.md:24,27,62` deviennent faux (prix fixe, « Prochaine étape », touche `v`). Le plan ne prévoit que la police et l'option.
- **N2** (l. 326) : « en fin de tick » ne rappelle pas le rythme de 500 ticks. Dire aussi si une consommation nulle produit un événement.
- **N3** (l. 302) : la taxe emploie `mul_div_ceil` (`core/arith.py:26`), que `schema` ne peut pas importer. Dire où vit le calcul partagé avec l'écran.
- **N4** (l. 343) : le plan ne dit pas ce qu'il faut corriger dans la docstring de `plans_vides` (`test_observe.py:32-35`).
- **N5** (l. 366, 386) : `setup.cfg:26-29` exclut `textual_app.py` et `frames.py` de la mutation. Décider au point 4 pour `market_view.py` et `analysis.py`, car ce fichier est protégé.
- **N6** (l. 375) : un achat ou une consommation au même tick fausse la quantité livrée « déduite de la hausse du stock ». `StationConsumed`, public, corrige la consommation.
- **N7** (l. 332) : dire si les clés `issued_ore_sale` et `destroyed_sale_tax` restent (`figures.py:97,153`, `homepage.py:121-122`). Vérifier aussi que `idle_share` et `inequality`, à (0, 100) dans `ranges.py:113-114`, tiennent avec la v3 : `observabilite.feature:65-71` exige « vert ».
- **N8** : les docstrings « neuf segments » de `server/events_writer.py:45` et `tools/segments.py:4,7,77,96` deviennent fausses.

## Fichiers touchés que le plan ne nomme pas

| Fichier | Constat |
| :-- | :-- |
| `.github/canaris/metrique-sans-version.json`, `vente-sans-taxe-ecrite.json` | B1 |
| `tests/proprietes/test_proprietes.py`, `tests/core/test_entiers_64_bits.py` | M1 |
| `tests/scenarios/observabilite.feature` | M3 |
| `src/fourx/clients/textual_app.py` au point 5, si `Mine` change | M7 |
| `src/fourx/clients/palette.py` au point 5 | M17 |
| `src/fourx/server/events_writer.py`, `src/fourx/tools/segments.py` (docstrings) | N8 |
| `setup.cfg`, si les nouveaux écrans sont exclus de la mutation | N5 |

## Code à réutiliser

- **Courbes Braille :** `clients/map_view.py:157-247` (`BITS_BRAILLE`, `_points`, `_Grille`, `Cell`) pour `chart.py`.
- **Tri par distance :** `policies/geometry.distances`.
- **Durées :** `texts.duration_text` et `NOMINAL_TICK_PERIOD_S` pour `units.py`.
- **Fenêtre par-dessus l'écran :** `CadreAide` et les couches de `textual_app.py`.
- **Consommation :** `mul_div_ceil` de `core/arith.py`.
- **Choix des PNJ :** les fonctions de `guide.py` citées en M13.

## Affirmations vérifiées exactes

- Les fichiers marqués Modify ou Delete que j'ai contrôlés existent.
- Des tests protégés emploient bien `ore_prices`, `Sell.ore_id` et `ORE_SALE`.
- L'ADR 0003 permet d'allonger la liste des réglages publics par un niveau 2. L'ADR 0007 limite bien le Braille aux liens de la carte.
- La formule C(q) est cohérente, et donne des prix fixes si H = L = 10000.
- `RULES_REVISION` passe de 1 à 2, avec le seul dossier `rules-2` (`garde.py:108-126`).
- Supprimer `guide.py` ne casse pas l'import des étapes : `steps_ecrans.py:277` l'importe à l'exécution, dans l'étape du scénario retiré.

## Non vérifié

- Les « 200 000 tirages » (l. 310) et les mesures de la simulation.
- `.github/workflows/garde.yml`, que je n'ai pas lu.
