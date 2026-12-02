# Revue « Zoom Out » (étape 5) : amendement 1 du niveau 2 de M2

*   **Cible :** `docs/designs/niveau-2-m2-observabilite.md`, document entier (lignes 1 à 1243), commit 9f78e8f ; revue limitée aux passages de l'amendement 1 et au texte d'origine qu'ils touchent.
*   **Relecteur :** `egm-zoom-out`, sans contexte, persona `agents/zoom_out.md`, standard `zoom-out-standard.md`.
*   **Liste de lecture :** maquette `docs/designs/maquettes/accueil-m2.html`, `src/fourx/tools/homepage.py`, `src/fourx/tools/status.py`, `tests/scenarios/steps/steps_observabilite.py`, `tests/observabilite/aide_page.py`, `notebooks/economie.py`.
*   **Date :** 2026-12-02.

Rapport du relecteur, reproduit tel quel.

---

**Périmètre.** J'ai lu les passages marqués « amendement 1 » et le texte d'origine qu'ils touchent. J'ai lu aussi la persona, le standard, la maquette `docs/designs/maquettes/accueil-m2.html` et le code concerné : `src/fourx/tools/homepage.py`, `src/fourx/tools/status.py`, `notebooks/economie.py`, `tests/scenarios/steps/steps_observabilite.py`, `tests/observabilite/aide_page.py`, `test_recalcul.py`, `test_notebooks.py`, `.github/scripts/mutation.py`, `mypy.ini`, `.github/chemins-proteges.txt`, `pyproject.toml`, `uv.lock` et `docs/feuille-de-route.md`. Tout a pu être lu : la revue est complète.

**Verdict.** Pas de constat bloquant. L'objectif est clair (le propriétaire ne comprend pas la page, une maquette est validée). L'amendement traite bien la cause : il change la présentation sans toucher au calcul. Il réutilise `compute`, `page_values`, `generated_game_ranges` et la convention `github.json` du jalon. Les alternatives AJ à AM sont honnêtement pesées. Restent cinq constats majeurs et une série de mineurs. Deux d'entre eux touchent directement la lisibilité, donc la cause même de l'amendement.

## 🟡 Majeurs

### M1. « Valeur de fin » n'est pas définie et contredit `page_values` (lignes 446, 462 ; objectif 12, ligne 111)
- **Lignes citées.** L. 446 : « chacune avec son nom, sa question, sa valeur de fin, sa mention de fourchette… ». L. 462 : « Chaque valeur de `page_values` est affichée par un seul élément qui porte `data-cle` ».
- **Le conflit.**
  - `page_values` rend les valeurs **sur la partie entière** (`metric_values(whole)` dans `homepage.py`), et c'est ce chiffre que S4 compare via `data-valeur`.
  - La maquette validée affiche au contraire la **dernière fenêtre** : « 7 ‰ sur la dernière fenêtre » pour la vitesse, et pour l'émission et la destruction « 270 000 nets sur la dernière fenêtre », un chiffre que `compute` ne calcule même pas.
  - Pour la masse, l'inégalité et l'argent inactif, les deux lectures coïncident. Pour la vitesse, elles divergent : sur les chiffres de la maquette, la vitesse sur la partie entière vaut 424 923 × 1000 // 3 824 217 = **111 ‰**. La carte afficherait donc « 111 ‰ » en gros, à côté d'une courbe qui finit à 7 ‰ et d'une bande de 0 à 200 par fenêtre. Même écart pour l'émission (4 249 140 sur la partie, 300 000 sur la dernière fenêtre).
  - La croissance de la masse n'a aucune clé dans `page_values` : son chiffre en tête de carte n'aurait ni `data-cle`, ni contrôle de recalcul.
- **Pourquoi c'est majeur.** On reproduirait la cause de l'amendement : un chiffre exact mais illisible pour le propriétaire.
- **Proposition.**
  - Pour chaque ligne du tableau des cartes (l. 448-457), dire quel chiffre est en tête. Je recommande la valeur de `page_values`, libellée « sur la partie entière ».
  - Dire que la mention de fourchette porte sur **toutes les fenêtres**, comme la règle des statuts : « dans la fourchette sur les 10 fenêtres » ou « hors fourchette sur la fenêtre N ».
  - Dire que les chiffres par fenêtre (figures, tableaux `<details>`, croissance) sont couverts par le test de l'objectif 12 (figure égale à `compute`), et non par `page_values`.

