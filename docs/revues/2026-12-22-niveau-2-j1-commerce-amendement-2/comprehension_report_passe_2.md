# Étape 6, seconde passe : test de compréhension de l'amendement 2 de J1

- **Cible :** `docs/designs/niveau-2-j1-commerce.md` (FeatureRange 1 à 945, DetailedRange 946 à 1822), passages de l'amendement 2 ; ADR 0019.
- **Relecteur :** `egm-comprehension`, sans contexte, après le commit 57133f4.
- **Date :** 2026-12-22. C'est la seule relecture supplémentaire permise pour cette étape.

## Ce que propose l'amendement 2

L'amendement fait vivre le marché à files d'ordres de l'amendement 1, en trois lots livrés dans l'ordre B, A, C, chacun avec ses scénarios, sa version des règles et un essai `make essai` du propriétaire. Lot B : 55 à 65 systèmes, 4 à 6 stations (une au plus par système), 22 à 26 PNJ dont 4 transporteurs. Lot A : 14 ressources de trois sortes, chacune avec ses réglages (prix de base, gisements, reconstitution, consommation) ; chaque station n'échange qu'une partie des minerais et des gaz, tirée par la graine, à un prix de base multiplié par un coefficient propre ; sans module, tout se mine à `mining_rate`. Lot C : trois modules d'extraction, objets ordinaires vendus et rachetés par 4, 2 ou 1 stations (`full_stock` 6, `ladder_block` 1), montés dans 2 emplacements par `FitModule` et `UnfitModule` à quai ; un module monté n'occupe pas la soute ; chaque module donne une unité par période ; tout vaisseau reçoit un `module_mine_ore`, tracé par `ItemGranted` dans le terme « dotations » de l'invariant 3 ; le rôle des PNJ est une fonction pure de `schema/roles.py` à partir du rang ; un PNJ changeur garde toujours deux modules de la même sorte et échange sa paire à quai quand l'autre sorte paie mieux d'un seuil. L'ADR 0019 ne fige que les fourchettes du monde, l'existence des sortes et des modules, et l'invariant 3 étendu.

## Ce que dit le plan de mise en œuvre de cet amendement

Deux pull requests protégées de documents (8 decies, 8 undecies). Lot B : retrait de `compat_j1.py` (8 duodecies bis) et S10 (8 terdecies) ; mesure de `panneau` puis de `step` et `observe` sur une branche qui contient le monde agrandi ; si `panneau` dépasse 8 minutes et qu'`observe` domine, `observe_public` en paramètre facultatif, sans changer d'empreinte (8 duodecies), et si `step` domine, l'agent s'arrête ; bornes recalculées dans une pull request protégée fusionnée avant le monde, et `panneau` découpé si besoin (8 quindecies) ; puis réglages, carte à 65 systèmes et situation `monde` (8 quaterdecies). Lot A : S11 à S13 et `ore_a` → `ore_1` (8 sexdecies), puis ressources, tirages par station, marché groupé par sorte (8 septdecies). Lot C : S14 à S16 et S8 précisé (8 octodecies), puis montage, minage par module, dotations, rôles, changeur, service Équipement, barre de soute (8 novodecies). À chaque lot : stabilité sur trois graines, durée des contrôles, essai du propriétaire ; critère de sortie à la fin du lot C.

## Suivi des 22 constats de la première passe

16 résolus, 5 en partie (3, 8, 11, 19, et 14 par N4), 1 non résolu (repris en N1).

## Nouveaux constats, et ce qui en a été fait (commit suivant)

| Constat | Correction |
| :-- | :-- |
| 🟡 N1 : les bornes protégées ne sont recalculées qu'au lot B ; quel prix entre dans la borne avec les modules ? | Points 8 septdecies bis et 8 novodecies bis, pull requests protégées des bornes avant chaque lot ; chaque `ItemGranted` ajoute à la borne la valeur de rachat la plus haute de l'objet donné ; la borne de minage garde le plus haut prix des ressources |
| 🟡 N2 : les situations d'essai n'ont qu'un nom | Tableau des trois situations au format du point 9 bis (pilote, `reached`, `try_text`) |
| 🟢 N3 : sens de « puis viennent » | en descendant dans les identifiants restants |
| 🟢 N4 : seuil du changeur | constante de politique `SWITCH_THRESHOLD_BP` (2 000) ; meilleur prix pris dans les carnets de l'observation |
| 🟢 N5 : PNJ au-delà de `npc_count` ; validation | `decide_for(npc_ids, tunables, npc_count)` appelle la même fonction ; validation de la somme des rôles contre `npc_min` |
| 🟢 N6 : limite de `rejeu` | pas de limite propre (6 heures, celle de GitHub) ; durée donnée à chaque lot |
| 🟢 N7 : durée qui décide du découpage de `panneau` | après l'allègement éventuel du point 8 duodecies |
| 🟢 N8 : la ligne « Statut » ne parle pas de l'amendement 2 | non corrigé : un changement de statut revient au propriétaire |
| Restes 8, 11, 19 | « stock plein » à la l. 730 ; tableau des valeurs du prototype au point 8 septdecies ; colonne des points touchés complétée |
