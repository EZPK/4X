# Étape 6 : test de compréhension de l'amendement 2 de J1

- **Cible :** `docs/designs/niveau-2-j1-commerce.md` ; FeatureRange 1 à 944, DetailedRange 945 à 1815 ; passages de l'amendement 2 seulement ; `docs/adr/0019-taille-du-monde-ressources-et-modules.md`.
- **Relecteur :** `egm-comprehension`, sans contexte, sans standard.
- **Date :** 2026-12-22, après le commit f21dc80.

## Ce que propose l'amendement 2

L'amendement 2 étend le marché à files d'ordres de l'amendement 1 sur trois points. Le monde grandit : 55 à 65 systèmes, 4 à 6 stations, 22 à 26 PNJ dont 4 transporteurs. Les ressources passent de 2 à 14 (10 minerais, 3 gaz, un plasma rare), chacune avec sa sorte et ses gisements, et chaque station n'échange qu'une partie des objets, à un prix de base multiplié par un coefficient propre. Enfin, des modules d'extraction arrivent : ce sont des objets à part entière, montés dans 2 emplacements par `FitModule` et `UnfitModule` à quai, et ils décident de ce qu'un vaisseau mine et à quel rythme. Les PNJ sont équipés selon un rôle déduit de leur rang d'identifiant, et un PNJ « changeur » joue le montage. L'amendement est livré en trois lots, dans l'ordre B (monde), A (ressources), C (modules). Chaque lot a ses scénarios, sa version des règles et un essai `make essai` du propriétaire avant le lot suivant. L'ADR 0019 ne fige que le structurant : les fourchettes du monde, l'existence des sortes et des modules, et un invariant 3 qui compte les dotations et les modules montés.

## Ce que dit le plan de mise en œuvre de cet amendement

D'abord deux pull requests de documents : l'amendement avec l'ADR 0019 et la revue (8 decies), puis l'approbation (8 undecies). Le lot B commence par une mesure (8 duodecies) : l'indicateur avancé chronomètre `step` et `observe`. Si `observe` domine, une partie publique (`observe_public`) est construite une fois par tick et passée à `observe` en paramètre facultatif, sans changer aucune empreinte. Le lot B retire ensuite `compat_j1.py` (8 duodecies bis), ajoute le scénario S10 (8 terdecies), agrandit le monde par les réglages et la disposition de la carte (8 quaterdecies), puis recalcule les bornes et découpe `panneau` si besoin (8 quindecies, protégée). Le lot A ajoute les scénarios S11 à S13 et renomme `ore_a` en `ore_1` (8 sexdecies). Il met en place les sortes, les tirages par station, la consommation et la reconstitution par ressource, et le marché groupé par sorte (8 septdecies). Le lot C ajoute les scénarios S14 à S16 et précise S8 (8 octodecies). Il apporte ensuite les ordres de montage, le minage par module, le module de départ et les dotations, `schema/roles.py`, le changeur, le service Équipement et la barre de soute plus visible (8 novodecies). Le point 9 précisé exige, à chaque lot, la mesure de stabilité sur trois graines, la durée des contrôles et l'essai du propriétaire. Le critère de sortie se juge à la fin du lot C.

## Constats

### 🟡 Majeurs

1. **L. 587, 939, 306-308 : pourquoi le changeur démonte-t-il un module ?** Deux emplacements permettent « de miner deux sortes sans repasser à quai » (alternative AK). Le changeur et le CUJ E démontent pourtant le minerai pour monter le gaz, alors qu'un emplacement est libre. *Piste :* dire pourquoi l'échange est nécessaire, ou changer le comportement.
2. **L. 302, 1650 : « toutes les stations l'échangent » ne découle pas de `stations_trading = stations_min`.** Avec 4 à 6 stations, un objet à 4 n'est échangé que par 4 sur 6 ; la validation (l. 1658) interdit plus. *Piste :* dire si le monde de S9 a exactement `stations_min` stations, ou corriger.
3. **L. 391, 499, 1189 : comment le marché d'une station traite-t-il les modules ?** L'échelle d'achat (5 offres de 1 000) ? La courbe de prix (`full_stock` 16 000) pour un stock de 3 à 6 ? Le rachat d'un module de plasma crée-t-il 90 000 d'argent ? La phrase de la l. 247 ? Les modules comptent-ils dans `traded_per_station` ? *Piste :* un paragraphe sur l'échelle et le rachat des modules, et la borne d'émission.
4. **L. 586, 1165, 1701 : qui donne sa politique au changeur ?** `policies/roles.py`, ou `npc_host.py`, que l'amendement 1 dit inchangé ? *Piste :* un seul responsable.
5. **L. 586, 1695 : comment `core` connaît-il le rôle d'un PNJ à sa création ?** Le rôle dépend du nombre total de PNJ. *Piste :* dire d'où vient ce nombre au moment de la dotation.
6. **L. 509, 526, 1692, ADR 0019 : l'« émission d'objet » n'est pas définie.** `STARTING_GRANT` est un motif d'argent ; 8 novodecies laisse ouvert un motif distinct ; aucun événement de dotation d'objet n'est nommé. *Piste :* nommer l'écriture qui trace une dotation, trancher le motif.
7. **L. 505-506, 1187 : contrôles de `FitModule` et `UnfitModule` ni ordonnés ni placés dans le tick.** Codes manquants (« objet inconnu », « pas à quai ») ; `NO_ACTION_LEFT` absent ; contrôle du hangar refait ou non. *Piste :* une ligne par ordre dans la table des contrôles, au format de l'amendement 1.
8. **L. 266, 685, 1810 : « file pleine » n'a pas de sens.** L'objectif 9 mesure le stock plein. *Piste :* « stock plein ».
9. **L. 263, 550-551, 1602-1605, objectif 29 : seuil et limite non chiffrés.** « Si `observe` domine » : à partir de quelle part ? « La limite d'une tâche de CI » : laquelle ? Le point 5 dit que le lot B vise l'autre coût, 8 duodecies que l'agent s'arrête. *Piste :* chiffrer, aligner.
10. **L. 1636-1639 : ordre des bornes protégées et du lot B.** 8 quaterdecies sort la partie de référence des bornes ; 8 quindecies les recalcule dans une PR protégée sans ordre fixé. *Piste :* ordre de fusion, et code de la mesure.

### 🟢 Mineurs

11. **L. 390 :** « le plan détaillé donne le tableau complet » : aucun tableau des 14 ressources.
12. **L. 391, 1693 :** `mining_rate` non défini ; rythme du gaz et du plasma au lot A, sans module ?
13. **L. 586 :** base de `gas_miner_bp` ambiguë (quels mineurs ?).
14. **L. 586, 553 :** les comptes de rôles, « publics », ne sont pas dans la liste du point 5.
15. **L. 550, 1606 :** deux signatures d'`observe` ; `books` et `public` ensemble ?
16. **L. 587 :** « son système de départ n'a presque jamais de station » non expliqué ; « la station la plus proche qui échange ce qu'il mine » : sorte actuelle ou visée ?
17. **L. 390 :** `regen_ticks` : plein à chaque période, ou une unité par période ?
18. **L. 509, 1694 :** `module_ids` pour deux choses.
19. **L. 965-969 :** colonne « Points du plan touchés » incomplète.
20. **L. 1586-1588 :** « le texte de ce brouillon », et une ébauche hors du dépôt.
21. **L. 1625 :** `extra_links_max` (18) non défini.
22. **L. 498, 202 :** une station et un gisement peuvent-ils partager un système ?
