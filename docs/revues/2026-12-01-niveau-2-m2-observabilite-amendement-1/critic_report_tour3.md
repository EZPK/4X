# Revue critique (étape 7), tour 3 : amendement 1 du niveau 2 de M2

*   **Cible :** `docs/designs/niveau-2-m2-observabilite.md`, FeatureRange lignes 1 à 1011, commit 08e9794.
*   **Relecteurs (sans contexte, en parallèle) :**
    - `egm-design` : **terminé** ; 1 bloquant, 2 majeurs, 7 mineurs ;
    - `egm-structural` : **terminé** ; « approuvé avec réserves » ; 0 bloquant, 2 majeurs, 7 mineurs (+ 1 hors périmètre) ;
    - `egm-style` : **terminé** ; 0 bloquant, 5 majeurs, 12 mineurs.
*   **Date :** 2026-12-02.
*   **Tour propre ?** Non (un bloquant, des majeurs). Le nombre et la portée des constats baissent : tour 1, 2 bloquants et 20 majeurs ; tour 2, 0 et 14 ; tour 3, 1 et 8.

Identifiants d'origine entre crochets. Numéros de ligne du commit 08e9794.

## 🔴 Bloquant

**T3-1. Le drapeau « liste tronquée » n'a pas de champ, alors que le texte limite `github.json` à deux champs nouveaux** (l. 53, 139, 490, 606, 625, 988 ; plan, l. 1282, 1300) [design-3-B1, structural-3-M1].
`homepage` ne lit que `github.json` ; après le filtre des sept jours, `merged` ne permet pas de savoir que 50 pull requests fermées ont été lues. *Proposition :* un champ `merged_truncated` (booléen, défaut `false`) dans `github.json` et `GithubState` ; « trois champs » aux l. 53, 139, 606 et au point 12 sexies.

## 🟡 Majeurs

**T3-2. La fenêtre calendaire des fusions, avec une construction à 03 h, couvre 6 jours et 3 heures, et son dernier jour est presque toujours vide** (l. 115, 169, 419, 490, 625) [design-3-M1].
Le propriétaire ne l'a jamais vu : la maquette a été construite à 17 h 48. Ce choix change la collecte sans décision, alternative ni risque. *Proposition :* (a) les sept jours complets qui précèdent le jour de lecture, et le jour de lecture à part, partiel ; ou (b) garder la règle comme proposition soumise au verdict, avec une alternative et un risque.

**T3-3. « Feuille de route illisible » n'est pas défini, et le code actuel plante au lieu de se dégrader** (l. 497, 624, 117 ; plan, l. 1282, 1306) [design-3-M2].
`jalon()` lit le fichier hors du `try` de `etat()` : un fichier absent fait échouer toute l'étape `github`. *Proposition :* définir « illisible » ; `milestone` et `milestones` valent alors `None` et `()` sans remplir `error` ; aucune exception ne sort de `github_status`.

**T3-4. Les Open Questions disent qu'aucune question n'est ouverte, alors que des propositions attendent le verdict et que des décisions sont datées hors du point 1** (l. 152, 203, 426-428) [structural-3-M2].
*Proposition :* lignes au point 1 pour les écarts acceptés et les propositions en attente, ou corriger la phrase des Open Questions.

**T3-5. « lisible » sert d'exigence sans critère** (l. 456, 925, 941, 979, 984) [style-3-M1]. *Proposition :* citer les contrastes mesurés (au moins 3:1 ; 4,0:1 et 4,39:1).

**T3-6. « après la revue » est inexact : la revue est en cours** (l. 423, 904, 911) [style-3-M2, structural-3-m2]. *Proposition :* « après l'étape 7 de la revue ».

**T3-7. « porté par les éléments que fixe le Technical Plan, point 8 bis » : formule vague, écrite deux fois** (l. 90, 169) [style-3-M3]. *Proposition :* nommer les trois porteurs au CUJ 5, et y renvoyer depuis l'objectif 4.

**T3-8. Objectif 13 : « les nuits » n'est pas défini ; accord de « pas encore passée »** (l. 115, 117) [style-3-M4, style-3-m1]. *Proposition :* « le résultat des contrôles de nuit (`nuit.yml`) », « pas encore passé ».

**T3-9. « écart accepté » sans auteur ni date** (l. 506) [style-3-M5]. *Proposition :* « proposé par l'agent de code, soumis au premier verdict », et l'ajouter à la liste des écarts.

## 🟢 Mineurs

- **T3-10.** Une nuit échouée puis réussie le même jour s'affiche « échoué » sous un statut vert [design-3-m1]. *Proposition :* même règle que le résultat net (la dernière exécution terminée qui a réussi ou échoué).
- **T3-11.** `windows_out_of_range` rend des chaînes, qui ne permettent pas à `hors_fourchette` de garder sa cause exacte ; tri lexical faux au-delà de 100 000 ticks [design-3-m2]. *Proposition :* une structure ordonnée (premier tick, valeur, minimum, maximum).
- **T3-12.** La raison d'une carte non mesurable n'est pas fixée ; celle de la maquette dépend des données [design-3-m3].
- **T3-13.** L'objectif 12 et le point 8 bis divergent sur les cartes sans graphique ; le tableau par fenêtre d'une carte non mesurable n'est pas dit [design-3-m4, structural-3-m6, style-3-m5].
- **T3-14.** La bande de l'émission paraît s'appliquer à la destruction, sur le même axe ; écart à la maquette non listé [design-3-m5].
- **T3-15.** La hauteur des figures n'est pas fixée (Plotly prend environ 450 px) [design-3-m6].
- **T3-16.** Thème par défaut et persistance du choix ; arrondi des Mo, signe (écart destruction-taxes négatif), unités des clés par fenêtre dans `readable_text` ; durée de la tâche `panneau` à remesurer avec Plotly installé [design-3-m7].
- **T3-17.** « Une entrée par choix » : la production des graphiques en a cinq [structural-3-m1].
- **T3-18.** Deux formes de marque d'ajout en fin de liste (point 10, Additional Resources, Future Improvements) [structural-3-m3].
- **T3-19.** Le tableau « Ajoutés » du point 13 mêle identifiants nouveaux, existants et modifiés [structural-3-m4].
- **T3-20.** Renvois : « (point 8 précisé) » ; l'objectif 15 ne cite pas le point 12 sexies ; Verification Plan sans `test_status.py` et « nouveaux » au lieu de « nouveaux ou étendus » [structural-3-m5].
- **T3-21.** Mise en forme : ligne d'espaces l. 89 ; majuscules des en-têtes des deux tableaux nouveaux ; colonne « figure (clés par fenêtre) » ambiguë [structural-3-m7].
- **T3-22.** Style : bulle avant sa définition ; formulations du « texte venu de l'extérieur » ; apposition « son nom, lien vers » ; redondance « jamais seule, toujours doublée » ; « principales formes de daltonisme » ; jargon des mesures de couleur ; parenthèses et mots familiers dans les alternatives ; préambule « sont des choix » ; effets de risque flous ; noms du jour de référence [style-3-m2 à m12].

## Hors périmètre (plan détaillé)
- l. 1255 : « ne contient ni graine ni donnée du monde en ligne », alors que la maquette écrit « graine 1 » (la graine publique de la partie générée) [structural-3-hp1].
