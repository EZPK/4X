# Goldfish Annotated Review Report : amendement 1 du niveau 2 de M2, étape 7, tour 3

**Status: resolved** (2026-12-02) : « auto accept » du propriétaire ; D3 = (a) sept jours complets et le jour de lecture à part (alternative AR) ; les 21 corrections proposées sont appliquées.

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (lignes 1 à 1011), commit 08e9794. Constats de `critic_report_tour3.md`.

Bilan : 1 décision du propriétaire, 21 corrections proposées, 0 contesté, 0 décliné.

## Décision du propriétaire

### [D3 / T3-2] [`design`] - Severity: Medium
*   **Affected Scope:** l. 115, 169, 419, 490, 625 (fenêtre des fusions)
*   **Discrepancy Description:** avec une construction à 03 h, la fenêtre « jour de lecture et six jours précédents » couvre 6 jours et 3 heures, et sa dernière barre est presque toujours vide ; le propriétaire n'a vu que la maquette construite à 17 h 48.
*   ***AI Suggestion:*** PROPOSE FIX, avec décision du propriétaire entre :
    - **(a) sept jours complets, plus le jour de lecture à part :** la figure montre les sept jours complets qui précèdent le jour de lecture (J-7 à J-1), et le jour de lecture en huitième barre, distinguée et libellée « aujourd'hui, en cours » ; `merged` porte ces huit jours ;
    - **(b) revenir à la fenêtre glissante d'origine (7 × 24 h) :** aucun changement de collecte ; la figure compte par jour local, et ses jours extrêmes sont partiels (le premier commence à l'heure de lecture moins sept jours) ;
*   ***Justification:*** les deux options sont défendables ; elles changent ce que voit le propriétaire chaque matin et la collecte.
*   ***Proposed Edit:*** points 8 (cinquième passage remplacé), 8 bis (section « avancement du projet »), 13 (`merged`), CUJ 5 précisé, objectif 13, alternative AR (l'option écartée), ligne de risque.

## Corrections proposées

*   **[T3-1]** champ `merged_truncated` (booléen, défaut `false`) dans `github.json` et `GithubState`, vrai quand la réponse des pull requests fermées compte 50 éléments ; « trois champs » aux l. 53, 139 et au point 12 sexies ; ligne au point 13.
*   **[T3-3]** feuille de route illisible : fichier absent ou illisible, ou aucune ligne de tableau `| M<n> | … | <statut> |` ; `milestone` et `milestones` valent alors `None` et `()`, sans remplir `error` ; aucune exception ne sort de `github_status` pour cette lecture ; test au point 12 sexies.
*   **[T3-4]** Open Questions : « L'amendement 1 n'ouvre pas de question de conception ; quatre propositions de l'agent de code restent soumises au premier verdict du plan détaillé, point 12 sexies (Technical Plan, point 8 bis). » ; deux lignes au point 1 : écarts acceptés le 2026-12-01 ; propositions soumises au verdict.
*   **[T3-5]** « lisible » remplacé par les contrastes mesurés (au moins 3:1 ; 4,0:1 et 4,39:1) aux l. 456, 925, 941, 979, 984.
*   **[T3-6]** « après l'étape 7 de la revue » partout.
*   **[T3-7]** CUJ 5 précisé : les trois porteurs du lien nommés (nom de chaque carte, fraîcheur des contrôles de nuit, en-tête de chaque colonne de valeur des parties jouées) ; objectif 4 y renvoie.
*   **[T3-8]** objectif 13 : « le résultat des contrôles de nuit (`nuit.yml`) » ; « pas encore passé » partout ; `timed_out` expliqué.
*   **[T3-9]** l'écart des dates du notebook d'avancement (UTC) est une proposition de l'agent de code, soumise au premier verdict, ajoutée à la liste des écarts.
*   **[T3-10]** une nuit prend le résultat de sa dernière exécution terminée qui a réussi ou échoué (même règle que le résultat net du point 8) ; `pending` et `none` inchangés.
*   **[T3-11]** `windows_out_of_range(metrics, ranges) -> dict[str, tuple[OutOfRange, ...]]`, où `OutOfRange` porte `first_tick`, `last_tick`, `value`, `minimum`, `maximum`, dans l'ordre des fenêtres ; la cause et la mention s'en déduisent ; `hors_fourchette` garde exactement sa cause.
*   **[T3-12]** raisons constantes, par métrique : indice de prix, « au moins un minerai n'a jamais été vendu » ; rapports (vitesse, argent inactif, inégalité), « aucune masse monétaire ou aucun portefeuille ».
*   **[T3-13]** objectif 12 aligné sur le point 8 bis (toute carte dont aucune fenêtre n'est mesurable) ; une carte non mesurable garde son tableau par fenêtre (« non mesurable » dans chaque cellule).
*   **[T3-14]** bande de la carte « émission et destruction » légendée « fourchette de l'émission » ; écart ajouté à la liste.
*   **[T3-15]** hauteur des figures fixée dans les constantes de `figures` (environ 200 px, comme la maquette) ; plan, point 12 sexies.
*   **[T3-16]** thème par défaut : celui du système (`prefers-color-scheme`), choix du bouton gardé pour la seule ouverture en cours ; règles `!important` couvrant les deux thèmes ; `readable_text` : Mo à une décimale, signe moins pour une valeur négative, unités des clés par fenêtre (celles de leur métrique ; `issued_ore_sale` et `destroyed_sale_tax` en unités de monnaie) ; durée de la tâche `panneau` relevée dans la CI des points 12 quater et 12 sexies et notée.
*   **[T3-17]** préambule des alternatives : « La production des graphiques en a cinq (AJ, AK, AL, AN, AO). »
*   **[T3-18]** blocs « **Ajoutés par l'amendement 1 :** » au point 10, en Additional Resources et en Future Improvements.
*   **[T3-19]** existants signalés « (existant, inchangé) » dans la colonne Forme ; `merged` sorti du tableau « Ajoutés » et décrit par une phrase précisée sous le tableau d'origine.
*   **[T3-20]** renvois corrigés ; Verification Plan : « Tests nouveaux ou étendus », avec `test_status.py`.
*   **[T3-21]** ligne d'espaces vidée ; majuscules des en-têtes ; colonne « Figure » et colonne « Clés par fenêtre » séparées.
*   **[T3-22]** réécritures de style du rapport.
*   **[Hors périmètre]** plan, l. 1255 : « elle ne contient aucune donnée du monde en ligne ; sa seule graine est la graine publique de la partie générée (graine 1) ».
