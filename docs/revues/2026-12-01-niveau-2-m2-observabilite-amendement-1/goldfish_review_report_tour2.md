# Goldfish Annotated Review Report : amendement 1 du niveau 2 de M2, étape 7, tour 2

**Status: resolved** (2026-12-02) : « auto accept » du propriétaire ; les 27 corrections proposées sont appliquées ; T2-18 contesté (fait ajouté à Additional Resources) ; deux constats de style déclinés.

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (lignes 1 à 987), commit 54f6bb0. Constats de `critic_report_tour2.md`.

Bilan : 0 décision du propriétaire, 27 corrections proposées, 1 contesté, 2 déclinés.

## Corrections proposées (majeurs)

### [T2-1] [`design`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** vérifié dans `steps_observabilite.py` : `LecteurDePage` sert à l'étape commune de construction de la page, pour S4, S5, S6 et S8.
*   ***Proposed Edit:*** point 8 bis et plan, point 12 quinquies : le lecteur relève `data-valeur` sans l'exiger ; l'étape « Alors » de S4 (`cles_dans_la_page`) échoue sur une clé de `page_values` sans `data-valeur` ; S5, S6 et S8 restent verts pendant toute la séquence.

### [T2-2], [T2-3] [`design`, `structural`, `style`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** le tableau des cartes du point 8 bis fait seul foi ; il gagne les colonnes « clé de la carte » (nom des clés par fenêtre et de la figure), « mention de fourchette » et « tableau par fenêtre ». Clés : `money_supply`, `money_supply_growth`, `issued_ore_sale` et `destroyed_sale_tax` (carte « émission et destruction », deux séries ; figure `figure-economie-issued_destroyed`), `destruction_tax_gap`, `velocity`, `inequality`, `idle_share`, `price_index` ; figure des fusions `figure-avancement-merged`. `readable_text` prend l'unité du troisième segment d'une clé à quatre segments. Cas mixte de l'indice : la courbe a des trous aux fenêtres non mesurables, la mention ne porte que sur les fenêtres mesurables, et la carte n'est « non mesurable » que si toutes les fenêtres le sont. L'objectif 12 renvoie au tableau.

### [T2-4] [`design`, `structural`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** `status.py` gagne `windows_out_of_range(metrics, ranges) -> dict[str, tuple[str, ...]]` (par clé de fourchette, les fenêtres hors fourchette, écrites « 10001-20000 » comme dans la cause) ; `hors_fourchette` l'appelle et garde exactement sa cause ; la mention s'en sert. Test : section verte → aucune mention hors fourchette ; orange → au moins une ; rouge → rien d'imposé. Point 13 et plan, point 12 sexies.

### [T2-5] [`design`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** puce « États dégradés » au point 8 bis : le nom et la date de la partie générée montrée sont toujours écrits en tête de la section ; sans métriques, un bloc « aucune métrique : <cause> » remplace les cartes ; GitHub illisible : la figure des fusions et les pull requests ouvertes sont remplacées par « données GitHub illisibles » ; `nights` vide sans erreur : « nuits inconnues ». Le premier verdict du point 12 sexies couvre aussi une partie générée incomplète.

### [T2-6] [`design`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** `nights` couvre le jour local de `read_at` et les six jours précédents ; pour le jour de `read_at`, sans exécution terminée, l'état est « pas encore passée » (`pending`), neutre ; une nuit dont les exécutions ont toutes été annulées ou sautées est « aucun passage abouti » (`none`). Ligne de risque et test mis en cohérence.

### [T2-7] [`design`, `style`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** bandeau : « Données de plus de 48 h : la construction quotidienne n'a pas tourné, ou a échoué. Lancez `systemctl --user start fourx-accueil.service` ; en cas d'échec, `journalctl --user -u fourx-accueil.service` en donne la cause. »

### [T2-8], [T2-9], [T2-10] [`structural`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** cinquième remplacement au point 8 (fenêtre des fusions) et phrase dans la précision du CUJ 5 ; marque retirée de la cellule `merged` ; Overview et non-objectif : métriques, statuts et fourchettes inchangés, `github.json` gagne `nights` et `milestones` et la fenêtre des fusions devient calendaire ; renvoi sous la ligne `github.json` du point 13 ; AN et AO citées dans la ligne Plotly du point 1 et au point 8 bis.

### [T2-11] à [T2-14] [`style`, `structural`] - Severity: Medium
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Proposed Edit:*** « sur la partie entière » (terme du point 4) partout, et une phrase dans AP sur l'indice de prix ; titre de l'objectif 14 ; objectif 15 et intertitre : « les textes qui ne sont pas écrits dans le code de la page » ; non-objectif des interactions : « le survol, les tableaux repliables, les liens et le bouton du thème ».

## Corrections proposées (mineurs)

*   **[T2-15]** `homepage` n'importe `figures` (donc Plotly) que dans la fonction qui écrit `index.html` ; les notebooks et les tests qui importent `homepage` ne chargent pas Plotly.
*   **[T2-16]** la règle de style qui recolore les figures utilise `!important`.
*   **[T2-17]** `legend.itemclick` et `legend.itemdoubleclick` à `False`.
*   **[T2-19]** les tests fixent le fuseau (Europe/Paris) ; le notebook d'avancement, inchangé, date les fusions en UTC : écart signalé, accepté.
*   **[T2-20]** si `github_status` atteint 50 pull requests fermées, la page l'écrit sous la figure (« liste tronquée ») ; ligne de risque.
*   **[T2-21]** la ligne de risque de l'alternative AP cite aussi l'émission et la destruction.
*   **[T2-22]** couvert par T2-6.
*   **[T2-23]** origine des écarts : six acceptés par le propriétaire le 2026-12-01 (« Garder les six ») ; trois états des nuits, couleurs des séries et badge abrégé proposés par l'agent de code, soumis au premier verdict du point 12 sexies.
*   **[T2-24]** « la plus récente que permet `exclude-newer` ».
*   **[T2-25]** une pull request qui touche `figures.py` ou la feuille de style de la page joint une page construite, que le propriétaire regarde avant de fusionner (risque).
*   **[T2-26]**, **[T2-27]**, **[T2-28]** « adaptée de celle du niveau 2 de M1 » ; date « 2026-12-01 ; mis à jour le 2026-12-02 » dans le tableau des amendements ; « `int ou None` ».
*   **[T2-29]** « **Ajoutés par l'amendement 1 :** » en Non-Functional Requirements (page lisible hors réseau, poids, contrastes, page identique pour les mêmes entrées) ; phrase en Open Questions (l'amendement n'ouvre aucune question) ; colonne « Passages touchés ».
*   **[T2-30]** réécritures de style, sauf les deux déclinées ci-dessous.

## Contesté

### [T2-18] [`design`] - Severity: Low
*   ***AI Suggestion:*** CONTEST
*   ***Justification:*** vérifié le 2026-12-02 avec Plotly 7.1.0 : `plotly.io.to_html(figure, full_html=False, include_plotlyjs=False, div_id=…, config={"displayModeBar": False})` n'écrit aucune adresse `http` (recherche de `https?://` dans la sortie : aucune). Le test « aucune adresse `http` » reste valable ; le fait est ajouté à Additional Resources pour que le relecteur suivant puisse le lire.

## Déclinés

*   **style-2-m8** (Non-Goals à l'infinitif) : les non-objectifs d'origine mêlent déjà les deux formes ; sans effet sur le sens.
*   **style-2-m16, langue des identifiants** : le module `homepage` mêle déjà français et anglais (`valeur_html`, `values_html`, `page_values`) ; les noms nouveaux suivent la convention du fichier qu'ils rejoignent.
