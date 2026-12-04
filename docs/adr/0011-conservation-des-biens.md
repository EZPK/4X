# ADR 0011 — La conservation des biens compte les stocks des stations

- **Numéro :** 0011
- **Titre :** La conservation des biens compte les stocks des stations
- **Statut :** acceptée
- **Date :** 2026-12-04 ; acceptée le même jour, avec l'approbation du niveau 2 de J1
- **Décideur :** le propriétaire
- **Contexte :** le niveau 1, §4, invariant 3, dit que « le minerai extrait = le minerai stocké + transporté + vendu ». Un minerai vendu disparaît donc du décompte. Avec J1, une station garde ce qu'on lui vend, le revend, et en consomme une partie. Un même minerai pourrait alors être vendu plusieurs fois, et l'égalité serait fausse.
- **Options :**
  - **(a) Compter les stocks des stations et la consommation :** l'égalité couvre toute la vie d'un objet, revente comprise. L'état garde un stock par station et par objet.
  - **(b) Garder la règle, et compter chaque revente comme une extraction :** le niveau 1 ne change pas, mais le décompte ne prouve plus qu'une station ne crée aucun objet.
- **Décision :** l'option (a). L'invariant 3 devient : « les biens se conservent : aucune quantité n'est négative, et pour chaque objet, stock de départ + extrait = en soute + en stock dans les stations + consommé ». L'argent d'un achat à une station est détruit, car une station n'a pas de portefeuille : le compte de destruction reçoit donc « taxes, frais et achats aux stations ».
- **Conséquences :**
  - `tools/invariants.py` vérifie la nouvelle égalité à chaque tick de la partie générée ;
  - la consommation d'une station produit un événement, sans lequel l'égalité ne se vérifie pas.
- **Condition de révision :** la fabrication (J2) transforme des objets en d'autres : l'égalité devra en tenir compte.
- **Section du niveau 1 modifiée :** §4, invariant 3 et types de comptes, dans la pull request qui accepte cette ADR.
