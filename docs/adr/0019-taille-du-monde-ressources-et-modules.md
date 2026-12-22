# ADR 0019 — La taille du monde, les ressources et les modules

- **Numéro :** 0019
- **Titre :** La taille du monde, les ressources et les modules
- **Statut :** proposée
- **Date :** 2026-12-22
- **Décideur :** le propriétaire
- **Contexte :**
  - L'[ADR 0004](0004-fourchettes-de-la-tranche-0.md) fixe le monde de la tranche 0 : 8 à 12 systèmes, 4 à 6 gisements, 2 à 3 stations, deux minerais, 3 à 5 PNJ. Le CUJ 1 du niveau 1 reprend ces fourchettes.
  - Le 2026-12-10, le propriétaire a décidé un univers plus grand, pour que le marché à files d'ordres de l'amendement 1 de J1 ait de quoi vivre : une soixantaine de systèmes, une dizaine de minerais, 3 gaz, un plasma rare, des modules d'extraction. L'amendement 1 les a renvoyés à un amendement suivant.
  - Le prototype `essai-monde-riche` (branche locale, jamais poussée) les a mis en jeu ; le propriétaire l'a essayé le 2026-12-20 avec `make essai` ([ADR 0017](0017-essai-de-chaque-fonctionnalite.md)). Il a trouvé qu'il y avait trop de stations, et a retenu 4 à 6 stations au lieu des 11 à 13 de l'ébauche du 2026-12-10.
  - Deux des conditions de révision de l'ADR 0004 sont atteintes : un jalon fixe une autre taille du monde, et la durée d'une partie générée doit être revue. La troisième, une carte lisible en 80 × 24, ne s'applique plus : le client exige un terminal de 120 × 36 depuis l'amendement 2 de M1.
  - L'invariant 3 du niveau 1 ([ADR 0011](0011-conservation-des-biens.md), [ADR 0015](0015-conservation-des-ordres-et-calculs-du-marche.md)) compte les biens en soute, dans les stations, dans les hangars et dans les ordres de vente. Il ne connaît ni un module monté sur un vaisseau, ni un objet donné à la création d'un vaisseau ou d'un PNJ.
- **Options :**
  - **(a) Garder les fourchettes de l'ADR 0004 et deux minerais :** aucune carte à refaire, aucune durée à revoir. Mais le transporteur n'a que deux minerais à échanger, et la distance compte peu (alternative M de J1).
  - **(b) Un monde plus grand, aux fourchettes tirées par la graine, avec 14 ressources et 3 modules :** l'univers demandé par le propriétaire, essayé sur prototype. Il faut une carte lisible à 65 systèmes, et une partie générée qui tienne en CI.
  - **(c) Un monde plus grand, mais fixe, écrit dans les réglages :** un seul monde à régler. Mais les scénarios et les mesures ne couvriraient qu'une carte, alors que l'ADR 0004 a choisi des mondes tirés par la graine.
- **Décision :** l'option (b). La graine tire, dans le monde de J1 :
  - 55 à 65 systèmes reliés en un graphe connexe, avec au plus 18 liens en plus de l'arbre ;
  - 4 à 6 stations, une au plus par système. Chaque station échange 8 des 13 minerais et gaz, et chaque minerai et chaque gaz est échangé par au moins une station ; 2 stations échangent aussi le plasma ;
  - 14 ressources : 10 minerais, 3 gaz, 1 plasma, aux clés neutres (`ore_1`…, `gas_1`…, `plasma_1`) ; leurs noms viendront de la voie univers ;
  - 3 gisements par minerai, 2 par gaz, 1 de plasma, un au plus par système ;
  - 3 modules d'extraction (`module_mine_ore`, `module_mine_gas`, `module_mine_plasma`), vendus par 4, 2 et 1 stations, avec un stock créé avec le monde ; un vaisseau a 2 emplacements de module ;
  - 22 à 26 PNJ, dont 4 transporteurs ; parmi les mineurs, un sur cinq pour le gaz, un pour le plasma, et un changeur de module.

  Les fourchettes sont des réglages : les changer change `rules_version`.

  L'invariant 3 devient : « les biens se conservent : aucune quantité n'est négative, et, pour chaque objet, stock de départ + dotations + extrait = en soute + monté sur les vaisseaux + en stock dans les stations + dans les hangars + bloqué dans les ordres de vente + consommé ». Les *dotations* sont les objets donnés à la création : le module de minerai de tout vaisseau, et la dotation de modules d'un PNJ selon son rôle.
- **Conséquences :**
  - le CUJ 1 du niveau 1 reprend ces fourchettes, à la place de celles de l'ADR 0004 ;
  - `world.generate` tire en plus les objets échangés de chaque station, leurs coefficients de prix et les stocks de départ ; `core` tire le rôle de chaque PNJ ; chaque tirage a son motif ;
  - l'observation se construit en deux parties, publique et partagée, puis privée, pour qu'une partie générée de 100 000 ticks tienne dans une tâche de CI ;
  - les fourchettes de la page d'accueil de M2 sont recalculées sur la nouvelle partie de référence ;
  - le contrôle des invariants compte les dotations et les modules montés.
- **Condition de révision :** la carte devient illisible sur un terminal de 120 × 36 ; ou une partie générée de 100 000 ticks dépasse la limite d'une tâche de CI ; ou un jalon suivant fixe la taille du monde en ligne.
- **Sections du niveau 1 modifiées,** dans la pull request qui accepte cette ADR : CUJ 1 (le propriétaire joue la tranche 0), les deux premières puces de « Given » ; §4, l'invariant 3.
