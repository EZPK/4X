# Étape 8, seconde passe : relecture de recul intermédiaire de l'amendement 2

- **Version relue :** commit 8ab7f44.
- **Relecteur :** egm-zoom-out, sans contexte.
- **Verdict :** aucun bloquant, 4 majeurs et 4 détails nouveaux. Sur Z1 à Z8, 6 constats sont résolus et 2 en partie (Z4, Z5).
- **Cap :** c'est la dernière passe permise pour cette étape. Les corrections ci-dessous ont une seule réponse défendable, et elles sont appliquées sans nouvelle relecture. Ce qui reste est un compromis accepté.

## Suivi de Z1 à Z8

| Constat | État | Suite |
| :-- | :-- | :-- |
| Z1, l'arbre du rejeu | résolu | N3 et N8 corrigés |
| Z2, le changeur ne change jamais | résolu | N1, N2, N6 et N7 corrigés |
| Z3, les transporteurs et les modules | résolu | N4 corrigé |
| Z4, le plafond de vitesse | en partie | N5 corrigé |
| Z5, les valeurs en double | en partie | la ligne de `tunables.py` est corrigée (`mining_rate` retiré, `module_slots` = emplacements). Les valeurs restent aux deux endroits : **compromis accepté**. L'étape 6 avait demandé que le Technical Plan donne les valeurs, et le plan détaillé les répète dans les fichiers qu'il modifie. |
| Z6, l'identifiant du changeur | résolu | — |
| Z7, les alternatives | résolu | — |
| Z8, les renvois aux scénarios | résolu | — |

## Constats nouveaux, et leur correction

- **N1 🟡 :** le plan du lot C oubliait `policies/gain.py` et `tools/ranges.py`, qui lisent tous deux `mining_rate`.
  - Vérifié dans le code : `gain.py`, lignes 79 et 120 ; `ranges.py`, ligne 105.
  - **Corrigé :**
    - au point 8 novodecies, `gain.py` prend le rythme d'un équipement en paramètre et filtre les gisements par sorte ;
    - `ranges.py` calcule la part du minage par sorte et le plafond de vitesse ;
    - leurs tests sont ajoutés ;
    - le point 6 dit ce que le changeur demande à `gain.py`.
- **N2 🟡 :** au prix de la meilleure offre, le changeur n'achetait qu'un module sur deux.
  - **Corrigé :** il passe un ordre de 2 unités au prix de la deuxième unité la moins chère, comme le transporteur.
- **N3 🟡 :** l'outil de mesure locale ne mesurait pas la répartition demandée.
  - Vérifié dans /home/ezpk/Projects/4X/tests/mesure/test_indicateur_avance.py : 12 systèmes, 30 `scripted_miner`, `decide` hors du temps mesuré, `observe` sans `books`.
  - **Corrigé :**
    - au point 8 duodecies, l'outil est adapté, hors des chemins protégés : 65 systèmes et 26 PNJ répartis par `decide_for`, les politiques mesurées à part, les carnets partagés comme dans `game.py` ;
    - le point 5 rappelle que les carnets sont déjà partagés une fois par tick.
- **N4 🟡 :** au lot A, les politiques changeaient sans changer de version.
  - **Corrigé :** `scripted_miner` et `hauler` montent d'une version au lot A.
- **N5 🟢 :** la masse minimale du plafond de vitesse n'était pas corrigée.
  - **Corrigé :** elle devient (N − H − `switcher_count`) × G, dans `ranges.py` et `bornes.py`.
- **N6 🟢 :** l'affirmation « le seuil couvre le coût du changement » n'était pas démontrée.
  - **Corrigé :** le coût est ignoré, et c'est voulu, car l'achat sert à jouer le marché des modules (ADR 0014). Le seuil n'évite que les oscillations.
- **N7 🟢 :** le texte ne disait pas ce que fait le changeur pendant qu'il change d'équipement.
  - **Corrigé :** à quai, il termine le changement commencé, sans refaire la comparaison.
- **N8 🟢 :** le point 8 duodecies était exécuté hors de l'ordre des numéros, sans le dire.
  - **Corrigé :** il dit maintenant qu'il s'exécute pendant le point 8 quaterdecies.
