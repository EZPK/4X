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

1. **L'ordre des lots.** Le lot A tire 37 gisements sur 8 à 12 systèmes : plusieurs gisements par système, une carte chargée pendant un lot. Faire le lot B d'abord éviterait cet état, mais l'essai du lot B n'aurait alors que deux minerais à montrer.
2. **Ce que joue un PNJ avec `FitModule` et `UnfitModule`.** Le prototype équipe les PNJ dès la création du monde : aucun PNJ n'envoie ces ordres. L'ADR 0014 demande qu'un PNJ joue chaque mécanique. Faut-il un PNJ qui change de module (par exemple, un mineur qui passe au gaz quand le prix du gaz monte), ou des PNJ qui partent sans module et achètent le leur ?
3. **La stabilité de l'économie avec 4 à 6 stations.** La simulation du 2026-12-10 portait sur 12 stations. Avec moins de stations, chaque file reçoit plus de PNJ : la règle « une file n'est pas pleine plus de 25 % du temps » (objectif 9) est à remesurer.
4. **Le temps du rejeu.** La mesure du 2026-12-10 (7,4 min pour 100 000 ticks avec 61 systèmes et 30 PNJ) supposait l'observation construite en deux parties, publique puis privée. Le prototype utilise des caches dans `observe` et dans les politiques. Lequel garder, et la mesure tient-elle avec 22 à 26 PNJ ?
