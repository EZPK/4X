# Amendement 1 du niveau 2 de M2 : une page d'accueil lisible, avec des graphiques (brouillon)

*   **Author :** Thomas (thom.bruyer)
*   **Status :** Draft
*   **Date :** 2026-12-01
*   **Document amendé :** [niveau 2 de M2](../../designs/niveau-2-m2-observabilite.md) (Approved le 2026-11-30)
*   **Maquette validée :** [accueil-m2.html](../../designs/maquettes/accueil-m2.html), validée par le propriétaire le 2026-12-01 (« c'est beaucoup beaucoup mieux »)

Ce brouillon rassemble le texte de l'amendement. À la fin de la rédaction, il est reporté dans le document de M2, passage par passage, avec les marques d'amendement de la convention du niveau 2 de M1 (« (amendement 1) », « (amendement 1, réécrit) », « (amendement 1, précisé) »…), et sans renuméroter aucun passage existant. Les renvois « Technical Plan, point N » et « plan détaillé, point N » visent le document de M2.

--------------------------------------------------------------------------------

## Overview

Le 2026-12-01, le propriétaire a ouvert la page d'accueil réelle, construite par la construction quotidienne pendant une partie jouée, et a rendu son verdict : « ça ne va pas du tout, je veux des graphiques etc, ici c'est incompréhensible ». Le CUJ 5, critère de sortie de M2, n'est donc pas atteint, alors que tous les contrôles automatiques de la page passent.

Le même jour, l'agent de code a construit une maquette à partir des vrais chiffres de cette construction, et le propriétaire l'a validée. L'amendement 1 fait de cette maquette la page d'accueil de M2. Il change **la présentation** de la page, pas ce qu'elle calcule :
- en tête, trois tuiles, une par section, avec un statut écrit en français, une pastille et une phrase ;
- dans « économie et jeu », une carte par métrique : la question à laquelle elle répond, sa valeur, un graphique sur les dix fenêtres de la partie générée, avec sa fourchette en bande, et le tableau de ses chiffres ;
- dans « avancement du projet », la frise des jalons, un repère par nuit pour les contrôles de nuit, et les fusions par jour ;
- dans « parties jouées », un tableau, avec la longueur de chaque partie en barre et son état en badge. Les six métriques de chaque partie, sur la partie entière, restent affichées (Technical Plan, point 8) : la maquette les a omises, l'amendement les remet dans le tableau ;
- des tailles en Mo, un thème sombre, et le bandeau des 48 h, inchangé dans son principe.

Les règles des statuts, les fourchettes, les métriques, les notebooks, les segments, la construction quotidienne et la tâche `panneau` ne changent pas.

## The Problem

La page livrée au plan détaillé, point 10, applique la lettre du Technical Plan, point 8, et passe ses tests, ses scénarios (S4 à S8) et sa construction réelle. Le propriétaire ne la comprend pourtant pas. Ce que montre la page réelle du 2026-12-01 :

- **Des statuts écrits pour la machine.** La section s'intitule « Économie et jeu : green » : le mot affiché est la valeur interne `green`, en anglais. Le CUJ 5 du niveau 1 parle d'un statut « vert, orange ou rouge ».
- **Des chiffres sans repère.** La masse monétaire s'affiche « 3824217 », sans séparateur de milliers (le Technical Plan, point 8, l'impose), sans unité, sans dire ce qu'elle mesure ni si cette valeur est normale. La fourchette, qui décide du statut, n'apparaît nulle part sur la page.
- **Aucune évolution visible.** Les métriques sont calculées sur dix fenêtres, mais la page n'affiche que la valeur de fin de partie. Pour voir que la vitesse de circulation descend de 111 ‰ à 7 ‰, il faut ouvrir un notebook.
- **Des tailles illisibles.** « parties générées 103130226 octets ».
- **Une liste à plat.** Les parties jouées et les fusions sont des listes de texte, sans ordre visuel ni repère de longueur ou d'état.

Le Technical Plan, point 8, a fixé le contenu de la page (quels chiffres, quels statuts, quelles causes) mais pas sa lecture par un humain. Aucun objectif ne la vérifiait avant le verdict du propriétaire, qui n'arrive qu'à la fin du jalon (objectif 4, *Vérification*).

