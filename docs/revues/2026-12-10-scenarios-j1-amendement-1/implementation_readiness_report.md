# Revue des scénarios du point 8 quater (amendement 1 de J1)

Revue EGM sans contexte, ciblée (rôle « préparation à l'implémentation »), du 2026-12-10. Le relecteur travaillait en lecture seule : l'agent de code a résumé son rapport ici, puis a ajouté la suite donnée.

## Ce que le relecteur a vérifié

- **Noms.** Tous les noms du code employés par les étapes et par `compat_j1.py` existent tels quels dans les « Interfaces (amendement 1) », dans le Technical Plan ou dans le code actuel. Aucune faute.
- **Montants.** Il a recalculé, à partir des formules du document, chaque montant, stock et prix de S1 à S5 et de S9 : tous sont exacts. S9 départage bien la taxe calculée sur le total (126) de celle calculée exécution par exécution (127).
- **Couverture.** S1 à S9 couvrent ce que demande le point 8 quater. Les titres de `en_attente.txt` sont ceux du fichier `.feature`, et aucun texte d'un `.feature` existant ne change.
- **Scénarios existants.** Les étapes modifiées du noyau, de la partie, de l'écran et de l'observabilité restent valables avec le code de l'amendement, sauf B1.

## Constats et suite donnée

| Constat | Gravité | Suite |
| :-- | :-- | :-- |
| B1 : l'étape « ne contient aucune vente » somme toute l'émission, or la dotation des PNJ (`STARTING_GRANT`) en sera une | bloquant | corrigé : seul le motif de la vente est lu, comme dans `tools/status.py` |
| M1 : une signature dépassait 100 caractères | majeur | corrigé |
| M2 : S6 ne vérifiait jamais le côté vente (aucune offre de vente sur `tunables.toml`) | majeur | corrigé : le carnet de l'objet est construit à la main dans chaque station, avec deux niveaux de chaque côté |
| m1 : le tick d'arrivée d'un ordre n'est pas écrit dans le document | mineur | écrit dans les conventions de `steps_marche.py` ; à écrire dans le Technical Plan, point 3 (point 8 quinquies, fait) |
| m2 : le module de chaque énumération n'est pas écrit dans les interfaces | mineur | à écrire dans les interfaces (point 8 quinquies, fait) |
| m3 : le départage et `travel_ticks` de `books_for` ne sont pas dans les interfaces | mineur | écrits dans les conventions de `steps_marche.py` ; à écrire dans les interfaces (point 8 quinquies, fait) |
| m4 : les frais de S4 tombaient juste, sans exercer l'arrondi | mineur | corrigé : prix limite de 10,05, d'où des frais de 2 et un séquestre de 101 |
| m5 : le prix du rapprochement des stations n'est pas départagé par S1 | mineur | laissé aux tests du marché (point 8 sexies), et noté dans le commentaire de S1 |
| m6 : ajouts absents de la table du point 8 quater (`echange_de_vente`, stock de départ dans `construire_tunables` et `station`) | mineur | à ajouter à la table (point 8 quinquies, fait) |
| m7 : docstring de `a_quai`, nom du paramètre de `amarrer` | mineur | corrigé |

**Verdict du relecteur :** à corriger avant la fusion. Les corrections ci-dessus sont faites. Elles n'ont pas été relues.

**Après la revue :** le contrôle `mutation` de la pull request 93 a relevé deux mutants de `src/fourx/core/step.py` (indice du stock dans `_cout` et `_commerce`) que seuls les anciens scénarios du marché tuaient. Le propriétaire a choisi de les faire tuer par un test unitaire, dans une pull request à part (94), fusionnée avant la 93.
