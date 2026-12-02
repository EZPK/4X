# Test de compréhension (étape 6) : amendement 1 du niveau 2 de M2

*   **Cible :** `docs/designs/niveau-2-m2-observabilite.md`, commit 9f78e8f ; FeatureRange lignes 1 à 918, DetailedRange lignes 919 à 1243 ; test limité à l'amendement 1.
*   **Relecteur :** `egm-comprehension`, sans contexte, persona `agents/comprehension.md`, sans standard de document.
*   **Liste de lecture :** maquette `docs/designs/maquettes/accueil-m2.html`, `src/fourx/tools/homepage.py`, `src/fourx/tools/status.py`, `tests/scenarios/steps/steps_observabilite.py`, `tests/observabilite/aide_page.py`, `notebooks/economie.py`.
*   **Date :** 2026-12-02.

Résultat du relecteur, reproduit tel quel. Les numéros de ligne sont ceux du commit 9f78e8f.

---

J'ai lu la persona, toutes les lignes marquées par l'amendement 1 et le texte d'origine dont elles dépendent (points 4, 6, 8 et 13, et plan détaillé, points 4 et 10). J'ai aussi lu les six fichiers de la liste, plus `tests/observabilite/test_notebooks.py`, `tests/observabilite/test_recalcul.py`, `tests/scenarios/observabilite.feature` et `docs/feuille-de-route.md`. Aucun standard de document ne s'appliquait. Je n'ai modifié aucun fichier.

## Ce que propose l'amendement

Le 2026-12-01, le propriétaire a jugé la page d'accueil livrée illisible. Elle passait pourtant tous ses contrôles automatiques. L'amendement 1 change donc sa présentation, sans toucher à ce qu'elle calcule :
- **En tête :** trois tuiles. Chaque statut s'écrit en français, avec une pastille.
- **« Économie et jeu » :** une carte par métrique. Chaque carte a une question, une valeur, une figure Plotly sur les dix fenêtres de la partie générée avec la fourchette en bande, un tableau repliable des chiffres et un lien vers le notebook.
- **« Avancement du projet » :** la frise des jalons, un repère par nuit et une figure des fusions par jour.
- **« Parties jouées » :** un tableau avec une barre de longueur et un badge d'état.
- **Nombres lisibles :** séparateur de milliers, unités, tailles en Mo. La valeur brute passe dans l'attribut `data-valeur` de l'élément qui affiche le chiffre, et c'est cet attribut que lisent les tests et les scénarios.

Le travail tient en quatre pull requests (12 ter à 12 sexies) puis un essai manuel :
- **12 ter :** l'amendement et sa revue (pull request protégée).
- **12 quater :** `plotly==7.1.0` dans le groupe `notebooks` (pull request protégée).
- **12 quinquies :** l'étape S4 lit `data-valeur`, et S4 repasse en attente (pull request de scénarios).
- **12 sexies :** la nouvelle page dans `homepage.py`, plus `nights` et `milestones` dans `github.json` (pull request de fonctionnalité).
- **12 septies :** le verdict du propriétaire sur la page réelle, qui reste la vérification finale du CUJ 5.

## Le système existant, selon ce document

La construction quotidienne fait quatre choses :
- elle joue la partie générée (graine 1, 100 000 ticks) ;
- elle lit GitHub sans identifiant et écrit `github.json` ;
- elle écrit `construction.json` ;
- elle lance `python -m fourx.tools.homepage`.

Cette commande écrit un `index.html` en Python de la bibliothèque standard. Toute valeur insérée passe par `html.escape`, et les nombres s'écrivent sans séparateur. Elle exporte aussi trois notebooks marimo.

Chaque section avec statut porte `data-domaine`, `data-statut` (`green`, `orange` ou `red`) et un élément `data-cause`. Chaque valeur de `page_values` est un élément `data-cle` dont le texte est l'entier brut. Les scénarios S4, S5, S6 et S8 lisent ces attributs. Le test de recalcul compare `page_values`, et le test des notebooks compare `page_values` aux `data-cle` des notebooks. La couleur décide seule du statut affiché (« Économie et jeu : green »), et les fenêtres calculées ne sont pas tracées.

