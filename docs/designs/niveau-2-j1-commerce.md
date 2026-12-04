# J1 : le marché des stations (document de niveau 2)

*   **Auteur :** Thomas
*   **Statut :** Approved
*   **Date :** 2026-12-04 ; corrigé après la revue EGM et approuvé le même jour ([rapport](../revues/2026-12-04-niveau-2-j1-commerce/consolidated_review_report.md))
*   **Niveau 1 :** [architecture-niveau-1.md](./architecture-niveau-1.md) (§1, §2, §4, §11 ligne J1). Il fait foi en cas d'écart.
*   **Jalons précédents :** [M1](./niveau-2-m1-noyau.md) (le noyau et l'écran) et [M2](./niveau-2-m2-observabilite.md) (les métriques).
*   **ADR liées, acceptées le 2026-12-04 :** [0011](../adr/0011-conservation-des-biens.md), la conservation des biens ; [0012](../adr/0012-courbes-en-braille-et-icones.md), les courbes et les icônes ; [0013](../adr/0013-calcul-du-prix-dans-schema.md), la place du calcul du prix.

--------------------------------------------------------------------------------

## Overview

J1 donne un enjeu à la vente. Les prix des stations suivent l'offre et la demande. Le joueur peut acheter et vendre, chercher un objet sur le marché, comparer les stations, et choisir ce qu'il garde en soute.

J1 pose aussi la base du reste de l'économie : une seule liste décrit tous les objets échangeables. Les jalons suivants y ajouteront ce que les joueurs fabriquent.

**Vocabulaire :**
- Un *objet* est tout ce qui se transporte et s'échange. Les seuls objets de J1 sont les deux minerais actuels. La *conservation des biens* porte sur ces objets.
- La *liste des objets* est l'endroit unique où ils sont décrits.
- La *fenêtre d'analyse* est un écran ouvert par-dessus le marché. Elle n'a pas de rapport avec la fenêtre de 10 000 ticks des métriques.

**Place de J1 dans la feuille de route.** Le propriétaire a accepté le 2026-12-04 une suite en trois jalons : J2 (fabrication, échanges entre joueurs et PNJ), J3 (pirates) et J4 (entreprises et bourse). Ils reprennent une partie de ce que le niveau 1 prévoit à M6. Une ADR l'inscrira dans le niveau 1 avant J2.

## The Problem

**Choisir quoi vendre, et où, n'a pas d'enjeu.** Les prix d'une station ne changent jamais. Une fois ces prix lus, la réponse est la même toute la partie. Dans la partie générée du 2026-12-04 (graine 1, 100 000 ticks), les 159 ventes des PNJ portent toutes sur le même minerai.

**Le joueur n'a pas les informations pour décider.** Le propriétaire a trouvé « très difficile de savoir où aller vendre » (2026-11-22). La soute n'est qu'une barre de remplissage, et la touche `v` vend tout. Le cadre « Prochaine étape » désigne la station où vendre, alors que le propriétaire veut que le joueur la trouve seul (2026-11-25).

**Le code ne connaît que des minerais.** Un carburant ou une pièce de vaisseau n'y a pas sa place, alors que la mécanique principale du jeu sera de fabriquer des objets et de se les échanger.

## Goals

1. **Les prix suivent l'offre et la demande.** Dans une station, le prix d'un objet baisse quand on en livre plus qu'elle n'en consomme. Il monte dans le cas contraire.
   *Vérification :* scénario S1, et test de propriétés.
2. **Le joueur achète et vend.** Une station ne revend que ce qu'on lui a livré : elle ne crée aucun objet.
   *Vérification :* la conservation des biens, vérifiée à chaque tick, objet par objet.
3. **Aucun gain immédiat sans transport.** Acheter, puis revendre au tick suivant dans la même station, ne rapporte jamais d'argent si personne d'autre n'y échange.
   *Vérification :* test de propriétés, y compris quand la station consomme entre les deux.
4. **Un nouvel objet s'ajoute sans toucher au code.** Une entrée dans la liste des objets suffit pour le transporter, l'acheter, le vendre, le chercher et l'afficher. Son effet particulier (faire avancer un vaisseau, par exemple) n'est pas compris.
   *Vérification :* scénario S4. Le test ajoute un objet aux seuls réglages, et construit un état où une station en a en stock.
5. **Le joueur peut chercher un objet et comparer les stations :** prix, quantité disponible et durée du trajet.
   *Vérification :* scénario S5, et validation du propriétaire sur la maquette (faite), puis sur l'écran réel.
6. **Le joueur voit pourquoi un prix est haut ou bas.**
   *Vérification :* validation du propriétaire, comme à l'objectif 5.
7. **Le joueur voit le contenu de sa soute, et choisit ce qu'il vend et ce qu'il garde.**
   *Vérification :* scénario S6, et validation du propriétaire, comme à l'objectif 5.
8. **L'ordre de passage ne dépend pas du numéro du vaisseau.** Quand plusieurs vaisseaux échangent au même tick, leur ordre est tiré au sort avec le générateur à clé.
   *Vérification :* test de propriétés.
9. **L'économie reste stable quand les PNJ jouent seuls.** Les métriques restent dans leurs fourchettes, et aucun prix ne reste au plus bas plus de 25 % du temps.
   *Vérification :* contrôle obligatoire, sur la partie de référence (Technical Plan, point 8).
10. **Critère de sortie (niveau 1, §11).** Le propriétaire joue une partie et dit savoir où vendre, et pourquoi. Aucun élément de l'écran ne désigne la station à sa place.
    *Vérification :* validation explicite du propriétaire, après au moins 20 000 ticks joués en mode développement.
11. **Chaque grandeur a son icône, la même dans tout le jeu :** argent, distance, durée, volume et poids. L'icône précède le nombre.
    *Vérification :* une seule fonction écrit ces icônes ; un test les refuse ailleurs dans le client.
12. **Le joueur analyse les prix dans une fenêtre ouverte par-dessus le marché :** courbes, bougies, moyenne mobile, livraisons et écart entre stations.
    *Vérification :* scénario S7. Le propriétaire a validé la fenêtre et ses courbes sur maquette ; il validera les autres outils sur l'écran réel.

## Non-Goals

*   **La fabrication, et les échanges entre joueurs et PNJ** (J2).
*   **Les pirates et les zones dangereuses** (J3). Dans J1, l'éloignement d'une station ne joue sur ses prix que parce qu'on la livre moins.
*   **Les entreprises et la bourse** (J4), avec les indicateurs de bourse (RSI, bandes de Bollinger).
*   **De nouveaux objets dans le monde.** Seul le minage produit des objets aujourd'hui. Un carburant pourra être décrit dans la liste, mais personne ne pourra en fabriquer avant J2.
*   **Des prix connus avec retard, ou dont la consultation est payante.**
*   **L'entraînement des joueurs IA** (M4).
*   **Un effet du poids.** Le poids a son icône, mais aucun objet n'a encore de poids.
*   **L'historique des prix sur un mois et un an.** Il faut pour cela le monde en ligne (M5). Ces deux périodes sont affichées, grisées.

## Open Questions

Aucune. Les points à surveiller sont dans « Risks & Mitigations ».

## Critical User Journeys (CUJs)

### CUJ A : choisir où vendre

*   **Given :** le joueur est dans une station, avec deux minerais en soute. La station a beaucoup du premier et manque du second.
*   **When :** il ouvre le marché, compare les stations, vend le second minerai et garde le premier.
*   **Then :** il reçoit le montant annoncé, si personne d'autre n'a échangé cet objet dans la station au même tick et si elle n'en a pas consommé. Le prix du minerai vendu baisse, et l'écran en donne la raison.

### CUJ B : acheter ici, revendre ailleurs

*   **Given :** un objet est en stock dans une station, et nettement plus cher dans une autre.
*   **When :** le joueur l'achète, le transporte et le revend.
*   **Then :** il gagne l'écart, moins la taxe de vente (10 %) et la baisse de prix due à sa propre vente. S'il revend aussitôt sur place, il perd la taxe.

### CUJ C : ajouter un objet

*   **Given :** la liste des objets contient les deux minerais.
*   **When :** on y ajoute une entrée, sans toucher au code.
*   **Then :** l'objet apparaît dans la recherche. Dès qu'une station en a, on peut l'acheter, le transporter et le revendre.

## Technical Plan (Architecture)

```text
réglages (liste des objets) ──► step ──► stock des stations ──► observation
                                 ▲                                   │
                                 │                        ┌──────────┴──────────┐
                                 │                        ▼                     ▼
                                 ├──── vendre ────── PNJ (policies)      écran du joueur
                                 │                                  (marché, fenêtre d'analyse)
                                 └──── acheter, vendre ─────────────────────────┘
```

### 1. La liste des objets

- `tunables.toml` décrit chaque objet : une clé (`ore_a`), un volume et un prix de base par station. Cette liste remplace `station_ore_prices`.
- Le numéro d'un objet est son rang dans la liste. Les minerais sont les premiers, et leur numéro sert aussi à miner.
- La soute a une capacité en volume. Les deux minerais ont un volume de 1 : rien ne change pour eux.
- Ajouter un objet change `rules_version`, comme tout réglage.

### 2. Le prix

Dans chaque station, le prix d'un objet dépend du stock **de cet objet**, en ligne droite : **150 % du prix de base** quand elle n'en a pas, **50 %** à partir du stock plein. Au-delà, la station achète toujours, au prix le plus bas.

Une vente est payée unité par unité, à mesure que le stock monte. Découper une vente en petits lots ne rapporte donc rien de plus. Un achat suit la même courbe dans l'autre sens.

Tous les 200 ticks (10 minutes), chaque station consomme une part de chacun de ses stocks. Les prix remontent alors peu à peu.

| Réglage | Valeur | Effet |
| :-- | --: | :-- |
| stock plein | 16 000 | une soute pleine (2 000) fait baisser le prix de 12,5 % du prix de base |
| part consommée tous les 200 ticks | 2,73 % | le stock diminue de moitié en 5 200 ticks (4 h 20) au plus |
| prix de base | inchangés | chaque station garde ses préférences |
| stock au départ | 0 | une station ne revend que ce qu'on lui a livré |

**Mesures** (simulation simplifiée, sur les mondes du vrai code ; scripts non conservés dans le dépôt) :
- Pendant un trajet vers une station, le prix y varie de 2 % en médiane, et de plus de 14 % une fois sur dix.
- Pour chaque minerai, la station qui paie le mieux change 24 fois en 100 000 ticks.
- **L'achat-revente reste loin derrière le minage.** Sur 60 mondes, un joueur qui ne fait que cela gagne 4 % de ce que rapporte le minage en médiane, et 33 % au plus. Aucun réglage en plus n'est nécessaire.
- Aucun achat suivi d'une revente au tick suivant ne rapporte d'argent. C'était possible avec 6,7 % tous les 500 ticks.

### 3. Les règles (`core`)

- **État :** chaque station garde son stock par objet.
- **Ordres :** `Sell` désigne un objet au lieu d'un minerai. `Buy` est nouveau.
- **Un achat se fait en entier ou pas du tout.** Il est refusé si le stock, l'argent ou la place manque. Son résultat est connu au même tick.
- **Plusieurs achats ou ventes au même tick** passent l'un après l'autre, dans un ordre tiré au sort.
- **Argent :** une vente crée de l'argent, comme aujourd'hui. Un achat en détruit, car la station n'a pas de portefeuille.
- **Événements nouveaux :** l'achat (privé) et la consommation d'une station (public).

### 4. La conservation des biens

Le niveau 1 (§4) compte le minerai « stocké + transporté + vendu ». L'[ADR 0011](../adr/0011-conservation-des-biens.md) le remplace par : **pour chaque objet, stock de départ + extrait = en soute + en stock dans les stations + consommé**. Le niveau 1 est modifié en conséquence.

### 5. Le calcul du prix et ce que chacun voit

Les règles, les PNJ et l'écran ont besoin du même calcul : les premières pour payer, les autres pour estimer. Il vit dans `schema`, le seul paquet que tous importent ([ADR 0013](../adr/0013-calcul-du-prix-dans-schema.md)).

L'observation montre à chaque joueur les stocks de toutes les stations et les réglages du prix. Les prix sont donc connus partout, à chaque tick.

**Conséquence assumée :** une hausse de stock révèle qu'un vaisseau vient de livrer, et combien. L'ADR 0005 cache pourtant les vaisseaux lointains. Cacher le stock ne servirait à rien : le prix est public, et il révèle le stock.

### 6. Les PNJ

La politique `scripted_miner` passe en version 3. Elle choisit le gisement et la station qui rapportent le plus par tick, d'après le montant qu'elle toucherait maintenant. Elle vend, mais n'achète pas. La règle complète est dans le plan détaillé.

### 7. L'écran

Maquettes validées par le propriétaire le 2026-12-04 : [le marché](./maquettes/marche-j1.png) et [la fenêtre d'analyse](./maquettes/analyse-j1.png). Leurs chiffres sont des exemples, calculés avec d'anciens réglages.

- **Deux onglets :** `1` pour la carte, `2` pour le marché. La fenêtre d'analyse s'ouvre depuis le marché avec `g`.
- **Le cadre « En cours » remplace « Prochaine étape »** (objectif 18 de M1). Il dit où en est le joueur, pas quoi faire.
- **Rien ne désigne la meilleure station.** Les stations sont rangées par distance. La carte perd l'étoile du meilleur prix, et la liste des destinations ne présélectionne plus de station.
- **La raison du prix** compare le prix à l'habitude de la station : « plus haut que d'habitude ici », « plus bas que d'habitude ici », ou « prix habituel ».
- **Les durées s'affichent en heures et minutes, et non en ticks.**
- **L'historique des prix** est construit par le client, à partir de chaque observation. Il couvre au plus une semaine de jeu.

Les icônes et les courbes dépendent de l'[ADR 0012](../adr/0012-courbes-en-braille-et-icones.md).

### 8. Les versions et les fourchettes

Les règles, l'instantané, le journal des ordres, les événements, le protocole et la politique des PNJ montent d'une version. Les empreintes de référence sont régénérées. Les parties jouées avant J1 restent sur la page d'accueil, marquées « version différente ».

| Grandeur | Fourchette sur une fenêtre de 10 000 ticks | Contrôle |
| :-- | :-- | :-- |
| émission, croissance de la masse monétaire | la borne de M1, calculée avec 150 % du plus haut prix de base, arrondi au-dessus | obligatoire |
| destruction | égale aux taxes et aux achats de la fenêtre | obligatoire |
| part du temps où le stock d'un objet est plein | au plus 25 %, sur toute la partie de référence | obligatoire |
| indice de prix | la fourchette de M2, sur les seuls minerais, élargie de 50 % à 150 % | page d'accueil |
| vitesse de circulation, argent inactif, inégalité | les fourchettes de M2 | page d'accueil |

## Risks & Mitigations

| Risque | Effet | Mesure |
| :-- | :-- | :-- |
| Les réglages viennent d'une simulation simplifiée | Les prix pourraient bouger trop, ou pas assez | Mesure sur le vrai code avant de fusionner les tests protégés (plan détaillé, point 4) |
| Plus de joueurs que prévu | Avec cinq joueurs de plus, la simulation donne des prix plus instables. Au-delà d'une dizaine de mineurs pour deux stations, tous les stocks restent pleins | Réglages revus avant l'entraînement (M4), qui fige les règles |
| La partie d'essai est trop courte | La meilleure station ne change que tous les 4 200 ticks environ : le propriétaire ne verrait presque rien bouger | Au moins 20 000 ticks, en mode développement |
| Acheter rapporte rarement | Le joueur pourrait trouver l'achat inutile avant la fabrication (J2) | Avis du propriétaire pendant la partie d'essai |
| Acheter quand une station est pleine, attendre, puis y revendre | Un gain sans transport, au pire un quart environ de ce que rapporte le minage | Accepté par le propriétaire, à surveiller pendant la partie d'essai |
| Les PNJ n'achètent jamais | La partie générée n'exerce pas l'achat | Scénarios et tests de propriétés |
| Le terminal n'a pas de police Nerd Font | Les icônes s'affichent mal | Option `--symboles-simples`, indiquée dans le README |

## Alternatives Considered

### Alternative A : tout le marché dans J1, offres des joueurs et des PNJ comprises

*   **Avantage :** un seul marché, qui n'est pas à refaire en J2.
*   **Inconvénient :** J1 est plus long.
*   **Raison du rejet :** les offres entre joueurs n'ont de sens qu'avec la fabrication (J2), qui crée des besoins.

### Alternative B : la vente seule, et l'achat en J2

*   **Avantage :** J1 est plus court, et l'achat arrive avec la fabrication.
*   **Inconvénient :** l'écran validé perd sa moitié « acheter ».
*   **Raison du rejet :** le propriétaire veut l'achat dès J1 (2026-12-04, après la revue). La simulation montre que l'achat-revente ne concurrence pas le minage.

### Alternative C : la fabrication ou la bourse dès J1

*   **Avantage :** le cœur du jeu arrive plus tôt.
*   **Inconvénient :** la prochaine partie d'essai est retardée d'autant.
*   **Raison du rejet :** la bourse a besoin de prix déjà réglés. Le propriétaire a accepté le découpage en jalons.

### Alternative D : un prix qui dépend des ventes récentes

*   **Avantage :** le plus simple à régler.
*   **Inconvénient :** une station pleine peut payer cher un objet dont elle n'a pas besoin.
*   **Raison du rejet :** avec le stock, choisi par le propriétaire, la raison du prix se voit d'un coup d'œil.

### Alternative E : des offres limitées, à plusieurs prix

*   **Avantage :** les offres des joueurs entreraient dans la même liste en J2.
*   **Inconvénient :** plus long à lire et à programmer ; une grosse vente peut vider la liste.
*   **Raison du rejet :** la même qu'à l'alternative D. J2 affichera les offres des joueurs à côté du prix de la station.

### Alternative F : une consommation fixe par station

*   **Avantage :** plus facile à expliquer.
*   **Inconvénient :** dans la simulation, les prix restent plus souvent bloqués au plus haut ou au plus bas.
*   **Raison du rejet :** une consommation proportionnelle au stock les débloque.

### Alternative G : des prix lointains connus avec retard

*   **Avantage :** un joueur qui se déplace en sait plus que les autres.
*   **Inconvénient :** le choix du lieu de vente devient plus confus, alors que J1 doit le rendre clair.
*   **Raison du rejet :** elle va contre le critère de sortie de J1. À revoir après la partie d'essai.

### Alternative H : le calcul du prix dans `core`, et des montants précalculés dans l'observation

*   **Avantage :** un seul paquet connaît la formule.
*   **Inconvénient :** l'écran ne peut estimer que les quantités prévues d'avance, alors que le joueur choisit la sienne.
*   **Raison du rejet :** la formule vit dans `schema`, que les règles, les PNJ et l'écran peuvent tous lire.

### Alternative I : l'analyse des prix dans un onglet, ou en images

*   **Avantage :** plus de place, ou des traits plus lisses.
*   **Inconvénient :** un onglet cache le marché ; certains terminaux n'affichent pas les images.
*   **Raison du rejet :** le propriétaire a préféré une fenêtre par-dessus le marché. Les courbes sont tracées en caractères, comme les liens de la carte.

## Detailed Implementation Plan

Le plan suit le circuit des pull requests de `CLAUDE.md`. Les contrôles obligatoires réussissent sur chaque pull request. Les points se font dans l'ordre. Un fichier cité sans dossier est dans le même dossier que le précédent.

**Difficulté principale :** des tests protégés emploient les noms actuels (`ore_prices`, `Sell.ore_id`, `ORE_SALE`), et une pull request de fonctionnalité ne peut pas les modifier. Les points 3 et 4 les rendent donc valables avant et après le changement. L'agent de code les essaie sur une branche locale du point 5, avant de demander leur fusion.

### Interfaces

Les tests du point 3 sont écrits avant le code. Ils emploient les noms suivants.

**Réglages** (`core/tunables.py`) :

| Nom | Valeur | Sens |
| :-- | --: | :-- |
| `items` | deux minerais | liste de `Item` : `key`, `volume`, `base_prices` (un prix par station) |
| `price_high_bp` | 15000 | prix quand la station n'a pas l'objet, en dix-millièmes du prix de base |
| `price_low_bp` | 5000 | prix à partir du stock plein, dans la même unité |
| `full_stock` | 16000 | stock à partir duquel le prix ne baisse plus |
| `consumption_ticks` | 200 | nombre de ticks entre deux consommations |
| `consumption_bp` | 273 | part consommée, en dix-millièmes du stock ; 0 est permis |

**Calcul** (`schema/market.py`), en nombres entiers :

| Fonction | Rend |
| :-- | :-- |
| `posted_price(base, stock, rules)` | le prix affiché, avant taxe, en centièmes |
| `sale_amount(base, stock, quantity, rules)` | le montant d'une vente, avant taxe |
| `purchase_cost(base, stock, quantity, rules)` | le coût d'un achat |
| `sale_tax(amount, tax_rate_bp)` | la taxe, arrondie au-dessus |
| `used_volume(cargo, items)` | le volume occupé en soute |
| `room_for(capacity, cargo, items, item_id)` | le nombre d'unités de l'objet qui tiennent encore |

`rules` est un `PriceRules` : `high_bp`, `low_bp`, `full_stock`. `Item` et `PriceRules` vivent dans ce fichier.

Pour un prix de base `b`, un stock `q`, `F` = `full_stock`, `H` = `high_bp`, `L` = `low_bp` et `m` = min(q, F), la somme payée pour faire passer le stock de 0 à `q` vaut :

```text
C(q) = N(q) ÷ D, arrondi vers le bas
  avec N(q) = b × (2·F·H·m − (H − L)·m² + 2·F·L·(q − m)) et D = 20000·F
vendre n   : montant avant taxe = C(q + n) − C(q)
acheter n  : coût               = (N(q) − N(q − n)) ÷ D, arrondi au-dessus
prix affiché, en centièmes      = b × (H·F − (H − L)·m) ÷ (100·F), arrondi vers le bas
```

Le coût d'un achat est arrondi au-dessus pour que l'objectif 3 tienne aussi sur les petites quantités. Avec une différence de C, acheter une unité puis la revendre pouvait rapporter 1.

**État, ordres, événements et refus :**

| Nom | Champs ou sens |
| :-- | :-- |
| `Station.stocks` | stock par objet, public ; remplace `Station.ore_prices` |
| `Sell`, `Buy` | `ship_id`, `item_id`, `quantity` |
| `Sale` | `ship_id`, `station_id`, `item_id`, `quantity`, `payment`, `tax` ; le champ `price` disparaît, car le prix change pendant la vente |
| `Purchase` (privé) | `ship_id`, `station_id`, `item_id`, `quantity`, `payment` |
| `StationConsumed` (public) | `station_id`, `item_id`, `quantity` |
| `ITEM_SALE`, `SALE_TAX`, `ITEM_PURCHASE` | motifs d'écriture, dans cet ordre ; `ITEM_SALE` remplace `ORE_SALE` |
| `UNKNOWN_ITEM`, `STOCK_TOO_LOW`, `INSUFFICIENT_FUNDS` | codes de refus d'un achat : objet inconnu, stock trop bas, argent insuffisant |
| `PublicTunablesView` | reçoit `items`, `tax_rate_bp` et `price_rules` ; reste le dernier champ d'`Observation` |

`Mine`, `MiningStarted`, `Deposit` et `mining_ore_id` gardent `ore_id` : ils ne concernent que les minerais.

**Client :**

| Nom | Rôle |
| :-- | :-- |
| `units.amount(kind, text)`, `units.duration(ticks)` | une valeur avec son icône ; une durée : son icône, deux espaces, puis `texts.duration_text(ticks)` |
| `market.search(observation, text)` | les numéros des objets dont la clé contient le texte, sans tenir compte des majuscules ; tous si le texte est vide |
| `market.offers(observation, item_id)` | une `Offer` par station, de la plus proche à la plus lointaine, puis par identifiant : `station_id`, `price` (centièmes), `stock`, `jumps`, `ticks` |
| `ClientModel.trade(orders)` | reçoit un tuple de `Sell` et de `Buy`, envoyés un par tick ; rend `SubmitOrders`, ou `None` si le tuple est vide |
| `price_history.PriceHistory` | `record(observation)`, et `slices(station_id, item_id, period)`, où `period` vaut `Period.DAY` ou `Period.WEEK` ; rend des `Slice` : `first`, `high`, `low`, `last` (centièmes), `delivered` |

### Palier 1 : documents (pull requests protégées)

#### 1. Action : ce document, les ADR et la revue

- `docs/designs/niveau-2-j1-commerce.md` (Create) : ce document.
- `docs/designs/maquettes/marche-j1.png` et `analyse-j1.png` (Create) : les maquettes validées.
- `docs/adr/0011-conservation-des-biens.md`, `0012-courbes-en-braille-et-icones.md` et `0013-calcul-du-prix-dans-schema.md` (Create) : les trois ADR.
- `docs/adr/README.md` (Modify) : les trois lignes de l'index.
- `docs/revues/2026-12-04-niveau-2-j1-commerce/` (Create) : les rapports de la revue EGM.

#### 2. Action : approbation, dans la même pull request (décision du propriétaire, 2026-12-04)

- `docs/designs/niveau-2-j1-commerce.md`, les trois ADR, `docs/adr/README.md` et `docs/feuille-de-route.md` (Modify) : « Approved », « acceptée » et « approuvé ».
- `docs/designs/architecture-niveau-1.md` (Modify) : §1 (ADR 0013), et, au §4, l'invariant 3 et les types de comptes (ADR 0011).
- `docs/designs/niveau-2-m1-noyau.md` (Modify) : un renvoi vers J1 à l'objectif 18, et un vers l'ADR 0011 à l'invariant 3.
- `docs/designs/niveau-2-m2-observabilite.md` (Modify) : l'écart entre la destruction et les taxes devient « destruction − taxes − achats » ; des renvois pour l'invariant 3 et le nombre de segments.
- `docs/glossaire.md` (Modify) :
  - ajoute les noms de la partie « Interfaces », et les termes objet, liste des objets, stock de station, consommation et fenêtre d'analyse ;
  - corrige référence scriptée, réglages publics, motif, écart entre la destruction et les taxes, indice de prix, et les mentions de « neuf » segments.

### Palier 2 : tests (une pull request de scénarios, puis une protégée)

#### 3. Action : les scénarios, en attente

- `tests/scenarios/marche.feature` (Create) :
  - S1 : une vente fait baisser le prix, et la consommation le fait remonter ;
  - S2 : acheter puis revendre sur place fait perdre la taxe ;
  - S3 : un achat plus grand que le stock est refusé ; le stock, l'argent et la soute ne changent pas ;
  - S4 : un objet ajouté aux seuls réglages s'achète, se transporte et se revend ;
  - S5 : la recherche montre les stations de la plus proche à la plus lointaine ;
  - S6 : le joueur vend un minerai et garde l'autre, par `ClientModel.trade` ;
  - S7 : l'historique rend un jour de prix, à partir d'observations construites à la main.
- `tests/scenarios/steps/steps_marche.py` (Create) : leurs étapes.
- `tests/scenarios/steps/compat_j1.py` (Create) : construit réglages, stations, ordres et événements avec les noms que le code déclare, anciens ou nouveaux. Il importe `fourx` à l'appel, avec des valeurs `Any`, car `mypy` est en mode strict sur les tests.
- `tests/scenarios/steps/steps_noyau.py`, `steps_partie.py`, `steps_ecrans.py`, `steps_observabilite.py` (Modify) :
  - passent par `compat_j1.py` ;
  - emploient des prix fixes dans les réglages de test : `price_high_bp` et `price_low_bp` valent 10000, et `consumption_bp` vaut 0 ;
  - lisent la liste des types d'événement dans le code, au lieu d'en fixer neuf ;
  - perdent les aides du scénario retiré.
- `tests/scenarios/observabilite.feature` (Modify) : « pour les neuf types » devient « pour chaque type ».
- `tests/scenarios/ecrans.feature` (Modify) : retire le scénario de la prochaine étape, que J1 supprime.
- `tests/scenarios/partie.feature` (Modify) : les réglages de `tunables.toml` sont remplacés par des prix fixes là où un scénario vérifie un paiement.
- `tests/scenarios/test_scenarios.py` (Modify) : importe les nouvelles étapes.
- `tests/scenarios/en_attente.txt` (Modify) : ajoute S1 à S7.

#### 4. Action : les autres fichiers protégés

- `tests/economie/bornes.py`, `test_bornes.py` (Modify) : passent par `compat_j1.py`. Le prix le plus haut devient `base × price_high_bp ÷ 10000`, arrondi au-dessus : 23 sur la graine 1, soit une émission d'au plus 1 380 000 par fenêtre.
- `tests/economie/test_prix.py` (Create) : la part du temps où un stock est plein (objectif 9). Il recalcule les stocks à partir des événements, et ne vérifie rien tant que `StationConsumed` n'existe pas.
- `tests/rejeu/partie_reference.py` (Modify) : ne relève que les tirages de motif `minage`. Sans cela, le tirage des échanges fait planter l'outil.
- `.github/canaris/metrique-sans-version.json` (Modify) : modifie le début de `decide`, au lieu du choix du gisement que J1 réécrit.
- `tests/core/test_determinisme_statique.py` (Modify) : l'analyse couvre aussi `schema/market.py`, s'il existe. La seule division permise y est la division entière.
- `setup.cfg` et `tests/outillage/test_mutation.py` (Modify) : excluent `market_view.py` et `analysis.py` (`src/fourx/clients/`) des tests de mutation, comme `frames.py`. Le test exige la même liste, dans le même ordre.

**Mesure avant la fusion.** Sur la branche locale du point 5, l'agent de code joue 40 graines de 100 000 ticks. Il vérifie la limite de 25 % de l'objectif 9 et les fourchettes de la page d'accueil. Si une valeur ne tient pas, il propose de nouveaux réglages au propriétaire, puis corrige ce document.

### Palier 3 : code (pull requests de fonctionnalité)

#### 5. Action : les règles du marché (S1 à S4)

Une seule pull request, pour ne régénérer les références et monter les versions qu'une fois.

**Les données :**

- `src/fourx/schema/market.py` (Create) : le calcul du prix et de la place en soute.
- `src/fourx/core/tunables.py`, `tunables.toml` (Modify) : `items` et les réglages du prix. Sont refusés : une unité qui pourrait valoir moins de 1, `price_low_bp` au-dessus de `price_high_bp`, un objet sans prix pour une station, une clé en double. `price_high_bp` demande un type qui dépasse 10 000.
- `src/fourx/core/state.py`, `world.py` (Modify) : les stocks, à 0 au départ.
- `src/fourx/schema/orders.py`, `events.py`, `ledger.py`, `results.py`, `observation.py` et `src/fourx/core/observe.py` (Modify) : les noms de la partie « Interfaces ». L'ADR 0003 permet à un document de niveau 2 d'allonger la liste des réglages publics.
- `src/fourx/schema/protocol.py`, `src/fourx/core/snapshot.py`, `version.py`, `src/fourx/server/order_log.py` (Modify) : les versions (Technical Plan, point 8).
- `src/fourx/server/events_writer.py`, `src/fourx/tools/segments.py` (Modify) : les commentaires qui parlent de neuf segments.

**Le tick** (`src/fourx/core/step.py`, Modify) :

- **Contrôles d'un achat,** après les contrôles communs, dans cet ordre : `NOT_AT_STATION`, `QUANTITY_NOT_POSITIVE`, `UNKNOWN_ITEM`, `STOCK_TOO_LOW`, `CARGO_FULL`, `INSUFFICIENT_FUNDS`, `NO_ACTION_LEFT`. Vendre un objet inconnu donne `QUANTITY_EXCEEDS_CARGO`, comme aujourd'hui.
- **Second contrôle.** `step` refait `STOCK_TOO_LOW`, `CARGO_FULL` et `INSUFFICIENT_FUNDS` juste avant d'exécuter l'achat, car un autre vaisseau a pu vider le stock. Il ne refait pas `NO_ACTION_LEFT`, car l'action est déjà dépensée. Le résultat d'un achat n'est donc écrit qu'à ce moment : un seul résultat par ordre. En cas d'échec, il porte le premier refus trouvé, avec l'événement `OrderRefused`. L'action reste dépensée, et un minage en cours reste arrêté.
- **Ordre des échanges :** trié par tirage à clé (motif `commerce`, entité : le vaisseau), puis par identifiant de vaisseau.
- **La taxe** garde sa forme actuelle dans `_commerce` : un seul appel à `t.passer` avec `Reason.SALE_TAX`, et une variable `taxe`. Un canari protégé en dépend.
- **Le minage** s'arrête quand une unité de plus ne tient pas en soute.
- **La consommation** a lieu dans la phase de règlement, aux ticks multiples de `consumption_ticks`, par identifiant de station puis d'objet. Elle vaut `stock × consumption_bp ÷ 10000`, arrondi au-dessus. Un événement n'est écrit que si la quantité est positive.

**Les PNJ** (`src/fourx/policies/`) :

- `gain.py` (Create) : reprend de `clients/guide.py` la comparaison des gains et le choix de la station. Le *montant net* est celui d'une vente immédiate, taxe déduite. La *meilleure station* pour une quantité d'un objet est celle au plus grand montant net ÷ (trajet + durée pour remplir une soute vide).
- `scripted_miner.py`, `cargo.py` (Modify) : la version 3.
  1. En route ou en minage : aucun ordre.
  2. Soute pleine, ou soute non vide dans une station : chercher la meilleure station pour l'objet le plus abondant. Si c'est ici, vendre tout cet objet. Sinon, si la soute est pleine, y aller.
  3. Sinon, choisir un gisement. La quantité prévue est la place libre : le stock d'un gisement non vide ne compte pas, car il n'est visible que de près, et le vaisseau changerait d'avis à chaque arrivée sans jamais miner. Seul ce minerai compte, pas le reste de la soute. Retenir le gisement au plus grand montant net ÷ (trajet + minage + trajet du gisement à sa meilleure station + 1). Un gisement vu vide est écarté. Y aller, ou miner si on y est.
  4. Aucun gisement possible : aller vendre ce qu'on a comme au point 2, ou rester à l'arrêt.
  5. À égalité : la durée la plus courte, puis le plus petit identifiant.

**Les outils :**

- `src/fourx/tools/invariants.py` (Modify) : la conservation des biens, objet par objet (ADR 0011). Le minerai d'une fin de minage se lit dans l'état précédent, ou dans le début de minage du même tick.
- `src/fourx/tools/metrics.py`, `ranges.py`, `economy.py`, `figures.py`, `status.py`, `homepage.py` (Modify) : les nouveaux noms ; les fourchettes du Technical Plan, point 8 ; l'indice limité aux minerais ; les achats déduits de l'écart entre la destruction et les taxes. Les clés des chiffres de la page ne changent pas.

**Le client, changements minimaux :**

- `src/fourx/clients/guide.py`, `model.py`, `texts.py`, `frames.py`, `map_view.py`, `palette.py` (Modify) : les nouveaux noms et le prix affiché. Le nom d'un objet est sa clé, et sa couleur celle du texte ordinaire s'il n'a pas la sienne.
- Textes des nouveaux refus : « cet objet n'existe pas », « la station n'en a pas assez », « pas assez d'argent ». Pour un achat, `CARGO_FULL` donne « pas assez de place en soute ».

**Les tests :**

- `tests/schema/test_market.py` (Create) : stock à 0, à `full_stock` et au-delà ; vente qui franchit `full_stock` ; vente découpée ; unité qui vaut au moins 1 ; place en soute avec un volume de 3.
- `tests/proprietes/test_marche.py` (Create) : objectifs 1, 3 et 8 ; deux achats concurrents du même stock ; un achat fait avec la dernière action. Un cas fixe pour l'objectif 3 : prix de base 8, stock 10 190, une unité achetée à un tick de consommation.
- `tests/policies/test_gain.py` (Create) : les égalités et les stations inaccessibles.
- `tests/proprietes/test_proprietes.py`, `tests/core/test_entiers_64_bits.py`, `test_step.py`, `test_tunables.py`, `test_observe.py`, `test_ledger.py`, `test_monde_version_empreintes.py`, `test_versions.py` (Modify) : les nouvelles règles et les nouveaux noms.
- `tests/aide_monde.py`, `aide_observation.py`, `aide_evenements.py`, `aide_carte.py` (Modify) : les nouveaux champs.
- `tests/schema/test_schema.py`, `tests/server/test_evenements.py`, `test_journal.py`, `test_partie.py`, `test_versions_journal.py`, `tests/policies/test_scripted_miner.py`, `test_cargo.py` (Modify) : les nouveaux noms et versions.
- `tests/tools/test_invariants.py`, `test_metrics.py`, `test_ranges.py`, `test_economy.py`, `test_figures.py`, `test_homepage.py`, `test_status.py`, `test_segments.py` (Modify) : les nouvelles définitions. `Fabrique.vente` garde ses paramètres, car un test protégé l'appelle.
- `tests/clients/test_guide.py`, `test_model.py`, `test_texts.py`, `test_textual_app.py`, `test_map_view.py`, `test_palette.py` (Modify) : les nouveaux noms.
- `tests/references/rules-2/` (Create), `tests/references/rules-1/` (Delete) : les empreintes de référence, régénérées par l'outil, avec le rapport de différences en tête de la pull request.
- `tests/scenarios/en_attente.txt` (Modify) : retire S1 à S4.

#### 6. Action : les icônes et le cadre « En cours »

| Grandeur | Icône Nerd Font | Symbole simple |
| :-- | :-- | :-- |
| argent | U+EDE8 | ¤ |
| distance | U+EDA6 | ↦ |
| durée | U+F017 | ◔ |
| volume | U+F1B2 | ◫ |
| poids | U+EE94 | ▼ |

- `src/fourx/clients/units.py` (Create) : icône, deux espaces, valeur. L'argent prend la couleur `vaisseau`, les autres la couleur `accent`.
- `src/fourx/clients/current.py` (Create) : le texte du cadre « En cours ». Il reprend de `guide.py` l'attente du premier tick, les alertes, les ordres envoyés, le trajet et le minage. À l'arrêt, il dit où est le vaisseau et si sa soute est vide, entamée ou pleine.
- `src/fourx/clients/guide.py` (Delete) : le reste ne servait qu'à conseiller le joueur.
- `src/fourx/clients/frames.py`, `texts.py`, `map_view.py`, `model.py`, `textual_app.py`, `palette.py` (Modify) :
  - les cadres, les infobulles et l'aide passent par `units.py` ;
  - les phrases des refus et des alertes gardent leurs mots, que des tests protégés attendent, et l'aide contient toujours le résultat de `texts.duration_text`. Cette fonction garde son nom, mais rend des heures et minutes, sans ticks ni icône ;
  - l'étoile du meilleur prix disparaît ;
  - la touche `d` ouvre la liste des destinations sur le système du vaisseau.
- `src/fourx/__main__.py` (Modify) : l'option `--symboles-simples`, transmise à `FourxApp`.
- `README.md` (Modify) : les prix, le cadre « En cours », la police conseillée et l'option.
- `tests/clients/test_units.py`, `test_current.py` (Create) ; `test_guide.py` (Delete) : les formats, l'absence des icônes ailleurs dans `clients`, et chaque texte du cadre.
- `tests/clients/test_texts.py`, `test_textual_app.py`, `test_map_view.py`, `test_model.py`, `tests/test_point_d_entree.py` (Modify) : le nouvel affichage.

#### 7. Action : l'onglet Marché (S5 et S6)

- `src/fourx/clients/market.py` (Create) : la recherche, les lignes de stations, la raison du prix et les montants estimés. Ce module n'affiche rien : il se teste sans l'écran. Un prix est « plus haut que d'habitude ici » à partir de 110 % du prix de base, et « plus bas » jusqu'à 90 %.
- `src/fourx/clients/market_view.py` (Create) : les cadres « Marché », « Ta soute » et « Échanger » de la maquette.
- `src/fourx/clients/textual_app.py` (Modify) : les onglets `1` et `2`. Dans l'onglet Marché :

  | Touche | Effet |
  | :-- | :-- |
  | `/` | ouvre la recherche ; les lettres n'y commandent rien, Entrée ou Échap la ferme |
  | `↑` `↓` | choisit l'objet |
  | `←` `→` | change la quantité de 100, sans dépasser le possible |
  | Début, Fin | quantité nulle, quantité la plus grande possible |
  | Tab | passe de « vendre » à « acheter » |
  | Entrée | envoie les ordres |

  Les quantités partent de 0. Hors d'une station, le cadre « Échanger » dit d'y aller. Sur la carte, `v` ouvre le marché au lieu de tout vendre.
- `src/fourx/clients/model.py` (Modify) : `trade`, sur la file qui sert déjà à `sell_all`. `sell_all` reste, car un scénario l'emploie.
- `src/fourx/clients/frames.py`, `texts.py` (Modify) : l'aide, et l'infobulle d'un objet : nom, volume et prix selon la station. Le mot « minerai » s'affiche si un gisement donne cet objet.
- `README.md` (Modify) : les touches.
- `tests/clients/test_market.py`, `test_market_view.py` (Create) ; `test_model.py`, `test_textual_app.py`, `test_texts.py` (Modify) : la recherche, le tri, les seuils, chaque touche, et la vente de deux objets à la suite.
- `tests/scenarios/en_attente.txt` (Modify) : retire S5 et S6.

#### 8. Action : la fenêtre d'analyse (S7)

- `src/fourx/clients/price_history.py` (Create) : l'historique, par station et par objet. Chaque tranche garde le premier prix, le plus haut, le plus bas, le dernier et la quantité livrée. Celle-ci est la hausse du stock, corrigée de la consommation ; un achat au même tick la réduit.

  | Période | Durée d'une tranche | Nombre de tranches |
  | :-- | --: | --: |
  | 1 jour | 100 ticks (5 min) | 288 |
  | 1 semaine | 600 ticks (30 min) | 336 |

  « 1 semaine » est grisé tant que l'historique couvre un jour ou moins. « 1 mois » et « 1 an » sont toujours grisés, sans stockage derrière.
- `src/fourx/clients/braille.py` (Create) : le tracé de points et de traits, sorti de `map_view.py` pour servir aussi aux courbes.
- `src/fourx/clients/chart.py` (Create) : les courbes, les bougies, la moyenne mobile sur 12 tranches, les livraisons, et l'écart entre la station choisie et une autre.
- `src/fourx/clients/analysis.py` (Create) : la fenêtre par-dessus le marché.
  - `g` l'ouvre et Échap la ferme ; `↑` et `↓` changent de station ; `←` et `→` changent de période.
  - `o` passe d'un outil au suivant : courbes, bougies, moyenne mobile, écart entre stations.
  - Le pourcentage affiché compare le prix actuel à celui du début de la période.
- `src/fourx/clients/model.py`, `textual_app.py`, `texts.py`, `map_view.py` (Modify) : remplissent l'historique, ouvrent la fenêtre, la décrivent dans l'aide, et emploient `braille.py`.
- `tests/clients/test_price_history.py`, `test_chart.py`, `test_analysis.py`, `test_braille.py` (Create) ; `test_model.py`, `test_textual_app.py`, `test_texts.py`, `test_map_view.py` (Modify) : les tranches, chaque outil et chaque touche.
- `tests/scenarios/en_attente.txt` (Modify) : retire S7.

### Palier 4 : fin du jalon

#### 9. Action : partie d'essai et livraison

- Le propriétaire joue au moins 20 000 ticks et dit s'il sait où vendre, et pourquoi (objectif 10).
- `docs/designs/niveau-2-j1-commerce.md` (Modify) : le compte rendu, avec les liens vers les contrôles.
- `docs/feuille-de-route.md` (Modify) : J1 « livré », sur décision du propriétaire.

`compat_j1.py` est retiré par les premières pull requests de tests de J2 : la protégée d'abord, puis celle de scénarios.

--------------------------------------------------------------------------------

*Drafted with EGM*
