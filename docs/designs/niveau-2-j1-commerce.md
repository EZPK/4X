# J1 : le marché des stations (document de niveau 2)

*   **Auteur :** Thomas
*   **Statut :** Approved ; amendement 1 approuvé le 2026-12-10 ; amendement 2 approuvé le 2026-12-23
*   **Date :** 2026-12-04 ; corrigé après la revue EGM et approuvé le même jour ([rapport](../revues/2026-12-04-niveau-2-j1-commerce/consolidated_review_report.md)) ; amendement 1 rédigé le 2026-12-10, après la partie d'essai du 2026-12-09, et approuvé le même jour ; amendement 2 rédigé le 2026-12-22, après l'essai du prototype `essai-monde-riche` du 2026-12-20, et approuvé le 2026-12-23
*   **Niveau 1 :** [architecture-niveau-1.md](./architecture-niveau-1.md) (§1, §2, §4, §11 ligne J1 ; amendement 1 : Goals, principe 4 ; §1, contenu de `schema` ; §4, invariant 3 et types de comptes ; §11, voie jeu ; amendement 2 : CUJ 1 ; §4, invariant 3). Il fait foi en cas d'écart.
*   **Jalons précédents :** [M1](./niveau-2-m1-noyau.md) (le noyau et l'écran) et [M2](./niveau-2-m2-observabilite.md) (les métriques).
*   **ADR liées, acceptées le 2026-12-04 :** [0011](../adr/0011-conservation-des-biens.md), la conservation des biens ; [0012](../adr/0012-courbes-en-braille-et-icones.md), les courbes et les icônes ; [0013](../adr/0013-calcul-du-prix-dans-schema.md), la place du calcul du prix.
*   **ADR liées à l'amendement 1, acceptées le 2026-12-10 :** [0014](../adr/0014-chaque-mecanique-avec-son-pnj.md), chaque mécanique arrive avec un PNJ qui la joue ; [0015](../adr/0015-conservation-des-ordres-et-calculs-du-marche.md), la conservation des ordres et les calculs du marché ; [0016](../adr/0016-jalons-de-jeu-j2-a-j4.md), les jalons de jeu J2 à J4.
*   **ADR liée à l'amendement 2, acceptée le 2026-12-23 :** [0019](../adr/0019-taille-du-monde-ressources-et-modules.md), la taille du monde, les ressources et les modules ; elle remplace les fourchettes de l'ADR 0004, et modifie le CUJ 1 et l'invariant 3 du niveau 1.
*   **Amendements :** amendement 1 du 2026-12-10 (un marché à files d'ordres, des hangars, l'amarrage, un PNJ transporteur et un écran de station), voir « Amendements » ci-dessous ; amendement 2 du 2026-12-22 (un monde plus grand, 14 ressources, le marché propre à chaque station et les modules, livrés en trois lots). Maquettes validées par le propriétaire le 2026-12-10 : [carte](./maquettes/carte-j1a1.png), [marché à quai](./maquettes/station-marche-j1a1.png), [hangar et soute](./maquettes/station-hangar-j1a1.png), [marché de loin](./maquettes/marche-j1a1.png), [couleurs et icônes](./maquettes/couleurs-j1a1.png).

**Amendements.** Un amendement ne renumérote jamais les passages existants. Un point inséré entre deux points existants prend le numéro du point qui le précède, suivi de « bis », « ter »… (2 bis ; 8 bis à 8 nonies) ; une alternative nouvelle prend une lettre, à la suite des lettres existantes (J à Z pour l'amendement 1, AA à AO pour l'amendement 2). Un palier inséré suit la même règle (paliers 3 bis à 3 quater, puis 3 quinquies à 3 octies). L'en-tête et ce paragraphe sont modifiés sans marque, et figurent dans le tableau des amendements. La convention est celle du [niveau 2 de M2](./niveau-2-m2-observabilite.md) :
- **Préséance.** En cas de conflit dans ce document, un passage ajouté ou précisé par l'amendement N l'emporte sur le texte d'origine, et un amendement plus récent l'emporte sur un plus ancien.
- **Marques :** « (amendement N) » : passage ajouté ; « (amendement N, précisé) » : le passage d'origine reste vrai, sauf ce que l'amendement remplace explicitement, et l'amendement le complète à la suite ; « **Ajoutés par l'amendement N :** » : éléments ajoutés à la suite d'une liste ou d'un tableau d'origine ; « **Risques ajoutés par l'amendement N :** » : tableau de risques ajouté à la suite du tableau d'origine. Une marque placée en tête d'un paragraphe, d'une puce, d'un objectif ou d'une section couvre tout ce qu'elle ouvre.
- **Scénarios.** L'amendement 1 réécrit `marche.feature` : ses scénarios S1 à S9 remplacent S1 à S7 de J1. Un renvoi à S1 à S7 dans le texte d'origine vise l'ancienne version. L'amendement 2 ajoute S10 à S16, et précise S8 et S9 : S10 au lot B ; S11 à S13, S8 précisé (deux sortes vendues) et S9 précisé au lot A ; S14 à S16 et S8 précisé (montage et démontage) au lot C.

| N | Date | Objet | Passages touchés | Revue |
| :-- | :-- | :-- | :-- | :-- |
| 1 | 2026-12-10 ; approuvé le même jour | un marché à files d'ordres, à la suite de la partie d'essai du 2026-12-09 (critère de sortie non atteint) ; périmètre réduit après la revue EGM du même jour | en-tête ; Overview ; The Problem ; objectifs 1 à 3, 5 à 10 et 12 à 21 ; Non-Goals ; Open Questions ; CUJ A à D ; Technical Plan, points 1 à 9 ; Risks & Mitigations ; alternatives J à Z ; plan détaillé, préface, interfaces, paliers 3 bis à 3 quater (points 8 bis à 8 nonies), point 9 | [revue EGM du 2026-12-10](../revues/2026-12-10-niveau-2-j1-commerce-amendement-1/consolidated_review_report.md), sur le périmètre complet (non prêt) ; [seconde passe de l'étape 9](../revues/2026-12-10-niveau-2-j1-commerce-amendement-1/implementation_readiness_report_passe_2.md) sur le périmètre réduit, [résolue](../revues/2026-12-10-niveau-2-j1-commerce-amendement-1/goldfish_review_report.md) |
| 2 | 2026-12-22 ; approuvé le 2026-12-23 | un monde plus grand, des ressources et des modules, d'après le prototype `essai-monde-riche` essayé le 2026-12-20 ; livré en trois lots | en-tête ; Overview ; The Problem ; objectifs 22 à 30 ; Non-Goals ; Open Questions ; CUJ C, CUJ E ; Technical Plan, points 1 à 9 ; Risks & Mitigations ; alternatives AA à AO ; plan détaillé, préface, interfaces, paliers 3 quinquies à 3 octies (points 8 decies à 8 novodecies), point 9 | revue EGM des 2026-12-22 et 2026-12-23, étapes 5 à 9, avec leurs secondes passes quand il y en a eu ([zoom arrière](../revues/2026-12-22-niveau-2-j1-commerce-amendement-2/zoom_out_report_passe_2.md), [compréhension](../revues/2026-12-22-niveau-2-j1-commerce-amendement-2/comprehension_report_passe_2.md), [critique](../revues/2026-12-22-niveau-2-j1-commerce-amendement-2/critic_report.md), [résolution](../revues/2026-12-22-niveau-2-j1-commerce-amendement-2/goldfish_review_report.md), [zoom arrière intermédiaire](../revues/2026-12-22-niveau-2-j1-commerce-amendement-2/intermediate_zoom_out_report_passe_2.md), [préparation à l'implémentation](../revues/2026-12-22-niveau-2-j1-commerce-amendement-2/implementation_readiness_report_passe_2.md), [résolution de l'étape 9](../revues/2026-12-22-niveau-2-j1-commerce-amendement-2/goldfish_review_report_etape_9.md)) ; fusionnée par la pull request 112 |

--------------------------------------------------------------------------------

## Overview

J1 donne un enjeu à la vente. Les prix des stations suivent l'offre et la demande. Le joueur peut acheter et vendre, chercher un objet sur le marché, comparer les stations, et choisir ce qu'il garde en soute.

J1 pose aussi la base du reste de l'économie : une seule liste décrit tous les objets échangeables. Les jalons suivants y ajouteront ce que les joueurs fabriquent.

**Vocabulaire :**
- Un *objet* est tout ce qui se transporte et s'échange. Les seuls objets de J1 sont les deux minerais actuels. La *conservation des biens* porte sur ces objets.
- La *liste des objets* est l'endroit unique où ils sont décrits.
- La *fenêtre d'analyse* est un écran ouvert par-dessus le marché. Elle n'a pas de rapport avec la fenêtre de 10 000 ticks des métriques.

**Place de J1 dans la feuille de route.** Le propriétaire a accepté le 2026-12-04 une suite en trois jalons : J2 (fabrication, échanges entre joueurs et PNJ), J3 (pirates) et J4 (entreprises et bourse). Ils reprennent une partie de ce que le niveau 1 prévoit à M6. Une ADR l'inscrira dans le niveau 1 avant J2.

### L'amendement 1 (amendement 1)

L'amendement 1 remplace le prix unique de chaque station par un marché à files d'ordres, sur le modèle d'EVE Online :
- **les files :** pour chaque objet et chaque station, une file d'ordres d'achat et une file d'ordres de vente. L'ordre d'achat le plus haut est en tête des acheteurs, l'ordre de vente le plus bas en tête des vendeurs. Un ordre dont le prix atteint celui d'un ordre opposé s'exécute ;
- **les participants :** les stations y présentent leurs propres offres, tirées de leur stock. Les joueurs et les PNJ y placent leurs ordres ;
- **les lieux :** chaque objet est quelque part : en soute, dans un hangar de station, ou bloqué dans un ordre de vente. Les files se voient de partout ; un ordre se passe à quai, c'est-à-dire amarré à la station.

L'écran change en conséquence : un écran de station quand on est à quai, une carte où les stations se repèrent d'un coup d'œil, et une barre qui met en avant les actions possibles.

L'amendement applique aussi l'ADR 0014 : chaque mécanique nouvelle (les ordres, le hangar, l'amarrage) arrive avec un PNJ qui la joue. Un PNJ transporteur, la politique `hauler`, place des ordres en face du joueur.

Le monde ne change pas : 8 à 12 systèmes, deux minerais, 2 à 3 stations, 3 à 5 PNJ (ADR 0004 ; **(amendement 2, précisé)** l'amendement 2 agrandit le monde, ADR 0019). Le propriétaire a décidé le 2026-12-10, après la revue EGM, de garder pour un amendement suivant les 14 ressources, le monde d'une soixantaine de systèmes, les modules d'extraction et le loyer du hangar : chaque étape aura sa partie d'essai, et une partie d'essai qui échoue désignera une cause.

**Vocabulaire nouveau :**
- Un *ordre de marché* est l'ordre `PlaceOrder` : une offre d'acheter ou de vendre une quantité d'un objet, à un prix limite, dans une station. Ce qui n'est pas exécuté tout de suite reste dans sa *file* jusqu'à son exécution, son annulation ou son expiration. « Ordre » seul garde son sens du glossaire : un message d'un acteur.
- Le *carnet* d'un objet dans une station est l'ensemble de ses deux files.
- L'*échelle* d'une station est l'ensemble des offres qu'elle présente dans un carnet, tirées de son stock (Technical Plan, point 2 bis).
- Le *hangar* est ce qu'un acteur possède dans une station, hors de sa soute.
- Être *à quai*, c'est être amarré à une station (Technical Plan, point 3).

**Place de J1 dans la feuille de route (amendement 1, précisé).** Le 2026-12-10, le propriétaire a décidé que J1 absorbe les échanges entre joueurs et PNJ. J2 ne garde que la fabrication. J3 (pirates) et J4 (entreprises et bourse) ne changent pas. L'ADR 0016 l'inscrit dans le niveau 1. Le lore et les noms restent dans U1 (ADR 0010).

### L'amendement 2 (amendement 2)

L'amendement 2 donne au marché de l'amendement 1 plus d'objets à échanger, et des stations plus éloignées :
- **un monde plus grand :** 55 à 65 systèmes au lieu de 8 à 12, et 4 à 6 stations au lieu de 2 à 3 ;
- **14 ressources au lieu de 2 :** 10 minerais, 3 gaz et un plasma rare. Elles portent des clés neutres (`ore_1`…, `gas_1`…, `plasma_1`) ; leurs noms viendront de la voie univers (U1) ;
- **un marché propre à chaque station :** chaque station échange une partie des ressources, à ses propres prix ;
- **les modules :** un vaisseau porte des modules, qu'on monte et démonte à quai. Un module d'extraction détermine ce que le vaisseau peut miner, et à quel rythme. Les modules viennent du stock de départ des stations, et se vendent dans les files comme les autres objets ;
- **des PNJ équipés selon leur métier,** qui jouent chaque mécanique nouvelle (ADR 0014).

**Une livraison en petits lots.** L'amendement 1 s'est livré d'un bloc, avec une seule partie d'essai à la fin (alternative L, rejetée le 2026-12-10 ; périmètre réduit le même jour). L'amendement 2 se livre en trois lots. Chacun a sa pull request de scénarios, sa pull request de fonctionnalité, sa version des règles et son essai par le propriétaire (`make essai`), avant que le lot suivant commence. Les lots se livrent dans l'ordre B, A, C (décision du propriétaire du 2026-12-22) ; leurs lettres suivent l'ordre de rédaction, pas celui de livraison :
1. **Lot B, la taille du monde :** 55 à 65 systèmes, 4 à 6 stations, plus de PNJ, et ce qu'il faut pour que le rejeu tienne en CI. L'ADR 0019 est acceptée avant ce lot.
2. **Lot A, les ressources :** les 14 ressources, leurs sortes, leurs gisements, et le marché propre à chaque station, sur le monde du lot B. Sans module, tout vaisseau mine les minerais et les gaz ; le gisement de plasma n'arrive qu'au lot C.
3. **Lot C, les modules :** les emplacements, le montage et le démontage à quai, le minage par module, le stock de départ de modules des stations, les PNJ équipés, et le service Équipement à quai.

**Vocabulaire nouveau,** à ajouter au glossaire avec l'amendement :
- la *sorte* d'un objet est `ore`, `gas`, `plasma` ou `module`. Une *ressource* est un objet qu'on extrait d'un gisement : un minerai, un gaz ou un plasma ; sa sorte dit quel module l'extrait ;
- un *module* est un objet qu'un vaisseau porte dans un *emplacement* ; un vaisseau a `module_slots` emplacements. Un *module d'extraction* permet de miner une sorte de ressource ;
- une *dotation d'objets* est un objet donné à la création d'un vaisseau ou d'un PNJ, tracé par l'événement `ItemGranted`. Elle se distingue de la *dotation des PNJ* du glossaire, qui est de l'argent (`npc_start_money`, motif `STARTING_GRANT`) ;
- le *métier* d'un PNJ (transporteur, changeur, mineur de minerai, de gaz ou de plasma) fixe sa politique et sa dotation d'objets ; il dépend de la *position* du PNJ dans l'ordre de création. C'est le terme « métier » du glossaire (décision du propriétaire du 2026-12-23), appliqué aux PNJ ; les identifiants de code gardent le mot anglais `role` ;
- le *changeur* est le PNJ qui change de modules selon les prix (`switcher_count`, Technical Plan, point 6) ;
- l'*équipement* d'un vaisseau est la liste de ses modules montés ;
- les *objets échangés* d'une station sont les objets pour lesquels elle présente une échelle. Son *coefficient de prix* multiplie, pour chacun, le prix de base de l'objet.

## The Problem

**Choisir quoi vendre, et où, n'a pas d'enjeu.** Les prix d'une station ne changent jamais. Une fois ces prix lus, la réponse est la même toute la partie. Dans la partie générée du 2026-12-04 (graine 1, 100 000 ticks), les 159 ventes des PNJ portent toutes sur le même minerai.

**Le joueur n'a pas les informations pour décider.** Le propriétaire a trouvé « très difficile de savoir où aller vendre » (2026-11-22). La soute n'est qu'une barre de remplissage, et la touche `v` vend tout. Le cadre « Prochaine étape » désigne la station où vendre, alors que le propriétaire veut que le joueur la trouve seul (2026-11-25).

**Le code ne connaît que des minerais.** Un carburant ou une pièce de vaisseau n'y a pas sa place, alors que la mécanique principale du jeu sera de fabriquer des objets et de se les échanger.

### Les constats de la partie d'essai (amendement 1)

**Le critère de sortie de J1 n'est pas atteint.** Le 2026-12-09, après une partie de 20 000 ticks sur le code des points 1 à 8, le propriétaire a dit ne pas savoir facilement où vendre. Ses constats :

- **Les prix sont mal présentés.** « L'information n'était pas claire » ; la présentation des ventes est « pas terrible ». L'achat-revente entre stations est « verbeux » et « pas clair ».
- **Les stations sont dures à trouver,** sur la carte, et on ne voit pas ce qu'on peut y faire.
- **Les actions ne se voient pas.** Rien n'attire l'œil pour dire qu'une action est possible, comment la valider, comment l'annuler.
- **Le marché est au mauvais endroit.** Il est dans une fenêtre de l'onglet Marché ; le propriétaire l'aurait mis dans l'écran principal, ou dans un écran propre à la station où l'on est.

**Le prix unique cache ce qui se passe.** Chaque station affiche un prix par objet, calculé à partir de son stock. Le joueur voit le résultat, pas les acheteurs et les vendeurs qui le produisent. Le propriétaire juge qu'un marché à files d'ordres, où l'on voit qui achète et qui vend, et à quel prix, est plus clair.

**Le joueur est seul en face des stations.** Les PNJ mineurs vendent, mais aucun PNJ n'achète ni ne revend.

Chaque mécanique de l'amendement répond à l'un de ces constats :

| Mécanique | Constat |
| :-- | :-- |
| files d'ordres et carnets visibles (points 2 bis, 3, 5) | prix mal présentés ; prix unique |
| écran de station, marché à quai (point 7) | marché au mauvais endroit |
| carte à losanges, cadre du système (point 7) | stations dures à trouver |
| barre des actions (point 7) | actions invisibles |
| hangar et amarrage (points 3, 5 bis) | prix mal présentés : un achat-revente lisible demande de savoir où sont les objets et où l'on est |
| transporteur (point 6) | joueur seul en face des stations |
| frais, durées, expiration (point 3) | décision du propriétaire du 2026-12-10 : sans eux, des ordres oubliés s'accumulent et rien ne freine les changements de prix incessants |

### Les constats de l'amendement 2 (amendement 2)

**Le marché n'a presque rien à échanger.** Il n'y a que deux minerais, et chaque station les échange tous les deux. Le transporteur PNJ n'a que l'achat-revente de deux minerais à faire. Le propriétaire a jugé cet achat-revente peu clair dès la partie du 2026-12-09, et le carnet l'a rendu plus lisible, pas plus utile.

**Le monde est trop petit pour que la distance compte.** Avec 8 à 12 systèmes, toutes les stations sont à quelques sauts. Choisir où vendre se réduit à comparer deux ou trois prix proches.

**Le vaisseau n'a aucun choix d'équipement.** Tous les vaisseaux sont identiques et minent tout. Il n'y a rien à acheter pour soi, et rien qui distingue un mineur de gaz d'un mineur de minerai.

**Le monde plus grand, les 14 ressources et les modules ont été décidés le 2026-12-10, puis retirés de l'amendement 1** pour en réduire le périmètre (décision du propriétaire après la revue EGM du même jour). L'amendement 1 les renvoyait à un amendement suivant, avec sa propre partie d'essai : c'est celui-ci.

#### Retours de l'essai (amendement 2)

Le propriétaire a essayé le prototype `essai-monde-riche` le 2026-12-20, avec `make essai`. Ses retours, et les décisions prises :

| Retour | Décision |
| :-- | :-- |
| Trop de stations : l'ébauche d'ADR du 2026-12-10 en prévoyait 11 à 13. | 4 à 6 stations (question posée le 2026-12-20, réponse du propriétaire). |
| Les PNJ minent tous les minerais. | Les PNJ mineurs sont équipés selon leur métier et ne minent que ce que leur module permet (lot C). |
| On ne voit pas le volume de la soute. Le propriétaire ne veut pas une animation de soute qui se remplit, mais un aperçu du volume. | La barre de la soute existe déjà (ligne « cargaison » du cadre du vaisseau, service Hangar et soute) : le retour porte sur sa lisibilité. Le lot C la rend plus visible (décision du propriétaire du 2026-12-22, Technical Plan, point 7). Un module monté n'occupe pas la soute (point 3). |
| Les modules ne sont pas clairs. | Le service Équipement dit, pour chaque module, ce qu'il permet de miner et à quel rythme, et ce que porte le vaisseau (lot C). |
| Un futur onglet Vaisseau, et l'interface de construction du vaisseau. | Plus tard, hors de cet amendement. |
| La carte trop serrée, l'icône du vaisseau, les stations peu visibles sur la carte, la recherche d'objets, les colonnes du hangar, le minuteur des ordres, les touches. | Changements d'interface, faits ou à faire par le circuit allégé (pull requests 108 à 111). Hors de cet amendement. |

## Goals

1. **Les prix suivent l'offre et la demande.** Dans une station, le prix d'un objet baisse quand on en livre plus qu'elle n'en consomme. Il monte dans le cas contraire.
   *Vérification :* scénario S1, et test de propriétés.
   **(amendement 1, précisé)** **Les prix suivent l'offre et la demande.** Le prix affiché d'un objet dans une station est celui de sa dernière exécution ; tant qu'il n'y en a pas eu, c'est la meilleure offre de vente de la station. L'échelle de la station est tirée de son stock : plus elle en a, plus ses prix d'achat et de vente sont bas.
   *Vérification :* scénario S1, et test de propriétés.
2. **Le joueur achète et vend.** Une station ne revend que ce qu'on lui a livré : elle ne crée aucun objet.
   *Vérification :* la conservation des biens, vérifiée à chaque tick, objet par objet.
   **(amendement 1, précisé)** **Le joueur achète et vend, par des ordres de marché.** Une station ne vend que ce qu'on lui a livré, ou son stock de départ (Technical Plan, point 1).
   *Vérification :* la conservation des biens, vérifiée à chaque tick, objet par objet, hangars et ordres en file compris (objectif 16).
3. **Aucun gain immédiat sans transport.** Acheter, puis revendre au tick suivant dans la même station, ne rapporte jamais d'argent si personne d'autre n'y échange.
   *Vérification :* test de propriétés, y compris quand la station consomme entre les deux.
   **(amendement 1, précisé)** **Aucun gain immédiat sans transport.** Acheter à une station puis lui revendre aussitôt ne rapporte jamais d'argent si personne d'autre n'y échange : son prix de vente est toujours au moins égal à son prix d'achat, et la taxe s'y ajoute.
   *Vérification :* scénario S2, et test de propriétés.
4. **Un nouvel objet s'ajoute sans toucher au code.** Une entrée dans la liste des objets suffit pour le transporter, l'acheter, le vendre, le chercher et l'afficher. Son effet particulier (faire avancer un vaisseau, par exemple) n'est pas compris.
   **(amendement 2, précisé)** L'objet doit être d'une sorte existante (`ore`, `gas`, `plasma`, `module`). Une sorte nouvelle, un carburant par exemple, demande du code (Technical Plan, point 1).
   *Vérification :* scénario S4. Le test ajoute un objet aux seuls réglages, et construit un état où une station en a en stock.
5. **Le joueur peut chercher un objet et comparer les stations :** prix, quantité disponible et durée du trajet.
   *Vérification :* scénario S5, et validation du propriétaire sur la maquette (faite), puis sur l'écran réel.
   **(amendement 1, précisé)** **Le joueur cherche un objet et compare les stations,** de partout : meilleur prix d'achat, meilleur prix de vente, quantités en tête des files, et durée du trajet.
   *Vérification :* scénario S6, et validation du propriétaire sur maquette, puis sur l'écran réel.
6. **Le joueur voit pourquoi un prix est haut ou bas.**
   *Vérification :* validation du propriétaire, comme à l'objectif 5.
   **(amendement 1, précisé)** **Le joueur voit pourquoi un prix est haut ou bas :** il voit les files, et qui y est (station, joueur, joueur IA ou PNJ).
   *Vérification :* validation du propriétaire, comme à l'objectif 5.
7. **Le joueur voit le contenu de sa soute, et choisit ce qu'il vend et ce qu'il garde.**
   *Vérification :* scénario S6, et validation du propriétaire, comme à l'objectif 5.
   **(amendement 1, précisé)** **Le joueur voit sa soute et ses hangars,** et choisit ce qu'il met en vente et ce qu'il garde.
   *Vérification :* scénario S3, et validation du propriétaire, comme à l'objectif 5.
8. **L'ordre de passage ne dépend pas du numéro du vaisseau.** Quand plusieurs vaisseaux échangent au même tick, leur ordre est tiré au sort avec le générateur à clé.
   *Vérification :* test de propriétés.
   **(amendement 1, précisé : remplace le texte d'origine)** **L'ordre de passage ne dépend pas du numéro du vaisseau.** Dans une file, la priorité va au meilleur prix ; à prix égal, l'échelle de la station passe avant les ordres des acteurs, puis le plus ancien ordre. Les ordres de marché d'un même tick sont examinés dans un ordre tiré par le générateur à clé, et leur rang dans ce tirage les départage.
   *Vérification :* scénario S1, et test de propriétés.
9. **L'économie reste stable quand les PNJ jouent seuls.** Les métriques restent dans leurs fourchettes, et aucun prix ne reste au plus bas plus de 25 % du temps.
   *Vérification :* contrôle obligatoire, sur la partie de référence (Technical Plan, point 8).
   **(amendement 1, précisé)** **L'économie reste stable quand les PNJ jouent seuls,** transporteur compris. La mesure ne change pas : les métriques restent dans leurs fourchettes, et le stock d'un objet dans une station n'est pas plein plus de 25 % du temps.
   *Vérification :* contrôle obligatoire, sur la partie de référence (Technical Plan, point 8).
10. **Critère de sortie (niveau 1, §11).** Le propriétaire joue une partie et dit savoir où vendre, et pourquoi. Aucun élément de l'écran ne désigne la station à sa place.
    *Vérification :* validation explicite du propriétaire, après au moins 20 000 ticks joués en mode développement.
   **(amendement 1, précisé)** **Critère de sortie.** Le propriétaire joue une partie et dit savoir où vendre, et pourquoi. Il dit aussi savoir passer un ordre de marché, le suivre et l'annuler. Aucun élément de l'écran ne désigne la station à sa place.
   *Vérification :* validation explicite du propriétaire, après au moins 20 000 ticks joués en mode développement.
11. **Chaque grandeur a son icône, la même dans tout le jeu :** argent, distance, durée, volume et poids. L'icône précède le nombre.
    *Vérification :* une seule fonction écrit ces icônes ; un test les refuse ailleurs dans le client.
12. **Le joueur analyse les prix dans une fenêtre ouverte par-dessus le marché :** courbes, bougies, moyenne mobile, livraisons et écart entre stations.
    *Vérification :* scénario S7. Le propriétaire a validé la fenêtre et ses courbes sur maquette ; il validera les autres outils sur l'écran réel.
   **(amendement 1, précisé)** **La fenêtre d'analyse** porte sur le prix des exécutions d'un objet dans une station, et sur les quantités échangées.
   *Vérification :* scénario S7.

13. **(amendement 1) Un marché à files d'ordres.** Un acteur place un ordre de marché : objet, quantité, prix limite, durée. Un ordre qui rencontre la file opposée s'exécute, entièrement ou en partie, au prix de l'offre déjà présente. Le reste entre dans la file. Un ordre en file s'annule à quai, et expire au bout de sa durée.
    *Vérification :* scénarios S1 et S4, et tests de propriétés sur le rapprochement.
14. **(amendement 1) Les stations sont dans les files.** Chaque station présente, pour chaque objet, son échelle d'achat et de vente, tirée de son stock (Technical Plan, point 2 bis).
    *Vérification :* test de propriétés : le total des offres de vente d'une station ne dépasse jamais son stock.
15. **(amendement 1) Les objets sont situés, et l'on est à quai pour échanger.** Chaque acteur a un hangar dans chaque station. Un objet acheté arrive dans le hangar de la station de l'ordre, même si l'acheteur est loin. Un objet mis en vente quitte la soute ou le hangar et attend dans l'ordre. On s'amarre pour placer, annuler, charger ou décharger.
    *Vérification :* scénarios S3 et S5.
16. **(amendement 1) La conservation couvre les hangars et les ordres.** Les objets bloqués dans un ordre de vente et l'argent bloqué par un ordre d'achat entrent dans les invariants de conservation (ADR 0015).
    *Vérification :* l'assertion de conservation à chaque tick, en test, et les tests de propriétés.
17. **(amendement 1) Les stations se repèrent sur la carte.** Le joueur voit d'un coup d'œil où sont les stations, où est son vaisseau, et ce que contient un système.
    *Vérification :* validation du propriétaire sur maquette (faite), puis sur l'écran réel.
18. **(amendement 1) Un écran de station.** À quai, un écran propre à la station montre ses carnets, le hangar du joueur, sa soute et ses ordres.
    *Vérification :* validation du propriétaire sur maquette (faite), puis sur l'écran réel.
19. **(amendement 1) Chaque action possible se voit.** À tout moment, l'écran montre les actions possibles, avec la touche qui valide et celle qui annule. Une action qui vient de devenir possible attire l'œil.
    *Vérification :* validation du propriétaire sur maquette (faite), puis sur l'écran réel.
20. **(amendement 1) L'écran et les règles du marché sont modulaires.** Chaque écran est décrit par une liste de cadres, qu'on ajoute, retire ou déplace sans toucher aux autres. Le rapprochement, les frais, l'expiration, le hangar et l'amarrage sont des fonctions à part, remplaçables chacune seule.
    *Vérification :* revue du code ; un test ajoute un cadre par la seule liste des cadres.
21. **(amendement 1) Chaque mécanique nouvelle a son PNJ (ADR 0014).** Le transporteur place, annule et laisse expirer des ordres de marché, charge son hangar et s'amarre. Le mineur s'amarre et vend par des ordres de marché.
    *Vérification :* scénario S8 : une partie sans écran où ne jouent que des PNJ ; chaque ordre nouveau y est envoyé et accepté au moins une fois.

22. **(amendement 2) Un monde plus grand (lot B).** La graine tire 55 à 65 systèmes reliés en un graphe connexe, et 4 à 6 stations, une au plus par système.
    *Vérification :* test de propriétés sur `world.generate`, pour un grand nombre de graines ; essai du propriétaire sur la carte.
23. **(amendement 2) 14 ressources de trois sortes (lot A).** 10 minerais, 3 gaz et un plasma. Le plasma est rare : un seul gisement, qui se reconstitue lentement et n'arrive qu'au lot C, et deux stations seulement l'échangent.
    *Vérification :* test sur les réglages ; test de propriétés sur les gisements tirés.
24. **(amendement 2) Chaque station a son marché (lot A).** Chaque station échange une partie des minerais et des gaz, tirée par la graine, avec un coefficient de prix par objet. Chaque minerai et chaque gaz est échangé par au moins une station.
    *Vérification :* test de propriétés sur `world.generate`.
25. **(amendement 2) Les modules déterminent ce qu'on mine (lot C).** Un vaisseau a des emplacements de module. À quai, on monte un module de son hangar, ou on en démonte un vers le hangar. On ne mine une sorte de ressource qu'avec le module d'extraction de cette sorte, à son rythme.
    *Vérification :* scénarios S14 à S16.
26. **(amendement 2) Les modules sont des objets comme les autres (lot C).** Ils viennent du stock de départ des stations, se vendent et s'achètent dans les files, et entrent dans la conservation des biens, montés ou non.
    *Vérification :* les invariants de conservation, l'invariant 3 dans sa version de l'ADR 0019, restent vrais sur la partie de référence ; scénario S16.
27. **(amendement 2) Le joueur comprend ses modules et sa soute (lot C).** À quai, le service Équipement montre ce que porte le vaisseau, les modules de son hangar, et pour chacun ce qu'il permet de miner et à quel rythme. La barre de la soute, qui existe déjà, se voit d'un coup d'œil, à quai comme ailleurs.
    *Vérification :* essai du propriétaire.
28. **(amendement 2) Chaque mécanique nouvelle a son PNJ (ADR 0014, lots A à C).** Les mineurs sont équipés selon leur métier (minerai, gaz ou plasma) et ne minent que ce que leur module permet. Les transporteurs échangent les nouvelles ressources. Au moins un PNJ monte et démonte un module.
    *Vérification :* scénario S8, précisé aux lots A et C : dans la partie sans écran où ne jouent que des PNJ, chaque ordre nouveau est envoyé et accepté au moins une fois, au moins deux sortes de ressources sont vendues, et aucun PNJ ne reçoit le refus `NO_MODULE_FOR_RESOURCE` ; la mesure de chaque lot compte les échanges de gaz des transporteurs.
29. **(amendement 2) Le rejeu tient en CI (lot B).** La partie générée de référence (100 000 ticks) est rejouée dans la limite de temps d'une tâche de CI, sur le monde plus grand : 10 minutes pour `panneau`, qui la joue deux fois ; la tâche `rejeu` n'a pas de limite propre (celle de GitHub, 6 heures), et sa durée est donnée dans la description de chaque lot. Le temps de `step`, d'`observe` et des politiques est mesuré avant toute optimisation.
    *Vérification :* durée de la tâche `rejeu` et de la tâche `panneau` sur la pull request de chaque lot ; au lot B, la limite de `panneau`.
30. **(amendement 2) Chaque lot est essayé avant le suivant (lots A à C).** Le propriétaire essaie chaque lot avec `make essai` et une situation d'essai du lot ; ses retours se corrigent dans le lot (ADR 0017).
    *Vérification :* la description de chaque pull request de fonctionnalité donne la commande `make essai` du lot.

**(amendement 2)** Le critère de sortie de J1 (objectif 10) ne change pas : il se juge sur le monde du lot C.

## Non-Goals

*   **La fabrication, et les échanges entre joueurs et PNJ** (J2).
*   **Les pirates et les zones dangereuses** (J3). Dans J1, l'éloignement d'une station ne joue sur ses prix que parce qu'on la livre moins.
*   **Les entreprises et la bourse** (J4), avec les indicateurs de bourse (RSI, bandes de Bollinger).
*   **De nouveaux objets dans le monde.** Seul le minage produit des objets aujourd'hui. Un carburant pourra être décrit dans la liste, mais personne ne pourra en fabriquer avant J2.
*   **Des prix connus avec retard, ou dont la consultation est payante.**
*   **L'entraînement des joueurs IA** (M4).
*   **Un effet du poids.** Le poids a son icône, mais aucun objet n'a encore de poids.
*   **L'historique des prix sur un mois et un an.** Il faut pour cela le monde en ligne (M5). Ces deux périodes sont affichées, grisées.

**(amendement 1, précisé)** Les échanges entre joueurs et PNJ entrent dans J1 ; J2 ne garde que la fabrication (ADR 0016).

**(amendement 2, précisé)** Le minage n'est plus le seul à produire des objets : le stock de départ des stations et les dotations d'objets en créent aussi, à la création du monde, d'un vaisseau ou d'un PNJ. Les 14 ressources, le monde plus grand et les modules d'extraction, renvoyés par l'amendement 1 à un amendement suivant, entrent dans J1 par l'amendement 2. Le loyer du hangar et le « retrait seulement » restent hors de J1 (ci-dessous).

**Ajoutés par l'amendement 1 :**

*   **Les 14 ressources, le monde d'une soixantaine de systèmes, les modules d'extraction, le loyer du hangar et le « retrait seulement ».** Décidés le 2026-12-10, ils passent à un amendement suivant, avec sa propre partie d'essai (décision du propriétaire, après la revue EGM du même jour).
*   **Les noms et le lore** (U1).
*   **Placer ou annuler un ordre à distance.** Les files se voient de partout ; les ordres se passent à quai.
*   **Le transport pour autrui (contrats de livraison).**
*   **Le stock de départ et la dotation des PNJ du monde en ligne.** Ce sont des réglages de développement (Technical Plan, point 1) ; leurs valeurs pour le monde en ligne appartiennent au jalon du monde en ligne.

**Ajoutés par l'amendement 2 :**

*   **Le loyer du hangar et le « retrait seulement »** (un hangar dont on ne peut plus que retirer, alternative S). Décidés le 2026-12-10, ils restent hors de J1. Le hangar reste gratuit et sans limite.
*   **La fabrication des modules** (J2). Une fois vendus, les modules du stock de départ ne se remettent en vente que si une station les rachète ou si un acteur les revend.
*   **D'autres modules que ceux d'extraction.** Un module de soute ou de vitesse attendra un jalon qui en a besoin.
*   **L'onglet Vaisseau et la construction du vaisseau.** Le service Équipement à quai suffit à monter et démonter un module.
*   **Les autres changements d'interface relevés à l'essai** (carte, recherche, hangar, touches) : ils passent par le circuit allégé (ADR 0018).
*   **Plusieurs stations dans un même système.**
*   **Les noms des ressources et des modules** (U1). Les clés restent neutres.

## Open Questions

Aucune. Les points à surveiller sont dans « Risks & Mitigations ».

**(amendement 1)** Aucune. Le sort de M6 a été tranché par le propriétaire le 2026-12-10 : M6 est retiré de la voie jeu, et son critère de sortie passe à J4 (ADR 0016, option a). Les autres décisions sont datées dans le Technical Plan et dans les alternatives J à Z.

**(amendement 2)** Quatre questions ont été tranchées par le propriétaire le 2026-12-22 :
1. **L'ordre des lots :** le lot B, puis le lot A, puis le lot C. La génération place au plus un gisement par système (Technical Plan, point 3), et les 37 gisements ne tiennent pas sur 8 à 12 systèmes.
2. **Les PNJ et les modules :** les mineurs partent équipés selon leur métier, et le changeur monte et démonte ses modules (Technical Plan, point 6).
3. **Le temps du rejeu :** le lot B mesure d'abord la durée de la tâche `panneau` en CI, dont la limite est de 10 minutes. Si elle tient en 8 minutes au plus, rien n'est optimisé. Sinon, et si `observe` prend plus de temps que `step` et que les politiques, la partie publique de l'observation, construite une fois par tick, lui est passée en paramètre facultatif. Si c'est `step` ou les politiques, ou si `panneau` dépasse encore 8 minutes après ce changement, l'agent de code s'arrête et le signale au propriétaire (Technical Plan, point 5).
4. **Le volume d'un module monté :** il n'occupe pas la soute (Technical Plan, point 3).

Reste à mesurer, à chaque lot : **la stabilité de l'économie avec 4 à 6 stations** (objectif 9, Technical Plan, point 8).

## Critical User Journeys (CUJs)

### CUJ A : choisir où vendre

*   **Given :** le joueur est dans une station, avec deux minerais en soute. La station a beaucoup du premier et manque du second.
*   **When :** il ouvre le marché, compare les stations, vend le second minerai et garde le premier.
*   **Then :** il reçoit le montant annoncé, si personne d'autre n'a échangé cet objet dans la station au même tick et si elle n'en a pas consommé. Le prix du minerai vendu baisse, et l'écran en donne la raison.

**(amendement 1, précisé)** Le joueur est amarré à la station. Il compare les carnets de l'objet dans toutes les stations, puis place un ordre de vente depuis sa soute. La part qui rencontre les ordres d'achat, échelle de la station comprise, s'exécute au prix de ces offres ; le reste entre dans la file et paie les frais de mise en file. Avant l'envoi, « Ce qui va se passer » annonce la quantité exécutée tout de suite, le prix moyen, les frais et le montant reçu, si personne d'autre n'échange cet objet dans la station au même tick.

### CUJ B : acheter ici, revendre ailleurs

*   **Given :** un objet est en stock dans une station, et nettement plus cher dans une autre.
*   **When :** le joueur l'achète, le transporte et le revend.
*   **Then :** il gagne l'écart, moins la taxe de vente (10 %) et la baisse de prix due à sa propre vente. S'il revend aussitôt sur place, il perd la taxe.

**(amendement 1, précisé)** L'achat arrive dans le hangar du joueur, dans la station de l'ordre. Il le charge par un transfert, se désamarre, voyage, s'amarre et revend. Un ordre exécuté en entier tout de suite ne paie aucun frais. S'il revend aussitôt sur place, il perd l'écart entre les offres d'achat et de vente de la station, et la taxe.

### CUJ C : ajouter un objet

*   **Given :** la liste des objets contient les deux minerais.
*   **When :** on y ajoute une entrée, sans toucher au code.
*   **Then :** l'objet apparaît dans la recherche. Dès qu'une station en a, on peut l'acheter, le transporter et le revendre.

**(amendement 1, précisé)** L'objet ajouté a un carnet dans chaque station. Dès qu'une station en a, par son stock de départ ou par une livraison, on peut l'acheter par un ordre de marché, le charger, le transporter et le revendre (scénario S9).

**(amendement 2, précisé)** La liste contient les 14 ressources et les 3 modules. L'entrée donne aussi la sorte de l'objet et ses réglages (Technical Plan, point 1). Une station ne présente son échelle que pour les objets qu'elle échange. Seuls les minerais et les gaz sont donnés d'office à une station : un objet d'une autre sorte a donc un `stations_trading` positif, au plus `stations_min` (le bas de la fourchette des stations, ADR 0019), pour qu'au moins ce nombre de stations l'échange, quelle que soit la graine. Les files de l'objet restent ouvertes dans chaque station (scénarios S11 et S12).

### CUJ D (amendement 1) : placer un ordre, le suivre, l'annuler

*   **Given :** le joueur est amarré à une station, avec un minerai en soute ; le meilleur ordre d'achat de la station est plus bas que ce qu'il espère.
*   **When :** il place un ordre de vente à un prix plus haut, pour un jour, se désamarre et part miner, puis revient, s'amarre et l'annule.
*   **Then :** tant qu'il est en file, l'ordre est dans le carnet et dans « Tes ordres ici », avec ce qui en reste. À l'annulation, les objets restants reviennent dans son hangar, et les frais sont perdus.

### CUJ E (amendement 2) : s'équiper pour miner du gaz

*   **Given :** le joueur est amarré à une station qui vend `module_mine_gas`. Son vaisseau porte le `module_mine_ore` de départ, et il a assez d'argent.
*   **When :** il achète le module par un ordre de marché ; l'achat arrive dans son hangar. Dans le service Équipement, il monte le module de gaz dans l'emplacement libre ; il se désamarre et va miner un gisement de gaz.
*   **Then :** le minage démarre, à une unité tous les deux ticks. Le module de minerai reste monté : le joueur peut encore miner du minerai. Plus tard, il peut le démonter et monter un second module de gaz, pour miner le gaz deux fois plus vite. Sans module de gaz, `Mine` sur un gisement de gaz est refusé (`NO_MODULE_FOR_RESOURCE`), et l'écran en donne la raison (scénarios S14 et S15).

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

**(amendement 1)** Le schéma devient :

```text
réglages (objets, échelle, ordres) ──► world.generate ──► état : stations, gisements, vaisseaux,
                                                                 hangars, ordres en file
                                                                       │
 ordres des acteurs ──► step ── rapprochement ◄── échelle de chaque station (tirée du stock)
 (s'amarrer, placer,     │      frais, expiration, consommation
  annuler, transférer)   ▼
                    observation : carnets de partout, ses ordres, ses hangars
                         │
          ┌──────────────┼───────────────────────┐
          ▼              ▼                       ▼
   PNJ mineurs (v4)  PNJ transporteur (v1)   écran : carte, écran de station,
                                             fenêtre d'analyse
```

**(amendement 2)** Le schéma devient celui ci-dessous. Trois choses changent :
- `world.generate` tire en plus, pour chaque station, ses objets échangés, ses coefficients de prix et son stock de départ de chaque objet ;
- les vaisseaux portent des modules, montés et démontés à quai par deux ordres nouveaux ;
- le temps du rejeu est d'abord mesuré ; si `panneau` dépasse 8 minutes et qu'`observe` prend le plus de temps, sa partie publique est construite une fois par tick et passée à chaque observation (point 5).

```text
réglages (objets et leur sorte, modules, fourchettes) ──► world.generate ──► état : stations
                                                          (objets échangés, coefficients, stocks),
                                                          gisements par ressource, vaisseaux
                                                          (modules montés), hangars, ordres
                                                                       │
 ordres des acteurs ──► step ── minage par module ; montage et démontage ; rapprochement ; ...
                        │
                        ▼
      observe_public ─── une fois par tick, si la mesure le demande ───┐
                                                                       ▼
                          observe (état, acteur, partie publique) ──► observation de l'acteur
                                                     │
               ┌───────────────────┬─────────────────┼──────────────────────┐
               ▼                   ▼                 ▼                      ▼
        PNJ mineurs, selon   changeur           PNJ transporteurs     écran : carte, marché,
        leur module                                                   service Équipement
```

### 1. La liste des objets

- `tunables.toml` décrit chaque objet : une clé (`ore_a`), un volume et un prix de base par station. Cette liste remplace `station_ore_prices`.
- Le numéro d'un objet est son rang dans la liste. Les minerais sont les premiers, et leur numéro sert aussi à miner.
- La soute a une capacité en volume. Les deux minerais ont un volume de 1 : rien ne change pour eux.
- Ajouter un objet change `rules_version`, comme tout réglage.

#### Amendement 1, précisé

- La liste des objets ne change pas : `ore_a` et `ore_b`, avec un prix de base par station.
- **Le stock de départ (décidé le 2026-12-10).** Chaque objet gagne un réglage `start_stock` : le stock de cet objet dans chaque station à la création du monde. C'est un réglage de développement, qu'on remplit avec les objets dont les essais ont besoin. Sa valeur dans `tunables.toml` reste 0, comme à J1 : une station ne vend alors que ce qu'on lui a livré. Dans le monde en ligne, les joueurs rempliront les stations, et le stock de départ se réduira à un peu de matériel de premier niveau pour lancer le serveur : cette valeur appartient au jalon du monde en ligne. Le stock de départ compte dans « stock de départ » de la conservation (ADR 0011).
- **La dotation des PNJ (décidée le 2026-12-10).** Le réglage `npc_start_money` donne à chaque PNJ, à sa création, de l'argent émis par le compte d'émission (motif `STARTING_GRANT`). C'est un réglage de développement : il fournit aux PNJ ce que les essais demandent. Sa valeur est de 60 000, de quoi acheter une soute pleine au prix le plus haut des stations (27 × 2 000 = 54 000), frais compris (540). Quand la boucle de jeu sera finalisée, les PNJ commenceront à zéro, comme un joueur ; cette valeur appartient au jalon du monde en ligne.

#### Amendement 2, précisé

- **Lot B.** La liste ne change pas, sauf le prix de base par station de chaque minerai : il passe à 6 valeurs, une par station au plus, en reprenant de façon cyclique les prix des stations existantes (provisoire : le lot A les remplace).
- **Lot A.** Chaque objet gagne une *sorte* : `ore`, `gas`, `plasma` ou `module`. Ces quatre sortes sont les seules : un objet d'une sorte nouvelle demande du code (objectif 4). Les ressources viennent d'abord, les modules ensuite ; le numéro d'un objet reste son rang. Les réglages de ressource passent de l'ensemble du monde à chaque objet :

  | Réglage | Sens | Remplace |
  | :-- | :-- | :-- |
  | `base_price` | un seul prix de base, multiplié par le coefficient de chaque station (point 2) | `base_prices`, un prix par station |
  | `start_stock_min`, `start_stock_max` | le stock de départ, tiré par station dans cette fourchette, pour chaque objet que la station échange | `start_stock`, le même partout |
  | `deposits` | le nombre de gisements de la ressource | `deposits_min`, `deposits_max`, et deux gisements par minerai |
  | `deposit_stock`, `regen_ticks` | le stock d'un gisement plein, et sa période : tous les `regen_ticks` ticks, le gisement redevient plein, comme à l'amendement 1 | les mêmes réglages, communs à tous les objets |
  | `consumed` | la station consomme l'objet (point 3) ; faux pour le plasma et les modules | (nouveau) |
  | `stations_trading` | nombre fixe de stations qui échangent l'objet ; 0 : tiré comme les autres | (nouveau) |

  Les valeurs du prototype, tirées de la simulation du 2026-12-10 : 10 minerais (`ore_1` à `ore_10`, prix de base 10 à 15), 3 gaz (`gas_1` à `gas_3`, 24 à 32), `plasma_1` (400, un gisement de 1 500 unités, reconstitué tous les 50 000 ticks, échangé par 2 stations, non consommé). 3 gisements par minerai, 2 par gaz, 1 de plasma : 37 gisements au lot C, 36 au lot A. Le plan détaillé (point 8 septdecies) donne les valeurs de `tunables.toml`.

  Au lot A, sans module, les minerais et les gaz se minent à `mining_rate`. Le gisement de plasma n'est créé qu'au lot C (`deposits` 0 au lot A, puis 1), pour que les mineurs ne le vident pas à une unité par tick (décision du propriétaire du 2026-12-23) ; le plasma est dans la liste et dans les marchés dès le lot A, avec son stock de départ. `stations_min`, le bas de la fourchette des stations (4), borne `stations_trading`.
- **Lot C.** Trois modules : `module_mine_ore`, `module_mine_gas` et `module_mine_plasma`. Chacun a un volume de 50, un prix de base (8 000, 16 000, 60 000), la sorte qu'il extrait (`extracts`), sa période de minage (`mining_period` : 1, 2 et 20 ticks par unité), et le nombre de stations qui le vendent (4, 2 et 1), avec un stock de départ de 3 à 5, toujours sous son `full_stock` (6) : la règle de l'objectif 9 vaut ainsi pour les modules comme pour les autres objets (décision du propriétaire du 2026-12-23). Au lot C, `mining_rate` (1 unité par tick à l'amendement 1) disparaît : la période de chaque module la remplace, et celle du module de minerai, 1 tick par unité, garde ce rythme. Le réglage nouveau `module_slots` (2) fixe le nombre d'emplacements d'un vaisseau. Le plan détaillé (point 8 novodecies) donne les valeurs de `tunables.toml`.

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

#### Amendement 1, précisé

La courbe de J1 ne change pas : le prix d'un objet dans une station dépend de son stock, de 150 % du prix de base à stock nul à 50 % à partir du stock plein. Elle n'est plus appliquée directement : elle produit l'**échelle** de la station (point 2 bis). La consommation, le stock plein et les prix de base gardent leurs valeurs de J1.

**La raison du prix** (point 7 d'origine) compare désormais le prix de la dernière exécution à l'habitude de la station.

#### Amendement 2, précisé

- **Lot A.** Le prix de base d'un objet dans une station est `base_price` multiplié par le coefficient de prix de la station pour cet objet, en dix-millièmes, arrondi à l'unité inférieure par les fonctions de division du projet (`div_trunc`). Le coefficient est tiré par la graine entre `price_coefficient_min_bp` (8 000) et `price_coefficient_max_bp` (12 000). Le reste du calcul (échelle tirée du stock, ADR 0013) ne change pas, et reste dans `schema/market.py`.
- Une station ne présente son échelle que pour ses objets échangés. Les files d'un objet qu'elle n'échange pas restent ouvertes aux acteurs : un joueur peut y placer un ordre, que seul un autre acteur pourra rencontrer.
- **Lot C, les modules au marché (décidé le 2026-12-22).**
  - Une station qui échange un module le vend et le rachète, comme tout objet : ses deux échelles sont tirées de la même courbe.
  - Deux réglages deviennent propres à chaque objet, avec pour défaut leur valeur de l'amendement 1 : `full_stock` (6 pour un module) et `ladder_block` (1 pour un module). La courbe et les offres ont ainsi un sens avec un stock de quelques modules (point 2 bis).
  - Un module n'est pas consommé. Un rachat par la station paie l'acteur, comme pour tout objet.
  - Revendre à une station un module qu'on lui a acheté ne crée pas d'argent : elle le vend plus cher qu'elle ne le rachète. D'une station à l'autre, le rachat peut en créer, comme pour tout objet ; aucun PNJ ne le fait (point 6). Revendre un module donné (`ItemGranted`) crée de l'argent, une fois.
  - **La borne d'émission** d'une fenêtre ajoute donc la valeur de rachat la plus haute (150 % du prix de base, au coefficient le plus haut) de toutes les dotations d'objets faites depuis le début de la partie : la revente d'un module donné peut tomber dans n'importe quelle fenêtre. La borne garde les hypothèses de l'amendement 1 (seuls des PNJ jouent), et en ajoute une : aucun PNJ ne vend de module (point 6).
  - **La part du minage** de la borne d'émission prend, au lot A, le plus haut prix des minerais et des gaz au rythme de `mining_rate`. Au lot C, elle prend, pour chaque sorte, son rythme le plus haut (au lot C, `module_slots` unités par période du module de la sorte) et le plus haut prix des ressources de cette sorte, puis le maximum sur les sortes. Avec les valeurs du prototype : minerai 2 × 15 = 30, gaz 1 × 32 = 32, plasma 0,1 × 400 = 40 par tick, au lieu de 400 si le plasma se minait à une unité par tick.
  - Les bornes protégées sont recalculées à chaque lot (points 8 quindecies, 8 septdecies bis et 8 novodecies bis).
  - Les modules ne comptent pas dans `traded_per_station`, qui ne vaut que pour les minerais et les gaz.

### 2 bis (amendement 1). L'échelle d'une station

Pour chaque objet, une station présente de chaque côté au plus **5 offres de 1 000 unités** (réglages `ladder_steps` et `ladder_block`) :

- **côté vente :** la première offre couvre les 1 000 unités au-dessous de son stock. Son prix est le coût d'achat de cette tranche sur la courbe (`purchase_cost`), en centièmes par unité, arrondi vers le haut. L'offre suivante couvre les 1 000 unités d'en dessous, plus cher. Quand le stock ne suffit plus pour une offre entière, la dernière offre est partielle : elle couvre ce qui reste ;
- **côté achat :** la première offre couvre les 1 000 unités au-dessus de son stock, au montant de vente de cette tranche (`sale_amount`), en centièmes par unité, arrondi vers le bas. L'offre suivante est moins chère. Le côté achat a toujours 5 offres entières.

La courbe descend quand le stock monte : le prix de vente d'une station est donc toujours au moins égal à son prix d'achat. Au-delà du stock plein, les deux sont égaux ; la taxe de vente empêche alors tout gain sans transport (objectif 3).

L'échelle n'est pas gardée dans l'état : elle se recalcule à partir du stock. Une exécution contre une offre change le stock, et fait apparaître l'offre suivante.

Les stations ne paient ni frais ni taxe : ce ne sont pas des acteurs. Comme à J1, une station qui achète crée l'argent qu'elle paie (compte d'émission), et une station qui vend détruit l'argent qu'elle reçoit (compte de destruction).

### 3. Les règles (`core`)

- **État :** chaque station garde son stock par objet.
- **Ordres :** `Sell` désigne un objet au lieu d'un minerai. `Buy` est nouveau.
- **Un achat se fait en entier ou pas du tout.** Il est refusé si le stock, l'argent ou la place manque. Son résultat est connu au même tick.
- **Plusieurs achats ou ventes au même tick** passent l'un après l'autre, dans un ordre tiré au sort.
- **Argent :** une vente crée de l'argent, comme aujourd'hui. Un achat en détruit, car la station n'a pas de portefeuille.
- **Événements nouveaux :** l'achat (privé) et la consommation d'une station (public).

#### Amendement 1, précisé

**État.** Deux tables nouvelles :
- les **ordres en file**, triés par identifiant : identifiant, acteur, type de l'acteur, vaisseau, station, objet, côté, prix limite, quantité restante, tick d'arrivée, rang de départage, tick d'expiration, séquestre ;
- les **hangars**, triés par (acteur, station) : quantité par objet. Seuls les hangars non vides sont gardés.

Chaque vaisseau gagne la **station où il est amarré**, s'il l'est. L'état gagne le prochain identifiant d'ordre. Ces champs ont une valeur par défaut (aucun ordre, aucun hangar, pas amarré), pour que les états construits par les tests de J1 restent valables.

**L'amarrage (décidé le 2026-12-10, et gardé après la revue EGM).**
- `Dock` amarre un vaisseau arrêté à une station de son système ; s'il minait, le minage s'arrête, comme pour un départ. `Undock` le rend libre dans le même système.
- À quai, le vaisseau ne peut ni partir ni miner. Hors quai, il ne peut ni placer, ni annuler, ni transférer.
- Le vaisseau d'un personnage créé démarre libre, dans son système de départ.
- Comme l'amarrage désigne sa station, un système pourra contenir plusieurs stations sans changer les ordres. Le monde de J1 en a au plus une par système.

**Ordres nouveaux du protocole.** `Sell` et `Buy` disparaissent : un échange immédiat est un ordre de marché dont le prix rencontre déjà la file.
- `Dock` : s'amarrer à une station du système ; `Undock` : se désamarrer.
- `PlaceOrder` : côté, objet, quantité, prix limite, durée parmi celles des réglages. Pour une vente, la marchandise vient de la soute du vaisseau ou de son hangar dans la station, au choix.
- `CancelOrder` : annuler un de ses ordres en file, amarré à la station de l'ordre.
- `Transfer` : charger du hangar vers la soute, ou décharger de la soute vers le hangar.

**Un ordre par vaisseau et par tick.** Comme à J1 pour `Move`, `Mine`, `Sell` et `Buy`, un vaisseau n'a qu'un ordre examiné par tick, quel qu'il soit ; les suivants sont refusés (`SUPERSEDED`). Chaque ordre coûte une action.

**Quand un ordre est contrôlé.** Comme à J1, les contrôles se font au début du tick, sur l'état de ce moment. Ceux qui dépendent de l'argent, de la marchandise et du carnet sont refaits quand l'ordre passe, à la phase des échanges, comme l'achat à J1 ; le résultat de l'ordre est écrit à ce moment-là. Un ordre dont un reste devrait entrer en file alors que l'acteur a déjà le maximum d'ordres est refusé en entier, sans aucune exécution (le détail est dans les interfaces du plan détaillé).

**Le tick, dans l'ordre :**
1. phase des déplacements : les désamarrages, puis les déplacements, puis les amarrages, chacun par identifiant de vaisseau ;
2. phase du minage, comme à J1 ;
3. phase des échanges : les annulations, puis les transferts, chacun par identifiant de vaisseau ; puis les ordres de marché, un par un, dans l'ordre que J1 emploie déjà pour les échanges : le tirage à clé de motif `commerce`, avec le vaisseau pour entité, puis l'identifiant du vaisseau. La position dans ce tirage est le **rang de départage** de l'ordre ;
4. phase du règlement : le budget d'actions, la reconstitution des gisements, la consommation des stations, puis le **rapprochement des stations** (ci-dessous), puis les expirations, par identifiant d'ordre. Le tick d'arrivée d'un ordre est le tick que produit le `step` qui l'examine, celui que porte son identifiant (`OrderId.tick`). Le tick d'expiration d'un ordre est le tick de son arrivée plus sa durée ; un ordre de 100 ticks arrivé au tick 4 expire au règlement du tick 104 ; l'ordre expire au règlement de ce tick, après le rapprochement des stations, qui peut encore l'exécuter.

**Le rapprochement d'un ordre de marché.** L'ordre rencontre la file opposée de sa station et de son objet, échelle de la station comprise. Il *rencontre* une offre quand son prix limite l'atteint : au moins égal pour un achat, au plus égal pour une vente. La priorité va au meilleur prix ; à prix égal, l'échelle de la station passe avant les ordres des acteurs, puis le tick d'arrivée le plus ancien, puis le rang de départage. Chaque exécution se fait **au prix de l'offre déjà présente**. Un ordre ne rencontre jamais un ordre du même acteur : il passe à l'offre suivante. Ce qui reste entre dans la file, avec son tick d'arrivée, son rang de départage et son tick d'expiration.

**Le rapprochement des stations.** La consommation change le stock, donc l'échelle : une offre de la station peut alors rencontrer un ordre d'acteur déjà en file. À chaque règlement, après la consommation, chaque station, par identifiant puis par objet, présente son échelle comme un ordre nouveau ; les exécutions se font au prix des ordres d'acteurs déjà en file. Ainsi deux files ne restent jamais croisées d'un tick à l'autre.

**Argent d'un ordre.** Les montants sont en unités d'argent entières ; les prix unitaires sont en centièmes.
- **Paiement d'une exécution :** l'acheteur paie quantité × prix ÷ 100, arrondi vers le bas. Le vendeur, s'il est un acteur, paie la taxe de vente de J1 sur ce montant. Les exécutions d'un ordre contre l'échelle d'une station, dans un même tick, sont réglées ensemble : un paiement et une taxe pour leur total.
- **Séquestre d'un ordre d'achat :** ce qui entre en file bloque quantité restante × prix limite ÷ 100, arrondi vers le haut, sur le compte de séquestre de l'acteur (type `ESCROW`, créé à son premier ordre d'achat en file). Pour chaque exécution de l'ordre, le montant payé est d'abord rendu du séquestre au portefeuille, puis payé comme un achat ordinaire. Après chaque exécution, le séquestre de l'ordre est ramené au montant que demande sa quantité restante ; la différence revient au portefeuille. Une annulation ou une expiration rend tout le séquestre restant.
- **Frais de mise en file (corrigés le 2026-12-10) :** seule la part d'un ordre qui entre en file paie des frais : 1 % de sa valeur (quantité qui entre × prix limite ÷ 100), arrondi vers le haut, au moins 1 si `order_fee_bp` est positif (réglage `order_fee_bp`, qui peut valoir 0). Un ordre exécuté en entier tout de suite ne paie aucun frais. Les frais vont au compte de destruction ; ils ne sont pas rendus à l'annulation. Une vente à prix limite bas ne contourne pas les frais : elle rencontre aussitôt l'échelle d'achat de la station, qui achète toujours, et n'entre pas en file.
- **Durées possibles :** un jour, trois jours ou sept jours de jeu (28 800, 86 400 ou 201 600 ticks ; réglage `order_durations`).
- **Au plus 50 ordres en file par acteur** (réglage `max_open_orders`), pour borner la taille de l'état.

**Où arrivent les objets.** Un achat exécuté arrive toujours dans le hangar de l'acheteur, dans la station de l'ordre, qu'il y soit ou non. Il le charge ensuite par `Transfer`. Les objets d'un ordre de vente annulé ou expiré reviennent au hangar du vendeur dans la station de l'ordre.

**Refus nouveaux** (la liste et l'ordre des contrôles sont dans les interfaces du plan détaillé) : vaisseau à quai qui veut partir ou miner, ou s'amarrer de nouveau ; vaisseau pas à quai, ou pas à la station de l'ordre ; station inconnue ou hors du système ; ordre inconnu ou à un autre ; argent insuffisant pour le paiement, le séquestre et les frais, ou, pour une vente, pour les frais ; objets insuffisants en soute ou au hangar ; trop d'ordres en file ; durée inconnue ; prix non positif.

**Fonctions séparées (objectif 20).** Le marché vit dans un sous-paquet `core/market/`, une fonction par mécanique : l'échelle, le rapprochement, les frais, l'expiration, le hangar, l'amarrage. Le rapprochement rend la liste des exécutions ; c'est `step` qui les applique, dans sa fonction `_commerce`, qui écrit les paiements et la taxe.

#### Amendement 2, précisé

- **Génération (lots B et A).** `world.generate` tire, chaque tirage avec son motif :
  - le nombre de systèmes, de stations et de PNJ dans les fourchettes de l'ADR 0019 ;
  - le lieu de chaque gisement, un au plus par système ; un gisement peut partager un système avec une station, comme à l'amendement 1 (la validation des réglages exige `systems_min` au moins égal au nombre de gisements) ;
  - les objets échangés de chaque station : chaque minerai et chaque gaz est d'abord donné à une station tirée, pour qu'aucun ne reste sans acheteur ; puis chaque station complète jusqu'à `traded_per_station` (8). Enfin, les objets à `stations_trading` positif vont à autant de stations tirées ; ils sont exclus des deux premiers tirages et ne comptent pas dans `traded_per_station` ;
  - le coefficient de prix et le stock de départ de chaque objet échangé.
- **Consommation et régénération (lot A).** Une station ne consomme que les objets à `consumed` vrai. Chaque gisement se régénère selon les réglages de sa ressource.
- **Modules (lot C).**
  - Un vaisseau a une liste de modules montés, au plus `module_slots`.
  - Un module monté occupe un emplacement, pas la soute : `used_volume` et `room_for` ne le comptent pas, et la capacité de la soute ne change pas (décision du propriétaire du 2026-12-22). Un module transporté sans être monté occupe la soute, comme tout objet.
  - `FitModule(ship_id, item_id)`, à quai : retire un module du hangar de la station et le monte. `UnfitModule(ship_id, item_id)`, à quai : démonte le module et le range au hangar. Leurs contrôles, dans l'ordre, sont dans la table des contrôles du plan détaillé (« Interfaces (amendement 2) »).
  - Les montages et démontages d'un tick s'appliquent dans la phase des échanges, après les annulations et les transferts, avant les ordres de marché, par identifiant de vaisseau croissant. Ils émettent `ModuleFitted` et `ModuleUnfitted`, privés.
  - `Mine` est refusé sans module qui extrait la sorte de la ressource (`NO_MODULE_FOR_RESOURCE`). À chaque tick de minage, chaque module de la bonne sorte donne une unité quand le tick est un multiple de sa période. Deux modules de minerai minent donc deux fois plus vite.
- **Le module de départ (lot C).** Tout vaisseau créé reçoit un `module_mine_ore` monté. Ce module est une *dotation d'objet* : `step` le crée avec le vaisseau et émet l'événement privé `ItemGranted` (acteur, objet, quantité, lieu : monté, soute ou hangar), que le contrôle des invariants additionne dans le terme « dotations » de la conservation (point 4). Le registre et le motif `STARTING_GRANT` restent réservés à l'argent. `CreateCharacter` ne choisit aucun module : il ne reprend pas le champ du prototype qui laissait un client se donner des modules. Les modules montés sont dans `Ship.module_ids`, un champ de l'état, pas de l'ordre.

### 4. La conservation des biens

Le niveau 1 (§4) compte le minerai « stocké + transporté + vendu ». L'[ADR 0011](../adr/0011-conservation-des-biens.md) le remplace par : **pour chaque objet, stock de départ + extrait = en soute + en stock dans les stations + consommé**. Le niveau 1 est modifié en conséquence.

#### Amendement 1, précisé

**Pour chaque objet :** stock de départ + extrait = en soute + en stock dans les stations + dans les hangars + bloqué dans les ordres de vente + consommé.

**Pour l'argent :** l'argent bloqué par les ordres d'achat est sur les comptes de séquestre, déjà comptés dans la masse monétaire. Le séquestre de chaque ordre égale celui que demande sa quantité restante. Les frais de mise en file s'ajoutent aux motifs de destruction, à côté de la taxe et des achats aux stations.

Ce changement modifie la formule de l'ADR 0011 : il passe par l'ADR 0015.

#### Amendement 2, précisé

**Pour chaque objet (ADR 0019) :** stock de départ + dotations + extrait = en soute + monté sur les vaisseaux + en stock dans les stations + dans les hangars + bloqué dans les ordres de vente + consommé.

- **Lot A.** Les stocks de départ tirés par station comptent dans « stock de départ » (ADR 0011).
- **Lot C.** Un module monté compte comme un objet de l'acteur qui détient le vaisseau. Un montage ou un démontage déplace un objet entre le hangar et le vaisseau, sans en créer. Les modules donnés à la création d'un vaisseau, et les dotations d'objets des PNJ (point 6), comptent dans « dotations », par leurs événements `ItemGranted`. Les invariants, l'invariant 3 dans sa version de l'ADR 0019, restent vrais sur la partie de référence.

### 5. Le calcul du prix et ce que chacun voit

Les règles, les PNJ et l'écran ont besoin du même calcul : les premières pour payer, les autres pour estimer. Il vit dans `schema`, le seul paquet que tous importent ([ADR 0013](../adr/0013-calcul-du-prix-dans-schema.md)).

L'observation montre à chaque joueur les stocks de toutes les stations et les réglages du prix. Les prix sont donc connus partout, à chaque tick.

**Conséquence assumée :** une hausse de stock révèle qu'un vaisseau vient de livrer, et combien. L'ADR 0005 cache pourtant les vaisseaux lointains. Cacher le stock ne servirait à rien : le prix est public, et il révèle le stock.

#### Amendement 1, précisé

**Les carnets se voient de partout.** L'observation donne, pour chaque station et chaque objet, les 10 meilleurs niveaux de prix de chaque côté. Pour chaque niveau : le prix, la quantité totale, et les types d'acteurs présents (station, humain, joueur IA, PNJ). L'identifiant du propriétaire d'un ordre n'est montré qu'à lui-même ; l'événement public d'exécution ne porte ni l'identifiant ni la politique des acteurs.

**Conséquence assumée :** un ordre en file révèle à tous qu'un acteur de tel type est passé, à quai, dans cette station. L'ADR 0005 cache pourtant les vaisseaux lointains. Montrer qui est dans la file est ce que demande l'objectif 6 ; le type d'acteur est déjà public selon le niveau 1. Comme à J1 pour le stock, cacher la file ne servirait à rien : le prix et la quantité de chaque niveau la révèlent déjà en partie.

**Ce qui reste privé :** ses propres ordres en détail, ses hangars. La station où un vaisseau est amarré se voit à proximité, comme le vaisseau.

**Les calculs partagés.** La courbe reste dans `schema/market.py` (ADR 0013). Les prix de l'échelle, le paiement d'une exécution, le séquestre et les frais de mise en file y entrent aussi, pour que l'écran et les PNJ estiment ce qu'ils paieront (ADR 0015). Le rapprochement, l'expiration et l'amarrage restent dans `core`.

#### Amendement 2, précisé

- **Le temps de l'observation (lot B, décidé le 2026-12-22).**
  - D'abord une mesure, sur le monde du lot B (8 quaterdecies). Le chiffre qui décide est la durée de la tâche `panneau` en CI, sur la pull request du lot B ; sa limite est de 10 minutes (`.github/workflows/ci.yml`). En local, l'indicateur avancé de M1 (`tests/mesure/test_indicateur_avance.py`), adapté au lot B, répartit le temps entre `step`, `observe` et les politiques (`decide`). Ses chiffres vont dans la description de la pull request. Les carnets sont déjà calculés une fois par tick et partagés par `src/fourx/server/game.py` (`books`) : la partie publique partagée n'ajoute que les autres vues publiques.
  - Si `panneau` tient en 8 minutes au plus, rien n'est optimisé.
  - Sinon, si `observe` prend plus de temps que `step` et que les politiques : `observe_public(state, tunables)` construit, une fois par tick, la partie que tous voient de la même façon (systèmes, stations, carnets, acteurs, vue publique des gisements). `observe(state, actor_id, tunables, books=None, public=None)` la reçoit en paramètre facultatif, et la construit elle-même quand ce paramètre manque. Quand `public` est donné, `books` est ignoré : les carnets sont dans la partie publique. Les appels des tests ne changent pas. `src/fourx/server/game.py`, seul appelant dans `src/`, passe la partie publique.
  - L'agent de code s'arrête et le signale au propriétaire, avec la mesure, dans trois cas : `step` prend le plus de temps ; les politiques prennent le plus de temps ; `panneau` dépasse encore 8 minutes après la partie publique partagée. Le découpage de `panneau` est alors une décision du propriétaire (Risks & Mitigations).
  - Une observation reste identique, octet pour octet : les empreintes de référence ne changent pas. Il n'y a toujours qu'une porte, `observe`, pour tous les acteurs.
- **Ce qui s'ajoute à l'observation.** Lot A : la sorte de chaque objet ; les objets échangés et les coefficients de chaque station, publics. Lot C : les modules montés de ses vaisseaux, privés ; `module_slots`, `extracts`, `mining_period`, et `full_stock` et `ladder_block` de chaque objet, publics. `mining_rate` quitte la vue publique.

### 5 bis (amendement 1). Le hangar

- Un acteur a un hangar dans chaque station, gratuit et sans limite de volume. Le loyer d'un hangar viendra avec l'amendement suivant.
- `Transfer` charge du hangar vers la soute, ou décharge de la soute vers le hangar. Le vaisseau doit être à quai. Un chargement n'est jamais partiel : sans place en soute pour toute la quantité, il est refusé.
- Une vente peut se placer depuis le hangar, sans charger d'abord.

#### Amendement 2, précisé

- Le loyer du hangar et le « retrait seulement » restent hors de J1 (Non-Goals) : le hangar reste gratuit et sans limite.
- Un module se range au hangar comme tout objet ; `FitModule` le prend au hangar, `UnfitModule` l'y range (point 3).

### 6. Les PNJ

La politique `scripted_miner` passe en version 3. Elle choisit le gisement et la station qui rapportent le plus par tick, d'après le montant qu'elle toucherait maintenant. Elle vend, mais n'achète pas. La règle complète est dans le plan détaillé.

#### Amendement 1, précisé

Deux politiques, chacune dans `policies`. Chaque PNJ suit l'une d'elles. Le nombre de transporteurs est un réglage, `hauler_count`, de valeur 1 ; il est pris dans le nombre de PNJ de l'ADR 0004, qui ne change pas. Les transporteurs sont les PNJ de plus grands identifiants.

- **`scripted_miner` version 4 :** il choisit, comme en version 3, le gisement et la station qui rapportent le plus par tick ; le montant d'une vente se calcule désormais sur le carnet observé, taxe déduite. Arrivé à la station, il s'amarre, met toute sa soute en vente par un ordre de marché dont le prix limite est le plus bas niveau d'achat qu'il faut atteindre pour tout écouler dans le carnet observé, pour la durée la plus courte, puis se désamarre et repart.
- **`hauler` version 1 (PNJ transporteur) :** il ne garde aucune mémoire d'un tick à l'autre ; il décide à partir de l'observation seule, un ordre par tick. Son argent vient de la dotation des PNJ (point 1), puis de ses ventes. À chaque tick :
  1. s'il est amarré à une station où l'un de ses ordres de vente est encore en file, il l'annule (`CancelOrder`) : les objets reviennent à son hangar ;
  2. s'il est amarré à une station où son hangar contient des objets (achat livré, vente annulée ou expirée), il les charge (`Transfer`) ;
  3. s'il est amarré à la station de vente de son voyage, avec de la marchandise en soute, il place un seul ordre de vente de toute la soute, au prix visé, pour un jour : la part qui rencontre les offres d'achat s'exécute, le reste attend ; puis il se désamarre ;
  4. sans marchandise, il choisit un voyage. Pour chaque objet et chaque couple de stations (A, B) dont il voit les carnets, il calcule la quantité q, au plus une soute, et le gain : ce que les offres d'achat de B paient pour q, taxe déduite, moins ce que coûtent les q unités les moins chères de A. Il divise ce gain par le trajet, du vaisseau à A puis à B, en ticks (`geometry.distances`). À égalité, il prend le plus petit triplet (objet, A, B). Le prix visé est la meilleure offre d'achat de B au moment du choix ;
  5. si aucun gain n'est positif, ou si son portefeuille ne couvre pas l'achat et les frais, il n'envoie aucun ordre ;
  6. sinon il va à A, s'amarre, place un ordre d'achat de q au prix de la q-ième unité la moins chère, pour un jour, charge ce qui est livré (pas 2), se désamarre et part vers B.

  Il ne peut ni annuler ni charger de loin : l'annulation et le transfert demandent d'être à quai (point 3).

  **(précisé au point 8 quinquies)** Sans mémoire, le pas 1 annulerait au tick suivant la vente que le pas 3 vient de placer. Le transporteur n'annule donc que ses ventes arrivées avant le tick de l'observation (`arrival_tick` plus petit que le tick observé), et, amarré à une station où une de ses ventes est arrivée au tick observé, il se désamarre d'abord. Au pas 4, une station A où il a déjà un ordre d'achat en file pour le même objet est écartée : sinon il y repasserait un second achat. Sans mémoire, il ne connaît plus B une fois chargé : avec de la marchandise en soute, sa station de vente est celle dont les offres d'achat observées paient le plus pour l'objet le plus abondant de sa soute, taxe déduite, puis la plus proche, puis le plus petit identifiant ; il y va, s'amarre, et place sa vente au prix de la meilleure offre d'achat observée. Amarré sans rien à faire (aucune vente, aucun voyage, ou portefeuille insuffisant), il se désamarre ; hors de toute station, il n'envoie aucun ordre.

#### Amendement 2, précisé

- **Lot B.** 22 à 26 PNJ, dont 4 transporteurs (`hauler_count`), au lieu de 3 à 5 et 1.
- **Lot A.** Les transporteurs échangent toutes les ressources, et seulement elles : ils choisissent un objet et deux stations d'après les carnets, comme à l'amendement 1, parmi les objets d'une sorte de ressource. Les modules, qui arrivent au lot C, sont donc exclus de leur choix : aucun PNJ ne fait d'achat-revente de modules. Les mineurs minent les minerais et les gaz, faute de modules.
- **Lot C, mineurs équipés selon leur métier.**
  - **La règle des métiers.** Le métier d'un PNJ suit sa position d'identifiant, par une seule règle, sans tirage. C'est une fonction pure de `schema/roles.py`, le seul paquet que `core` et `policies` importent tous deux (contrats d'imports) : `core` la lit pour la dotation d'objets, `policies/roles.py` pour choisir la politique. Elle prend la position du PNJ parmi les PNJ (0 pour le premier créé), le nombre de PNJ du monde (`npc_count`, tiré avec la graine par `world.npc_count`, à part de `world.generate`) et les comptes de métiers.
  - **Ce que `core` et `policies` en lisent.** `core` connaît la position à la création, puisque les PNJ sont créés un à un par identifiant croissant : c'est le nombre de PNJ déjà créés. `decide_for(npc_ids, counts)` reçoit les comptes de métiers en entiers (`schema/roles.RoleCounts`), que `__main__.py` et `tools/generated_game.py` lisent dans les réglages et dans `world.npc_count` : `policies` n'importe pas `core`. Elle range les identifiants et appelle la même fonction pour chacun, si bien que la politique et la dotation ne divergent jamais. Les métiers se répartissent sur les `npc_count` premiers PNJ ; un PNJ créé au-delà (développement) mine le minerai. Le client ne choisit aucun métier.
  - **La répartition.** Les `hauler_count` plus grands identifiants sont transporteurs, comme à l'amendement 1. Puis, en descendant dans les identifiants restants : `switcher_count` changeurs (1, compté dans les 22 à 26 PNJ), `plasma_miner_count` mineurs de plasma (un seul), et les mineurs de gaz, à raison de `gas_miner_bp` (2 000) des PNJ qui restent après les transporteurs, le changeur et le mineur de plasma, arrondi au-dessous. Les autres minent le minerai.
  - **La dotation d'objets d'un mineur,** réglage de développement comme `npc_start_money` : le vaisseau d'un mineur de gaz ou de plasma reçoit le module de son métier à la place du module de minerai, par un seul `ItemGranted`.
  - **Son comportement.** Un mineur ne vise que les gisements que son module extrait, et vend dans les stations qui les échangent.
- **Lot C, le changeur (décidé le 2026-12-22).**
  - **Sa dotation d'objets.** Il porte toujours deux modules de la même sorte, pour miner deux fois plus vite. Il reçoit un second `module_mine_ore` monté, avec celui de départ : c'est sa seule dotation d'objets. Il achète ses modules de gaz (décision du propriétaire du 2026-12-23) : il joue ainsi le marché des modules (ADR 0014). Les modules en soute comptent « en soute » dans la conservation.
  - **Ce qu'il mine.** Il mine la sorte qui paie le mieux. Pour chacun des deux équipements (deux modules de minerai, ou deux de gaz), il estime le meilleur gain par tick avec `policies/gain.py`, comme le mineur scripté : le gisement au plus grand montant net par tick, trajets et minage compris, au rythme de cet équipement (décision du propriétaire du 2026-12-23). `gain.py` reçoit pour cela le rythme d'un équipement en paramètre, et ne retient que les gisements que cet équipement extrait. Le coût du changement (le trajet jusqu'à la station, et l'achat de 57 600 au plus la première fois) n'entre pas dans le calcul, et c'est voulu : l'achat sert à jouer le marché des modules (ADR 0014), et le seuil ne sert qu'à éviter les oscillations. Le premier achat n'est remboursé qu'au bout de plusieurs milliers de ticks.
  - **Quand il change.** Quand l'autre équipement rapporte plus que le sien d'un seuil, la constante de politique `SWITCH_THRESHOLD_BP` (2 000, soit 20 %), il change. Le seuil évite qu'il change à chaque tick.
    - **La première fois,** il n'a pas de module de gaz. Il va à la station la plus proche qui présente au moins deux `module_mine_gas` à la vente (à égalité, la plus petite par identifiant), s'amarre, et les achète par un ordre de marché de 2 unités, au prix de la deuxième unité la moins chère, comme le transporteur (pas 6) : les offres d'un module n'ont qu'une unité, et la seconde est plus chère. Les deux s'exécutent aussitôt et arrivent dans son hangar. S'il ne peut pas payer les deux, ou si aucune station n'en présente deux, il continue de miner sa sorte. Sa dotation d'argent (`npc_start_money`, 60 000) couvre deux modules de gaz au prix le plus haut (2 × 28 800 = 57 600 ; un ordre exécuté aussitôt ne paie pas de frais de mise en file).
    - **Ensuite,** ses modules de rechange sont en soute. Il va à la station la plus proche (à égalité, la plus petite par identifiant), s'amarre et décharge les deux modules voulus de sa soute vers le hangar (`Transfer`).
    - **À quai,** il démonte ses deux modules, monte les deux autres, puis recharge les deux démontés en soute, un ordre par tick. Tant qu'il est à quai avec un équipement incomplet, ou des modules au hangar, il termine le changement commencé, sans refaire la comparaison.
  - **Ce qu'il vend.** Il ne met en vente que des ressources : ses modules, montés ou en soute, ne sont jamais vendus. Un test de politique le vérifie.
  - Il est le PNJ qui joue `FitModule` et `UnfitModule`, et l'achat de modules (ADR 0014). C'est une variante du mineur scripté : une seconde fonction de décision de `policies/scripted_miner.py`, sous le même `POLICY_ID` et la même `POLICY_VERSION`, qui réutilise l'estimation des gains de `policies/gain.py`.
  - **S'il ne change jamais** dans la partie de référence du lot C, S8 échoue : l'agent de code s'arrête et le signale au propriétaire, avec la mesure.
- Le scénario S8, précisé au lot C, vérifie que `FitModule` et `UnfitModule` sont envoyés et acceptés au moins une fois dans la partie sans écran.

### 7. L'écran

> **Depuis l'[ADR 0018](../adr/0018-circuit-allege-de-l-interface.md) (2026-12-20) :** la présentation (disposition, cadres, onglets, couleurs, icônes, textes, touches, souris, aide) est fixée par la charte de l'interface, `docs/interface/charte.md`, et change par le circuit allégé des changements d'interface (§10 du niveau 1). Tant que la charte n'est pas fusionnée, ce point fait foi pour la présentation. Ensuite, ses phrases sur la présentation, et les maquettes de `docs/designs/maquettes/`, deviennent de l'historique et ne font plus foi. Le reste (le protocole, le déterminisme, les dépendances, ce que le joueur peut faire et savoir) reste en vigueur.

Maquettes validées par le propriétaire le 2026-12-04 : [le marché](./maquettes/marche-j1.png) et [la fenêtre d'analyse](./maquettes/analyse-j1.png). Leurs chiffres sont des exemples, calculés avec d'anciens réglages.

- **Deux onglets :** `1` pour la carte, `2` pour le marché. La fenêtre d'analyse s'ouvre depuis le marché avec `g`.
- **Le cadre « En cours » remplace « Prochaine étape »** (objectif 18 de M1). Il dit où en est le joueur, pas quoi faire.
- **Rien ne désigne la meilleure station.** Les stations sont rangées par distance. La carte perd l'étoile du meilleur prix, et la liste des destinations ne présélectionne plus de station.
- **La raison du prix** compare le prix à l'habitude de la station : « plus haut que d'habitude ici », « plus bas que d'habitude ici », ou « prix habituel ».
- **Les durées s'affichent en heures et minutes, et non en ticks.**
- **L'historique des prix** est construit par le client, à partir de chaque observation. Il couvre au plus une semaine de jeu.

Les icônes et les courbes dépendent de l'[ADR 0012](../adr/0012-courbes-en-braille-et-icones.md).

#### Amendement 1, précisé

**Maquettes validées par le propriétaire le 2026-12-10 :** [la carte](./maquettes/carte-j1a1.png), [le service Marché d'une station](./maquettes/station-marche-j1a1.png), [le service Hangar et soute](./maquettes/station-hangar-j1a1.png), [le marché consulté de loin](./maquettes/marche-j1a1.png), et [les couleurs et les icônes](./maquettes/couleurs-j1a1.png). Elles ont été dessinées pour le monde de l'amendement suivant (60 systèmes, 14 ressources, modules) : seuls leur disposition et leurs interactions valent pour l'amendement 1. Leurs chiffres sont des exemples. Ce qu'elles fixent :

- **Les onglets :** 1 Carte, 2 Marché, et 3 la station où le vaisseau est à quai. L'onglet 3 n'existe qu'à quai ; s'amarrer l'ouvre.
- **La carte :** chaque système est un losange, sans nom ni numéro. Il est violet (`station`) s'il a une station, blanc (`texte`) s'il est à portée, gris pâle (`texte_attenue`) s'il est lointain. Le vaisseau du joueur est une icône de fusée jaune (`vaisseau`), à gauche du losange de son système. La liste des stations, de la plus proche, est à côté de la carte. Le zoom et le déplacement de la vue existent déjà, avec leurs touches actuelles.
- **Le cadre du système :** il liste ce que contient le système, une ligne et une icône par chose (station, gisement), avec ce qu'on peut y faire.
- **La bulle de survol** d'un losange reste (demande du propriétaire, 2026-12-10) : le système, une ligne et une icône par chose qu'il contient (station, et si l'on y est amarré ; gisement, avec son minerai et son stock, ou « ? » hors de portée), puis le trajet depuis le vaisseau, ou « déjà ici ».
- **L'écran de station :** une colonne de services à gauche (Marché, Hangar et soute, et une place pour les services à venir), le résumé du hangar et des ordres ici, et le service choisi à droite.
- **Un seul marché, deux usages :** le même écran sert à consulter de loin (onglet 2, tous les carnets, sans ordre possible) et à acheter ou vendre à quai (service Marché). Le titre de l'écran dit lequel des deux.
- **La barre des actions :** les touches possibles maintenant ; une action qui vient de devenir possible est précédée de la puce jaune « NOUVEAU ».

**Couleurs (palette à seize, ADR 0006 inchangée).** Chaque couleur garde un seul sens, écrit dans la planche des couleurs. Les couleurs `ore_a` et `ore_b` ne changent pas de nom dans l'amendement 1 : le renommage en `minerai` et `gaz` vient avec les gaz. Rien ne se lit à la couleur seule.

**Icônes.** Le registre des icônes de `units.py` (ADR 0012) s'étend aux sortes de choses : système, vaisseau, station, gisement. Les icônes des stations et des gisements sont des glyphes de la police Nerd Font ; chacune est suivie d'une espace, parce qu'elle peut déborder sur la case suivante, et a un symbole simple pour l'option `--symboles-simples`.

**Une liste de cadres (objectif 20).** Chaque écran est décrit par une liste de cadres : leur nom, leur place et leur taille. Un cadre est un composant indépendant, qui ne lit que le modèle du client. Ajouter, retirer ou déplacer un cadre ne demande de changer que cette liste.

La fenêtre d'analyse reste ; elle porte sur le prix et la quantité des exécutions (objectif 12).

#### Amendement 2, précisé

L'écran suit la charte de l'interface (`docs/interface/charte.md`). Ce point ne dit que ce que le joueur doit pouvoir voir et faire.
- **Lot B.** La carte montre 55 à 65 systèmes, avec le zoom et le déplacement de la vue existants. La disposition de la carte est vérifiée à 65 systèmes, comme elle l'est à 12 depuis l'amendement 1.
- **Lot A.** Le marché, de loin et à quai, regroupe les objets par sorte ; la recherche trouve un objet parmi les 14. Les couleurs `ore_a` et `ore_b` deviennent celles des sortes (`minerai`, `gaz`, et une pour le plasma), comme l'amendement 1 l'annonçait ; la charte fixe les teintes. Le marché à quai ne montre en tête que les objets que la station échange ; les autres restent trouvables. Le cadre d'un système liste chaque gisement avec l'icône de sa sorte.
- **Lot C, le service Équipement à quai.** Un troisième service, après Marché et Hangar et soute. Il montre :
  - les emplacements du vaisseau, et le module monté dans chacun ;
  - les modules du hangar de cette station ;
  - pour le module choisi : ce qu'il extrait, son rythme (une unité tous les N ticks, et en durée), son volume.

  Il propose de monter un module du hangar, ou de démonter un module monté. Une ressource qu'aucun module monté n'extrait est signalée quand le joueur veut la miner, avec la raison du refus.
- **Lot C, la barre de la soute (décidée le 2026-12-22).** Elle existe déjà : ligne « cargaison » du cadre du vaisseau, et service Hangar et soute. Le lot C la rend plus visible, sans animation de remplissage : le joueur voit d'un coup d'œil, à quai comme ailleurs, le volume occupé et la capacité, et voit qu'une soute approche du plein. Les emplacements de modules se lisent à part, puisqu'un module monté n'occupe pas la soute. La charte de l'interface fixe la forme.

### 8. Les versions et les fourchettes

Les règles, l'instantané, le journal des ordres, les événements, le protocole et la politique des PNJ montent d'une version. Les empreintes de référence sont régénérées. Les parties jouées avant J1 restent sur la page d'accueil, marquées « version différente ».

| Grandeur | Fourchette sur une fenêtre de 10 000 ticks | Contrôle |
| :-- | :-- | :-- |
| émission, croissance de la masse monétaire | la borne de M1, calculée avec 150 % du plus haut prix de base, arrondi au-dessus | obligatoire |
| destruction | égale aux taxes et aux achats de la fenêtre | obligatoire |
| part du temps où le stock d'un objet est plein | au plus 25 %, sur toute la partie de référence | obligatoire |
| indice de prix | la fourchette de M2, sur les seuls minerais, élargie de 50 % à 150 % | page d'accueil |
| vitesse de circulation, argent inactif, inégalité | les fourchettes de M2 | page d'accueil |

#### Amendement 1, précisé

- Les règles, l'instantané, le journal des ordres, les événements, le protocole et la politique `scripted_miner` montent d'une version ; `hauler` commence à la version 1. Les empreintes de référence sont régénérées ; les empreintes gagnent les composants `open_orders` et `hangars`, avec une valeur par défaut.
- **Événements :** `Sale` et `Purchase` sont remplacés par l'exécution `Trade` (station, objet, quantité, prix, type d'acteur de chaque côté), publique. S'y ajoutent, privés : l'exécution vue par chaque partie (`OrderFilled`, qui reprend la quantité, le paiement et la taxe de `Sale`, une ligne par ordre et par tick), la mise en file, l'annulation et l'expiration d'un ordre, et le transfert ; et, visibles à proximité, l'amarrage et le désamarrage.
- **Métriques de M2 :** les ventes, les taxes et les achats aux stations se lisent dans les `OrderFilled`, l'indice de prix dans les `Trade`. Les mouvements vers et depuis le séquestre ne comptent pas comme des sorties ; les comptes de séquestre restent dans la masse monétaire, mais pas dans l'inégalité ni dans l'argent inactif.
- **Fourchettes (précisées) :**

  | Grandeur | Fourchette sur une fenêtre de 10 000 ticks | Contrôle |
  | :-- | :-- | :-- |
  | émission | la borne de J1, élargie pour les cycles plus courts du transporteur (plan détaillé, point 8 quinquies) | obligatoire |
  | croissance de la masse monétaire | la borne de J1 ; la fenêtre où les PNJ sont créés y ajoute leurs dotations | obligatoire |
  | destruction | égale aux taxes, aux achats aux stations et aux frais de mise en file de la fenêtre : l'écart `destruction_tax_gap` compte les trois, et sa fourchette reste de 0 à 0 | obligatoire |
  | part du temps où le stock d'un objet est plein | inchangée : au plus 25 % | obligatoire |
  | indice de prix, argent inactif | inchangées | page d'accueil |
  | vitesse de circulation | **(corrigé au point 8 quinquies)** de 0 au plafond calculé ci-dessous | page d'accueil |
  | inégalité | **(corrigé au point 8 quinquies)** de 0 à 350 ‰ | page d'accueil |

  **Corrections du point 8 quinquies (décisions du propriétaire, 2026-12-16), après la mesure du plan détaillé :**

  - **Inégalité.** La fourchette de M2, de 0 à 100 ‰, supposait des PNJ qui gagnent à peu près autant. Avec le marché à files et deux rôles de PNJ, le coefficient de Gini des portefeuilles en sort sur toutes les fenêtres : de 162 à 330 ‰ sur 10 graines ; de 66 à 132 ‰ sans transporteur (graines 1 à 3, 30 000 ticks), contre 6 à 76 ‰ avant le marché à files. La cause de l'écart entre mineurs n'est pas isolée. La fourchette devient 0 à 350 ‰. Le transporteur perd de l'argent (environ 52 000 au bout de 30 000 ticks, pour une dotation de 60 000) : c'est un point à suivre, pas un défaut de l'objectif 9.
  - **Vitesse.** La borne de M2 supposait que la taxe était la seule sortie des portefeuilles. Les achats du transporteur, les paiements entre acteurs et les frais en sortent aussi (mesuré : 291 et 328 ‰ sur la première fenêtre de deux graines, pour une borne de 250 ‰). Le plafond devient une borne calculée, comme l'émission. Notations du niveau 2 de M1 (plan détaillé, point 27 : N, Q, p_max, W, J) et du plan détaillé de ce document, point 8 quinquies (H, s_min, b′_h), avec V la borne d'émission, B = H × b′_h × Q × p_max les achats des transporteurs d'une fenêtre, t = `tax_rate_bp`, f = `order_fee_bp` et G = `npc_start_money` :
    - sorties des portefeuilles d'une fenêtre, au plus O = B + ⌈(t + f) × (V + B) ÷ 10 000⌉ ;
    - masse de fin de fenêtre, au moins (N − H) × G ;
    - plafond : le plus grand de la borne de M2 et de ⌈1000 × O ÷ ((N − H) × G)⌉ ; sans transporteur ni frais, la borne de M2 ; si (N − H) × G est nul alors qu'il y a un transporteur ou des frais, le calcul s'arrête avec une erreur, sans valeur par défaut ;
    - hypothèses : seuls des PNJ jouent (les achats d'un humain ou d'un joueur IA ne sont pas comptés) ; un transporteur achète au plus Q unités par voyage, à au plus p_max ; une unité entre en file au plus une fois par cycle ; un mineur ne descend pas sous sa dotation. Cette dernière hypothèse peut tomber sans défaut du code : une vente qui entre en file paie des frais, et si elle expire, ses objets restent au hangar, d'où le mineur ne vend pas ;
    - O est une borne à l'arrondi près : la taxe est arrondie vers le haut à chaque groupe d'exécutions ou à chaque `Trade`, et les frais à chaque mise en file, soit moins d'une unité par événement, contre une sortie de l'ordre de 10⁵ par fenêtre ;
    - le plafond est lâche (3 780 ‰ sur la graine 1, de 2 377 à 8 280 ‰ sur les graines 1 à 10, pour 328 ‰ mesurés au plus haut) : il ne signale qu'un emballement. Il devra être revu quand les PNJ partiront sans dotation (décision B2).
  - **Croissance de la masse monétaire.** `tools/ranges.py` garde la fourchette de 0 à la borne d'émission, sans les dotations : `tests/observabilite/test_bornes_m1.py` exige l'égalité avec la borne d'émission. Les dotations ne sont ajoutées que dans `tests/economie/bornes.py`. Sur la partie générée, la première fenêtre (croissance de 600 280 sur la graine 1) reste sous la borne (1 748 000).

- **Durée de la partie de référence :** le monde ne change pas ; la durée est mesurée avant la fusion des tests protégés (plan détaillé, point 8 quinquies).

#### Amendement 2, précisé

- Chaque lot augmente `rules_version` et régénère les empreintes de référence, avec l'outil fixé au niveau 2 de M1.
- **Ce qui change de version, par lot.** Une politique monte d'une version dès que son code change.
  - Lot B : les règles seules.
  - Lot A : les règles, l'instantané (sortes, objets échangés et coefficients des stations), le protocole (l'observation gagne la sorte et les objets échangés), et `scripted_miner` et `hauler` (choix parmi les ressources et les objets échangés de chaque station).
  - Lot C : les règles ; l'instantané (`Ship.module_ids`) ; le journal des ordres et le protocole (`FitModule`, `UnfitModule`) ; les événements (`ModuleFitted`, `ModuleUnfitted`, `ItemGranted`, privés) ; `scripted_miner` (le mineur lit son équipement, et la fonction du changeur s'ajoute ; le changeur partage son `POLICY_ID` et sa `POLICY_VERSION`, point 6). `.github/scripts/versions.py` suit toujours cinq versions.
- Les fourchettes et l'indice de prix de la page d'accueil (M2) sont recalculés sur la partie de référence de chaque lot.
- **Le plafond de vitesse (lot C).** Ses hypothèses supposent que seuls les transporteurs achètent. Le changeur achète aussi, une fois dans la partie, ses deux modules de gaz : B gagne ce montant, au plus 57 600 (2 × 28 800, au prix le plus haut), et l'hypothèse « un mineur ne descend pas sous sa dotation » ne vaut pas pour lui : la masse minimale devient (N − H − `switcher_count`) × G. La formule vit dans `src/fourx/tools/ranges.py` et `tests/economie/bornes.py` (points 8 novodecies et 8 novodecies bis).
- La règle de stabilité (objectif 9 : aucun stock plein plus de 25 % du temps) est remesurée à chaque lot, sur trois graines. La simulation du 2026-12-10 portait sur 12 stations : avec 4 à 6, chaque station reçoit plus de vendeurs. Le test (`tests/economie/test_prix.py`) part du stock de départ tiré de chaque station, et lit le `full_stock` de chaque objet. Elle vaut pour tous les objets, modules et plasma compris : le stock de départ d'un module reste sous son `full_stock`. Si la règle n'est plus tenue, le lot règle `consumption_bp` et les stocks de départ avant sa fusion.
- Chaque lot ajoute sa situation d'essai, au format du point 9 bis :

  | Nom | Ce que fait le pilote | Situation atteinte (`reached`) | Ce qu'il faut essayer (`try_text`) |
  | :-- | :-- | :-- | :-- |
  | `monde` (lot B) | rien | le personnage a un vaisseau | Trouve sur la carte la station la plus proche, et compte les sauts jusqu'à elle. |
  | `ressources` (lot A) | va à la station la plus proche et s'y amarre | à quai | Regarde ce que cette station échange et à quel prix, puis compare avec une autre station. |
  | `equipement` (lot C) | mine et vend jusqu'à pouvoir payer la meilleure offre de vente de `module_mine_gas` d'une station qui l'échange, puis s'y amarre | à quai à cette station ; `wallet_balance` au moins égal au prix de cette offre | Achète un module de gaz, monte-le dans l'emplacement libre, puis va miner un gisement de gaz. |

### 9 (amendement 1). Les ADR

- **[ADR 0014](../adr/0014-chaque-mecanique-avec-son-pnj.md)** (acceptée) : chaque mécanique arrive avec un PNJ qui la joue.
- **[ADR 0015](../adr/0015-conservation-des-ordres-et-calculs-du-marche.md)** (acceptée) : la conservation des hangars et des ordres, et les calculs de l'échelle, du séquestre et des frais dans `schema`. Elle modifie la formule de l'ADR 0011 et étend l'ADR 0013.
- **[ADR 0016](../adr/0016-jalons-de-jeu-j2-a-j4.md)** (acceptée) : les jalons de jeu J2 à J4 dans le niveau 1, à la place de M6 ; J1 absorbe les échanges entre joueurs et PNJ.

#### Amendement 2, précisé

- **[ADR 0019](../adr/0019-taille-du-monde-ressources-et-modules.md), la taille du monde, les ressources et les modules** (acceptée le 2026-12-23, avant le lot B) : elle ne fixe que ce qui modifie le niveau 1 (décision du propriétaire du 2026-12-22) : les fourchettes du CUJ 1 (systèmes, stations, PNJ), l'existence des sortes de ressources et des modules d'extraction, et le nouvel invariant 3 de conservation des biens, qui compte les dotations et les modules montés. Les comptes par ressource, par module et par métier sont des réglages (points 1 et 6) ; les changer ne révise pas l'ADR. Elle remplace l'ADR 0004, qui est passée à « remplacée par n° 0019 » à son acceptation, le 2026-12-23, et modifie le CUJ 1 et l'invariant 3 du niveau 1. Condition de révision : la carte devient illisible sur un terminal de 120 × 36, la tâche `panneau` dépasse sa limite de 10 minutes sur la partie de référence, ou un jalon suivant fixe la taille du monde en ligne.
- Aucune autre ADR. Le changeur applique l'ADR 0014.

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

**(amendement 1)** Risques de J1 dépassés : « Les PNJ n'achètent jamais » (le transporteur achète) ; « acheter quand une station est pleine, attendre, puis y revendre » (au-delà du stock plein, les offres d'achat et de vente de la station sont au même prix, et la taxe rend l'opération perdante).

**Risques ajoutés par l'amendement 1 :**

| Risque | Effet | Mesure |
| :-- | :-- | :-- |
| Les réglages de l'échelle et des frais viennent d'une simulation simplifiée | Un stock reste plein plus de 25 % du temps, ou une fourchette ne tient pas | Mesure sur 10 graines, sur le vrai code, avant de fusionner les tests protégés (point 8 quinquies) |
| La partie générée s'allonge, avec les carnets et le transporteur | Le contrôle `panneau` dépasse sa limite de 10 minutes | Durée mesurée avant la fusion (point 8 quinquies) ; si elle ne tient pas, le propriétaire choisit, dans une pull request protégée, entre relever la limite et réduire la partie |
| Le hangar et l'amarrage alourdissent le jeu | Deux ou trois actions de plus pour vendre ou charger un achat | Action « NOUVEAU » `c` pour charger ce qui vient d'arriver ; alternatives T et X à revoir après la partie d'essai |
| L'échelle d'une station bouge à chaque exécution | Un carnet difficile à suivre | 10 niveaux agrégés par côté ; prix affiché : la dernière exécution |
| Des tests protégés emploient des noms retirés et vendent sans s'amarrer | La pull request de fonctionnalité ne peut pas passer | Valeurs par défaut des champs nouveaux, et `compat_j1.py` (point 8 quater), essayés sur une branche locale du point 8 sexies |
| Le canari de la taxe ne trouve plus son ancre | Le contrôle `tests-outillage` échoue | L'appel `t.passer` avec `Reason.SALE_TAX` reste dans `_commerce` (point 8 sexies) |
| Le transporteur ne trouve aucun écart rentable | Le joueur reste seul en face des stations ; S8 ne voit pas `CancelOrder` | S8 le vérifie sur un monde généré ; mesure avant la fusion |

**Risques ajoutés par l'amendement 2 :**

| Risque | Effet | Mesure |
| :-- | :-- | :-- |
| 4 à 6 stations pour 55 à 65 systèmes | Un stock reste plein plus de 25 % du temps ; des trajets si longs que le transport mange tout le gain | À remesurer à chaque lot (Technical Plan, point 8) |
| Le rejeu s'allonge avec le monde plus grand | `rejeu` ou `panneau` dépasse la limite d'une tâche de CI | Mesure d'abord, en CI, puis partie publique partagée si `panneau` dépasse 8 minutes et qu'`observe` prend le plus de temps (point 8 duodecies) ; sinon, arrêt et signalement au propriétaire, qui peut décider de découper `panneau` (Technical Plan, point 5 ; plan détaillé, point 8 duodecies) |
| Le stock de modules s'épuise | Plus aucun module à vendre avant J2 | Accepté (décision du 2026-12-10) ; un module se revend ; le changeur achète deux modules de gaz, et la mesure de chaque lot dit ce qu'il reste du stock à la fin de la partie de référence |
| Le plasma n'est pas minable avant le lot C | L'essai du lot A ne montre pas le plasma miné ; ses carnets ne vivent que de leur stock de départ | Accepté par le propriétaire le 2026-12-23 : le plasma, miné à une unité par tick sans module, viderait son gisement ; il se mine au lot C, au rythme de son module |
| Le changeur oscille d'un module à l'autre | Des allers-retours à quai sans fin, et une partie de référence qui ne mine plus | Seuil `SWITCH_THRESHOLD_BP` ; test de politique où les prix se croisent plusieurs fois |
| Le renommage `ore_a` → `ore_1` touche 101 lignes de scénarios | Une pull request de scénarios longue à relire | Renommage seul, sans autre changement de sens, signalé en tête de la description (point 8 sexdecies) |
| Trois lots, trois régénérations des références | Plus de travail de version qu'un seul bloc | Accepté par le propriétaire le 2026-12-22 (alternative AA) |
| Du travail jeté entre les lots B et A | Les six prix par minerai et le réglage de `consumption_bp` du lot B sont refaits au lot A | Accepté : au lot B, la règle la plus simple (les prix des stations existantes repris de façon cyclique), sans calibrage fin |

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

**(amendement 1)** Les alternatives J et suivantes portent sur l'amendement 1. Le marché à files d'ordres remplace le prix unique des alternatives D et E. L'alternative A, rejetée par le document d'origine (« tout le marché dans J1, offres des joueurs et des PNJ comprises »), est désormais retenue : le propriétaire a décidé le 2026-12-10 que J1 absorbe les échanges entre joueurs et PNJ (alternative K, ADR 0016).

### Alternative J (amendement 1) : garder le marché de J1 et corriger seulement l'écran

*   **Avantage :** J1 est livré bien plus tôt ; les règles ne changent pas.
*   **Inconvénient :** le prix unique cache les acheteurs et les vendeurs, ce que le propriétaire a reproché au marché.
*   **Raison du rejet :** le constat « le prix unique cache ce qui se passe » (The Problem) ; le propriétaire veut les files d'ordres (2026-12-09).

### Alternative K (amendement 1) : des files d'ordres avec seulement les stations et le joueur

*   **Avantage :** pas de PNJ transporteur à écrire ; les échanges entre joueurs et PNJ restent en J2.
*   **Inconvénient :** personne d'autre que les stations n'est en face du joueur.
*   **Raison du rejet :** le constat « le joueur est seul en face des stations », et l'ADR 0014.

### Alternative L (amendement 1) : tout l'amendement en un seul bloc

*   **Avantage :** une seule version des règles et une seule régénération des références pour les files d'ordres, les 14 ressources, le monde de 60 systèmes, les modules et le loyer.
*   **Inconvénient :** la partie d'essai ne revient qu'après une très grosse pull request ; si elle échoue, on ne sait pas quelle pièce en est la cause. La revue EGM du 2026-12-10 a aussi relevé que le loyer, les modules et le monde agrandi ne répondent à aucun constat de la partie d'essai.
*   **Raison du rejet :** décision du propriétaire (2026-12-10), après la revue. Les mécaniques retirées passent à un amendement suivant, avec sa propre partie d'essai.

### Alternative M (amendement 1) : un bloc, avec une partie d'essai au milieu

*   **Avantage :** moins de réécriture que le découpage.
*   **Inconvénient :** la partie d'essai du milieu ne vient qu'après la réécriture complète du document, et les deux moitiés restent revues ensemble : une erreur dans l'une retarde l'autre.
*   **Raison du rejet :** même raison qu'à l'alternative L.

### Alternative N (amendement 1) : un seul ordre plafonné par côté pour chaque station

*   **Avantage :** une ligne par station, la plus lisible.
*   **Inconvénient :** une grosse vente prend plusieurs ticks, le plafond est un réglage de plus, et le prix ne réagit qu'au tick suivant.
*   **Raison du rejet :** le propriétaire a choisi l'échelle, qui garde la courbe et montre la profondeur (2026-12-10).

### Alternative O (amendement 1) : une offre élastique, exécutée le long de la courbe

*   **Avantage :** exact, et une ligne par côté.
*   **Inconvénient :** exception à « exécuté au prix de l'offre » ; l'écran doit afficher un prix moyen estimé.
*   **Raison du rejet :** même raison qu'à l'alternative N.

### Alternative P (amendement 1) : sans frais, avec une seule durée d'ordre

*   **Avantage :** moins de règles et de tests ; les ordres oubliés expirent quand même.
*   **Inconvénient :** rien ne freine les changements de prix incessants, à part le budget d'actions.
*   **Raison du rejet :** le propriétaire garde les frais et les trois durées, avec les règles corrigées (2026-12-10).

### Alternative Q (amendement 1) : ni frais ni expiration

*   **Avantage :** le plus simple ; seul le plafond d'ordres borne l'état.
*   **Inconvénient :** des ordres oubliés restent dans les files ; l'expiration n'est jouée par personne.
*   **Raison du rejet :** même raison qu'à l'alternative P.

### Alternative R (amendement 1) : des frais sur la valeur de tout l'ordre, au prix limite

*   **Avantage :** une seule formule, connue avant l'envoi.
*   **Inconvénient :** un ordre exécuté en entier tout de suite paie des frais sans jamais entrer en file ; le montant dépend d'un prix limite qui n'est pas celui de l'échange.
*   **Raison du rejet :** les frais paient la place dans la file : seule la part qui y entre les paie (2026-12-10).

### Alternative S (amendement 1) : un hangar au volume limité, ou payant

*   **Avantage :** le stockage devient un choix.
*   **Inconvénient :** un loyer, un état « retrait seulement » ou une réservation de place ; des exceptions dans le rapprochement, qu'aucun PNJ ne joue encore.
*   **Raison du rejet :** passé à l'amendement suivant (2026-12-10). Dans l'amendement 1, le hangar est gratuit et sans limite.

### Alternative T (amendement 1) : « à quai » sans amarrage dans le noyau

*   **Avantage :** aucun ordre ni refus nouveau : être arrêté dans le système d'une station suffit, et l'écran de station s'ouvre par une touche.
*   **Inconvénient :** « entrer à quai » ne serait qu'un changement d'écran ; deux stations dans un même système demanderont plus tard de changer les ordres.
*   **Raison du rejet :** le propriétaire garde l'amarrage dans le noyau (2026-12-10, avant et après la revue EGM), fidèle à « entrer à quai » des maquettes, au prix d'une mécanique de plus, jouée par les PNJ.

### Alternative U (amendement 1) : un teneur de marché, en plus du transporteur

*   **Avantage :** des ordres d'acteurs en permanence dans les files.
*   **Inconvénient :** simulé le 2026-12-10, il perd à chaque échange : l'écart entre les offres d'achat et de vente d'une station est plus petit que la taxe de 10 %. Les échelles des stations tiennent déjà ce rôle.
*   **Raison du rejet :** décision du propriétaire (2026-12-10), après la simulation.

### Alternative V (amendement 1) : garder l'échelle des stations dans l'état

*   **Avantage :** les offres des stations seraient des ordres comme les autres, avec leur ancienneté.
*   **Inconvénient :** l'état grossit d'une dizaine de lignes par station et par objet, à réécrire à chaque tick, et peut diverger du stock.
*   **Raison du rejet :** l'échelle se déduit du stock à tout moment ; la recalculer évite de garder deux fois la même information.

### Alternative W (amendement 1) : garder `Sell` et `Buy` à côté des ordres de marché

*   **Avantage :** les scénarios de J1 et le PNJ mineur changent moins.
*   **Inconvénient :** deux chemins pour échanger, dont un qui contourne les files ; deux fois plus de règles et de tests.
*   **Raison du rejet :** un échange immédiat est un ordre de marché dont le prix rencontre déjà la file : un seul chemin suffit.

### Alternative X (amendement 1) : livrer un achat dans la soute quand le vaisseau est à quai

*   **Avantage :** une action de moins pour le joueur.
*   **Inconvénient :** deux destinations possibles selon l'endroit où est le vaisseau au tick de l'exécution, et un cas de soute pleine à traiter.
*   **Raison du rejet :** une seule destination est plus simple à expliquer et à tester. À revoir si la partie d'essai trouve le chargement trop lourd.

### Alternative Y (amendement 1) : montrer chaque ordre dans le carnet, et non des niveaux de prix

*   **Avantage :** le détail complet de la file.
*   **Inconvénient :** l'observation grossit avec le nombre d'ordres, sans borne fixe.
*   **Raison du rejet :** 10 niveaux agrégés par côté donnent le prix, la profondeur et qui est là, avec une taille bornée.

### Alternative Z (amendement 1) : cacher le type d'acteur dans les carnets

*   **Avantage :** aucun ordre ne révèle la présence d'un acteur dans une station (ADR 0005).
*   **Inconvénient :** le joueur ne voit plus qui est dans la file, ce que demande l'objectif 6.
*   **Raison du rejet :** le type d'acteur est déjà public selon le niveau 1 ; la conséquence est écrite au Technical Plan, point 5.

**(amendement 2)** Les alternatives AA et suivantes portent sur l'amendement 2.

### Alternative AA (amendement 2) : tout l'amendement en un seul bloc

*   **Avantage :** une seule pull request de fonctionnalité, une seule version des règles, une seule régénération des références et une seule partie d'essai, comme l'amendement 1. Moins de travail de version.
*   **Inconvénient :** le périmètre est large ; un seul essai à la fin ne dirait pas laquelle des mécaniques pose problème.
*   **Raison du rejet :** décision du propriétaire du 2026-12-22 : trois lots, au prix de trois régénérations des références.

### Alternative AB (amendement 2) : les ressources d'abord, sur le monde actuel

*   **Avantage :** le lot A avant le lot B, en autorisant plusieurs gisements par système ; l'essai du premier lot montrerait déjà les 14 ressources.
*   **Inconvénient :** une règle temporaire dans `core`, à retirer au lot suivant ; la carte de 8 à 12 systèmes porterait 37 gisements pendant un lot.
*   **Raison du rejet :** décision du propriétaire du 2026-12-22 : le lot B d'abord.

### Alternative AC (amendement 2) : la taille du monde et les ressources dans un même lot

*   **Avantage :** deux lots au lieu de trois, un lot « monde » puis les modules ; un essai et une régénération de moins.
*   **Inconvénient :** le premier lot serait gros (génération, ADR 0019, réglages, mesure de l'observation), et un essai raté y mêlerait deux causes.
*   **Raison du rejet :** décision du propriétaire du 2026-12-22 : trois lots.

### Alternative AD (amendement 2) : des PNJ qui achètent leur module

*   **Avantage :** tout vaisseau part avec le module de minerai, et un mineur de gaz ou de plasma achète son module dans une station qui en vend. Toute la boucle est jouée, marché des modules compris.
*   **Inconvénient :** le stock de modules est fini (3 à 5 par station) ; s'il s'épuise, un PNJ reste mineur de minerai sans que rien ne le montre. Chaque mineur doit d'abord gagner le prix de son module (16 000 à 60 000), ce qui retarde le gaz et le plasma dans la partie de référence.
*   **Raison du rejet :** décision du propriétaire du 2026-12-22 : les mineurs partent équipés. Seul le changeur achète ses modules de gaz (décision du 2026-12-23).

### Alternative AE (amendement 2) : des PNJ équipés, sans montage

*   **Avantage :** les mineurs partent équipés, et aucun PNJ ne monte ni ne démonte ; seuls les scénarios éprouvent `FitModule` et `UnfitModule`. Moins de code.
*   **Inconvénient :** c'est une exception à l'ADR 0014 : la mécanique ne serait jamais jouée dans la partie de référence.
*   **Raison du rejet :** décision du propriétaire du 2026-12-22 : un changeur joue le montage.

### Alternative AF (amendement 2) : des caches par valeur dans `observe`

*   **Avantage :** le prototype garde, dans des dictionnaires du module `observe`, les vues et les carnets déjà calculés, par la valeur de ce dont ils dépendent. Peu de code.
*   **Inconvénient :** c'est un état global modifiable dans `core`, vidé quand il atteint 100 000 entrées. Sa justesse dépend de clés complètes : une clé incomplète rend une observation fausse sans aucune erreur.
*   **Raison du rejet :** décision du propriétaire du 2026-12-22 : mesurer d'abord, puis, si besoin, la partie publique en paramètre facultatif.

### Alternative AG (amendement 2) : une partie de référence plus courte

*   **Avantage :** garder `observe` tel quel, avec moins de ticks (par exemple 30 000). Aucun code de plus.
*   **Inconvénient :** la stabilité de l'économie (objectif 9) se mesurerait sur moins de temps, et le plasma, reconstitué tous les 50 000 ticks, n'y ferait jamais un cycle.
*   **Raison du rejet :** rejet à la rédaction du 2026-12-22, dans le brouillon approuvé par le propriétaire : la partie de référence garde 100 000 ticks.

### Alternative AH (amendement 2) : 11 à 13 stations

*   **Avantage :** l'ébauche d'ADR et la simulation du 2026-12-10 : plus de stations, chacune moins chargée, des trajets plus courts.
*   **Inconvénient :** à l'essai, trop de stations.
*   **Raison du rejet :** décision du propriétaire du 2026-12-20, après l'essai : 4 à 6 stations.

### Alternative AI (amendement 2) : un monde plus grand, mais fixe

*   **Avantage :** un seul monde, écrit dans les réglages : une seule carte à régler et à mesurer.
*   **Inconvénient :** les scénarios et les mesures ne couvriraient qu'une carte, alors que l'ADR 0004 a choisi des mondes tirés par la graine.
*   **Raison du rejet :** décision du propriétaire du 2026-12-10 (ébauche d'ADR, option c écartée), reprise par l'ADR 0019.

### Alternative AJ (amendement 2) : choisir ses modules à la création

*   **Avantage :** le prototype laisse `CreateCharacter` choisir les modules du vaisseau de départ, ce qui équipe les PNJ simplement.
*   **Inconvénient :** tout client passe par la même porte (niveau 1, principe 4), et pourrait donc se donner un module de plasma (60 000) sans le payer ; les modules ainsi créés n'entreraient pas dans le terme « dotations » de la conservation.
*   **Raison du rejet :** rejet à la rédaction du 2026-12-22, dans le brouillon approuvé par le propriétaire : les dotations d'objets passent par `step` et `ItemGranted` (Technical Plan, point 3).

### Alternative AK (amendement 2) : un seul emplacement de module

*   **Avantage :** la décision du 2026-12-10 parlait d'un module par vaisseau. Plus simple à afficher et à expliquer.
*   **Inconvénient :** aucun choix d'équipement : ni doubler le rythme avec deux modules de la même sorte, ni miner deux sortes sans repasser à quai.
*   **Raison du rejet :** décision du propriétaire avec le prototype, essayé le 2026-12-20 : deux emplacements, pour un premier choix entre vitesse et souplesse.

### Alternative AL (amendement 2) : le loyer du hangar et le « retrait seulement » dans cet amendement

*   **Avantage :** décidés le 2026-12-10, et renvoyés par l'amendement 1 à un amendement suivant ; ils donneraient un coût au stockage.
*   **Inconvénient :** le périmètre est déjà large, et aucun PNJ ne les jouerait encore.
*   **Raison du rejet :** rejet à la rédaction du 2026-12-22, dans le brouillon approuvé par le propriétaire : il ne les a pas demandés pour cet amendement. Le hangar reste gratuit et sans limite.

### Alternative AM (amendement 2) : un module monté qui occupe la soute

*   **Avantage :** une seule mesure du volume, sans emplacement à part ; un module monté se compte comme un objet en soute.
*   **Inconvénient :** deux modules (100 de volume) prendraient une part de la soute de chaque mineur, et le joueur ne verrait pas pourquoi sa soute est pleine plus tôt.
*   **Raison du rejet :** décision du propriétaire du 2026-12-22 : un module monté occupe un emplacement, pas la soute (Technical Plan, point 3).

### Alternative AN (amendement 2) : chaque station échange tous les objets

*   **Avantage :** le tirage des objets échangés disparaît ; tout objet se vend partout.
*   **Inconvénient :** avec 14 ressources, les stations ne se distinguent que par leurs coefficients de prix ; le transporteur et le joueur ont moins de raisons de choisir une station éloignée.
*   **Raison du rejet :** demande du propriétaire pour l'amendement 2, reprise du prototype : chaque station échange une partie des objets, avec un coefficient de prix par objet (objectif 24).

### Alternative AO (amendement 2) : une période de minage par sorte dès le lot A

*   **Avantage :** dès le lot A, chaque sorte a sa période sans module (minerai 1, gaz 2, plasma 20) ; l'économie du lot A ressemble déjà à celle du lot C, plasma compris.
*   **Inconvénient :** un réglage de plus au lot A, que le lot C déplace vers les modules.
*   **Raison du rejet :** décision du propriétaire du 2026-12-23 : le gisement de plasma n'arrive qu'au lot C. Il n'y a ainsi aucun réglage de minage à ajouter au lot A puis à déplacer vers les modules au lot C, au prix d'un plasma qui n'est miné qu'à partir du lot C.

## Detailed Implementation Plan

Le plan suit le circuit des pull requests de `CLAUDE.md`. Les contrôles obligatoires réussissent sur chaque pull request. Les points se font dans l'ordre. Un fichier cité sans dossier est dans le même dossier que le précédent.

**Difficulté principale :** des tests protégés emploient les noms actuels (`ore_prices`, `Sell.ore_id`, `ORE_SALE`), et une pull request de fonctionnalité ne peut pas les modifier. Les points 3 et 4 les rendent donc valables avant et après le changement. L'agent de code les essaie sur une branche locale du point 5, avant de demander leur fusion.

**(amendement 1)** Le plan de J1 reste en vigueur pour les points 1 à 8, livrés. Les actions de l'amendement s'insèrent entre les points 8 et 9 : elles sont numérotées de 8 bis à 8 nonies, dans les paliers 3 bis à 3 quater ; le point 8 quater bis est ajouté au point 8 quinquies. Le point 9 est précisé. Le circuit des pull requests de `CLAUDE.md` s'applique. Un fichier cité sans dossier est dans le même dossier que le précédent.

**Difficulté principale de l'amendement :** des tests protégés emploient des noms que l'amendement retire (`Sell`, `Buy`, `Sale`, `Purchase`, `STOCK_TOO_LOW`), et font vendre des vaisseaux qui ne sont pas amarrés. Une pull request de fonctionnalité ne peut pas les modifier. Quatre moyens les gardent valables avant et après le changement :
- les champs nouveaux de l'état et des empreintes ont une valeur par défaut (Technical Plan, point 3) : les états que ces tests construisent restent valables ;
- la liste des objets, les gisements et le minage ne changent pas ;
- l'événement privé `OrderFilled` reprend les champs de `Sale` (`quantity`, `payment`, `tax`), une ligne par ordre et par tick : les étapes qui lisent une vente ne changent que leur test de type ;
- les réglages, ordres et événements de commerce que ces tests construisent passent par `compat_j1.py` (point 8 quater), qui suit les noms que le code déclare.

L'agent de code fait passer toute la suite de tests sur une branche locale qui contient le code du point 8 sexies, avant de demander la fusion des points 8 quater et 8 quinquies.

**(amendement 2)** Les paliers suivent ceux de l'amendement 1 : 3 quinquies (documents), puis un palier par lot (3 sexies à 3 octies). Chaque lot a, dans l'ordre : sa pull request de scénarios ; une pull request protégée pour les bornes de l'économie, plus une pour l'outillage au lot C ; sa pull request de fonctionnalité. Le palier 3 octies bis donne les versions de chaque lot ; il n'ouvre aucune pull request. Les points prennent la suite de 8 nonies, mais ne s'exécutent pas dans l'ordre des numéros : l'ordre d'exécution est donné sous le tableau des lots. Une seule pull request de chaque type est ouverte à la fois. Chaque pull request de fonctionnalité qui change ce que voit ou fait le joueur ajoute sa situation d'essai, et sa description donne la commande `make essai` (ADR 0017). Le lot suivant ne commence qu'après l'essai du précédent par le propriétaire.

Décidé par le propriétaire le 2026-12-22 : le lot B, puis le lot A, puis le lot C. Chaque lot laisse le jeu jouable, change `rules_version` et régénère les références (outil du niveau 2 de M1).

| Lot | Contenu | Points du Technical Plan touchés | Préalable |
| :-- | :-- | :-- | :-- |
| B, la taille du monde | 55 à 65 systèmes, 4 à 6 stations, 22 à 26 PNJ dont 4 transporteurs ; la mesure de `panneau`, et la partie publique de l'observation partagée si `panneau` dépasse 8 minutes | 1, 3, 5, 6, 7, 8, 9 | ADR 0019 acceptée |
| A, les ressources | 14 ressources et leur sorte ; un gisement au plus par système ; objets échangés et coefficients de prix par station ; stock de départ tiré par station | 1, 2, 3, 4, 5, 6, 7, 8 | lot B fusionné |
| C, les modules | emplacements, `FitModule` et `UnfitModule`, minage par module, stock de modules, PNJ équipés et changeur, service Équipement | 1, 2, 3, 4, 5, 6, 7, 8 | lot A fusionné |

**Ordre d'exécution :**
1. Documents : 8 decies, puis 8 undecies.
2. Lot B : 8 terdecies (scénarios), 8 quindecies (bornes, protégée), puis 8 quaterdecies (code), qui contient 8 duodecies.
3. Lot A : 8 sexdecies (scénarios), 8 septdecies bis (bornes, protégée), puis 8 septdecies (code).
4. Lot C : 8 octodecies (scénarios), 8 novodecies bis (bornes, protégée), 8 novodecies ter (outillage, protégée), puis 8 novodecies (code).

Deux pull requests protégées ne sont jamais ouvertes ensemble : 8 novodecies ter suit la fusion de 8 novodecies bis.

**Difficulté principale de l'amendement 2.** Des tests protégés (étapes des scénarios, `tests/economie/`, `tests/rejeu/`) :
- construisent `Tunables`, `Item`, `Station` et `Ship` champ par champ ;
- emploient les clés `ore_a` et `ore_b` ;
- lisent des réglages que le lot A retire ou déplace (`base_prices`, `start_stock`, `deposit_stock`, `regen_ticks`), puis le lot C (`mining_rate`, `full_stock`, `ladder_block`).

Une pull request de fonctionnalité ne peut pas les modifier, et la pull request de scénarios d'un lot est fusionnée avant son code. Trois moyens les gardent valables avant et après chaque lot (décision du propriétaire du 2026-12-23) :
- `tests/scenarios/steps/compat_j1.py` reste jusqu'à la fin du lot C. Les pull requests de scénarios des lots A et C l'étendent : il lit et construit `Tunables`, `Item`, `Station` et `Ship` sous leurs deux formes, selon les noms que le code déclare, comme à l'amendement 1. Les étapes, `tests/economie/` et `tests/rejeu/` ne touchent ces noms que par lui. Il est retiré après la fusion du lot C par les deux premières pull requests de tests qui suivent : la protégée d'abord (`tests/economie/`, `tests/rejeu/`), puis celle de scénarios (palier 4) ;
- les champs nouveaux de l'état, des objets et des réglages ont une valeur par défaut qui garde le comportement de l'amendement 1 (« Interfaces (amendement 2) »), sauf `Item.base_price`, qui remplace `base_prices`, et `Item.deposits`, que les réglages de test donnent à chaque ressource : un état ou des réglages construits sans eux restent valables ;
- chaque fichier protégé qu'un lot casse est modifié dans la pull request protégée ou de scénarios de ce lot, listée ci-dessous.

L'agent de code fait passer toute la suite de tests sur une branche locale qui contient le code du lot, avant de demander la fusion de chaque pull request protégée ou de scénarios de ce lot.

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

### Interfaces (amendement 1)

Les tests des points 8 quater et 8 quinquies sont écrits avant le code. Ils emploient les noms suivants. Les montants sont en unités d'argent entières ; les prix unitaires en centièmes.

**Les réglages** (`core/tunables.py`, `tunables.toml`) ; ceux de J1 ne changent pas :

| Nom | Valeur | Sens |
| :-- | --: | :-- |
| `ladder_steps` | 5 | nombre d'offres de l'échelle, de chaque côté |
| `ladder_block` | 1000 | quantité d'une offre de l'échelle |
| `order_fee_bp` | 100 | frais de mise en file, en dix-millièmes de la valeur de la part qui entre en file |
| `order_durations` | (28800, 86400, 201600) | durées permises d'un ordre de marché, en ticks |
| `max_open_orders` | 50 | nombre maximal d'ordres en file par acteur |
| `hauler_count` | 1 | nombre de PNJ transporteurs, compté parmi les PNJ (`npc_min` à `npc_max`, ADR 0004) |
| `npc_start_money` | 60000 | dotation de chaque PNJ à sa création, réglage de développement (Technical Plan, point 1) |

`Item` (`schema/market.py`) gagne `start_stock` : stock de départ de l'objet dans chaque station, 0 par défaut. Il est public, avec la liste des objets (`PublicTunablesView.items`) : c'est voulu, puisque le stock de départ se voit dans les carnets.

Sont refusés au chargement, en plus des contrôles de J1 : `ladder_steps` ou `ladder_block` inférieur à 1 ; une liste de durées vide, ou une durée inférieure à 1 ; `max_open_orders` inférieur à 1 ; `hauler_count` négatif ou plus grand que `npc_min` ; `npc_start_money` ou `start_stock` négatif. `order_fee_bp` à 0 est permis.

**Les calculs partagés** (`schema/market.py`, ajoutés ; ADR 0015) ; ils emploient `purchase_cost` et `sale_amount` de J1 :

| Fonction | Rend |
| :-- | :-- |
| `station_asks(base, stock, rules, steps, block)` | les offres de vente de la station : tuple de (prix en centièmes, quantité), du moins cher au plus cher. Offre k, pour k de 0 à `steps` − 1 : quantité q = min(block, stock − k × block) ; les offres de quantité nulle ou négative sont omises ; prix = `purchase_cost(base, stock − k × block, q, rules)` × 100 ÷ q, arrondi vers le haut |
| `station_bids(base, stock, rules, steps, block)` | les offres d'achat : (prix, quantité), du plus cher au moins cher. Offre k, pour k de 0 à `steps` − 1 : quantité block ; prix = `sale_amount(base, stock + k × block, block, rules)` × 100 ÷ block, arrondi vers le bas |
| `trade_amount(quantity, price)` | quantité × prix ÷ 100, arrondi vers le bas : ce que paie l'acheteur |
| `escrow_amount(quantity, limit_price)` | quantité × prix limite ÷ 100, arrondi vers le haut : le séquestre d'un ordre d'achat |
| `order_fee(queued_quantity, limit_price, fee_bp)` | `queued_quantity` × prix limite × `fee_bp` ÷ 1 000 000, arrondi vers le haut ; au moins 1 si `fee_bp` est positif, 0 si `fee_bp` vaut 0 : les frais de la part qui entre en file, en unités d'argent |

**L'état** (`core/state.py`) ; tous les champs nouveaux ont une valeur par défaut :

| Nom | Champs (classe de visibilité) |
| :-- | :-- |
| `Ship` | ajoute `docked_station_id` (de proximité), `None` par défaut |
| `OpenOrder` (nouveau) | `id`, `actor_kind`, `station_id`, `item_id`, `side`, `limit_price`, `remaining`, `arrival_tick`, `rank` (publics) ; `actor_id`, `ship_id`, `expiry_tick`, `escrow` (privés) |
| `Hangar` (nouveau) | `actor_id`, `station_id`, `quantities` (privés) |
| `State` | ajoute, à la fin, `open_orders` (triés par `id`), `hangars` (triés par `actor_id` puis `station_id`) et `next_order_id` (1 par défaut) |

`Fingerprints` (`core/fingerprints.py`) gagne, à la fin, `open_orders: str = ""` (la table et `next_order_id`) et `hangars: str = ""`.

**Les ordres** (`schema/orders.py`) ; `Sell` et `Buy` disparaissent. Les étiquettes msgspec suivent la forme existante :

| Ordre | Étiquette | Champs |
| :-- | :-- | :-- |
| `Dock` | `dock` | `ship_id`, `station_id` |
| `Undock` | `undock` | `ship_id` |
| `PlaceOrder` | `place_order` | `ship_id`, `side`, `item_id`, `quantity`, `limit_price`, `duration_ticks`, `source` (lu pour une vente seulement) |
| `CancelOrder` | `cancel_order` | `ship_id`, `open_order_id` |
| `Transfer` | `transfer` | `ship_id`, `item_id`, `quantity`, `direction` |

Les énumérations suivent la forme d'`ActorKind`. `Side` (`BUY = "buy"`, `SELL = "sell"`), `Source` (`CARGO = "cargo"`, `HANGAR = "hangar"`) et `Direction` (`LOAD = "load"` : du hangar vers la soute ; `UNLOAD = "unload"` : l'inverse) sont dans `schema/orders.py` ; `Holder` (`STATION = "station"`, `HUMAN = "human"`, `AI_PLAYER = "ai_player"`, `NPC = "npc"`) est dans `schema/market.py`.

**Les refus** (`schema/results.py`). Ajoutés : `SHIP_DOCKED`, `UNKNOWN_STATION`, `UNKNOWN_ORDER`, `NOT_ORDER_OWNER`, `TOO_MANY_ORDERS`, `UNKNOWN_DURATION`, `PRICE_NOT_POSITIVE`, `QUANTITY_EXCEEDS_HANGAR`. `STOCK_TOO_LOW` disparaît : un achat plus grand que l'offre s'exécute en partie, et le reste attend.

`NOT_AT_STATION` veut désormais dire : amarré à aucune station (`Undock`, `PlaceOrder`, `Transfer`), ou pas amarré à la station de l'ordre en file (`CancelOrder`).

**Moment des contrôles.** Les contrôles communs de J1 (format, numéro, quota, acteur, catégorie, vaisseau inconnu, propriétaire, `SUPERSEDED`) s'appliquent d'abord. Puis, selon le type d'ordre, ceux du tableau, dans sa séquence. Ils se font dans `_examiner`, sur l'état du début du tick, comme `_refus_d_etat` à J1. Les contrôles qui dépendent de l'argent, de la marchandise et du carnet (marqués « au passage ») sont refaits au moment où l'ordre passe, à la phase des échanges, sur l'état de ce moment, comme l'achat à J1 (`_refus_d_achat`). Le résultat de l'ordre est écrit à ce moment-là.

| Ordre | Contrôles, dans l'ordre |
| :-- | :-- |
| `Move`, `Mine` | `SHIP_DOCKED`, puis ceux de J1 |
| `Dock` | `SHIP_EN_ROUTE`, `SHIP_DOCKED`, `UNKNOWN_STATION` (inconnue ou hors du système du vaisseau), `NO_ACTION_LEFT` |
| `Undock` | `NOT_AT_STATION`, `NO_ACTION_LEFT` |
| `PlaceOrder` | 1. `NOT_AT_STATION` ; 2. `QUANTITY_NOT_POSITIVE` ; 3. `UNKNOWN_ITEM` ; 4. `PRICE_NOT_POSITIVE` ; 5. `UNKNOWN_DURATION` ; 6. `NO_ACTION_LEFT` ; 7. au passage, pour une vente : `QUANTITY_EXCEEDS_CARGO` ou `QUANTITY_EXCEEDS_HANGAR` selon la source ; 8. au passage : le rapprochement est calculé sans rien modifier ; si un reste doit entrer en file alors que l'acteur a déjà `max_open_orders` ordres en file, `TOO_MANY_ORDERS`, sans aucune exécution ; 9. au passage : `INSUFFICIENT_FUNDS` si le portefeuille ne couvre pas, pour un achat, le paiement des exécutions plus le séquestre et les frais du reste, et pour une vente, les frais du reste |
| `CancelOrder` | `UNKNOWN_ORDER`, `NOT_ORDER_OWNER`, `NOT_AT_STATION`, `NO_ACTION_LEFT` |
| `Transfer` | `NOT_AT_STATION`, `QUANTITY_NOT_POSITIVE`, `UNKNOWN_ITEM`, `NO_ACTION_LEFT` ; puis au passage `QUANTITY_EXCEEDS_HANGAR` et `CARGO_FULL` (sans place pour toute la quantité : aucun chargement partiel) pour un chargement, `QUANTITY_EXCEEDS_CARGO` pour un déchargement |

Un ordre ne rencontre jamais un ordre du même acteur : il passe à l'offre suivante.

**Les événements** (`schema/events.py`) ; `Sale` et `Purchase` disparaissent. Les champs nouveaux sont des entiers, des énumérations ou `None` :

| Événement | Étiquette | Visibilité | Champs |
| :-- | :-- | :-- | :-- |
| `Trade` | `trade` | public | `station_id`, `item_id`, `quantity`, `price`, `buyer_kind`, `seller_kind` (`Holder`) ; un par exécution |
| `OrderFilled` | `order_filled` | privé | `ship_id`, `open_order_id` (`None` pour la part exécutée tout de suite), `station_id`, `item_id`, `side`, `quantity`, `payment` (payé par l'acheteur), `tax` (payée par le vendeur ; 0 côté acheteur), `counterparty` (`Holder`) ; un par ordre, par tick et par `Holder` de la contrepartie, qui totalise les exécutions de ce groupe |
| `OrderPlaced` | `order_placed` | privé | `open_order_id`, `station_id`, `item_id`, `side`, `quantity`, `limit_price`, `expiry_tick`, `fee` ; émis quand une part entre en file |
| `OrderCancelled`, `OrderExpired` | `order_cancelled`, `order_expired` | privé | `open_order_id`, `returned_quantity`, `returned_money` |
| `Transferred` | `transferred` | privé | `ship_id`, `station_id`, `item_id`, `quantity`, `direction` |
| `Docked`, `Undocked` | `docked`, `undocked` | de proximité | `ship_id`, `system_id`, `station_id` ; `observe` lit `system_id` pour la proximité |

Enveloppe : pour `Trade`, `actor_id`, `actor_kind`, `policy_id`, `policy_version` et `causation_id` sont à `None`. Pour les autres, l'acteur est celui de l'ordre ou du vaisseau.

**Le registre** (`schema/ledger.py`) : motifs ajoutés, après les trois de J1, dans cet ordre : `ORDER_ESCROW` (portefeuille → séquestre), `ESCROW_RELEASE` (séquestre → portefeuille), `TRADE_PAYMENT` (portefeuille de l'acheteur → portefeuille du vendeur), `ORDER_FEE` (portefeuille → destruction), `STARTING_GRANT` (émission → portefeuille, dotation d'un PNJ). Les motifs de destruction restent la taxe, l'achat à une station et les frais. Les exécutions d'un ordre contre l'échelle d'une station, dans un même tick, sont réglées ensemble : une écriture de paiement et une écriture de taxe pour leur total, la taxe étant calculée sur ce total. Chaque écriture est émise dans l'enveloppe de l'acteur du compte débité, ou de l'acteur crédité quand le compte débité est l'émission :

| Cas | Écritures |
| :-- | :-- |
| achat d'un acteur, entrant, contre une station | `ITEM_PURCHASE` : portefeuille → destruction |
| achat d'un acteur en file, exécuté par une station | `ESCROW_RELEASE` du montant payé, puis `ITEM_PURCHASE` |
| vente d'un acteur, entrante ou en file, contre une station | `ITEM_SALE` : émission → portefeuille, puis `SALE_TAX` : portefeuille → destruction |
| achat entrant contre la vente en file d'un acteur | `TRADE_PAYMENT`, puis `SALE_TAX` côté vendeur |
| vente entrante contre l'achat en file d'un acteur | `ESCROW_RELEASE` côté acheteur, puis `TRADE_PAYMENT`, puis `SALE_TAX` côté vendeur |
| part d'un ordre qui entre en file | `ORDER_FEE` si les frais sont positifs ; pour un achat, aussi `ORDER_ESCROW` du séquestre |
| après une exécution d'un achat en file | `ESCROW_RELEASE` de ce qui dépasse le séquestre de la quantité restante |
| annulation ou expiration d'un achat | `ESCROW_RELEASE` du reste |
| création d'un PNJ, si `npc_start_money` est positif | `STARTING_GRANT` |

**L'observation** (`schema/observation.py`) :

| Nom | Champs |
| :-- | :-- |
| `LevelView` | `price`, `quantity`, `holders` : les `Holder` présents à ce prix, dans l'ordre de déclaration de `Holder`, sans doublon |
| `BookView` | `station_id`, `item_id`, `bids`, `asks` : au plus 10 `LevelView` chacun, du meilleur au moins bon |
| `OwnOrderView` | les champs de `OpenOrder` |
| `HangarView` | `station_id`, `quantities` |
| `Observation` | ajoute `books`, `own_orders`, `hangars`, avant `public_tunables`, qui reste le dernier champ |
| `OwnShipView`, `OtherShipView` | ajoutent `docked_station_id` |
| `PublicTunablesView` | ajoute `ladder_steps`, `ladder_block`, `order_fee_bp`, `order_durations`, `max_open_orders` |

**Le cœur du marché** (`core/market/`) :

| Fonction | Signature et rôle |
| :-- | :-- |
| `ladder` | `ladder(station, item_id, tunables) -> tuple[tuple[Offer, ...], tuple[Offer, ...]]` : l'échelle d'achat et de vente, par `station_bids` et `station_asks` |
| `match` | `match(state, incoming: Incoming, tunables: Tunables) -> tuple[tuple[Fill, ...], int]` (**corrigé au point 8 quinquies** : l'échelle d'une station se calcule avec les réglages). `Incoming` porte l'acteur et le vaisseau, ou la station, puis le côté, l'objet, la station, la quantité et le prix limite. `Fill` porte la contrepartie (identifiant d'un ordre en file, ou la station), la quantité et le prix. L'entier rendu est le reste. Elle ne modifie pas l'état. Au règlement, le reste de l'échelle d'une station n'entre pas en file |
| `fee` | `fee(queued_quantity, limit_price, tunables) -> int` : appelle `order_fee` |
| `expired` | `expired(state, tick) -> tuple[OpenOrder, ...]` : les ordres dont le tick d'expiration vaut `tick` |
| `transfer` | `transfer(state, ship, item_id, quantity, direction) -> State` |
| `dock`, `undock` | `dock(state, ship, station_id) -> State`, `undock(state, ship) -> State` |

**(ajouté au point 8 quinquies)** `carnets(state, tunables) -> tuple[BookView, ...]`, dans `core/observe.py` et non dans `core/market/` : les carnets de chaque station et de chaque objet, dans l'ordre des identifiants. `observe(state, actor_id, tunables, books=None)` les reçoit déjà calculés, ou les calcule. Les carnets sont publics : le serveur les calcule une fois par tick pour toutes les vues. Sans cela, la partie générée était environ cinq fois plus lente (5 000 ticks : 2,7 s au lieu de 13 s, sous profileur).

**Les politiques** (`policies/`) :

| Politique | `policy_id` | Constante de version | Choix des PNJ |
| :-- | :-- | :-- | :-- |
| mineur | `scripted_miner` | `POLICY_VERSION = 4` | les PNJ, sauf les `hauler_count` de plus grands identifiants |
| transporteur | `hauler` | `HAULER_POLICY_VERSION = 1` | les `hauler_count` PNJ de plus grands identifiants |

La constante du transporteur a un nom distinct, parce que `.github/scripts/versions.py` range les versions par nom de constante. `hauler.decide(observation, seen_empty) -> tuple[tuple[Order, ...], frozenset[int]]` a le type `Politique` de `NpcHost` ; il rend `seen_empty` inchangé. `policies/roles.py` (nouveau) : `decide_for(npc_ids, hauler_count) -> dict[int, Politique]`. `tools/generated_game.py` et `__main__.py` l'appellent avec le réglage, et passent à `NpcHost`, qui ne change pas, la fonction de chaque PNJ : `clients` n'importe pas `core` (contrat d'imports).

**Le client** :

| Nom | Rôle |
| :-- | :-- |
| `layout.SCREENS` | la liste des cadres de chaque écran (carte, marché, station) : nom, colonne, ligne, largeur, hauteur |
| `units.THINGS` | dictionnaire à côté d'`ICONES` et de `SYMBOLES_SIMPLES` : pour chaque type d'élément de la carte (système, vaisseau, station, gisement), le couple (glyphe, symbole simple) ; `choisir_symboles` le lit aussi |
| `market.books_for(observation, item_id) -> tuple[StationBook, ...]` | `StationBook` : `station_id`, `best_bid` (meilleure offre d'achat, la plus haute), `bid_quantity`, `best_ask` (meilleure offre de vente, la plus basse), `ask_quantity`, `last_price`, `travel_ticks`, chacun `None` s'il manque ; de la plus proche à la plus lointaine, puis par identifiant de station ; la meilleure offre d'un côté est le premier niveau du carnet observé ; `travel_ticks` vaut le nombre de sauts × `jump_ticks` |
| `market.draft_order(observation, ship, side, item_id, quantity, limit_price, duration) -> Draft` | ce qui se passerait si personne d'autre n'échangeait au même tick : `filled_now`, `average_price`, `queued`, `fee`, `amount` (payé ou reçu), `wallet_after` |
| `ClientModel.dock(station_id)`, `undock()`, `place(side, item_id, quantity, limit_price, duration_ticks, source)`, `cancel(open_order_id)`, `transfer(item_id, quantity, direction)` | rendent `SubmitOrders` ; les champs sont ceux des ordres, sans `ship_id` ; `ClientModel.trade` disparaît ; le modèle reconnaît ses exécutions par les `OrderFilled` et leur `ship_id` |
| `ClientModel.sell_all()` | si le vaisseau n'est pas amarré, met d'abord `Dock` en file ; puis un `PlaceOrder` de vente par objet, le plus gros d'abord, un par tick, au plus bas niveau d'achat du carnet observé qu'il faut atteindre pour tout vendre, de la plus courte durée, depuis la soute |
| `ClientModel.move`, `mine` | si le vaisseau est amarré, mettent d'abord `Undock` en file |
| `price_history.PriceHistory` | `record(observation)` reste, et lit les `Trade` de l'observation ; `slices(station_id, item_id, period)` rend des `Slice` : `first`, `high`, `low`, `last`, `traded` (quantité échangée ; `delivered` devient `traded`) |

`market.py` retire `Offer`, `offers` et `proceeds` ; `reason` et `station_here` restent.

### Interfaces (amendement 2)

Les noms à reprendre tels quels, avec leur lot. Le lot B ne change aucune interface, sauf `observe_public`. Les noms existants sont ceux du code (`core/state.py`, `schema/market.py`, `schema/orders.py`, `schema/events.py`, `schema/observation.py`). Chaque champ nouveau a une valeur par défaut qui garde le comportement de l'amendement 1, sauf `Item.base_price` et `Item.deposits` (Difficulté principale de l'amendement 2). Dans `Item`, `base_price`, obligatoire, suit `volume`, avant les champs à défaut ; les champs nouveaux de `Tunables` vont à la fin.

**Objets (`schema/market.py`).**

| Nom | Lot | Type | Défaut | Sens |
| :-- | :-- | :-- | :-- | :-- |
| `ItemKind` | A | `enum.Enum` : `ORE = "ore"`, `GAS = "gas"`, `PLASMA = "plasma"`, `MODULE = "module"` | | la sorte d'un objet |
| `Item.base_price` | A | `Positif` | aucun | le prix de base, avant coefficient ; remplace `base_prices` |
| `Item.kind` | A | `ItemKind` | `ItemKind.ORE` | |
| `Item.start_stock_min`, `start_stock_max` | A | `Naturel` | 0, 0 | remplacent `start_stock` |
| `Item.deposits` | A | `Naturel` | 0 ; les réglages de test (`compat_j1.py`, `tests/aide_monde.py`, `steps_noyau.py`) en donnent à chaque ressource | gisements de la ressource |
| `Item.deposit_stock`, `Item.regen_ticks` | A | `Naturel \| None`, `Positif \| None` | `None` : la valeur de `Tunables` | |
| `Item.consumed` | A | `bool` | `True` | |
| `Item.stations_trading` | A | `Naturel` | 0 : tiré par `traded_per_station` | |
| `Item.extracts` | C | `ItemKind \| None` | `None` : pas un module d'extraction | la sorte extraite |
| `Item.mining_period` | C | `Positif \| None` | `None` | ticks par unité extraite |
| `Item.full_stock`, `Item.ladder_block` | C | `Positif \| None` | `None` : la valeur de `Tunables` | |
| `station_base_price(item, coefficient_bp)` | A | `-> int` | | le prix en station : `base_price × coefficient_bp ÷ 10 000`, arrondi au-dessous, au moins 1 (ADR 0013 : le calcul reste ici) |
| `item_price_rules(item, rules: PriceRules)` | C | `-> PriceRules` | | `rules`, avec le `full_stock` de l'objet s'il en a un |
| `item_ladder_block(item, default: int)` | C | `-> int` | | le `ladder_block` de l'objet, à défaut `default` |
| `extracted(items, module_ids, kind, tick)` | C | `-> int` | | les unités extraites à ce tick : le nombre de modules montés qui extraient `kind` et dont la `mining_period` divise le nombre de ticks de minage écoulés (Technical Plan, point 3) |

Ces trois fonctions servent à `core`, à `policies` (`gain.py`) et à `clients` : `schema` est le seul paquet commun.

**Réglages (`core/tunables.py`).**

| Nom | Lot | Défaut | Sens |
| :-- | :-- | :-- | :-- |
| `traded_per_station` | A | 0 | 0 : les tirages 3 à 5 sont sautés, et chaque station échange tous les objets |
| `price_coefficient_min_bp`, `price_coefficient_max_bp` | A | 10 000, 10 000 | |
| `deposits_min`, `deposits_max`, `GISEMENTS_PAR_MINERAI` (`core/tunables.py`) | A | | retirés : le nombre de gisements est la somme des `Item.deposits` |
| `deposit_stock`, `regen_ticks` | A | | gardés : la valeur d'un objet sans valeur propre |
| `module_slots` | C | 2 | |
| `switcher_count`, `plasma_miner_count`, `gas_miner_bp` | C | 0, 0, 0 | |
| `mining_rate` | C | | retiré : la période de chaque module le remplace |
| `full_stock`, `ladder_block` | C | | gardés : la valeur d'un objet sans valeur propre |

Constante de politique : `SWITCH_THRESHOLD_BP` (`policies/scripted_miner.py`, lot C).

**État (`core/state.py`).**

| Nom | Lot | Type | Visibilité | Défaut |
| :-- | :-- | :-- | :-- | :-- |
| `Station.traded_items` | A | `tuple[Id, ...] \| None`, triés | publique | `None` : tous les objets |
| `Station.price_coefficients_bp` | A | `tuple[Int64, ...] \| None` : un coefficient par objet, à l'indice identifiant − 1 | publique | `None` : 10 000 pour chacun |
| `Ship.module_ids` | C | `tuple[Id, ...]` : les identifiants d'objet des modules montés, triés, au plus `module_slots` | privée | `()` |

`world.generate` remplit toujours `traded_items` et `price_coefficients_bp`, et `step` monte le module de départ à la création d'un vaisseau. Les défauts ne servent qu'aux états construits à la main par les tests. Un vaisseau sans module ne mine pas : `compat_j1.py` monte un `module_mine_ore` sur les vaisseaux que les étapes construisent.

**Ordres (`schema/orders.py`, lot C).** Catégorie `PLAYER`, comme `Transfer`.

| Ordre | Étiquette msgspec | Champs |
| :-- | :-- | :-- |
| `FitModule` | `fit_module` | `ship_id: Id`, `item_id: Id` |
| `UnfitModule` | `unfit_module` | `ship_id: Id`, `item_id: Id` |

`CreateCharacter` ne change pas.

**Contrôles,** dans l'ordre, au format de l'amendement 1. Les contrôles marqués « au passage » sont refaits à la phase des échanges, sur l'état de ce moment.

| Ordre | Contrôles, dans l'ordre |
| :-- | :-- |
| `FitModule` | `NOT_AT_STATION`, `UNKNOWN_ITEM`, `NOT_A_MODULE`, `NO_ACTION_LEFT` ; puis au passage `QUANTITY_EXCEEDS_HANGAR` (aucun dans le hangar) et `NO_FREE_SLOT` |
| `UnfitModule` | `NOT_AT_STATION`, `UNKNOWN_ITEM`, `NOT_A_MODULE`, `NO_ACTION_LEFT` ; puis au passage `MODULE_NOT_FITTED` |
| `Mine` | ceux de l'amendement 1, puis `NO_MODULE_FOR_RESOURCE` |

**Refus (`schema/results.py`, lot C) :** `NO_MODULE_FOR_RESOURCE`, `NOT_A_MODULE`, `NO_FREE_SLOT`, `MODULE_NOT_FITTED`.

**Événements (`schema/events.py`, lot C).** Les trois nouveaux sont privés ; la visibilité de `MiningStarted` ne change pas.

| Événement | Étiquette | Champs |
| :-- | :-- | :-- |
| `ModuleFitted` | `module_fitted` | `ship_id: Id`, `station_id: Id`, `item_id: Id` |
| `ModuleUnfitted` | `module_unfitted` | `ship_id: Id`, `station_id: Id`, `item_id: Id` |
| `ItemGranted` | `item_granted` | `actor_id: Id`, `ship_id: Id \| None`, `station_id: Id \| None`, `place: GrantPlace`, `item_id: Id`, `quantity: Int64` |
| `MiningStarted` (existant) | `mining_started` | `ship_id`, `ore_id`, `rate` : le nombre de modules montés qui extraient la ressource ; `period: Int64 = 1` (nouveau) : leur `mining_period` |

`GrantPlace` (`schema/events.py`) : `FITTED = "fitted"`, `CARGO = "cargo"`, `HANGAR = "hangar"`. `ship_id` est donné pour `FITTED` et `CARGO`, `station_id` pour `HANGAR`.

Le nom `ore_id` de `Mine`, `Deposit`, `DepositView`, `MiningStarted` et `mining_ore_id` reste (décision du propriétaire du 2026-12-23) : il vient de J1, et désigne désormais toute ressource, gaz et plasma compris.

**Observation (`schema/observation.py`).**

| Nom | Lot | Type |
| :-- | :-- | :-- |
| `PublicView` | B | `msgspec.Struct` : `systems`, `stations`, `books`, `actors`, `deposits` (la vue publique ; `observe` y remplace les gisements à portée par leur vue `A_PORTEE`) : la partie publique, rendue par `observe_public(state, tunables)`. Elle n'est pas encodée dans le protocole. |
| `StationView.traded_items`, `StationView.price_coefficients_bp` | A | `tuple[Id, ...]`, `tuple[Int64, ...]` ; toujours remplis par `observe`, qui remplace `None` par tous les identifiants et par 10 000 pour chaque objet |
| `OwnShipView.module_ids` | C | `tuple[Id, ...] = ()`, après `docked_station_id` |
| `PublicTunablesView.module_slots` | C | `Int64` |
| `PublicTunablesView.mining_rate` | C | retiré |

`PublicTunablesView.items` porte déjà les objets : leurs champs nouveaux y passent. `price_rules` et `ladder_block` y restent, comme valeurs d'un objet sans valeur propre.

**Métiers (`schema/roles.py`, lot C).**

| Nom | Type |
| :-- | :-- |
| `Role` | `enum.Enum` : `ORE_MINER = "ore_miner"`, `GAS_MINER = "gas_miner"`, `PLASMA_MINER = "plasma_miner"`, `SWITCHER = "switcher"`, `HAULER = "hauler"` |
| `RoleCounts` | `msgspec.Struct`, entiers : `npc_count`, `hauler_count`, `switcher_count`, `plasma_miner_count`, `gas_miner_bp` |
| `role_of(position: int, counts: RoleCounts) -> Role` | la règle du Technical Plan, point 6. La position compte à partir de 0, parmi les seuls PNJ, dans l'ordre de création ; `ORE_MINER` pour une position au moins égale à `npc_count` |
| `policies.roles.decide_for(npc_ids, counts: RoleCounts) -> dict[int, Politique]` | remplace `decide_for(npc_ids, hauler_count)` |

`core` construit `RoleCounts` à la création d'un PNJ, avec `world.npc_count(world_seed, tunables)`.

**Client (lot C).** `ClientModel.fit_module(item_id)` et `ClientModel.unfit_module(item_id)` rendent `SubmitOrders | None`, comme `transfer` : le vaisseau est celui du modèle, et l'ordre part par `send`.

**Motifs de tirage (lot A, `core/world.py`) :** `traded_cover`, `traded_fill`, `item_stations`, `price_coefficients`, `start_stocks` (table du point 8 septdecies). Le motif `deposit_count` est retiré.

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

### Palier 3 bis (amendement 1) : documents (pull requests protégées)

#### 8 bis (amendement 1). Action : l'amendement, les ADR et la revue

- `docs/designs/niveau-2-j1-commerce.md` (Modify) : l'amendement, intégré selon la convention des amendements.
- `docs/designs/maquettes/carte-j1a1.png`, `station-marche-j1a1.png`, `station-hangar-j1a1.png`, `marche-j1a1.png`, `couleurs-j1a1.png` (Create) : les maquettes validées le 2026-12-10.
- `docs/adr/0014-chaque-mecanique-avec-son-pnj.md`, `0015-conservation-des-ordres-et-calculs-du-marche.md`, `0016-jalons-de-jeu-j2-a-j4.md` (Create) : les trois ADR, « proposées ».
- `docs/adr/README.md` (Modify) : leurs lignes.
- `docs/feuille-de-route.md` (Modify) : J1 « en revue ».
- `docs/revues/2026-12-10-niveau-2-j1-commerce-amendement-1/` (Create) : les rapports de la revue EGM.

#### 8 ter (amendement 1). Action : approbation, dans une pull request protégée distincte de celle du point 8 bis

- `docs/designs/niveau-2-j1-commerce.md`, les ADR 0014 à 0016, `docs/adr/README.md` (Modify) : « Approved », « acceptée », sur décision du propriétaire.
- `docs/feuille-de-route.md` (Modify) : J1 « approuvé » ; ajoute les lignes J2 (fabrication), J3 (pirates) et J4 (entreprises et bourse) ; retire la ligne M6 (décision du propriétaire du 2026-12-10 sur l'ADR 0016).
- `docs/designs/architecture-niveau-1.md` (Modify) : principe 4 des Goals (ADR 0014) ; §4, invariant 3 et types de comptes, et §1, la ligne de `schema` (ADR 0015) ; §11, la voie jeu (ADR 0016).
- `docs/glossaire.md` (Modify) :
  - ajoute : amarrage, à quai, ordre de marché, prix limite, file, carnet, niveau de carnet, échelle d'une station, offre de l'échelle, rapprochement, exécution, rencontrer (pour un ordre), rang de départage, frais de mise en file, durée d'un ordre, expiration, hangar, transfert, écran de station, service, marché de loin, PNJ transporteur (`hauler`, avec un renvoi à « métier »), liste des cadres, quantité échangée, dotation des PNJ ;
  - corrige : vente et achat (par ordre de marché), onglet Marché, historique des prix (`traded`), réglages publics, motif (motifs du registre ajoutés), destruction et écart entre la destruction et les taxes (frais compris), référence scriptée (version 4), calcul du prix (échelle, séquestre, frais), PNJ (deux politiques), stock de station (stock de départ), séquestre (ordres d'achat), corporation et rang dans une corporation (fixés au niveau 2 de J4, ADR 0016).

### Palier 3 ter (amendement 1) : tests (une pull request de scénarios, puis une protégée)

#### 8 quater (amendement 1). Action : les scénarios, en attente

- `tests/scenarios/marche.feature` (Modify) : S1 à S7 de J1 sont remplacés par :
  - S1 : dans une file d'achat, la priorité va au prix le plus haut ; à prix égal, l'échelle de la station passe avant les ordres des acteurs, puis le plus ancien ordre ; un ordre de vente qui rencontre la file s'exécute au prix des offres déjà présentes ;
  - S2 : acheter à une station puis lui revendre aussitôt fait perdre de l'argent (objectif 3) ;
  - S3 : un achat exécuté arrive dans le hangar de la station de l'ordre, même si l'acheteur est parti ; `Transfer` le charge en soute à son retour, à quai ;
  - S4 : annuler un ordre d'achat rend le séquestre, pas les frais ; un ordre exécuté en entier tout de suite ne paie aucun frais ; un ordre de vente expiré rend ses objets au hangar ;
  - S5 : à quai, un départ et un minage sont refusés (`SHIP_DOCKED`) ; après `Undock`, le départ réussit ; hors quai, `PlaceOrder` et `Transfer` sont refusés (`NOT_AT_STATION`) ;
  - S6 : consulté de loin, le marché d'un objet liste les stations de la plus proche à la plus lointaine, avec leurs meilleures offres ;
  - S7 : l'historique d'un objet dans une station se construit à partir des exécutions (`Trade`), sur des observations construites à la main ;
  - S8 (ADR 0014) : sur le monde de la graine 1, avec `tunables.toml`, une partie de 30 000 ticks jouée par les seuls PNJ contient au moins un ordre accepté de chaque sorte : `Dock`, `Undock`, `PlaceOrder`, `CancelOrder` et `Transfer`. L'expiration n'y est pas exigée : la durée la plus courte, 28 800 ticks, la rend rare ; S4 la vérifie avec la durée de test de 100 ticks ;
  - S9 (objectif 4) : un objet ajouté aux seuls réglages, avec un stock de départ, a un carnet dans chaque station ; on l'y achète par un ordre de marché, on le charge, et on le revend dans une autre station.
- `tests/scenarios/steps/steps_marche.py` (Modify) : leurs étapes.
- `tests/scenarios/steps/compat_j1.py` (Modify) : chaque fonction suit les noms que le code déclare (J1 ou amendement) :

  | Fonction | Rend |
  | :-- | :-- |
  | `ordre_de_vente(ship_id, item_id, quantity, tunables)` | un `Sell` avec les noms de J1 ; sinon un `PlaceOrder` de vente au prix limite 1, de durée `min(tunables.order_durations)`, de source `CARGO` |
  | `ordre_d_achat(ship_id, item_id, quantity, tunables, stock, base)` (nouvelle) | un `Buy` avec les noms de J1 ; sinon un `PlaceOrder` d'achat au prix de l'offre la plus chère de l'échelle de vente de la station, pour cet objet, de la plus courte durée |
  | `evenement_de_vente(item_id, quantity, price, tax)` | `price` en unités, comme aujourd'hui : un `Sale` avec les noms de J1 ; sinon un `OrderFilled` de côté `SELL`, `counterparty` = `STATION`, `payment` = `quantity` × `price` |
  | `evenement_d_achat(item_id, quantity, price)` (nouvelle) | un `Purchase`, ou un `OrderFilled` de côté `BUY` contre une station |
  | `est_vente(payload)` (nouvelle) | vrai pour un `Sale`, ou un `OrderFilled` de côté `SELL` ; un `Trade` n'en est pas une |
  | `est_achat(payload)` (nouvelle) | vrai pour un `Purchase`, ou un `OrderFilled` de côté `BUY` |
  | `achat_a_une_station(payload)` (nouvelle) | vrai pour un `Purchase`, ou un `OrderFilled` de côté `BUY` dont `counterparty` vaut `STATION` |
  | `montant(payload)` (nouvelle) | le champ `payment` |
  | `a_quai(etat, vaisseau)` (nouvelle) | pour un état construit à la main : l'état où le vaisseau est amarré à la station de son système, quand le code déclare `Dock` ; l'état inchangé sinon, ou dans un système sans station |
  | `amarrer(serveur, acteur)` (nouvelle) | dans une partie jouée par le serveur : si le code déclare `Dock` et que le vaisseau n'est pas amarré, envoie `Dock` vers la station de son système, puis joue 1 tick |
  | `echange_de_vente(item_id, quantity, price)` (nouvelle) | `None` avec les noms de J1 ; sinon le `Trade` public qui accompagne `evenement_de_vente` (un PNJ vend à la station 1, `price` × 100) : l'indice de prix lit les `Trade`, et les scénarios d'observabilité construisent leurs ventes à la main |
  | `station(tunables, ident, system_id, stocks)` | un objet sans stock donné prend son `start_stock`, s'il le déclare |
  | `construire_tunables` | accepte, dans les objets ajoutés, un quatrième terme : le `start_stock` de l'objet ; ajoute, quand `Tunables` déclare les réglages nouveaux, leurs valeurs de test (comme `MARCHE_DE_TEST` pour J1) : `order_fee_bp` = 0 (frais nuls, pour que les montants des scénarios de J1 ne changent pas), `order_durations` = (100, 28800, 86400, 201600), `ladder_steps` = 5, `ladder_block` = 1000, `max_open_orders` = 50, `hauler_count` = 0, `npc_start_money` = 0 |

- `tests/scenarios/steps/steps_partie.py` (Modify) : `vente_du_proprietaire`, `autre_ne_voit_pas` et `vente_du_pnj` remplacent `isinstance(e.payload, events.Sale)` par `compat_j1.est_vente(e.payload)`. Dans `autre_ne_voit_pas`, le `Trade` public n'est pas une vente du propriétaire : le scénario « aucune mise à jour de l'autre acteur ne montre la vente du propriétaire » garde son texte et son sens. L'étape « le propriétaire ordonne à son vaisseau de vendre toute sa cargaison » appelle `compat_j1.amarrer`, puis envoie `compat_j1.ordre_de_vente`.
- `tests/scenarios/steps/steps_ecrans.py` (Modify) : `deux_ventes` emploie `compat_j1.est_vente`. Le scénario « Vendre toute une cargaison mêlée » garde ses 3 ticks : `Dock`, puis les deux ventes de `sell_all`.
- `tests/scenarios/steps/steps_observabilite.py`, `steps_noyau.py` (Modify) : les étapes qui lisent `Sale` ou construisent une vente passent par `est_vente`, `evenement_de_vente`, `echange_de_vente`, `ordre_de_vente` et `a_quai` ; une vente construite à la main est l'événement privé, suivi du `Trade` public quand il existe. L'étape « l'émission de vente de sa fenêtre est nulle » ne lit que le motif de la vente : la dotation des PNJ est aussi une émission.
- Le texte des scénarios de `noyau.feature`, `partie.feature`, `ecrans.feature`, `rejeu.feature` et `observabilite.feature` ne change pas (**corrigé au point 8 quinquies** : sauf le nom d'un segment d'`observabilite.feature`, point 8 quater bis). Le scénario « deux ventes du même vaisseau dans un tick, seule la première est examinée » garde son sens : un ordre par vaisseau et par tick.
- `tests/scenarios/en_attente.txt` (Modify) : ajoute S1 à S9.

#### 8 quater bis (amendement 1, ajouté au point 8 quinquies). Action : le segment d'un scénario d'observabilité (pull request de scénarios)

Le segment `sale` n'existe plus : `Sale` est remplacé par `Trade` (Technical Plan, point 8, amendement 1).

- `tests/scenarios/observabilite.feature` (Modify) : dans le scénario « Le domaine économie et jeu passe au rouge quand la partie générée viole un invariant, quand elle est incomplète ou quand la construction a échoué en la jouant », « sans son segment sale » devient « sans son segment trade ».
- `tests/scenarios/en_attente.txt` (Modify) : ajoute ce scénario. Sur `main`, la partie générée n'a pas de segment `trade`, et l'étape échoue.
- Ordre : après la fusion du point 8 quinquies, avant le point 8 sexies, qui retire la marque.

#### 8 quinquies (amendement 1). Action : les autres fichiers protégés

- `tests/economie/bornes.py`, `test_bornes.py` (Modify) :
  - les ventes et les achats aux stations sont reconnus par `est_vente`, `achat_a_une_station` et `montant` ; la destruction attendue comprend les frais (écritures `ORDER_FEE`), comptés par le champ `fee` des `OrderPlaced` ; `test_bornes.py` remplace sa classe locale `Purchase` par `evenement_d_achat` ;
  - la taxe attendue d'une vente à une station se calcule sur le paiement de son `OrderFilled`, qui totalise les exécutions du groupe ; celle d'une vente à un acteur se calcule exécution par exécution, sur les `Trade` dont aucun côté n'est une station ;
  - la borne d'émission tient compte du transporteur. Soit H = `getattr(tunables, "hauler_count", 0)`, s_min la plus petite distance en sauts entre deux stations, C_h = s_min × J et b′_h = ⌈W ÷ C_h⌉ + 1. **(corrigé au point 8 quinquies, après la revue EGM ; décision du propriétaire du 2026-12-16)** C_h compte un seul trajet, et non un aller-retour : le pas 4 du transporteur mesure le trajet du vaisseau à A puis à B, et A peut être la station où il vient de vendre. La borne devient (N − H) × b′ × Q × p_max + H × max(b′, b′_h) × Q × p_max. Avec H = 0, c'est la borne actuelle ;
  - la croissance de la masse monétaire d'une fenêtre est bornée par la borne d'émission plus `getattr(tunables, "npc_start_money", 0)` pour chaque PNJ créé dans cette fenêtre (`CharacterCreated` de type `NPC`).
- `tests/observabilite/test_bornes_m1.py`, `test_fourchettes.py` : restent valables tant que `tools/ranges.py` applique la même formule (point 8 sexies) ; à vérifier sur la branche locale.
- `tests/economie/test_prix.py` (Modify) : le stock d'une station change aussi par les exécutions (`Trade` dont la station est l'acheteur ou le vendeur) ; la mesure de l'objectif 9 ne change pas. Le calcul part de stocks nuls : il reste juste tant que le `start_stock` des minerais vaut 0, ce que le test vérifie sur l'état initial.
- `tests/rejeu/test_partie_reference.py` : reste valable, grâce aux valeurs par défaut de `Fingerprints` ; aucune modification.
- `setup.cfg`, `tests/outillage/test_mutation.py` (Modify) : excluent des tests de mutation les nouveaux cadres d'écran, dans cet ordre, à la suite de `market_view.py` : `hangar_view.py`, `station_view.py`, `system_view.py`.

**Mesure avant la fusion.** Sur la branche locale du point 8 sexies, l'agent de code joue 10 graines de 100 000 ticks. Il vérifie l'objectif 9, les fourchettes du Technical Plan, point 8, S8 sur la graine 1, et la durée de la partie générée de la CI, qui doit tenir sous la limite de 10 minutes du contrôle `panneau`. Si une valeur ne tient pas, il propose de nouveaux réglages au propriétaire, puis corrige ce document.

**Résultat de la mesure (2026-12-11 au 2026-12-16).** Sur les 10 graines : aucune violation d'invariant, aucun écart aux bornes de l'économie, aucun stock plein (part la plus haute : 0 %). S8 est vu sur la graine 1 : les PNJ s'amarrent, placent, annulent et laissent expirer des ordres, et transfèrent. L'inégalité et la vitesse sortaient de leurs fourchettes : le Technical Plan, point 8, amendement 1, est corrigé (décisions du propriétaire du 2026-12-16). Après le calcul des carnets une fois par tick, la régénération des références (100 000 ticks, avec le rejeu) a duré 95 s sur l'ordinateur portable, sur secteur. La partie générée de la CI (graine 1, 100 000 ticks) a duré 362,5 s sur batterie, en mode d'économie d'énergie (2026-12-16) ; le contrôle `panneau` joue aussi la partie de `main` (7 à 10 s pour 30 000 ticks). La durée sur un runner de GitHub se lit à la première exécution du point 8 sexies ; si elle dépasse 10 minutes, la décision du risque « La partie générée s'allonge » s'applique.

- `tests/rejeu/partie_reference.py` (Modify, **ajouté au point 8 quinquies**) : la docstring dit que chaque PNJ suit la politique que lui donne `decide_for`, et non plus `scripted_miner` seul.
- **Écart :** `tests/scenarios/observabilite.feature` nomme le segment `sale` (« sans son segment sale »), qui n'existe plus : il devient `trade`. Contrairement à ce que dit le point 8 quater, le texte de ce scénario change. C'est un fichier de scénario : le changement passe par une pull request de scénarios à part (point 8 quater bis), où le scénario est marqué en attente, puisqu'il échoue sur `main` ; la pull request du point 8 sexies retire la marque.

### Palier 3 quater (amendement 1) : code (pull requests de fonctionnalité, puis une protégée)

#### 8 sexies (amendement 1). Action : les règles du marché, l'amarrage et les PNJ (S1 à S5, S8, S9)

Une seule pull request, pour ne monter les versions et régénérer les références qu'une fois.

**Les données :**

- `src/fourx/schema/market.py` (Modify) : `Holder`, `Item.start_stock` et les calculs partagés.
- `src/fourx/core/tunables.py`, `tunables.toml` (Modify) : les réglages nouveaux, avec leurs contrôles.
- `src/fourx/core/state.py` (Modify) : `OpenOrder`, `Hangar`, les champs nouveaux, avec leurs valeurs par défaut.
- `src/fourx/core/world.py` (Modify) : le stock de départ des stations.
- `src/fourx/schema/orders.py`, `events.py`, `ledger.py`, `results.py`, `observation.py` (Modify) : les noms de la partie « Interfaces (amendement 1) ».
- `src/fourx/core/observe.py` (Modify) : les carnets (10 niveaux par côté, échelle comprise), les ordres et les hangars de l'acteur, la station d'amarrage ; la proximité de `Docked` et `Undocked` par leur `system_id`.
- `src/fourx/core/fingerprints.py` (Modify) : les composants `open_orders` et `hangars`.
- `src/fourx/schema/protocol.py`, `src/fourx/core/snapshot.py`, `version.py`, `src/fourx/server/order_log.py`, `events_writer.py`, `src/fourx/tools/segments.py` (Modify) : les versions. Les colonnes de segment se déduisent des types msgspec (`event_columns`) : aucune colonne à écrire à la main.

**Le marché** (`src/fourx/core/market/`, Create) ; une fonction par mécanique (objectif 20), aux signatures des interfaces : `__init__.py` (la liste des modules), `ladder.py`, `matching.py`, `fees.py`, `expiry.py`, `hangar.py`, `docking.py`.

**Le tick** (`src/fourx/core/step.py`, Modify) : l'ordre du Technical Plan, point 3. `_creer_personnage` écrit la dotation d'un PNJ. `_commerce` applique les exécutions : objets, paiements, séquestre, taxe, et les événements `Trade` et `OrderFilled`. `Sell`, `Buy` et `STOCK_TOO_LOW` disparaissent.

**Ancres des canaris protégés, et noms espionnés, qui restent :**
- dans `observe`, l'appel `_solde(state.ledger, actor_id)` ;
- dans `_commerce`, la variable locale `taxe` et l'appel `t.passer` qui nomme `Reason.SALE_TAX` (canari `vente-sans-taxe-ecrite`, que `tests/outillage/test_canaris.py` vérifie à chaque pull request). Les motifs nouveaux viennent après les trois de J1 : `SALE_TAX` garde le rang 1 ;
- dans `scripted_miner.py`, `decide(observation, seen_empty)` et la fonction `mettre_a_jour`, au niveau du module (canari `metrique-sans-version`) ;
- dans `tools/invariants.py`, le message « compteur de destruction et écritures du tick différents » ;
- dans `step.py`, `_minage`, l'import `keyed_draw` et le champ `_Tick.deposits`, que `tests/rejeu/partie_reference.py`, protégé, remplace par des espions.

**Les PNJ** (`src/fourx/policies/`) :

- `scripted_miner.py`, `gain.py`, `cargo.py` (Modify) : la version 4.
- `hauler.py` (Create) : la version 1, règle du Technical Plan, point 6 ; il emploie `geometry.distances`.
- `roles.py` (Create) : `decide_for`.
- `src/fourx/tools/generated_game.py`, `src/fourx/__main__.py` (Modify) : attachent à chaque PNJ la politique que rend `decide_for`.

**Les outils :**

- `src/fourx/tools/invariants.py` (Modify) : la conservation de l'ADR 0015, objet par objet, et le séquestre ordre par ordre.
- `src/fourx/tools/metrics.py` (Modify) :
  - les ventes et les taxes viennent des `OrderFilled` de côté `SELL`, les achats aux stations des `OrderFilled` de côté `BUY` contre une station, et les frais des écritures `ORDER_FEE` ; la destruction attendue de `destruction_tax_gap` est leur somme ;
  - l'indice de prix lit le prix du dernier `Trade` de chaque (station, objet) ;
  - les écritures `ORDER_ESCROW` et `ESCROW_RELEASE` ne comptent pas comme sorties pour la vitesse de circulation ; les comptes de séquestre restent dans la masse monétaire, mais n'entrent ni dans l'inégalité ni dans l'argent inactif.
- `src/fourx/tools/ranges.py` (Modify) : `emission_max` applique la formule du point 8 quinquies, pour que `test_bornes_m1.py` reste égal ; **(corrigé au point 8 quinquies)** le plafond de la vitesse et la fourchette de l'inégalité du Technical Plan, point 8, amendement 1 ; `vitesse_max(initial, npc_count, tunables)` prend le nombre de PNJ.
- `src/fourx/server/game.py` (Modify) : **(ajouté au point 8 quinquies)** calcule `carnets` une fois par tick et le passe à `observe` pour chaque acteur.
- `src/fourx/tools/economy.py`, `figures.py`, `status.py`, `homepage.py` (Modify) : les motifs nouveaux, et les métriques recalculées.

**Le client, changements minimaux** pour que l'écran actuel s'importe, passe `mypy` et reste jouable jusqu'au point 8 septies : `src/fourx/clients/model.py`, `market.py`, `market_view.py`, `analysis.py`, `current.py`, `texts.py`, `frames.py`, `map_view.py`, `price_history.py`, `chart.py`, `textual_app.py` (Modify).
- `ClientModel` suit les interfaces : `sell_all`, `move` et `mine` amarrent et désamarrent ; l'achat de l'onglet Marché place un `PlaceOrder` d'achat, et ce qui est livré reste au hangar jusqu'au point 8 septies ;
- les textes des refus nouveaux ;
- `price_history.py` et `chart.py` ne changent que pour s'importer : le passage aux `Trade` et le renommage `traded` se font au point 8 octies, pour que S7 reste en attente.

**Les tests :**

- `tests/schema/test_market.py` (Modify) : chaque calcul partagé ; l'offre partielle quand le stock est bas ; le prix de vente d'une station toujours au moins égal à son prix d'achat ; les arrondis ; les frais nuls quand `fee_bp` vaut 0.
- `tests/core/test_market_matching.py`, `test_market_hangar.py`, `test_market_expiry.py`, `test_market_docking.py`, `test_market_fees.py` (Create) : chaque mécanique seule, avec ses refus dans l'ordre des interfaces ; le rapprochement des stations après la consommation ; un ordre qui ne rencontre pas ceux de son acteur ; les écritures de chaque cas du registre.
- `tests/proprietes/test_marche.py` (Modify) : objectifs 1, 3, 8 et 14 sur les files ; conservation sur des suites d'ordres tirées au hasard.
- `tests/policies/test_hauler.py`, `test_roles.py` (Create) ; `test_scripted_miner.py`, `test_gain.py`, `test_cargo.py` (Modify).
- `tests/core/test_step.py` (Modify) : `test_achat_et_vente_au_prix_du_stock_de_l_objet_echange`, ajouté par la pull request 94 pour que la mutation de `step.py` ne baisse pas au point 8 quater, est retiré avec `Sell` et `Buy`.
- `tests/core/test_step.py`, `test_tunables.py`, `test_observe.py`, `test_ledger.py`, `test_entiers_64_bits.py`, `test_monde_version_empreintes.py`, `test_versions.py`, `tests/proprietes/test_proprietes.py` (Modify) : les ordres, refus, réglages, motifs et versions nouveaux.
- `tests/aide_monde.py`, `aide_observation.py`, `aide_evenements.py`, `aide_carte.py` (Modify) : les nouveaux champs.
- `tests/schema/test_schema.py`, `tests/server/test_evenements.py`, `test_journal.py`, `test_partie.py`, `test_versions_journal.py`, `tests/clients/test_npc_host.py`, `tests/test_point_d_entree.py`, `tests/mesure/test_indicateur_avance.py` (Modify) : là où un nom retiré apparaît.
- `tests/tools/test_metrics.py` (Modify) : `Fabrique.vente(tick, portefeuille, minerai=, quantite=, prix=)` garde sa signature, et produit un `OrderFilled` de vente à une station (`payment` = `quantite` × `prix`, `tax` selon le taux), le `Trade` correspondant (`price` = `prix` × 100) et les écritures `ITEM_SALE` et `SALE_TAX` : `tests/observabilite/aide_page.py` et `test_recalcul.py`, protégés, restent valables.
- `tests/tools/test_invariants.py`, `test_ranges.py`, `test_economy.py`, `test_figures.py`, `test_homepage.py`, `test_status.py`, `test_segments.py`, `test_generated_game.py`, `test_divergence.py` (Modify) : les métriques, les motifs, la liste `COMPOSANTS`.
- `tests/clients/test_model.py`, `test_market.py`, `test_market_view.py`, `test_current.py`, `test_texts.py`, `test_textual_app.py`, `test_map_view.py` (Modify) ; `tests/clients/test_analysis.py` (Create : annoncé au point 8, il n'a pas été créé).
- `tests/references/rules-3/` (Create), `tests/references/rules-2/` (Delete) : régénérées par l'outil, avec le rapport de différences en tête de la pull request.
- `tests/scenarios/en_attente.txt` (Modify) : retire S1 à S5, S8 et S9, et le scénario du point 8 quater bis.
- `tests/tools/test_ranges.py` (Modify, **ajouté au point 8 quinquies**) : sur la graine 1 et `tunables.toml`, la fourchette de la vitesse vaut (0, 3780) et celle de l'inégalité (0, 350) ; sans transporteur ni frais, `vitesse_max` rend la borne de M2 ; elle lève `ValueError` quand (N − H) × G est nul et qu'il y a un transporteur ou des frais.

#### 8 septies (amendement 1). Action : l'écran (S6)

- `src/fourx/clients/layout.py` (Create) : `SCREENS`.
- `src/fourx/clients/units.py` (Modify) : `THINGS`, les icônes des types d'éléments de la carte :

  | Élément | Glyphe Nerd Font | Symbole simple |
  | :-- | :-- | :-- |
  | système | U+25C6 | U+25C6 |
  | vaisseau | U+F0463 | ▲ |
  | station | U+F0471 | ⌂ |
  | gisement | U+F0629 | ∴ |

- `src/fourx/clients/map_view.py`, `force_layout.py` (Modify) : les losanges, colorés comme le dit le Technical Plan, point 7 ; la fusée du vaisseau ; aucun nom sur la carte ; le zoom et le déplacement de la vue gardent leurs fonctions et leurs touches.
- `src/fourx/clients/system_view.py` (Create) : le cadre du système.
- `src/fourx/clients/frames.py` (Modify) : `texte_bulle`, la bulle de survol (Technical Plan, point 7) ; les prix n'y sont plus.
- `src/fourx/clients/station_view.py` (Create) : l'écran de station, sa colonne de services, le résumé du hangar et des ordres.
- `src/fourx/clients/market_view.py`, `market.py` (Modify) : le marché unique, de loin (onglet 2) ou à quai (service Marché) : la liste des objets, le carnet, « Tes ordres ici », le panneau « Nouvel ordre » et « Ce qui va se passer ».
- `src/fourx/clients/hangar_view.py` (Create) : le service Hangar et soute, et le panneau « Transférer ».
- `src/fourx/clients/textual_app.py`, `texts.py`, `model.py`, `palette.py` (Modify) : les onglets 1, 2 et 3 (`TOUCHES_ONGLETS` gagne `3` et sa touche AZERTY `"`), la barre des actions et la puce « NOUVEAU », les touches de chaque service, les textes des refus.

  Les touches viennent des barres d'actions des maquettes ; celles de la carte qui existent déjà ne changent pas. À quai, sur tous les onglets, l'aide est sur `?` et `q` désamarre ; hors quai, `h` et `q` gardent leur sens.

  | Où | Touche | Effet |
  | :-- | :-- | :-- |
  | carte | Entrée | s'amarrer (`Dock`) à la station du système, si le vaisseau y est arrêté |
  | carte | Tab | station suivante dans la liste |
  | carte | `d`, `m` | aller à… ; miner |
  | carte | `z` `x`, `c`, flèches | zoom, recentrer, déplacer la vue (inchangés) |
  | partout | `1`, `2`, `3` | carte, marché de loin, station (à quai seulement) |
  | hors quai | `h`, `q` | aide, quitter le jeu (avec confirmation, comme aujourd'hui) |
  | à quai | `?`, `q` | aide ; se désamarrer (`Undock`) et revenir à la carte |
  | marché de loin | `↑` `↓`, `/`, `d`, `g` | station, recherche d'un objet, aller à la station choisie, analyse |
  | station | `m`, `h` | services Marché, Hangar et soute |
  | service Marché | `↑` `↓`, Tab | objet ; acheter ou vendre ; Tab fait aussi passer le focus à « Tes ordres ici », où `↑` `↓` choisissent un ordre |
  | service Marché | `←` `→` (1 ; 100 avec Majuscule), Page préc., Page suiv., `o` | quantité, prix limite, durée |
  | service Marché | Entrée, Échap | placer l'ordre, effacer le panneau |
  | service Marché | `x` | annuler l'ordre choisi dans « Tes ordres ici » |
  | service Marché | `c`, `g` | charger dans la soute ce qu'un achat vient de livrer au hangar (action « NOUVEAU »), analyse |
  | service Hangar et soute | `↑` `↓`, `←` `→` (1 ; 100 avec Majuscule), Fin | objet, quantité, tout |
  | service Hangar et soute | Tab, Entrée | charger ou décharger, transférer |

- `README.md` (Modify) : l'écran de station, les ordres de marché, le hangar, les touches.
- `tests/clients/test_layout.py`, `test_system_view.py`, `test_station_view.py`, `test_hangar_view.py`, `test_frames.py` (Create) ; `test_units.py`, `test_market.py`, `test_market_view.py`, `test_map_view.py`, `test_force_layout.py`, `test_textual_app.py`, `test_texts.py`, `test_model.py`, `test_palette.py` (Modify) : chaque cadre, chaque touche, la table des icônes, les symboles simples ; un test vérifie qu'ajouter un cadre ne demande de modifier que `SCREENS`.
- `tests/scenarios/en_attente.txt` (Modify) : retire S6.

#### 8 octies (amendement 1). Action : la fenêtre d'analyse sur les exécutions (S7)

- `src/fourx/clients/price_history.py`, `analysis.py`, `chart.py` (Modify) : l'historique lit les `Trade` ; `delivered` devient `traded`, la quantité échangée (objectif 12).
- `tests/clients/test_price_history.py`, `test_analysis.py`, `test_chart.py` (Modify).
- `tests/scenarios/en_attente.txt` (Modify) : retire S7.

#### 8 nonies (amendement 1). Action : suivre la version du transporteur (pull request protégée)

Ouverte dès la fusion du point 8 sexies, quand `hauler.py` existe sur `main` : `panneau` lit alors la constante des deux côtés. Elle peut être ouverte en même temps que les pull requests de fonctionnalité des points 8 septies et 8 octies.

- `.github/scripts/versions.py` (Modify) : `VERSIONS` gagne `("src/fourx/policies/hauler.py", "HAULER_POLICY_VERSION")` ; les docstrings disent « cinq versions ».
- `tests/outillage/test_versions.py`, `test_panneau.py`, `test_panneau_local.py`, `test_garde.py` (Modify) : la cinquième version, sous son nom.
- `docs/glossaire.md` (Modify) : « lecteur des versions », cinq versions suivies.

### Palier 3 quinquies (amendement 2) : documents (pull requests protégées)

#### 8 decies (amendement 2). Action : l'amendement, l'ADR 0019 et la revue

- `docs/designs/niveau-2-j1-commerce.md` (Modify) : le texte de l'amendement 2, intégré selon la convention des amendements ; une ligne 2 dans le tableau des amendements.
- `docs/adr/0019-taille-du-monde-ressources-et-modules.md` (Create) : « proposée ». Elle reprend une ébauche locale du 2026-12-10, non versée au dépôt, en ramenant les stations à 4 à 6, au lieu de 11 à 13 (retour de l'essai), et en gardant 22 à 26 PNJ. Elle modifie deux passages du niveau 1 : le CUJ 1 (les fourchettes du monde) et l'invariant 3 de §4, qui devient : « pour chaque objet, stock de départ + dotations + extrait = en soute + monté sur les vaisseaux + en stock dans les stations + dans les hangars + bloqué dans les ordres de vente + consommé ».
- `docs/adr/README.md` (Modify) : sa ligne.
- `docs/feuille-de-route.md` (Modify) : J1 « en revue ».
- `docs/revues/<date>-niveau-2-j1-commerce-amendement-2/` (Create) : les rapports de la revue EGM.

#### 8 undecies (amendement 2). Action : approbation, dans une pull request protégée distincte

- `docs/designs/niveau-2-j1-commerce.md`, `docs/adr/0019-taille-du-monde-ressources-et-modules.md` (Modify) : « Approved », « acceptée », sur décision du propriétaire.
- `docs/adr/0004-fourchettes-de-la-tranche-0.md` (Modify) : « remplacée par n° 0019 », sur la même décision.
- `docs/adr/README.md` (Modify) : l'ADR 0019 « acceptée », l'ADR 0004 « remplacée par n° 0019 ».
- `docs/feuille-de-route.md` (Modify) : J1 « approuvé ».
- `docs/designs/architecture-niveau-1.md` (Modify) : le CUJ 1 et l'invariant 3 de §4, comme le dit l'ADR 0019.
- `docs/glossaire.md` (Modify) : ajoute ressource, sorte (d'objet), module, module d'extraction, emplacement, équipement, objets échangés, coefficient de prix, dotation d'objets, changeur ; corrige métier (appliqué aux PNJ) et rôle (renvoi au métier d'un PNJ) ; corrige objet (sa sorte), gisement (une ressource, plus seulement un minerai), conservation des biens (dotations d'objets et modules montés), motif (motifs de tirage ajoutés, `deposit_count` retiré), PNJ (cinq métiers), stock de station (`start_stock_min` à `start_stock_max`), liste des objets (`base_price` et coefficient de prix), dotation des PNJ (renvoi à dotation d'objets).

### Palier 3 sexies (amendement 2) : lot B, la taille du monde

#### 8 duodecies (amendement 2). Action : mesurer, puis alléger l'observation si la durée de `panneau` l'exige (dans la pull request de fonctionnalité du point 8 quaterdecies)

Ce point s'exécute pendant le point 8 quaterdecies, avant sa fusion, et non dans l'ordre des numéros. L'arbre de décision est celui du Technical Plan, point 5, qui fait foi. L'allègement ne change aucune règle. Les références du lot B sont régénérées dans des commits qui précèdent ceux de l'allègement. Les commits d'allègement ne changent ni les empreintes, ni la partie générée de `panneau`, rejouée octet pour octet sur la branche, avant et après eux. La preuve que l'observation ne change pas est le test d'égalité de `tests/core/test_observe.py` ci-dessous : `rejeu`, qui rejoue le journal des ordres sans les politiques, ne la voit pas.
- **La mesure.** Le chiffre qui décide est la durée de la tâche `panneau` en CI, sur la pull request du point 8 quaterdecies : il n'existe que là. Si elle tient en 8 minutes au plus, ce point ne fait rien. Sinon, l'agent de code mesure en local la répartition du temps avec `tests/mesure/test_indicateur_avance.py`, réglé à 65 systèmes et 26 PNJ (`step`, `observe` et les politiques à part), et applique l'arbre du point 5 : soit les fichiers ci-dessous, soit l'arrêt et le signalement au propriétaire. Les chiffres vont dans la description.
- `tests/mesure/test_indicateur_avance.py` (Modify, hors des chemins protégés), avant la mesure : 65 systèmes et 26 PNJ, répartis par `decide_for`, transporteurs compris ; le temps des politiques mesuré à part ; les carnets construits une fois par tick et passés à `observe`, comme le fait `game.py`.
- **Pourquoi dans la même pull request.** Une seule pull request de fonctionnalité est ouverte à la fois : l'allègement s'ajoute donc, en commits séparés, à la pull request du point 8 quaterdecies, avant sa fusion, et `panneau` y est mesuré de nouveau.
- `src/fourx/schema/observation.py` (Modify) : `PublicView`.
- `src/fourx/core/observe.py` (Modify) : `observe_public(state, tunables) -> PublicView` rend la partie publique (systèmes, stations, carnets, acteurs, vue publique des gisements) ; `observe(state, actor_id, tunables, books=None, public=None)` la reçoit en paramètre facultatif, et la construit quand il manque ; quand `public` est donné, `books` est ignoré. Les appels actuels, à trois arguments ou avec `books=`, restent valables : aucun test autre que `test_observe.py` et `test_indicateur_avance.py` n'est modifié, scénarios compris. L'ancre du canari `portefeuille-d-un-autre-acteur` (`_solde`) reste dans `observe`.
- `src/fourx/server/game.py` (Modify) : construit la partie publique une fois par tick, et la passe à `observe` pour chaque acteur.
- `tests/core/test_observe.py` (Modify) : pour plusieurs états construits à la main et pour chaque acteur, l'observation avec `public` est égale, encodée, à celle sans ; un test vérifie qu'`observe_public` ne lit aucun champ privé.

#### 8 duodecies bis (amendement 2). Retiré : `compat_j1.py` est gardé

Le point 9 de J1 prévoyait de retirer `compat_j1.py` dans les premières pull requests de tests du prochain amendement. Le propriétaire a décidé le 2026-12-23 de le garder jusqu'à la fin du lot C, et de l'étendre à chaque lot (Difficulté principale de l'amendement 2). Le lot B ne retire aucun nom : il ne modifie pas `compat_j1.py`.

#### 8 terdecies (amendement 2). Action : les scénarios du lot B, en attente (pull request de scénarios)

- `tests/scenarios/partie.feature` (Modify) : S10 : pour les graines 1 à 20, le monde a 55 à 65 systèmes reliés, 4 à 6 stations, une au plus par système, et 22 à 26 PNJ dont 4 transporteurs.
- `tests/scenarios/steps/steps_partie.py` (Modify) : ses étapes.
- `tests/scenarios/en_attente.txt` (Modify, hors des chemins protégés) : S10 en attente.

#### 8 quaterdecies (amendement 2). Action : le monde plus grand (pull request de fonctionnalité)

- `src/fourx/core/tunables.toml` (Modify) : `systems_min` 55, `systems_max` 65, `stations_min` 4, `stations_max` 6, `npc_min` 22, `npc_max` 26, `hauler_count` 4, `extra_links_max` 18 (le nombre de liens tirés en plus de l'arbre qui relie les systèmes, 3 aujourd'hui) ; six prix de base par minerai, les trois actuels répétés : `[10, 12, 8, 10, 12, 8]` pour `ore_a` et `[15, 12, 18, 15, 12, 18]` pour `ore_b` (le prix le plus haut ne change pas, ni donc les bornes) ; `consumption_bp` réglé par la procédure de réglage ci-dessous. Le commentaire de tête cite l'ADR 0019 au lieu de l'ADR 0004.
- `src/fourx/core/tunables.py` : ne change pas ; sa validation accepte déjà ces fourchettes.
- `src/fourx/clients/force_layout.py`, `src/fourx/clients/map_view.py` (Modify) : la disposition de la carte tient à 65 systèmes, selon la charte.
- `src/fourx/clients/analysis.py`, `palette.py` (Modify) : la couleur d'une station dans la fenêtre d'analyse est prise au rang modulo le nombre de couleurs de `COULEURS_DES_STATIONS`, pour qu'aucun nombre de stations ne la fasse planter. L'agent de code propose une palette d'au moins six couleurs de station, que l'essai `monde` tranche (décision du propriétaire du 2026-12-23).
- `tests/clients/test_palette.py`, `tests/clients/test_textual_app.py` (Modify) : les couples de contraste de `GRAPHIC_PAIRS`, et l'analyse à six stations.
- `tests/server/test_partie.py` (Modify) : les attentes qui dépendent du monde de la graine 1 (lignes 443 à 451).
- `src/fourx/tools/essai.py` (Modify) : la situation `monde`.
- `src/fourx/tools/ranges.py` : ne change pas. Ses formules lisent le monde tiré, pas les fourchettes de génération.
- `tests/tools/test_ranges.py` (Modify) : les valeurs attendues sur le monde de la graine 1 (`velocity`), remesurées.
- `tests/core/test_monde_version_empreintes.py` (Modify) : `RULES_REVISION` (ligne 215). Le fichier emploie les réglages d'`aide_monde`, pas `tunables.toml` : rien d'autre ne change.
- `src/fourx/core/version.py`, `tests/core/test_versions.py` (Modify) : `RULES_REVISION` (table des versions du palier 3 octies bis).
- `tests/proprietes/test_proprietes.py` (Modify) : les fourchettes de génération, et `test_disposition_et_grille_de_la_carte` à 65 systèmes.
- `tests/tools/test_essai.py` (Modify) : la situation `monde` ; les plafonds de durée des situations existantes, remesurés sur le monde du lot B.
- `tests/references/rules-<n>/` (Create, par l'outil de M1) : les empreintes régénérées ; `rules_version` augmenté de un ; le rapport de différences en tête de la description.
- `tests/references/rules-<n-1>/` (Delete, par le même outil) : les références remplacées.
- `tests/scenarios/en_attente.txt` (Modify) : S10 retiré.
- `docs/interface/charte.md` (Modify) : la carte à 65 systèmes, et la capture régénérée.

**Procédure de réglage de `consumption_bp`** (lots B, A et C ; décision du propriétaire du 2026-12-23) :
1. Sur la branche locale du lot, l'agent de code joue les graines 1 à 3 pendant 100 000 ticks, avec `tools/generated_game.py`, pour chaque valeur de la liste 30, 50, 70, 90, 110, 130 et 150.
2. Il retient la plus petite valeur qui tient la règle des 25 % (Technical Plan, point 8) sur les trois graines. La part du temps où un stock est plein est calculée comme `ticks_pleins` de `tests/economie/test_prix.py`.
3. Il propose cette valeur au propriétaire, avec le tableau des mesures, avant de demander la fusion. Le propriétaire la valide ou en choisit une autre (J1, « proposer de nouveaux réglages »).
4. Si aucune valeur ne tient la règle, l'agent de code s'arrête et le signale.

#### 8 quindecies (amendement 2). Action : les bornes de l'économie du lot B (pull request protégée)

- `tests/economie/test_bornes.py` (Modify) : le monde figé de la graine 1 (`emission_max` et les valeurs voisines) est remesuré sur le monde du lot B, et accepte les deux mondes jusqu'à la fusion du point 8 quaterdecies.
- `tests/economie/bornes.py`, `tests/observabilite/test_bornes_m1.py` (Modify) : des bornes qui tiennent à la fois sur la partie de référence actuelle et sur celle du monde du lot B, mesurée sur une branche locale qui contient le code du point 8 quaterdecies, avec la mesure de stabilité sur trois graines en description. Cette pull request passe avant celle du point 8 quaterdecies ; l'agent de code fait passer toute la suite de tests sur la branche locale avant de demander la fusion, comme aux points 8 quater à 8 sexies.
- Le découpage de `panneau` n'est pas dans cette pull request. Si `panneau` dépasse encore 8 minutes après l'allègement du point 8 duodecies, l'agent de code s'arrête et le signale (Technical Plan, point 5). Le propriétaire décide alors du découpage. Option envisagée le 2026-12-10 : les parties de la branche et de `main` sont jouées dans deux tâches parallèles de `.github/workflows/`, puis comparées dans une troisième. Ce découpage passe par une pull request protégée à part.

### Palier 3 septies (amendement 2) : lot A, les ressources

#### 8 sexdecies (amendement 2). Action : les scénarios du lot A, en attente (pull request de scénarios)

- `tests/scenarios/marche.feature` (Modify) :
  - S11 : sur le monde de la graine 1, chaque minerai et chaque gaz est échangé par au moins une station. Le plasma est échangé par exactement deux stations. Chaque station échange au moins `traded_per_station` minerais et gaz, plasma non compté ;
  - S12 : dans une station, le prix en station d'un objet est `station_base_price` : le `base_price` de l'objet × le coefficient de prix de la station pour cet objet ÷ 10 000, arrondi au-dessous, au moins 1. Une station ne présente aucune offre d'échelle pour un objet qu'elle n'échange pas, mais un acteur peut y placer un ordre ;
  - S13 : une station ne consomme pas le plasma ; un gisement de gaz se régénère selon les `deposit_stock` et `regen_ticks` de sa ressource ; le monde du lot A n'a aucun gisement de plasma ;
  - S8 (précisé) : dans la partie jouée par les seuls PNJ, au moins un minerai et au moins un gaz sont vendus, et les transporteurs échangent au moins un gaz ;
  - S9 (réécrit) : l'objet `item_c` est ajouté aux seuls réglages, avec `stations_trading` égal à 2. L'étape fixe les coefficients de prix des deux stations qui l'échangent : 10 000 dans la station 1, et 15 000 dans la station 2 (30 × 10 000 ÷ 20, les deux prix de `marche.feature:187` à l'amendement 1). Le joueur l'achète dans la station 1 et le revend dans la station 2. Les montants 870 et 1251 ne changent pas ; une troisième station qui ne l'échange pas ne présente aucune offre ;
- `tests/scenarios/*.feature` (Modify) : les clés `ore_a` et `ore_b` deviennent `ore_1` et `ore_2` (101 occurrences, qui ne changent pas le sens des scénarios). Jusqu'à la fusion du point 8 septdecies, `tunables.toml` garde `ore_a` et `ore_b` : `compat_j1.py` cherche la clé `ore_1`, et à défaut `ore_a`.
- `tests/scenarios/steps/compat_j1.py` (Modify) : les deux formes de `Item` (`base_prices` et `start_stock`, ou `base_price`, le coefficient de station et `start_stock_min` à `start_stock_max`), de `Station` (avec ou sans `traded_items` et `price_coefficients_bp`), des réglages de gisement (globaux ou par objet), et des clés d'objet. `construire_tunables` ne garde que les clés de `_champs(Tunables)` : `deposits_min` et `deposits_max`, puis `mining_rate`, sont ignorés quand le code ne les déclare plus. Il donne `deposits` à chaque ressource des réglages de test. `a_prix_fixes`, pour les scénarios joués sur `tunables.toml`, met `traded_per_station` à 0 et donne le `deposit_stock` voulu à chaque objet, quand le code a ces champs.
- `tests/scenarios/observabilite.feature` (Modify) et `steps_observabilite.py` : l'indice de prix porte sur les seuls minerais, comme à l'amendement 1 ; l'étape de la ligne 76 vend donc chacun des minerais, au lieu de `ore_a` et `ore_b` seuls. La définition de l'indice ne change pas.
- `tests/scenarios/steps/steps_ecrans.py` (Modify) : la clé tirée d'un identifiant (ligne 45) lit la liste des objets.
- `tests/scenarios/steps/steps_marche.py`, `steps_ecrans.py`, `steps_partie.py`, `steps_noyau.py`, `steps_observabilite.py` (Modify) : les étapes, et les fonctions qui tirent un numéro d'objet de sa clé (elles lisent la liste des objets au lieu de calculer `ord(lettre)`).
- `tests/scenarios/en_attente.txt` (Modify) : S11 à S13 en attente.

#### 8 septdecies bis (amendement 2). Action : les bornes du lot A (pull request protégée)

- `tests/economie/bornes.py`, `tests/observabilite/test_bornes_m1.py` (Modify) : des bornes qui tiennent à la fois sur la partie de référence du lot B et sur celle du lot A (fourchettes par objet, plus haut prix en station des ressources), mesurée sur une branche locale qui contient le code du point 8 septdecies ; la mesure de stabilité sur trois graines en description.
- `tests/economie/test_prix.py` (Modify) : le calcul part du stock de départ tiré de chaque station, et non plus de stocks nuls (l'assertion de la ligne 127 tombe) ; il passe par `compat_j1.py` pour lire les deux formes.
- `tests/economie/test_bornes.py` (Modify) : les prix de base lus par `compat_j1.py` (`station_base_price` ou `base_prices`) ; le monde de la graine 1 remesuré.
- `tests/rejeu/test_partie_reference.py` (Modify) : `deposit_stock` et `regen_ticks` réduits pour chaque objet par `compat_j1.py`, au lieu des réglages globaux.
- `tests/observabilite/test_recalcul.py` (Modify) : l'indice de prix sur dix minerais (ligne 61), comme au point 8 sexdecies.
- Ordre : avant la pull request du point 8 septdecies ; l'agent de code fait passer toute la suite de tests sur la branche locale avant de demander la fusion.

#### 8 septdecies (amendement 2). Action : les ressources (pull request de fonctionnalité)

- `src/fourx/schema/market.py` (Modify) : `ItemKind` ; `Item` gagne `kind`, `base_price`, les réglages par ressource du point 1, et perd `base_prices` et `start_stock` ; le prix de base d'une station par coefficient (ADR 0013 : le calcul reste ici).
- `src/fourx/core/tunables.py` (Modify) : les réglages nouveaux ; la validation : ressources avant modules, `systems_min` au moins égal au nombre de gisements, `stations_trading` au plus `stations_min`, `traded_per_station` au plus le nombre de ressources tirées, le prix le plus bas toujours positif.
- `src/fourx/core/tunables.toml` (Modify) : les 14 ressources, aux valeurs du prototype (`essai-monde-riche`, commit 3de3c3c) :

  | Clés | `base_price` | `start_stock_min` à `start_stock_max` | `deposits` | `deposit_stock` | `regen_ticks` | `consumed` | `stations_trading` |
  | :-- | --: | :-- | --: | --: | --: | :-- | --: |
  | `ore_1` à `ore_10` | 10, 11, 12, 12, 13, 13, 14, 14, 15, 15 | 2 000 à 6 000 | 3 | 20 000 | 10 000 | oui | 0 (tiré) |
  | `gas_1` à `gas_3` | 24, 28, 32 | 2 000 à 6 000 | 2 | 20 000 | 10 000 | oui | 0 (tiré) |
  | `plasma_1` | 400 | 200 à 400 | 0 (1 au lot C) | 1 500 | 50 000 | non | 2 |

  Tous ont un volume de 1. Sorte : `ore` pour `ore_1` à `ore_10`, `gas` pour `gas_1` à `gas_3`, `plasma` pour `plasma_1`. Réglages du monde : `traded_per_station` 8, `price_coefficient_min_bp` 8 000, `price_coefficient_max_bp` 12 000 ; `consumption_bp` réglé par la procédure de réglage du point 8 quaterdecies (70 dans le prototype) ; `deposits_min` et `deposits_max` retirés.
- `src/fourx/core/state.py` (Modify) : `Station.traded_items` et `Station.price_coefficients_bp`, publics, avec leurs défauts.
- `src/fourx/core/world.py` (Modify) : les tirages du Technical Plan, point 3. Chaque tirage est `keyed_below` sans remise, comme `_placer`, sur des candidats triés par identifiant :

  | Ordre | Motif | Entité | Candidats | Nombre tiré |
  | :-- | :-- | :-- | :-- | :-- |
  | 1 | `world_size`, `tree`, `extra_link_count`, `extra_links`, `station_count`, `stations`, `npc_count` | inchangées | inchangés | inchangé |
  | 2 | `deposits` | le rang du gisement, de 1 à la somme des `deposits` | les systèmes encore libres | un par gisement, par `_placer` |
  | 3 | `traded_cover` | l'identifiant de l'objet | les stations | une station pour chaque minerai et chaque gaz à `stations_trading` nul, dans l'ordre des objets |
  | 4 | `traded_fill` | (station − 1) × nombre d'objets + k, k = 1, 2, … | les minerais et gaz à `stations_trading` nul que la station n'échange pas encore | jusqu'à ce que la station en échange `traded_per_station`, couverture comprise ; aucun si elle en a déjà autant |
  | 5 | `item_stations` | (objet − 1) × `stations_max` + k | les stations qui n'échangent pas encore l'objet | `stations_trading` stations pour chaque objet à `stations_trading` positif |
  | 6 | `price_coefficients` | (station − 1) × nombre d'objets + objet | | un coefficient entre `price_coefficient_min_bp` et `price_coefficient_max_bp`, pour chaque objet échangé ; 10 000 sinon |
  | 7 | `start_stocks` | la même | | un stock entre `start_stock_min` et `start_stock_max`, pour chaque objet échangé ; 0 sinon |

  Si `traded_per_station` vaut 0, les tirages 3 à 5 sont sautés, et chaque station échange tous les objets. `npc_count` n'est pas tiré par `generate`, mais par `world.npc_count`, inchangé. `world.label("ore", n)` rend la clé de l'objet n, au lieu d'une lettre. Les gisements sont donnés aux ressources dans l'ordre des objets : les `deposits` du premier objet d'abord. Cette règle remplace la parité de l'identifiant. Le motif `deposit_count`, `GISEMENTS_PAR_MINERAI` (`core/tunables.py`) et `NOMBRE_DE_MINERAIS` (`schema/market.py`) sont retirés. Les ancres des canaris `taille-du-monde-par-hash` et `portefeuille-d-un-autre-acteur` dans `world.py` et `observe.py` sont gardées.
- `src/fourx/core/step.py` (Modify) : consommation des seuls objets consommés ; régénération par ressource.
- `src/fourx/core/market/ladder.py` (Modify) : l'échelle des seuls objets échangés, au prix par coefficient.
- `src/fourx/core/observe.py`, `src/fourx/schema/observation.py` (Modify) : les objets échangés, les coefficients, la sorte des objets.
- `src/fourx/policies/hauler.py`, `gain.py`, `geometry.py`, `scripted_miner.py`, `roles.py` (Modify) : le choix parmi les ressources seules (un objet de sorte `module` n'est jamais choisi par le transporteur), et les stations qui les échangent.
- `src/fourx/clients/texts.py`, `current.py`, `frames.py`, `model.py`, `system_view.py` (lignes 39, 41, 45, 53), `textual_app.py` (ligne 704) (Modify) : `texts.minerai(ore_id)` est retiré ; ses appelants emploient `texts.objet`, qui prend la liste des objets (`public_tunables.items`) au lieu de l'observation entière : `model.py` (lignes 80 et 407) la lit dans les réglages publics qu'il garde. `texts.py` (ligne 87) lit le prix en station par `station_base_price`.
- `src/fourx/clients/textual_app.py` (Modify) : le choix du minerai loin d'un gisement parcourt les ressources de la liste, au lieu des lettres `("a", "b")` des lignes 1056 à 1060.
- `src/fourx/clients/market.py` (Modify) : le prix de base lu par `station_base_price`, au lieu de `base_prices` (lignes 67 et 68).
- `src/fourx/clients/analysis.py` (Modify) : le rôle de palette `ore_a` de `COULEURS_DES_STATIONS` (ligne 41) suit le renommage des rôles de `palette.py`.
- `src/fourx/clients/market_view.py`, `system_view.py`, `units.py`, `palette.py`, `price_history.py` (Modify) : le marché groupé par sorte ; les gisements d'un système ; le prix de base lu par `station_base_price` (`price_history.py`, ligne 62). La couleur d'un objet ne vient plus du rôle de palette de même nom que sa clé (`palette.role_objet`), que les clés `ore_1` et suivantes n'ont pas : par défaut, un objet prend la couleur de sa sorte. L'icône et la couleur de chaque sorte sont proposées par l'agent de code, et l'essai `ressources` les tranche (décision du propriétaire du 2026-12-23) ; les icônes restent dans `units.py` seul.
- `tests/clients/test_palette.py` (Modify) : les couples de contraste des rôles renommés.
- `src/fourx/tools/essai.py`, `generated_game.py`, `metrics.py`, `ranges.py` (Modify) : la situation `ressources` ; les métriques et fourchettes par objet ; les plafonds de durée des situations existantes, remesurés.
- Versions : table du palier 3 octies bis.
- `tests/aide_monde.py`, `tests/aide_observation.py`, `tests/aide_evenements.py` (Modify, hors des chemins protégés) : les champs nouveaux de `Station` et de `StationView`, et les clés `ore_1` et `ore_2`.
- `tests/core/test_monde_version_empreintes.py` (Modify) : les gisements par ressource, au lieu de deux par minerai ; `world.label` (lignes 166 et 167) ; `RULES_REVISION` et `SNAPSHOT_SCHEMA_VERSION` (lignes 215 et 268).
- `tests/schema/test_schema.py` (Modify) : `PROTOCOL_VERSION` (ligne 237).
- `tests/core/test_entiers_64_bits.py` (Modify) : `deposits` donné à chaque ressource de ses réglages (ligne 45).
- `tests/server/test_partie.py` (Modify) : le `deposit_stock` de chaque objet, au lieu du réglage global (ligne 446).
- `tests/core/test_tunables.py`, `test_step.py`, `tests/schema/test_market.py`, `tests/proprietes/test_proprietes.py`, `tests/proprietes/test_marche.py`, `tests/policies/*`, `tests/clients/*`, `tests/tools/test_essai.py`, `test_generated_game.py`, `test_metrics.py`, `test_ranges.py` (Modify) : les tests de chaque changement ; les clés `ore_1` et `ore_2`.
- `tests/references/rules-<n>/` (Create) : empreintes régénérées ; `rules_version` + 1.
- `tests/references/rules-<n-1>/` (Delete).
- `tests/scenarios/en_attente.txt` (Modify) : S11 à S13 retirés.
- `docs/interface/charte.md` (Modify) : les icônes et les couleurs des sortes validées par l'essai, le marché groupé ; captures régénérées.

### Palier 3 octies (amendement 2) : lot C, les modules

#### 8 octodecies (amendement 2). Action : les scénarios du lot C, en attente (pull request de scénarios)

- `tests/scenarios/noyau.feature` (Modify) :
  - S14 : à quai, `FitModule` monte un module du hangar, et `UnfitModule` l'y range ; refus : hors quai (`NOT_AT_STATION`), objet qui n'est pas un module (`NOT_A_MODULE`), aucun module au hangar (`QUANTITY_EXCEEDS_HANGAR`), deux emplacements pleins (`NO_FREE_SLOT`), module non monté (`MODULE_NOT_FITTED`) ;
  - S15 : le gisement de plasma existe, et se régénère selon ses propres réglages ; sans module de gaz, `Mine` sur un gisement de gaz est refusé (`NO_MODULE_FOR_RESOURCE`) ; un module de gaz extrait une unité tous les deux ticks ; deux modules de minerai en extraient deux par tick ;
  - S16 : un vaisseau créé porte un `module_mine_ore`, émis comme dotation ; la conservation des biens tient avec les modules montés ; `CreateCharacter` ne porte aucun choix de module.
- `tests/scenarios/marche.feature` (Modify) : S8 (précisé) : la partie jouée par les seuls PNJ contient au moins un `FitModule` et un `UnfitModule` acceptés, aucun refus `NO_MODULE_FOR_RESOURCE` pour un PNJ, et il reste des modules en stock dans au moins une station.
- **Le minage des scénarios (décision du propriétaire du 2026-12-23).** Les nombres des scénarios sont réécrits pour qu'ils tiennent avec l'ancien code et avec le nouveau, sans réglage nouveau :
  - sur un état construit à la main par les étapes (`noyau.feature`, `observabilite.feature`, `rejeu.feature`), un vaisseau mine 2 unités par tick : `mining_rate` = 2 avec l'ancien code ; deux `module_mine_ore` montés par `compat_j1.py` avec le nouveau ;
  - dans une partie jouée par le serveur (`partie.feature`, `ecrans.feature`), un vaisseau créé n'a qu'un module : il mine 1 unité par tick (`mining_rate` = 1 avec l'ancien code), avec `cargo_capacity` réduite à 20 ;
  - « le minage a duré `cargo_capacity` ÷ `mining_rate` ticks » devient « `cargo_capacity` × `mining_period` ÷ nombre de modules ticks », calculé par `compat_j1.py` ; le réglage public montré est `module_slots`.
- `tests/scenarios/noyau.feature`, `observabilite.feature`, `rejeu.feature`, `partie.feature`, `ecrans.feature` (Modify) : les nombres de minage réécrits selon ces rythmes (par exemple, à `noyau.feature:27-30`, 18 puis 20 unités après 9 puis 10 ticks, au lieu de 90 et 100).
- `tests/scenarios/steps/steps_noyau.py`, `steps_marche.py`, `steps_partie.py`, `steps_observabilite.py`, `steps_ecrans.py` (Modify) : leurs étapes ; la lecture de `mining_rate` passe par `compat_j1.py`.
- `tests/scenarios/steps/compat_j1.py` (Modify) : quand le code déclare `ItemKind.MODULE`, il ajoute aux réglages de test les trois modules, après les ressources et après `item_c` (règle « ressources avant modules »), aux valeurs du point 8 novodecies, et allonge les soutes, stocks et hangars des états qu'il construit. Il monte deux `module_mine_ore` sur chaque vaisseau construit par une étape. Il lit le rythme de minage d'un vaisseau (`mining_rate`, ou ses modules) et `full_stock` par objet.
- `tests/aide_monde.py`, `tests/aide_observation.py` (Modify, hors des chemins protégés) : les mêmes modules de test, et les tuples de soute et de stock allongés (`aide_monde.py`, lignes 70, 122, 129 ; `aide_observation.py`, lignes 29, 83, 99).
- `tests/scenarios/en_attente.txt` (Modify) : S14 à S16 en attente.

#### 8 novodecies bis (amendement 2). Action : les bornes du lot C (pull request protégée)

- `tests/economie/bornes.py`, `tests/observabilite/test_bornes_m1.py` (Modify) : la borne d'émission d'une fenêtre ajoute la valeur de rachat la plus haute de toutes les dotations d'objets (`ItemGranted`) faites depuis le début de la partie, et sa part du minage prend le rythme et le prix les plus hauts de chaque sorte (point 2) ; le plafond de vitesse compte l'achat du changeur et la masse minimale sans lui (Technical Plan, point 8) ; des bornes qui tiennent sur les parties de référence des lots A et C, mesurées sur une branche locale qui contient le code du point 8 novodecies.
- `tests/economie/test_prix.py` (Modify) : `full_stock` lu pour chaque objet, par `compat_j1.py`.
- `tests/economie/test_bornes.py`, `tests/economie/bornes.py`, `tests/rejeu/test_partie_reference.py` (Modify) : le minage sans `mining_rate`, par `compat_j1.py` ; `COURTS` garde `jump_ticks` seul. Dans `test_bornes.py`, le cas de la ligne 151 (`mining_rate` = 3) passe à deux modules ; celui de la ligne 177 (`mining_rate` = 5000, un cycle de moins d'un tick) devient le cycle le plus court possible, un tick : `cargo_capacity` de 2 et deux modules. `bornes.py` (ligne 99) suit.
- Ordre : avant la pull request du point 8 novodecies, comme au point 8 septdecies bis.

#### 8 novodecies ter (amendement 2). Action : l'outillage du lot C (pull request protégée)

- `tests/core/test_determinisme_statique.py` (Modify) : analyse aussi `schema/roles.py` s'il existe (condition `is_file()`, comme pour `schema/market.py`), avec la division entière permise (précédent : point 4 de J1).
- `setup.cfg`, `tests/outillage/test_mutation.py` (Modify) : `src/fourx/clients/equipment_view.py` ajouté à la fin de la liste `do_not_mutate`, comme les autres vues.
- Ordre : après la fusion du point 8 novodecies bis, avant la pull request du point 8 novodecies.

#### 8 novodecies (amendement 2). Action : les modules (pull request de fonctionnalité)

- `src/fourx/schema/orders.py` (Modify) : `FitModule`, `UnfitModule` ; `CreateCharacter` inchangé.
- `src/fourx/schema/events.py`, `src/fourx/schema/results.py` (Modify) : `ModuleFitted`, `ModuleUnfitted`, `ItemGranted` (privés) ; les quatre refus.
- `src/fourx/schema/market.py` (Modify) : les champs de module (`extracts`, `mining_period`) ; le nombre d'unités extraites par un équipement ; `full_stock` et `ladder_block` lus par objet, à défaut ceux de `Tunables`.
- `src/fourx/core/step.py` (ligne 1105), `src/fourx/core/market/ladder.py`, `src/fourx/core/tunables.py` (`price_rules`), `src/fourx/clients/market.py`, `price_history.py` (Modify) : `full_stock` et `ladder_block` lus par objet.
- `src/fourx/clients/model.py` (lignes 302 à 310), `src/fourx/clients/texts.py` (ligne 224) (Modify) : la durée du minage lue dans l'équipement, au lieu de `mining_rate`.
- `src/fourx/core/tunables.py`, `tunables.toml` (Modify) : `mining_rate` est retiré, la période de chaque module le remplace ; `module_slots` (2), le nombre d'emplacements ; `deposits` de `plasma_1` passe de 0 à 1 ; les 3 modules, aux valeurs du point 1 (volume 50 ; prix 8 000, 16 000, 60 000 ; stock de départ 3 à 5 ; `stations_trading` 4, 2, 1 ; `mining_period` 1, 2, 20 ; non consommés ; `full_stock` 6, `ladder_block` 1) ; `switcher_count` 1, `plasma_miner_count` 1, `gas_miner_bp` 2 000 ; la validation : `hauler_count` + `switcher_count` + `plasma_miner_count` au plus `npc_min`.
- `src/fourx/core/state.py` (Modify) : `Ship.module_ids`, privé.
- `src/fourx/core/step.py` (Modify) : les contrôles et l'application des montages (Technical Plan, point 3) ; le minage par module ; à la création d'un vaisseau, le module de départ (le premier objet de sorte `module` qui extrait `ore` ; aucun si les réglages n'en ont pas) ; à la création d'un PNJ, sa dotation d'objets selon son métier, par `role_of` (Technical Plan, point 6).
- `src/fourx/core/observe.py`, `src/fourx/schema/observation.py` (Modify) : les modules montés, privés ; les réglages de module, publics.
- `src/fourx/tools/invariants.py` (Modify) : l'invariant 3 avec les dotations (somme des `ItemGranted`) et les modules montés.
- `src/fourx/tools/ranges.py` (Modify) : la part du minage de la borne d'émission par sorte, et le plafond de vitesse (Technical Plan, points 2 et 8), sans `mining_rate`.
- `src/fourx/policies/gain.py` (Modify) : le rythme d'un équipement en paramètre, à la place de `mining_rate`, et les gisements filtrés par la sorte que l'équipement extrait.
- `src/fourx/schema/roles.py` (Create) : `Role`, `RoleCounts` et `role_of` (Technical Plan, point 6), fonction pure en entiers, lue par `core` et par `policies`.
- `src/fourx/policies/roles.py` (Modify) : `decide_for(npc_ids, counts)` associe à chaque métier donné par `role_of` sa politique, dont celle du changeur ; `NpcHost` reçoit ces fonctions et ne change pas.
- `src/fourx/__main__.py` (lignes 69 et 98), `src/fourx/tools/generated_game.py` (ligne 50) (Modify) : construisent `RoleCounts` avec les réglages et `world.npc_count`, et appellent `decide_for(npc_ids, counts)`.
- `src/fourx/policies/scripted_miner.py` (Modify) : un mineur lit son équipement et ne vise que ce qu'il extrait ; la variante du changeur (point 6).
- `src/fourx/clients/equipment_view.py` (Create) : les cadres du service Équipement.
- `src/fourx/clients/station_view.py`, `layout.py`, `textual_app.py`, `texts.py`, `current.py`, `frames.py`, `hangar_view.py` (Modify) : le troisième service et le refus d'un minage sans module ; la barre de la soute rendue plus visible (Technical Plan, point 7), à quai comme ailleurs, et les emplacements à côté. Les icônes des sortes, les touches du service Équipement et la forme de la barre sont proposées par l'agent de code selon la charte actuelle ; l'essai du propriétaire (`make essai NOM=equipement`) les tranche, et la charte prend ce qu'il a validé (décision du propriétaire du 2026-12-23).
- `src/fourx/clients/model.py` (Modify) : l'envoi de `FitModule` et `UnfitModule` (`fit_module` et `unfit_module` composent des ordres : ils suivent le circuit complet, et non le circuit allégé de l'interface de `CLAUDE.md`).
- `src/fourx/tools/essai.py` (Modify) : la situation `equipement` ; dans les situations existantes, les pilotes visent le gisement le plus proche d'une sorte que l'équipement du vaisseau extrait ; les plafonds de durée remesurés.
- Versions : table du palier 3 octies bis.
- `tests/aide_monde.py`, `tests/aide_observation.py`, `tests/aide_evenements.py` (Modify, hors des chemins protégés) : `Ship.module_ids`, `OwnShipView.module_ids`, les événements nouveaux.
- `tests/tools/test_essai.py` (ligne 39), `tests/mesure/test_indicateur_avance.py` (Modify) : l'appel de `decide_for` avec `RoleCounts`.
- `tests/core/test_observe.py` (lignes 213, 217, 275), `tests/clients/test_model.py` (lignes 369, 473), `tests/clients/test_texts.py` (ligne 422), `tests/clients/test_force_layout.py` (ligne 206), `tests/clients/test_textual_app.py` (ligne 984), `tests/core/test_monde_version_empreintes.py` (ligne 184), `tests/server/test_partie.py` (ligne 446), `tests/tools/test_economy.py` (ligne 128), `tests/aide_evenements.py` (ligne 73) (Modify) : `mining_rate` remplacé par les modules ; `MiningStarted.period`.
- `tests/core/test_step.py`, `tests/core/test_market_hangar.py`, `tests/schema/test_schema.py`, `tests/policies/test_scripted_miner.py`, `tests/policies/test_gain.py`, `tests/tools/test_ranges.py`, `tests/policies/test_roles.py`, `tests/clients/test_textual_app.py`, `tests/tools/test_invariants.py`, `tests/tools/test_essai.py` (Modify) : les tests de chaque changement.
- `tests/schema/test_roles.py`, `tests/clients/test_equipment_view.py` (Create) : les tests de `role_of` et du service Équipement.
- `tests/references/rules-<n>/` (Create) : empreintes régénérées ; `rules_version` + 1.
- `tests/references/rules-<n-1>/` (Delete).
- `tests/scenarios/en_attente.txt` (Modify) : S14 à S16 retirés.
- `docs/interface/charte.md` (Modify) : le service Équipement et la barre de la soute ; leurs captures.

### Palier 3 octies bis (amendement 2) : les versions de chaque lot

Chaque pull request de fonctionnalité d'un lot porte ces valeurs, avec les tests qui les affirment. Une version ne change que si son format ou son comportement change.

| Constante | Fichier | Amendement 1 | Lot B | Lot A | Lot C | Tests qui l'affirment |
| :-- | :-- | --: | --: | --: | --: | :-- |
| `RULES_REVISION` | `core/version.py` | 3 | 4 | 5 | 6 | `tests/core/test_versions.py`, `tests/core/test_monde_version_empreintes.py:215` |
| `SNAPSHOT_SCHEMA_VERSION` | `core/snapshot.py` | 3 | 3 | 4 | 5 | `tests/core/test_versions.py`, `tests/core/test_monde_version_empreintes.py:268` |
| `PROTOCOL_VERSION` | `schema/protocol.py` | 4 | 4 | 5 | 6 | `tests/core/test_versions.py`, `tests/schema/test_schema.py:237` |
| `ORDER_LOG_SCHEMA_VERSION` | `server/order_log.py` | 3 | 3 | 3 | 4 | `tests/server/test_versions_journal.py` |
| `EVENT_SCHEMA_VERSION` | `schema/events.py` | 2 | 2 | 2 | 3 | `tests/core/test_versions.py`, `tests/schema/test_schema.py:208` |
| `PANEL_REVISION` | `tools/generated_game.py` | 1 | 1 | 1 | 1 | `.github/scripts/versions.py` la suit ; `RULES_REVISION` couvre déjà chaque changement |
| `POLICY_VERSION` | `policies/scripted_miner.py` | 4 | 4 | 5 | 6 | `tests/policies/test_scripted_miner.py` |
| `HAULER_POLICY_VERSION` | `policies/hauler.py` | 1 | 1 | 2 | 2 | `tests/policies/test_hauler.py` |

`.github/scripts/versions.py` ne change pas.

### Palier 4 : fin du jalon

#### 9 bis (ADR 0017). Action : l'outil d'essai

Pull request de fonctionnalité, sans scénario : elle n'ajoute aucune règle du jeu. Elle s'ouvre après la fusion de la pull request protégée qui accepte l'[ADR 0017](../adr/0017-essai-de-chaque-fonctionnalite.md). Le lanceur `fourx.__main__` reste le seul module qui relie le serveur en mémoire et le client : l'essai est une option du lanceur, et les situations vivent dans `tools`.

- `src/fourx/tools/essai.py` (Create) : les situations d'essai.
  - `Pilot` (protocole, qui étend `SyncClient`) : `on_update(update) -> SubmitOrders | None`, et la propriété `reached: bool`, vraie quand la situation est atteinte.
    - Un pilote garde un `ClientModel` (`model`) et lui passe chaque mise à jour. Il produit ses ordres par les méthodes du modèle qui produisent ceux du joueur (`move`, `mine`, `dock`, `undock`, `place`, `sell_all`, `transfer`) : il joue comme le joueur, et la numérotation de ses ordres est celle du modèle.
    - Échange avec le modèle : le pilote rend d'abord la réponse de `model.on_update` quand elle existe (la suite d'un ordre en plusieurs temps, comme un désamarrage suivi d'un déplacement). Il ne décide un nouvel ordre que si cette réponse est `None` et que `model.pending` est vide.
    - `reached` n'est vrai que si `model.pending` est vide et que le prédicat de la situation est vrai sur la dernière observation. Dès que `reached` est vrai, `on_update` rend `None`. Le modèle transmis au client n'a donc aucun ordre du pilote en attente.
  - `Situation` (dataclass figée) :
    - `name` : nom court, en minuscules, avec des tirets ;
    - `seed` : graine du monde ;
    - `pilot` : `Callable[[int], Pilot]`, qui reçoit l'identifiant du personnage humain ;
    - `max_ticks` : plafond de la préparation, premier tick compris ;
    - `try_text` : ce qu'il faut essayer, une ou deux phrases.
  - `SITUATIONS` : le registre des situations, par nom. Chaque pull request de fonctionnalité qui change ce que voit ou fait le joueur y ajoute la sienne (ADR 0017).
  - `prepare(game, human_id, situation) -> ClientModel` :
    - attache le pilote au personnage humain ;
    - joue `game.advance(1)` au plus `max_ticks` fois, et s'arrête dès que `reached` est vrai ;
    - détache le pilote et rend son modèle.
    - Si le plafond est atteint avant, `prepare` lève `SituationNotReached`, avec un message qui nomme la situation : elle ne vaut plus pour les règles actuelles.
  - `listing() -> str` : les noms des situations, chacun avec son `try_text`.
- `src/fourx/__main__.py` (Modify) : l'option `--essai NOM`.
  - Avec `--essai`, `--graine` est refusée (erreur d'`argparse`). La graine est celle de la situation, le mode développement est imposé, et les parties sont écrites dans `runs-essais/`.
  - Les PNJ sont attachés en clients synchrones (`attach` et `NpcHost`), pour la préparation puis pour la partie. Le lanceur ordinaire garde son transport : le relais par connexion.
  - Le personnage humain est créé comme dans `jouer`. Puis `prepare` joue la préparation, `game.connect(humain)` ouvre la connexion du client, et `run()` reprend avec l'horloge, à `NOMINAL_TICK_PERIOD_S`, avec `fonction_de_vitesse`.
  - `annoncer` donne la graine et le dossier, au début et à la fin. `game.close()` vient dans un `finally` qui couvre aussi l'échec de la préparation.
  - `--runs` est refusé comme `--graine`. `--periode` et `--dev` sont sans effet : la période est `NOMINAL_TICK_PERIOD_S` et le mode développement est imposé.
  - En cas d'échec, le message de `SituationNotReached` est écrit sur la sortie d'erreur, avec le code de sortie 1.
  - `--essai` sans nom écrit `listing()` sur la sortie standard, avec le code de sortie 0. Un nom inconnu écrit `listing()` sur la sortie d'erreur, avec le code de sortie 2.
  - Le lanceur passe à `FourxApp` le texte du bandeau déjà mis en forme : « essai `<nom>` : `<try_text>` ».
  - La docstring cite l'option.
- `src/fourx/server/game.py` (Modify) : `detach(actor_id)` retire de `self.clients` chaque client synchrone de l'acteur. Il jette aussi sa réponse en attente dans `self._renvoyes` : un ordre rendu par le pilote n'entre pas dans la partie du joueur.
- `src/fourx/clients/textual_app.py`, `model.py` (Modify) :
  - `FourxApp` accepte deux arguments facultatifs :
    - `model: ClientModel | None` : le modèle de la préparation, gardé tel quel. Son historique des prix et des ordres couvre la préparation, et sa numérotation continue. Avant l'ouverture de l'écran, ses alertes sont vidées, par une nouvelle méthode `ClientModel.clear_alerts()`.
    - `try_text: str | None` : un bandeau d'une ligne, `Static(id="essai")`, entre le corps et la barre du bas, qui affiche ce texte. Avec le bandeau, `corps()` retire une ligne de plus. `TAILLE_MINIMALE` ne change pas.
  - Sans ces arguments, rien ne change.
- `Makefile` (Modify) : `make essai NOM=<situation>` lance `uv run --locked python -m fourx --essai $(NOM)`, avec `--symboles-simples` si `SIMPLES=1`, dans le dossier courant. `make essai` sans `NOM` liste les situations, avec le code 0. `essai` entre dans `.PHONY` et dans `make aide`.
- `README.md` (Modify) : la commande `make essai` et le rôle des situations.
- Situations de la session de test du point 9, toutes sur la graine 1. Chaque plafond vaut deux fois la durée de préparation mesurée à l'implémentation, écrite dans la situation et dans la description de la pull request.
  - Règles communes des pilotes :
    - « le plus proche » se compte en sauts (`policies.geometry.distances`), puis par identifiant ;
    - le gisement visé est celui du système le plus proche, et son minerai le premier par identifiant ;
    - si le gisement s'épuise avant que la soute soit pleine, le pilote passe au suivant, hors de `model.seen_empty` ;
    - une vente passe par `sell_all` ou, pour une part, par `place` avec le prix et la durée que donne `market_order` ;
    - le dixième est arrondi vers le bas, avec au moins une unité.
  - La soute est pleine quand elle ne peut plus prendre une unité du minerai miné.

  | Nom | Ce que fait le pilote | Situation atteinte (`reached`) | Ce qu'il faut essayer (`try_text`) |
  | :-- | :-- | :-- | :-- |
  | `depart` | rien | le personnage a un vaisseau (`own_ships` non vide) | Trouve une station sur la carte et entre à quai. |
  | `minage` | va au gisement le plus proche et le mine | `activity` vaut `Activity.MINING` | Mine jusqu'à ce que la soute soit pleine. |
  | `soute-pleine` | mine jusqu'à la soute pleine, puis va dans le système sans station le plus proche | soute pleine ; vaisseau arrêté (`Activity.IDLE`) dans un système sans station | Ta soute est pleine : trouve, sans bouger, la station qui paie le mieux. |
  | `vente` | comme `soute-pleine`, puis va à la station dont la meilleure offre d'achat (`best_bid` de `books_for`) du minerai miné est la plus haute, et s'y amarre | soute pleine ; `docked_station_id` vaut cette station | Vends toute ta cargaison ici. |
  | `ordre-en-file` | comme `vente`, puis vend tout de suite le dixième de la cargaison, pour avoir de quoi payer des frais | à quai ; `wallet_balance` positif ; cargaison non vide | Place une vente plus chère que le meilleur acheteur, retrouve-la dans le carnet, puis annule-la. |
  | `achat-revente` | comme `vente`, puis vend toute la cargaison | à quai ; `wallet_balance` positif ; cargaison vide | Achète un objet bon marché ici, charge-le dans la soute et revends-le plus cher ailleurs. |
  | `prix` | comme `achat-revente`, puis attend à quai | à quai ; tick supérieur à 28 900, soit plus d'un jour d'historique | Ouvre l'évolution des prix (`g`) et dis si c'est le bon moment pour vendre. |

- `.gitignore` (Modify, dans la pull request protégée qui accepte l'ADR 0017) : `/runs-essais/`. Les parties d'essai restent hors de `runs/`, que la page d'accueil lit comme la racine des parties jouées.
- `tests/tools/test_essai.py` (Create) :
  - chaque situation est atteinte avant son plafond, et son prédicat est vrai sur la dernière observation ;
  - `SituationNotReached` est levée quand le plafond est trop bas ;
  - le pilote rend d'abord la réponse du modèle, et `None` dès que la situation est atteinte ; le modèle rendu n'a aucun ordre en attente ;
  - `listing()`.
  - La situation `prix` est marquée `lent`.
- `tests/server/test_partie.py` (Modify) : après `detach`, un ordre renvoyé par le client détaché n'entre pas, et le client ne reçoit plus de mise à jour.
- `tests/clients/test_textual_app.py` (Modify) :
  - le modèle transmis garde son historique des prix et perd ses alertes ;
  - le bandeau et la taille du corps avec le bandeau ;
  - sans arguments, l'écran ne change pas.
- `tests/test_point_d_entree.py` (Modify) :
  - `--essai` refuse `--graine` ;
  - `--essai` refuse `--runs` ; sans nom, il liste avec le code 0 ;
  - un nom inconnu donne le code 2 ;
  - un plafond atteint donne le code 1, et le dossier de la partie est libéré.

#### 9. Action : partie d'essai et livraison

- Le propriétaire joue au moins 20 000 ticks et dit s'il sait où vendre, et pourquoi (objectif 10).
- `docs/designs/niveau-2-j1-commerce.md` (Modify) : le compte rendu, avec les liens vers les contrôles.
- `docs/feuille-de-route.md` (Modify) : J1 « livré », sur décision du propriétaire.

`compat_j1.py` est retiré par les premières pull requests de tests de J2 : la protégée d'abord, puis celle de scénarios.

**(amendement 1, précisé)**

- Le propriétaire joue au moins 20 000 ticks. Il dit savoir où vendre et pourquoi, savoir passer un ordre de marché, le suivre et l'annuler (objectif 10).
- (ADR 0017) Une session de test précède la partie. Elle comprend sept essais, un par situation du point 9 bis, chacun lancé par `make essai`. L'agent de code écrit pour chaque essai une ou deux questions de ressenti (facile, clair, intéressant), et note les réponses du propriétaire pendant la session. Les réponses et le bilan vont dans le compte rendu de ce point. La session ne décide pas de la livraison : elle propose les corrections à faire avant la partie.
- Remplace la phrase précédente : `compat_j1.py` est retiré par les premières pull requests de tests du prochain amendement de J1, ou de J2 s'il vient avant : la protégée d'abord, puis celle de scénarios.


**(amendement 2, précisé)**

- **À chaque pull request :** les contrôles obligatoires, dont `rejeu` (deux valeurs de `PYTHONHASHSEED`), `panneau`, `mutation` et `termes-interdits`. Le lien du contrôle est cité dans la description.
- **Point 8 duodecies :** les commits d'allègement ne changent ni les empreintes régénérées du lot B, ni la partie générée de `panneau`, rejouée octet pour octet. La preuve que l'observation ne change pas est le test d'égalité de `tests/core/test_observe.py`.
- **`compat_j1.py` :** remplace la règle de l'amendement 1 ci-dessus. Il est retiré après la fusion du lot C, par les deux premières pull requests de tests qui suivent : la protégée d'abord (`tests/economie/`, `tests/rejeu/`), puis celle de scénarios (`compat_j1.py` en Delete).
- **À chaque lot :** la mesure de stabilité (aucun stock plein plus de 25 % du temps) sur trois graines, et la durée des contrôles `rejeu` et `panneau`, données dans la description ; l'essai du propriétaire avec `make essai NOM=<situation du lot>`, avant le lot suivant.
- **À la fin du lot C :** la session de test couvre les dix situations (les sept du point 9 bis, puis `monde`, `ressources` et `equipement`), puis le critère de sortie de J1 (objectif 10), par une partie du propriétaire. La partie jouée par les seuls PNJ montre des échanges de gaz par les transporteurs, et des modules encore en stock (S8).

--------------------------------------------------------------------------------

*Drafted with EGM*
