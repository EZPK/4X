# Revue « Zoom Out » intermédiaire (étape 8) : amendement 1 du niveau 2 de M2

*   **Cible :** `docs/designs/niveau-2-m2-observabilite.md`, document entier (lignes 1 à 1377), commit 34e51e8 ; revue centrée sur ce qu'ont ajouté l'étape 6 et les cinq tours de l'étape 7.
*   **Relecteur :** `egm-zoom-out`, sans contexte, persona `agents/zoom_out.md`, standard `zoom-out-standard.md` ; il a reçu le rapport de l'étape 5 (`zoom_out_report.md`).
*   **Date :** 2026-12-02.

Rapport du relecteur, reproduit tel quel (mise en page légèrement resserrée).

---

**Fichiers lus.** La persona et le standard ; le rapport de l'étape 5 ; la maquette ; `src/fourx/tools/homepage.py`, `status.py`, `github_status.py` ; `tests/scenarios/steps/steps_observabilite.py` ; `tests/observabilite/aide_page.py` ; `notebooks/economie.py`, `notebooks/avancement.py` ; `docs/feuille-de-route.md`, `.github/scripts/mutation.py` (`comparer`), `.github/workflows/nuit.yml` (cron `0 3 * * *`). Revue complète.

## Verdict

**Aucun constat bloquant.** Le contexte suffit pour comprendre l'objectif, et l'amendement traite la vraie cause : il ne change que la présentation, réutilise `compute`, `page_values`, `generated_game_ranges` et les statuts, n'ajoute aucun appel réseau, et fait passer un verdict du propriétaire avant la fusion.

Depuis l'étape 5, la complexité a surtout grossi à trois endroits : (1) le « jour de lecture », traité à part pour les nuits et pour les fusions ; (2) les détails de présentation écrits dans le document (couleurs, libellés, badge, colonne de graine), qui ont fait inventer les « propositions en attente » ; (3) les mesures que Plotly impose, y compris pour le thème sombre. Trois majeurs, un par point, puis huit mineurs.

## 🟡 Majeurs

### M1. Retirer le jour de lecture des nuits et des fusions : une seule fenêtre de sept jours complets (touche la décision AR)

- **Lignes :** 115, 499, 501, 643 (`pending`), 1014 et 1016 (risques), 520 (titre du notebook qui « couvre en fait huit jours »).
- **Problème :** deux fenêtres différentes sur la même section (nuits : aujourd'hui et les six jours d'avant, 7 repères ; fusions : les sept jours d'avant et aujourd'hui, 8 barres) ; le jour de lecture n'apporte presque rien (construction à 03 h 00 à Paris, `nuit.yml` à 04 h ou 05 h ; la barre du jour ne compte que minuit à 3 h) ; et ce seul choix entraîne le quatrième état `pending`, la barre distinguée, le paragraphe de justification, deux risques, une partie de la sixième proposition en attente et plusieurs cas de test.
- **Proposition :** une seule fenêtre pour les nuits, les fusions et `merged` : les sept jours complets qui précèdent le jour de lecture. On garde le cœur de AR (des jours complets) et on abandonne « le jour de lecture à part ».
- **Retire :** `pending`, la huitième barre, deux risques, des tests ; le titre du notebook redevient exact.
- **Perd :** les fusions de 00 h à 03 h n'apparaissent que le lendemain ; une nuit rattrapée plus tard dans la journée n'apparaît sur la frise que le lendemain (le statut et la fraîcheur, eux, la prennent en compte tout de suite).
- **Décision du propriétaire (AR, 2026-12-02)** : à lui présenter comme telle.

### M2. Les détails de présentation écrits dans le document créent le mécanisme des « propositions en attente »

