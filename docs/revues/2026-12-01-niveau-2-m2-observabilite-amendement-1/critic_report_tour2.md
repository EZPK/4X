# Revue critique (étape 7), tour 2 : amendement 1 du niveau 2 de M2

*   **Cible :** `docs/designs/niveau-2-m2-observabilite.md`, FeatureRange lignes 1 à 987, commit 54f6bb0 (après la résolution du tour 1).
*   **Relecteurs (sans contexte, en parallèle) :**
    - `egm-design` : **terminé** ; 0 bloquant, 6 majeurs (F1 à F6), 11 mineurs ;
    - `egm-structural` : **terminé** ; 0 bloquant, 5 majeurs, 7 mineurs ;
    - `egm-style` : **terminé** ; 0 bloquant, 6 majeurs, 16 mineurs.
*   **Date :** 2026-12-02.
*   **Tour propre ?** Non : des majeurs non réglés au tour 1 subsistent ou apparaissent. Aucun bloquant.

Regroupement par défaut ; identifiants d'origine entre crochets (`design-2-F1` : relecteur, tour, numéro). Numéros de ligne du commit 54f6bb0.

## 🟡 Majeurs

**T2-1. Le lecteur strict de `data-valeur` ferait échouer S5, S6 et S8, pas seulement S4** (l. 111, 486 ; plan, l. 1249) [design-2-F1].
Le lecteur `LecteurDePage` sert à l'étape commune de construction de la page ; toute page a au moins une clé (`avancement/github/freshness`). Exiger `data-valeur` dans le lecteur rendrait S5, S6 et S8 rouges dès la pull request de scénarios, où seul S4 est en attente. *Proposition :* le lecteur relève `data-valeur` sans l'exiger ; seule l'étape « Alors » de S4 (`cles_dans_la_page`) échoue sur un élément sans `data-valeur`.

**T2-2. Le contrat d'une carte : l'objectif 12 contredit le tableau du point 8 bis** (l. 48, 112, 465-476) [design-2-F2, structural-2-2 (3), style-2-M2].
« Croissance » n'a pas de chiffre en tête ; « masse monétaire » n'a pas de fourchette, donc pas de mention ; le tableau par fenêtre de la carte de l'écart n'est pas dit ; « deux cartes n'ont pas de graphique » est conditionnel ; le cas mixte de l'indice de prix (fenêtres non mesurables avant la base) n'est pas réglé. *Proposition :* colonnes « mention » et « tableau par fenêtre » dans le tableau, qui seul fait foi ; l'objectif 12 y renvoie ; règle du cas mixte (courbe à trous, mention sur les fenêtres mesurables).

**T2-3. Les noms des clés de métrique ne sont définis nulle part** (l. 465, 598, 600, 601) [structural-2-4, design-2-F2].
Clés par fenêtre, clés des figures, identifiants `figure-<section>-<clé>` : quels noms ? `issued` (tous motifs) ou l'émission de la vente de minerai ? Et la figure des fusions ? `readable_text` doit trouver l'unité dans une clé à quatre segments. *Proposition :* une colonne « clé » dans le tableau des cartes ; `figure-avancement-merged`.

**T2-4. La mention ne peut pas reprendre « la même règle » que `hors_fourchette`** (l. 465, 114, 118) [design-2-F3, structural-2-6].
`hors_fourchette` ne rend que la première métrique hors fourchette, en texte ; elle écrit la fenêtre « 10001-20000 », la mention « fenêtre N » ; « cohérente avec le statut » n'est pas défini quand le statut est rouge. *Proposition :* une fonction `windows_out_of_range(metrics, ranges)` dans `status.py`, que `hors_fourchette` appelle sans changer sa cause, et que la page utilise ; même forme de fenêtre que la cause ; test : vert → aucune mention hors fourchette, orange → au moins une, rouge → rien d'imposé.

**T2-5. Les états dégradés de la nouvelle page ne sont pas décrits** (l. 465, 479-483, 607) [design-2-F4].
Économie sans métriques (partie incomplète, construction en échec) ; GitHub illisible (fusions à zéro et « aucune » pull request ouverte, faux) ; `nights` vide sans erreur. Le nom et la date de la partie générée montrée ne sont plus écrits. *Proposition :* une puce « États dégradés » au point 8 bis ; le premier verdict couvre aussi « partie générée incomplète ».

**T2-6. La nuit du jour, exclue, peut contredire le statut et la fraîcheur** (l. 115, 480, 607, 965) [design-2-F5].
Le cas courant est le rattrapage au démarrage ou un lancement l'après-midi : la nuit du jour a tourné ou manqué, mais n'est pas montrée ; un échec la mettrait au rouge avec sept repères verts. *Proposition :* montrer la nuit du jour quand une exécution de ce jour existe, sinon un état « pas encore passée ».

**T2-7. Le texte du bandeau donne une cause fausse quand la construction a échoué** (l. 462, 415) [design-2-F6, style-2-M6].
Le bandeau signale aussi une construction qui échoue avant d'écrire la page (point 9, alternative Y) ; « n'a pas tourné » et « allumez le portable » sont alors faux ou inutiles. *Proposition :* « n'a pas tourné, ou a échoué » ; commande de relance ; `journalctl --user -u fourx-accueil.service` pour la cause.