## Goals

Les objectifs 1 à 10 du document de M2 restent en vigueur. L'amendement précise l'objectif 4 et ajoute les objectifs 11 à 15.

**Objectif 4 (amendement 1, précisé).** La page répond au CUJ 5 sous la forme de la maquette validée. Chaque chiffre de jeu ou d'économie garde son lien vers le notebook qui le calcule (CUJ 5 du niveau 1). Le verdict du propriétaire sur la page réelle construite par le code de l'amendement reste la vérification finale.

11. **Chaque statut se lit en français, sans connaître le code.** Chaque section qui a un statut l'affiche par une pastille (une coche, un point d'exclamation, une croix) et un mot français, à côté de sa phrase de cause. La pastille et le mot ne remplacent pas la couleur : ils la doublent, pour qu'aucun statut ne dépende de la seule couleur. Les attributs lus par les scénarios (`data-domaine`, `data-statut` avec `green`, `orange` ou `red`, `data-cause`, `data-cle`) ne changent pas.

    *Vérification :* un test de la page, pour chacun des trois statuts de chaque section ; les scénarios S4 à S8, inchangés, passent sur la nouvelle page.
12. **Chaque métrique de la partie générée a son graphique.** Chaque métrique mesurable de la section « économie et jeu » est présentée dans une carte : son nom, la question à laquelle elle répond, sa valeur de fin, un graphique de ses valeurs sur toutes les fenêtres de la partie générée, sa fourchette quand elle en a une (bande sur le graphique, et mention « dans la fourchette » ou « hors fourchette »), et un tableau de ses chiffres par fenêtre. Une métrique non mesurable a sa carte, avec la raison, sans graphique. Le survol d'une fenêtre affiche ses chiffres.

    *Vérification :* un test qui construit la page sur une partie de test et vérifie, pour chaque métrique, que les chiffres du graphique et du tableau sont ceux de `compute` fenêtre par fenêtre ; le verdict du propriétaire.
13. **L'avancement du projet se lit d'un coup d'œil.** La section montre : la frise des jalons M0 à M6 avec leur statut lu dans `docs/feuille-de-route.md` ; un repère par nuit des sept derniers jours pour les contrôles de nuit (réussi, échoué, ou aucun passage) ; le nombre de fusions par jour des sept derniers jours, avec la liste des pull requests.

    *Vérification :* des tests sur un `github.json` et une feuille de route de test : une nuit sans passage, une nuit en échec, un jour sans fusion.