- **Lignes :** 154-160, 436-438 et 259, 464-466, 428 et 503, 1340.
- **Problème :** comme « le texte l'emporte sur la maquette », chaque détail visuel écrit devient contractuel, et le changer après le verdict coûte une pull request protégée. Quatre des six propositions ne sont que de la présentation (graine, badge, couleurs, légende de la bande) ; la sixième (dates du notebook en UTC) est une conséquence du non-objectif « notebooks inchangés ». Le mécanisme coûte une marque dans environ sept passages, une liste tenue à trois endroits, et une contradiction apparente avec « aucune question à trancher avant l'approbation ». C'est le « Premature Detail » du standard (déjà relevé à l'étape 5, mineur 7).
- **Proposition, au choix du propriétaire :**
  - **(a)** ne garder dans le document que les décisions et exigences vérifiables (statut jamais porté par la couleur seule, `data-valeur`, fourchette en bande, survol, contraste d'au moins 3:1 comme exigence, trois états des nuits), et laisser couleurs, libellés de légende et de badge et colonnes en plus au verdict du point 12 sexies, notés dans la pull request ; mesures de couleur dans Additional Resources sans valeur de règle, valeurs dans les constantes de `figures.py` ;
  - **(b)** faire trancher les propositions par le propriétaire à l'approbation de l'amendement (des oui ou non).
- **Retire :** la section « Propositions en attente », les marques, la clause de pull request protégée de correction, la liste tenue à trois endroits.
- **Perd :** (a) la trace écrite des couleurs dans le document, remplacée par celle du verdict ; (b) le jugement des couleurs sur une page construite.

### M3. Plotly coûte beaucoup plus que ce qui a été pesé le 2026-12-01 : présenter de nouveau AJ face à Plotly (touche AJ, et ce que coûte AQ)

- **Lignes :** 896, 455-461, 466, 517-518, 1009-1012, 1017, 1298, 1315, 1319, 1335, 1337.
- **Mesures que Plotly impose, ajoutées au fil des tours :** (1) une pull request protégée de plus, avec une exception dans `mypy.ini` ; (2) un import paresseux dans `homepage`, et son test ; (3) `plotly.min.js`, 4,8 Mo réécrits chaque nuit ; (4) huit réglages pour désactiver les interactions de Plotly ; (5) la règle `customdata` + `html.escape(quote=False)` + jamais dans `hovertemplate` ; (6) la vérification de l'échappement JSON de `</script>` et le test d'absence d'adresse ; (7) une feuille de style `!important` qui recolore des éléments internes de Plotly selon le thème ; (8) les risques des l. 1009, 1011, 1012 ; (9) une règle durable (l. 1017) : toute pull request qui touche `figures.py` ou le style joint une page construite, parce que le rendu n'est pas testable ; (10) un écart accepté à la maquette validée, le « rendu des figures par Plotly ». Ce dernier point est paradoxal : la bibliothèque choisie éloigne la page de la maquette validée.
- **Ce qu'offre AJ (SVG écrit en Python à la construction) :** aucune dépendance, aucune pull request protégée, aucune exception `mypy`, pas de 4,8 Mo ; un SVG inséré dans la page suit les variables CSS du thème, comme dans la maquette (les mesures 7 et 8 disparaissent) ; un rendu testable en Python, puisque la géométrie est dans le SVG produit (la règle durable peut s'alléger) ; pas de JavaScript de dessin, donc des graphiques même sans script ; `html.escape` comme partout ailleurs.
- **Ce qu'on perd avec AJ :** la bulle stylée de la maquette, remplacée par l'infobulle native de `<title>` (même texte, avec un délai et le style du navigateur) ; 200 à 300 lignes de dessin à écrire et à maintenir, dont les modifications suivantes devront garder leur score de mutation.
- **Proposition :** ce n'est pas au relecteur de trancher. Le choix du 2026-12-01 a été fait sans connaître la moitié de cette liste : le présenter de nouveau au propriétaire avant l'approbation, comme le réexamen de sa décision.

## 🟢 Mineurs

