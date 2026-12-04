# Revue du document de J1 : rapport d'ensemble

- **Document relu :** [niveau-2-j1-commerce.md](../../designs/niveau-2-j1-commerce.md), version du 2026-12-04, non modifiée pendant la revue.
- **Relectures :** les étapes 5 à 9 de la revue EGM, par huit relecteurs sans contexte.
- **Verdict :** l'idée tient. Le document ne peut pas être approuvé en l'état : dix points bloquants distincts, presque tous dans le plan détaillé.

## Décision à prendre par le propriétaire

**Peut-on acheter aux stations dès J1, ou seulement à partir de J2 ?**

| | Achat dès J1 | Achat à partir de J2 |
| :-- | :-- | :-- |
| Pour | l'écran est celui de la maquette validée ; on peut acheter ici pour revendre ailleurs | J1 se joue plus tôt ; l'achat arrive avec la fabrication, qui lui donne une raison d'être |
| Contre | plus de règles et de tests ; entre une station pleine et une station vide, l'achat-revente pourrait rapporter environ deux fois le minage (estimation d'un relecteur, non mesurée) | le bouton « acheter » de la maquette attend J2 ; la liste des objets aussi, puisque le premier nouvel objet n'arrive qu'en J2 |

Les actions marquées « achat » disparaissent si l'achat passe en J2.

## Actions

Les codes renvoient aux rapports : **Z** = `zoom_out_report.md`, **C** = `comprehension_report.md`, **S**, **R** et **D** = structure, rédaction et conception dans `critic_report.md`, **P** = `intermediate_zoom_out_report.md`, **T**, **L** et **K** = rédaction, prêt à coder et code dans `implementation_readiness_report.md`. Un nombre seul désigne une remarque importante, « n » une remarque mineure, « B » un point bloquant.

### 🔴 Bloquant

| N° | Action | Vient de |
| --: | :-- | :-- |
| 1 | Donner des limites vérifiables à l'objectif 9 (économie stable), ou renvoyer aux contrôles existants | D-B1, Z5, C1, S2, R1, P6, T10, L4, L5, K16 |
| 2 | Fixer les noms, champs et signatures que les tests emploient avant que le code existe | L-B1, K-B5 |
| 3 | Écrire la règle complète des PNJ : où miner, où vendre, que faire en cas d'égalité | L-B8, K13 |
| 4 | Garder des prix fixes dans les scénarios de partie, pas seulement dans ceux du noyau | L-B3, K4, P2 |
| 5 | Adapter l'outil des références, qui plante sur le tirage au sort des ventes | L-B4, K-B2 |
| 6 | Adapter deux canaris protégés, liés au code que J1 réécrit | L-B5, K-B1 |
| 7 | Accorder les nouvelles icônes avec les textes exacts que des tests protégés attendent | L-B6, K-B4 |
| 8 | Garder de `guide.py` ce que « En cours » doit afficher | K-B3, Z2, P (ensemble minimal, 5) |
| 9 | Mettre à jour la liste des types d'événement (achat) | L-B2, K3, P2 |
| 10 | Définir le résultat d'un achat refusé au dernier moment (achat) | L-B7, K8, D-n2, T8 |

### 🟡 Important