## Constats

### 🔴 Bloquant

Aucun. J'ai pu paraphraser chaque passage de l'amendement.

### 🟡 Majeur

**1. Le terme « valeur de fin » n'est pas défini et contredit la maquette (lignes 48, 111, 446, 462, 897).**
- L'objectif 12 et le point 8 bis donnent à chaque carte « sa valeur de fin ».
- Le point 8 bis (l. 462) et le risque de la l. 897 imposent qu'un seul élément porte à la fois le texte affiché et `data-valeur`. `data-valeur` est une valeur de `page_values`, donc une valeur **sur la partie entière** (`metric_values(whole)` dans `src/fourx/tools/homepage.py`).
- La maquette affiche autre chose. Pour la vitesse, elle montre 7 ‰ « sur la dernière fenêtre ». Or le point 4 définit la vitesse sur la partie entière comme l'argent sorti sur toute la partie rapporté à la masse finale, soit environ 110 ‰ avec les chiffres de la maquette. Pour la croissance, elle montre la valeur de la dernière fenêtre. Pour « émission et destruction », elle montre l'émission nette de la dernière fenêtre, alors que `page_values` porte deux totaux de partie (`issued`, `destroyed`).
- Rien ne dit non plus quel élément porte la valeur de la carte « croissance de la masse ». `money_supply_growth` n'est pas une clé de `page_values` : la valeur a-t-elle un `data-cle`, ou non ?
- Rien ne dit enfin sur quoi se juge la mention « dans la fourchette » ou « hors fourchette » d'une carte : toutes les fenêtres, ou la seule valeur affichée ?
- *Proposition :* définir « valeur de fin » au point 8 bis. Pour chaque ligne du tableau des cartes, ajouter une colonne qui dit « valeur affichée = clé de `page_values` … (partie entière) » ou « dernière fenêtre, sans `data-cle` ». Pour la carte « émission et destruction », dire qu'elle affiche deux valeurs. Préciser que la mention vaut « hors fourchette » dès qu'une fenêtre sort, comme la règle de l'orange. Signaler l'écart avec la maquette.

**2. Le document ne dit pas qui l'emporte entre la maquette et le texte (lignes 9, 89, 408).**
- « La page suit la maquette validée » et « sous la forme de la maquette validée » font de la maquette une référence. Elle diverge pourtant du texte sur plusieurs points :

| Sujet | Maquette | Texte de l'amendement |
| :-- | :-- | :-- |
| libellés de statut | « Bonne santé », « Contrôles au vert » | « Bon », « À surveiller », « En échec » |
| frise des jalons | M0 à M5 | M0 à M6 (M6 existe dans `docs/feuille-de-route.md`) |
| carte « écart entre la destruction et les taxes » | absente | présente |
| repères de nuit | deux états | trois états (réussi, échoué, aucun passage) |
| tableau des parties jouées | aucune colonne de métriques | six métriques |
| badge des parties à anciennes règles | « anciennes règles » | « régénération impossible » |
| couleurs des séries | `#257de0`, `#f47230` | `#2f84e4`, `#ee6b2a` |

- La règle de préséance de l'en-tête (l. 14) ne porte que sur les passages du document, pas sur la maquette.
- *Proposition :* écrire au point 8 bis que le texte l'emporte sur la maquette. Celle-ci ne fixe que la disposition et l'allure générale. Lister les écarts voulus ci-dessus.

