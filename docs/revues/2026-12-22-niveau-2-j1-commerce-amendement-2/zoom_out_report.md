# Étape 5 : relecture de recul (zoom out) de l'amendement 2 de J1

- **Cible :** `docs/designs/niveau-2-j1-commerce.md` (lignes 1 à 1810), passages de l'amendement 2 seulement ; `docs/adr/0019-taille-du-monde-ressources-et-modules.md`.
- **Relecteur :** `egm-zoom-out`, sans contexte, avec `zoom-out-standard.md`.
- **Date :** 2026-12-22.

**Verdict :** aucun bloquant ; 6 majeurs, 5 mineurs. L'objectif et sa raison sont clairs, et le découpage en lots répond au besoin : un essai raté doit désigner une seule cause.

## 🟡 Majeur 1 : la jauge de soute existe déjà dans le client (l. 131, 212 objectif 27, 634, 1699)

- **Problème :** l'amendement présente la jauge comme une nouveauté du lot C, dans le cadre du vaisseau et le service Hangar et soute. Les deux existent déjà : `src/fourx/clients/frames.py`, `texte_vaisseau` (ligne « cargaison », `ajouter_barre(texte, charge, navire.capacity)` et `charge/capacité`) ; `src/fourx/clients/hangar_view.py` (`used_volume` et `ajouter_barre`). Le texte d'origine le dit (l. 84) : « La soute n'est qu'une barre de remplissage ».
- **Pourquoi :** le retour « on ne voit pas le volume de la soute » ne vient pas d'un composant absent, mais du prototype ou d'un défaut de lisibilité. Le point 8 novodecies modifie `frames.py` et `hangar_view.py` sans dire ce qui change.
- **Direction :** établir pourquoi la barre actuelle n'a pas été vue ; réduire le lot C à ce qui manque (le volume des modules s'ils comptent dans la soute, ou une barre plus visible) ; sinon, la renvoyer au circuit allégé.

## 🟡 Majeur 2 : un module monté occupe-t-il la soute ? (l. 131, 390, 501-507, 524, CUJ E l. 303-307)

- **Problème :** la l. 131 dit que « les modules ont un volume, et la jauge les montre avec le reste de la soute ». Le Technical Plan ne dit jamais si un module **monté** compte dans le volume de la soute ; le point 4 compte « monté sur les vaisseaux » à part de « en soute ».
- **Pourquoi :** c'est une règle du noyau. Elle change `room_for` et `used_volume` (ADR 0013), la capacité de minage (deux modules feraient 100 sur 2 000), le refus d'un `Transfer`, l'économie des PNJ.
- **Direction :** trancher au point 3 ; aligner l'objectif 27 et le CUJ E.

## 🟡 Majeur 3 : l'observation en deux parties est décidée sans mesure (l. 263, 341, 546-550, 1599-1604, objectif 29, alternatives AF et AG)

- **Problème :** aucune mesure ne montre qu'`observe` est le goulot sur 65 systèmes et 26 PNJ. `tests/mesure/test_indicateur_avance.py` mesure séparément `step` et `observe` (réglé sur 12 systèmes et 30 PNJ). Et `observe(state, actor_id, tunables, books=None)` reçoit déjà les carnets calculés une fois par `game.py` (l. 211).
- **Pourquoi :** une optimisation sans goulot prouvé ; si le coût est dans `step`, les politiques ou `panneau`, la refonte ne règle rien.
- **Direction :** une mesure préalable avec l'indicateur avancé, à 65 systèmes et 26 PNJ, sur le code actuel ; ne garder la séparation que si `observe` domine.

## 🟡 Majeur 4 : la nouvelle signature d'`observe` casse des appels, dont un test protégé (l. 548-550, 1602-1604)

- **Problème :** une douzaine de tests appellent `observe(etat, acteur, reglages)` à trois arguments, dont `tests/scenarios/steps/steps_marche.py:367`, qui ne change que par une pull request de scénarios, venue après. Aussi : `aide_carte.py`, `test_force_layout.py`, `test_scripted_miner.py`, `test_proprietes.py`, `test_indicateur_avance.py`, `test_observe.py:349` (`books=`). La l. 549 cite « le serveur, l'hôte des PNJ et les outils » ; seul `src/fourx/server/game.py` appelle `observe` dans `src/`.
- **Pourquoi :** la pull request « sans scénario » ne passerait pas.
- **Direction :** un paramètre facultatif `public: … | None = None`, calculé quand il manque, à la place de `books` ou en plus ; corriger la l. 549.

## 🟡 Majeur 5 : l'ADR 0019 fige des valeurs de réglage, et le lot C avant les essais (ADR l. 18-26 ; document l. 71, 694, 964)

- **Problème :** l'ADR grave des valeurs (8 des 13 par station, 3/2/1 gisements, 4/2/1 stations par module, 2 emplacements, un sur cinq, 4 transporteurs, un changeur, 18 liens) sans dire si les changer demande de la réviser ; elle est acceptée avant le lot B.
- **Pourquoi :** contraire à l'objectif 30 : un retour d'essai du lot A forcerait à réviser une ADR acceptée, ou à laisser ADR et code diverger.
- **Direction :** réduire l'ADR au structurant (fourchettes du CUJ 1, sortes et modules d'extraction, invariant 3) ; renvoyer les comptes au point 1 et aux réglages, en écrivant que les changer ne révise pas l'ADR ; ou accepter l'ADR en deux temps.

## 🟡 Majeur 6 : l'ordre des lots se contredit (l. 70, puis 261, 960, 964-966)

- **Problème :** la l. 70 décrit le lot A « sur le monde actuel », l'option écartée (alternative AB) ; les lettres A, B, C ne suivent pas l'ordre de livraison.
- **Direction :** corriger la l. 70 ; présenter B, A, C dans l'ordre, ou renommer les lots 1, 2, 3.

## 🟢 Mineur 1 : le rôle des PNJ se décide à deux endroits (l. 584-585, 1186, 1691, 1694-1696)

`policies/roles.py` attribue les rôles par identifiant (les `hauler_count` plus grands sont transporteurs) ; l'amendement ajoute un tirage dans `core` et un changeur, sans dire comment `core` sait qui est changeur. Direction : une seule règle déterministe par rang d'identifiant, connue de `core` et de `roles.py` ; envisager le changeur comme une variante de `scripted_miner`.

## 🟢 Mineur 2 : du travail jeté entre les lots B et A (l. 377, 1621, 1653)

Six prix par minerai et un réglage de `consumption_bp` au lot B, supprimés ou refaits au lot A. L'écrire dans les risques, ou prendre au lot B la règle la plus simple.

## 🟢 Mineur 3 : renvoi erroné dans l'ADR 0019 (l. 15)

« alternative M de J1 » est « un bloc, avec une partie d'essai au milieu ». Renvoyer au constat « Le monde est trop petit pour que la distance compte ».

## 🟢 Mineur 4 : « un le plasma » est ambigu (l. 584 ; ADR l. 24 ; `npc_role_plasma`)

« un sur cinq » ou « un seul » ? L'écrire.

## 🟢 Mineur 5 : l'ADR 0019 sans lien dans l'en-tête (l. 10, 694)

Ajouter le lien.

## Ce qui tient

Le découpage en trois lots essayés ; le rejet des caches globaux (AF) et des modules choisis à la création (AJ) ; les modules comme objets du marché ; le loyer et les autres modules hors périmètre ; le découpage de `panneau` conditionné à une mesure.
