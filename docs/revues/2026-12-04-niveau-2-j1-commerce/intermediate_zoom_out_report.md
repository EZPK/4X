# Revue Zoom Out, 2e passage : les corrections proposées pour J1

**Verdict : le document n'est pas encore prêt, mais il a surtout besoin de coupes, pas d'ajouts.** 0 Blocker, 7 Major, 3 Nit. Je ramène en Major le Blocker B1 de la revue de conception : une reformulation suffit.

- **Décision à prendre par le propriétaire :** l'achat fait-il partie de J1 ? Environ un tiers des corrections importantes en dépendent.
- **Oubli principal des trois rapports :** le renommage « minerai » vers « objet » cause une grande part du coût du plan, et J1 n'en a pas besoin.

J'ai lu la cible, la norme, le glossaire et les trois rapports en entier, ainsi que les ADR 0005, 0011 et 0012, les deux maquettes et le code concerné. Je n'ai rien exécuté.

## Problèmes que les trois rapports ont manqués

### 1. Major : le renommage coûte cher et ne sert pas le critère de sortie
**Portée :** l. 23, 33-34, 106, 230, 234-245, actions 3, 4, 5 et 9.

- **Coût :** l'action 5 touche 29 fichiers de `src` en une seule pull request. Huit fichiers de tests protégés sont modifiés deux fois, avec une couche `compat_j1.py` à écrire puis à retirer. Le document appelle cela sa « difficulté principale ». Le premier rapport propose seulement d'alléger cette couche.
- **Pourquoi c'est évitable :** les prix variables n'exigent pas de renommer `ore_id`, `ore_prices` ou `ORE_SALE`.
- **Plus simple :**
  - `Station.ore_prices` garde son nom et porte le prix du moment. Le prix de base est déjà dans `tunables.station_ore_prices`.
  - Les PNJ, la carte et les cadres lisent déjà `ore_prices`.
  - Les stocks partent de 0, donc le prix initial est le plus haut. Le calcul de `p_max` dans `tests/economie/bornes.py` resterait valable tel quel.
  - Les nouveaux réglages ont des valeurs neutres par défaut (prix fixe, aucune consommation), et `Station.stocks` vaut 0 par défaut. Les scénarios du noyau n'ont alors pas à changer.
- **Limite :** ce coût est reporté à J2, pas supprimé. Mais J2 apportera le premier objet qui n'est pas un minerai.

### 2. Major : des scénarios protégés deviendraient rouges sans que le plan le prévoie
**Portée :** l. 139, 243, 283, 316.

- **Nouveaux événements :** `Purchase` et `StationConsumed` portent le nombre de types de 9 à 11. Or `tests/scenarios/observabilite.feature` (l. 15) exige « les neuf types », et `steps_observabilite.py` en fixe la liste. Le plan ne modifie pas ce `.feature`.
- **Prix variables :** trois scénarios de `partie.feature` (l. 22, 53, 77) vérifient que le paiement vaut quantité × prix, sur les prix de `tunables.toml`. Le plan ne garde des prix fixes que pour les scénarios du noyau.
- **Correction :** fixer aussi les prix dans `reglages_de` (`steps_partie.py`). Si les deux événements restent, mettre à jour la liste des types et le texte du scénario.

## Corrections qui se contredisent

### 3. Major : l'achat
**Portée :** objectifs 2 à 4, CUJ B et C, l. 136-141.

- **Contradiction :** le premier rapport le reporte à J2. La revue de conception le renforce : nouveaux réglages, acheteur scripté, mesures de rentabilité. Il ne faut pas appliquer les deux.
- **Recommandation : le reporter à J2,** avec le volume, la liste des objets et l'objectif 4. Sans achat, un nouvel objet ne peut pas entrer en soute, donc l'objectif 4 n'a plus de preuve en jeu. Il reste exactement la ligne J1 du niveau 1 (§11).
- **Ce qui disparaît alors :** M1, M2, l'acheteur de B1, la révision de la vitesse de circulation, les deux nouveaux événements, et l'ADR 0011 comme préalable.
- **Réserve :** la maquette validée montre un onglet « acheter ». Les rapports ne le disent pas. C'est donc au propriétaire de trancher.

### 4. Major : la fenêtre d'analyse
**Portée :** objectif 12, action 8.

- **Contradiction :** deux rapports demandent de décrire les outils, ou d'en faire une maquette. Le premier demande de les retirer.
- **Recommandation :** les retirer. La maquette ne montre que les courbes, les volumes et trois chiffres de synthèse. Livrer « 1 jour » et « 1 semaine », griser le reste sans stockage, et supprimer la touche `o`.

