# Résumé de la revue EGM du niveau 2 de M2

**Document :** `docs/designs/niveau-2-m2-observabilite.md` (statut Proposed), avec les ADR 0008 et 0009 (proposées).
**Revue :** `/egm:egm-review` complète, en mode interactif, du 2026-11-26 au 2026-11-30. Relecteurs sans contexte (« Goldfish »), nouveaux à chaque tour.

## Déroulé

| Étape | Relecteurs | Résultat |
| :-- | :-- | :-- |
| 5. Prise de recul initiale | zoom-out | option (d) de l'ADR 0008 présentée au propriétaire, qui a maintenu (c) ; quatre décisions du propriétaire |
| 6. Compréhension | lecteur naïf, deux tours | document mis à jour avant l'étape 7 |
| 7. Revue critique | conception, structure, style ; cinq tours | aucune convergence (plafond de cinq tours atteint) ; instabilité sur l'isolement de la construction, résolue par le choix du modèle de menace « erreurs » ; un bloquant au tour 5 (colonnes homonymes), résolu par le préfixe `payload_` |
| 8. Prise de recul intermédiaire | zoom-out | cinq simplifications adoptées : régénération des parties jouées à la main, chaque côté du panneau calcule ses grandeurs, un seul lecteur des versions, construction allégée, lecture anonyme de GitHub |
| 9. Préparation à l'implémentation | prêt à coder, exactitude du code, style ; un tour et une relecture | 11 puis 3 bloquants, tous résolus ; la relecture n'a pas été suivie d'une autre (limite atteinte) |

## Décisions du propriétaire prises pendant la revue

- Modèle de menace : se protéger des erreurs, pas d'un code malveillant (alternative X).
- Noms `event_columns`, `github.json` ; préfixe `payload_` des seuls champs homonymes (alternative AA).
- Simplifications de l'étape 8 (alternatives S, V, W, Y ; parties de J et de Q).
- `event_schema_version` reste 0 : monter la version changerait toutes les empreintes (alternative AE, ADR 0009).
- Pas de scénario pour la tâche `panneau` (alternative AF).

## Ce qui reste ouvert

- Les mineurs non appliqués de la relecture de l'étape 9 (`implementation_readiness_report_tour2.md`), à traiter pendant l'implémentation.
- Les corrections faites après la dernière relecture de chaque étape n'ont été relues que par l'agent de code : la relecture du propriétaire avant la fusion est la seule vérification de ces derniers changements.
- Les questions ouvertes du document (nom de `T_inactif`, heure de la construction, dossier hors du dépôt), tranchées à l'approbation.
- L'acceptation des ADR 0008 et 0009, à l'approbation.

## Rapports

Tous les rapports sont dans `docs/revues/2026-11-26-niveau-2-m2-observabilite/` : `zoom_out_report.md`, `comprehension_report*.md`, `critic_report*.md`, `goldfish_review_report*.md`, `intermediate_zoom_out_report.md`, `implementation_readiness_report*.md`.