**T2-8. La liste des passages remplacés du point 8 est encore incomplète, et une marque est employée dans une cellule** (l. 412-416, 609, 162, 407) [structural-2-1].
« Les fusions des sept derniers jours » devient « le jour local de lecture et les six jours précédents », sans être listé ; la ligne `merged` porte « (amendement 1, précisé) » dans un tableau « Ajoutés ». *Proposition :* cinquième remplacement ; même phrase dans la précision du CUJ 5 ; retirer la marque de la cellule.

**T2-9. L'Overview et les Non-Goals disent que rien de calculé ne change, alors que la collecte change** (l. 46, 53, 139, 579) [structural-2-2].
`github.json` gagne `nights` et `milestones` ; `merged` change de fenêtre ; la ligne d'origine `github.json` n'a pas de renvoi. *Proposition :* nuancer la l. 53 et le non-objectif ; renvoi sous la l. 579.

**T2-10. AN et AO ne sont rattachées à aucune décision** (l. 244, 420) [structural-2-5].
*Proposition :* les citer dans la ligne Plotly du point 1 et au point 8 bis, comme ajoutées par l'agent de code.

**T2-11. « sur toute la partie » doublonne le terme défini « sur la partie entière »** (l. 112, 420, 422, 465, 899-902, 958) [style-2-M1].
Le point 4 définit « sur la partie entière » ; selon la métrique, c'est une valeur de fin de partie, de dernière fenêtre (indice) ou un cumul (vitesse). L'alternative AP écarte « la dernière fenêtre », alors que l'indice l'affiche. *Proposition :* le terme défini partout ; une phrase dans AP sur l'indice.

**T2-12. Le titre de l'objectif 14 promet plus que le corps** (l. 118) [style-2-M3].
*Proposition :* « Les valeurs affichées ont un séparateur de milliers, et leur unité quand elles en ont une. »

**T2-13. Double négation et catégorie floue dans l'objectif 15** (l. 121, 488) [style-2-M4].
*Proposition :* reprendre la définition du point 8 : « les textes qui ne sont pas écrits dans le code de la page ».

**T2-14. « les seules interactions » oublie le bouton du thème, les tableaux repliables et les liens** (l. 142) [style-2-M5, structural-2-9].

## 🟢 Mineurs

- **T2-15.** « seul le code de la construction les importe » est inexact : les notebooks, des tests protégés et les étapes importent `homepage` (l. 441) [design-2-m1, structural-2-11].
- **T2-16.** La feuille de style ne surpasse les couleurs en ligne de Plotly qu'avec `!important` (l. 450) [design-2-m2].
- **T2-17.** Le clic sur la légende masque une série : `itemclick` et `itemdoubleclick` à neutraliser (l. 445, 142) [design-2-m3].
- **T2-18.** `to_html` écrirait `plotlyServerURL: "https://plot.ly"` : à vérifier sur 7.1.0 (l. 443, 976) [design-2-m4].
- **T2-19.** Fuseau horaire implicite dans les tests ; le notebook d'avancement date les fusions en UTC (l. 118, 445, 461, 482, 607, 609) [design-2-m5].
- **T2-20.** Troncature des fusions à 50 pull requests fermées (l. 482, 609) [design-2-m6].
- **T2-21.** Le risque de l'alternative AP vaut aussi pour l'émission et la destruction (l. 958) [design-2-m7].
- **T2-22.** Une nuit dont la seule exécution est annulée s'affiche « aucun passage » (l. 607) [design-2-m8].
- **T2-23.** Les écarts voulus à la maquette n'ont ni origine ni date (l. 422) [design-2-m9, style-2-m11].
- **T2-24.** « la seule version que permet `exclude-newer` » → « la plus récente » (l. 440, 976) [design-2-m10].
- **T2-25.** Aucune vérification visuelle durable après l'amendement (l. 956) [design-2-m11].
- **T2-26.** « adaptée de » la convention de M1, pas « celle de » (l. 13) [structural-2-7].
- **T2-27.** La mise à jour du 2026-12-02 absente du tableau des amendements (l. 9, 19) [structural-2-8].
- **T2-28.** Notation `int \| None` contre « `int ou None` » (l. 602, 603, 607) [structural-2-10].
- **T2-29.** Non-Functional Requirements et Open Questions non touchées (facultatif) [structural-2-12].
- **T2-30.** Style [style-2-m1 à m16] : redondance l. 46 ; « dit quoi faire » l. 51, 415 ; répétition l. 53 ; titre du problème l. 64 ; « chaque métrique de la page » l. 90 et ligne vide l. 89 ; « un libellé français » et titre de l'objectif 11 l. 109 ; un seul nom pour le jour de référence l. 115, 482, 607, 965 ; forme nominale des Non-Goals l. 139-142 ; liste des porteurs de lien recopiée trois fois l. 90, 167, 465 ; forme de la quatrième puce l. 416 ; écarts voulus allusifs l. 422 ; « bulle » avant sa définition l. 121, 445 ; jargon et mesures répétées l. 448, 450, 977 ; antécédent ambigu et « une dizaine » l. 497 ; formule lourde l. 607 ; divers (l. 615, 859, 867, 887, 965, 976, 609 ; mélange des langues des identifiants).
