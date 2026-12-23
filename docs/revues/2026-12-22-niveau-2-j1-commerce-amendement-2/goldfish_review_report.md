# Rapport de résolution de l'étape 7 (revue critique)

Statut : résolu. 43 corrections appliquées le 2026-12-23 (accord du propriétaire : « accepte »). Décisions du propriétaire du 2026-12-23, appliquées : P1, stock de départ d'un module de 3 à 5 ; P2, gisement de plasma au lot C (alternative AO écartée) ; P3, le changeur achète ses modules de gaz ; P4, « métier » ; P5, ligne Statut et feuille de route à « en revue ».

**Cible :** `docs/designs/niveau-2-j1-commerce.md` (lignes 1 à 951, passages de l'amendement 2) et `docs/adr/0019-taille-du-monde-ressources-et-modules.md`.

**Constats :** ceux de `critic_report.md` (C1 à C22, puis les majeurs de rédaction et les détails), chacun classé dans une catégorie.

**Catégories :**

| Catégorie | Sens |
| :-- | :-- |
| CORRIGER | le constat est juste ; la correction est donnée |
| CONTESTER | le constat est faux, avec une preuve lisible |
| DÉCISION | plusieurs réponses défendables : c'est au propriétaire de choisir |
| ÉCARTER | détail noté, sans correction |

**Bilan :** 5 décisions, 43 corrections, 1 contestation partielle et 4 constats écartés.

## Décisions demandées au propriétaire

### P1 (C1, 🔴) : la règle « stock plein au plus 25 % du temps », pour un objet que personne ne consomme

**Le problème.** Un module n'est pas consommé, et aucun PNJ n'en achète. Son stock ne bouge donc pas de la partie. S'il part de 6 (`full_stock`), il reste plein tout le temps.

Le test `tests/economie/test_prix.py` doit de toute façon changer : il fait partir le stock de 0, et ne connaît que le `full_stock` global. Cette partie de la correction est mécanique. Le test partira du stock de départ tiré, et utilisera le `full_stock` de chaque objet (lot A et lot C).

**Option a.** La règle ne vaut que pour les objets consommés (`consumed` vrai).
- Les modules et le plasma en sortent.
- Le prix d'un module reste celui d'un stock presque plein. C'est voulu, car le stock est fini.
- Limite : si le plasma s'accumule dans une station, aucun contrôle ne le voit.

**Option b.** Le stock de départ d'un module est tiré entre 3 et 5, toujours sous `full_stock` (6).
- La règle reste la même pour tous les objets.
- Limite : un acteur qui revend un module peut remplir un stock. Ça n'arrive pas dans la partie de référence, mais la règle tient alors seulement parce qu'aucun PNJ ne joue ce marché.

### P2 (C5) : le plasma au lot A, quand aucun module n'existe encore

**Le problème.** Au lot A, toute sorte se mine à une unité par tick. Le plasma vaut 400, un minerai 10 à 15. Le mineur v4 choisit le gisement qui rapporte le plus par tick : tous les mineurs iraient au gisement unique de plasma. Ils le videraient (1 500 unités), puis attendraient 50 000 ticks.

**Option a.** Dès le lot A, chaque sorte de ressource a une période de minage, sans module : minerai 1, gaz 2, plasma 20. Au lot C, le module apporte la période de sa sorte.
- L'économie du lot A ressemble déjà à celle du lot C.
- Un réglage de plus au lot A.

**Option b.** Le plasma est dans la liste et dans les marchés dès le lot A, mais son gisement n'apparaît qu'au lot C.
- Plus simple.
- Le plasma n'est pas essayé avant le lot C, et ses carnets restent vides au lot A.

### P3 (C6, D2) : qui joue le marché des modules ?

**Le problème.** Aucun PNJ n'achète ni ne vend de module (alternative AD écartée). L'ADR 0014 veut que chaque mécanique ait son PNJ. L'alternative AE a été écartée justement parce qu'elle faisait une exception à l'ADR 0014. La mesure « quand le stock s'épuise » ne peut rien observer.

**Option a.** Assumer l'exception.
- Seul le joueur achète et vend des modules.
- L'exception est écrite au point 9 et au tableau des risques.
- Un scénario éprouve l'achat et la revente d'un module.
- La mesure du risque devient : « aucun PNJ n'achète de module ; un scénario éprouve l'achat et la revente ».

**Option b.** Le changeur achète ses deux modules de gaz au lieu de les recevoir.
- À sa première bascule vers le gaz, il les achète, avec sa dotation d'argent (60 000).
- Il les garde ensuite en soute ou au hangar.
- Le marché des modules est joué dans la partie de référence, et son stock y baisse d'au moins 2.
- Il reste une seule dotation d'objets pour le changeur : son second module de minerai.
- Limite : si la station la plus proche ne vend pas de module de gaz, le changeur doit aller plus loin. La règle « station la plus proche » devient « la plus proche qui vend `module_mine_gas` ».

### P4 (S-03) : comment nommer le « rôle » d'un PNJ ?

**Le problème.** Le glossaire réserve « rôle » : son entrée renvoie à « métier » et à « rang dans une corporation ». L'amendement emploie « rôle » pour le comportement d'un PNJ (transporteur, changeur, mineur de minerai, de gaz ou de plasma). Il emploie aussi « rang » pour sa position dans l'ordre de création. La règle du projet : si un identifiant n'est pas fixé, je demande.

**Option a.** « métier », un terme du glossaire, à fixer au niveau 2 de M4 : « rôle économique : mineur, transporteur, marchand ».
- Le sens est proche.
- Limite : « mineur de gaz » et « changeur » affinent le métier de mineur. M4 fixera ce terme pour les joueurs IA.

**Option b.** Un terme nouveau, « rôle d'un PNJ », avec sa propre entrée au glossaire.
- L'entrée « rôle » renverrait alors aussi à cette entrée.

Dans les deux cas, « rang » devient « position » (la position d'un PNJ dans l'ordre de création).

### P5 (C10, S2) : la ligne « Statut » et la feuille de route

La ligne « Statut » ne parle pas de l'amendement 2. J1 est « approuvé » dans `docs/feuille-de-route.md`, alors que le circuit prévoit « en revue » pendant la revue. Ce sont des changements de statut : je ne les fais qu'à ta demande.

**Proposition :** ajouter « ; amendement 2 en revue » à la ligne Statut, et passer J1 à « en revue » dans la feuille de route.

## Corrections proposées (CORRIGER)

### Conception

| N° | Constat | Correction |
| :-- | :-- | :-- |
| 1 | **C2** (D3) : le changeur peut vendre ses modules de rechange | Point 6 : « Il ne met en vente que des ressources ; ses modules, montés ou en soute, ne sont jamais vendus. » Un test de politique le vérifie. |
| 2 | **C3** (D4) : la borne compte le module donné dans la fenêtre de son don, et non dans celle de sa revente | Point 2 : la borne d'émission d'une fenêtre ajoute la valeur de rachat la plus haute de **toutes** les dotations d'objets faites depuis le début de la partie. La revente d'un module donné peut tomber dans n'importe quelle fenêtre. La borne reste juste sans aucune hypothèse sur les politiques. |
| 3 | **C4** (D5) : la formule de la borne de minage au lot C n'est pas écrite | Point 2 : la borne prend, pour chaque sorte, son rythme le plus haut (au lot C, `module_slots` unités par période de son module), puis le plus haut prix des ressources de cette sorte. Elle garde le maximum sur les sortes. Avec les valeurs du prototype : minerai 2 × 15 = 30, gaz 1 × 32 = 32, plasma 0,1 × 400 = 40 par tick, au lieu de 400 si l'on prenait le prix du plasma au rythme d'une unité par tick. La formule au lot A dépend de P2. |
| 4 | **C7** (D7) : l'arbre de décision du temps de rejeu a des trous | Question 3 et point 5 : le chiffre qui décide est la durée de la tâche `panneau` **sur la CI**, celle de la pull request du lot B. La mesure locale ne sert qu'à répartir le temps entre `step`, `observe` et les politiques (`decide`). Dans trois cas, l'agent de code s'arrête et te le signale, avec la mesure : si `step` ou les politiques coûtent le plus, ou si, après la partie publique partagée, `panneau` dépasse encore 8 minutes. Le découpage de `panneau` reste au tableau des risques, comme ta décision possible. |
| 5 | **C8** (D8, S-04) : la sorte est une liste fermée | Objectif 4 et point 1 : « (amendement 2, précisé) un objet s'ajoute sans code s'il est d'une sorte existante ; une sorte nouvelle (un carburant, par exemple) demande du code ». Ligne 75 : la sorte d'un objet est `ore`, `gas`, `plasma` ou `module`. |
| 6 | D10 : l'ordre des tirages pour un objet à `stations_trading` positif | Point 3 : ces objets sont exclus des deux premiers tirages, et ne comptent pas dans `traded_per_station`. |
| 7 | D11, S-10 : « remplace son module de minerai » | Point 6 : « le vaisseau d'un mineur de gaz ou de plasma reçoit le module de son rôle à la place du module de minerai : un seul `ItemGranted` ». |
| 8 | D12 : « presque jamais » ; le critère du changeur ignore la distance | « Ses modules sont en soute : aucune station n'est nécessaire au départ. » Ajouter : « Le critère ne tient pas compte de la distance aux gisements : une simplification de la politique, que la mesure de chaque lot surveille. » |
| 9 | D13 : l'objectif 28 n'a pas de preuve que les mineurs respectent leur module | Vérification de l'objectif 28 : « aucun refus `NO_MODULE_FOR_RESOURCE` pour un PNJ dans la partie sans écran, et au moins un échange de gaz par un transporteur ». |
| 10 | D15 : l'observation ne montre pas les réglages propres à chaque objet | Point 5, lot C : `full_stock` et `ladder_block` de chaque objet, publics ; `mining_rate` quitte la vue publique. |

### ADR 0019

| N° | Constat | Correction |
| :-- | :-- | :-- |
| 11 | **C18** (A1) : ce que devient « 4 à 6 gisements » au CUJ 1 | Conséquences : « le CUJ 1 dit "des gisements, un au plus par système, en nombre fixé par les réglages" à la place de "4 à 6 gisements" ». |
| 12 | **C19** (A2) : les conditions de révision de l'ADR 0004 sont mal citées | Contexte : « Le propriétaire revient sur l'option (c) de l'ADR 0004 avec une taille plus grande (README des ADR : une décision revient sur une option). Des conditions de révision de l'ADR 0004, aucune n'est atteinte telle qu'écrite. La limite de 80 × 24 ne s'applique plus, puisque le client exige 120 × 36. » |
| 13 | **C20** (A3) : le sort de l'ADR 0004 n'est pas écrit | Conséquences : « à son acceptation, l'ADR 0004 passe à "remplacée par n° 0019" ». L'ADR 0019 reprend toutes ses fourchettes, et garde son autre décision : une station et un gisement peuvent partager un système. Le changement de statut de l'ADR 0004 se fera dans la pull request d'acceptation, à ta demande. |
| 14 | **C21** (S-12, D14, S16) : la ligne 703 et la condition de révision | Ligne 703 : lien vers l'ADR, et « (proposée ; à accepter avant le lot B) ». Condition de révision, dans l'ADR et à la ligne 703 : « la tâche `panneau` dépasse sa limite de 10 minutes sur la partie de référence ». |
| 15 | **C22** (S-13) : l'option (b) chiffre ce que la décision renvoie aux réglages | Option (b) : « …des ressources de plusieurs sortes et des modules d'extraction (14 ressources et 3 modules au prototype) ». Décision : « Elle ne fixe que ce qui modifie le niveau 1 : les fourchettes du CUJ 1, l'existence des sortes et des modules, et l'invariant 3. » « Le structurant » disparaît, à la ligne 703 aussi. |
| 16 | A4 : les comptes sont aussi au point 6 | « points 1 et 6 », dans l'ADR et à la ligne 703. |
| 17 | A5 : liens et intitulé | Lien vers le document de niveau 2 ; « Sections du niveau 1 modifiées : ». |

### Structure

| N° | Constat | Correction |
| :-- | :-- | :-- |
| 18 | **C9** (S1, S18) : second titre CUJ C | Le titre est retiré. Après la ligne 292, un paragraphe « **(amendement 2, précisé)** » : la liste contient les 14 ressources et les 3 modules, puis le texte actuel corrigé (n° 33). |
| 19 | **C11** (S3) : des passages approuvés deviennent faux sans marque | Non-Goals : un paragraphe « **(amendement 2, précisé)** ». Il dit que le stock de départ et les dotations d'objets créent aussi des objets, et que les 14 ressources, le monde plus grand et les modules entrent dans J1 par cet amendement. Le loyer et le « retrait seulement » restent dehors. Point 5 bis : une sous-section « précisé », qui dit que le loyer reste hors de J1. Point 7, lot A : les couleurs `ore_a` et `ore_b` deviennent `minerai` et `gaz`, avec la sorte. Overview, ligne 49 : marque « précisé » (ADR 0019). |
| 20 | **C12** (S4, S-27) : les objectifs ne citent pas leurs scénarios | La ligne 16 dit quel lot porte quels scénarios. Les objectifs 25 et 28 citent leurs numéros (S8 précisé pour la partie sans écran). Les numéros exacts sont lus au plan détaillé. |
| 21 | **C13** (S5, S-11) : les alternatives AA à AL sont en prose | Gabarit « Avantage / Inconvénient / Raison du rejet », avec une forme unique : « décision du propriétaire du AAAA-MM-JJ : … ». Un paragraphe d'introduction « (amendement 2) ». |
| 22 | **C14** (S6, S-24) : la référence « Points faibles déjà vus » ne mène nulle part | Je renvoie au passage réel s'il existe, sinon je retire la parenthèse. « ce document » remplace « le niveau 2 de J1 ». « Le monde plus grand, les 14 ressources et les modules ont été décidés… » remplace « Ces trois points… ». |
| 23 | **C15** (S7) : le point 8 ne liste pas les versions | Une puce par lot : les versions qui montent (protocole, événements, instantané, journal), les nouveaux événements (`ModuleFitted`, `ModuleUnfitted`, `ItemGranted`), les versions de `scripted_miner`, de `hauler` et du changeur, d'après le plan détaillé. |
| 24 | **C16** (S8, S-02, S-15) : du vocabulaire nouveau n'est pas défini | Au vocabulaire de la ligne 74, donc au glossaire : *dotation d'objets* (les objets donnés à la création, par `ItemGranted`, distincte de la dotation d'argent `STARTING_GRANT`) ; *changeur* (le PNJ qui change de modules selon les prix, `switcher_count`), employé seul ensuite ; *emplacement*, avec `module_slots`. Le terme de rôle suit P4. |
| 25 | **C17** (S9, D9, S-27) : `stations_min` n'est pas défini | Point 1 : `stations_min` est le bas de la fourchette des stations (4, ADR 0019). CUJ C : « Seuls les minerais et les gaz sont donnés d'office à une station. Un objet d'une autre sorte a donc un `stations_trading` positif, au plus `stations_min`, pour qu'au moins ce nombre de stations l'échange, quelle que soit la graine. » |
| 26 | S10, S-19 : le schéma | « Le schéma devient : » ; la flèche est raccordée ; noms sans arguments (`observe_public`, `observe`). |
| 27 | S11, S12 : objectifs 29 et 30 | Objectif 30 : « (lots A à C) ». Vérification de l'objectif 29 : « sur la pull request de chaque lot ». |
| 28 | S13 : le point 2 bis n'a pas de renvoi | Une sous-section « Amendement 2, précisé » sous 2 bis, qui renvoie au point 2 pour `full_stock` et `ladder_block` propres à chaque objet. |
| 29 | S14 : la formule de conservation | La formule de l'ADR 0019 est recopiée en tête de la sous-section du point 4. |
| 30 | S15 : deux puces trop longues au point 6 | Découpage en sous-puces : rôles ; dotation ; comportement du mineur ; puis la dotation et le comportement du changeur. |
| 31 | S17 : la convention de la ligne 13 | « AA à AL pour l'amendement 2 » ; « 3 quinquies à 3 octies ». |
| 32 | S20 : deux décisions sans alternative écartée | AM : un module monté occupe la soute (écartée le 2026-12-22). AN : chaque station échange tout (écartée avec le prototype : le transporteur n'aurait pas d'écart à exploiter entre stations). |

### Rédaction

| N° | Constat | Correction |
| :-- | :-- | :-- |
| 33 | S-25 : le sujet change dans le CUJ E | La réécriture du relecteur : « le joueur peut encore… ; sans module de gaz, `Mine` est refusé (`NO_MODULE_FOR_RESOURCE`), et l'écran en donne la raison ». |
| 34 | S-01 : « propriétaire du vaisseau » | « l'acteur qui détient le vaisseau ». |
| 35 | S-05, S-21 : « place » des ordres ou son échelle | « présente une échelle », aux lignes 78, 302 et 423. |
| 36 | S-06 : l'alternative L semble retenue | « L'amendement 1 s'est livré d'un bloc, avec une seule partie d'essai à la fin (alternative L, rejetée le 2026-12-10 ; périmètre réduit le même jour). » |
| 37 | S-07 : l'invariant est attribué à l'ADR 0015 | « l'invariant 3, dans sa version de l'ADR 0019 », aux lignes 211 et 526. |
| 38 | S-08 : le paragraphe de la ligne 424 | Découpé en puces, avec deux phrases exactes : « revendre un module donné crée de l'argent, une fois » ; et « borne d'émission » partout. Il reprend aussi les n° 2 et 3. |
| 39 | S-09 : `module_slots` ne remplace pas `mining_rate` | La réécriture du relecteur : la période de chaque module remplace `mining_rate`, et `module_slots` fixe le nombre d'emplacements. |
| 40 | S-14, S-16, S-17 : des termes à trois noms | « stock de départ » partout ; « registre » au lieu de « journal de l'argent » ; « dotations » au lieu d'« émission » pour des objets (AJ). La phrase de `CreateCharacter` est réécrite comme le propose le relecteur. |
| 41 | S-18, S-20, S-22 : des formes changeantes | « si `observe` prend plus de temps que `step` » ; « tâche » partout ; « comme à l'amendement 1 » au lieu d'« aujourd'hui » ; « communs à tous les objets ». La phrase de `game.py` est réécrite. |
| 42 | S-26 : un raisonnement répété trois fois | Il est gardé au point 8. Ailleurs : « à remesurer à chaque lot (Technical Plan, point 8) ». |
| 43 | S-27, retouches ponctuelles | Chiffres en chiffres ; « détermine » au lieu de « décide » ; « de quoi vivre » réécrit ; « retrait seulement » renvoyé à l'alternative S ; « au prix de cette offre » ; « vidé quand il atteint » ; ADR 0019, lignes 16 et 29. « carnet d'ordres » devient « carnet » (S-23). |

## Contestation partielle

- **D1, sur le mécanisme.** Le test actuel ne fait pas échouer un module qui n'est jamais échangé. `ticks_pleins`, dans /home/ezpk/Projects/4X/tests/economie/test_prix.py, ne compte que les couples (station, objet) qui ont eu au moins un échange, et fait partir le stock de 0. Le fond du constat reste juste : voir P1. Sa gravité ne change pas.

## Écartés

- **S19 :** un tableau « mécanique → constat » dans The Problem. Les trois constats de l'amendement 2 sont déjà reliés aux lots par l'Overview.
- **S-23 :** des mesures pour « à quelques sauts » et « prix proches ». Ces phrases rapportent le jugement de l'essai. Seul « carnet d'ordres » est corrigé (n° 43).
- **Hors périmètre :** l'ordre des points « bis » du plan détaillé. Il sera traité à l'étape 9, qui relit le plan.
- **S-03, pour la partie « rang » :** elle est traitée dans P4.