**3. L'emplacement de `data-cause` et du statut dans la section n'est pas précisé (lignes 108, 445-446, 459).**
- L'objectif 11 veut que chaque section affiche sa pastille et son mot « à côté de sa phrase de cause ».
- Le point 8 bis met la pastille, le libellé et la cause dans les tuiles. Il précise que les tuiles ne portent pas `data-domaine`, mais il ne dit rien de `data-cause`.
- Or les étapes refusent un `data-cause` hors de l'élément d'un domaine (`tests/scenarios/steps/steps_observabilite.py`, l. 156). Une tuile qui le porterait ferait donc échouer S5, S6 et S8.
- La description des sections « économie et jeu » et « avancement » (l. 446, 459) ne mentionne ni l'en-tête de statut, ni l'élément `data-cause`, ni la commande de relance du point 8. La maquette ne met que la pastille dans le `<h2>`, sans cause.
- *Proposition :* ajouter au point 8 bis une ligne par section avec statut. L'élément de la section porte `data-domaine` et `data-statut`. Son titre porte la pastille et le libellé, suivis d'un élément `data-cause` et de la commande de relance si la section n'est pas verte. Les tuiles ne portent ni `data-domaine` ni `data-cause`.

**4. L'objectif 14 contredit les non-objectifs sur les nombres des causes (lignes 117 et 138).**
- L'objectif 14 dit : « Les nombres affichés portent un séparateur de milliers et leur unité ».
- Les non-objectifs ajoutés gardent pourtant les causes inchangées. Ces causes contiennent des nombres bruts, construits par `src/fourx/tools/status.py` : « … 3824217 hors de [0, 900000] » et « contrôles de nuit vieux de 49 h ».
- Une cause orange affichera donc un nombre sans séparateur, dans la tuile comme dans la section.
- *Proposition :* dire explicitement que l'objectif 14 ne s'applique pas au texte des causes, et pourquoi (les causes restent celles de `status.py`). Ou bien autoriser le formatage dans les causes, et vérifier qu'aucune sous-chaîne attendue par S5 ou S8 n'en dépend.

### 🟢 Mineur

**5. Ligne 467 : les séquences d'échappement ont disparu.** Le texte dit que Plotly « remplace `<`, `>` et `/` par des séquences `<`, `>`, `/` ». La phrase n'a plus de sens, alors que c'est elle qui explique pourquoi `</script>` est sans danger. *Proposition :* écrire `\u003c`, `\u003e` et `\u002f`, comme à la l. 908.

**6. Ligne 415 : le schéma ne dit pas d'où viennent les jalons.** Le schéma du point 8 bis donne la « feuille de route (clone) » comme entrée directe de `homepage`, et la l. 427 dit aussi que les figures lisent « github.json et la feuille de route ». Mais la ligne de commande de `homepage` (point 13, l. 549) n'a pas d'option pour la feuille de route. D'après le point 13 ajouté (l. 577) et 12 sexies (l. 1188), les jalons arrivent par `github.json`, lu par `github_status`. *Proposition :* corriger le schéma pour montrer feuille de route → `github_status` → `github.json` (champ `milestones`) → `homepage`.

**7. Ligne 427 et ligne 572 : la signature de `economy_figures` contredit la règle « aucune métrique n'est calculée deux fois ».** Le texte veut une fonction qui ne fait que lire des valeurs déjà calculées. Mais `economy_figures(run_dir)` reçoit un dossier, donc refait `compute`. *Proposition :* écrire la signature `economy_figures(metrics: Metrics, ranges: Ranges)`, ou retirer la phrase.

**8. Ligne 1188 : le classement des nuits est incomplet.** La règle dit « `failure` si une exécution de ce jour a échoué ». Elle ne dit pas où vont `timed_out` et `startup_failure`, que le point 8 compte comme des échecs, ni `cancelled` et `skipped`. *Proposition :* reprendre les listes du point 8 : `failure`, `timed_out` et `startup_failure` donnent échoué ; `success` donne réussi ; le reste, ou aucune exécution, donne `none`.