### M2. Le verdict du propriétaire arrive encore après la fusion, et sur le seul cas vert (l. 893, 1209-1213)
- **Lignes citées.** L. 893 : « verdict du propriétaire sur la page réelle (plan détaillé, point 12 septies) ». L. 1212 : « après la fusion du point 12 sexies… ».
- **Le problème.** La cause relevée par l'amendement lui-même (l. 64) est un verdict venu trop tard : « aucun objectif ne la vérifiait avant le verdict de fin de jalon ». Le plan garde ce schéma : le rendu Plotly n'est vu qu'après la fusion. De plus, la maquette ne montre que des cas qui vont bien : tout est vert, aucune valeur hors fourchette, aucune partie jouée complète (les 11 sont « en cours », « à régénérer » ou sur d'anciennes règles). Les cas qui comptent le plus pour une page de santé ne seront donc jamais validés par le propriétaire :
  - l'orange ou le rouge, avec la croix et « hors fourchette » ;
  - le tableau des parties jouées avec ses six métriques par ligne, ajouté par rapport à la maquette (l. 460) ;
  - les libellés « Bon / À surveiller / En échec », différents de ceux de la maquette (« Bonne santé », « Contrôles au vert »).
- **Proposition.** Dans la pull request du point 12 sexies, avant la fusion, joindre une page construite sur les données réelles du portable, plus une variante construite sur des entrées de test orange et rouge. Avant le verdict, régénérer au moins une partie jouée. Le point 12 septies reste la confirmation finale.

### M3. Plotly et `mypy --strict` : non vérifié, alors que `mypy.ini` est protégé (l. 425, 1167-1173)
- **Ligne citée.** L. 425 : « La version est `plotly==7.1.0`… ».
- **Le problème.** `mypy.ini` est en `strict = True`, sans aucune exception par module, et il vérifie `src` et `tests`. Pour DuckDB, le document a vérifié le marqueur `py.typed` (l. 957 : « `mypy.ini` ne change pas »). Rien de tel pour Plotly, dont les versions que je connais ne livrent pas `py.typed`. Si c'est encore le cas en 7.1.0, la pull request de fonctionnalité du point 12 sexies échouera sur `mypy`. Elle ne pourra pas le corriger, car `mypy.ini` est un chemin protégé : il faudra une pull request protégée de plus, non prévue.
- **Proposition.** Au point 12 quater, vérifier la présence de `py.typed` dans Plotly 7.1.0. S'il manque, ajouter dans la même pull request protégée une section `[mypy-plotly.*]` (`ignore_missing_imports = True`), ou isoler l'import derrière une frontière typée. Noter le résultat dans Additional Resources, comme pour DuckDB.

### M4. Le score de mutation de `homepage.py` risque de baisser (point 12 sexies, l. 1189-1196)
- **Le problème.** `.github/scripts/mutation.py` (`comparer`) fait échouer le contrôle obligatoire si le score d'un fichier modifié de `src/fourx/` passe sous celui de la base. Or le point 12 sexies ajoute à des fonctions de `homepage.py` beaucoup de littéraux de présentation : la configuration Plotly (`displayModeBar`, `scrollZoom`, `fixedrange`…), les couleurs, les libellés, le CSS. Le texte de chaque bloc pourrait être modifié sans qu'aucun test ne le voie : ces mutants survivront, puisque les tests prévus ne vérifient que les ordonnées des figures. Le document de M2 traitait ce risque pour les points 7 et 10 (l. 925) ; l'amendement l'ignore.
- **Proposition.** Le dire au point 12 sexies et choisir une parade, par exemple :
  - les constantes de présentation au niveau du module, que mutmut ne modifie pas, et des tests de `to_dict()` qui vérifient aussi `config` et `layout` ;
  - et/ou un module dédié aux figures (par exemple `tools/figures.py`), séparé de l'assemblage HTML. Cette séparation des rôles allège aussi `homepage.py`.

### M5. Le thème sombre et les couleurs des figures : un trou, ou un ajout superflu (l. 432, 443, 469)
- **Ligne citée.** L. 432 : « le thème sombre ne change que les couleurs de la page (CSS) ; il ne touche pas aux figures ».
- **Le problème.** Seules les deux couleurs de séries sont validées sur les deux fonds. Le texte des axes, les lignes de grille et les bulles font aussi partie de la figure. Avec le gabarit Plotly par défaut et un fond transparent, la grille est blanche (invisible sur fond clair) et le texte bleu-gris foncé (presque illisible sur `#191919`). Le thème sombre et son bouton doublent donc la surface à valider pour un bénéfice secondaire.
- **Proposition.** Choisir l'une des deux voies :
  - (a) fixer une couleur neutre pour le texte, la grille et les bulles, validée sur les deux fonds comme les séries (une ligne de plus en 8 bis) ;
  - (b) demander au propriétaire de renoncer au thème sombre et au bouton (une seule apparence, moins de JavaScript, moins de tests).

## 🟢 Mineurs

