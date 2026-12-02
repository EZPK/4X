# Goldfish Annotated Review Report : amendement 1 du niveau 2 de M2, étape 7, tour 5

**Status: resolved** (2026-12-02) : limite de 5 tours atteinte ; le propriétaire a choisi « Corriger puis étape 8 » ; les 21 corrections proposées sont appliquées ; T5-9 contesté, avec un test renforcé.

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (lignes 1 à 1033), commit 61e1c88. Constats de `critic_report_tour5.md`.

Bilan : 0 décision du propriétaire, 21 corrections proposées, 1 contesté (avec un test renforcé).

## Corrections proposées

*   **[T5-1]** « mis à jour le 2026-12-02 pendant sa revue (étape 5 et suivantes) » aux l. 5, 9 et 19 ; même date dans `critic_report_tour4.md` et `goldfish_review_report_tour4.md`, avec une note sur l'erreur.
*   **[T5-2]** ligne `milestones` : « une ligne de tableau dont la première cellule est `M<n>` et la dernière le statut ».
*   **[T5-3]** ligne « Propositions en attente » retirée du tableau du point 1 ; Open Questions : « (amendement 1) Propositions en attente », les six, avec leur échéance (plan détaillé, point 12 sexies) ; renvoi « (proposition en attente, Open Questions) » dans chaque passage concerné (badge, couleurs, bande, quatre états, graine, dates du notebook).
*   **[T5-4]** point 8 bis, « Dates » : toutes les dates et heures affichées (heure de construction, dates des parties, nuits, fusions, bulles) passent par `ZoneInfo("Europe/Paris")`, fixé dans le code ; objectif 14 : « à l'heure de Paris » ; NFR : « fuseau fixé dans le code ».
*   **[T5-5]** `readable_text` : unités de monnaie écrites dans le libellé de la carte ou de la colonne, jamais dans le chiffre (« 3 824 217 ») ; ‰ dans le chiffre (« 7 ‰ ») ; durée tronquée à la minute (« 28 h 02 ») ; signe moins U+2212 (« −5 ») ; séparateur U+202F.
*   **[T5-6]** une nuit est datée par le jour local de `created_at` (qui ne change pas à la relance) ; son résultat est celui de la dernière tentative ; cas de test « exécution relancée un autre jour ».
*   **[T5-7]** une carte « non mesurable » garde son chiffre en tête, écrit « non mesurable », avec `data-cle` et `data-valeur`.
*   **[T5-8]** les fonctions de `homepage` qu'importent les notebooks restent inchangées ; la page a ses propres fonctions de forme française.
*   **[T5-10]** la bande est toujours légendée ; elle ne compte pas dans la règle « légende à partir de deux séries ».
*   **[T5-11]** Non-Goals : `milestone` vaut aussi `None` si la feuille de route est illisible ; frise : sans ligne « Jalon en cours », aucun jalon n'est mis en avant ; un jalon « livré » s'affiche fait, même s'il est encore désigné en cours.
*   **[T5-12]** « partout dans la page ».
*   **[T5-13]** les valeurs par fenêtre sont hors du test de l'objectif 4 et couvertes par l'objectif 12 ; la règle de la pull request qui touche `figures.py` ou la feuille de style est recopiée dans les docstrings de `figures.py` et `homepage.py` (plan, point 12 sexies).
*   **[T5-14]** « sa figure s'il y en a une ».
*   **[T5-15]** cas « un jour sans fusion » ajouté aux tests du plan.
*   **[T5-16]** une phrase : les nuits n'ont qu'un résultat par jour, et le jour de lecture y est « pas encore passé » tant que la nuit n'a pas tourné, donc pas de barre partielle à isoler.
*   **[T5-17]** préambule : « Technical Plan, point 1 » ; « la production des graphiques a cinq options écartées (AJ, AK, AL, AN, AO) ; AN et AO, ajoutées par l'agent de code après l'étape 7 de la revue, ne lui ont pas été présentées » ; raisons du rejet de AN et AO : la raison d'abord, la provenance ensuite.
*   **[T5-18]** convention : « Un palier inséré suit la même règle. L'en-tête et ce paragraphe sont modifiés sans marque, et figurent dans le tableau des amendements. »
*   **[T5-19]** en tête du tableau du point 13 : « ajoutés au tableau ; les existants sont signalés « (existant, inchangé) » » ; ligne propre pour `OutOfRange` (`tools/status.py`).
*   **[T5-20]** point 8 précisé : renvoi aux passages précisés de l'objectif 4 et du CUJ 5 pour le lien vers les notebooks.
*   **[T5-21]** sous le tableau du point 13 : l'exemple de `grandeurs.json` n'illustre que la forme ; sur la partie générée, `partie/velocity` vaut 111 et `1/issued` 462 000.
*   **[T5-22]** réécritures de style du rapport.

## Contesté

### [T5-9] [`design`] - Severity: Low
*   ***AI Suggestion:*** CONTEST, avec un test renforcé.
*   ***Justification:*** vérifié le 2026-12-02 avec Plotly 7.1.0 (environnement séparé) : la sortie de `plotly.io.to_html(…, include_plotlyjs=False, …)` ne contient ni `plotlyServerURL`, ni `plot.ly`, ni aucune adresse, sous forme simple ou échappée (`https?:` suivi de `//` ou de `\u002f\u002f`). Le test du plan cherche quand même les deux formes, pour attraper une mise à jour.
