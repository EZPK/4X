# Revue critique (étape 7), tour 1 : amendement 1 du niveau 2 de M2

*   **Cible :** `docs/designs/niveau-2-m2-observabilite.md`, FeatureRange lignes 1 à 918, commit 9f78e8f ; revue limitée à l'amendement 1 et au texte d'origine qu'il touche.
*   **Relecteurs (sans contexte, en parallèle) :**
    - `egm-design` (persona `design_critic.md`, standard `feature-spec-standard.md`) : **terminé** ; 1 bloquant, 7 majeurs, 14 mineurs ;
    - `egm-structural` (persona `structural.md`, standard `feature-spec-standard.md`) : **terminé** ; 0 bloquant, 9 majeurs, 11 mineurs (+ 2 hors périmètre) ;
    - `egm-style` (persona `style.md`) : **terminé** ; 1 bloquant, 7 majeurs, 21 mineurs.
*   **Liste de lecture :** maquette `docs/designs/maquettes/accueil-m2.html`, `src/fourx/tools/homepage.py`, `src/fourx/tools/status.py`, `tests/scenarios/steps/steps_observabilite.py`, `tests/observabilite/aide_page.py`, `notebooks/economie.py`.
*   **Date :** 2026-12-02.

Les constats des trois relecteurs sont regroupés ci-dessous quand ils portent sur le même défaut ; l'identifiant de chaque constat d'origine est donné entre crochets (`design-1-B1` : relecteur, tour, numéro). La dernière colonne de la matrice de traçabilité renvoie aussi aux constats des étapes 5 (`zoom_out_report.md`, Z) et 6 (`comprehension_report.md`, C) qui portent sur le même défaut. Les numéros de ligne sont ceux du commit 9f78e8f.

## 🔴 Bloquants

**C7-1. La « valeur de fin » d'une carte n'est pas définie, et elle contredit la maquette** (l. 48, 111, 446-457, 462) [design-1-B1, style-1-m7].
`page_values` rend les valeurs sur la partie entière, et c'est cette valeur que porte `data-valeur` ; la maquette affiche la dernière fenêtre (« 7 ‰ sur la dernière fenêtre » pour la vitesse ; 270 000 pour la croissance et pour l'émission nette). Sur les vrais chiffres, la vitesse sur la partie entière vaut 111 ‰, à côté d'une courbe qui finit à 7 ‰. La carte « croissance » n'a pas de clé dans `page_values` ; la carte « émission et destruction » a deux valeurs. Suivre la maquette casse S4 et l'objectif 3 ; suivre `page_values` reproduit l'échec de lecture que l'amendement veut corriger. *Proposition :* dire, carte par carte, quelle valeur est affichée et avec quel libellé (« sur toute la partie »), ou ajouter des clés de dernière fenêtre à `page_values` (ce qui change l'objectif 3 et S4) ; définir les valeurs des cartes « croissance » et « émission et destruction ».

**C7-2. Ligne 467 : les séquences d'échappement ont disparu** [style-1-B1, structural-1-M1, design-1-m6].
« remplace `<`, `>` et `/` par des séquences `<`, `>`, `/` » : la phrase qui porte la garantie de l'objectif 15 ne dit plus rien. *Proposition :* écrire `\u003c`, `\u003e`, `\u002f`, comme à la l. 908, avec un renvoi à Additional Resources.

## 🟡 Majeurs

**C7-3. La mention « dans / hors fourchette » n'a pas de règle** (l. 111, 446) [design-1-M1].
Les fourchettes sont par fenêtre et l'orange vient de la première fenêtre hors fourchette (`hors_fourchette`) ; une valeur sur la partie entière n'est pas bornée par la fourchette d'une fenêtre. *Proposition :* « hors fourchette » si au moins une fenêtre sort, même règle que `hors_fourchette` ; croix sur les fenêtres en cause ; test de cohérence entre mention et statut.