| N° | Action | Vient de |
| --: | :-- | :-- |
| 11 | Retirer de la carte l'étoile du meilleur prix et la destination présélectionnée, sinon J1 échoue à son critère de sortie | Z1, L8 |
| 12 | Définir une fois le prix affiché, son arrondi, et les mots « haut » et « bas » par rapport à l'habitude de la station | C3, C4, D9, D10, L1, L6, L12, K14 |
| 13 | Faire consommer les stations moins à la fois mais plus souvent, pour qu'acheter et revendre aussitôt ne rapporte jamais (achat) | D1, P7 |
| 14 | Mesurer ce que rapporte l'achat-revente par rapport au minage (achat) | D2, Z3, P3 |
| 15 | Écrire que le stock public révèle les livraisons des autres, sans mécanisme en plus | D5, P5 |
| 16 | Ajouter une courte ADR pour le calcul du prix dans `schema` | D6, Z-n3, P (9) |
| 17 | Ajouter une partie sur les risques, et revoir les réglages avant l'entraînement (M4), pas seulement avant la mise en ligne | S1, D3, D11, C6, R4 |
| 18 | Fixer une durée minimale pour la partie d'essai : la meilleure station change environ toutes les 3 h 30 | D4, P9 |
| 19 | Décrire les outils de la fenêtre d'analyse, et ne rien stocker pour les périodes d'un mois et d'un an avant M5 | Z4, C5, S3, D12, P4, L13, K21 |
| 20 | Réutiliser le tracé Braille de la carte et la conversion des durées | Z8, Z-n4, K (code à réutiliser) |
| 21 | Garder les noms actuels du code si l'achat passe en J2 ; sinon, étendre l'adaptation existante au lieu d'en écrire une seconde | P1, Z-n5, L11, K6, K7 |
| 22 | Limiter l'indice de prix aux minerais (liste des objets) | Z6, D7, K15 |
| 23 | Compter la conservation des biens objet par objet, stock de départ compris (achat) | D8, L16, K12 |
| 24 | Reporter le volume ou fixer ses règles d'arrondi (liste des objets) | Z7, L10, K10 |
| 25 | Expliquer que J2 à J4 reprennent une partie de M6 | C2, S-n1 |
| 26 | Corriger le schéma : le joueur achète et vend, les PNJ ne font que vendre | S4, R5 |
| 27 | Inverser les deux pull requests du point 9, si ce point reste | L7, K5, T12 |
| 28 | Compléter la liste des fichiers, des cas de test, des réglages et des entrées du glossaire | L2, L3, L9, L14, L15, K1, K2, K9, K11, K17 à K20, K22, T13 |

### 🟢 Mineur

| N° | Action | Vient de |
| --: | :-- | :-- |
| 29 | Réécrire les phrases à double sens et accorder les termes, après les autres corrections | C7 à C16, S-n2 à S-n7, R2, R3, R6 à R35, T1 à T7, T9, T11, T14 à T16, T-n1 à T-n20 |
| 30 | Refaire les chiffres de la maquette du marché, calculés avec un ancien réglage | D-n1, C7 |
| 31 | Traiter les remarques mineures restantes : icône du poids, symboles simples, noms de fichiers, docstrings | Z-n1, Z-n2, Z-n6, P8, P10, D-n3 à D-n9, L (nits), K-N1 à K-N8 |

## Corrections que je ne compte pas appliquer

- **Retirer les outils de la fenêtre d'analyse** (Z4, P4) : le propriétaire les a demandés. Ils seront décrits (action 19).
- **Retirer l'icône du poids** (Z-n1) : le propriétaire l'a demandée.
- **Cacher ou retarder le stock des stations** (D5) : le montant annoncé au joueur ne serait plus juste.
- **Ajouter un acheteur scripté, un prix limite ou une consommation décalée** (D-B1, D-n3, D-n4) : trop de règles pour le besoin de J1.

## Vérifié de mon côté

La faille de l'action 13 existe. Sur les prix de base actuels, acheter puis revendre au tick suivant rapporte au plus 78 pour 8 910 dépensés, si la station consomme entre les deux. En consommant 2,73 % tous les 200 ticks, au lieu de 6,7 % tous les 500, le même calcul ne trouve plus aucun gain. Les autres constats viennent des relecteurs : je les vérifierai dans le code en corrigeant le document.

## Suites données (2026-12-04)

- **Décision du propriétaire :** on achète et on vend dès J1.
- **Achat-revente mesuré (action 14) :** sur 60 mondes simulés, il rapporte 4 % du minage en médiane, et 33 % au plus. L'estimation « deux fois le minage » ne se vérifie pas.
- **Document réécrit** pour traiter les actions 1 à 31, sauf les corrections écartées ci-dessus.
- **Contre-relecture** par un relecteur neuf (`implementation_readiness_report_tour2.md`) : 1 point bloquant et 5 importants, tous corrigés. La faille d'arrondi qu'il a trouvée sur le prix est confirmée par le calcul (68 cas, gain de 1), et aucun cas ne reste après correction.
- **Relecture de la pull request** par un autre relecteur neuf : ces corrections et les changements des autres documents. Aucun point bloquant, 2 importants, corrigés : des phrases de M1 et M2 que J1 remplace, et les achats aux stations ajoutés à la destruction d'argent (décision du propriétaire).