**9. Ligne 460 : « les six métriques » ne dit pas combien de colonnes a le tableau.** `page_values` porte huit clés par partie (`money_supply`, `issued`, `destroyed`, `destruction_tax_gap`, `price_index`, `velocity`, `idle_share`, `inequality`), et chacune doit avoir son élément `data-valeur`. *Proposition :* nommer les huit colonnes du tableau.

**10. Ligne 459 contre ligne 574 : la forme de la fraîcheur varie.** La fraîcheur est « affichée en heures » à la l. 459, alors que `readable` donne « heures et minutes » (« 28 h 02 », l. 1200) et que la l. 462 écrit « 28 h ». *Proposition :* garder une seule forme.

**11. Ligne 459 et ligne 577 : la correspondance entre statut d'un jalon et rendu n'est pas donnée.** Les statuts de la feuille de route sont « livré », « approuvé » et « à écrire ». Rien ne dit lequel s'affiche « fait », « en cours » ou « à venir » sur la frise. *Proposition :* une phrase de correspondance. Le jalon en cours est celui de la ligne « Jalon en cours ».

**12. Termes non définis dans l'amendement.**
- `generated_game_ranges` (l. 1192) n'est pas dans le point 13 et n'est défini nulle part dans le document. *Proposition :* une ligne au tableau des identifiants, ou un renvoi à `metric_ranges` sur la graine 1.
- `valeur_html` et `values_html` (l. 575, 1191) apparaissent pour la première fois dans l'amendement. *Proposition :* une demi-phrase sur leur forme, `<span data-cle>` avec l'entier brut en texte.
- Le « validateur de palette » (l. 432, 909) : on ne sait pas si c'est un outil du dépôt ou un outil externe. *Proposition :* le nommer, ou dire ce qu'il vérifie.

**13. Lignes 110 et 119 : S4, S5, S6 et S8 sont cités avant d'être définis.** Les objectifs 11 et 14 citent ces scénarios, qui ne sont définis qu'au plan détaillé, point 4 (l. 966-973). *Proposition :* ajouter « (plan détaillé, point 4) ».

**14. Le point 1 et l'introduction des alternatives ne sont pas à jour.**
- Les décisions Plotly et `data-valeur` sont datées au point 8 bis, mais absentes du tableau des décisions (point 1). Le tableau des amendements (l. 19) ne cite pas le point 1 parmi les passages touchés.
- L'introduction des alternatives (l. 581) annonce « chaque choix du Technical Plan, point 1 ». Elle ne mentionne ni AJ à AM, ni la façon dont ces options ont été présentées (avec ou sans recommandation).
- *Proposition :* ajouter deux lignes au point 1, marquées « Ajoutés par l'amendement 1 », et une phrase dans l'introduction des alternatives.

**15. Ligne 1171 : la configuration de mypy n'est pas traitée.** Pour DuckDB, le document vérifie la présence des annotations de types (l. 957, `py.typed`). Pour Plotly, 12 quater ne dit rien d'équivalent, alors que `homepage.py` importera `plotly`. *Proposition :* dire si Plotly 7.1.0 fournit ses types, ou si `mypy.ini` (chemin protégé) doit changer dans la même pull request.

**16. Ligne 47 : l'Overview parle d'un statut pour chacune des trois tuiles.** Elle annonce « trois tuiles, une par section, avec un statut écrit en français ». Or « parties jouées » n'a pas de statut ; d'après la l. 445, sa tuile affiche le nombre de parties. *Proposition :* « … avec un statut écrit en français pour les deux sections qui en ont un ».

## Fichiers de la revue
- `docs/designs/niveau-2-m2-observabilite.md`
- `docs/designs/maquettes/accueil-m2.html`
- `src/fourx/tools/homepage.py`
- `src/fourx/tools/status.py`
- `tests/scenarios/steps/steps_observabilite.py`
- `tests/observabilite/aide_page.py`
- `tests/observabilite/test_notebooks.py`
- `tests/observabilite/test_recalcul.py`
- `tests/scenarios/observabilite.feature`
- `docs/feuille-de-route.md`
- `notebooks/economie.py`