14. **Les chiffres s'écrivent pour un humain.** Les nombres affichés portent un séparateur de milliers et leur unité ; les tailles sont en Mo ; les dates et heures sont en français, à l'heure locale du portable. Les valeurs lues par `page_values` restent des entiers sans séparateur, dans les attributs `data-cle` (objectif 3).

    *Vérification :* un test de la page sur des valeurs choisies (un million, un nombre d'octets) ; le test de recalcul de l'objectif 3, inchangé, passe.
15. **Aucun texte venu de l'extérieur n'est interprété comme du HTML ou un script.** Les titres de pull request, les causes d'échec et les chemins restent affichés comme du texte, y compris quand les graphiques ou les bulles sont dessinés dans le navigateur.

    *Vérification :* le test d'échappement du plan détaillé, point 10, étendu aux données des graphiques et des bulles : un titre de pull request qui contient `</script>` et une balise, et une cause d'échec qui en contient, ne créent aucun élément dans la page.

## Non-Goals

- **Changer ce que la page calcule.** Les règles des statuts, les causes, les fourchettes, les métriques et `compute` restent ceux du document de M2. Aucune métrique nouvelle.
- **Changer les notebooks.** Ils restent la page qui montre comment un chiffre est calculé ; l'amendement ne leur ajoute pas de graphique.
- **Des graphiques pour les parties jouées.** Elles n'ont qu'un tableau ; leurs fenêtres ne sont pas tracées.
- **Des filtres, du zoom ou une page qui se met à jour seule.** La page reste un fichier statique, reconstruit chaque nuit ; le survol et le tableau des chiffres sont les seules interactions.
- **Publier la page.** Elle reste construite et lue sur le portable (niveau 1, §9bis).
- **Les règles du jeu, l'écran du client, la tâche `panneau`, la construction quotidienne.** Inchangés, sauf ce que le plan détaillé de l'amendement nomme.

## Technical Plan (Architecture)

L'amendement ajoute le point 8 bis au Technical Plan, précise les points 8 et 13, et ne touche à aucun autre point. Décisions du propriétaire du 2026-12-01 : les graphiques sont produits par une bibliothèque, **Plotly** (alternatives AJ, AK et AL) ; la valeur brute lue par les tests vit dans un attribut **`data-valeur`** (alternative AM).

### 8 (amendement 1, précisé). La page d'accueil

Le texte d'origine du point 8 reste en vigueur pour le contenu de la page : sections, métadonnées, règles des statuts et causes, commande de relance, âge de la page, place occupée, notebooks. Deux phrases sont remplacées :
- « Les nombres sont écrits sans séparateur de milliers » : les nombres *affichés* portent un séparateur et leur unité (point 8 bis) ; la valeur brute, entière et sans séparateur, est portée par l'attribut `data-valeur`.
- « la page est écrite en Python de la bibliothèque standard » : la structure de la page reste écrite en Python de la bibliothèque standard, avec `html.escape` ; les graphiques sont produits par Plotly (point 8 bis).

### 8 bis (amendement 1). La présentation de la page

**Vue d'ensemble.** La page suit la maquette validée (`docs/designs/maquettes/accueil-m2.html`). Elle reste un dossier statique, écrit par `python -m fourx.tools.homepage` pendant la construction quotidienne, et lu dans le navigateur du portable sans réseau.

```text
  segments de la partie générée ─┐
  dossiers des parties jouées ───┤        fourx.tools.homepage
  github.json ───────────────────┼──►  ┌────────────────────────────┐
  construction.json ─────────────┤     │ compute, statuts, valeurs   │  (inchangé)
  feuille de route (clone) ──────┘     │ figures Plotly (go.Figure)  │  (nouveau)
                                       │ structure HTML + html.escape│
                                       └──────────────┬─────────────┘
                                                      ▼
                         observabilite/accueil/
                           index.html      structure, tuiles, cartes, figures en <div>
                           plotly.min.js   script de Plotly, copié du paquet (≈ 4,8 Mo)
                           economie.html, parties.html, avancement.html  (notebooks, inchangés)
```

**Plotly.** La version est `plotly==7.1.0`, la seule que permet `exclude-newer = "2026-10-28"` (résolution vérifiée le 2026-12-01 ; ses dépendances sont `narwhals` 2.28.0, déjà dans `uv.lock` par marimo, et `packaging`). Elle entre dans le groupe `notebooks` de `pyproject.toml`, à côté de marimo, que `homepage` utilise déjà pour exporter les notebooks : la construction et la CI installent ce groupe par défaut (`default-groups`). Le paquet contient son script, `plotly.min.js` (4 815 814 octets dans la 7.1.0) : `homepage` l'écrit une fois dans le dossier de la page, à partir de `plotly.offline.get_plotlyjs()`, et chaque figure le référence par `include_plotlyjs="directory"`. Aucune ressource n'est chargée depuis le réseau.

**Figures.** Chaque graphique est un `plotly.graph_objects.Figure`, construit par une fonction de `homepage` qui ne fait que lire des valeurs déjà calculées (par `compute` pour l'économie, par `github.json` et la feuille de route pour l'avancement) : aucune métrique n'est calculée deux fois. La figure est insérée dans la page par `plotly.io.to_html(figure, full_html=False, include_plotlyjs="directory", div_id=<identifiant fixe>, config=…)`. L'identifiant fixe (par exemple `figure-economie-velocity`) rend la page identique d'une construction à l'autre pour les mêmes entrées. La configuration et la mise en page retirent ce que les non-objectifs excluent :
- `config` : `displayModeBar` faux (pas de barre d'outils, pas d'export), `scrollZoom` faux, `doubleClick` faux, `responsive` vrai ;
- mise en page : `dragmode` faux, axes à `fixedrange` vrai (pas de zoom), fond transparent, légende seulement quand la figure a au moins deux séries ;
- le survol d'une fenêtre (ou d'un jour) affiche ses chiffres, par `hovertemplate`.

