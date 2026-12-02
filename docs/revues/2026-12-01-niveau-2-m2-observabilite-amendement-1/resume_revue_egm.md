# Résumé de la revue EGM de l'amendement 1 du niveau 2 de M2

**Document :** `docs/designs/niveau-2-m2-observabilite.md`, amendement 1 (une page d'accueil lisible, avec des graphiques, d'après la maquette validée par le propriétaire le 2026-12-01) ; statut : Approved pour le texte d'origine, « amendement 1 proposé ».
**Revue :** `/egm:egm-review` complète, en mode interactif, du 2026-12-01 au 2026-12-02. Relecteurs sans contexte (« Goldfish »), nouveaux à chaque tour. Brouillon : `design_draft.md`.

## Déroulé

| Étape | Relecteurs | Résultat |
| :-- | :-- | :-- |
| 5. Prise de recul initiale | zoom-out | aucun bloquant ; l'amendement change la présentation sans toucher au calcul |
| 6. Compréhension | lecteur naïf | aucun bloquant ; chaque passage paraphrasé |
| 7. Revue critique | conception, structure, style ; cinq tours | bloquants 2, 0, 1, 0, 0 ; majeurs regroupés 20, 14, 8, 5, 6 ; limite de cinq tours atteinte, sans bloquant aux trois derniers tours |
| 8. Prise de recul intermédiaire | zoom-out | aucun bloquant ; Plotly et la fenêtre des fusions (AR) réexaminés et maintenus par le propriétaire ; détails de présentation acceptés |
| 9. Préparation à l'implémentation | prêt à coder, exactitude du code, style ; un tour et une relecture | tour 1 : 1 bloquant, 11 majeurs ; relecture : 1 bloquant (la pull request de scénarios 12 quinquies aurait été refusée par le contrôle `en-attente`), 8 majeurs ; tous résolus ; pas de nouvelle relecture (limite atteinte) |

## Décisions du propriétaire prises pendant la revue

- D1 : le chiffre en tête d'une carte est sa valeur sur la partie entière (alternative AP).
- D2 : le thème sombre est gardé ; figures en gris `#7f7f7f`, recolorées par la feuille de style selon le thème (alternative AQ).
- D3 : fusions sur les sept jours complets qui précèdent le jour de lecture, le jour de lecture à part (alternative AR).
- Étape 8 : Plotly maintenu (alternative AJ réexaminée avec la liste de ses coûts) ; AR maintenue ; les six détails de présentation proposés par l'agent de code acceptés.
- Étape 9 : l'amendement est approuvé dans la pull request 12 ter, avant sa fusion ; la relecture est corrigée en entier, y compris la dernière étape de S4, modifiée dans `observabilite.feature` à la pull request 12 quinquies.

## Ce qui reste ouvert

- Les réécritures de style proposées par la relecture de l'étape 9 sur le texte d'origine des points 1 à 12 bis ne sont pas appliquées : ce texte approuvé est livré, et le réécrire sortirait du champ de l'amendement (`implementation_readiness_report_tour2.md`, « Résolution »).
- Les corrections faites après la dernière relecture de chaque étape n'ont été relues que par l'agent de code : la relecture du propriétaire avant la fusion est la seule vérification de ces derniers changements.
- L'approbation de l'amendement par le propriétaire, dans cette pull request.
- Plotly 7.1.0 n'est pas encore dans `uv.lock` : ses propriétés citées (absence de `py.typed`, taille de `plotly.min.js`, aucune adresse dans `to_html`) ont été vérifiées par l'agent de code le 2026-12-01 et le 2026-12-02, hors CI ; la pull request 12 quater vérifie en CI l'installation et `mypy`, la pull request 12 sexies l'absence d'adresse dans la page, et le point 12 septies relève la taille de `plotly.min.js`.

## Rapports

Tous les rapports sont dans `docs/revues/2026-12-01-niveau-2-m2-observabilite-amendement-1/` : `zoom_out_report.md`, `comprehension_report.md`, `critic_report*.md`, `goldfish_review_report*.md`, `intermediate_zoom_out_report.md`, `implementation_readiness_report*.md`.
