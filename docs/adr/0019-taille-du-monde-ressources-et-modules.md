# ADR 0019 — La taille du monde, les ressources et les modules

- **Numéro :** 0019
- **Titre :** La taille du monde, les ressources et les modules
- **Statut :** acceptée
- **Date :** 2026-12-22 ; acceptée le 2026-12-23, avec l'approbation de l'amendement 2 du niveau 2 de J1
- **Décideur :** le propriétaire
- **Contexte :**
  - L'[ADR 0004](0004-fourchettes-de-la-tranche-0.md) fixe le monde de la tranche 0 : 8 à 12 systèmes, 4 à 6 gisements, 2 à 3 stations, deux minerais, 3 à 5 PNJ. Le CUJ 1 du niveau 1 reprend ces fourchettes.
  - Le 2026-12-10, le propriétaire a décidé un univers plus grand, pour que le marché à files d'ordres de l'amendement 1 de J1 ait plus d'objets à échanger, et des stations plus éloignées : une soixantaine de systèmes, une dizaine de minerais, 3 gaz, un plasma rare, des modules d'extraction. L'amendement 1 les a renvoyés à un amendement suivant.
  - Le prototype `essai-monde-riche` (branche locale, jamais poussée) les a mis en jeu ; le propriétaire l'a essayé le 2026-12-20 avec `make essai` ([ADR 0017](0017-essai-de-chaque-fonctionnalite.md)). Il a trouvé qu'il y avait trop de stations, et a retenu 4 à 6 stations au lieu des 11 à 13 de l'ébauche du 2026-12-10.
  - Le propriétaire revient sur l'option (c) de l'ADR 0004, avec une taille plus grande ([README des ADR](README.md) : une décision peut revenir sur une option). Aucune condition de révision de l'ADR 0004 n'est atteinte telle qu'écrite : elle vise le monde en ligne, et une durée de rejeu qui dépasse la limite de la CI. Sa condition sur une carte lisible en 80 × 24 ne s'applique plus : le client exige un terminal de 120 × 36 depuis l'amendement 2 de M1.
  - L'invariant 3 du niveau 1 ([ADR 0011](0011-conservation-des-biens.md), [ADR 0015](0015-conservation-des-ordres-et-calculs-du-marche.md)) compte les biens en soute, dans les stations, dans les hangars et dans les ordres de vente. Il ne connaît ni un module monté sur un vaisseau, ni un objet donné à la création d'un vaisseau ou d'un PNJ.
- **Options :**
  - **(a) Garder les fourchettes de l'ADR 0004 et deux minerais :** aucune carte à refaire, aucune durée à revoir. Mais le transporteur n'a que deux minerais à échanger, et, sur 8 à 12 systèmes, la distance compte peu (constat de l'amendement 2 du [niveau 2 de J1](../designs/niveau-2-j1-commerce.md)).
  - **(b) Un monde plus grand, dont la graine tire la taille dans des fourchettes, avec des ressources de plusieurs sortes et des modules d'extraction (14 ressources et 3 modules au prototype) :** l'univers demandé par le propriétaire, essayé sur prototype. Il faut une carte lisible à 65 systèmes, et une partie générée qui tienne en CI.
  - **(c) Un monde plus grand, mais fixe, écrit dans les réglages :** un seul monde à régler. Mais les scénarios et les mesures ne couvriraient qu'une carte, alors que l'ADR 0004 a choisi des mondes tirés par la graine.
- **Décision :** l'option (b). Elle ne fixe que ce qui modifie le niveau 1 : les fourchettes du CUJ 1, l'existence des sortes de ressources et des modules, et l'invariant 3. Les comptes détaillés sont des réglages, décrits aux points 1 et 6 du Technical Plan du [niveau 2 de J1](../designs/niveau-2-j1-commerce.md) (amendement 2), et les changer ne révise pas cette ADR : cela change seulement `rules_version`. La graine tire, dans le monde de J1 :
  - 55 à 65 systèmes reliés en un graphe connexe ;
  - 4 à 6 stations, une au plus par système, chacune n'échangeant qu'une partie des objets ;
  - des ressources de plusieurs sortes (minerais, gaz, plasma), chacune avec ses gisements, aux clés neutres ; leurs noms viendront de la voie univers ;
  - des modules d'extraction, un par sorte de ressource : un vaisseau ne mine une sorte qu'avec le module qui l'extrait. Les modules sont des objets comme les autres : ils s'achètent, se vendent et se conservent ;
  - 22 à 26 PNJ, dont des transporteurs, et des mineurs équipés selon leur métier.

  L'invariant 3 devient : « les biens se conservent : aucune quantité n'est négative, et, pour chaque objet, stock de départ + dotations + extrait = en soute + monté sur les vaisseaux + en stock dans les stations + dans les hangars + bloqué dans les ordres de vente + consommé ». Les *dotations* (dotations d'objets) sont les objets donnés à la création : le module de minerai de tout vaisseau, et les modules donnés à un PNJ selon son métier. Elles se distinguent de la dotation des PNJ en argent. Un module monté occupe un emplacement, pas la soute.
- **Conséquences :**
  - le CUJ 1 du niveau 1 reprend ces fourchettes, à la place de celles de l'ADR 0004 ; à la place de « 4 à 6 gisements », il dit « des gisements, un au plus par système, en nombre fixé par les réglages » ;
  - à l'acceptation de cette ADR, l'ADR 0004 passe à « remplacée par n° 0019 » : toutes ses fourchettes sont reprises ici. Son autre décision reste vraie : une station et un gisement peuvent partager un système ;
  - `world.generate` tire en plus les objets échangés de chaque station, leurs coefficients de prix et les stocks de départ ; chaque tirage a son motif ; le métier d'un PNJ suit sa position d'identifiant, sans tirage ;
  - le temps d'une partie générée de 100 000 ticks est mesuré, pour vérifier qu'elle tient dans la tâche `panneau` (10 minutes) ;
  - les fourchettes de la page d'accueil de M2 sont recalculées sur la nouvelle partie de référence ;
  - le contrôle des invariants compte les dotations et les modules montés.
- **Condition de révision :** la carte devient illisible sur un terminal de 120 × 36 ; ou la tâche `panneau` dépasse sa limite de 10 minutes sur la partie générée de 100 000 ticks ; ou un jalon suivant fixe la taille du monde en ligne.
- **Sections du niveau 1 modifiées :** dans la pull request qui accepte cette ADR, CUJ 1 (le propriétaire joue la tranche 0), les deux premières puces de « Given » ; §4, l'invariant 3.