**Couleurs.** Deux couleurs de séries, `#2f84e4` (bleu) et `#ee6b2a` (orange), validées le 2026-12-01 par le validateur de palette sur le fond clair (`#ffffff`) et le fond sombre (`#191919`) : contraste d'au moins 3:1 sur les deux fonds, séparation suffisante pour les daltonismes. La fourchette est une bande verte transparente ; une valeur hors fourchette est marquée par un symbole distinct (croix) dans la couleur d'avertissement `#fbb315`, en plus de la mention écrite. Comme les couleurs des figures valent sur les deux fonds et que leur fond est transparent, le thème sombre ne change que les couleurs de la page (CSS) ; il ne touche pas aux figures.

**Statuts en français.** Le `level` de `Status` donne le libellé et la pastille, partout où un statut s'affiche :

| `level` (`data-statut`) | libellé | pastille |
| :-- | :-- | :-- |
| `green` | Bon | ✓ sur fond vert |
| `orange` | À surveiller | ! sur fond orange |
| `red` | En échec | ✕ sur fond rouge |

**Structure de la page,** de haut en bas :
- **En-tête :** titre, heure de construction en français et à l'heure locale (balise `<time>` dont l'attribut `datetime` reste en UTC), âge de la page calculé à l'ouverture, place occupée en Mo (avec « budget dépassé » le cas échéant), bouton du thème.
- **Bandeau des 48 h :** inchangé dans sa règle (point 8) ; son texte dit quoi faire (« allumez le portable, ou lancez `systemctl --user start fourx-accueil.service` »).
- **Trois tuiles :** une par section, chacune un lien vers sa section, avec le libellé et la pastille de son statut (ou le nombre de parties pour « parties jouées », sans statut) et la phrase de cause. Les tuiles ne portent pas `data-domaine` : seul l'élément de la section le porte, car les étapes refusent un domaine en double.
- **Section « économie et jeu »** (`data-domaine="economie"`) : une carte par métrique, dans cet ordre, chacune avec son nom, sa question, sa valeur de fin, sa mention de fourchette, sa figure, un lien « comment c'est calculé » vers `economie.html` (CUJ 5), et un tableau repliable de ses chiffres par fenêtre (`<details>`) :

  | carte | figure | fourchette tracée | question affichée |
  | :-- | :-- | :-- | :-- |
  | masse monétaire | ligne | aucune | Combien d'argent existe dans le jeu, en fin de fenêtre ? |
  | croissance de la masse | barres | `money_supply_growth` | Combien d'argent la fenêtre a-t-elle ajouté ? |
  | émission et destruction | barres groupées (deux séries) | `issued_by_reason` sur l'émission | D'où vient l'argent, et où disparaît-il ? |
  | écart entre la destruction et les taxes | aucune (valeur et mention) | `destruction_tax_gap` | La destruction est-elle égale aux taxes ? |
  | vitesse de circulation | ligne | `velocity` | Quelle part de l'argent change de main pendant la fenêtre ? |
  | inégalité des portefeuilles | ligne | `inequality` | L'argent est-il réparti entre les PNJ ? |
  | part de l'argent inactif | ligne | `idle_share` | Quelle part de l'argent dort depuis plus d'une fenêtre ? |
  | indice de prix | ligne, ou carte « non mesurable » avec sa raison | `price_index` | Les prix du minerai montent-ils ou baissent-ils ? |

- **Section « avancement du projet »** (`data-domaine="avancement"`) : la frise des jalons M0 à M6 (statut de chaque ligne du tableau de `docs/feuille-de-route.md`, jalon en cours mis en avant) ; un repère par nuit des sept derniers jours (réussi, échoué, aucun passage) ; la fraîcheur des contrôles de nuit, affichée en heures ; une figure des fusions par jour sur sept jours, dont la bulle liste les pull requests du jour ; les pull requests ouvertes ; le lien vers `avancement.html`.
- **Section « parties jouées »** (sans statut) : un tableau, la plus récente en premier : date de début, ticks joués avec une barre proportionnelle au plus long, état en badge (« en cours », « à régénérer », « régénération impossible »), les six métriques sur la partie entière pour une partie complète (« — » sinon), la commande de régénération sous une partie à régénérer, et le lien vers `parties.html`.