1. **La recoloration `!important` des figures fait double emploi** (l. 466, 1011, 1319), si Plotly reste : le gris `#7f7f7f` garde seul 4,0:1 et 4,39:1. *Retire* une règle liée aux détails internes de Plotly ; *perd* la couleur secondaire du thème sur le texte des axes.
2. **Fondre la carte de l'écart entre la destruction et les taxes dans « émission et destruction »** (l. 112, 491 ; écart à la maquette accepté le 2026-12-01) : une seconde ligne de chiffre `destruction_tax_gap` avec sa mention. *Retire* une huitième carte, son tableau de dix zéros et une exception de l'objectif 12 ; *perd* le tableau de l'écart par fenêtre. Écart accepté par le propriétaire : à lui présenter.
3. **Les clés par fenêtre dans `index.html`** (l. 481, 511, 631, 1329) : 90 cellules marquées et un nouvel espace de clés ; tester plutôt la fonction qui écrit le tableau d'une carte. *Perd* : le contrôle porte sur la fonction, pas sur la page finale.
4. **Un seul calcul du jour local, et une seule source pour les fenêtres hors fourchette** (l. 520, 1338 ; 461, 482) : une fonction de jour local dans `status.py`, à côté d'`instant`, utilisée par `github_status`, `figures` et `homepage` (aucun outil de date locale n'existe dans `src/` : recherche de `ZoneInfo`, `astimezone`, `localtime` sans résultat) ; écrire que les croix des figures viennent de `windows_out_of_range`.
5. **États dégradés pour un `github.json` ancien** (l. 507-508) : la construction réécrit `github.json` avant la page ; une seule règle pour la frise (`milestones` vide → la ligne « Jalon en cours : … », « inconnu » si `milestone` vaut `None`).
6. **`merged_truncated`** (l. 53, 501, 645, 1015) : option `per_page=100` et retrait du champ ; priorité faible, le garder ne coûte pas grand-chose.
7. **Le badge abrégé et le libellé complet dessous** (l. 428, 503) : un seul libellé, celui d'`ETATS`. Se règle avec M2.
8. **L'import paresseux de Plotly** (l. 457, 1337) : le groupe `notebooks` est installé partout ; un import normal suffit. Sans objet si M3 mène à AJ.

## Ce qui est bien

`windows_out_of_range` (une seule source pour l'orange et la mention) ; `data-valeur` sur l'élément affiché ; le fuseau fixé dans le code ; des figures qui reçoivent des valeurs déjà calculées ; des champs nouveaux sans appel réseau ; le verdict sur deux pages construites avant la fusion.

**Effet combiné.** Avec M1 et M2, les propositions en attente passent de six à zéro, les nuits n'ont plus que trois états, deux risques et une dizaine de cas de test disparaissent, sans perte de vérification utile du statut. M3 est le seul levier qui change la taille de l'amendement en profondeur, et il revient au propriétaire.

## Décisions du propriétaire et suites (2026-12-02)

- **M3 (Plotly face à AJ) :** Plotly maintenu ; le réexamen est noté dans la raison du rejet de l'alternative AJ.
- **M1 (fenêtre unique de sept jours) :** décision AR maintenue (le jour de lecture reste à part) ; le réexamen est noté dans l'alternative AR.
- **M2 (propositions en attente) :** option (b), trancher maintenant ; les six propositions sont acceptées (les quatre de présentation par le propriétaire ; les quatre états des nuits et les dates du notebook découlent de ses décisions AR et « notebooks inchangés ») ; le mécanisme des propositions en attente est retiré du document.
- **Mineurs appliqués par l'agent de code :** 4 (une seule fonction de jour local, `local_day`, et les croix tirées de `windows_out_of_range`) ; 8 (import normal de Plotly). **Non appliqués :** 1 (recoloration du thème gardée, avec la décision AQ) ; 2 (carte de l'écart, écart à la maquette accepté le 2026-12-01) ; 3 (clés par fenêtre gardées : elles vérifient la page écrite) ; 5 (états dégradés gardés) ; 6 (`merged_truncated` gardé) ; 7 (badge abrégé accepté par le propriétaire).