### 5. Major : le stock public
**Portée :** l. 70, 147 ; correction M5.

- **Contradiction :** arrondir ou retarder le stock casse le montant annoncé du CUJ A et la quantité affichée de l'objectif 5. Cela contredit aussi M9, qui demande un prix plus précis.
- **Inefficacité :** l'ADR 0005 garde les prix publics. Avec une formule connue, le prix révèle à peu près le stock.
- **Recommandation :** écrire au point 5 que le stock est public, et que cela révèle les livraisons. Aucun mécanisme à ajouter.

## Corrections trop lourdes pour l'objectif

### 6. Major : B1 (objectif 9)
**Portée :** l. 43-44, 168.

- **En trop :** un tableau de fourchettes, une nouvelle métrique et un acheteur scripté. Les scénarios du noyau vérifient déjà les invariants à chaque tick (`verifier_invariants`) ; ceux du marché peuvent faire de même.
- **Suffisant :** renvoyer à `tests/economie/bornes.py` (contrôle obligatoire) et à `tools/ranges.py` (statut de la page). Noter la part du temps au prix plancher ou plafond dans la mesure déjà prévue l. 350.
- **À surveiller :** le plafond d'inégalité est fixé à 100 ‰ dans `ranges.py`. Des prix variables pourraient le dépasser, et un scénario protégé exige un statut vert.

### 7. Major : M1 (objectif 3), seulement si l'achat reste
**Portée :** l. 31, 68.

- Le gain trouvé est de 37, alors que la l. 68 accepte déjà un gain bien plus grand en attendant.
- **Suffisant :** écrire « sans consommation de la station entre l'achat et la revente ». Pas de nouveaux réglages ni de contrôle au chargement.

### 8. Nit : M7 et M8, des champs inutiles
- **Catégorie d'objet :** inutile, car `NOMBRE_DE_MINERAIS` existe dans `core/tunables.py` et suffit à limiter le panier de l'indice.
- **Minerai dans `MiningEnded` :** inutile. `ClientModel._minerai_mine` le retrouve déjà par `MiningStarted` ou l'état précédent, et le vérificateur reçoit les deux.

### 9. Nit : autres mécanismes à ne pas ajouter
- **`full_stock` selon la taille du monde (M3) :** écrire seulement « à revoir avant M4 ».
- **PNJ qui jouent avant le joueur (M4) :** l'historique est construit par le client, donc ces courbes manqueraient. Fixer plutôt une durée d'essai en `--dev`.
- **Aussi :** consommation décalée par station, prix limite dans les ordres, événement de livraison anonyme.

### 10. Nit : `--symboles-simples`
Un rapport la reporte, un autre veut une parade à l'absence de Nerd Font. La reporter à M5 et indiquer la police dans le README. Il faut alors modifier l'ADR 0012 avant de l'accepter.

## Le plus petit ensemble de changements

**Dans tous les cas :**
1. Garder les noms actuels, ce qui supprime `compat_j1.py` et l'action 9.
2. Fixer les prix dans les scénarios de `partie.feature`.
3. Reformuler l'objectif 9 (point 6).
4. Retirer la ★ et le système présélectionné par `d`, sinon le critère de sortie échoue.
5. Garder de `guide.py` les règles 0 à 4 pour « En cours », et déplacer le calcul du gain dans `policies`. Les PNJ choisissent au prix affiché, sans la formule exacte.
6. Définir une fois le « prix affiché » : le point de la droite de la l. 113, avant taxe, arrondi à l'unité. Les courbes le recalculent plus finement depuis le stock.
7. Donner la raison du prix par rapport à l'habitude : « plus haut que d'habitude ici ». Cela règle à la fois les seuils manquants et M10.
8. Réduire la fenêtre d'analyse (point 4), avec le tracé Braille existant de `map_view.py`.
9. Écrire une courte ADR pour le calcul du prix dans `schema`, car le niveau 1 (§1) n'y prévoit aucune règle.
10. Ajouter une courte section « Risks & Mitigations » qui regroupe les textes existants, avec la révision des réglages avant M4 et la durée d'essai.

**Si l'achat est reporté :** retirer les objectifs 2 à 4, les CUJ B et C, `Buy`, le volume et les deux événements. Laisser l'ADR 0011 à J2.

**Si l'achat reste :**
- corriger l'objectif 3 (point 7) et le Given du CUJ B (écart de prix suffisant) ;
- exiger la conservation objet par objet, stock initial compris ;
- adapter la vitesse de circulation et les « neuf types ».

Les remarques de style restent valables sur les passages conservés. Elles sont à traiter après ces coupes.

Document revu : `/home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md`
