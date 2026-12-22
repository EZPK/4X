# J1, amendement 2 : un monde plus riche, des ressources et des modules

*   **Auteur :** Thomas
*   **Statut :** Draft
*   **Date :** 2026-12-22
*   **Document amendé :** [niveau-2-j1-commerce.md](./niveau-2-j1-commerce.md), approuvé le 2026-12-04 ; amendement 1 approuvé le 2026-12-10. À la fin de la rédaction, ce texte y est inséré selon la convention des amendements : un objectif ou un point nouveau prend la marque « (amendement 2) », un passage changé la marque « (amendement 2, précisé) ». Ce fichier de brouillon est alors retiré.
*   **Prototype :** branche locale `essai-monde-riche` (commit 3de3c3c, jamais poussée), essayée par le propriétaire le 2026-12-20 (ADR 0017).
*   **ADR liée :** 0019, la taille du monde, les ressources et les modules (à proposer ; elle remplace les fourchettes de l'ADR 0004, et modifie le CUJ 1 et l'invariant 3 du niveau 1).

--------------------------------------------------------------------------------

## Overview

L'amendement 2 donne au marché de l'amendement 1 de quoi vivre :
- **un monde plus grand :** 55 à 65 systèmes au lieu de 8 à 12, et 4 à 6 stations au lieu de 2 à 3 ;
- **14 ressources au lieu de 2 :** 10 minerais, 3 gaz et un plasma rare. Elles portent des clés neutres (`ore_1`…, `gas_1`…, `plasma_1`) ; leurs noms viendront de la voie univers (U1) ;
- **un marché propre à chaque station :** chaque station échange une partie des ressources, à ses propres prix ;
- **les modules :** un vaisseau porte des modules, qu'on monte et démonte à quai. Un module d'extraction décide ce que le vaisseau peut miner, et à quel rythme. Les modules viennent d'un stock créé avec le monde, et se vendent dans les files comme les autres objets ;
- **des PNJ équipés selon leur rôle,** qui jouent chaque mécanique nouvelle (ADR 0014).

**Une livraison en petits lots.** L'amendement 1 avait choisi un bloc et une seule partie d'essai à la fin (alternative L, puis découpage du 2026-12-10). L'amendement 2 se livre en trois lots. Chacun a sa pull request de scénarios, sa pull request de fonctionnalité, sa version des règles et son essai par le propriétaire (`make essai`), avant que le lot suivant commence :
1. **Lot A, les ressources :** les 14 ressources, leurs sortes, leurs gisements, et le marché propre à chaque station, sur le monde actuel. Sans module, tout vaisseau mine toutes les sortes.
2. **Lot B, la taille du monde :** 55 à 65 systèmes, 4 à 6 stations, plus de PNJ, et ce qu'il faut pour que le rejeu tienne en CI. L'ADR 0019 est acceptée avant ce lot.
3. **Lot C, les modules :** les emplacements, le montage et le démontage à quai, le minage par module, le stock de modules des stations, les PNJ équipés, et le service Équipement à quai.

**Vocabulaire nouveau,** à ajouter au glossaire avec l'amendement :
- une *ressource* est un objet qu'on extrait d'un gisement : un minerai, un gaz ou un plasma. Sa *sorte* (`ore`, `gas`, `plasma`) dit quel module l'extrait ;
- un *module* est un objet qu'un vaisseau porte dans un *emplacement*. Un *module d'extraction* permet de miner une sorte de ressource ;
- l'*équipement* d'un vaisseau est la liste de ses modules montés ;
- les *objets échangés* d'une station sont les objets pour lesquels elle place des ordres. Son *coefficient de prix* multiplie, pour chacun, le prix de base de l'objet.

## The Problem

