# Test de préparation à l'implémentation (étape 9) : amendement 1 du niveau 2 de M2

*   **Cible :** `docs/designs/niveau-2-m2-observabilite.md`, DetailedRange lignes 1040 à 1372 (palier 5 bis, points 12 ter à 12 septies ; point 13 précisé ; Verification Plan précisé), commit 4d27e3a.
*   **Relecteurs (sans contexte, en parallèle) :** **terminés** ;
    - `egm-implementation-readiness` (standard `implementation-readiness-standard.md`) : 0 bloquant, 7 majeurs, 12 mineurs ;
    - `egm-codebase-details` (même standard) : 1 bloquant, 6 majeurs, 6 mineurs ; « l'architecture du palier 5 bis tient face au code ; les corrections sont toutes textuelles » ;
    - `egm-style` : 0 bloquant, 11 majeurs, 15 mineurs.
*   **Date :** 2026-12-02.

Regroupement par défaut ; identifiants d'origine entre crochets (`ir` : implementation-readiness ; `cd` : codebase-details ; `st` : style). Numéros de ligne du commit 4d27e3a.

## 🔴 Bloquant

**I9-1. Le plan cite un rappel de la docstring de `homepage.py` qui n'existe pas, et cette docstring décrit l'ancien format** (l. 1311 ; `homepage.py:1-16`) [cd-B1, st-6].
La docstring actuelle fixe « de texte sa valeur, un entier sans séparateur » ; aucune puce ne demande de la réécrire. *Proposition :* une puce `homepage.py` : la docstring reçoit le rappel de la page construite jointe et décrit la nouvelle convention (`data-valeur`, texte lisible, tuiles sans attribut lu).

## 🟡 Majeurs

**I9-2. Des identifiants du point 13 manquent à l'inventaire du point 12 sexies** (l. 1309, 1313, 1318) [ir-M1, cd-M5, st-7].
`local_day` et `OutOfRange` (status.py), `readable_size` (homepage.py), une fonction pour la date d'un dossier à l'heure de Paris (`date_du_dossier`, en UTC, est gelée pour le notebook) ; pas de test de `local_day`.

**I9-3. L'approbation de l'amendement et l'ordre des pull requests ne sont pas écrits** (l. 1276, 1282) [ir-M2, st-1].
Où l'en-tête passe à « approuvé » ; 12 quater et 12 quinquies après la fusion de 12 ter approuvée ; 12 sexies après celles de 12 quater et 12 quinquies ; que faire si l'amendement est refusé.

**I9-4. Le glossaire n'est pas mis à jour** (l. 1280-1286) [ir-M3].
Identifiants et termes nouveaux ; la définition de « données GitHub » (« fusions des sept derniers jours ») devient fausse ; le glossaire est protégé.

**I9-5. Les nouveaux champs de `github.json` cassent les fixtures existantes, et le sort d'une réponse incomplète n'est pas fixé** (l. 1310, 1333 ; `test_github_status.py:30-37, 114-119, 129-144` ; `test_construction.py:27, 108`) [cd-M1, ir-m3].
Sans `created_at` ni `updated_at`, `KeyError`, donc `API_EN_ERREUR` : six tests cassent. Règle à fixer pour une exécution sans `created_at`.

**I9-6. Des appelants non cités dépendent de `homepage.construire`, de `NOTEBOOKS`, de `RACINE_DU_PROJET` et de `github_status.etat`** (l. 1317 ; `test_notebooks.py:12, 36` protégé ; `construction.py:36, 102, 138, 156-158`) [cd-M2, ir-m4].

**I9-7. Les tests de `test_homepage.py` que la nouvelle page casse ne sont pas désignés** (l. 1323-1332 ; `test_homepage.py:157, 178, 187, 200, 207, 215, 260-265`) [cd-M3, ir-m3].

**I9-8. Le contrôle `mutation` porte sur `status.py`, `github_status.py` et `homepage.py`** (l. 1335, 1368 ; `mutation.py:84, 146-147`) [cd-M4].

