# Étape 5, seconde passe : relecture de recul de l'amendement 2 de J1

- **Cible :** `docs/designs/niveau-2-j1-commerce.md`, passages de l'amendement 2 ; `docs/adr/0019-taille-du-monde-ressources-et-modules.md`.
- **Relecteur :** `egm-zoom-out`, sans contexte, après les corrections du commit a29fd95.
- **Date :** 2026-12-22.

**Verdict :** les 11 constats de la première passe sont résolus. Aucun bloquant ; 2 majeurs nouveaux, 4 mineurs. C'est la seule relecture supplémentaire permise pour cette étape.

## Suivi de la première passe

| Constat | État |
| :-- | :-- |
| Majeur 1, jauge déjà présente | résolu : la barre existe, le lot C la rend plus visible |
| Majeur 2, module monté et soute | résolu : il n'occupe pas la soute (point 3, ADR) |
| Majeur 3, observation sans mesure | résolu : mesure d'abord ; reste une trace dans le schéma (N4) |
| Majeur 4, signature d'`observe` | résolu : paramètre facultatif, aucun appel cassé |
| Majeur 5, ADR trop détaillée | résolu : l'ADR ne garde que le structurant |
| Majeur 6, ordre des lots | résolu ; reste un détail de rédaction (N6) |
| Mineur 1, rôle à deux endroits | résolu sur le fond ; l'emplacement de la règle pose N1 |
| Mineurs 2 à 5 | résolus |

## Nouveaux constats

### 🟡 N1 : la règle des rôles, « partagée avec `core` », serait dans `policies`

`core` n'importe pas `policies` (contrats d'imports). Laissée dans `policies/roles.py`, la règle forcerait `core` à l'importer, ou serait écrite deux fois. **Corrigé :** la règle est une fonction pure de `schema/roles.py`, le seul paquet que `core` et `policies` importent tous deux ; `policies/roles.py` associe chaque rôle à sa politique.

### 🟡 N2 : « la station de départ » du changeur n'existe pas (point 6)

Le document ne définit qu'un système de départ, qui n'a presque jamais de station (4 à 6 stations pour 55 à 65 systèmes). Le module de gaz est émis dans un hangar : il entre dans la conservation, et l'agent de code devrait inventer le lieu. **Corrigé, sur décision du propriétaire du 2026-12-22 :** le module de gaz part dans la soute du changeur ; pour changer, il passe par une station, décharge le module au hangar, démonte l'un et monte l'autre.

### 🟢 N3 : le point 7 fixe de la présentation

Couleur près du plein, place dans le cadre Station : c'est la charte (ADR 0018). **Corrigé :** le point dit le besoin et renvoie la forme à la charte.

### 🟢 N4 : le schéma montre la partie publique sans condition

**Corrigé :** « si la mesure le demande ».

### 🟢 N5 : petits écarts entre l'ADR et le document

La condition de révision du document n'avait que deux branches sur trois ; le changeur était « un PNJ de plus » et compté dans les rôles. **Corrigé :** trois branches ; le changeur est compté dans les 22 à 26 PNJ.

### 🟢 N6 : deux deux-points de suite dans l'Overview

**Corrigé.**
