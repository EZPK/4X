# ADR 0012 — Des courbes en caractères Braille et des icônes d'unités

- **Numéro :** 0012
- **Titre :** Des courbes en caractères Braille et des icônes d'unités
- **Statut :** acceptée
- **Date :** 2026-12-04 ; acceptée le même jour, avec l'approbation du niveau 2 de J1
- **Décideur :** le propriétaire
- **Contexte :** l'ADR 0007 permet les caractères Braille pour les liens de la carte seulement. Le propriétaire a validé le 2026-12-04 deux maquettes de J1 : des courbes de prix à traits fins, et une icône par unité (argent, distance, durée, volume, poids). Ces icônes n'existent que dans les polices Nerd Font.
- **Options :**
  - **(a) Braille et icônes Nerd Font, avec des symboles simples en option :** l'écran des maquettes. Sans police Nerd Font, les icônes s'affichent mal tant que le joueur n'a pas choisi l'option.
  - **(b) Des symboles simples partout :** ils s'affichent sur plus de terminaux, mais se reconnaissent moins bien.
  - **(c) Des images dans le terminal :** les plus fines, mais peu de terminaux les affichent.
- **Décision :** l'option (a). Les courbes de prix sont tracées en Braille, comme les liens de la carte. L'option `--symboles-simples` remplace les icônes par des symboles ordinaires.
- **Conséquences :**
  - le README indique la police conseillée et l'option ;
  - une seule fonction écrit les unités, donc un changement d'icône se fait à un seul endroit.
- **Condition de révision :** le jeu s'ouvre à d'autres joueurs (M5), dont on ne connaît pas la police.
- **Section du niveau 1 modifiée :** aucune.
