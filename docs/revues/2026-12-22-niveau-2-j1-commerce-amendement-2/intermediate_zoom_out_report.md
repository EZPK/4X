# Étape 8 : relecture de recul intermédiaire de l'amendement 2

- **Cible :** /home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md, fichier entier : la spécification avant la ligne 1033, puis le plan détaillé. Seuls les passages de l'amendement 2 sont relus, plus l'ADR 0019.
- **Version relue :** commit 61b220a.
- **Relecteur :** egm-zoom-out, sans contexte, avec zoom-out-standard. Il a reçu les rapports précédents, et sa consigne était de se concentrer sur ce que les étapes 6 et 7 ont ajouté.
- **Verdict :** aucun bloquant, 3 majeurs et 5 détails.

## Ce qui tient

Les ajouts récents n'élargissent pas le périmètre. Ils restent dans le cadre des objectifs 22 à 30. Le document reste une spécification, au-dessus du plan.

Les décisions du 2026-12-23 se tiennent entre elles :
- le stock de départ des modules, de 3 à 5 ;
- le gisement de plasma, qui n'arrive qu'au lot C ;
- le changeur qui achète ses modules de gaz ;
- le mot « métier ».

La borne d'émission cumulée sur les dotations d'objets coûte peu : environ 0,5 million par fenêtre, à comparer à une part du minage d'environ 14 millions avec 26 PNJ.

## Vérification de l'agent

J'ai vérifié Z3 dans /home/ezpk/Projects/4X/src/fourx/policies/hauler.py, ligne 114 : `for item_id in range(1, len(publics.items) + 1)`. Le transporteur parcourt bien tous les objets, modules compris.

## 🟡 Majeurs

**Z1. L'arbre de décision du temps de rejeu existe en trois versions qui se contredisent.**
- **Où :** lignes 269 et 563 à 566, qui sont la version de référence ; lignes 1701, 1735 et 773.
- **8 duodecies :**
  - la décision repose sur une mesure locale, avec un seul cas d'arrêt ;
  - sa pull request passe avant celle du point 8 quaterdecies, alors que le chiffre qui décide n'existe que sur cette dernière : l'ordre est circulaire.
- **8 quindecies :** il prévoit d'avance le découpage de `.github/workflows/` à 10 minutes. Le point 5 en fait une décision du propriétaire, à prendre après signalement.
- **Correction :**
  - l'arbre ne vit qu'au point 5, et les deux points y renvoient ;
  - la pull request du point 8 duodecies s'ouvre après la CI de celle du point 8 quaterdecies, et avant sa fusion ;
  - la puce sur `.github/workflows/` est retirée, ou elle dépend de ta décision.

**Z2. Avec les valeurs du prototype, le changeur risque de ne jamais changer de modules.**
- **Où :** lignes 614 et 615 ; ligne 434 ; S8 précisé ; objectif 28.
- **Le calcul :**
  - avec ses deux modules de minerai, il mine 2 unités par tick ; avec deux modules de gaz, il en minerait 1 ;
  - avec le seuil de 20 %, il ne change que si la meilleure offre de gaz dépasse 2,4 fois la meilleure offre de minerai ;
  - le relecteur juge ce cas peu probable : il suffit qu'un seul des dix minerais ait un prix de base de 14 ou 15, un coefficient d'au moins 1,1 et un stock bas.
- **Conséquence :** si le changeur ne change pas, S8 échoue au lot C, et le marché des modules n'est pas joué (décision P3).
- **Correction :** l'une des deux.
  - Ajouter le risque « le changeur ne change jamais », mesuré sur la partie de référence du lot C, avec le remède prévu.
  - Comparer, comme le mineur scripté, le meilleur gain par tick de chaque équipement (`policies/gain.py`). Ce gain compte la distance, ce qui retire aussi la simplification « sans la distance ».

**Z3. Rien ne dit si les transporteurs échangent des modules.**
- **Où :** lignes 605, 432 et 433, et 774 ; `hauler.py` est absent du lot C.
- **Ce qui se passerait :** un transporteur pourrait acheter un module dans une station et le revendre dans une autre. Cela aurait trois effets :
  - il viderait les stocks de modules ;
  - le rachat d'une station à l'autre émettrait de l'argent ;
  - la borne d'émission ne serait plus juste « sans hypothèse sur les politiques », comme le dit la ligne 433.
- **Correction :** au point 6, lot C, une phrase : « les transporteurs n'échangent que des ressources ». Avec un filtre dans `hauler.py` au point 8 novodecies, et la ligne 433 reformulée.

## 🟢 Détails

- **Z4, lignes 616 et 703 à 707 :** le plafond de vitesse de l'amendement 1 suppose que seuls les transporteurs achètent. Le changeur achète aussi, ce qui demande une ligne au point 8.
- **Z5, lignes 394 et 395 :**
  - les valeurs sont écrites deux fois, au point 1 et au plan détaillé ;
  - la puce « Lot C » du point 1 contient des règles du lot A.
- **Z6, ligne 720 :** l'identifiant et la version de la politique du changeur sont renvoyés au plan, qui ne les donne pas.
- **Z7, lignes 21 et 1015 à 1031 :**
  - le tableau des amendements dit « AA à AL » au lieu de « AA à AO » ;
  - AO est placée avant AM et AN ;
  - sa raison du rejet n'en est pas une.
- **Z8, lignes 300 et 16 :** les files ouvertes sont vérifiées par S12, pas par S11. S9 précisé appartient au lot A.
