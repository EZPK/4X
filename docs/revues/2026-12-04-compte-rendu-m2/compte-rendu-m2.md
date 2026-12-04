# Compte rendu de M2 : événements en Parquet et page d'accueil

*   **Document suivi :** `docs/designs/niveau-2-m2-observabilite.md` (Approved, amendement 1 compris), plan détaillé, points 1 à 13.
*   **Date du compte rendu :** 2026-12-04. Les travaux de M2 vont du 2026-11-26 (rédaction du document) au 2026-12-04.
*   **Rédigé par :** l'agent de code, à partir des pull requests, des contrôles CI, des dossiers de partie et des décisions du propriétaire prises en session ; corrigé après une revue EGM sans contexte (exactitude technique).
*   **Statut de M2 :** déclaré `livré` par le propriétaire le 2026-12-04, en session. `docs/feuille-de-route.md` est mise à jour dans la même pull request que ce compte rendu.

**Conventions.**
- « Point N » renvoie au plan détaillé du document de M2 ; « Technical Plan, point N » à sa partie technique ; « objectif N » à sa liste d'objectifs.
- **CI du code livré :** le run [`47301174644`](https://github.com/EZPK/4X/actions/runs/47301174644) de `ci.yml`, sur `main` au commit `3d778a2`. Le code de `src/` y est celui de `155278e` (fusion de la pull request n° 81, la dernière de fonctionnalité) : `git diff --stat 155278e 3d778a2 -- src` est vide. Les tâches `garde`, `en-attente`, `mutation` et `panneau` ne tournent que sur les pull requests ; leurs preuves sont citées là où elles servent.
- Une mesure « locale » a été faite hors CI, sur le portable de développement. Elle ne vaut pas preuve au sens de `CLAUDE.md`, mais le document de M2 en demande la publication.

## 1. Résultat en bref

**Ce qui marche.**
- Les événements d'une partie sont écrits en segments Parquet, un fichier par type, et chaque métrique de jeu ou d'économie de la page se recalcule à partir de ces seuls segments (critère de sortie de M2).
- La page d'accueil se construit chaque nuit sur le portable. Le propriétaire a rendu un **verdict favorable** sur la page réelle et sur le bandeau des 48 h, dans les deux thèmes (2026-12-04, section 4).
- La tâche `panneau` est le 13e contrôle obligatoire. L'essai E6 l'a fait rougir, et la fusion, tentée en administrateur, a été refusée.
- Une version changée est signalée au propriétaire par une étiquette et en tête du résumé du panneau (essai E7).

**Ce qui n'est pas encore démontré.**
- Une semaine entière de construction quotidienne : la place occupée a été mesurée plus tôt, avec l'accord du propriétaire (sections 6 et 9).

## 2. Ce qui a été livré

| Palier | Points | Pull requests | Contenu |
| :-- | :-- | :-- | :-- |
| Palier 1 : documents | 1 et 2 | n° 59, 60, 63 | document de M2, ADR 0008 et 0009, approbation, correction sur la lecture du journal |
| Palier 2 : outillage | 3 | n° 61 | contrat d'imports de `tools`, dépendances |
| Palier 3 : scénarios | 4 | n° 62 | scénarios S1 à S8 |
| Palier 4 : fonctionnalités | 5 à 11 | n° 64 à 71 | accès aux événements, segments Parquet, métriques, invariants, fourchettes, partie générée, page d'accueil, construction quotidienne |
| Palier 5 : contrôle obligatoire | 12 et 12 bis | n° 72 à 74 | scripts du panneau, tâche `panneau`, canari `metrique-sans-version`, 13 contrôles exigés |
| Palier 5 bis : page de la maquette (amendement 1) | 12 ter à 12 septies | n° 77 à 81 | amendement et sa revue, Plotly, scénario S4, nouvelle page |
| Palier 6 : compte rendu | 13 | n° 75 et 76 (essais, fermées), et celle-ci | essais E6 et E7, ce compte rendu |

**Hors du plan.** La pull request n° 82 corrige la mesure de la mutation (section 7). Les n° 83 et 84 portent l'ADR 0010, qui ne fait pas partie de M2.

## 3. Les essais E6 et E7

| Essai | Pull request | Résultat |
| :-- | :-- | :-- |
| E6. Les PNJ changent de comportement, sans changement de version (canari `metrique-sans-version`) | [n° 75](https://github.com/EZPK/4X/pull/75) | [`panneau`](https://github.com/EZPK/4X/actions/runs/46689484576/job/142792593938) rouge : « grandeurs différentes sans changement de version ». Le propriétaire a tenté la fusion en administrateur, et GitHub l'a refusée : « 5 of 13 required status checks are failing ». Autres contrôles rouges : `tests`, `rejeu`, `mutation`, `tests-outillage`. |
| E7. `POLICY_VERSION` passe de 2 à 3 | [n° 76](https://github.com/EZPK/4X/pull/76) | Étiquette « version changée » posée. [`panneau`](https://github.com/EZPK/4X/actions/runs/46692739501/job/142804297398) vert, avec « Versions changées : POLICY_VERSION : 2 → 3 » en tête de son résumé. |

Les deux pull requests ont été fermées sans fusion.

**Écart non prévu de E7 :** le contrôle `rejeu` est rouge, parce que la version de la politique est écrite dans les ordres de la partie de référence. C'est sans conséquence sur l'essai.

## 4. Les verdicts du propriétaire sur la page (CUJ 5, objectifs 4 et 6)

| Date | Page jugée | Verdict |
| :-- | :-- | :-- |
| 2026-12-01 | page d'origine (point 10) | **défavorable** : « ça ne va pas du tout, je veux des graphiques etc, ici c'est incompréhensible » |
| 2026-12-01 | [maquette](../../designs/maquettes/accueil-m2.html) | favorable : « c'est beaucoup beaucoup mieux » ; elle fonde l'[amendement 1](../../designs/niveau-2-m2-observabilite.md) ([revue](../2026-12-01-niveau-2-m2-observabilite-amendement-1/resume_revue_egm.md)) |
| 2026-12-03 | pages A à E de la branche (point 12 sexies) | favorable : « ok ça semble bon » |
| 2026-12-04 | page réelle, construite sur `main`, et page au bandeau des 48 h, dans les deux thèmes (point 12 septies) | **favorable** |

Le verdict du 2026-12-03 a été rendu après la fusion de la pull request n° 81, et non avant, comme le prévoyait le point 12 sexies.

## 5. La construction quotidienne (objectif 10)

- **Installation :** les unités systemd sont en place depuis le 2026-12-01, 09 h 41 (heure de Paris), et le minuteur tourne chaque jour à 03 h 00. Le message affiché par l'installation ce jour-là n'a pas été conservé. La vérification a donc été refaite le 2026-12-04, en local, dans un dossier temporaire (`make installer-accueil UNITES_SYSTEMD=…`) : « écriture limitée vérifiée ». Elle contrôle les unités, puis vérifie que deux fichiers témoins sont refusés hors des dossiers permis. Les unités obtenues ont les mêmes limites que celles en place ; seul le chemin d'`uv` diffère.
- **Premier lancement réel :** 2026-12-01, de 09 h 41 à 09 h 45, sur `25f0f17` ; les quatre étapes ont réussi.
- **Pendant une partie jouée en cours :** 2026-12-01, de 16 h 47 à 16 h 48 UTC, sur `af66b4d` ; les quatre étapes ont réussi, et la page affichait le dernier tick de la partie (« dernier tick 23, en cours »).
- **Page de la maquette :** construite sur `main` (`155278e`) par le service, le 2026-12-03, en 57 s ; les quatre étapes ont réussi. `plotly.min.js` pèse 4 815 814 octets, et `index.html` 59 935 octets.

## 6. Les mesures

**Métriques refaites** (Technical Plan, point 4), en local, par `python -m fourx.tools.metrics` sur la partie générée `20261204-020002-082330` (graine 1, 100 000 ticks) : identiques aux mesures provisoires du document. Les fourchettes ne changent pas. La partie compte 1 814 événements, dont 318 écritures et 159 ventes, toutes d'`ore_b`, à un prix de 12 à 15 par unité.

| Métrique | Première fenêtre | Dernière fenêtre |
| :-- | --: | --: |
| masse monétaire | 415 800 | 3 824 217 |
| émission (`ore_sale`) | 462 000 | 300 000 |
| destruction (`sale_tax`) | 46 200 | 30 000 |
| vitesse de circulation | 111 ‰ | 7 ‰ |
| argent inactif | 0 ‰ | 0 ‰ |
| inégalité (de 7 ‰ à 32 ‰ selon les fenêtres) | 15 ‰ | 7 ‰ |
| écart entre la destruction et les taxes | 0 | 0 |
| indice de prix | non mesurable | non mesurable |

**Taille des segments :** 33 544 octets pour neuf fichiers, contre 556 039 octets en JSONL. Le dossier d'une partie générée pèse 34 376 742 octets, pour un budget de 52 Mo.

**Durée de la tâche `panneau` en CI,** pour une limite de 10 minutes : 40 s à sa création ([n° 73](https://github.com/EZPK/4X/actions/runs/46687619770/job/142785847850)) ; après l'ajout de Plotly, de 32 s ([n° 82](https://github.com/EZPK/4X/actions/runs/47285681871/job/144881690413)) à 51 s ([n° 80](https://github.com/EZPK/4X/actions/runs/47004869199/job/143907143748)).

**Place occupée :** mesurée en local le 2026-12-04, après une construction lancée à la main (14 h 10, heure de Paris, sur `3d778a2` ; les quatre étapes ont réussi).
- **Parties générées :** 240 637 194 octets pour 7 dossiers ; la page affiche « 240,6 Mo ».
- **Règle de conservation :** il y avait déjà 7 dossiers avant cette construction. Le plus ancien (`20261201-071813-418056`) a été effacé, et il en reste 7. La place des parties générées ne grandit donc plus, tant que la taille d'une partie ne change pas.
- **Parties jouées :** la page affiche « 54,3 Mo ». La règle de conservation ne s'y applique pas.

## 7. La nuit et la mutation

**Incident.** `nuit.yml` a échoué trois fois, les [2026-12-01](https://github.com/EZPK/4X/actions/runs/46734160143), [2026-12-03](https://github.com/EZPK/4X/actions/runs/47010319617) et [2026-12-04](https://github.com/EZPK/4X/actions/runs/47261258615), chaque fois par sa seule tâche `canari` : la mutation n'attrapait plus le canari `fonction-non-verifiee`. Avec le réglage par défaut de `mutmut`, des mutants se bloquaient dans DuckDB, arrivé avec M2, et comptaient à tort comme tués. La pull request [n° 82](https://github.com/EZPK/4X/pull/82) corrige ce réglage.

**Après le correctif,** `nuit.yml` lancée à la main par le propriétaire sur `3d778a2`, run [`47301330859`](https://github.com/EZPK/4X/actions/runs/47301330859) :

| Tâche | Résultat | Durée |
| :-- | :-- | :-- |
| [`canari`](https://github.com/EZPK/4X/actions/runs/47301330859/job/144933336168) | « 7 canaris attrapés sur 7 » | 11 min 31 s |
| [`protection`](https://github.com/EZPK/4X/actions/runs/47301330859/job/144933335649) | « Protection de main en place » | 23 s |
| [`mutation-complete`](https://github.com/EZPK/4X/actions/runs/47301330859/job/144933336266) | tous les fichiers mesurés de `core` et `schema` au-dessus du plancher de 80 % ; le plus bas, `keyed_random.py`, à 91,4 % | 23 min 20 s |

**Scores de mutation des modules de M2.** Ils ont été mesurés dans les pull requests avec l'ancien réglage. Ils ont donc été remesurés avec le nouveau, en local, le 2026-12-04 (`schema/events.py` par `mutation-complete`, ci-dessus). Trois fichiers, inchangés depuis la mesure annoncée, étaient surévalués :

| Fichier | Annoncé | Remesuré |
| :-- | --: | --: |
| `schema/events.py` | 100,0 % (n° 67) | 94,6 % |
| `tools/segments.py` | 100,0 % (n° 67) | 99,1 % |
| `tools/construction.py` | 94,7 % (n° 71) | 94,3 % |

Les quatre fichiers de la pull request n° 81 gardent leur score : `status.py` 100,0 %, `github_status.py` 92,5 %, `figures.py` 87,8 %, `homepage.py` 73,4 %. Les autres modules de M2 vont de 83,5 % (`panel.py`) à 100,0 % (`events_writer.py`). Dans `homepage.py`, 109 mutants sur 1 033 ne sont couverts par aucun test que la mutation lance. Aucun plancher ne s'applique à `tools`.

## 8. Objectifs et critère de sortie

Les tests cités passent, sur le code livré, dans [`tests`](https://github.com/EZPK/4X/actions/runs/47301174644/job/144932805133), [`tests-outillage`](https://github.com/EZPK/4X/actions/runs/47301174644/job/144932805217) ou, pour les tests longs (recalcul, notebooks, scénarios S4, S5, S6 et S8), [`rejeu`](https://github.com/EZPK/4X/actions/runs/47301174644/job/144932805102).

| Objectif du document de M2 | Preuve | État |
| :-- | :-- | :-- |
| 1. Événements en segments Parquet | `tests/server/test_evenements.py` ; `test_regeneration_identique_aux_segments_d_origine` (`tests/tools/test_segments.py`) | atteint |
| 2. DuckDB ne lit jamais un segment incomplet | `test_interruption_avant_un_renommage` (`tests/server/test_evenements.py`) ; `test_regeneration_refuse_un_dossier_verrouille`, `test_read_events_segment_illisible` et `test_run_state_segments_illisibles` (`tests/tools/test_segments.py`) ; `test_page_parties_jouees_et_regeneration` (`tests/tools/test_homepage.py`) ; scénario « Une partie plantée ne laisse aucun segment visible… » | atteint |
| 3. Chaque métrique se recalcule à partir des événements | `tests/observabilite/test_recalcul.py` ; scénario « Chaque métrique de jeu ou d'économie de la page se recalcule à partir des seuls segments de la partie générée » | atteint |
| 4. La page répond au CUJ 5 | `tests/tools/test_status.py` (économie), `test_avancement_…` (`tests/tools/test_homepage.py`), `tests/observabilite/test_notebooks.py` ; scénarios sur les statuts ; verdict du 2026-12-04 (section 4) | atteint |
| 5. Fourchettes fixées et justifiées | Technical Plan, point 6 ; `tests/tools/test_ranges.py`, `tests/observabilite/test_bornes_m1.py` ; mesures refaites (section 6) | atteint |
| 6. Date des données et bandeau des 48 h | `test_page_heure_de_construction_bandeau_et_seuil` (`tests/tools/test_homepage.py`) ; verdict du 2026-12-04 sur le bandeau | atteint |
| 7. Le panneau est un contrôle obligatoire | essai E6 (section 3) ; `protection` de `nuit.yml` (section 7) ; `tests/outillage/test_panneau.py` | atteint |
| 8. Stockage : budget mesuré et règle de conservation | Technical Plan, point 11 ; `tests/tools/test_retention.py` ; place affichée sur la page ; mesures (section 6) | atteint (mesure anticipée, section 9) |
| 9. Versions et fourchettes changées signalées | essai E7 (section 3) ; `tests/outillage/test_garde.py`, `tests/outillage/test_panneau.py` | atteint |
| 10. La construction n'écrit que dans ses dossiers | section 5 ; `tests/observabilite/test_unites_accueil.py` | atteint |
| 11. Statuts en français | `test_libelle_et_pastille_de_chaque_statut` (`tests/tools/test_homepage.py`) ; scénarios S5, S6 et S8 | atteint |
| 12. Une carte par métrique | `test_les_donnees_des_figures_sont_celles_de_compute` (`tests/tools/test_figures.py`), `test_mention_section_orange_et_verte` et `test_chaque_valeur_porte_sa_valeur_brute_et_sa_forme_lisible` (`tests/tools/test_homepage.py`) ; verdict du 2026-12-04 | atteint |
| 13. Frise des jalons, nuits et fusions | `tests/tools/test_github_status.py`, `test_frise_des_jalons`, `test_nuits_et_fusions_de_l_avancement` et `test_etats_degrades_de_l_avancement` (`tests/tools/test_homepage.py`) | atteint |
| 14. Valeurs lisibles, valeur brute dans `data-valeur` | `test_chaque_valeur_porte_sa_valeur_brute_et_sa_forme_lisible` et `test_readable_text` (`tests/tools/test_homepage.py`) ; scénario S4 | atteint |
| 15. Les textes extérieurs s'affichent comme du texte | `test_echappement_dans_la_page_et_les_figures` (`tests/tools/test_homepage.py`) | atteint |

| Élément du critère de sortie de M2 (niveau 1, §11) | Preuve | État |
| :-- | :-- | :-- |
| Le CUJ 5 passe | objectif 4 | atteint |
| Chaque chiffre de jeu ou d'économie se recalcule à partir des événements | objectif 3 | atteint |

`tests/scenarios/en_attente.txt` ne contient plus aucun scénario : S1 à S8 passent.

## 9. Écarts et réserves

1. **Mesure de place anticipée :** le document de M2 la demande après une semaine de construction. Elle a été faite le quatrième jour, avec l'accord du propriétaire (en session, le 2026-12-04), parce que le nombre de parties conservées avait déjà atteint son maximum. Cette mesure ne fait pas partie du critère de sortie de M2.
2. **Scores de mutation surévalués :** trois fichiers, remesurés depuis (section 7).
3. **`pull_request_target` :** depuis le 2026-12-02, GitHub restreint cet événement par défaut sur les dépôts publics. Le contrôle de garde ne démarrait plus, ce qui a bloqué la pull request n° 80 jusqu'au 2026-12-03. C'est un réglage du dépôt, donc du ressort du propriétaire.
4. **Écarts au texte de l'amendement 1 :** quatre détails de présentation, listés dans la description de la pull request [n° 81](https://github.com/EZPK/4X/pull/81).
5. **Docstring inexacte :** celle de `plans_vides` (`tests/core/test_observe.py`) décrit l'ancien réglage de `mutmut`. Elle sera corrigée dans une prochaine pull request de fonctionnalité.
6. **Segment illisible et page :** aucun test ne construit la page entière avec un segment illisible. Essai local du 2026-12-04, sur une copie dont `sale.parquet` a été abîmé : la page se construit et marque la partie « à régénérer » (« segments illisibles »).
7. **Page d'accueil et ADR 0010 :** la frise ne montre que les jalons M, sans J1 ni U1, jusqu'à son adaptation.

## 10. Ce qui reste à faire

Rien pour livrer M2. Les réserves 5 et 7 de la section 9 (docstring et frise) seront traitées dans de prochaines pull requests.