**Valeurs affichées et valeurs lues.** Chaque valeur de `page_values` est affichée par un seul élément qui porte `data-cle` (sa clé) et `data-valeur` (l'entier brut sans séparateur, ou « non mesurable ») ; son texte est la forme lisible (« 3 824 217 », « 28 h », « 7 ‰ »). `page_values`, le test de recalcul et les étapes des scénarios lisent `data-valeur`, plus le texte. Le format lisible est produit par une seule fonction de `homepage`, testée à part.

**Textes venus de l'extérieur.** Les règles du point 8 s'appliquent aux nouvelles parties de la page :
- dans le HTML écrit par `homepage`, chaque valeur passe par `html.escape`, comme avant ;
- dans les figures, tout texte venu de l'extérieur (titre de pull request dans la bulle des fusions, par exemple) passe par `html.escape` avant d'entrer dans la figure, parce que Plotly interprète un petit sous-ensemble de HTML dans ses textes (gras, retour à la ligne, liens) ;
- Plotly écrit les données de la figure en JSON dans un élément `<script>` et y remplace `<`, `>` et `/` par des séquences `<`, `>`, `/` : un titre qui contient `</script>` ne ferme pas le script (vérifié avec Plotly 7.1.0 le 2026-12-01). Le test de l'objectif 15 le vérifie sur la page entière.

**Script de la page.** Le seul JavaScript écrit par le projet reste court et sans donnée venue de l'extérieur : l'âge de la page et le bandeau (point 8), et le bouton du thème. Il n'insère aucun texte par `innerHTML`.

**Taille.** `plotly.min.js` ajoute environ 4,8 Mo au dossier de la page, réécrit à chaque construction ; `index.html` grandit des données des figures (une dizaine de figures de dix points). C'est petit devant les 52 Mo du budget d'une partie générée (point 11), et ce n'est pas compté dans ce budget.

### 13 (amendement 1, précisé). Les identifiants fixés par M2

**Ajoutés par l'amendement 1 :**

| Identifiant | Rôle |
| :-- | :-- |
| `data-valeur` | attribut de l'élément d'une valeur de `page_values` : l'entier brut sans séparateur, ou « non mesurable » ; l'élément porte aussi `data-cle` |
| `plotly.min.js` | script de Plotly, écrit par `homepage` dans le dossier de la page |
| `homepage.economy_figures(run_dir)` | les figures de la section « économie et jeu », par clé de métrique, construites sur `compute` |
| `homepage.progress_figures(github)` | la figure des fusions par jour |
| `homepage.readable(cle, valeur)` | la forme lisible d'une valeur : séparateur de milliers, unité, heures pour la fraîcheur |
| `github.json` : `nights` | les sept dernières nuits, du plus ancien au plus récent : date locale et résultat (`success`, `failure`, `none`), tiré des 50 exécutions de `nuit.yml` que `github_status` lit déjà |
| `github.json` : `milestones` | les lignes du tableau de la feuille de route du clone : jalon et statut |

## Alternatives Considered

Les alternatives A à AI du document de M2 restent en vigueur. L'amendement ajoute AJ à AM, toutes tranchées par le propriétaire le 2026-12-01.

### Alternative AJ : dessiner les graphiques en SVG, en Python, à la construction

`homepage` aurait écrit chaque graphique en SVG avec la bibliothèque standard, et les bulles auraient été les infobulles natives du navigateur (élément SVG `<title>`).
- **Pour :** aucune dépendance ; les graphiques s'affichent sans JavaScript ; tout se teste en Python ; l'échappement reste `html.escape`.
- **Contre :** 200 à 300 lignes de code de dessin (échelles, axes, barres arrondies) à écrire et à maintenir dans le projet ; des bulles natives plus pauvres que celles de la maquette (apparition lente, style imposé par le navigateur).
- **Raison du rejet :** choix du propriétaire, qui préfère confier le dessin à une bibliothèque.

### Alternative AK : écrire les données en JSON dans la page, et les dessiner par un script sans bibliothèque

C'est la technique de la maquette : la construction écrit les chiffres en JSON, et un script de la page dessine les graphiques en SVG.
- **Pour :** le rendu et les bulles de la maquette, repris presque tels quels.
- **Contre :** les tests et la CI n'ont pas de navigateur : le dessin ne serait jamais testé, seulement les données. La sécurité reposerait sur une discipline (`textContent`, JSON protégé contre `</script>`) qu'aucun outil du dépôt ne vérifie, et le JavaScript n'a ni lint ni typage dans le projet.
- **Raison du rejet :** choix du propriétaire ; le risque d'un dessin faux non détecté jusqu'à l'ouverture de la page.

### Alternative AL : Altair (Vega-Lite) au lieu de Plotly

- **Pour :** un rendu sobre, proche de la maquette ; des bulles qui échappent le HTML par défaut.
- **Contre :** le paquet ne contient pas les trois scripts de dessin (vega, vega-lite, vega-embed). Par défaut, la page les charge depuis un CDN et ne marche plus sans réseau. Les embarquer demande une seconde dépendance, `vl-convert-python`, de plusieurs dizaines de Mo, ou une copie manuelle des scripts dans le dépôt, dont la version peut diverger de celle d'Altair.
- **Raison du rejet :** choix du propriétaire ; Plotly fournit son script dans le paquet, et la page reste lisible hors ligne sans autre dépendance.

### Alternative AM : garder la valeur brute dans un élément masqué

La page aurait gardé `<span data-cle="…" hidden>3824217</span>`, lu par les étapes, à côté d'un élément qui affiche « 3 824 217 ».
- **Pour :** les étapes protégées des scénarios ne changent pas ; pas de pull request de scénarios.
- **Contre :** chaque valeur est écrite deux fois ; une erreur qui ne toucherait que le chiffre affiché passerait les scénarios.
- **Raison du rejet :** choix du propriétaire ; avec `data-valeur`, le chiffre affiché et la valeur lue sont portés par le même élément.

## Detailed Implementation Plan

L'amendement insère les points 12 ter à 12 septies entre le point 12 bis (livré : pull requests n° 73 et 74, protection de `main` à 13 contrôles appliquée le 2026-12-01) et le point 13, qui reste le dernier. Les essais E6 et E7 du point 13 sont déjà faits (pull requests n° 75 et 76, fermées sans fusion le 2026-12-01) ; le reste du point 13 attend le point 12 septies. Une seule pull request de chaque type est ouverte à la fois (`CLAUDE.md`).

### Palier 5 bis : la page de la maquette (amendement 1)

#### 12 ter. Action : l'amendement et sa revue (pull request protégée)

*   **Type / Scope :** documents.
*   **Proposed Changes :**
    - `docs/designs/niveau-2-m2-observabilite.md` (Modify) : le texte de ce brouillon, reporté passage par passage avec les marques d'amendement ; en tête, une section « Amendements » qui reprend la convention et la légende des marques du [niveau 2 de M1](../../designs/niveau-2-m1-noyau.md) (préséance, marques, pas de renumérotation) et le tableau des amendements (numéro, date, objet, passages touchés, dossier de revue) ; statut et date mis à jour. Le statut reste Approved pour le texte d'origine ; l'amendement est marqué « proposé » jusqu'à son approbation par le propriétaire.
    - `docs/designs/maquettes/accueil-m2.html` (Create) : la maquette validée, référence visuelle de l'amendement. Elle ne contient ni graine ni donnée du monde en ligne (les graines des parties jouées n'y figurent pas, vérifié le 2026-12-01).
    - `docs/revues/2026-12-01-niveau-2-m2-observabilite-amendement-1/` (Create) : ce brouillon et les rapports de la revue EGM (étapes 5 à 9).
    - `docs/feuille-de-route.md` : inchangé ; M2 reste « approuvé ». Le propriétaire décide s'il veut le faire passer à « en revue » pendant la revue de l'amendement.
