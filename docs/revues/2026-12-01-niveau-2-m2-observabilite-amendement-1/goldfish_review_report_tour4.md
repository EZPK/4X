# Goldfish Annotated Review Report : amendement 1 du niveau 2 de M2, étape 7, tour 4

**Status: resolved** (2026-12-02 ; daté à tort du 2026-12-03 avant correction, constat T5-1) : « auto accept » du propriétaire ; les 14 corrections proposées sont appliquées ; un constat de style décliné.

**Target:** `docs/designs/niveau-2-m2-observabilite.md` (lignes 1 à 1032), commit c68b559. Constats de `critic_report_tour4.md`.

Bilan : 0 décision du propriétaire, 14 corrections proposées, 0 contesté, 1 décliné.

## Corrections proposées

*   **[T4-1]** « AJ à AR » aux l. 13 et 19 ; en tête du point 8 bis, la décision du 2026-12-02 sur la fenêtre des fusions (alternative AR) ; dans la liste des écarts, une seule puce pour les décisions du 2026-12-02 (AP et AR).
*   **[T4-2]** Open Questions : « Six propositions de l'agent de code (Technical Plan, point 1, ligne « Propositions en attente ») restent soumises au premier verdict du propriétaire… ».
*   **[T4-3]** *Justification :* vérifié dans `github_status.py` : la requête `pulls?state=closed&sort=updated&direction=desc&per_page=50` n'a pas de filtre de date. *Edit :* `merged_truncated` est vrai si la réponse compte 50 éléments **et** si le plus ancien `updated_at` de la réponse est postérieur ou égal au début de la fenêtre (minuit local du premier des sept jours complets) ; comme `updated_at` suit toujours `merged_at`, un dernier élément plus ancien prouve que toutes les fusions de la fenêtre sont dans la réponse. Test : 50 éléments dont le dernier est antérieur à la fenêtre donnent `false` ; 50 éléments tous dans la fenêtre donnent `true`.
*   **[T4-4]** CUJ 5 précisé et point 8 bis : « Le notebook affiche le même chiffre, écrit sans séparateur de milliers ; pour la fraîcheur, il l'écrit en secondes (100 964 s pour « 28 h 02 ») : les notebooks ne changent pas. »
*   **[T4-5]** une fonction `readable_size(octets: int) -> str` (Mo à une décimale) pour la place occupée, qui n'est pas une valeur de `page_values` et ne porte pas de `data-cle` ; `readable_text` ne traite plus les tailles ; `money_supply_growth` en unités de monnaie ; test du plan, point 12 sexies, déplacé sur `readable_size`.
*   **[T4-6]** point 8 bis, « Dates » : le titre « Fusions des sept derniers jours » du notebook d'avancement, qui affiche `merged` sans séparer le jour de lecture, devient approximatif (écart proposé, soumis au premier verdict).
*   **[T4-7]** le fuseau est fixé dans le code, `ZoneInfo("Europe/Paris")`, utilisé par `github_status` et par `figures` ; tests : une fusion à 23 h 30 UTC, comptée le lendemain à Paris, classée le même jour par les deux modules ; une semaine qui contient un changement d'heure.
*   **[T4-8]** plan, point 12 sexies : si le propriétaire refuse une proposition au premier verdict, une pull request protégée corrige le document avant la fusion de la pull request de fonctionnalité, qui suit alors le texte corrigé.
*   **[T4-9]** états dégradés : « feuille de route illisible » si `milestones` est vide et `milestone` vaut `None` ; si `milestones` est vide et `milestone` rempli (`github.json` écrit avant l'amendement), la frise est remplacée par la seule ligne « Jalon en cours : … ».
*   **[T4-10]** renvois hors du Technical Plan préfixés « Technical Plan, » ; à l'intérieur, « point N ».
*   **[T4-11]** un seul paragraphe « précisé » avant le tableau ajouté au point 13 (champs ajoutés et fenêtre de `merged`).
*   **[T4-12]** préambule des alternatives marqué « (amendement 1, précisé) » : « Chaque choix… a été présenté au propriétaire, sauf AN et AO… ».
*   **[T4-13]** alternative AR : titre « la fenêtre des fusions » ; options (a) et (b) ; « six jours et trois heures ».
*   **[T4-14]**, **[T4-15]** « **Structure de la page.** De haut en bas : » ; date de mise à jour à la l. 9 ; réécritures de style du rapport, sauf celle déclinée ci-dessous.

## Décliné

*   **style-4-m14** (signatures avec `int | None`) : le tableau d'origine du point 13 écrit « `int ou None` » (constat T2-28 du tour 2, corrigé dans ce sens) ; les signatures ajoutées suivent le tableau d'origine.
