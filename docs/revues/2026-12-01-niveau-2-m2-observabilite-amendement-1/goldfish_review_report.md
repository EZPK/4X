# Goldfish Annotated Review Report : amendement 1 du niveau 2 de M2, étapes 5 à 7

**Status: resolved** (2026-12-02) : le propriétaire a choisi « auto accept » ; D1 = (a) valeur sur toute la partie ; D2 = (a) thème sombre gardé (gris `#7f7f7f` dans les figures, recoloré par la feuille de style). Les 44 corrections proposées sont appliquées au document ; les 3 mineurs déclinés ne le sont pas. Les décisions D1 et D2 deviennent les alternatives AP et AQ.

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (lignes 1 à 918 pour les constats de l'étape 7 ; document entier pour ceux des étapes 5 et 6), commit 9f78e8f.

**Constats traités :** ceux de `critic_report.md` (C7-1 à C7-42, hors périmètre compris) et ceux des étapes 5 (`zoom_out_report.md`, Z) et 6 (`comprehension_report.md`, C) sans équivalent à l'étape 7 : Z-M2, Z-M4, C-3, C-4, Z-m9, Z-m11.

**Classement :** PROPOSE FIX (correction proposée), CONTEST (contesté, preuve lisible par le relecteur), ESCALATE (faits hors de portée du relecteur), DECLINE (mineur noté, non corrigé). Deux constats demandent une **décision du propriétaire** (marqués « Décision »), parce qu'ils ont plusieurs réponses défendables.

Bilan : 2 décisions du propriétaire, 44 corrections proposées, 0 contesté, 0 escaladé, 3 mineurs déclinés.

## Décisions du propriétaire

### [D1 / C7-1] [`design`, `style` ; Z-M1, C-1] - Severity: High (bloquant)
*   **Affected Scope:** l. 48, 111, 446-457, 462 (objectif 12 ; Technical Plan, point 8 bis, tableau des cartes)
*   **Discrepancy Description:** la « valeur de fin » d'une carte n'est pas définie. `page_values` (et donc `data-valeur`) donne la valeur sur la partie entière ; la maquette affiche la dernière fenêtre. Pour la vitesse : 111 ‰ sur la partie entière contre 7 ‰ sur la dernière fenêtre. La croissance n'a pas de clé ; l'émission et la destruction ont deux valeurs.
*   **Rationale:** suivre la maquette casse S4 et l'objectif 3 ; suivre `page_values` reproduit un chiffre exact mais trompeur à côté de la courbe.
*   ***AI Suggestion:*** PROPOSE FIX, avec décision du propriétaire entre deux options :
    - **(a) partie entière :** la carte affiche la valeur de `page_values`, libellée « sur toute la partie » ; la courbe donne l'évolution par fenêtre. Aucune clé nouvelle ; S4 et l'objectif 3 inchangés. Pour la vitesse, le libellé dit ce que mesure la valeur sur toute la partie (argent sorti sur toute la partie rapporté à la masse finale). La carte « croissance » affiche la masse finale, qui est la croissance cumulée, ou aucun chiffre en tête.
    - **(b) dernière fenêtre :** la carte affiche la valeur de la dernière fenêtre, comme la maquette ; `page_values` gagne une clé par métrique et par carte (`economie/<partie>/<métrique>/derniere_fenetre`), ce qui change l'objectif 3 (les clés recalculées) et la liste que S4 compare, sans changer les étapes.
*   ***Justification:*** les deux options sont défendables ; elles changent ce que voit le propriétaire et l'interface lue par les tests.
*   ***Proposed Edit:*** selon l'option choisie : colonne « chiffre en tête » ajoutée au tableau des cartes (point 8 bis), définition dans l'objectif 12, et, pour (b), clés ajoutées au point 13 et à l'objectif 3.

### [D2 / C7-8] [`design` ; Z-M5] - Severity: Medium
*   **Affected Scope:** l. 429, 432, 443 (point 8 bis, couleurs et thème)
*   **Discrepancy Description:** seules les deux couleurs de séries sont validées sur les deux fonds. Avec le modèle Plotly par défaut, le texte des axes fait environ 1,9:1 sur le fond sombre, et la grille blanche est invisible sur le fond clair.
*   **Rationale:** la phrase « le thème sombre ne touche pas aux figures » n'est vraie que si les figures fixent toutes leurs couleurs.
*   ***AI Suggestion:*** PROPOSE FIX, avec décision du propriétaire entre deux options :
    - **(a) garder le thème sombre :** modèle `template="none"`, et une couleur neutre pour le texte, la grille, les axes et les bulles, validée sur les deux fonds comme les séries ; un risque « figure illisible dans un thème ».
    - **(b) renoncer au thème sombre et au bouton :** une seule apparence (claire), le même modèle fixé, moins de JavaScript et moins de cas à valider.
*   ***Justification:*** la maquette validée a un bouton de thème ; y renoncer est un choix du propriétaire.
*   ***Proposed Edit:*** paragraphe « Couleurs » du point 8 bis, en-tête de la page, et Risks selon l'option.

## Corrections proposées

### [C7-2] [`style`, `structural`, `design` ; Z-m4, C-5] - Severity: High (bloquant)
*   **Affected Scope:** l. 467 (point 8 bis, textes venus de l'extérieur)
*   **Discrepancy Description:** les séquences `\u003c`, `\u003e`, `\u002f` ont disparu au report.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** perte de texte au report depuis le brouillon ; l'essai est dans Additional Resources.
*   ***Proposed Edit:*** « … y remplace `<`, `>` et `/` par les séquences `\u003c`, `\u003e` et `\u002f` : … (Additional Resources) ».

### [C7-3] [`design` ; Z-M1, C-1] - Severity: Medium
*   **Affected Scope:** l. 111, 446
*   **Discrepancy Description:** la mention « dans / hors fourchette » n'a pas de règle.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** « La mention vaut « hors fourchette » dès qu'une fenêtre sort de la fourchette, par la même règle que le statut orange (`hors_fourchette`) ; une croix marque chaque fenêtre en cause ; sinon « dans la fourchette sur les N fenêtres ». » Test : la mention d'une carte et le statut de la section sont cohérents.

### [C7-4] [`design` ; Z-m6, C-8] - Severity: Medium
*   **Affected Scope:** l. 114, 459, 576 ; risque l. 874
*   **Discrepancy Description:** la nuit la plus récente serait presque toujours « aucun passage » (la construction de 03 h 00, heure de Paris, passe avant `nuit.yml`) ; table des conclusions incomplète ; horodatage et état illisible non définis.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** le risque de la l. 874 décrit déjà le décalage ; la frise doit en tenir compte, sinon elle donne une fausse alerte chaque matin.
*   ***Proposed Edit:*** `nights` couvre les sept jours calendaires (heure locale) qui **précèdent** la date de `read_at` ; une nuit est datée par le jour local de `run_started_at` de ses exécutions ; « échoué » si une exécution a une conclusion de l'ensemble des échecs du point 8 (`failure`, `timed_out`, `startup_failure`), sinon « réussi » si une a `success`, sinon « aucun passage » ; si `error` n'est pas nul, `nights` est vide et la page écrit « état des nuits illisible » au lieu des repères. Ligne de risque l. 874 complétée.

### [C7-5] [`design` ; Z-M1] - Severity: Medium
*   **Affected Scope:** l. 81-83, 111-113, 446
*   **Discrepancy Description:** les chiffres par fenêtre (tableaux, figures, croissance) ne sont couverts ni par le test de l'objectif 3 ni par une vérification de la page écrite.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** chaque cellule des tableaux par fenêtre porte `data-cle="economie/<partie>/<métrique>/<premier tick>"` et `data-valeur` ; l'objectif 12 précise que ces chiffres se vérifient contre `compute`, sur `index.html` écrit (cellules) et sur les figures (`to_dict()`) ; l'objectif 3 garde `page_values` pour les valeurs de partie entière. Ces clés ne sont pas dans `page_values` : S4 ne les compare pas, mais le lecteur des étapes exige leur `data-valeur` comme pour toute clé.

### [C7-6] [`design` ; C-9] - Severity: Medium
*   **Affected Scope:** l. 50, 460
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** nommer les colonnes du tableau des parties jouées : date de début, graine, ticks joués et barre, état, puis les huit clés de `page_values` (masse monétaire, émission, destruction, écart destruction-taxes, indice de prix, vitesse, argent inactif, inégalité), chacune dans son élément `data-cle`/`data-valeur`. « Six métriques » devient « les métriques sur la partie entière (huit valeurs) ».

### [C7-7] [`design` ; Z-m1] - Severity: Medium
*   **Affected Scope:** l. 425, 427
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** une seule balise `<script src="plotly.min.js">` dans l'en-tête de la page ; chaque figure insérée avec `include_plotlyjs=False` ; test : une seule référence au script dans `index.html`.

### [C7-9] [`design` ; Z-M3, C-15] - Severity: Medium
*   **Affected Scope:** l. 425 ; plan, point 12 quater
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** vérifié le 2026-12-02 : Plotly 7.1.0 ne livre pas `py.typed` (installation d'essai, Python 3.15).
*   ***Proposed Edit:*** point 12 quater : `mypy.ini` (Modify) reçoit une section `[mypy-plotly.*]` avec `ignore_missing_imports = True`, dans la même pull request protégée ; Additional Resources note l'absence de `py.typed` ; ligne de risque.

### [C7-10] [`structural`, `design` ; C-14] - Severity: Medium
*   **Affected Scope:** Technical Plan, point 1 ; préambule des alternatives ; tableau des amendements
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** sous le tableau du point 1, « **Ajoutés par l'amendement 1 :** » deux lignes (graphiques : Plotly 7.1.0, choix du propriétaire, 2026-12-01, AJ à AL ; valeur brute : `data-valeur`, choix du propriétaire, 2026-12-01, AM) ; phrase marquée au préambule des alternatives (options présentées sans recommandation ; AN et AO ajoutées après la revue) ; passages touchés complétés (point 1, préambule, point 10, CUJ 5).

### [C7-11] [`style`, `structural`] - Severity: Medium
*   **Affected Scope:** l. 13
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** « … suivi de « bis », « ter »…, à la suite du dernier suffixe existant (8 bis ; 12 ter après le 12 bis d'origine) ».

### [C7-12] [`structural`] - Severity: Medium
*   **Affected Scope:** l. 400 (point 8 précisé)
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** ajouter aux remplacements : le texte du bandeau (« Données de plus de 48 h » devient « Données de plus de 48 h : la construction quotidienne n'a pas tourné » suivi de quoi faire ; le test qui cherche le libellé d'origine le trouve encore en tête) ; les états des parties jouées s'affichent en badge abrégé (« en cours », « à régénérer », « régénération impossible »), et le libellé complet d'origine reste écrit sous le badge.

### [C7-13] [`structural`] - Severity: Medium
*   **Affected Scope:** l. 111-113, 448-457
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** objectif 12 : « … sauf l'écart entre la destruction et les taxes, de fourchette 0 à 0, présenté par sa valeur et sa mention, sans graphique » ; la liste des écarts à la maquette (C7-23) le mentionne.

### [C7-14] [`structural`, `design`] - Severity: Medium
*   **Affected Scope:** l. 89, 446, 460, CUJ 5 (l. 163)
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** dans l'objectif 4 précisé et le point 8 bis : le nom de chaque carte est un lien vers `economie.html` ; dans le tableau des parties jouées, l'en-tête de chaque colonne de métrique est un lien vers `parties.html` ; la fraîcheur est un lien vers `avancement.html`. CUJ 5 « (amendement 1, précisé) » : « chaque métrique » s'entend avec cette granularité ; le notebook écrit les nombres sans séparateur (non-objectif : notebooks inchangés), ce que le CUJ dit (Z-m9).

### [C7-15] [`style`, `structural`] - Severity: Medium
*   **Affected Scope:** l. 88-89
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** ligne vide indentée entre le paragraphe *Vérification* de l'objectif 4 et la marque.

### [C7-16] [`structural`] - Severity: Medium
*   **Affected Scope:** l. 53
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** préfixer le paragraphe par « **(amendement 1)** ».

### [C7-17] [`structural`, `design` ; Z-m2, C-7] - Severity: Medium
*   **Affected Scope:** l. 427, 572-573
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** `economy_figures(metrics: Metrics, ranges: Ranges) -> dict[str, go.Figure]` et `progress_figure(github: GithubState) -> go.Figure` ; ces fonctions vivent dans un module à part, `tools/figures.py` (voir Z-M4).

### [C7-18] [`style`, `design` ; Z-m3] - Severity: Medium
*   **Affected Scope:** l. 462
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** « Les étapes des scénarios (S4) lisent `data-valeur`, et non plus le texte affiché ; `page_values` fournit cette valeur et ne change pas, pas plus que le test de recalcul. »

### [C7-19] [`style`, `structural` ; C-12] - Severity: Medium
*   **Affected Scope:** l. 566-577
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** en-têtes « Terme | Identifiant | Module ou fichier | Forme » ; identifiants sans préfixe ; lignes ajoutées : `NightState`, `MilestoneState`, `generated_game_ranges` (existant, `tools/status.py` : les fourchettes de `metric_ranges` sur le monde de la graine 1), la forme des `div_id` (`figure-<section>-<clé>`), la table des libellés de statut, `tools/figures.py`, les valeurs par défaut vides de `nights` et `milestones`, les clés par fenêtre (C7-5) ; `valeur_html`/`values_html` décrites (`<span data-cle>` avec l'entier brut en texte).

### [C7-20] [`style`, `design` ; C-12] - Severity: Medium
*   **Affected Scope:** l. 432, 909
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** nommer l'outil (validateur de palette du skill `dataviz` de Claude Code, hors dépôt) et ses vérifications : bande de luminance, chroma minimal, séparation sous simulation de daltonismes (ΔE ≥ 8 visé), séparation en vision normale (ΔE ≥ 15), contraste ≥ 3:1 sur le fond ; dire que la couleur d'avertissement `#fbb315` n'atteint pas 3:1 sur fond clair et qu'elle est toujours doublée par la croix et la mention écrite.

### [C7-21] [`style` ; Z-m10] - Severity: Medium
*   **Affected Scope:** l. 832-833
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** « Raison du rejet : choix du propriétaire (2026-12-01). Avec Plotly non plus, le dessin dans le navigateur n'est pas testé en CI : seules les données des figures le sont. La différence est que ce code de dessin est celui d'une bibliothèque maintenue et très utilisée, et non du code du projet sans lint ni test. »

### [C7-22] [`style`] - Severity: Medium
*   **Affected Scope:** l. 455
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** « L'argent est-il réparti également entre les PNJ ? »

### [Z-M2] [`zoom-out`] - Severity: Medium
*   **Affected Scope:** l. 893 ; plan, points 12 sexies et 12 septies
*   **Discrepancy Description:** le verdict du propriétaire arrive après la fusion, sur le seul cas vert.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** c'est la cause même de l'amendement (un verdict trop tard).
*   ***Proposed Edit:*** point 12 sexies : avant de demander la fusion, l'agent de code construit deux pages avec le code de la branche, l'une sur les données réelles du portable (après régénération d'au moins une partie jouée), l'autre sur des entrées de test orange et rouge (une valeur hors fourchette, un invariant violé, une nuit en échec) ; le propriétaire les ouvre et rend un premier verdict, noté dans la pull request ; le point 12 septies reste la confirmation sur la page de la construction réelle.

### [Z-M4] [`zoom-out`] - Severity: Medium
*   **Affected Scope:** plan, point 12 sexies
*   **Discrepancy Description:** le contrôle `mutation` échoue si le score d'un fichier modifié baisse ; les littéraux de présentation ajoutés feraient survivre des mutants.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** les figures vont dans un module nouveau, `tools/figures.py` (pas de score de base à tenir, mais un score à justifier dans la pull request) ; les textes de présentation (CSS, libellés, questions, couleurs, configuration Plotly) sont des constantes de module ; les tests vérifient aussi `layout` et la configuration des figures ; la pull request note les scores de mutation de `homepage.py` (base et branche) et de `figures.py`.

### [C-3] [`comprehension` ; C7-28] - Severity: Medium
*   **Affected Scope:** l. 108, 445-446, 459
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** au point 8 bis, pour chaque section avec statut : l'élément de la section porte `data-domaine` et `data-statut` ; son titre porte la pastille et le libellé ; suit l'élément `data-cause`, puis la commande de relance si la section n'est pas verte. Les tuiles ne portent ni `data-domaine`, ni `data-cause`, ni `data-cle` : elles répètent la cause en texte simple.

### [C-4] [`comprehension`] - Severity: Medium
*   **Affected Scope:** l. 117, 138
*   **Discrepancy Description:** les causes contiennent des nombres bruts (« 3824217 hors de [0, 900000] »), alors que l'objectif 14 veut des séparateurs.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** les causes viennent de `status.py`, que l'amendement ne change pas (non-objectif) ; S5 cherche des sous-chaînes dans les causes.
*   ***Proposed Edit:*** objectif 14 : « Le texte des causes n'est pas reformaté : il vient de `status.py`, inchangé, et les scénarios y cherchent des sous-chaînes. » Future Improvements : « causes écrites avec des nombres lisibles ».

### [Z-m11] [`zoom-out`] - Severity: Low
*   **Affected Scope:** l. 425
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** « `homepage` et `figures` importent Plotly ; seul le code de la construction les importe. Si le jeu devait un jour en dépendre, Plotly passerait dans les dépendances du jeu, comme DuckDB. »

### [C7-23] [`design` ; C-2] - Severity: Medium (C-2) / Low
*   **Affected Scope:** l. 408
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** « En cas d'écart, le texte de ce document l'emporte sur la maquette, qui fixe la disposition et l'allure générale. Écarts voulus : libellés de statut ; frise jusqu'à M6 ; carte de l'écart destruction-taxes ; trois états des nuits ; colonnes des parties jouées (graine, huit valeurs) ; badge « régénération impossible » ; couleurs des séries ; liens vers les notebooks ; chiffre en tête des cartes (D1). »

### [C7-24] [`design`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** la liste des fusions reste écrite en HTML sous la figure (`<details>`), lisible sans script.

### [C7-25] [`design`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** les sept jours de la figure des fusions sont le jour de `read_at` et les six jours précédents, à l'heure locale ; `github_status` filtre les fusions sur ces sept jours calendaires (au lieu de 7 × 24 h).

### [C7-26] [`design`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** dates françaises par une table fixe des noms de jours et de mois dans le code, sans dépendre de la locale du service ; tests à fuseau fixé.

### [C7-27] [`design` ; Z-m7] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** les textes venus de l'extérieur entrent dans les figures par `customdata`, échappés par `html.escape(texte, quote=False)`, et ne sont jamais concaténés à `hovertemplate` ; cas de test avec une apostrophe et `%{`.

### [C7-29] [`design`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** test : pour chaque élément `data-cle` de `index.html`, son texte vaut `readable(cle, data-valeur)`.

### [C7-30] [`design` ; C-10] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** fraîcheur « en heures et minutes » partout (« 28 h 02 ») ; 1 Mo = 10⁶ octets, comme `BUDGET_OCTETS`.

### [C7-31] [`design`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** graine des parties jouées dans le tableau (C7-6) ; si la feuille de route ne se lit pas, `milestones` est vide, la frise est remplacée par « feuille de route illisible », et `error` n'est pas rempli ; valeurs par défaut vides au point 13 ; légende de la bande : « la bande verte est la fourchette admise ».

### [C7-32] [`design`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** la série « émission » de la carte est l'émission de la vente de minerai (`issued_by_reason[ORE_SALE]`), la seule à avoir une fourchette ; la série « destruction » est la destruction de la taxe (`destroyed_by_reason[SALE_TAX]`) ; les totaux de partie restent les valeurs `issued` et `destroyed` de `page_values`.

### [C7-33] [`design`, `structural`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** alternatives AN (une bibliothèque qui produit un SVG statique à la construction, matplotlib : pas de survol, une dépendance lourde ; ajoutée après la revue, non présentée au propriétaire) et AO (des graphiques dans les notebooks, page gardée en texte : la page resterait celle que le propriétaire a jugée incompréhensible ; ajoutée après la revue).

### [C7-34] [`structural`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** retirer « réécrit » de la préséance (l'amendement 1 n'en a pas).

### [C7-35] [`structural`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** AJ à AM ouvertes par « **Options écartées :** » ; « choix du propriétaire (2026-12-01) » dans chaque raison du rejet.

### [C7-36] [`style`, `structural`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** « Navigateur qui bloque les scripts (graphiques) », qui complète la ligne du tableau d'origine.

### [C7-37] [`style`, `structural`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** allonger d'un `─` les bords du cadre du schéma ; corriger aussi la flèche des jalons (feuille de route → `github_status` → `github.json`, champ `milestones` → `homepage`, C-6).

### [C7-38], [C7-39], [C7-40], [C7-41] [`structural`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** renvois « (Additional Resources) » aux l. 425, 432, 467 ; maquette en lien à la l. 408 ; objectif 14 : « un entier sans séparateur, ou « non mesurable » » ; point 10 : « **Ajoutés par l'amendement 1 :** Plotly 7.1.0 dans le groupe `notebooks` ».

### [C7-42] [`style`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX pour m1, m2, m4, m5, m8, m9, m10, m11, m13, m14, m15, m16, m17, m18, m19 (en partie), m21 et « tirées » ; DECLINE pour les trois points ci-dessous.
*   ***Proposed Edit:*** réécritures du rapport de style, sauf :
    - **DECLINE m3** (l. 46, « construite pendant une partie jouée ») : le détail compte, il montre que la page a été vue dans les conditions réelles ; il est gardé, avec trois mots qui le disent ;
    - **DECLINE m6** (titres des objectifs 13 et 14) : un titre dit l'intention ; le corps et la *Vérification* sont mesurables, comme pour les objectifs d'origine ;
    - **DECLINE hors gravité** (en-tête annonçant l'amendement quatre fois ; noms anglais et français dans `homepage`) : l'en-tête suit le format du niveau 2 de M1 ; les noms suivent ceux déjà présents (`valeur_html`, `values_html`), et `readable` est renommé `readable_text`.

### [Hors périmètre] [`structural`] - Severity: Low
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** l. 1161 « une section « Amendements » » → « un paragraphe « Amendements » » ; `generated_game_ranges` défini au point 13 (C7-19).