*   **Pourquoi :** le circuit des documents de niveau 2 (`CLAUDE.md`) : tout changement d'un document approuvé passe par une revue EGM et une pull request protégée, et le propriétaire approuve.

#### 12 quater. Action : la dépendance Plotly (pull request protégée)

*   **Type / Scope :** configuration des outils.
*   **Proposed Changes :**
    - `pyproject.toml` (Modify) : `plotly==7.1.0` dans le groupe `notebooks`, à côté de `marimo==0.25.2`.
    - `uv.lock` (Modify) : régénéré par `uv lock` ; seuls `plotly` 7.1.0 et ses dépendances absentes (`packaging`, si elle n'y est pas déjà) s'ajoutent ; `narwhals` reste en 2.28.0.
*   **Pourquoi :** `pyproject.toml` et `uv.lock` sont des chemins protégés ; une pull request de fonctionnalité ne peut pas les toucher. L'agent de code vérifie dans la CI de cette pull request que `uv sync --locked` installe Plotly 7.1.0, et cite le contrôle.

#### 12 quinquies. Action : les étapes lisent `data-valeur` (pull request de scénarios)

*   **Type / Scope :** définitions d'étapes, sans scénario nouveau.
*   **Proposed Changes :**
    - `tests/scenarios/steps/steps_observabilite.py` (Modify) : le lecteur de `index.html` prend la valeur d'un élément `data-cle` dans son attribut `data-valeur`, et non plus dans son texte ; un élément `data-cle` sans `data-valeur` fait échouer l'étape avec un message qui le dit. La convention de la docstring (élément d'attribut `data-cle` « dont le texte est sa valeur ») est récrite en conséquence. La lecture des statuts (`data-domaine`, `data-statut`, `data-cause`) ne change pas.
    - `tests/scenarios/en_attente.txt` (Modify) : ajoute `observabilite.feature::Chaque métrique de jeu ou d'économie de la page se recalcule à partir des seuls segments de la partie générée` (S4), qui échoue tant que la page n'écrit pas `data-valeur`, comme l'exige la CI pour un scénario en attente.
*   **Pourquoi :** décision du propriétaire (alternative AM) ; les étapes sont protégées, donc la modification passe par une pull request de scénarios, que le propriétaire lit avant de fusionner.

#### 12 sexies. Action : la nouvelle page (pull request de fonctionnalité)

*   **Type / Scope :** module `tools`, tests.
*   **Proposed Changes :**
    - `src/fourx/tools/status.py` (Modify) : `GithubState` gagne `nights` (tuple de `NightState` : `date` locale `AAAA-MM-JJ` et `result` parmi `success`, `failure`, `none`) et `milestones` (tuple de `MilestoneState` : `id`, `status`), avec des valeurs par défaut vides pour qu'un `github.json` écrit avant l'amendement se lise encore. Aucune règle de statut ne change.
    - `src/fourx/tools/github_status.py` (Modify) : à partir des 50 exécutions de `nuit.yml` déjà lues, calcule `nights` pour les sept derniers jours à l'heure locale du portable (pour chaque jour : `failure` si une exécution de ce jour a échoué, sinon `success` si une a réussi, sinon `none`) ; lit `milestones` dans le tableau de `docs/feuille-de-route.md` du clone, à côté de la ligne « Jalon en cours ». Aucun appel réseau supplémentaire.
    - `src/fourx/tools/homepage.py` (Modify) :
      - `readable(cle, valeur)` : la forme lisible d'une valeur (séparateur de milliers « espace fine insécable », unité selon la métrique, ‰, heures et minutes pour la fraîcheur, « non mesurable ») ;
      - `valeur_affichee_html(cle, valeur)` : l'élément de la page, avec `data-cle`, `data-valeur` (entier brut ou « non mesurable ») et le texte de `readable`, tous trois passés par `html.escape`. `valeur_html` et `values_html` restent inchangés : les notebooks les utilisent, et `tests/observabilite/aide_page.py`, protégé, lit leur forme d'origine ;
      - `economy_figures(run_dir)` : une `go.Figure` par carte du tableau du Technical Plan, point 8 bis, construite sur les `WindowMetrics` de `compute` et les fourchettes de `generated_game_ranges` ; points hors fourchette marqués par une croix ;
      - `progress_figures(github)` : la figure des fusions par jour sur sept jours ; les titres de pull request passent par `html.escape` avant d'entrer dans la bulle ;
      - l'écriture de `index.html` suit la structure du point 8 bis (en-tête, bandeau, tuiles, trois sections, cartes, tableaux) et le tableau des libellés de statut ; chaque figure est insérée par `plotly.io.to_html` avec un `div_id` fixe, la configuration du point 8 bis et `include_plotlyjs="directory"` ; `plotly.min.js` est écrit dans `--sortie` à partir de `plotly.offline.get_plotlyjs()` ;
      - le script de la page garde l'âge et le bandeau, ajoute le bouton du thème, et n'utilise jamais `innerHTML` ;
      - `page_values` ne change pas : les valeurs et les clés restent les mêmes.
    - `tests/tools/test_homepage.py` (Modify) :
      - libellé et pastille de chacun des trois statuts dans chaque section qui en a un (objectif 11) ;
      - chaque élément `data-cle` de `index.html` porte un `data-valeur` égal à la valeur de `page_values` ;
      - `readable` sur des valeurs choisies : 0, 999, 1 000, 3 824 217, `None`, une fraîcheur de 100 964 s (« 28 h 02 ») (objectif 14) ;
      - pour chaque carte de l'économie, les ordonnées de la figure (`to_dict()`) sont les valeurs de `compute` fenêtre par fenêtre, et la bande est la fourchette ; une partie de test qui sort d'une fourchette donne une croix et la mention « hors fourchette » (objectif 12) ;
      - échappement (objectif 15) : un titre de pull request `</script><img src=x onerror=alert(1)>` et une cause d'échec qui contient une balise ne produisent, dans `index.html`, aucune balise `img` ni aucun `</script>` en dehors des scripts attendus ;
      - deux constructions sur les mêmes entrées donnent un `index.html` identique (identifiants fixes) ;
      - `plotly.min.js` est écrit dans le dossier de sortie, et `index.html` ne référence aucune adresse `http`.
    - `tests/tools/test_github_status.py` (Modify) : `nights` sur des réponses enregistrées (une nuit réussie, une en échec, une sans passage, deux exécutions le même jour) ; `milestones` sur une feuille de route de test ; un `github.json` sans ces champs se lit encore.
    - `tests/scenarios/en_attente.txt` (Modify) : retire S4.
*   **Pourquoi :** les objectifs 11 à 15. La pull request ne touche aucun chemin protégé.

#### 12 septies. Action : la page réelle et le verdict du propriétaire

*   **Type / Scope :** essai manuel, sans pull request.
*   **Proposed Changes :** après la fusion du point 12 sexies, la construction quotidienne tourne sur `main` (ou le propriétaire la lance par `systemctl --user start fourx-accueil.service`) ; le propriétaire ouvre `observabilite/accueil/index.html` dans son navigateur, puis la même page avec une heure ancienne pour le bandeau, et rend son verdict. L'agent de code note la taille de `plotly.min.js` et d'`index.html`. Verdict et mesures vont au compte rendu de M2 (point 13).
*   **Pourquoi :** objectif 4 (amendement 1, précisé) : le verdict du propriétaire sur la page réelle est la vérification finale du CUJ 5.

#### 13 (amendement 1, précisé). Action : essais, preuves et compte rendu de M2

Le compte rendu ajoute : le verdict du 2026-12-01 sur la page d'origine, la maquette, l'amendement 1, et le verdict du point 12 septies.

### Verification Plan (amendement 1, précisé)

- **Contrôles de CI :** les 13 contrôles restent verts à chaque pull request de l'amendement.
- **Tests nouveaux :** `tests/tools/test_homepage.py` et `tests/tools/test_github_status.py` (point 12 sexies).
- **Scénarios :** S1 à S8 passent, et `tests/scenarios/en_attente.txt` est vide à la fusion du point 12 sexies.
- **Tests protégés inchangés :** `tests/observabilite/test_recalcul.py` et `test_notebooks.py` passent sans modification.
- **Manuel :** le verdict du propriétaire sur la page réelle et sur le bandeau (point 12 septies).
