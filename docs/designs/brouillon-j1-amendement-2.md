# J1, amendement 2 : un monde plus riche, des ressources et des modules

*   **Auteur :** Thomas
*   **Statut :** Draft
*   **Date :** 2026-12-22
*   **Document amendé :** [niveau-2-j1-commerce.md](./niveau-2-j1-commerce.md), approuvé le 2026-12-04 ; amendement 1 approuvé le 2026-12-10. À la fin de la rédaction, ce texte y est inséré selon la convention des amendements : un objectif ou un point nouveau prend la marque « (amendement 2) », un passage changé la marque « (amendement 2, précisé) ». Ce fichier de brouillon est alors retiré.
*   **Prototype :** branche locale `essai-monde-riche` (commit 3de3c3c, jamais poussée), essayée par le propriétaire le 2026-12-20 (ADR 0017).
*   **ADR liée :** 0019, la taille du monde et les ressources (à proposer ; elle remplace les fourchettes de l'ADR 0004 et modifie le CUJ 1 du niveau 1).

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
| On ne voit pas le volume de la soute. Le propriétaire ne veut pas une animation de soute qui se remplit, mais un aperçu du volume. | Une jauge de la soute, par le circuit allégé de l'ADR 0018 : le volume et la capacité de la soute sont déjà dans l'observation. Hors de cet amendement. |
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
27. **(amendement 2) Le joueur comprend ses modules (lot C).** À quai, le service Équipement montre ce que porte le vaisseau, les modules de son hangar, et pour chacun ce qu'il permet de miner et à quel rythme.
    *Vérification :* essai du propriétaire.
28. **(amendement 2) Chaque mécanique nouvelle a son PNJ (ADR 0014, lots A à C).** Les mineurs sont équipés selon leur rôle (minerai, gaz ou plasma) et ne minent que ce que leur module permet. Les transporteurs échangent les nouvelles ressources. Au moins un PNJ monte et démonte un module.
    *Vérification :* scénario d'une partie sans écran où ne jouent que des PNJ ; chaque ordre nouveau y est envoyé et accepté au moins une fois.
29. **(amendement 2) Le rejeu tient en CI (lot B).** La partie générée de référence (100 000 ticks) est rejouée dans la limite de temps d'une tâche de CI, sur le monde plus grand.
    *Vérification :* durée du contrôle `rejeu` et du contrôle `panneau` sur la pull request du lot B.
30. **(amendement 2) Chaque lot est essayé avant le suivant.** Le propriétaire essaie chaque lot avec `make essai` et une situation d'essai du lot ; ses retours se corrigent dans le lot (ADR 0017).
    *Vérification :* la description de chaque pull request de fonctionnalité donne la commande `make essai` du lot.

**(amendement 2)** Le critère de sortie de J1 (objectif 11) ne change pas : il se juge sur le monde du lot C.

## Non-Goals

**Ajoutés par l'amendement 2 :**

*   **Le loyer du hangar et le « retrait seulement ».** Décidés le 2026-12-10, ils restent hors de J1. Le hangar reste gratuit et sans limite.
*   **La fabrication des modules** (J2). Une fois vendus, les modules du stock de départ ne reviennent pas, sauf revente par un acteur.
*   **D'autres modules que ceux d'extraction.** Un module de soute ou de vitesse attendra un jalon qui en a besoin.
*   **L'onglet Vaisseau et la construction du vaisseau.** Le service Équipement à quai suffit à monter et démonter un module.
*   **La jauge de la soute,** et les autres changements d'interface relevés à l'essai : ils passent par le circuit allégé (ADR 0018).
*   **Plusieurs stations dans un même système.**
*   **Les noms des ressources et des modules** (U1). Les clés restent neutres.

## Open Questions

Trois questions ont été tranchées par le propriétaire le 2026-12-22 :
1. **L'ordre des lots :** le lot B, puis le lot A, puis le lot C. Le prototype place au plus un gisement par système, et les 37 gisements ne tiennent pas sur 8 à 12 systèmes.
2. **Les PNJ et les modules :** les mineurs partent équipés selon leur rôle, et un PNJ changeur monte et démonte ses modules (Technical Plan, point 6).
3. **Le temps du rejeu :** l'observation se construit en deux parties (Technical Plan, point 5).

Reste à mesurer, à chaque lot : **la stabilité de l'économie avec 4 à 6 stations.** La simulation du 2026-12-10 portait sur 12 stations. Avec moins de stations, chaque file reçoit plus de vendeurs : la règle « une file n'est pas pleine plus de 25 % du temps » (objectif 9) est à remesurer (Technical Plan, point 8).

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
- **Lot C, mineurs équipés selon leur rôle.** Chaque mineur a un rôle tiré à sa création : un sur cinq mine le gaz, un le plasma, les autres le minerai. Sa dotation de départ, réglage de développement comme `npc_start_money`, remplace le module de minerai par celui de son rôle, émis avec le motif `STARTING_GRANT`. Un mineur ne vise que les gisements que son module extrait, et vend dans les stations qui les échangent.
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

### 8. Les versions et les fourchettes (amendement 2, précisé)

- Chaque lot augmente `rules_version` et régénère les empreintes de référence, avec l'outil fixé au niveau 2 de M1.
- Les fourchettes et l'indice de prix de la page d'accueil (M2) sont recalculés sur la partie de référence de chaque lot.
- La règle de stabilité (objectif 9 : aucune file pleine plus de 25 % du temps) est remesurée à chaque lot, sur trois graines. La simulation du 2026-12-10 portait sur 12 stations : avec 4 à 6, chaque file reçoit plus de vendeurs. Si la règle n'est plus tenue, le lot règle `consumption_bp` et les stocks de départ avant sa fusion.
- Chaque lot ajoute sa situation d'essai : `monde` (lot B), `ressources` (lot A), `equipement` (lot C).

### 9. Les ADR (amendement 2)

- **ADR 0019, la taille du monde et les ressources** (lot B) : elle remplace les fourchettes de l'ADR 0004. Elle reprend l'ébauche du 2026-12-10, avec 4 à 6 stations au lieu de 11 à 13, et 22 à 26 PNJ. Elle modifie le CUJ 1 du niveau 1, les deux premières puces de « Given ». Condition de révision : la carte devient illisible sur un terminal de 120 × 36, ou la partie de référence dépasse la limite d'une tâche de CI.
- Aucune autre ADR. Le module de départ et la dotation des PNJ suivent l'ADR 0015 (motif d'émission) ; le changeur applique l'ADR 0014.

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
