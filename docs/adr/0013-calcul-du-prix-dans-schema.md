# ADR 0013 — Le calcul du prix vit dans `schema`

- **Numéro :** 0013
- **Titre :** Le calcul du prix vit dans `schema`
- **Statut :** acceptée
- **Date :** 2026-12-04 ; acceptée le même jour, avec l'approbation du niveau 2 de J1
- **Décideur :** le propriétaire
- **Contexte :** avec J1, le prix d'un objet dépend du stock de la station. Les règles en ont besoin pour payer, les PNJ et l'écran pour estimer un montant. Or les PNJ et l'écran ne peuvent pas importer `core`, et le niveau 1, §1, ne prévoit dans `schema` que des types, des messages et leur validation.
- **Options :**
  - **(a) Le calcul dans `schema` :** un seul calcul, que tous emploient. `schema` contient alors une règle du jeu, qu'un portage en Rust devra reprendre.
  - **(b) Le calcul dans `core`, et des montants précalculés dans l'observation :** `schema` ne change pas, mais l'écran ne peut estimer que les quantités prévues d'avance.
  - **(c) Une copie du calcul par paquet :** aucune règle ne change, mais les copies peuvent diverger.
- **Décision :** l'option (a). `schema/market.py` contient le calcul du prix, de la taxe et de la place en soute, en nombres entiers.
- **Conséquences :**
  - l'analyse qui interdit les flottants et le hasard dans `core` couvre aussi `schema/market.py` ; seule la division entière de nombres positifs y est permise ;
  - aucune autre règle du jeu n'entre dans `schema` sans nouvelle ADR.
- **Condition de révision :** un portage de `core` en Rust.
- **Section du niveau 1 modifiée :** §1, la ligne de `schema`, dans la pull request qui accepte cette ADR.
