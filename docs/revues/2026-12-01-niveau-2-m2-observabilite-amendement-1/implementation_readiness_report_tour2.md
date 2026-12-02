# Étape 9 : test de préparation à l'implémentation, relecture (tour 2) : amendement 1 du niveau 2 de M2

*   **Cible :** `docs/designs/niveau-2-m2-observabilite.md`, plan détaillé, lignes 1042 à 1410 (commit 4499108) ; spécification en contexte.
*   **Relecteurs (sans contexte, en parallèle) :** **terminés** ;
    - `egm-implementation-readiness` (standard `implementation-readiness-standard.md`) : 0 bloquant, 6 majeurs, 10 mineurs ;
    - `egm-codebase-details` (même standard) : 1 bloquant, 3 majeurs, 7 mineurs ; « les points 1 à 12 bis correspondent au code ; l'essentiel des écarts est au palier 5 bis » ;
    - `egm-style` : 0 bloquant, 10 majeurs, 21 mineurs.
*   **Date :** 2026-12-02. Seule relecture permise par la revue (« max 1 re-audit ») : après résolution, la revue se conclut sans nouveau tour.
*   **Statut : resolved, sans nouvelle relecture** (limite d'une relecture atteinte) : le 2026-12-02, le propriétaire a choisi « corriger tout, puis conclure ».

## Résolution

- **Appliqués :** R9-1 à R9-8 ; R9-9 pour la ligne 1324 (renvoi au Technical Plan, point 8 bis) ; R9-10 à R9-19 ; R9-21 (« Rationale : ») ; R9-20 pour les passages de l'amendement (lignes 1287, 1301, 1322, 1327, 1328, 1339, 1340, 1352, 1357, 1364, 1367, 1373, 1379, 1380, 1409).
- **Non appliqués, hors du champ de l'amendement :** R9-9 (sauf la ligne 1324) et R9-20 pour les lignes 1045 à 1272. Ces passages sont le texte d'origine approuvé des points 1 à 12 bis, tous livrés ; les réécrire changerait du texte approuvé sans marque d'amendement. Ils ne gênent pas la mise en œuvre de l'amendement. La réexportation de `creer_pnj` reste dans `fourx/__main__.py`, qui l'utilise (ligne 55).
- **Écarts aux propositions :** R9-5 : les formes de date sont celles de la maquette (`toLocaleDateString("fr-FR")`), écrites dans un tableau au point 8 bis (« Dates »), avec `local_time` au point 13 ; R9-6 : `readable_size` met une espace insécable (U+00A0) avant « Mo » ; R9-8 (c) : l'heure du premier lancement est celle de Paris, d'après le dossier de la partie générée `20261201-084203-229402` (horodaté en UTC) ; R9-4 : la forme actuelle de la ligne d'une pull request ouverte, « #70 <titre> (ouverte depuis 3 j) », est gardée.
- **Vérifications :** arrondis et durées des exemples calculés le 2026-12-02 (103 130 226 → 103,1 ; 103 150 000 → 103,2 ; 1 234 500 000 → 1 234,5 ; 360 000 s → 100 h 00 ; 100 964 s → 28 h 02) ; jours locaux autour du 25 octobre 2026 calculés par `zoneinfo` ; termes interdits : `termes_interdits.py`, code 0.

Identifiants d'origine entre crochets (`ir` : implementation-readiness ; `cd` : codebase-details ; `st` : style). Numéros de ligne du commit 4499108.

**Vérifications de l'agent de code (2026-12-02) :** `en-attente` est un contrôle obligatoire (`.github/protection-main.json:6`) et `.github/scripts/en_attente.py:44-46` refuse un ajout sans `.feature` modifié ; `partie_a_la_main` (`tests/observabilite/aide_page.py:33-37`) n'écrit pas `invariants.jsonl`, et `economy_status` rend alors rouge (`src/fourx/tools/status.py:148-149`) ; le statut de l'avancement se lit sur `workflows[…].net_conclusion` (`status.py:198`), pas sur `nights` ; `etat()` lit le jalon même quand `error` est rempli (`src/fourx/tools/github_status.py:119`) ; la correction I9-14 du tour 1 (espace fine avant « ‰ » et autour de « h ») n'est pas dans le texte (ligne 506 : seuls les milliers et le signe moins sont fixés) ; `fourx/__main__.py` utilise encore `creer_pnj` (ligne 55), la réexportation est donc sans conséquence.

## 🔴 Bloquant

**R9-1. La pull request de scénarios 12 quinquies serait refusée par le contrôle obligatoire `en-attente`** (l. 1303-1311) [cd-B1, st-M10c].
Elle ajoute S4 à `en_attente.txt` sans modifier de `.feature` ; `en_attente.py` refuse ce cas (code 1), `test_en_attente.py::test_ajout_sans_feature_refuse` le fige, et `enforce_admins` s'applique. Retirer l'ajout ne suffit pas : S4 échouerait dans `tests`.
*Proposition :* 12 quinquies modifie aussi `tests/scenarios/observabilite.feature` : l'étape « Alors » de S4 dit que chaque métrique est dans l'attribut `data-valeur` d'un élément `data-cle` ; le texte du décorateur de `cles_dans_la_page` suit ; le titre de S4 ne change pas, l'entrée de la liste reste valide. Verification Plan (l. 1408) mis à jour. Alternative écartée : assouplir `en_attente.py` (garde-fou de M0).

## 🟡 Majeurs

**R9-2. Les recettes des pages B à E sont fausses ou absentes** (l. 1367-1372) [ir-M1, cd-M1].
Page C : rouge, pas orange (pas d'`invariants.jsonl`). Page B : une nuit `failure` dans `nights` ne change pas le statut. Pages B, D, E : ni partie de départ, ni commande.
*Proposition :* C : `partie_a_la_main`, puis `write_violations(dossier, ())`, avec `github_de_test()` et `construction_de_test()` ; B : même partie avec une violation dans `invariants.jsonl`, et un `github.json` où `workflows["nuit.yml"].net_conclusion` vaut `failure` (et la nuit du jour `failure` dans `nights`) ; D : une copie de partie générée sans `events/sale.parquet` ; E : `construire(…, now)` avec une heure de construction antérieure de 49 h. Un script hors dépôt, lancé par l'agent de code, construit B à E ; sa commande et les chemins vont dans la description.

**R9-3. La lecture de la feuille de route n'est pas tranchée** (l. 1324, 1361, 1363 ; spécification l. 642) [ir-M2, cd-M2].
Le statut de la dernière cellule est-il contrôlé ? La fixture `feuille()` écrit `| M2 | … |` : avec contrôle, `milestone` devient `None` et `test_construction.py:109` tombe, contre « sans modification ». Valeur attendue de `milestones` non donnée.
*Proposition :* « le statut n'est pas contrôlé (dernière cellule non vide, prise telle quelle) ; l'en-tête et la ligne de séparation sont ignorés » ; pour `feuille()` : `milestones == (MilestoneState(id="M2", status="…"),)`.

**R9-4. Des tests existants de `test_homepage.py` ne sont pas classés** (l. 1347) [ir-M5, cd-M3, cd-N4].
`test_fraicheur`, `test_page_construction_en_echec`, `test_page_echappe_les_titres_de_pull_request`, `test_page_sans_partie_jouee`, `test_page_sans_partie_generee`, `test_commande_echappe_aussi_dans_le_notebook_exporte` ; signature d'`index_html` non dite.
*Proposition :* classer chacun (réécrit, avec le texte attendu ; ou gardé) ; `index_html` et `test_fraicheur` gardés ; la liste des fonctions inchangées devient « `page_values` et tout ce qu'il appelle ».

**R9-5. Formats de date et d'heure non fixés ; le fuseau doit avoir une seule source** (l. 1319, 1335, 1358, 1359 ; spécification l. 515) [ir-M3].
`local_day` ne rend qu'une date ; l'heure de construction, les débuts de partie et les bulles demandent une heure de Paris.
*Proposition :* `status.py` porte aussi `local_time(moment) -> datetime`, `local_day` s'appuie dessus ; un exemple exact par usage (en-tête, date de partie, nuits, fusions, bulle), jours et mois en toutes lettres ou abrégés selon un tableau donné.

**R9-6. Formes lisibles exactes incomplètes** (l. 506, 631, 1350) [ir-M4, st-nit 1350].
La correction I9-14, adoptée au tour 1, manque au texte.
*Proposition :* à la ligne 506 et dans le test : U+202F avant « ‰ » et autour de « h » ; arrondi au plus proche (moitié vers le haut) pour `readable_size` ; « 1 234,5 Mo » au-delà de 1 000 Mo ; une durée de 100 h ou plus s'écrit « 100 h 00 » ; chaînes attendues écrites caractère par caractère dans la liste du test.

**R9-7. Des textes de présentation restent à choisir** (l. 1330-1337 ; spécification l. 474, 477, 498) [ir-M6, st-nit 1330].
Mention au pluriel, compte N des fenêtres, tuile « parties jouées », noms des séries « émission » et « destruction », libellé des fenêtres, contenu des bulles, graine ou ticks à `None`, séparateur des titres dans une bulle des fusions ; légende d'une carte à une série.
*Proposition :* « à défaut de texte dans ce document, la maquette fait foi pour : … » (liste ci-dessus), et fixer dans le texte ceux que la maquette ne couvre pas : N compte les fenêtres mesurables, « sur la fenêtre » au singulier ; « — » pour une valeur absente ; « la légende montre toujours la bande, et les séries à partir de deux ».

**R9-8. Contradictions entre le plan et la spécification** [st-M6, st-M8, st-M9, cd-N6, ir-N2, ir-N3].
(a) l. 1337 : « couvre la section » contredit l. 501, et « la frise » est ambiguë (jalons ou nuits). (b) l. 90 : « deux pages » contre cinq (A à E). (c) l. 1388 : la puce « Installation … premier lancement pendant une partie jouée » reste exigée, contre l. 1379. (d) l. 1280 : le tableau des amendements n'a pas de colonne de statut.
*Proposition :* (a) frise des jalons : affichée dès que `milestones` est rempli, même si `error` l'est ; vide : « feuille de route illisible » si `error` est nul, sinon « données GitHub illisibles » ; l. 501 complétée de même ; test du cas `milestones` vide et `milestone` rempli. (b) « sur les pages construites par la branche (A à E) ». (c) au point 13 précisé : la puce « Installation … » est remplacée par l'installation et le premier lancement du 2026-12-01 ; la construction pendant une partie jouée a été faite le 2026-12-01 (16 h 47 UTC). (d) la ligne de statut de l'en-tête passe à « amendement 1 approuvé le <date> » et la colonne Date du tableau reçoit « approuvé le <date> ».

**R9-9. Rédaction à découper ou à rattacher** [st-M1, st-M2, st-M3, st-M4, st-M5, st-M7].
l. 1150/1153 : l'émission a deux entrées de fourchette ; l. 1138 et 1128 : listes et phrases trop longues ; l. 1173 et titre du point 12 bis : la pull request de fonctionnalité annoncée n'existe pas (la réexportation de `creer_pnj` reste, sans effet) ; l. 1263-1272 : on ne voit pas ce qui dépend de « Sinon » ; l. 1324 : « comme le voulait le tour 3 de la revue ».
*Proposition :* réécritures du rapport de style (points livrés : rédaction seule, sans changer ce qui a été fait) ; l. 1324 renvoie au Technical Plan, point 8 bis.

## 🟢 Mineurs

*   **R9-10** module d'essai : `# noqa: F401` (sinon `lint` échoue), et preuve d'installation par `uv run python -c "import plotly; assert plotly.__version__ == '7.1.0'"`, puisque `mypy` passe sans Plotly avec `ignore_missing_imports` [cd-N1, ir-N8].
*   **R9-11** `warn_return_any` : les retours de `to_html` et `get_plotlyjs` passent par `str(...)` [cd-N2].
*   **R9-12** une fixture rappelle `time.tzset()` au démontage, partagée par `test_homepage` et `test_github_status` [cd-N3, ir-N1].
*   **R9-13** `test_premiere_fenetre_et_premiere_metrique_hors_fourchette` cité comme garde de l'ordre de `hors_fourchette` [cd-N5].
*   **R9-14** les tests qui passent par `construire` remplacent `homepage.exporter` par une fonction factice et ne sont pas `lent` (sinon la mutation ne les voit pas) [cd-N7, ir-N5].
*   **R9-15** le test `innerHTML` porte sur le script du projet, pas sur Plotly [ir-N6].
*   **R9-16** portée des réponses mal formées : `created_at` exigé sur toutes les exécutions lues ; `updated_at` sur le dernier élément d'une page pleine [ir-N7].
*   **R9-17** page A : lancée depuis la racine du dossier de la branche, chemins des données absolus sous le dépôt de travail [ir-N9, st-nit 1368].
*   **R9-18** bande de fourchette : une trace remplie (pour être légendée), décrite ainsi dans le test [ir-N10].
*   **R9-19** ligne d'état en tête du palier 5 bis : points 1 à 12 bis livrés (pull requests n° 59 à 74) [ir, autre point].
*   **R9-21** l. 1284-1380 : l'intitulé « Pourquoi : » est en français, entre deux intitulés anglais (« Type / Scope », « Proposed Changes ») ; le niveau 2 de M1 ne l'emploie pas. *Proposition :* « Rationale : », conformément à la convention de la ligne 11 [st-nit].
*   **R9-20** réécritures de style : l. 1045, 1047, 1048, 1071, 1112-1117, 1121, 1133, 1147, 1186, 1190, 1264, 1266, 1268, 1301, 1308-1323 (« (existant) »), 1322, 1327, 1328, 1339, 1340, 1352, 1357, 1364, 1367, 1373, 1379, 1380, 1409 ; termes frise, badge, mention de fourchette, bande ajoutés à la liste du glossaire de 12 ter [st-nits].

## Contestés

*   **[st-M10a] glossaire non mis à jour** : la mise à jour est prévue dans la pull request 12 ter (l. 1287) ; ce n'est pas un défaut du commit relu (le relecteur le note).
*   **[st-M10b] « verdict » réservé à M4** : le glossaire le marque « à fixer au niveau 2 de M4 » ; « verdict du propriétaire » est l'usage établi aux niveaux 2 de M1 et de M2 (21 occurrences dans ce document). Les occurrences isolées gagnent « du propriétaire » quand le contexte ne suffit pas (R9-20).