**C7-4. Les nuits : la plus récente sera presque toujours « aucun passage », et la table des conclusions est incomplète** (l. 114, 459, 576 ; risque l. 874) [design-1-M2].
La construction (03 h 00, Paris) passe avant `nuit.yml` (03 h 00 UTC, souvent décalé de plusieurs heures par GitHub) : fausse alerte chaque matin. `cancelled`, `timed_out`, `startup_failure`, `skipped` n'ont pas d'état ; l'horodatage qui date une nuit n'est pas choisi ; l'état quand GitHub est illisible n'est pas défini. *Proposition :* définir la nuit par rapport à `read_at` (exclure la nuit qui n'a pas pu tourner, ou un état « pas encore ») ; table complète (échecs de `ECHECS` → échoué ; `success` → réussi ; le reste → aucun passage) ; état « inconnu » si `error` n'est pas nul.

**C7-5. Les chiffres par fenêtre sortent du critère de sortie « chaque chiffre »** (l. 81-83, 111-113, 446 ; niveau 1, CUJ 5) [design-1-M3].
Environ 80 chiffres par fenêtre (tableaux `<details>`, figures, carte « croissance ») ; le test de l'objectif 3 ne compare que `page_values`, celui de l'objectif 12 compare l'objet `go.Figure`, pas la page écrite ; les tableaux ne sont vérifiés par rien. *Proposition :* des clés `data-cle`/`data-valeur` par fenêtre vérifiées contre `compute`, ou écrire que l'objectif 3 couvre ces chiffres par le test de l'objectif 12, étendu au HTML écrit.

**C7-6. « Les six métriques » des parties jouées, alors que `page_values` en porte huit** (l. 50, 460) [design-1-M4].
L'étape `cles_dans_la_page` exige chaque clé dans `index.html`. *Proposition :* nommer les colonnes ; chaque clé de `page_values` a son élément.

**C7-7. Le script de Plotly est inclus une fois par figure** (l. 425, 427) [design-1-M5].
`include_plotlyjs="directory"` écrit une balise `<script src="plotly.min.js">` dans chaque fragment : une dizaine d'exécutions de 4,8 Mo. *Proposition :* une seule balise dans l'en-tête, `include_plotlyjs=False` pour chaque figure, et un test qui compte une seule référence.

**C7-8. Les couleurs des figures (texte, grille, bulles) ne sont pas fixées pour les deux thèmes** (l. 429, 432) [design-1-M6].
Avec le modèle par défaut, le texte des axes (`#2a3f5f`) fait environ 1,9:1 sur `#191919`, et la grille blanche est invisible sur fond clair. *Proposition :* fixer le modèle (`template="none"` ou équivalent) et les couleurs de police, grille, axe et bulle, validées sur les deux fonds ; risque « figure illisible dans un thème ». (Étape 5 : ou renoncer au thème sombre.)

**C7-9. Plotly et `mypy --strict`** (l. 425) [design-1-M7].
`mypy.ini` (protégé) est en `strict` ; si Plotly ne fournit pas `py.typed`, la pull request de fonctionnalité échoue sans pouvoir corriger. *Proposition :* le vérifier au point 12 quater et, si besoin, ajouter `[mypy-plotly.*]` dans la même pull request ; ligne de risque. *Vérifié par l'agent de code le 2026-12-02 : Plotly 7.1.0 ne livre pas `py.typed`.*

**C7-10. Les décisions de l'amendement manquent au Technical Plan, point 1, et au préambule des alternatives** (l. 198-235, 581, 19) [structural-1-M2, design-1-m12].
*Proposition :* bloc « Ajoutés par l'amendement 1 » sous le tableau du point 1 (Plotly : AJ, AK, AL ; `data-valeur` : AM), phrase marquée au préambule des alternatives, et ces passages dans la ligne 19.

**C7-11. La règle de numérotation contredit celle de M1 et l'amendement lui-même** (l. 13) [style-1-M2, structural-1-M3].
« suivi de « ter », « quater »… » alors que l'amendement crée « 8 bis » et « Palier 5 bis ». *Proposition :* reprendre M1 : « suivi de « bis », « ter »…, à la suite du dernier suffixe existant ».

**C7-12. La marque « précisé » du point 8 annonce moins de remplacements qu'il n'y en a** (l. 400, 397, 387, 444, 460) [structural-1-M4].
Le texte du bandeau (« Données de plus de 48 h », vérifié par `test_homepage.py`) et les états des parties jouées (« sans segments : à régénérer »…, ramenés à trois badges) changent sans être listés. *Proposition :* lister ces remplacements, ou dire que le badge abrège le libellé d'origine, qui reste écrit.

**C7-13. L'objectif 12 dit que chaque métrique a son graphique, mais la carte de l'écart destruction-taxes n'en a pas** (l. 111-113, 448-457) [structural-1-M5].
*Proposition :* exception explicite dans l'objectif 12 ; dire au point 8 bis que cette carte s'ajoute à la maquette.

**C7-14. Le lien vers le notebook n'est pas décrit de la même façon** (l. 89, 446, 460, 163) [structural-1-M6, design-1-m12].
L'objectif 4 précisé dit « chaque chiffre garde son lien » ; le point 8 bis met un lien par carte et un seul pour toute la section « parties jouées » ; le CUJ 5 dit « chaque métrique est un lien ». *Proposition :* fixer la granularité (une carte, une ligne de partie) et l'écrire de la même façon dans l'objectif 4, le point 8 bis et, si besoin, le CUJ 5 (à ajouter aux passages touchés).

**C7-15. Ligne 89 : la marque est fondue dans le paragraphe *Vérification*** [style-1-M3, structural-1-M7].
*Proposition :* une ligne vide indentée entre les lignes 88 et 89.

**C7-16. Ligne 53 : un paragraphe ajouté n'est pas marqué** [structural-1-M8].
*Proposition :* préfixer par « (amendement 1) ».

**C7-17. `economy_figures(run_dir)` contredit « aucune métrique n'est calculée deux fois »** (l. 427, 572) [structural-1-M9, design-1-m7].
*Proposition :* `economy_figures(metrics: Metrics, ranges: Ranges) -> dict[str, go.Figure]`.

**C7-18. Ligne 462 : « lisent `data-valeur`, plus le texte » est ambigu, et faux pour `page_values`** [style-1-M1, design-1-m9].
*Proposition :* « Les étapes des scénarios (S4) lisent `data-valeur`, et non plus le texte affiché ; `page_values` fournit cette valeur ; le test de recalcul ne change pas. »

**C7-19. Le tableau ajouté au point 13 n'a pas la forme du tableau d'origine, et il est incomplet** (l. 566-577) [style-1-M4, structural-1-m11].
En-têtes « Rôle | Nom | Où | Forme » au lieu de « Terme | Identifiant | Module ou fichier | Forme » ; identifiants préfixés ; manquent `NightState`, `MilestoneState`, `generated_game_ranges`, la forme des `div_id`, la table des libellés. *Proposition :* reprendre les en-têtes, retirer le préfixe, ajouter ces lignes.

**C7-20. La validation des couleurs n'est pas mesurable, et la couleur d'avertissement n'est pas validée** (l. 432, 909) [style-1-M5, design-1-m14].
« séparation suffisante », « toutes les vérifications » ; `#fbb315` fait environ 1,8:1 sur `#ffffff`. *Proposition :* nommer les vérifications et leurs seuils ; dire que la couleur d'avertissement est doublée par la croix et la mention, sans être validée à 3:1.

**C7-21. Raison du rejet de l'alternative AK : fragment sans verbe** (l. 833) [style-1-M6].
*Proposition :* « choix du propriétaire, à cause du risque qu'un dessin faux ne soit découvert qu'à l'ouverture de la page ». (Étape 5 : préciser que, avec Plotly aussi, le dessin n'est pas testé ; la différence est que le code de dessin est celui d'une bibliothèque maintenue.)

**C7-22. La question de la carte d'inégalité ne correspond pas à la métrique** (l. 455) [style-1-M7].
*Proposition :* « L'argent est-il réparti également entre les PNJ ? »

## 🟢 Mineurs

**C7-23. Préséance maquette / texte non dite, écarts non listés** (l. 408) [design-1-m1]. Écrire que le texte prime et lister les écarts (libellés, M6, badge, colonnes, carte de l'écart, couleurs).
**C7-24. Liste des fusions seulement dans la bulle** (l. 114, 459) [design-1-m2]. Garder une liste HTML (`<details>`), lisible sans script.
**C7-25. « Sept derniers jours » : 7 × 24 h glissantes dans `github_status` contre jours calendaires dans la figure** [design-1-m3]. Définir les sept jours et aligner le filtre.
**C7-26. Dates françaises sous systemd** (l. 117) [design-1-m4]. Locale possiblement `C` : table fixe des noms de jours et de mois ; fuseau fixé dans les tests.
**C7-27. Échappement dans les bulles** (l. 466) [design-1-m5]. `html.escape(t, quote=False)` (apostrophes), titres par `customdata`, jamais concaténés à `hovertemplate` (`%{`) ; cas de test avec une apostrophe.
**C7-28. Tuiles : ni `data-cause` ni `data-cle`** (l. 445) [structural-1-m18, design-1-m8].
**C7-29. Aucun test ne vérifie que le texte affiché vaut `readable(cle, data-valeur)` dans la page** [design-1-m10].
**C7-30. Formats : fraîcheur « en heures » contre « heures et minutes » ; Mo non défini (10⁶ octets, comme `BUDGET_OCTETS`)** (l. 459, 574) [design-1-m11].
**C7-31. Compléments** [design-1-m13] : la graine des parties jouées (métadonnée d'origine) ; repli si la feuille de route ne se lit pas, sans remplir `error` ; valeurs par défaut vides de `nights` et `milestones` dans la table du point 13 ; légende de la bande verte.
**C7-32. Série « émission » non définie (total ou `ORE_SALE`) alors que la bande ne porte que sur `ORE_SALE`** [design-1-m14].
**C7-33. Alternatives manquantes** [design-1-m14, structural-1-m20] : une bibliothèque qui produit un SVG statique (matplotlib) ; des graphiques dans les notebooks, page gardée en texte.
**C7-34. La préséance cite « réécrit » sans marque pour cette forme** (l. 14) [structural-1-m10].
**C7-35. Les alternatives AJ à AM ne suivent pas le gabarit (« Options écartées », date du choix)** (l. 821-846) [structural-1-m12].
**C7-36. Le risque « Navigateur qui bloque les scripts » apparaît deux fois** (l. 885, 896) [style-1-m20, structural-1-m13].
**C7-37. Schéma décalé d'une colonne** (l. 413-417) [style-1-m12, structural-1-m14].
**C7-38. Constats datés du 2026-12-01 sans renvoi à Additional Resources** (l. 425, 432, 467) [structural-1-m15].
**C7-39. Maquette citée en chemin et non en lien** (l. 408) [structural-1-m16].
**C7-40. Forme de `data-valeur` : l'objectif 14 omet « non mesurable »** (l. 117) [structural-1-m17].
**C7-41. Point 10 (dépendances) sans Plotly** (l. 500) [structural-1-m19].
**C7-42. Style, passages de l'amendement** [style-1-m1 à m6, m8 à m11, m13 à m19, m21] :
- l. 47 : le statut attribué aux trois tuiles (« parties jouées » n'en a pas) [m1] ;
- l. 51 : le bandeau présenté comme nouveau ; le thème sombre est au choix [m2] ;
- l. 46 : « construite pendant une partie jouée », sans dire pourquoi c'est utile [m3] ;
- l. 64 : « passe … sa construction réelle » [m4] ;
- l. 108 : « doublent la couleur » → « s'ajoutent à la couleur » ; l. 110 : « de chaque section qui en a un » [m5] ;
- l. 114 et 117 : titres des objectifs 13 et 14 non mesurables [m6] ;
- l. 120 : « bulle » non définie [m8] ; « venu de l'extérieur » ne couvre pas les chemins, reprendre la règle d'origine ; « qui en contient » → « qui contient une balise » [m9] ;
- l. 139 : accord, « les pages qui montrent » [m10] ;
- l. 408 : « lu … sans réseau » → « sans accès au réseau » [m11] ;
- l. 425 : paragraphe trop chargé, à découper en puces [m13] ;
- l. 427-429 : renvoi indirect aux non-objectifs ; valeurs de code à écrire telles quelles (`displayModeBar=False`…) [m14] ;
- l. 432 : « valent sur les deux fonds » → « sont lisibles sur les deux fonds » [m15] ;
- l. 445 : « les étapes » → « les étapes des scénarios » [m16] ;
- l. 460 : « proportionnelle au plus long » → « aux ticks de la partie la plus longue » [m17] ;
- l. 469, 471 : « reste court », « C'est petit » non chiffrés [m18] ;
- l. 825, 837, 838 : appréciations subjectives dans les alternatives [m19] ;
- l. 907 : « construite sur la construction » [m21] ;
- hors gravité : l'amendement annoncé quatre fois dans l'en-tête ; mélange de noms anglais et français dans `homepage` (`readable`) ; l. 576 : « tirées ».

## Hors périmètre (plan détaillé)
- l. 1161 : « une section « Amendements » » → « un paragraphe » [structural-1-hp1].
- l. 1192 : `generated_game_ranges` n'est défini nulle part dans la spécification [structural-1-hp2].

## Matrice de traçabilité

| Constat | Gravité | Relecteurs de l'étape 7 | Étapes 5 et 6 |
| :-- | :-- | :-- | :-- |
| C7-1 valeur de fin | 🔴 | design-1-B1, style-1-m7 | Z-M1, C-1 |
| C7-2 l. 467 | 🔴 | style-1-B1, structural-1-M1, design-1-m6 | Z-m4, C-5 |
| C7-3 mention de fourchette | 🟡 | design-1-M1 | Z-M1, C-1 |
| C7-4 nuits | 🟡 | design-1-M2 | Z-m6, C-8 |
| C7-5 chiffres par fenêtre | 🟡 | design-1-M3 | Z-M1 |
| C7-6 huit métriques | 🟡 | design-1-M4 | C-9 |
| C7-7 script par figure | 🟡 | design-1-M5 | Z-m1 |
| C7-8 couleurs des figures, thème | 🟡 | design-1-M6 | Z-M5 |
| C7-9 mypy | 🟡 | design-1-M7 | Z-M3, C-15 |
| C7-10 point 1, préambule | 🟡 | structural-1-M2, design-1-m12 | C-14 |
| C7-11 numérotation | 🟡 | style-1-M2, structural-1-M3 | — |
| C7-12 remplacements du point 8 | 🟡 | structural-1-M4 | — |
| C7-13 objectif 12 et carte de l'écart | 🟡 | structural-1-M5 | — |
| C7-14 liens vers les notebooks | 🟡 | structural-1-M6, design-1-m12 | — |
| C7-15 marque l. 89 | 🟡 | style-1-M3, structural-1-M7 | — |
| C7-16 l. 53 non marquée | 🟡 | structural-1-M8 | — |
| C7-17 signature `economy_figures` | 🟡 | structural-1-M9, design-1-m7 | Z-m2, C-7 |
| C7-18 l. 462 | 🟡 | style-1-M1, design-1-m9 | Z-m3 |
| C7-19 tableau du point 13 | 🟡 | style-1-M4, structural-1-m11 | C-12 |
| C7-20 couleurs mesurables | 🟡 | style-1-M5, design-1-m14 | C-12 |
| C7-21 raison du rejet AK | 🟡 | style-1-M6 | Z-m10 |
| C7-22 question de l'inégalité | 🟡 | style-1-M7 | — |
| C7-23 préséance maquette | 🟢 | design-1-m1 | C-2 (🟡) |
| C7-24 à C7-42 | 🟢 | voir chaque constat | Z-m5, Z-m7, Z-m8, Z-m9, Z-m11, C-3 (🟡), C-4 (🟡), C-6, C-10, C-11, C-13, C-16 |
| Z-M2 verdict après fusion, cas verts seulement | 🟡 (étape 5) | — | Z-M2 |
| Z-M4 score de mutation de `homepage.py` | 🟡 (étape 5) | — | Z-M4 |

Les constats des étapes 5 et 6 sans équivalent à l'étape 7 (Z-M2, Z-M4, C-3 sur l'en-tête de statut de chaque section, C-4 sur les nombres des causes) restent ouverts et seront traités avec ceux-ci.
