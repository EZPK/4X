# Revue critique (étape 7), tour 5 : amendement 1 du niveau 2 de M2

*   **Cible :** `docs/designs/niveau-2-m2-observabilite.md`, FeatureRange lignes 1 à 1033, commit 61e1c88.
*   **Relecteurs (sans contexte, en parallèle) :** **terminés** ;
    - `egm-design` : 0 bloquant, 1 majeur, 9 mineurs ;
    - `egm-structural` : « approuvable après corrections » ; 0 bloquant, 3 majeurs, 9 mineurs ;
    - `egm-style` : 0 bloquant, 3 majeurs, 11 mineurs.
*   **Date :** 2026-12-02.
*   **Tour propre ?** Non, mais sans bloquant pour le troisième tour de suite. Majeurs regroupés : 20, 14, 8, 5, puis 6, dont deux de pure forme (date, tableau). **Cinquième tour : limite de la boucle atteinte.**

Identifiants d'origine entre crochets. Numéros de ligne du commit 61e1c88.

## 🟡 Majeurs

**T5-1. Les dates de mise à jour de l'en-tête se contredisent, et « 2026-12-03 » est faux** (l. 5, 9, 19) [style-5-M1, structural-5-M3, design-5-remarque].
La reprise du tour 4 a eu lieu le 2026-12-02, après la levée de la limite d'API ; l'agent de code l'a datée à tort du lendemain. *Proposition :* « mis à jour le 2026-12-02 pendant sa revue (étape 5 et suivantes) » partout ; même correction dans `critic_report_tour4.md` et `goldfish_review_report_tour4.md`.

**T5-2. Une ligne du tableau du point 13 est cassée par des barres verticales** (l. 634) [structural-5-M1].
`` `| M<n> | … | <statut> |` `` découpe la cellule en Markdown. *Proposition :* décrire la forme en mots.

**T5-3. Les six propositions en attente sont rangées parmi les décisions, et les passages qui les appliquent les écrivent comme acquises** (l. 146, 152, 203, 252, 421, 457, 458, 492, 496) [structural-5-M2, style-5-m6, style-5-m7].
*Proposition :* sortir la ligne du tableau du point 1 ; les lister sous Open Questions, avec leur échéance ; un renvoi court dans chaque passage concerné.

**T5-4. « local » désigne deux fuseaux** (l. 118, 470, 513, 959) [style-5-M2, structural-5-m5, design-5-m4].
*Proposition :* toutes les dates et heures affichées passent par le fuseau fixé dans le code ; retirer « fuseau fixé dans les tests ».

**T5-5. La sortie de `readable_text` n'est pas fixée : unité de monnaie, arrondi de la durée, signe moins** (l. 118, 504, 626) [style-5-M3, design-5-m3].
*Proposition :* l'unité de monnaie est dans le libellé, pas dans le chiffre ; ‰ dans le chiffre ; durée tronquée à la minute ; signe moins U+2212.

**T5-6. Une nuit datée par `run_started_at` change de jour si l'exécution est relancée** (l. 633 ; objectif 13) [design-5-M1].
`run_started_at` est l'heure de la dernière tentative. *Proposition :* dater par `created_at` ; cas de test « exécution relancée un autre jour ».

## 🟢 Mineurs

- **T5-7.** Carte « non mesurable » : garde son chiffre en tête « non mesurable », avec `data-cle` et `data-valeur` (S4 l'exige pour l'indice) [design-5-m2].
- **T5-8.** Fonctions de `homepage` importées par les notebooks (`pulls_html`, `progress_values`, `economy_values`, `played_values`, `ETATS`, `date_du_dossier`, `played_runs`) à déclarer inchangées [design-5-m5].
- **T5-9.** Le test « aucune adresse `http` » ne verrait pas une adresse échappée dans le JSON de Plotly ; `plotlyServerURL` à vérifier sur 7.1.0 [design-5-m6].
- **T5-10.** La bande est-elle légendée sur une carte à une seule série ? [design-5-m7].
- **T5-11.** `milestone` change aussi de collecte ; préséance de la frise si la ligne « Jalon en cours » manque ou si le jalon en cours est livré [design-5-m8].
- **T5-12.** « Statuts en français partout » est faux pour le notebook d'avancement [design-5-m9].
- **T5-13.** Valeurs par fenêtre hors du test de l'objectif 4 ; règle « une pull request qui touche `figures.py` joint une page » à recopier dans les docstrings [design-5-m10].
- **T5-14.** « sa figure » contredit le tableau des cartes (l. 474) [structural-5-m4].
- **T5-15.** Cas « un jour sans fusion » de l'objectif 13 absent des tests du plan [structural-5-m6].
- **T5-16.** Deux fenêtres (nuits, fusions) sans explication [structural-5-m7].
- **T5-17.** Préambule des alternatives : « point 1 » seul, options traitées comme des choix, redite sur AN et AO [structural-5-m8, style-5-m2] ; raison du rejet de AN et AO qui commence par la provenance [style-5-m3].
- **T5-18.** La convention ne couvre ni le palier inséré ni l'en-tête modifié sans marque [structural-5-m9].
- **T5-19.** « Ajoutés » pour des identifiants existants ; `OutOfRange` sans ligne propre [structural-5-m10].
- **T5-20.** Le point 8 garde « chaque métrique est un lien » sans renvoi aux passages précisés [structural-5-m11].
- **T5-21.** L'exemple d'origine de `grandeurs.json` (« partie/velocity »: 7) contredit les chiffres de l'amendement [structural-5-m12].
- **T5-22.** Style : exemple « 100 964 s » au lieu de « 100964 » (l. 169) ; l. 46 trop absolue ; l. 48 ; « approximatif » (l. 513) ; « par construction » (l. 957) ; couleur de la recoloration (l. 459, 935) ; « commandes utiles », « jours à zéro faux », phrase hypothétique sur DuckDB [style-5-m1, m4, m5, m8 à m11].