1. **Le script Plotly serait chargé une fois par figure (l. 425, 427, 1194).** Avec `include_plotlyjs="directory"`, chaque appel à `to_html` ajoute sa propre balise `<script src="plotly.min.js">`. Avec une dizaine de figures, le navigateur exécute une dizaine de fois 4,8 Mo de JavaScript. *Proposition :* `include_plotlyjs=False` pour toutes les figures, et une seule balise `<script src="plotly.min.js">` dans le `<head>`, écrite par `homepage`. C'est plus simple et ne dépend plus du mode `"directory"`.
2. **Le flux de données et la forme des fonctions (l. 572-573, 1192-1193).** `economy_figures(run_dir)` repartirait du dossier, donc relirait les segments et relancerait `compute`, alors que `index_html` a déjà les métriques. Cela contredit la l. 427 (« aucune métrique n'est calculée deux fois »). `progress_figures` rend un `dict` pour une seule figure : c'est une généralité spéculative. *Proposition :* `economy_figures(metrics: Metrics, ranges: Ranges)` et `progress_figure(github) -> go.Figure`. Les tests deviennent aussi plus simples, sans dossier de partie.
3. **Une phrase fausse (l. 462).** « `page_values`, le test de recalcul et les étapes des scénarios lisent `data-valeur`, plus le texte. » `page_values` calcule et ne lit aucun HTML ; `test_recalcul.py` appelle `page_values` directement. Seules les étapes de S4 lisent `index.html`. En outre, « plus le texte » peut se lire « et aussi le texte ». *Proposition :* « Les étapes des scénarios (S4) lisent `data-valeur`, et non plus le texte ; `page_values` et le test de recalcul ne changent pas. »
4. **Des séquences d'échappement perdues (l. 467).** « y remplace `<`, `>` et `/` par des séquences `<`, `>`, `/` » : les séquences ont disparu à la rédaction. *Proposition :* écrire `\u003c`, `\u003e`, `\u002f`, comme à la l. 908.
5. **Les tuiles et le lecteur des étapes (l. 445).** Le document dit que les tuiles ne portent pas `data-domaine`. Elles ne doivent pas non plus porter `data-cause`, ni `data-cle` : `LecteurDePage` échoue sur un `data-cause` hors de l'élément d'un domaine, et sur une clé en double. *Proposition :* ajouter les deux attributs à la phrase.
6. **`nights` et l'ensemble des échecs (l. 576, 1188).** « `failure` si une exécution de ce jour a échoué » : une nuit `timed_out` ou `startup_failure` apparaîtrait comme « aucun passage », alors que la règle des statuts la compte comme un échec. *Proposition :* réutiliser `ECHECS` de `status.py`.
7. **Détails d'implémentation dans le Technical Plan (8 bis, l. 425-432, 466-467).** On y trouve des drapeaux de configuration, des codes hexadécimaux, la signature d'appel de `to_html` et un `div_id` d'exemple. Le point 12 sexies les répète en partie, d'où un risque que les deux textes divergent. *Proposition :* garder en 8 bis les décisions (bibliothèque, script local et sans réseau, figures qui lisent des valeurs déjà calculées, survol pour seule interaction, règle d'échappement, sens de `data-valeur`). Renvoyer la configuration précise au point 12 sexies. Ajouter une règle : les textes venus de l'extérieur vont dans `customdata` ou `text`, jamais dans `hovertemplate`, où `%{…}` serait interprété.
8. **`packaging` est déjà dans `uv.lock`, en 26.3 (l. 1172, 908).** « ses dépendances absentes (`packaging`, si elle n'y est pas déjà) » : il suffit d'écrire que seul `plotly` s'ajoute.
9. **Deux formats pour le même chiffre (objectif 14, non-objectif l. 139).** La page affichera « 3 824 217 », et le notebook lié, inchangé, « 3824217 ». C'est voulu (`aide_page.py` est protégé), mais le propriétaire le découvrira en suivant le lien. *Proposition :* le dire dans le texte du CUJ 5 ou au point 12 septies, pour que le verdict ne soit pas surpris.
10. **La justification de l'alternative AK (l. 832-833).** Avec Plotly aussi, le dessin dans le navigateur n'est pas testé en CI : seules les données des figures le sont. La vraie différence avec AK est que ce code de dessin vient d'une bibliothèque maintenue, et non du projet. *Proposition :* reformuler la raison du rejet en ce sens.
11. **Plotly dans le groupe `notebooks` (l. 425).** `homepage`, module du paquet, va *importer* Plotly, alors que marimo n'est appelé qu'en sous-processus. Ce n'est acceptable que tant que seul le code de la construction importe `homepage`, ce qui est le cas aujourd'hui. *Proposition :* écrire cette limite en une phrase. Le précédent de DuckDB, passé aux dépendances du jeu quand le jeu en a eu besoin, donne la règle à suivre si cela change.

## Ce qui est bien
- Le calcul, les règles des statuts, `page_values` et les notebooks restent intacts : le changement est limité à la présentation (non-objectifs, l. 137-141).
- Les champs par défaut vides de `GithubState` gardent lisibles les anciens `github.json` et la fixture protégée `github_de_test`.
- La pull request de scénarios pour `data-valeur` (alternative AM) a un vrai motif : le chiffre affiché et la valeur testée sont portés par le même élément.
- Aucun appel réseau supplémentaire ; la page reste lisible hors ligne.
- La frise M0 à M6 correspond à la feuille de route (la maquette s'arrête à M5 : c'est elle qui est incomplète, pas le document).
