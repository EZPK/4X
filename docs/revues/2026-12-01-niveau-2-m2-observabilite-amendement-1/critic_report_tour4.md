# Revue critique (étape 7), tour 4 : amendement 1 du niveau 2 de M2

*   **Cible :** `docs/designs/niveau-2-m2-observabilite.md`, FeatureRange lignes 1 à 1032, commit c68b559.
*   **Relecteurs (sans contexte, en parallèle) :** interrompus le 2026-12-02 par la limite d'API, repris le même jour, après sa levée, sur le même texte (daté à tort du 2026-12-03 avant correction, constat T5-1), et **terminés** :
    - `egm-design` : 0 bloquant, 2 majeurs, 6 mineurs ;
    - `egm-structural` : 0 bloquant, 3 majeurs, 7 mineurs ;
    - `egm-style` : 0 bloquant, 2 majeurs, 17 mineurs.
*   **Date :** 2026-12-02.
*   **Tour propre ?** Non : des majeurs, mais aucun bloquant. Tendance des majeurs regroupés : 20, 14, 8, puis 5.

Identifiants d'origine entre crochets. Numéros de ligne du commit c68b559.

## 🟡 Majeurs

**T4-1. L'alternative AR manque aux listes de l'amendement** (l. 13, 19, 426, 430, 432) [structural-4-1, style-4-M1, style-4-m1, style-4-m2, structural-4-5, design-4-m4].
« AJ à AQ » aux l. 13 et 19 ; la décision AR manque à l'en-tête du point 8 bis ; les deux décisions du 2026-12-02 sont sur deux puces séparées. *Proposition :* « AJ à AR » ; décision AR au point 8 bis ; une seule puce.

**T4-2. « Quatre propositions » en attente, alors que six sont listées** (l. 152, 252, 431) [structural-4-2, style-4-M2, design-4-m4]. *Proposition :* « Six propositions », avec renvoi à la ligne « Propositions en attente » du point 1.

**T4-3. `merged_truncated` serait vrai à chaque construction** (l. 632, 1004 ; plan, l. 1327) [design-4-M1].
La requête des pull requests fermées n'a pas de filtre de date : dès 50 pull requests fermées (le dépôt en est au n° 76), la réponse en compte toujours 50. *Proposition :* tronquée si la réponse compte 50 éléments **et** si son plus ancien `updated_at` tombe dans la fenêtre ; test des deux cas.

**T4-4. Le notebook n'affiche pas « le même chiffre » pour la fraîcheur** (l. 169, 504) [design-4-M2].
La page écrit « 28 h 02 », le notebook, inchangé, « 100964 » en secondes. *Proposition :* écrire l'exception aux l. 169 et 504.

**T4-5. La forme lisible des tailles n'a pas de clé, et une unité manque** (l. 504, 624 ; plan, l. 1319) [structural-4-3, design-4-m3].
La place occupée n'est pas une valeur de `page_values` et n'a pas de clé ; l'unité de `money_supply_growth` n'est pas listée. *Proposition :* une fonction à part pour les tailles, au point 13 ; `money_supply_growth` en unités de monnaie.

## 🟢 Mineurs

- **T4-6.** Notebook d'avancement : son titre « Fusions des sept derniers jours » devient inexact avec la nouvelle fenêtre de `merged` [design-4-m5].
- **T4-7.** Source du fuseau non fixée ; pas de test autour de minuit ni d'un changement d'heure, alors que le jour local est calculé dans deux modules [design-4-m6].
- **T4-8.** Rien ne dit quoi faire si le propriétaire refuse une proposition au premier verdict [design-4-m7, structural-4-6].
- **T4-9.** Condition de « feuille de route illisible » à écrire en champs : un `github.json` ancien a `milestones` vide mais `milestone` rempli [design-4-m8].
- **T4-10.** Renvois « point N » hors du Technical Plan (l. 927, 956, 994) et à l'intérieur (l. 422, 627) [structural-4-4, style-4-m8].
- **T4-11.** Deux paragraphes « précisé » encadrent le tableau ajouté au point 13 (l. 613, 634) [structural-4-7].
- **T4-12.** Préambule des alternatives : la nuance sur AN et AO porte la marque d'ajout au lieu de « précisé » (l. 640) [structural-4-8].
- **T4-13.** Alternative AR : titre trop étroit, options numérotées à partir de (b), « 6 jours et 3 heures » (l. 936-940) [structural-4-9, style-4-m17].
- **T4-14.** « **Structure de la page,** » finit par une virgule (l. 470) ; date de mise à jour absente de la l. 9 [structural-4-10, structural-4-11].
- **T4-15.** Style [style-4-m3 à m16] : « rendu de Plotly » sans contenu (l. 251, 429) ; « valeur de fin de partie » (l. 67) ; double sens de « CUJ 5 » (l. 90) ; sujet implicite du titre de l'objectif 11 (l. 109) ; renvois répétés au CUJ 5 précisé (l. 169) ; hauteur « fixée » et « environ » (l. 478) ; seuil de 3:1 non expliqué (l. 460) ; paragraphe dense (l. 504) ; « 1 h ou 2 h » (l. 511) ; « dix points au plus » (l. 515) ; signatures avec « ou » au lieu de `|` (l. 624-625) ; « environ … (estimation) » (l. 884) ; inconvénient de AO inexact (l. 919) ; remarques : répétition l. 46, parenthèses imbriquées l. 1020, phrase hypothétique l. 451.
