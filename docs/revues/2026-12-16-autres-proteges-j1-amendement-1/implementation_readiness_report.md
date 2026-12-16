# Revue des autres fichiers protégés du point 8 quinquies (amendement 1 de J1)

Revue EGM sans contexte, ciblée (rôle « préparation à l'implémentation »), du 2026-12-16, sur le diff de la branche par rapport à `main` (1d847c5). Le relecteur travaillait en lecture seule : l'agent de code a résumé son rapport ici, puis a ajouté la suite donnée.

## Ce que le relecteur a vérifié

- **Formules.** La borne d'émission, la croissance avec les dotations et le plafond de la vitesse sont les mêmes dans le document, dans `tests/economie/bornes.py` et dans `src/fourx/tools/ranges.py`. Il a recalculé le plafond de la vitesse sur la graine 1 (2 377 ‰ avant la correction du constat 1).
- **Tests.** Les valeurs attendues des nouveaux tests sont justes.
- **Noms.** Tous les noms cités existent.
- **Règle de la pull request protégée.** Tous les fichiers du diff sont des chemins protégés autres que les scénarios ; aucun code du jeu.
- **Termes.** Aucun terme interdit, aucun nom propre inventé.

## Constats et suite donnée

| Constat | Gravité | Suite |
| :-- | :-- | :-- |
| 1 : C_h = 2 × s_min × J suppose un aller-retour, alors que le transporteur peut acheter là où il vient de vendre ; la borne d'émission et le plafond de la vitesse ne sont pas démontrés | majeur | corrigé (décision du propriétaire, 2026-12-16) : C_h = s_min × J. Graine 1 : b′_h = 14, borne d'émission 1 748 000, plafond de la vitesse 3 780 ‰. `test_bornes.py` suit, y compris le test d'une graine sans colocalisation, qui supposait b′_h ≤ b′ |
| 2 : le point 8 quater bis est cité mais n'existe pas dans le plan | majeur | corrigé : section ajoutée (fichiers, ordre) ; points 8 quater et 8 sexies corrigés |
| 3 : sans mémoire, le transporteur ne sait plus où vendre, ni quoi faire à quai sans rien à faire | majeur | corrigé : la règle codée est écrite au Technical Plan, point 6 |
| 4 : la somme des arrondis vers le haut peut dépasser O | mineur | corrigé : O est écrite « à l'arrondi près », avec l'ordre de grandeur |
| 5 : l'hypothèse sur la dotation des mineurs peut tomber sans défaut ; « seuls des PNJ jouent » n'est pas écrite | mineur | corrigé : les deux sont écrites |
| 6 : la durée de la partie générée de la CI manque | mineur | corrigé : 362,5 s sur batterie, en mode d'économie d'énergie ; la durée sur un runner se lit au point 8 sexies |
| 7 : les assertions de `test_ranges.py` ne sont pas fixées | mineur | corrigé : écrites au point 8 sexies |
| 8 : renvoi des notations, place de `carnets` dans la table du cœur du marché, stock de départ dans `test_prix.py` | mineur | corrigé |

**Verdict du relecteur :** à corriger avant la fusion. Les corrections ci-dessus sont faites. Elles n'ont pas été relues.