**I9-9. Les tests qui fixent le fuseau à Europe/Paris cachent le défaut visé** (l. 1332, 1333) [ir-M4, cd-M6].
*Proposition :* mettre le processus dans un autre fuseau (`America/New_York` puis `time.tzset()`) et vérifier les résultats à l'heure de Paris.

**I9-10. Des règles des objectifs 4, 12 et 13 n'ont pas de test** (l. 1319-1332) [ir-M5].
Carte entièrement non mesurable (indice de prix) ; absence de figure pour l'écart ; règles de la frise ; huitième barre et liste `<details>` ; liens vers les notebooks. Qui décide de l'absence de figure ?

**I9-11. Les pages du premier verdict : entrées contradictoires, et page « réelle » dégradée** (l. 1335, 1372) [ir-M6, ir-M7, st-9].
Une page ne peut pas montrer à la fois des cartes et « partie générée incomplète », ni un orange et un rouge dans la même section ; le `github.json` du portable, écrit avant l'amendement, donnerait « nuits inconnues ». Commandes à écrire.

**I9-12. Formulations ambiguës du plan** [st-2, st-3, st-4, st-5, st-8, st-10, st-11].
Feuille de route sans marque ; actions rangées sous « Pourquoi » (12 quater) ; « sans exiger l'attribut » ; « décision du propriétaire (alternative AM) » à contresens ; « classée le même jour » ; page « avec une heure ancienne » sans procédé ; liste du compte rendu incomplète (premier verdict, tailles, durée de `panneau`).

## 🟢 Mineurs

- **I9-13.** Emplacement du module d'essai de 12 quater (une pull request protégée ne contient aucun code du jeu) [ir-m1].
- **I9-14.** Détails de forme : espaces autour de « ‰ » et « h », arrondi de `readable_size`, singulier et séparateur des fenêtres, clés de `windows_out_of_range` (tuples vides, `freshness`), clé inconnue [ir-m2, cd-m1].
- **I9-15.** Verdict défavorable au point 12 septies ; statut de la correction protégée pendant 12 sexies [ir-m6, ir-m7].
- **I9-16.** Installation et premier lancement du 2026-12-01 : valent-ils preuve ? [ir-m8].
- **I9-17.** « joint une page construite » : quel moyen, pour plus de 4,8 Mo ? [ir-m9].
- **I9-18.** Pas de test « sans `innerHTML` » [ir-m10].
- **I9-19.** Remède si le test des adresses échouait [ir-m11] (vérifié le 2026-12-02 : aucune adresse, ni simple ni échappée).
- **I9-20.** Verification Plan : vérification de 12 quater ; `aide_page.py` parmi les protégés inchangés [ir-m12].
- **I9-21.** `jalon()` : contrat et test ; une feuille absente ne met plus l'avancement au rouge [cd-m2].
- **I9-22.** `LIBELLES`, `NON_MESURABLE` et `e` partagés avec les notebooks [cd-m3].
- **I9-23.** `tzdata` absent de `uv.lock` : base des fuseaux du système [cd-m4].
- **I9-24.** Lecteur des étapes : type de `Page.valeurs`, texte non collecté, doublons vérifiés [cd-m5].
- **I9-25.** Repli de `construction.lire_github` : « feuille de route illisible » affiché à tort quand seul GitHub a échoué [cd-m6].
- **I9-26.** Style [st-m1 à m15] : redites (l. 1276, 1282, 1354), parenthèses, « récrite », « comme l'exige la CI », « sa cause », puces trop longues (l. 1310, 1311, 1333), « garde l'âge », « cas qui ne vont pas bien », Verification Plan (S4, `en_attente.txt` « vide », chemin de `test_notebooks.py`), marqueurs de puces.

## Couverture des objectifs (relecteur `ir`)

| Objectif | Ce qui manque |
| :-- | :-- |
| 11 | rien |
| 12 | carte entièrement non mesurable ; absence de figure pour l'écart |
| 13 | règles de la frise ; huitième barre ; `local_day` ; façon de fixer le fuseau |
| 14 | détails de forme |
| 15 | adresses échappées (vérifiées absentes) |
| 4 précisé | liens vers les notebooks ; entrées des pages du verdict |