**Le marché n'a presque rien à échanger.** Il n'y a que deux minerais, et chaque station les échange tous les deux. Le transporteur PNJ n'a que l'achat-revente de deux minerais à faire. Le propriétaire a jugé cet achat-revente peu clair dès la partie du 2026-12-09, et le carnet d'ordres l'a rendu plus lisible, pas plus utile (niveau 2 de J1, « Points faibles déjà vus » de l'amendement 1).

**Le monde est trop petit pour que la distance compte.** Avec 8 à 12 systèmes, toutes les stations sont à quelques sauts. Choisir où vendre se réduit à comparer deux ou trois prix proches.

**Le vaisseau n'a aucun choix d'équipement.** Tous les vaisseaux sont identiques et minent tout. Il n'y a rien à acheter pour soi, et rien qui distingue un mineur de gaz d'un mineur de minerai.

**Ces trois points ont été décidés le 2026-12-10, puis retirés de l'amendement 1** pour en réduire le périmètre (décision du propriétaire après la revue EGM du même jour). Le niveau 2 de J1 les renvoie à un amendement suivant, avec sa propre partie d'essai.

### Retours de l'essai (amendement 2)

Le propriétaire a essayé le prototype `essai-monde-riche` le 2026-12-20, avec `make essai`. Ses retours, et les décisions prises :

| Retour | Décision |
| :-- | :-- |
| Trop de stations : l'ébauche d'ADR du 2026-12-10 en prévoyait 11 à 13. | 4 à 6 stations (question posée le 2026-12-20, réponse du propriétaire). |
| Les PNJ minent tous les minerais. | Les PNJ mineurs sont équipés selon leur rôle et ne minent que ce que leur module permet (lot C). |
| On ne voit pas le volume de la soute. Le propriétaire ne veut pas une animation de soute qui se remplit, mais un aperçu du volume. | Une jauge de la soute, avec le lot C (décision du propriétaire du 2026-12-22) : les modules ont un volume, et la jauge les montre avec le reste de la soute. |
| Les modules ne sont pas clairs. | Le service Équipement dit, pour chaque module, ce qu'il permet de miner et à quel rythme, et ce que porte le vaisseau (lot C). |
| Un futur onglet Vaisseau, et l'interface de construction du vaisseau. | Plus tard, hors de cet amendement. |
| La carte trop serrée, l'icône du vaisseau, les stations peu visibles sur la carte, la recherche d'objets, les colonnes du hangar, le minuteur des ordres, les touches. | Changements d'interface, faits ou à faire par le circuit allégé (pull requests 108 à 111). Hors de cet amendement. |

## Goals

22. **(amendement 2) Un monde plus grand (lot B).** La graine tire 55 à 65 systèmes reliés en un graphe connexe, et 4 à 6 stations, une au plus par système.
    *Vérification :* test de propriétés sur `world.generate`, pour un grand nombre de graines ; essai du propriétaire sur la carte.
23. **(amendement 2) Quatorze ressources de trois sortes (lot A).** 10 minerais, 3 gaz et un plasma. Le plasma est rare : un seul gisement, qui se reconstitue lentement, et deux stations seulement l'échangent.
    *Vérification :* test sur les réglages ; test de propriétés sur les gisements tirés.
24. **(amendement 2) Chaque station a son marché (lot A).** Chaque station échange une partie des minerais et des gaz, tirée par la graine, avec un coefficient de prix par objet. Chaque minerai et chaque gaz est échangé par au moins une station.
    *Vérification :* test de propriétés sur `world.generate`.
25. **(amendement 2) Les modules décident de ce qu'on mine (lot C).** Un vaisseau a des emplacements de module. À quai, on monte un module de son hangar, ou on en démonte un vers le hangar. On ne mine une sorte de ressource qu'avec le module d'extraction de cette sorte, à son rythme.
    *Vérification :* scénarios du lot C.
26. **(amendement 2) Les modules sont des objets comme les autres (lot C).** Ils viennent d'un stock créé avec le monde, se vendent et s'achètent dans les files, et entrent dans la conservation des biens, montés ou non.
    *Vérification :* les invariants de conservation (ADR 0015) restent vrais sur la partie de référence.
27. **(amendement 2) Le joueur comprend ses modules et sa soute (lot C).** À quai, le service Équipement montre ce que porte le vaisseau, les modules de son hangar, et pour chacun ce qu'il permet de miner et à quel rythme. Partout, une jauge montre le volume occupé de la soute et sa capacité.
    *Vérification :* essai du propriétaire.
28. **(amendement 2) Chaque mécanique nouvelle a son PNJ (ADR 0014, lots A à C).** Les mineurs sont équipés selon leur rôle (minerai, gaz ou plasma) et ne minent que ce que leur module permet. Les transporteurs échangent les nouvelles ressources. Au moins un PNJ monte et démonte un module.
    *Vérification :* scénario d'une partie sans écran où ne jouent que des PNJ ; chaque ordre nouveau y est envoyé et accepté au moins une fois.
29. **(amendement 2) Le rejeu tient en CI (lot B).** La partie générée de référence (100 000 ticks) est rejouée dans la limite de temps d'une tâche de CI, sur le monde plus grand.
    *Vérification :* durée du contrôle `rejeu` et du contrôle `panneau` sur la pull request du lot B.
30. **(amendement 2) Chaque lot est essayé avant le suivant.** Le propriétaire essaie chaque lot avec `make essai` et une situation d'essai du lot ; ses retours se corrigent dans le lot (ADR 0017).
    *Vérification :* la description de chaque pull request de fonctionnalité donne la commande `make essai` du lot.

**(amendement 2)** Le critère de sortie de J1 (objectif 10) ne change pas : il se juge sur le monde du lot C.

## Non-Goals

**Ajoutés par l'amendement 2 :**

*   **Le loyer du hangar et le « retrait seulement ».** Décidés le 2026-12-10, ils restent hors de J1. Le hangar reste gratuit et sans limite.
*   **La fabrication des modules** (J2). Une fois vendus, les modules du stock de départ ne reviennent pas, sauf revente par un acteur.
*   **D'autres modules que ceux d'extraction.** Un module de soute ou de vitesse attendra un jalon qui en a besoin.
*   **L'onglet Vaisseau et la construction du vaisseau.** Le service Équipement à quai suffit à monter et démonter un module.
*   **Les autres changements d'interface relevés à l'essai** (carte, recherche, hangar, touches) : ils passent par le circuit allégé (ADR 0018).
*   **Plusieurs stations dans un même système.**
*   **Les noms des ressources et des modules** (U1). Les clés restent neutres.

## Open Questions

Trois questions ont été tranchées par le propriétaire le 2026-12-22 :
1. **L'ordre des lots :** le lot B, puis le lot A, puis le lot C. Le prototype place au plus un gisement par système, et les 37 gisements ne tiennent pas sur 8 à 12 systèmes.
2. **Les PNJ et les modules :** les mineurs partent équipés selon leur rôle, et un PNJ changeur monte et démonte ses modules (Technical Plan, point 6).
3. **Le temps du rejeu :** l'observation se construit en deux parties (Technical Plan, point 5).

Reste à mesurer, à chaque lot : **la stabilité de l'économie avec 4 à 6 stations.** La simulation du 2026-12-10 portait sur 12 stations. Avec moins de stations, chaque file reçoit plus de vendeurs : la règle « une file n'est pas pleine plus de 25 % du temps » (objectif 9) est à remesurer (Technical Plan, point 8).

## Critical User Journeys (amendement 2)

### CUJ C (amendement 2, précisé) : ajouter un objet

L'entrée donne aussi la sorte de l'objet et ses réglages (Technical Plan, point 1). Une station ne place son échelle que pour les objets qu'elle échange : pour qu'on puisse l'acheter partout dès le départ, l'objet ajouté est échangé par toutes les stations (`stations_trading`).

### CUJ E (amendement 2) : s'équiper pour miner du gaz

*   **Given :** le joueur est amarré à une station qui vend `module_mine_gas`. Son vaisseau porte le `module_mine_ore` de départ, et il a assez d'argent.
*   **When :** il achète le module par un ordre de marché ; l'achat arrive dans son hangar. Dans le service Équipement, il démonte le module de minerai et monte celui de gaz ; il se désamarre et va miner un gisement de gaz.
*   **Then :** le minage démarre, à une unité tous les deux ticks. Le module de minerai attend dans son hangar ; il peut le revendre, ou le remonter plus tard dans l'emplacement libre. S'il avait voulu miner du gaz sans le module, le refus lui en aurait donné la raison.

## Technical Plan (Architecture)

**(amendement 2)** Le schéma de l'amendement 1 garde sa forme. Trois choses changent :
- `world.generate` tire en plus, pour chaque station, ses objets échangés, ses coefficients de prix et son stock de départ de chaque objet ;
- les vaisseaux portent des modules, montés et démontés à quai par deux ordres nouveaux ;
- l'observation se construit en deux parties : une partie publique, construite une fois par tick et partagée, puis la partie privée de chaque acteur.

```text
réglages (objets et leur sorte, modules, fourchettes) ──► world.generate ──► état : stations
                                                          (objets échangés, coefficients, stocks),
                                                          gisements par ressource, vaisseaux
                                                          (modules montés), hangars, ordres
                                                                       │
 ordres des acteurs ──► step ── minage par module ; montage et démontage ; rapprochement ; ...
                        │
                        ▼
      observe_public(state) ─── une fois par tick ───┐
                                                     ▼
                          observe(state, acteur, partie publique) ──► observation de l'acteur
                                                     │
               ┌───────────────────┬─────────────────┼──────────────────────┐
               ▼                   ▼                 ▼                      ▼
        PNJ mineurs, selon   PNJ changeur de    PNJ transporteurs     écran : carte, marché,
        leur module          module                                   service Équipement
```

### Le découpage en lots (amendement 2)

Décidé par le propriétaire le 2026-12-22 : le lot B, puis le lot A, puis le lot C. Chaque lot laisse le jeu jouable, change `rules_version` et régénère les références (outil du niveau 2 de M1).

| Lot | Contenu | Points du plan touchés | Préalable |
| :-- | :-- | :-- | :-- |
| B, la taille du monde | 55 à 65 systèmes, 4 à 6 stations, 22 à 26 PNJ dont 4 transporteurs ; l'observation en deux parties | 1, 5, 6, 8, 9 | ADR 0019 acceptée |
| A, les ressources | 14 ressources et leur sorte ; un gisement au plus par système ; objets échangés et coefficients de prix par station ; stock de départ tiré par station | 1, 2, 3, 4, 7, 8 | lot B fusionné |
| C, les modules | emplacements, `FitModule` et `UnfitModule`, minage par module, stock de modules, PNJ équipés et changeur, service Équipement | 1, 3, 4, 5, 6, 7, 8 | lot A fusionné |

### 1. La liste des objets (amendement 2, précisé)

- **Lot B.** La liste ne change pas, sauf le prix de base par station de chaque minerai : il passe à six valeurs, pour 6 stations au plus.
- **Lot A.** Chaque objet gagne une *sorte* : `ore`, `gas`, `plasma` ou `module`. Les ressources viennent d'abord, les modules ensuite ; le numéro d'un objet reste son rang. Les réglages de ressource passent de l'ensemble du monde à chaque objet :

  | Réglage | Sens | Remplace |
  | :-- | :-- | :-- |
  | `base_price` | un seul prix de base, multiplié par le coefficient de chaque station (point 2) | `base_prices`, un prix par station |
  | `start_stock_min`, `start_stock_max` | le stock de départ, tiré par station dans cette fourchette, pour chaque objet que la station échange | `start_stock`, le même partout |
  | `deposits` | le nombre de gisements de la ressource | `deposits_min`, `deposits_max`, et deux gisements par minerai |
  | `deposit_stock`, `regen_ticks` | le stock d'un gisement plein, et sa période de reconstitution | les mêmes réglages, communs à tout le monde |
  | `consumed` | la station consomme l'objet (point 3) ; faux pour le plasma et les modules | (nouveau) |
  | `stations_trading` | nombre fixe de stations qui échangent l'objet ; 0 : tiré comme les autres | (nouveau) |

  Les valeurs du prototype, tirées de la simulation du 2026-12-10 : 10 minerais (`ore_1` à `ore_10`, prix de base 10 à 15), 3 gaz (`gas_1` à `gas_3`, 24 à 32), `plasma_1` (400, un gisement de 1 500 unités, reconstitué tous les 50 000 ticks, échangé par 2 stations, non consommé). 3 gisements par minerai, 2 par gaz, 1 de plasma : 37 gisements. Le plan détaillé donne le tableau complet.
- **Lot C.** Trois modules : `module_mine_ore`, `module_mine_gas` et `module_mine_plasma`. Chacun a un volume de 50, un prix de base (8 000, 16 000, 60 000), la sorte qu'il extrait (`extracts`), sa période de minage (`mining_period` : 1, 2 et 20 ticks par unité), et le nombre de stations qui le vendent (4, 2 et 1), avec un stock de départ de 3 à 6. Le réglage `module_slots` (2) remplace `mining_rate`.

### 2. Le prix (amendement 2, précisé)

- **Lot A.** Le prix de base d'un objet dans une station est `base_price` multiplié par le coefficient de prix de la station pour cet objet, en dix-millièmes, arrondi par les fonctions du projet. Le coefficient est tiré par la graine entre `price_coefficient_min_bp` (8 000) et `price_coefficient_max_bp` (12 000). Le reste du calcul (échelle tirée du stock, ADR 0013) ne change pas, et reste dans `schema/market.py`.
- Une station ne place son échelle que pour ses objets échangés. Les files d'un objet qu'elle n'échange pas restent ouvertes aux acteurs : un joueur peut y placer un ordre, que seul un autre acteur pourra rencontrer.

### 3. Les règles (`core`) (amendement 2, précisé)

- **Génération (lots B et A).** `world.generate` tire, chaque tirage avec son motif :
  - le nombre de systèmes, de stations et de PNJ dans les fourchettes de l'ADR 0019 ;
  - le lieu de chaque gisement, un au plus par système (la validation des réglages exige `systems_min` au moins égal au nombre de gisements) ;
  - les objets échangés de chaque station : chaque minerai et chaque gaz est d'abord donné à une station tirée, pour qu'aucun ne reste sans acheteur ; puis chaque station complète jusqu'à `traded_per_station` (8). Les objets à `stations_trading` positif vont à autant de stations tirées ;
  - le coefficient de prix et le stock de départ de chaque objet échangé.
- **Consommation et reconstitution (lot A).** Une station ne consomme que les objets à `consumed` vrai. Chaque gisement se reconstitue selon les réglages de sa ressource.
- **Modules (lot C).**
  - Un vaisseau a une liste de modules montés, au plus `module_slots`.
  - `FitModule(ship_id, item_id)`, à quai : retire un module du hangar de la station et le monte. Refus : pas à quai, objet inconnu, objet qui n'est pas un module, aucun dans le hangar, aucun emplacement libre.
  - `UnfitModule(ship_id, item_id)`, à quai : démonte le module et le range au hangar. Refus : pas à quai, module non monté.
  - Les montages et démontages d'un tick s'appliquent dans la phase des échanges, après les annulations et les transferts, avant les ordres de marché, par identifiant de vaisseau croissant. Ils émettent `ModuleFitted` et `ModuleUnfitted`, privés.
  - `Mine` est refusé sans module qui extrait la sorte de la ressource (`NO_MODULE_FOR_RESOURCE`). À chaque tick de minage, chaque module de la bonne sorte donne une unité quand le tick est un multiple de sa période. Deux modules de minerai minent donc deux fois plus vite.
- **Le module de départ (lot C).** Tout vaisseau créé reçoit un `module_mine_ore` monté. Ce module est émis à la création, avec le motif d'émission `STARTING_GRANT`, comme l'argent de départ des PNJ : il entre dans la conservation (point 4). `CreateCharacter` ne choisit aucun module. Le champ `module_ids` du prototype, qui laissait un client se donner des modules, est retiré.

### 4. La conservation des biens (amendement 2, précisé)

- **Lot A.** Les stocks de départ tirés par station comptent dans « stock de départ » (ADR 0011).
- **Lot C.** Un module monté compte comme un objet du propriétaire du vaisseau. Un montage ou un démontage déplace un objet entre le hangar et le vaisseau, sans en créer. Les modules émis à la création d'un vaisseau, et ceux de la dotation des PNJ (point 6), comptent comme une émission, avec leur motif. Les invariants de l'ADR 0015 restent vrais sur la partie de référence.

### 5. Le calcul du prix et ce que chacun voit (amendement 2, précisé)

- **L'observation en deux parties (lot B, décidé le 2026-12-22).**
  - `observe_public(state, tunables)` construit, une fois par tick, la partie que tous voient de la même façon : les systèmes, les stations, les carnets (aujourd'hui `carnets(state, tunables)`), les acteurs et la vue publique des gisements.
  - `observe(state, actor_id, tunables, public)` y ajoute la partie de l'acteur : ses vaisseaux, ses hangars, ses ordres, les gisements à sa portée, et ce que montrent ses événements.
  - Le serveur, l'hôte des PNJ et les outils construisent la partie publique une fois par tick, puis l'observation de chaque acteur. Une observation reste identique, octet pour octet, à celle d'aujourd'hui : un test le vérifie sur la partie de référence.
  - Il n'y a toujours qu'une porte : tous les acteurs, joueurs et PNJ, reçoivent leur observation par ces deux fonctions.
- **Ce qui s'ajoute à l'observation.** Lot A : la sorte de chaque objet ; les objets échangés et les coefficients de chaque station, publics. Lot C : les modules montés de ses vaisseaux, privés ; `module_slots`, `extracts` et `mining_period`, publics.

### 6. Les PNJ (amendement 2, précisé)

- **Lot B.** 22 à 26 PNJ, dont 4 transporteurs (`hauler_count`), au lieu de 3 à 5 et 1.
- **Lot A.** Les transporteurs échangent toutes les ressources : ils choisissent un objet et deux stations d'après les carnets, comme aujourd'hui, parmi plus d'objets. Les mineurs minent toutes les sortes, faute de modules.
- **Lot C, mineurs équipés selon leur rôle.** Chaque mineur a un rôle, tiré par `core` à sa création avec le motif `npc_role` (le client n'en choisit aucun) : un sur cinq mine le gaz, un le plasma, les autres le minerai. Sa dotation de départ, réglage de développement comme `npc_start_money`, remplace le module de minerai par celui de son rôle, émis avec le motif `STARTING_GRANT`. Un mineur ne vise que les gisements que son module extrait, et vend dans les stations qui les échangent.
- **Lot C, le changeur de module (décidé le 2026-12-22).** Un PNJ de plus part avec un module de minerai monté et un module de gaz dans le hangar de sa station de départ, par la même dotation. Il mine la sorte qui paie le mieux. Quand le meilleur prix du gaz, ramené au rythme de son module, dépasse celui du minerai d'un seuil, ou l'inverse, il rentre à sa station, démonte son module et monte l'autre. Le seuil évite qu'il change à chaque tick. Il est le PNJ qui joue `FitModule` et `UnfitModule` (ADR 0014).
- Le scénario de la partie sans écran vérifie que `FitModule` et `UnfitModule` y sont envoyés et acceptés au moins une fois.

### 7. L'écran (amendement 2, précisé)

L'écran suit la charte de l'interface (`docs/interface/charte.md`). Ce point ne dit que ce que le joueur doit pouvoir voir et faire.
- **Lot B.** La carte montre 55 à 65 systèmes, avec le zoom et le déplacement de la vue existants. La disposition de la carte est vérifiée à 65 systèmes, comme elle l'est aujourd'hui à 12.
- **Lot A.** Le marché, de loin et à quai, regroupe les objets par sorte ; la recherche trouve un objet parmi les 14. Le marché à quai ne montre en tête que les objets que la station échange ; les autres restent trouvables. Le cadre d'un système liste chaque gisement avec l'icône de sa sorte.
- **Lot C, le service Équipement à quai.** Un troisième service, après Marché et Hangar et soute. Il montre :
  - les emplacements du vaisseau, et le module monté dans chacun ;
  - les modules du hangar de cette station ;
  - pour le module choisi : ce qu'il extrait, son rythme (une unité tous les N ticks, et en durée), son volume.

  Il propose de monter un module du hangar, ou de démonter un module monté. Une ressource qu'aucun module monté n'extrait est signalée quand le joueur veut la miner, avec la raison du refus.
- **Lot C, la jauge de la soute (décidée le 2026-12-22).** Le cadre du vaisseau et le service Hangar et soute montrent une jauge : le volume occupé de la soute sur sa capacité, en une barre et en nombres. Le propriétaire veut un aperçu du volume, pas une animation de remplissage.

### 8. Les versions et les fourchettes (amendement 2, précisé)

- Chaque lot augmente `rules_version` et régénère les empreintes de référence, avec l'outil fixé au niveau 2 de M1.
- Les fourchettes et l'indice de prix de la page d'accueil (M2) sont recalculés sur la partie de référence de chaque lot.
- La règle de stabilité (objectif 9 : aucune file pleine plus de 25 % du temps) est remesurée à chaque lot, sur trois graines. La simulation du 2026-12-10 portait sur 12 stations : avec 4 à 6, chaque file reçoit plus de vendeurs. Si la règle n'est plus tenue, le lot règle `consumption_bp` et les stocks de départ avant sa fusion.
- Chaque lot ajoute sa situation d'essai : `monde` (lot B), `ressources` (lot A), `equipement` (lot C).

### 9. Les ADR (amendement 2)

- **ADR 0019, la taille du monde, les ressources et les modules** (acceptée avant le lot B) : elle remplace les fourchettes de l'ADR 0004, et modifie l'invariant 3 de conservation des biens du niveau 1 (ADR 0015), qui ne compte encore ni les modules montés ni les objets donnés à la création. Elle reprend l'ébauche du 2026-12-10, avec 4 à 6 stations au lieu de 11 à 13, et 22 à 26 PNJ. Elle modifie le CUJ 1 du niveau 1, les deux premières puces de « Given ». Condition de révision : la carte devient illisible sur un terminal de 120 × 36, ou la partie de référence dépasse la limite d'une tâche de CI.
- Aucune autre ADR. Le changeur applique l'ADR 0014.

## Risks & Mitigations (amendement 2)

**Risques ajoutés par l'amendement 2 :**

| Risque | Effet | Mesure |
| :-- | :-- | :-- |
| 4 à 6 stations pour 55 à 65 systèmes | Une file reste pleine plus de 25 % du temps ; des trajets si longs que le transport mange tout le gain | Mesure de stabilité sur trois graines à chaque lot ; `consumption_bp` et stocks de départ réglés avant la fusion (Technical Plan, point 8) |
| Le rejeu s'allonge avec le monde plus grand | `rejeu` ou `panneau` dépasse la limite d'une tâche de CI | Observation en deux parties d'abord (point 8 duodecies) ; durée mesurée au lot B ; découpage de `panneau` si besoin (point 8 quindecies) |
| Le stock de modules s'épuise | Plus aucun module à vendre avant J2 | Accepté (décision du 2026-12-10) ; un module se revend ; la mesure de chaque lot dit quand le stock s'épuise dans la partie de référence |
| Le changeur oscille d'un module à l'autre | Des allers-retours à quai sans fin, et une partie de référence qui ne mine plus | Seuil `switch_threshold_bp` ; test de politique où les prix se croisent plusieurs fois |
| Le renommage `ore_a` → `ore_1` touche 101 lignes de scénarios | Une pull request de scénarios longue à relire | Renommage seul, sans autre changement de sens, signalé en tête de la description (point 8 sexdecies) |
| Trois lots, trois régénérations des références | Plus de travail de version qu'un seul bloc | Accepté par le propriétaire le 2026-12-22 (alternative AA) |

## Alternatives Considered

Les lettres suivent celles de l'amendement 1 (J à Z).

### Alternative AA (amendement 2) : tout l'amendement en un seul bloc

Une seule pull request de fonctionnalité, une seule version des règles, une seule régénération des références et une seule partie d'essai, comme l'avait choisi l'amendement 1 avant son découpage. Moins de travail de version et de références. Écartée par le propriétaire le 2026-12-22 : le périmètre est large, et un seul essai à la fin ne dirait pas laquelle des mécaniques pose problème. Trois lots coûtent trois régénérations des références.

### Alternative AB (amendement 2) : les ressources d'abord, sur le monde actuel

Le lot A avant le lot B, en autorisant plusieurs gisements par système. L'essai du premier lot montrerait déjà les 14 ressources. Écartée le 2026-12-22 : il faudrait écrire dans `core` une règle temporaire, à retirer au lot suivant, et la carte de 8 à 12 systèmes porterait 37 gisements pendant un lot.

### Alternative AC (amendement 2) : la taille du monde et les ressources dans un même lot

Deux lots au lieu de trois : un lot « monde », puis les modules. Un essai et une régénération de moins. Écartée le 2026-12-22 : le premier lot serait gros (génération, ADR 0019, réglages, observation en deux parties), et un essai raté y mêlerait deux causes.

### Alternative AD (amendement 2) : des PNJ qui achètent leur module

Tout vaisseau part avec le module de minerai ; un mineur de gaz ou de plasma achète son module dans une station qui en vend, et le monte. Toute la boucle est jouée, marché des modules compris. Écartée le 2026-12-22 : le stock de modules est fini (3 à 6 par station) ; s'il s'épuise, un PNJ reste mineur de minerai sans que rien ne le montre, et chaque mineur doit d'abord gagner le prix de son module (16 000 à 60 000), ce qui retarde le gaz et le plasma dans la partie de référence.

### Alternative AE (amendement 2) : des PNJ équipés, sans montage

Les mineurs partent équipés, et aucun PNJ ne monte ni ne démonte ; seuls les scénarios éprouvent `FitModule` et `UnfitModule`. Moins de code. Écartée le 2026-12-22 : c'est une exception à l'ADR 0014, et la mécanique ne serait jamais jouée dans la partie de référence.

### Alternative AF (amendement 2) : des caches par valeur dans `observe`

Le prototype garde, dans des dictionnaires du module `observe`, les vues et les carnets déjà calculés, par la valeur de ce dont ils dépendent. Peu de code. Écartée le 2026-12-22 : c'est un état global modifiable dans `core`, vidé à 100 000 entrées ; sa justesse dépend de clés complètes, et une clé incomplète rend une observation fausse sans aucune erreur.

### Alternative AG (amendement 2) : une partie de référence plus courte

Garder `observe` tel quel, et ramener la partie de référence à moins de ticks (par exemple 30 000). Aucun code de plus. Écartée le 2026-12-22 : la stabilité de l'économie (objectif 9) se mesurerait sur moins de temps, et le plasma, reconstitué tous les 50 000 ticks, n'y ferait jamais un cycle.

### Alternative AH (amendement 2) : 11 à 13 stations

L'ébauche d'ADR du 2026-12-10, et la simulation du même jour : plus de stations, chacune moins chargée, des trajets plus courts. Écartée après l'essai du 2026-12-20 : le propriétaire a trouvé qu'il y avait trop de stations, et a retenu 4 à 6.

### Alternative AI (amendement 2) : un monde plus grand, mais fixe

Un seul monde, écrit dans les réglages : une seule carte à régler et à mesurer. Écartée (ébauche d'ADR du 2026-12-10, option c) : les scénarios et les mesures ne couvriraient qu'une carte, alors que l'ADR 0004 a choisi des mondes tirés par la graine.

### Alternative AJ (amendement 2) : choisir ses modules à la création

Le prototype laisse `CreateCharacter` choisir les modules du vaisseau de départ, ce qui équipe les PNJ simplement. Écartée : tout client passe par la même porte (niveau 1, principe 4), et pourrait donc se donner un module de plasma (60 000) sans le payer ; les modules ainsi créés n'auraient pas d'émission dans la conservation.

### Alternative AK (amendement 2) : un seul emplacement de module

La décision du 2026-12-10 parlait d'un module par vaisseau. Plus simple à afficher et à expliquer. Écartée par le propriétaire avec le prototype : deux emplacements permettent de doubler le rythme avec deux modules de la même sorte, ou de miner deux sortes sans repasser à quai, et donnent un premier choix d'équipement.

### Alternative AL (amendement 2) : le loyer du hangar et le « retrait seulement » dans cet amendement

Décidés le 2026-12-10, et renvoyés par l'amendement 1 à un amendement suivant. Ils donneraient un coût au stockage. Écartée le 2026-12-22 : le périmètre est déjà large, et le propriétaire ne les a pas demandés pour cet amendement. Le hangar reste gratuit et sans limite.

## Detailed Implementation Plan (amendement 2)

**Préface.** Les paliers suivent ceux de l'amendement 1 : 3 quinquies (documents), puis un palier par lot, chacun avec sa pull request de scénarios, ses pull requests de fonctionnalité et, si besoin, une pull request protégée pour les tests d'outillage. Les points prennent la suite de 8 nonies. Une seule pull request de chaque type est ouverte à la fois. Chaque pull request de fonctionnalité qui change ce que voit ou fait le joueur ajoute sa situation d'essai, et sa description donne la commande `make essai` (ADR 0017). Le lot suivant ne commence qu'après l'essai du précédent par le propriétaire.

**Clés et motifs nouveaux,** à reprendre tels quels :
- sortes d'objet : `ore`, `gas`, `plasma`, `module` (`ItemKind`) ;
- ordres : `FitModule`, `UnfitModule` ; événements : `ModuleFitted`, `ModuleUnfitted` (privés) ;
- refus : `NO_MODULE_FOR_RESOURCE`, `NOT_A_MODULE`, `NO_FREE_SLOT`, `MODULE_NOT_FITTED` ;
- motifs de tirage : `traded_cover`, `traded`, `item_stations`, `price_coefficients`, `start_stocks`, `npc_role` ;
- réglages : `traded_per_station`, `price_coefficient_min_bp`, `price_coefficient_max_bp`, `module_slots`, `npc_role_gas_bp`, `npc_role_plasma`, `switcher_count`, `switch_threshold_bp` ; par objet : `kind`, `base_price`, `start_stock_min`, `start_stock_max`, `deposits`, `deposit_stock`, `regen_ticks`, `consumed`, `stations_trading`, `extracts`, `mining_period`.

### Palier 3 quinquies (amendement 2) : documents (pull requests protégées)

#### 8 decies (amendement 2). Action : l'amendement, l'ADR 0019 et la revue

- `docs/designs/niveau-2-j1-commerce.md` (Modify) : le texte de ce brouillon, intégré selon la convention des amendements ; une ligne 2 dans le tableau des amendements.
- `docs/designs/brouillon-j1-amendement-2.md` (Delete) : le brouillon, une fois intégré.
- `docs/adr/0019-taille-du-monde-ressources-et-modules.md` (Create) : « proposée ». Elle reprend l'ébauche du 2026-12-10 (`amendement-2-j1/adr-taille-du-monde-et-ressources.md`, hors du dépôt), avec 4 à 6 stations et 22 à 26 PNJ. Elle modifie deux passages du niveau 1 : le CUJ 1 (les fourchettes du monde) et l'invariant 3 de §4, qui devient : « pour chaque objet, stock de départ + dotations + extrait = en soute + monté sur les vaisseaux + en stock dans les stations + dans les hangars + bloqué dans les ordres de vente + consommé ».
- `docs/adr/README.md` (Modify) : sa ligne.
- `docs/feuille-de-route.md` (Modify) : J1 « en revue ».
- `docs/revues/<date>-niveau-2-j1-commerce-amendement-2/` (Create) : les rapports de la revue EGM.

#### 8 undecies (amendement 2). Action : approbation, dans une pull request protégée distincte

- `docs/designs/niveau-2-j1-commerce.md`, `docs/adr/0019-…`, `docs/adr/README.md` (Modify) : « Approved », « acceptée », sur décision du propriétaire.
- `docs/feuille-de-route.md` (Modify) : J1 « approuvé ».
- `docs/designs/architecture-niveau-1.md` (Modify) : le CUJ 1 et l'invariant 3 de §4, comme le dit l'ADR 0019.
- `docs/glossaire.md` (Modify) : ajoute ressource, sorte (d'objet), module, module d'extraction, emplacement, équipement, objets échangés, coefficient de prix, dotation (d'objets), changeur de module ; corrige objet (sa sorte), gisement (une ressource, plus seulement un minerai), invariant 3 (conservation des biens), motif (motifs ajoutés).

### Palier 3 sexies (amendement 2) : lot B, la taille du monde

#### 8 duodecies (amendement 2). Action : l'observation en deux parties (pull request de fonctionnalité, sans scénario)

Aucune règle ne change : ni `rules_version`, ni les empreintes de référence. Les contrôles `rejeu` et `panneau` le prouvent, sans référence régénérée.
- `src/fourx/core/observe.py` (Modify) : `observe_public(state, tunables)` rend la partie publique (systèmes, stations, carnets, acteurs, vue publique des gisements) ; `observe(state, actor_id, tunables, public)` y ajoute la partie privée. Le paramètre `books` disparaît : les carnets sont dans la partie publique. `carnets` reste, appelée par `observe_public`.
- `src/fourx/server/game.py` (Modify) : construit la partie publique une fois par tick, puis l'observation de chaque acteur.
- `tests/core/test_observe.py` (Modify) : pour plusieurs états construits à la main et pour chaque acteur, l'observation est égale, encodée, à celle qu'on obtient en construisant la partie publique pour cet acteur seul ; un test vérifie qu'`observe_public` ne lit aucun champ privé.

#### 8 duodecies bis (amendement 2). Action : retirer `compat_j1.py` (une pull request protégée, puis la pull request de scénarios du point 8 terdecies)

Le point 9 de J1 le prévoit pour les premières pull requests de tests du prochain amendement.
- `tests/economie/bornes.py`, `tests/economie/test_bornes.py` (Modify, pull request protégée) : ils emploient directement les noms de l'amendement 1, sans passer par `compat_j1.py`.
- `tests/scenarios/steps/steps_ecrans.py`, `steps_observabilite.py`, `steps_partie.py`, `steps_marche.py`, `steps_noyau.py` (Modify, avec le point 8 terdecies) : même chose.
- `tests/scenarios/steps/compat_j1.py` (Delete, avec le point 8 terdecies).

#### 8 terdecies (amendement 2). Action : les scénarios du lot B, en attente (pull request de scénarios)

- `tests/scenarios/partie.feature` (Modify) : S10 : pour les graines 1 à 20, le monde a 55 à 65 systèmes reliés, 4 à 6 stations, une au plus par système, et 22 à 26 PNJ dont 4 transporteurs.
- `tests/scenarios/steps/steps_partie.py` (Modify) : ses étapes.
- `tests/scenarios/en_attente.txt` (Modify, hors des chemins protégés) : S10 en attente.

#### 8 quaterdecies (amendement 2). Action : le monde plus grand (pull request de fonctionnalité)

- `src/fourx/core/tunables.toml` (Modify) : `systems_min` 55, `systems_max` 65, `stations_min` 4, `stations_max` 6, `npc_min` 22, `npc_max` 26, `hauler_count` 4, `extra_links_max` 18 ; six prix de base par minerai ; `consumption_bp` réglé par la mesure de stabilité (point 8 du Technical Plan). Le commentaire de tête cite l'ADR 0019 au lieu de l'ADR 0004.
- `src/fourx/core/tunables.py` (Modify) : la validation accepte ces fourchettes ; rien d'autre.
- `src/fourx/clients/force_layout.py`, `src/fourx/clients/map_view.py` (Modify) : la disposition de la carte tient à 65 systèmes, selon la charte.
- `src/fourx/tools/essai.py` (Modify) : la situation `monde`.
- `src/fourx/tools/ranges.py` (Modify) : si la formule des fourchettes dépend du nombre de stations ou de PNJ.
- `tests/proprietes/test_proprietes.py` (Modify) : les fourchettes de génération, et `test_disposition_et_grille_de_la_carte` à 65 systèmes.
- `tests/tools/test_essai.py` (Modify) : la situation `monde`.
- `tests/references/rules-<n>/` (Create, par l'outil de M1) : les empreintes régénérées ; `rules_version` augmenté de un ; le rapport de différences en tête de la description.
- `tests/scenarios/en_attente.txt` (Modify) : S10 retiré.
- `docs/interface/charte.md` (Modify) : la carte à 65 systèmes, et la capture régénérée.

#### 8 quindecies (amendement 2). Action : les bornes de l'économie, et le découpage de `panneau`, si la mesure les demande (pull request protégée)

- `tests/economie/bornes.py`, `tests/observabilite/test_bornes_m1.py` (Modify) : les bornes recalculées sur la nouvelle partie de référence, avec la mesure de stabilité sur trois graines en description.
- `.github/workflows/` (Modify), seulement si la durée de `panneau` mesurée au point 8 quaterdecies dépasse la limite d'une tâche de CI : ses deux parties (branche et `main`) jouées dans deux tâches parallèles, puis comparées dans une troisième (décision du 2026-12-10, confirmée le 2026-12-22). Cette pull request passe alors avant celle du point 8 quaterdecies.

### Palier 3 septies (amendement 2) : lot A, les ressources

#### 8 sexdecies (amendement 2). Action : les scénarios du lot A, en attente (pull request de scénarios)

- `tests/scenarios/marche.feature` (Modify) :
  - S11 : sur le monde de la graine 1, chaque minerai et chaque gaz est échangé par au moins une station, le plasma par deux, et chaque station en échange au moins `traded_per_station` ;
  - S12 : le prix de base d'un objet dans une station est son prix de base multiplié par le coefficient de la station ; une station ne place aucune échelle pour un objet qu'elle n'échange pas, mais un acteur peut y placer un ordre ;
  - S13 : une station ne consomme pas le plasma ; un gisement de plasma se reconstitue selon ses propres réglages ;
  - S8 (précisé) : dans la partie jouée par les seuls PNJ, au moins deux sortes de ressources sont vendues ;
  - S9 (précisé) : l'objet ajouté aux seuls réglages a `stations_trading` égal à `stations_min` : toutes les stations l'échangent, et le reste du scénario ne change pas.
- `tests/scenarios/*.feature` (Modify) : les clés `ore_a` et `ore_b` deviennent `ore_1` et `ore_2` (101 occurrences, qui ne changent pas le sens des scénarios).
- `tests/scenarios/steps/steps_marche.py`, `steps_ecrans.py`, `steps_partie.py`, `steps_noyau.py`, `steps_observabilite.py` (Modify) : les étapes, et les fonctions qui tirent un numéro d'objet de sa clé (elles lisent la liste des objets au lieu de calculer `ord(lettre)`).
- `tests/scenarios/en_attente.txt` (Modify) : S11 à S13 en attente.

#### 8 septdecies (amendement 2). Action : les ressources (pull request de fonctionnalité)

- `src/fourx/schema/market.py` (Modify) : `ItemKind` ; `Item` gagne `kind`, `base_price`, les réglages par ressource du point 1, et perd `base_prices` et `start_stock` ; le prix de base d'une station par coefficient (ADR 0013 : le calcul reste ici).
- `src/fourx/core/tunables.py` (Modify) : les réglages nouveaux ; la validation : ressources avant modules, `systems_min` au moins égal au nombre de gisements, `stations_trading` au plus `stations_min`, `traded_per_station` au plus le nombre de ressources tirées, le prix le plus bas toujours positif.
- `src/fourx/core/tunables.toml` (Modify) : les 14 ressources, aux valeurs du prototype.
- `src/fourx/core/state.py` (Modify) : `Station.traded` et `Station.price_coefficients_bp`, publics.
- `src/fourx/core/world.py` (Modify) : les tirages du point 3, chacun avec son motif.
- `src/fourx/core/step.py` (Modify) : consommation des seuls objets consommés ; reconstitution par ressource.
- `src/fourx/core/market/ladder.py` (Modify) : l'échelle des seuls objets échangés, au prix par coefficient.
- `src/fourx/core/observe.py`, `src/fourx/schema/observation.py` (Modify) : les objets échangés, les coefficients, la sorte des objets.
- `src/fourx/policies/hauler.py`, `gain.py`, `geometry.py`, `scripted_miner.py`, `roles.py` (Modify) : le choix parmi les ressources, et les stations qui les échangent.
- `src/fourx/clients/texts.py` (Modify) : `minerai()` lit la clé dans la liste des objets, au lieu de la construire.
- `src/fourx/clients/textual_app.py` (Modify) : le choix du minerai loin d'un gisement parcourt les ressources de la liste (aujourd'hui `MINERAIS = 2`).
- `src/fourx/clients/market_view.py`, `system_view.py`, `units.py`, `palette.py`, `price_history.py` (Modify) : le marché groupé par sorte ; l'icône de chaque sorte (un seul module contient les icônes) ; les gisements d'un système.
- `src/fourx/tools/essai.py`, `generated_game.py`, `metrics.py`, `ranges.py` (Modify) : la situation `ressources` ; les métriques et fourchettes par objet.
- `tests/core/test_tunables.py`, `test_step.py`, `tests/schema/test_market.py`, `tests/proprietes/test_proprietes.py`, `tests/proprietes/test_marche.py`, `tests/policies/*`, `tests/clients/*`, `tests/tools/test_essai.py`, `test_generated_game.py`, `test_metrics.py`, `test_ranges.py` (Modify) : les tests de chaque changement ; les clés `ore_1` et `ore_2`.
- `tests/references/rules-<n>/` (Create) : empreintes régénérées ; `rules_version` + 1.
- `tests/scenarios/en_attente.txt` (Modify) : S11 à S13 retirés.
- `docs/interface/charte.md` (Modify) : les icônes des sortes, le marché groupé ; captures régénérées.

### Palier 3 octies (amendement 2) : lot C, les modules

#### 8 octodecies (amendement 2). Action : les scénarios du lot C, en attente (pull request de scénarios)

- `tests/scenarios/noyau.feature` (Modify) :
  - S14 : à quai, `FitModule` monte un module du hangar, et `UnfitModule` l'y range ; refus : hors quai (`NOT_AT_STATION`), objet qui n'est pas un module (`NOT_A_MODULE`), aucun module au hangar (`QUANTITY_EXCEEDS_HANGAR`), deux emplacements pleins (`NO_FREE_SLOT`), module non monté (`MODULE_NOT_FITTED`) ;
  - S15 : sans module de gaz, `Mine` sur un gisement de gaz est refusé (`NO_MODULE_FOR_RESOURCE`) ; un module de gaz extrait une unité tous les deux ticks ; deux modules de minerai en extraient deux par tick ;
  - S16 : un vaisseau créé porte un `module_mine_ore`, émis comme dotation ; la conservation des biens tient avec les modules montés ; `CreateCharacter` ne porte aucun choix de module.
- `tests/scenarios/marche.feature` (Modify) : S8 (précisé) : la partie jouée par les seuls PNJ contient au moins un `FitModule` et un `UnfitModule` acceptés.
- `tests/scenarios/steps/steps_noyau.py`, `steps_marche.py` (Modify) : leurs étapes.
- `tests/scenarios/en_attente.txt` (Modify) : S14 à S16 en attente.

#### 8 novodecies (amendement 2). Action : les modules (pull request de fonctionnalité)

- `src/fourx/schema/orders.py` (Modify) : `FitModule`, `UnfitModule` ; `CreateCharacter` inchangé.
- `src/fourx/schema/events.py`, `src/fourx/schema/results.py` (Modify) : `ModuleFitted`, `ModuleUnfitted` (privés) ; les quatre refus.
- `src/fourx/schema/market.py` (Modify) : les champs de module (`extracts`, `mining_period`) ; le nombre d'unités extraites par un équipement.
- `src/fourx/schema/ledger.py` (Modify) : si la dotation d'objets demande un motif distinct de `STARTING_GRANT`, il s'ajoute ici.
- `src/fourx/core/tunables.py`, `tunables.toml` (Modify) : `module_slots` remplace `mining_rate` ; les 3 modules ; les réglages des rôles et du changeur.
- `src/fourx/core/state.py` (Modify) : `Ship.module_ids`, privé.
- `src/fourx/core/step.py` (Modify) : les contrôles et l'application des montages (point 3) ; le minage par module ; à la création d'un vaisseau, le module de départ ; à la création d'un PNJ, le tirage de son rôle (motif `npc_role`) et sa dotation de modules.
- `src/fourx/core/observe.py`, `src/fourx/schema/observation.py` (Modify) : les modules montés, privés ; les réglages de module, publics.
- `src/fourx/tools/invariants.py` (Modify) : l'invariant 3 avec les dotations et les modules montés.
- `src/fourx/policies/scripted_miner.py`, `roles.py` (Modify) : un mineur lit son équipement et ne vise que ce qu'il extrait.
- `src/fourx/policies/switcher.py` (Create) : le changeur de module (point 6).
- `src/fourx/clients/npc_host.py` (Modify) : lance le changeur.
- `src/fourx/clients/equipment_view.py` (Create) : les cadres du service Équipement.
- `src/fourx/clients/station_view.py`, `layout.py`, `textual_app.py`, `texts.py`, `current.py` (Modify) : le troisième service, ses touches selon la charte, le refus d'un minage sans module.
- `src/fourx/clients/frames.py`, `hangar_view.py` (Modify) : la jauge de la soute, dans le cadre du vaisseau et le service Hangar et soute.
- `src/fourx/clients/model.py` (Modify) : l'envoi de `FitModule` et `UnfitModule` (circuit complet, puisqu'il compose des ordres).
- `src/fourx/tools/essai.py` (Modify) : la situation `equipement`.
- `tests/core/test_step.py`, `tests/core/test_market_hangar.py`, `tests/schema/test_schema.py`, `tests/policies/test_scripted_miner.py`, `tests/policies/test_switcher.py` (Create), `tests/clients/test_equipment_view.py` (Create), `tests/clients/test_textual_app.py`, `tests/tools/test_invariants.py`, `tests/tools/test_essai.py` (Modify) : les tests de chaque changement.
- `tests/references/rules-<n>/` (Create) : empreintes régénérées ; `rules_version` + 1.
- `tests/scenarios/en_attente.txt` (Modify) : S14 à S16 retirés.
- `docs/interface/charte.md` (Modify) : le service Équipement et la jauge de la soute ; leurs captures.

### Verification Plan (amendement 2)

- **À chaque pull request :** les contrôles obligatoires, dont `rejeu` (deux valeurs de `PYTHONHASHSEED`), `panneau`, `mutation` et `termes-interdits`. Le lien du contrôle est cité dans la description.
- **Point 8 duodecies :** aucune empreinte de référence ne change ; c'est la preuve que l'observation en deux parties ne change rien.
- **À chaque lot :** la mesure de stabilité (aucune file pleine plus de 25 % du temps) sur trois graines, et la durée des contrôles `rejeu` et `panneau`, données dans la description ; l'essai du propriétaire avec `make essai NOM=<situation du lot>`, avant le lot suivant.
- **À la fin du lot C :** le critère de sortie de J1 (objectif 10), par une partie du propriétaire.
