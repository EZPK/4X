# Revue EGM ciblée : approbation de l'amendement 2 de J1 (point 8 undecies)

- **Date :** 2026-12-23
- **Relecteur :** un relecteur sans contexte, rôle « structure » (`egm-structural`).
- **Cible :** le commit fa6889f de la branche `approbation-amendement-2-j1`, relu sur l'état des fichiers : le point 8 undecies du [niveau 2 de J1](../../designs/niveau-2-j1-commerce.md), l'[ADR 0019](../../adr/0019-taille-du-monde-ressources-et-modules.md), l'ADR 0004, l'index des ADR, la feuille de route, le niveau 1 et le glossaire.

## Verdict

À corriger avant fusion. Aucun bloquant, 2 majeurs et 6 mineurs. Chaque élément du point 8 undecies est fait, et chaque identifiant ajouté au glossaire vient du document de niveau 2, sans invention. Tous les liens relatifs sont valides. L'entrée « conservation des biens », absente du glossaire alors que le plan demandait de la « corriger », a bien été ajoutée : le terme sert déjà dans J1, dans l'ADR 0011 et dans l'entrée « dotation d'objets ».

## Majeurs

1. **Le CUJ 1 ne donne pas la fourchette des PNJ** (`architecture-niveau-1.md`, Given du CUJ 1). La décision de l'ADR 0019 range « 22 à 26 PNJ » dans les fourchettes du CUJ 1, et J1 (point 9, ADR 0019) parle des « fourchettes du CUJ 1 (systèmes, stations, PNJ) ». Correction proposée : ajouter « 22 à 26 PNJ, dont des transporteurs et des mineurs équipés selon leur métier ».
2. **Deux mentions périmées restent dans des documents qui font foi.**
   - a) `niveau-2-j1-commerce.md`, point 9 : l'ADR 0004 « passera à « remplacée par n° 0019 » à son acceptation ».
   - b) `glossaire.md`, entrée « fourchette de métrique » : « fourchettes de génération du monde (ADR 0004) ».

## Mineurs

1. Le CUJ 1 parle d'un « petit monde » et reste rattaché à M1, alors que son Given décrit le monde de J1.
2. Le champ « Sections du niveau 1 modifiées » de l'ADR 0019 est au pluriel, contrairement au modèle du README des ADR.
3. L'entrée « conservation des biens » donne `InvariantChecker` comme identifiant, alors que ce vérificateur couvre les trois invariants et a sa propre entrée.
4. L'entrée « métier » enchaîne sans séparation le sens des joueurs IA (« entraîné séparément ») et celui des PNJ.
5. L'entrée « réglages publics » cite toujours `mining_rate`, que le lot C retire au profit de `module_slots`. Ce manque vient du plan, pas du commit.
6. Le tableau des amendements annonce une seconde passe pour chaque étape, alors que la critique et sa résolution n'en ont pas eu.

Hors périmètre, sans action : l'ADR 0005, l'ADR 0018 et les niveaux 2 de M1 et M2 citent encore les fourchettes de l'ADR 0004. Ce sont des ADR acceptées ou des documents de jalons livrés, donc de l'historique. Le recalcul des fourchettes de M2 relève du lot B.

## Résolution

| Constat | Suite |
| :-- | :-- |
| Majeur 1 | appliqué : le Given du CUJ 1 ajoute « 22 à 26 PNJ, dont des transporteurs, et des mineurs équipés selon leur métier » |
| Majeur 2 a | appliqué : « qui est passée à « remplacée par n° 0019 » à son acceptation, le 2026-12-23 » |
| Majeur 2 b | appliqué : « (ADR 0019, qui remplace l'ADR 0004) » |
| Mineur 1 | appliqué : « petit » retiré ; une phrase dit que les fourchettes sont celles de J1 depuis l'amendement 2, et que M1 a été livré avec celles de l'ADR 0004 |
| Mineur 2 | non appliqué : l'ADR touche deux sections, le pluriel est voulu |
| Mineur 3 | appliqué : identifiant « — », et la définition renvoie au vérificateur d'invariants |
| Mineur 4 | appliqué : « Joueurs IA : … (J1, amendement 2) PNJ : … » |
| Mineur 5 | appliqué : « à partir du lot C de l'amendement 2 de J1, `module_slots` remplace `mining_rate` » |
| Mineur 6 | appliqué : « avec leurs secondes passes quand il y en a eu » |

Les corrections n'ont pas été relues une seconde fois.
