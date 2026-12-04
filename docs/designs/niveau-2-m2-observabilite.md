# M2 : observabilité (document de niveau 2)

*   **Auteur :** Thomas (thom.bruyer)
*   **Statut :** Approved ; amendement 1 approuvé le 2026-12-02
*   **Date :** 2026-11-26 ; mis à jour le 2026-11-27 (corrections des étapes 5 et 6 de la revue EGM, et décisions du propriétaire du même jour) et le 2026-11-29 (corrections des cinq tours de l'étape 7, puis simplifications de l'étape 8, acceptées par le propriétaire) et le 2026-11-30 (corrections de l'étape 9) ; approuvé le 2026-11-30, questions ouvertes tranchées par le propriétaire ; corrigé le même jour, sur demande du propriétaire, après la revue des scénarios (lecture du journal d'une partie non fermée, dossier sans instantané) ; amendement 1 rédigé le 2026-12-01 (la page d'accueil de la maquette, après le verdict du propriétaire sur la page réelle), mis à jour le 2026-12-02 pendant sa revue (étapes 5 à 9, relecture de l'étape 9 comprise), approuvé par le propriétaire le 2026-12-02, dans une pull request protégée à part, après la fusion de la pull request 12 ter (n° 77)
*   **Niveau 1 :** [architecture-niveau-1.md](./architecture-niveau-1.md) (CUJ 5 ; §1, modifié par l'ADR 0008 ; §2, §3, §4, §6, §7, §9, §9bis, §10 ; §11, ligne M2 ; objectif 6 ; Non-Functional Requirements, « Stockage » ; alternative J)
*   **Jalon précédent :** [niveau 2 de M1](./niveau-2-m1-noyau.md), livré le 2026-11-26. Le niveau 1 fait foi en cas d'écart.
*   **ADR liées :** [0008](../adr/0008-tools-importe-clients-et-policies.md), `tools` importe `clients` et `policies` (acceptée) ; [0009](../adr/0009-evenements-parquet-en-version-0.md), les événements passent au Parquet sans changer de version (acceptée).
*   **Amendements :** amendement 1 du 2026-12-01, mis à jour le 2026-12-02 pendant sa revue et approuvé le même jour (une page d'accueil lisible, avec des graphiques), voir « Amendements » ci-dessous. Maquette validée par le propriétaire : [accueil-m2.html](./maquettes/accueil-m2.html).

Les titres de section (`##`), le statut, les étiquettes Given / When / Then des CUJ et les intitulés du gabarit du plan suivent le gabarit de conception d'EGM, en anglais, comme le document de M1. « Risks & Mitigations », « Additional Resources » et « Future Improvements » sont des sections `##`, au même niveau que le Technical Plan. Le reste est en français (convention de langue du glossaire). Les décisions du propriétaire sont datées : c'est la trace que demande le circuit des documents de niveau 2. Les renvois s'écrivent « Technical Plan, point N », « plan détaillé, point N » ou « plan détaillé, palier N » ; « point N » seul renvoie à la même partie que le passage qui le cite. Le plan détaillé découpe le travail en *paliers*, suites de pull requests.

**Amendements.** Un amendement ne renumérote jamais les passages existants. Un point inséré entre deux points existants prend le numéro du point qui le précède, suivi de « bis », « ter »…, à la suite du dernier suffixe existant (8 bis ; 12 ter, après le 12 bis d'origine) ; une alternative nouvelle prend une lettre, à la suite des lettres existantes (AJ à AR pour l'amendement 1). Un palier inséré suit la même règle (palier 5 bis). L'en-tête et ce paragraphe sont modifiés sans marque, et figurent dans le tableau des amendements. La convention est adaptée de celle du [niveau 2 de M1](./niveau-2-m1-noyau.md) :
- **Préséance.** En cas de conflit dans ce document, un passage ajouté ou précisé par l'amendement N l'emporte sur le texte d'origine, et un amendement plus récent l'emporte sur un plus ancien.
- **Marques :** « (amendement N) » : passage ajouté ; « (amendement N, précisé) » : le passage d'origine reste vrai, sauf ce que l'amendement remplace explicitement, et l'amendement le complète à la suite ; « **Ajoutés par l'amendement N :** » : éléments ajoutés à la suite d'une liste ou d'un tableau d'origine ; « **Risques ajoutés par l'amendement N :** » : tableau de risques ajouté à la suite du tableau d'origine. Une marque placée en tête d'un paragraphe, d'une puce, d'un objectif ou d'une section couvre tout ce qu'elle ouvre.

| N | Date | Objet | Passages touchés | Revue |
| :-- | :-- | :-- | :-- | :-- |
| 1 | 2026-12-01 ; mis à jour le 2026-12-02 ; approuvé le 2026-12-02 | une page d'accueil lisible, avec des graphiques (Plotly), d'après la maquette validée par le propriétaire ; à la suite de son verdict du 2026-12-01 sur la page réelle | en-tête ; Overview ; The Problem ; objectifs 4 et 11 à 15 ; Non-Goals ; Open Questions ; CUJ 5 ; Technical Plan, points 1, 8, 8 bis, 10 et 13 ; préambule des alternatives, alternatives AJ à AR ; Non-Functional Requirements ; Risks & Mitigations ; Additional Resources ; Future Improvements ; plan détaillé, palier 5 bis (points 12 ter à 12 septies), point 13 ; Verification Plan | `docs/revues/2026-12-01-niveau-2-m2-observabilite-amendement-1/` |

## Overview

M2 donne au propriétaire **un seul endroit où voir si le projet va bien** : la page d'accueil de l'observabilité. Elle affiche, pour chaque domaine disponible à ce jalon, un statut vert, orange ou rouge, une phrase d'explication, et pour chaque métrique un lien vers le notebook qui la calcule (CUJ 5). Un *notebook* est une page de calcul, écrite ici avec l'outil marimo et exportée en HTML, qui montre comment un chiffre est obtenu.

Deux sortes de parties sont mesurées :
- une **partie générée** est jouée par les seuls PNJ, à graine fixe (graine 1, 100 000 ticks : c'est la partie de référence de M1 ; ce document ne l'appelle que « partie générée »). Elle est lancée automatiquement, en CI ou par la construction quotidienne de la page (Technical Plan, point 12) ;
- une **partie jouée** est lancée par le propriétaire avec `make jouer`, qui lance la *version stable* : le dernier commit de `main` sur GitHub, dans le worktree `.worktrees/stable` (une seconde copie du dépôt, extraite à part). Ses dossiers sont rangés dans `.worktrees/stable/runs/`.

Deux domaines sont disponibles à M2 (niveau 1, §9) :
- **économie et jeu**, calculé à partir des événements de la partie générée ;
- **avancement du projet**, calculé à partir de l'API GitHub. Son statut couvre les *contrôles après fusion*, qui tournent sur `main` sans bloquer de fusion :
  - la CI du dernier commit de `main` ;
  - les trois *contrôles de nuit* de `nuit.yml` :
    - `canari` : des bugs volontaires que les contrôles doivent attraper ;
    - `mutation-complete` : des erreurs introduites exprès dans le noyau, que les tests doivent attraper ;
    - `protection` : la relecture de la protection de `main`.

Pour qu'aucun chiffre ne soit calculé sur un fichier incomplet, M2 change la forme des événements. Ils passent de fichiers JSONL provisoires (du texte, un événement par ligne) à des **segments Parquet**, sans changer de version : les types d'événements restent ceux de la version 0. Parquet est un format de fichier en colonnes, fait pour l'analyse ; un *segment* est le fichier d'un type d'événement pour une partie. Le serveur les écrit à la fermeture de chaque partie ; DuckDB, un outil qui interroge ces fichiers, les lit (niveau 1, §3).

Enfin, M2 ajoute un **contrôle obligatoire** sur chaque pull request : la tâche `panneau`, qui publie un panneau de cinq métriques (les *grandeurs du panneau*), calculées sur la partie générée et comparées à celles de `main` (niveau 1, §10 et §9bis).

**Modèle de menace** (décision du propriétaire, 2026-11-29). Comme les autres garde-fous du projet (niveau 1, §10 ; `CLAUDE.md`), les mécanismes de M2 protègent contre les **erreurs**, y compris celles du code écrit par l'agent de code, et non contre un code délibérément malveillant. Ce document n'affirme aucune protection contre un contournement délibéré.

M2 ne change pas les règles du jeu, ni l'écran du client.

**(amendement 1)** Le 2026-12-01, le propriétaire a ouvert la page réelle, construite pendant une partie jouée en cours, et l'a jugée incompréhensible (« je veux des graphiques ») : le CUJ 5 n'était pas atteint, alors que tous les contrôles automatiques de la page passaient. Le même jour, il a validé une maquette faite avec les chiffres réels de cette construction ([accueil-m2.html](./maquettes/accueil-m2.html)). L'amendement 1 en fait la page d'accueil. Il change la présentation de la page ; ses métriques et ses statuts ne changent pas, et la collecte de GitHub ne change que sur trois points (paragraphe suivant) :
- en tête, trois tuiles, une par section ; celles des deux sections qui ont un statut l'écrivent en français, avec une pastille et une phrase de cause ;
- dans « économie et jeu », huit cartes : la question à laquelle chacune répond, et selon la carte, sa valeur sur la partie entière, un graphique sur les fenêtres de la partie générée avec sa fourchette en bande, le tableau de ses chiffres et le lien vers le notebook ;
- dans « avancement du projet », la frise des jalons, un repère par nuit pour les contrôles de nuit, et les fusions par jour ;
- dans « parties jouées », un tableau, avec la longueur de chaque partie en barre, son état en badge, sa graine et ses valeurs sur la partie entière ;
- des nombres lisibles (séparateur de milliers, unités, tailles en Mo), un thème sombre au choix (bouton), et un bandeau des 48 h qui donne la cause probable, la commande de relance et celle qui donne la cause d'un échec.

**(amendement 1)** Les graphiques sont produits par la bibliothèque Plotly (Technical Plan, point 8 bis). Les métriques, les règles des statuts, les fourchettes, les notebooks, les segments et la tâche `panneau` ne changent pas ; `github.json` gagne trois champs (`nights`, `milestones`, `merged_truncated`), tirés sans appel réseau supplémentaire, et la fenêtre des fusions devient calendaire : le jour de lecture et les sept jours complets qui le précèdent (Technical Plan, point 13).

## The Problem

- **Aucune vue d'ensemble.** Pour savoir si le projet va bien aujourd'hui, le propriétaire doit croiser lui-même :
  - les courriels d'échec de GitHub Actions, seul signal des contrôles de nuit avant M2 (niveau 1, §9) ;
  - l'état des pull requests et des jalons sur GitHub ;
  - les mesures d'économie, qui n'existent que dans des tests et dans le compte rendu de M1.
- **Les événements ne sont pas faits pour l'analyse.** À la fin de M1, les événements sont des fichiers JSONL d'un dossier de partie, écrits ligne à ligne par `EventsWriter`. Rien ne signale à un programme de lecture qu'un fichier est complet, ni qu'une partie s'est arrêtée proprement. Aucun outil ne lit les événements de plusieurs parties à la fois.
- **Les calculs d'économie sont enfermés dans des tests.** `fourx.tools.economy` calcule l'émission, la destruction et la masse monétaire par fenêtre de 10 000 ticks. Il ne sert que dans les tests (ses propres tests, et les fourchettes de la partie générée, `tests/economie/`) et dans le notebook `notebooks/economie_m1.py`, qu'il faut ouvrir à la main sur un fichier choisi. Hors de la CI, aucun chiffre n'est produit automatiquement, aucun n'est comparé à une fourchette, et rien ne montre au propriétaire qu'un chiffre affiché vient bien des événements (objectif 6 du niveau 1).
- **Un changement de code peut déplacer l'économie sans que personne ne le voie.** Les contrôles de M1 vérifient la conservation et les fourchettes de la partie générée. Le contrôle `rejeu` rejoue le journal enregistré : il n'attrape pas un changement de comportement des PNJ. Rien ne montre, sur une pull request, de combien un changement fait bouger les chiffres du jeu par rapport à `main`. Le propriétaire, qui ne lit pas le code, n'a pas de chiffre à regarder avant de fusionner.
- **(amendement 1) Le propriétaire ne comprend pas la page livrée.** La page du plan détaillé, point 10, applique la lettre du Technical Plan, point 8, passe ses tests et ses scénarios, et se construit sans erreur sur le portable ; le propriétaire ne la comprend pourtant pas (2026-12-01). Le Technical Plan, point 8, fixait le contenu de la page, pas sa présentation, et aucun objectif ne la vérifiait avant le verdict de fin de jalon. Sur la page réelle :
  - les statuts s'affichent par leur valeur interne, en anglais (« Économie et jeu : green ») ;
  - les chiffres n'ont ni séparateur, ni unité, ni repère (« 3824217 ») : la fourchette, qui décide du statut, n'apparaît nulle part ;
  - les dix fenêtres calculées n'apparaissent pas : seule la valeur sur la partie entière est affichée ;
  - les tailles sont en octets (« 103130226 octets ») ;
  - les parties jouées et les fusions sont des listes de texte, sans repère de longueur ni d'état.

## Goals

Chaque objectif est vérifiable par un contrôle automatique, ou validé explicitement par le propriétaire quand le document le dit.

1. **Les événements sont écrits en segments Parquet.** Le serveur écrit les événements en segments Parquet. Leurs types et `event_schema_version` (0) ne changent pas. Les fichiers JSONL des parties de M1 ne sont pas convertis : leurs segments sont régénérés par rejeu (niveau 1, §7).

   *Vérification :* des tests d'écriture et de lecture des segments ; un test qui régénère les segments d'une partie à partir de son journal et retrouve les mêmes événements.
2. **DuckDB ne lit jamais un segment incomplet** (niveau 1, §3 : moyen à fixer ici).

   *Vérification :* un test qui interrompt l'écriture à plusieurs moments, puis vérifie que la lecture ne voit que des segments complets ; un test d'une régénération qui refuse un dossier verrouillé ; un test d'un segment illisible, marqué « à régénérer » sans interrompre la page.
3. **Chaque métrique de jeu ou d'économie de la page d'accueil se recalcule à partir des événements** (objectif 6 du niveau 1, critère de sortie de M2). Les métriques visées sont celles des sections « économie et jeu » et « parties jouées ». Ne sont pas visées : les métadonnées d'une partie (date, graine, durée) et de la page (heure de construction, place occupée), lues hors des événements (Technical Plan, point 8) ; et le panier de l'indice de prix, qui vient des réglages du code (Technical Plan, point 4).

   *Vérification :* un test copie uniquement le dossier `events/` d'une partie dans un dossier neuf, sans instantané ni journal, construit la page à partir de ce dossier, et compare chaque métrique à celle de la page construite à partir du dossier complet. Un second test fait de même sur des événements construits à la main, dont les valeurs attendues sont écrites dans le test.
4. **La page d'accueil répond au CUJ 5.** Pour chaque domaine, elle affiche un statut, une phrase d'explication, et pour chaque métrique un lien vers le notebook qui la calcule. La règle du niveau 1, §9, s'applique domaine par domaine (Technical Plan, point 8) :
   - « économie et jeu » : rouge si un invariant est violé ou ne peut pas être vérifié, ou si la construction a échoué en jouant la partie générée ; orange si une métrique sort de sa fourchette ; vert sinon ;
   - « avancement du projet » : rouge si un contrôle après fusion échoue sur `main` ou si leur état ne peut pas être lu ; orange si la *fraîcheur des contrôles de nuit* (l'âge de la dernière exécution de `nuit.yml` qui a réussi ou échoué) sort de sa fourchette ; vert sinon.

   *Vérification :* des tests de la règle des statuts, cas par cas ; un test qui vérifie que chaque métrique de la page figure dans le notebook exporté qui la calcule ; un scénario qui construit la page à partir d'événements et d'un état GitHub de test ; le verdict du propriétaire sur la page réelle, consigné dans le compte rendu de M2.

   **(amendement 1, précisé)** La page répond au CUJ 5 sous la forme de la maquette validée (Technical Plan, point 8 bis). Chaque métrique de la page garde son lien vers le notebook qui la calcule (CUJ 5 du niveau 1 ; les éléments qui portent ce lien sont listés sous le CUJ 5 de ce document). Le verdict du propriétaire sur la page réelle construite par le code de l'amendement (plan détaillé, point 12 septies) reste la vérification finale ; il est précédé d'un premier verdict sur les pages A à E construites par la branche, avant la fusion (plan détaillé, point 12 sexies).
5. **Les fourchettes des métriques sont fixées et justifiées dans ce document** (niveau 1, §9 : « Les fourchettes sont fixées au niveau 2 de M2 »).

   *Vérification :* chaque métrique mesurable de la page a une fourchette écrite dans le Technical Plan, avec sa source (mesure ou raisonnement).
6. **La page dit de quand datent ses données, et affiche un bandeau orange si elle a plus de 48 h.** Elle est construite sur le portable (niveau 1, §9bis), qui n'est pas toujours allumé. Sans date visible, une page vieille de plusieurs jours aurait l'air à jour.

   *Vérification :* un test de la page : l'heure de construction y est écrite, avec le script du bandeau et son seuil de 48 h ; le propriétaire ouvre une page construite avec une heure ancienne et confirme le bandeau (compte rendu de M2). Le script ne s'exécute pas dans les tests, qui n'ont pas de navigateur.
7. **Le panneau de métriques devient un contrôle obligatoire.** Sur chaque pull request, la tâche `panneau` fait jouer la partie générée par le code de la branche et par celui de `main`, chacun calculant ses cinq grandeurs ; un script de `main` compare les deux, vérifie les invariants de la partie de la branche, et publie le panneau. La protection de `main` l'exige (niveau 1, §10).

   *Vérification :* la protection de `main`, relue chaque nuit. Un essai E6 : une pull request d'essai change le comportement des PNJ sans changer de version (canari `metrique-sans-version`) ; la tâche doit échouer et la fusion être refusée. Il suit le modèle des essais E1 à E5 de M1 ([niveau 2 de M1](./niveau-2-m1-noyau.md), plan détaillé, point 32 bis).
8. **Le stockage a un budget mesuré et une règle de conservation** (niveau 1, Non-Functional Requirements, « Stockage » : « un budget de volume d'événements par jour est mesuré et fixé au niveau 2 de M2, avec une politique de conservation du journal, des instantanés et des segments »).

   *Vérification :* le budget et la règle sont écrits au Technical Plan, point 11, à partir d'une mesure ; un test de la règle de conservation sur des dossiers de test ; la place occupée est affichée sur la page.
9. **Toute version changée, et toute fourchette changée, est signalée au propriétaire.** Le contrôle de garde pose l'étiquette « version changée » sur une pull request qui change une version que lit la tâche `panneau`, et « fourchettes changées » sur une pull request qui modifie le fichier des fourchettes ; la tâche `panneau` écrit les versions changées en tête de son résumé (Technical Plan, point 7).

   *Vérification :* `tests/outillage/test_garde.py` et `tests/outillage/test_panneau.py` ; un essai E7, où une pull request d'essai augmente `POLICY_VERSION`.
10. **Dans le dossier personnel, la construction quotidienne n'écrit que dans son dossier, `observabilite/` du dépôt de travail, et dans ceux d'`uv`.** Une erreur de son code (dans la règle de conservation, par exemple) ne peut pas effacer ni modifier les autres fichiers du dossier personnel, ni le reste du dépôt de travail, ni les parties jouées (Technical Plan, point 9).

    *Vérification :* un test du contenu des unités ; à l'installation, `systemd-analyze --user verify` et deux essais d'écriture d'un fichier témoin hors des dossiers permis (dans le dossier personnel, et dans le dépôt de travail hors d'`observabilite/`), avec les mêmes limites que le service, qui doivent être refusés ; un premier lancement réel sur le portable, avec un `construction.json` où toutes les étapes ont réussi, cité au compte rendu de M2.
11. **(amendement 1) Chaque statut se lit en français, sans qu'il faille connaître sa valeur interne (`green`, `orange`, `red`).** Chaque section qui a un statut l'affiche par une pastille (une coche, un point d'exclamation, une croix) et un libellé français, à côté de sa phrase de cause. La pastille et le libellé s'ajoutent à la couleur, pour qu'aucun statut ne dépende de la couleur seule. Les attributs `data-domaine`, `data-statut` et `data-cause` ne changent pas.

    *Vérification :* un test de la page, pour chacun des trois statuts de chaque section qui en a un ; les scénarios S5, S6 et S8 (plan détaillé, point 4), inchangés, passent sur la nouvelle page.
12. **(amendement 1) Chaque métrique de la partie générée est présentée dans une carte.** Une carte par ligne du tableau des cartes du Technical Plan, point 8 bis, qui fait foi. Chaque carte donne son nom, la question à laquelle elle répond, sa figure et le lien vers le notebook ; elle donne aussi, quand le tableau le prévoit, son chiffre sur la partie entière (la valeur de `page_values`, avec un libellé qui dit ce qu'elle mesure), une mention qui dit si ses fenêtres sont dans la fourchette, et un tableau de ses chiffres par fenêtre. N'ont pas de graphique : la carte de l'écart entre la destruction et les taxes, de fourchette 0 à 0 ; et toute carte dont aucune fenêtre n'est mesurable (dans la tranche 0, l'indice de prix), qui donne sa raison. Le survol d'une fenêtre affiche ses chiffres.

    *Vérification :* un test qui construit la page sur une partie de test et vérifie, pour chaque carte et chaque fenêtre, que les chiffres de la figure (ses données) et ceux du tableau écrit dans `index.html` sont ceux de `compute` ; un test de la mention : section verte, aucune mention hors fourchette ; section orange, au moins une ; le verdict du propriétaire.
13. **(amendement 1) La section « avancement du projet » montre la frise des jalons, le résultat des contrôles de nuit jour par jour et les fusions par jour.** Elle montre la frise des jalons M0 à M6, avec leur statut lu dans `docs/feuille-de-route.md` ; le résultat des contrôles de nuit (`nuit.yml`) pour le jour de lecture et chacun des six jours précédents : réussi, échoué, aucun passage abouti, ou pas encore passé ; le nombre de fusions par jour sur les sept jours complets qui précèdent le jour de lecture, et sur le jour de lecture à part, avec la liste des pull requests.

    *Vérification :* des tests sur un `github.json` et une feuille de route de test : une nuit sans passage, une nuit en échec, une nuit dont l'exécution a dépassé sa durée maximale (`timed_out`), une nuit annulée, une nuit échouée puis réussie, le jour de lecture avant toute exécution, un jour sans fusion, une liste de fusions tronquée, une feuille de route illisible, un état GitHub illisible.
14. **(amendement 1) Les valeurs affichées ont un séparateur de milliers, et leur unité quand elles en ont une.** Les tailles sont en Mo ; les dates et heures sont en français, à l'heure de Paris (Technical Plan, point 8 bis, « Dates »). La valeur brute, un entier sans séparateur ou « non mesurable », est portée par l'attribut `data-valeur` de l'élément qui affiche le chiffre (objectif 3). Le texte des causes n'est pas reformaté : il vient de `status.py`, dont les causes ne changent pas, et les scénarios y cherchent des sous-chaînes.

    *Vérification :* un test de la forme lisible sur des valeurs choisies ; un test qui vérifie, pour chaque élément `data-cle` de `index.html`, que son texte est la forme lisible de son `data-valeur` ; le scénario S4 lit `data-valeur` ; le test de recalcul de l'objectif 3, inchangé, passe.
15. **(amendement 1) Les textes qui ne sont pas écrits dans le code de la page s'affichent comme du texte, jamais comme du HTML ou un script.** Les titres de pull request, les causes d'échec et les chemins restent affichés comme du texte, y compris dans les figures et leurs infobulles (*bulles*, Technical Plan, point 8 bis).

    *Vérification :* le test d'échappement du plan détaillé, point 10, étendu aux figures (plan détaillé, point 12 sexies) : un titre de pull request qui contient `</script>`, une balise, une apostrophe et `%{`, et une cause d'échec qui contient une balise, ne créent aucun élément dans la page, et l'apostrophe s'affiche telle quelle.

## Non-Goals

- **Les autres domaines de l'observabilité.** Joueurs IA (MLflow) à M4, santé technique (télémétrie) à M5 (niveau 1, §9).
- **Le disjoncteur et l'arrêt d'urgence** d'un joueur IA : M5 (niveau 1, §9).
- **Grafana, Prometheus, ou toute autre pile d'observabilité.** Grafana n'arrive qu'avec un serveur qui tourne 24 h/24, et seulement pour la santé technique (niveau 1, §9, et alternative J du document de niveau 1, qui écarte une pile complète).
- **Une page d'accueil publiée sur Internet.** Elle est construite et lue sur le portable (niveau 1, §9bis).
- **L'historique public** tiré des événements de classe « public » : il sert le monde en ligne, à partir de M5.
- **Les migrations d'événements entre versions.** Avant M5, un changement incompatible fait monter la version, et les événements sont régénérés par rejeu (niveau 1, §7).
- **Une protection contre un code délibérément malveillant** (modèle de menace, Overview).
- **La régénération automatique des parties jouées.** Elle se fait à la main, par une commande que la page affiche (Technical Plan, point 3).
- **L'écran du client.** À la fin de M1, le propriétaire a jugé défavorablement le cadre « Prochaine étape », qui conseille au joueur son action suivante (objectif 18 de M1, [compte rendu de M1](../revues/2026-11-25-compte-rendu-m1/compte-rendu-m1.md), section 7), et a reporté la suite à donner à ce jugement (même compte rendu, section 10). Cette suite, et la conception d'un écran fait de cadres interchangeables, ne font pas partie de M2.
- **Les règles du jeu.** M2 ne change ni `step`, ni les réglages, ni `rules_version`.

**Ajoutés par l'amendement 1 :**
- **Changer ce que la page calcule.** Les règles des statuts, les causes, les fourchettes, les métriques et `compute` restent ceux de ce document. Aucune métrique nouvelle. La collecte ne change que par les trois champs ajoutés à `github.json`, la fenêtre calendaire des fusions, et `milestone`, qui vaut `None` quand la feuille de route est illisible au lieu de faire échouer la lecture (Technical Plan, point 13).
- **Changer les notebooks.** Ils restent les pages qui montrent comment un chiffre est calculé ; l'amendement ne leur ajoute pas de graphique.
- **Des graphiques pour les parties jouées.** Elles n'ont qu'un tableau ; leurs fenêtres ne sont pas tracées.
- **Des filtres, du zoom, un export ou une page qui se met à jour seule.** La page reste un dossier statique, reconstruit chaque nuit ; les seules interactions sont le survol des figures, les tableaux repliables, les liens et le bouton du thème.

## Open Questions

Les trois questions ouvertes ont été tranchées par le propriétaire le 2026-11-30, à l'approbation (plan détaillé, point 2). Il n'en reste aucune.

- **Nom de `T_inactif` :** `idle_threshold_ticks`, valeur 10 000 ticks, comme proposé (Technical Plan, point 4).
- **Heure de la construction quotidienne :** 03 h 00, heure locale, avec rattrapage au démarrage (06 h 00 était proposé ; Technical Plan, point 9).
- **Dossier de la construction :** un sous-dossier du dépôt de travail, `observabilite/`, exclu du dépôt par `.gitignore` (`~/.local/share/fourx/`, hors du dépôt, était proposé ; Technical Plan, point 9 ; alternative AG). Il contient le clone dédié, la page, les parties générées, l'état de la construction et les données GitHub. Le nom du sous-dossier, proposé par l'agent de code, est accepté avec l'approbation de ce document (2026-11-30).

**(amendement 1)** L'amendement 1 n'ouvre pas de question à trancher avant son approbation : ses décisions sont datées au Technical Plan, point 1.

**(amendement 1) Détails de présentation tranchés.** Six propositions de l'agent de code, faites pendant la revue, ont été acceptées par le propriétaire le 2026-12-02, à l'étape 8 de la revue : les quatre états des nuits ; la graine dans le tableau des parties jouées ; le badge abrégé de l'état d'une partie jouée ; les couleurs des séries ; la bande légendée « fourchette de l'émission » ; les dates du notebook d'avancement en UTC, avec son titre qui couvre en fait huit jours (les deux dernières découlent de ses décisions sur la fenêtre des fusions et sur les notebooks inchangés).

## Critical User Journeys (CUJs)

Le CUJ 5 reprend celui du niveau 1 ; le CUJ A est propre à ce document.

### CUJ 5 : le propriétaire vérifie la santé du projet (niveau 1, repris)

*   **Given :** la construction quotidienne a tourné depuis `main` dans les 48 dernières heures ; au moins une partie jouée a ses neuf segments (un par type d'événement, Technical Plan, points 2 et 3).
*   **When :** le propriétaire ouvre `index.html` dans son navigateur.
*   **Then :**
    - la section « économie et jeu » affiche un statut vert, orange ou rouge et une phrase qui en donne la cause ;
    - la section « avancement du projet » affiche un statut et sa cause, puis le jalon en cours, les pull requests ouvertes et les fusions des sept derniers jours ;
    - la section « parties jouées » liste les parties, sans statut, y compris celles qui sont en cours ou à régénérer, avec la commande de régénération ;
    - chaque métrique est un lien vers le notebook exporté qui la calcule, et ce notebook affiche le même chiffre ;
    - l'heure de construction et la place occupée sont écrites en tête de la page ; aucun bandeau n'apparaît.

**(amendement 1, précisé)** Selon le Technical Plan, point 8 bis : le lien vers le notebook est porté par le nom de chaque carte (« économie et jeu »), par la fraîcheur des contrôles de nuit (« avancement du projet ») et par l'en-tête de chaque colonne de valeur (« parties jouées ») ; « les fusions des sept derniers jours » sont celles des sept jours complets qui précèdent le jour de lecture, et celles du jour de lecture sont montrées à part. Le notebook affiche le même chiffre, écrit sans séparateur de milliers ; pour la fraîcheur, il l'écrit en secondes (« 100964 » pour « 28 h 02 ») : les notebooks ne changent pas.

### CUJ A : un changement déplace l'économie sans l'annoncer

*   **Given :** une pull request modifie le comportement des PNJ sans augmenter leur `policy_version`.
*   **When :** la CI tourne sur la pull request.
*   **Then :** la tâche `panneau` échoue ; son résumé montre, pour chaque grandeur, la valeur sur `main`, celle de la branche et l'écart ; la fusion est refusée tant que la tâche est rouge. Si l'auteur augmente une version pour faire réussir la tâche, le contrôle de garde signale la version changée et la tâche l'écrit en tête de son résumé (Technical Plan, point 7) : le propriétaire le voit avant de fusionner.

## Technical Plan (Architecture)

```text
  Portable : construction quotidienne (clone dédié de main)    CI GitHub (chaque pull request)
  +---------------------------------------------------+        +--------------------------------+
  | mise à jour du clone ; construction.json          |        | partie générée,  partie générée|
  | partie générée : graine 1, 100 000 ticks, PNJ     |        | code branche     code de main  |
  |        |                                          |        |      |                |        |
  |        v                                          |        |      v                v        |
  | parties-generees/<partie>/events/<type>.parquet   |        | grandeurs.json   grandeurs.json|
  | parties-generees/<partie>/invariants.jsonl        |        | invariants.jsonl      |        |
  |        v                                          |        |       \_______  _______/       |
  | tools : lecture (DuckDB), métriques, statuts,     |        |   script de main : compare,    |
  |         conservation          <-------------------+--+     |   versions, invariants         |
  |        v                                          |  |     |   -> résumé de la tâche        |
  | page d'accueil statique                           |  |     +--------------------------------+
  |   économie et jeu | parties jouées | avancement   |  |     contrôle de garde (depuis main) :
  |   chaque métrique -> notebook marimo exporté      |  |     « version changée »,
  |        ^                                          |  |     « fourchettes changées »
  |        | API GitHub, lue sans identifiant         |  +-- .worktrees/stable/runs/
  +---------------------------------------------------+        (parties jouées, lues seulement,
                                                               sans statut)
```

### 1. Décisions prises pour M2

Chaque décision a été prise ou acceptée par le propriétaire, en session. Les décisions S, V, W, Y et une partie de J et de Q ont été revues le 2026-11-29 après l'étape 8 de la revue (prise de recul), sur proposition du relecteur et avec la recommandation de l'agent de code. La colonne « Origine » dit si une décision vient d'un choix du propriétaire entre plusieurs options, d'une proposition de l'agent de code, ou du niveau 1 ; la colonne « Alternative » renvoie aux options écartées. Les lettres des alternatives ne suivent pas l'ordre du tableau.

| Question | Décision | Origine | Date | Alternative |
| :-- | :-- | :-- | :-- | :-- |
| Modèle de menace | se protéger des erreurs, pas d'un code délibérément malveillant | choix du propriétaire | 2026-11-29 | X |
| Version des événements | `event_schema_version` reste 0 : seule la forme de stockage change | choix du propriétaire | 2026-11-30 | AE |
| Couverture du panneau | par les tests de l'outillage, le canari `metrique-sans-version` et les essais E6 et E7, sans scénario | choix du propriétaire | 2026-11-30 | AF |
| Forme des événements dans Parquet | une table par type d'événement | choix du propriétaire | 2026-11-26 | A |
| Complétude des segments | un segment est un seul fichier d'un seul type, écrit sous un nom temporaire puis renommé | choix du propriétaire | 2026-11-26, maintenue le 2026-11-29 | B, C |
| Verrou de partie | un verrou de fichier exclusif, tenu par le serveur pendant la partie et par la commande de régénération | proposition de l'agent de code, acceptée | 2026-11-29 | AB |
| Noms des colonnes homonymes | un champ de la charge utile qui porte le nom d'un champ de l'enveloppe est préfixé par `payload_` | choix du propriétaire | 2026-11-29 | AA |
| Parties mesurées par la page | les parties générées donnent le statut ; les parties jouées sont affichées à part, sans statut | choix du propriétaire | 2026-11-26 | D |
| Découpage des segments | un segment par type et par partie, écrit à la fin de la partie | choix du propriétaire | 2026-11-26 | E |
| Métriques de l'économie | les six métriques du niveau 1, §9 | choix du propriétaire | 2026-11-26 | F |
| Règle d'échec de la tâche `panneau` | égalité exacte avec `main`, par fenêtre et sur la partie entière, sauf si une version change ; échec aussi si la partie de la branche viole un invariant (point 7) | choix du propriétaire ; invariants proposés par l'agent de code, acceptés | 2026-11-26 ; par fenêtre et invariants le 2026-11-29 | G |
| Partage du travail dans la tâche `panneau` | chaque côté joue la partie générée et calcule ses grandeurs avec son propre code ; un script de `main`, en bibliothèque standard, compare les deux fichiers ; côté branche, le commit de fusion que GitHub prépare, côté `main`, son premier parent | choix du propriétaire ; commits proposés par l'agent de code, acceptés | 2026-11-29 (après l'étape 8) ; commits le 2026-11-30 | W |
| Grandeurs du panneau | cinq : masse monétaire, émission totale, destruction totale, inégalité, vitesse de circulation ; l'indice de prix et la part de l'argent inactif en sont exclus | choix du propriétaire | 2026-11-26, confirmée le 2026-11-27 | H |
| Parties générées | une seule : graine 1, 100 000 ticks, avec `PYTHONHASHSEED` fixé | choix du propriétaire ; `PYTHONHASHSEED` proposé par l'agent de code, accepté, sans alternative pesée | 2026-11-26 ; 2026-11-29 | I |
| Domaine « avancement du projet » | contrôles après fusion, lus sur les exécutions ; une métrique, la fraîcheur des contrôles de nuit ; état illisible au rouge ; travail en cours sans statut | choix du propriétaire ; lecture par exécution et état illisible au rouge proposés par l'agent de code, acceptés | 2026-11-26 ; 2026-11-29 | J |
| Invariant non vérifiable | compté comme violé (rouge) | proposition de l'agent de code, acceptée | 2026-11-29 | AC |
| Âge de la page | date affichée, et bandeau orange au-delà de 48 h, calculé à l'ouverture | choix du propriétaire | 2026-11-26 | K |
| Écriture des segments | DuckDB, qui devient une dépendance du jeu | choix du propriétaire | 2026-11-26 | L |
| Code des parties générées | `tools` peut importer `clients` et `policies` : ADR 0008, acceptée le 2026-11-30 | choix du propriétaire | 2026-11-26, maintenue le 2026-11-27 | M |
| Panier de l'indice de prix | fixe : une unité de chaque minerai du jeu ; « non mesurable » tant qu'au moins un minerai n'a jamais été vendu | choix du propriétaire | 2026-11-27 | N |
| Fichier des fourchettes | non protégé : modifié dans une pull request de fonctionnalité ordinaire, signalé par une étiquette | choix du propriétaire ; étiquette proposée par l'agent de code, acceptée | 2026-11-27 ; étiquette le 2026-11-29 | O |
| Vérification des invariants | un vérificateur de `tools`, appelé à chaque tick de la partie générée | proposition de l'agent de code, acceptée | 2026-11-29 | P |
| Versions changées | lues par un seul lecteur, dans `.github/scripts/` ; signalées par le contrôle de garde (étiquette et liste en tête de la pull request) et en tête du résumé de la tâche `panneau` ; un numéro `PANEL_REVISION` pour les changements voulus sans version | choix du propriétaire | 2026-11-29 ; lecteur unique après l'étape 8 | Q |
| Conservation | les 7 dernières parties générées, entières ; jamais de suppression d'une partie jouée | choix du propriétaire | 2026-11-29 | R |
| Budget de stockage | 52 Mo par partie générée, soit 52 Mo par jour : la mesure de 35 Mo, plus 50 % de marge | proposition de l'agent de code, acceptée | 2026-11-29 | AD |
| Accès de la construction | aucun identifiant : le dépôt et l'API GitHub sont lus anonymement ; écriture limitée à ses dossiers et à ceux d'`uv` | choix du propriétaire | 2026-11-29 (après l'étape 8) | S |
| Construction quotidienne | un minuteur systemd de l'utilisateur, avec rattrapage, et relance du service après un échec | proposition de l'agent de code, acceptée | 2026-11-29 | T |
| Heure de la construction | 03 h 00, heure locale | choix du propriétaire | 2026-11-30 | AH |
| Échec de la construction avant la page | l'ancienne page reste, et le bandeau des 48 h la signale ; pas de page de secours | choix du propriétaire | 2026-11-29 (après l'étape 8) | Y |
| Lieu de la construction | un clone dédié de `main`, récupéré anonymement en HTTPS, distinct du dépôt de travail | proposition de l'agent de code, acceptée | 2026-11-29 | U |
| Lecture du journal par `run_info` | `mode=ro` si `orders.sqlite-wal` et `orders.sqlite-shm` existent, `mode=ro&immutable=1` sinon, avec un second essai | correction de l'agent de code, faite à la demande du propriétaire | 2026-11-30 | AI |
| Dossier de la construction | `observabilite/`, sous-dossier du dépôt de travail exclu par `.gitignore` | choix du propriétaire ; nom du sous-dossier proposé par l'agent de code, accepté avec l'approbation | 2026-11-30 | AG |
| Régénération des parties jouées | à la main, par la commande que la page affiche ; la construction lit les parties jouées sans les modifier | choix du propriétaire | 2026-11-29 (après l'étape 8) | V |
| Forme de la page | page statique et notebooks marimo exportés | niveau 1, §9 | — | — |

**Ajoutés par l'amendement 1 :**

| Question | Décision | Origine | Date | Alternative |
| :-- | :-- | :-- | :-- | :-- |
| Production des graphiques de la page | une bibliothèque : Plotly 7.1.0 | choix du propriétaire | 2026-12-01 | AJ, AK, AL ; AN, AO (ajoutées par l'agent de code, non présentées) |
| Valeur brute lue par les tests | attribut `data-valeur` de l'élément affiché | choix du propriétaire | 2026-12-01 | AM |
| Chiffre en tête d'une carte | la valeur sur la partie entière (`page_values`, au sens du point 4), avec un libellé qui dit ce qu'elle mesure | choix du propriétaire, pendant la revue | 2026-12-02 | AP |
| Thème sombre | gardé ; les figures suivent le thème | choix du propriétaire, pendant la revue | 2026-12-02 | AQ |
| Fenêtre des fusions | les sept jours complets qui précèdent le jour de lecture, et le jour de lecture à part | choix du propriétaire, pendant la revue | 2026-12-02 | AR |
| Détails de présentation | quatre états des nuits ; graine des parties jouées ; badge abrégé ; couleurs des séries ; bande légendée « fourchette de l'émission » ; dates et titre du notebook d'avancement | proposition de l'agent de code, acceptée par le propriétaire à l'étape 8 de la revue | 2026-12-02 | — |
| Écarts à la maquette | liens vers les notebooks, huit valeurs des parties jouées, frise jusqu'à M6, libellés de statut, carte de l'écart entre la destruction et les taxes, rendu des figures par Plotly (bulles, axes, marges) | choix du propriétaire, à la fin de la rédaction | 2026-12-01 | — |

### 2. Les événements en segments Parquet

- **La version ne change pas** (décision du propriétaire, 2026-11-30 ; ADR 0009, acceptée le même jour, qui a corrigé le niveau 1, §9 et §11, où M2 annonçait des « événements v1 »). Les types d'événements, leurs champs et leurs classes de visibilité ne changent pas : seule la forme de stockage change. Le niveau 1, §7, ne demande une montée de `event_schema_version` que pour un changement des événements eux-mêmes (« ajouts seulement dans une version majeure ») ; la règle « changement incompatible = montée de version » vise le journal des ordres. Monter la version aurait en outre changé les empreintes : `step` écrit `event_schema_version` dans chaque événement (`core/step.py`), et les événements du tick entrent dans l'état (`State.last_tick`), donc dans son empreinte (`core/fingerprints.py`). La forme d'une partie se reconnaît à ses fichiers : `events.jsonl` pour une partie de M1, `events/*.parquet` pour une partie de M2.
- **Une table par type.** Chacun des neuf types (`character_created`, `order_refused`, `departed`, `arrived`, `mining_started`, `mining_ended`, `sale`, `deposit_regenerated`, `ledger_entry_recorded`) a sa table. Ses colonnes sont, dans cet ordre :
  - les champs de l'*enveloppe*, communs à tous les événements (niveau 1, §6) : `tick`, `seq`, `event_schema_version`, `rules_version`, `actor_id`, `actor_kind`, `policy_id`, `policy_version`, `causation_id_actor_id`, `causation_id_tick`, `causation_id_number`, `visibility` ;
  - les champs de la *charge utile*, propres au type, à plat.
- **Dépliage des champs composés.** Un champ composé est remplacé par ses champs, préfixés par son nom :
  - un identifiant d'ordre (`OrderId` : `actor_id`, `tick`, `number`) donne trois colonnes, `<champ>_actor_id`, `<champ>_tick`, `<champ>_number`. C'est le cas de `causation_id` (enveloppe), de `order_id` (`order_refused`) et de `entry.cause` (écriture du registre). Seuls `causation_id` et `entry.cause` peuvent être absents ;
  - l'écriture du registre (`entry`, dans `ledger_entry_recorded`) donne `entry_debit_account_id`, `entry_credit_account_id`, `entry_amount`, `entry_reason`, `entry_cause_actor_id`, `entry_cause_tick`, `entry_cause_number`.
- **Champs homonymes** (décision du propriétaire, 2026-11-29) : un champ de la charge utile qui porte le nom d'un champ de l'enveloppe est préfixé par `payload_`. Dans la tranche 0, c'est le cas de `character_created`, qui a ses propres `actor_id` et `actor_kind` : ses colonnes sont `payload_actor_id`, `payload_actor_kind` et `ship_id`. Un test vérifie que les noms de colonnes de chaque table sont uniques.
- **Types des colonnes :** tous les entiers en entiers signés de 64 bits (niveau 1, §2) ; les énumérations en texte, par leur valeur ; un champ facultatif absent est laissé vide (valeur nulle), sur toutes ses colonnes.
- Les types `msgspec` restent la référence. La fonction `event_columns` de `schema/events.py` donne, pour chaque type, le nom de sa table et la liste ordonnée de ses colonnes et de leurs types, déduite des types `msgspec` par les règles de dépliage et de préfixe ci-dessus. L'écriture et la lecture s'en servent toutes les deux, et un test vérifie qu'un événement écrit puis relu est identique à l'original.

### 3. Les segments et leur complétude

- **Un segment** est un fichier Parquet qui contient tous les événements d'un type pour une partie : `<dossier de partie>/events/<type>.parquet`. Une partie fermée normalement a donc neuf segments. *(À partir de J1 : un segment par type d'événement, et non plus neuf. Cela vaut pour toute cette section.)*
- **Verrou de partie :** dès qu'il crée le dossier de la partie, le serveur y prend un verrou exclusif sur `run.lock` (verrou de fichier du système, `fcntl.flock`, sans attendre), qu'il garde jusqu'à la fermeture. Pour savoir si une partie est en cours, `locked(run_dir)` ouvre `run.lock` en lecture seule, sans jamais le créer, et essaie un verrou partagé : un fichier absent (partie de M1) signifie « non verrouillée ». Le verrou distingue une partie en cours d'une partie arrêtée sans fermeture (plantée) : ni l'une ni l'autre n'a de segments, mais seule la première est verrouillée. Le système libère le verrou de lui-même si le processus s'arrête.
- **Écriture :** pendant la partie, le serveur garde les événements en mémoire ; `Game.events()` les rend, dans l'ordre (`tick`, `seq`), pendant la partie et après sa fermeture. À la fermeture de la partie (`Game.close`), pour chaque type, il :
  1. écrit le fichier avec DuckDB sous un nom temporaire (`<type>.parquet.tmp`) ; DuckDB écrit le Parquet seul, sans pyarrow (essai du 2026-11-29 avec la version fixée par `uv.lock`, Additional Resources) ;
  2. force l'écriture du fichier sur le disque (`fsync`) ;
  3. le renomme en `<type>.parquet` (`os.replace`) : sur un même disque sous Linux, ce renommage est *atomique*, c'est-à-dire que le fichier apparaît d'un coup, entier ou pas du tout ;
  4. force l'écriture du dossier `events/` sur le disque, pour qu'une coupure de courant ne laisse pas un segment visible mais incomplet.

  Un type sans événement donne un fichier vide, avec ses colonnes.
- **Lecture :** un seul module de `tools`, `tools/segments.py`, lit les segments, et seulement les fichiers `*.parquet`, jamais les `.tmp`. Une partie est *complète* (`complete(run_dir)`) si ses neuf fichiers sont présents ; le module ne lit que les parties complètes. Si un fichier est illisible, ou si sa colonne `event_schema_version` diffère de la version du code (après une future montée de version), il marque la partie « segments illisibles : à régénérer » sans interrompre la construction de la page. L'état d'une partie est rendu par `run_state(run_dir)` (point 13), qui décide dans cet ordre :
  1. partie verrouillée : `IN_PROGRESS` ;
  2. sinon, `rules_version` de l'instantané différente de celle du code : `OTHER_RULES`. Sans instantané (le dossier qui ne contient que `events/`, objectif 3), la `rules_version` comparée est celle de l'enveloppe des événements, lue dans les segments ; si elle ne peut pas être lue (segments absents ou illisibles), cette règle est sautée et les règles 3 et 4 décident ;
  3. sinon, moins de neuf segments : `NO_SEGMENTS` ;
  4. sinon, un segment illisible ou d'une autre `event_schema_version` : `UNREADABLE` ;
  5. sinon : `COMPLETE`.

  `read_events` lève une erreur qui porte cet état sur une partie qui n'est pas complète. Les métadonnées d'une partie (graine, dernier tick, `rules_version`) sont lues par `run_info(run_dir)` dans l'instantané et dans le journal ; une métadonnée qui ne peut pas être lue (fichier absent, ou journal illisible) vaut `None`, sans interrompre la page, qui l'affiche comme manquante. C'est le cas du dossier sans instantané ni journal de l'objectif 3.
  - **Le journal en mode WAL.** La lecture doit marcher dans un dossier où le service ne peut pas écrire. Le journal est en mode WAL : tant qu'une connexion est ouverte, ou après un plantage, les derniers ticks sont dans `orders.sqlite-wal`, avec son index `orders.sqlite-shm` ; quand la dernière connexion se ferme normalement, SQLite reporte le WAL dans `orders.sqlite`, supprime `-shm` puis `-wal`. Le mode WAL reste écrit dans l'en-tête de `orders.sqlite`.
  - **Aucun mode d'ouverture ne convient à tous les cas.** Essais du 2026-11-30 (Additional Resources), fichiers et dossier sans droit d'écriture :
    - `mode=ro&immutable=1` lit une partie fermée, mais ignore le WAL. Sur une partie courte en cours ou plantée, il ne trouve même pas les tables ; sur une partie plus longue, dont SQLite a déjà reporté une partie du WAL (tous les 1 000 pages, soit environ 4 Mo), il rendrait sans erreur un dernier tick périmé ;
    - `mode=ro` lit une partie plantée, et une partie en cours dont le serveur écrit depuis un autre processus, quand `-wal` et `-shm` existent ; il échoue sur une partie fermée, et sur un `-wal` sans `-shm`, parce qu'il devrait créer `-shm`.
  - **Règle.** `run_info` ouvre le journal en `mode=ro` quand `orders.sqlite-wal` et `orders.sqlite-shm` existent tous les deux, et en `mode=ro&immutable=1` sinon : un `-wal` sans `-shm` a déjà été reporté, puisque SQLite ne supprime `-shm` qu'après le report. Si l'ouverture ou la lecture échoue (partie qui se ferme entre le test et l'ouverture, par exemple), `run_info` refait le choix une fois, puis rend `last_tick` à `None`. Pour une partie en cours, le dernier tick lu est le dernier tick enregistré.
  - **Limite.** Les essais retirent les droits d'écriture aux fichiers ; le service, lui, voit les parties jouées sur un montage en lecture seule (`ProtectHome=read-only`). D'après la documentation de SQLite, il traite les deux cas par le même repli sur un `-shm` en lecture seule (à partir de la version 3.22) ; le premier lancement réel de la construction le vérifie sur une partie jouée en cours (plan détaillé, point 13).
- **Le niveau 1 et le segment.** Le niveau 1, §3, exige que « DuckDB ne lit jamais un segment d'événements incomplet » et renvoie le moyen au niveau 2 de M2, sans définir le segment. Ce document le définit comme un seul fichier : le renommage atomique respecte l'exigence à la lettre, sans ADR.
- **Limite acceptée** (décision du propriétaire) : les neuf fichiers d'une partie sont renommés l'un après l'autre, à la fermeture comme à la régénération. Un programme qui lirait la partie entre deux renommages verrait certains types seulement, ou des types d'anciennes et de nouvelles versions. La page, la tâche `panneau` et les notebooks passent tous par le module de lecture, qui exige une partie complète ; un notebook qui explore avec DuckDB reçoit une connexion ouverte par `connect(run_dir)`, du même module, sur les seuls segments d'une partie complète. La fermeture d'une partie dure moins d'une seconde, et une régénération n'est lancée qu'à la main.
- **Régénération :** une partie plantée ne laisse aucun segment visible, et une partie aux segments illisibles ne peut pas être lue. Dans les deux cas, ses segments se régénèrent en rejouant son journal (niveau 1, §3 : « les événements non publiés sont régénérés »), par la commande `python -m fourx.tools.segments regenerer <dossier>`, que le propriétaire lance à la main et que la page affiche à côté de chaque partie à régénérer. La commande remplace les fichiers existants et :
  - prend le verrou de la partie sans attendre, et refuse le dossier s'il est déjà pris (partie en cours, ou autre régénération) ;
  - supprime les `.tmp` de ce seul dossier ;
  - refuse un journal dont la `rules_version` diffère de celle du code (niveau 1, §3 : rejouer « avec le code de la même `rules_version` »).

  La construction quotidienne ne régénère rien : elle ne modifie aucune partie jouée. Une partie générée n'a jamais besoin d'être régénérée : la suivante est jouée le lendemain.
- **Parties de M1 :** leurs fichiers `events.jsonl` ne sont pas convertis. La même commande régénère leurs segments à partir de leur journal, si leur `rules_version` est celle du code (niveau 1, §7).

### 4. Les métriques de l'économie

Les six métriques du niveau 1, §9.

- **Un seul chemin de calcul.** Pour les métriques, DuckDB ne sert qu'à lire les segments, dans le module de lecture (`read_events`), qui rend des objets `Event` triés par (`tick`, `seq`). Toutes les métriques sont calculées en Python sur ces objets, par une seule fonction, `compute` (`tools/metrics.py`, point 13). Elle appelle `window_stats` (M1), inchangée, pour l'émission, la destruction et la masse monétaire, et calcule le reste.
- **Des entiers.** Les rapports sont exprimés en pour mille, par une seule division entière (`//`) finale sur des entiers positifs ou nuls : la comparaison exacte de la tâche `panneau` ne dépend d'aucun arrondi de nombre flottant.
- **Non mesurable.** Une métrique dont le dénominateur est nul (aucune masse, aucun portefeuille) est « non mesurable », comme l'indice de prix tant qu'un minerai n'a jamais été vendu : elle est affichée ainsi, sans fourchette ni statut.
- **Fenêtres et fin de partie.** Les métriques sont calculées par fenêtre de 10 000 ticks (les fenêtres de M1) et sur la partie entière. La *fin de partie* est la fin de la fenêtre du dernier événement : la durée réelle d'une partie est une métadonnée, hors des événements. Un nombre de fenêtres différent entre deux parties est un écart.
- **Le registre.** Le compte *débité* est celui que l'argent quitte, et le compte *crédité* celui qu'il rejoint (`LedgerEntry`, `schema/ledger.py`).
- **Les portefeuilles comptés** sont les portefeuilles personnels qui ont au moins une écriture : les événements n'annoncent pas l'ouverture d'un compte. Dans la tranche 0, les comptes d'émission et de destruction ont des identifiants fixes (`ISSUANCE_ACCOUNT_ID`, `DESTRUCTION_ACCOUNT_ID`), et tous les autres sont des portefeuilles personnels ; un test vérifie cette règle. Quand un autre type de compte apparaîtra, un événement devra annoncer l'ouverture de chaque compte avec son type (Future Improvements).
- **Les prix.** Dans la tranche 0, chaque station rachète chacun des deux minerais (`ore_a`, `ore_b`) à un prix fixe, écrit dans les réglages (`station_ore_prices`, [niveau 2 de M1](./niveau-2-m1-noyau.md), Technical Plan, point 2) : `ore_a` de 8 à 12, `ore_b` de 12 à 18 selon la station. Le panier de l'indice (les minerais) vient de ces réglages, et non de la partie : pour une partie dont la `rules_version` diffère de celle du code, l'indice est « non mesurable ». C'est le paramètre `same_rules` de `compute` (point 13) : vrai si toutes les `rules_version` des événements sont égales à celle du code. Un monde ne compte que 2 ou 3 stations, qui prennent les premières lignes de `station_ore_prices` : celui de la graine 1 en a 2, aux prix (10, 15) et (12, 12) pour (`ore_a`, `ore_b`).

| Métrique | Par fenêtre | Sur la partie entière |
| :-- | :-- | :-- |
| masse monétaire (en unités de monnaie du jeu) | émission cumulée moins destruction cumulée en fin de fenêtre (définition de `window_stats`) ; par l'invariant 2 (point 5), elle est égale à la somme des comptes de portefeuille, de corporation et de séquestre. Sa *croissance* sur la fenêtre est affichée à côté : c'est elle qui a une fourchette (point 6) | valeur en fin de partie |
| émission et destruction par motif | somme des écritures dont le compte débité est le compte d'émission, et de celles dont le compte crédité est le compte de destruction, par motif (`window_stats`) | totaux de la partie, par motif et tous motifs confondus |
| indice de prix | somme des prix moyens des minerais, rapportée à celle de la fenêtre de base, en pour mille. Base : première fenêtre où chaque minerai a au moins une vente. Prix moyen d'un minerai : paiements bruts (avant taxe) ÷ quantités, sur la dernière fenêtre où il s'est vendu. Formule exacte sous le tableau. Non mesurable tant qu'au moins un minerai n'a jamais été vendu | valeur de la dernière fenêtre |
| vitesse de circulation | argent sorti des portefeuilles pendant la fenêtre (écritures dont le compte débité est un portefeuille), rapporté à la masse monétaire de fin de fenêtre, en pour mille | argent sorti des portefeuilles sur toute la partie, rapporté à la masse de fin de partie |
| part de l'argent inactif | somme des soldes des portefeuilles sans aucune écriture depuis plus de `idle_threshold_ticks` ticks (`T_inactif` du niveau 1), rapportée à la masse monétaire, en pour mille | valeur en fin de partie |
| inégalité des portefeuilles | coefficient de Gini des soldes en fin de fenêtre, en pour mille : 0 ‰ si tous les soldes sont égaux, et au plus `1000 × (n − 1) ÷ n` ‰ quand un seul des `n` portefeuilles détient tout (800 ‰ pour 5 portefeuilles). Formule sous le tableau | valeur en fin de partie |

- **Formule exacte de l'indice.** Pour chaque minerai `m` du panier, on note `Pₘ` et `qₘ` les paiements bruts et les quantités de la dernière fenêtre où il s'est vendu, `PBₘ` et `qbₘ` ceux de la fenêtre de base. On note `Qₘ` le produit des `q` des autres minerais, `QBₘ` le produit des `qb` des autres minerais, `Π q` le produit des `q` de tous les minerais, et `Π qb` celui des `qb`.
  L'indice vaut alors `1000 × Π qb × Σₘ (Pₘ × Qₘ) // (Π q × Σₘ (PBₘ × QBₘ))`, avec une seule division finale, pour que le résultat ne dépende d'aucun arrondi intermédiaire. Exemple de test : minerai A, 20 pour 1 unité (base : 10 pour 1 unité) ; minerai B, 15 pour 1 unité (base : 45 pour 3 unités) ; la somme des prix moyens vaut 35 contre 25, et l'indice 1 400 ‰.
- **Formule du Gini :** `Σᵢ Σⱼ abs(xᵢ − xⱼ) × 1000 // (2 × n × Σ x)`, sur les `n` portefeuilles comptés, de soldes `x`.
- **Indice non mesurable dans la tranche 0.** Sur la partie générée, seul l'`ore_b` se vend : l'indice y est toujours « non mesurable ». Il deviendra mesurable quand tous les minerais se vendront.
- **`T_inactif`** reçoit ici son nom définitif (Open Questions, tranchée le 2026-11-30) : `idle_threshold_ticks`, avec la valeur de 10 000 ticks, la taille d'une fenêtre. De l'argent qui n'a pas bougé pendant toute une fenêtre est inactif. C'est un paramètre d'analyse, pas un réglage du jeu : il vit avec les fourchettes (point 6), hors de `tunables.toml`, et ne change pas `rules_version`.
- La page, les notebooks, la tâche `panneau` et le test de recalcul (objectif 3) appellent tous `compute`.
- **Mesures sur la partie générée** (graine 1, 100 000 ticks, 2026-11-26, par un script exploratoire hors dépôt) :
  - 1 814 événements, dont 318 écritures et 159 ventes, toutes d'`ore_b`, à un prix moyen de 12 à 15 par unité selon les fenêtres ;
  - masse monétaire de 415 800 (première fenêtre) à 3 824 217 (dernière fenêtre) ;
  - vitesse de circulation de 111 ‰ (première fenêtre) à 7 ‰ (dernière fenêtre), parce que l'argent s'accumule et que seule la taxe sort des portefeuilles ;
  - argent inactif : 0 ‰ sur chaque fenêtre ;
  - inégalité : de 7 ‰ à 32 ‰ sur 5 portefeuilles.

  Ces mesures sont provisoires : elles sont refaites par `python -m fourx.tools.metrics <dossier>` au plan détaillé, point 9, écrites au compte rendu de M2, et les fourchettes mesurées sont revues si elles diffèrent.

### 5. Les invariants de la partie générée

Les trois invariants du niveau 1, §4 :
1. la somme de tous les comptes vaut zéro (partie double) ;
2. la masse monétaire d'un tick est égale à celle du tick précédent, plus l'émission du tick, moins la destruction du tick ;
3. les biens se conservent : aucune quantité n'est négative, et le minerai extrait est égal au minerai stocké, plus le minerai transporté (en soute), plus le minerai vendu (termes du niveau 1, §4). *(Remplacé à partir de J1 : voir l'[ADR 0011](../adr/0011-conservation-des-biens.md).)*

- **À la fin de M1,** `step` ne vérifie aucun invariant. Ils sont vérifiés dans les tests, par deux copies de la même logique : `verifier_invariants` dans `tests/scenarios/steps/steps_noyau.py`, et `tests/proprietes/test_proprietes.py`.
- **À M2,** un seul vérificateur de `tools`, `InvariantChecker`, vérifie les trois invariants. On le crée sur l'état initial de la partie ; à chaque tick, `check(before, after, events)` reçoit l'état avant et après le tick et les événements du tick, et rend les violations trouvées. Le vérificateur tient des totaux cumulés depuis le début de la partie. L'invariant 3 y est vérifié sur ces totaux, comme dans `verifier_invariants` : la soute initiale, plus le minerai des fins de minage, plus le minerai des minages en cours, est égale à la soute actuelle plus le minerai vendu ; le minerai extrait se lit ainsi dans les fins de minage et les minages en cours, pas dans la seule soute. Il contrôle aussi, au titre de l'invariant 2, à chaque tick, que les compteurs cumulés du registre (`issued_by_reason`, `destroyed_by_reason`) ont augmenté du montant des écritures d'émission et de destruction du tick, avec les textes de violation « compteur d'émission et écritures du tick différents » et « compteur de destruction et écritures du tick différents », que `verifier_invariants` produit déjà et qu'attend le canari `vente-sans-taxe-ecrite`. Les deux copies de test appellent ce vérificateur à la place de leur propre logique ; `tests/proprietes/test_proprietes.py` garde ses contrôles propres (capacité des soutes, budget, suite des `seq`).
- **Accès aux états de chaque tick.** `Game` reçoit une fonction de rappel facultative, `on_tick(before, after, events)`, appelée à chaque tick avec l'état avant, l'état après et les événements du tick. La partie générée s'en sert pour appeler le vérificateur, et écrit les violations (invariant, tick, détail) dans `invariants.jsonl`, dans le dossier de la partie ; le fichier est vide s'il n'y en a pas, et il n'est écrit qu'à la fin de la partie.
- **Pourquoi :** la tâche `panneau` vérifie ainsi les invariants de la partie de la branche avant la fusion (point 7), et la partie générée de chaque jour vérifie le code de `main` du jour.
- **Invariant non vérifiable :** si `invariants.jsonl` manque, ou si la partie générée n'est pas complète, les invariants n'ont pas pu être vérifiés ; la page les compte comme violés (rouge). C'est l'interprétation retenue de la règle du niveau 1, §9.
- **Pas de vérification à partir des seuls événements.** Le registre refuse déjà un montant nul ou négatif, et une écriture dont le compte débité est aussi le compte crédité (`post`, `core/ledger.py`) ; et la somme des soldes reconstitués à partir des écritures vaut toujours zéro, puisque chaque écriture débite et crédite le même montant. Vérifiées à partir des événements, ces règles ne pourraient jamais échouer.

### 6. Les fourchettes

Chaque métrique mesurable de l'économie a une *fourchette de métrique* par fenêtre ; la fraîcheur des contrôles de nuit a la sienne, sans fenêtre (point 8). Toutes vivent dans `src/fourx/tools/ranges.py` (et non dans `tunables.toml`), extrémités incluses. Ce sens du mot diffère des fourchettes de génération du monde de l'ADR 0004, qui sont des réglages. Les fourchettes de l'économie sont dérivées de la partie générée (graine 1, ses PNJ, les réglages), selon la méthode de M1 : par raisonnement quand c'est possible, sinon par mesure avec une marge écrite. `ranges.py` n'importe que les réglages et les types. Une fourchette calculée à partir des réglages change avec eux : ce changement passe par `RULES_REVISION`, donc par l'étiquette « version changée » (point 7).

- **Masse monétaire et émission :** les fourchettes de M1 ([niveau 2 de M1](./niveau-2-m1-noyau.md), plan détaillé, point 27 ; fichier `tests/economie/bornes.py`), reprises sans changement. Celle de la masse porte sur sa *croissance* par fenêtre, de 0 à l'émission maximale `emission_max` de M1, et non sur sa valeur, qui croît sans plafond. Celle de l'émission porte sur l'émission d'une fenêtre dont le motif est la vente de minerai (`ORE_SALE`), de 1 à `emission_max`. Un test, créé au plan détaillé, point 10, et protégé au plan détaillé, point 12 bis, vérifie qu'elles restent égales à celles de `tests/economie/bornes.py`.
- **Destruction :** M1 n'a pas de fourchette mais une règle : la destruction d'une fenêtre est égale à la somme des taxes des ventes de la fenêtre. M2 la reprend comme une métrique, l'*écart entre la destruction et les taxes* d'une fenêtre, de fourchette 0 à 0 : la règle violée est ainsi une métrique hors fourchette, au sens du niveau 1, §9. À partir de [J1](./niveau-2-j1-commerce.md), les achats aux stations détruisent aussi de l'argent : l'écart devient « destruction − taxes − achats ».
- **Indice de prix :** la somme des prix moyens d'une fenêtre est comprise entre la somme des prix minimaux des stations du monde et celle des prix maximaux. La fourchette va donc de `1000 × Σ prix minimaux ÷ Σ prix maximaux` à `1000 × Σ prix maximaux ÷ Σ prix minimaux`, les sommes portant sur les minerais du panier et les stations de l'état initial. Monde de la graine 1 : somme des prix minimaux 10 + 12 = 22, somme des prix maximaux 15 + 12 = 27, donc de 1000 × 22 ÷ 27 = 814 ‰ à 1000 × 27 ÷ 22 = 1 227 ‰ (divisions entières, calculées le 2026-11-30). Sans objet tant qu'il est non mesurable.
- **Vitesse de circulation :** de 0 au plus grand rapport `1000 × t ÷ (q × p − t)`, pris sur les prix `p` des stations de l'état initial et sur les quantités `q` de 1 à la capacité de la soute (`cargo_capacity`), avec `t = ⌈q × p × tax_rate_bp ÷ 10 000⌉`.
  - `⌈ ⌉` désigne l'arrondi vers le haut, comme le fait `step` (`mul_div_ceil`) ; la taxe est exprimée en points de base (1 000 points = 10 %).
  - Raison : la taxe est le seul flux qui sort des portefeuilles dans la tranche 0, et la masse de fin de fenêtre contient au moins les paiements nets de taxe de la fenêtre ; la vitesse est donc au plus le plus grand rapport taxe ÷ paiement net d'une seule vente.
  - Monde de la graine 1 et réglages actuels (`tax_rate_bp` = 1000) : 200 ‰, atteint pour une vente d'une unité à 12 (taxe 2, net 10 ; calculé le 2026-11-30). `ranges.py` calcule cette borne à partir de l'état initial et des réglages.
- **Part de l'argent inactif :** de 0 à 100 ‰. Mesurée : 0 ‰. Elle détecte un PNJ qui s'arrête après avoir vendu, tant que la part de son solde dans la masse reste au-dessus de 100 ‰ ; comme la masse croît, cette part baisse avec le temps. Elle ne détecte pas un PNJ qui n'a jamais vendu, dont le portefeuille n'a aucune écriture (Risks & Mitigations).
- **Inégalité :** de 0 à 100 ‰. Mesurée : de 7 à 32 ‰ ; marge d'un facteur 3 environ.

`ranges.py` n'est pas un chemin protégé (décision du propriétaire, 2026-11-27) : une fourchette se modifie dans une pull request de fonctionnalité ordinaire. Le contrôle de garde pose alors l'étiquette « fourchettes changées » (point 7).

### 7. Le panneau de métriques en CI

- **Les cinq grandeurs.** Une *grandeur du panneau* est une métrique comparée entre la branche et `main` : masse monétaire, émission totale, destruction totale, inégalité et vitesse de circulation, chacune par fenêtre et sur la partie entière. Deux métriques de la page en sont exclues : l'indice de prix, non mesurable dans la tranche 0, et la part de l'argent inactif, nulle sur la partie générée. Toutes deux restent sur la page (décision du propriétaire, confirmée le 2026-11-27).
- **Les deux versions du code comparées.** Côté branche, le commit de fusion de la pull request dans `main`, que GitHub prépare et que la tâche récupère par défaut ; côté `main`, son premier parent, récupéré dans un dossier à part (worktree), avec son propre environnement Python. La comparaison porte ainsi exactement sur ce que la pull request ajoute à `main`. Le contrôle de garde lit, lui, les versions de la tête de la branche et de `main` (il ne récupère jamais le code de la branche) : sur une branche en retard sur `main`, il peut signaler une version que `main` a changée entre-temps ; l'étiquette disparaît quand la branche est mise à jour.
- **Chaque côté calcule ses grandeurs.** La commande `python -m fourx.tools.panel jouer <dossier des parties>`, lancée de chaque côté, joue la partie générée (point 12) dans un nouveau dossier de partie, lit ses segments, calcule les cinq grandeurs avec ce même code, écrit `grandeurs.json` dans le dossier de la partie (format au point 13 : des entiers, `null` pour une valeur non mesurable) et affiche le chemin de ce dossier. Elle écrit aussi `invariants.jsonl` (point 5). Elle refuse de tourner si `PYTHONHASHSEED` n'est pas fixé.
- **Un script de `main` compare.** La tâche `panneau` de `ci.yml` ne tourne que sur les pull requests, avec une durée maximale de 10 minutes et `PYTHONHASHSEED` fixé à 0 (point 12). Elle lance `.github/scripts/panneau_local.py`, qui extrait le premier parent dans un worktree, y installe les dépendances, joue la partie dans chaque version du code, puis lance le script de comparaison de la copie de `main`, `.github/scripts/panneau.py`, en Python de la bibliothèque standard. Ce script :
  1. lit les quatre versions dans les deux versions du code (ci-dessous) ;
  2. lit les deux `grandeurs.json` et le `invariants.jsonl` de la branche ;
  3. écrit le *panneau* en Markdown sur sa sortie, que la tâche ajoute au résumé : en tête, les versions changées, avec l'ancienne et la nouvelle valeur ; puis un tableau de la partie entière (grandeur, `main`, branche, écart) ; puis les seules fenêtres en écart ; puis les violations d'invariants de la branche s'il y en a ;
  4. échoue (code 1, « violation d'invariant dans la partie de la branche ») si la partie de la branche viole un invariant, quelles que soient les versions ;
  5. échoue (code 1, « grandeurs différentes sans changement de version ») si une grandeur diffère, sur une fenêtre ou sur la partie entière (une clé présente d'un seul côté est un écart), et qu'aucune version n'a changé ; si une version a changé, il affiche l'écart et réussit (code 0) ;
  6. échoue (code 2) sur une entrée manquante ou illisible : `grandeurs.json` ou `invariants.jsonl` absent, constante de version introuvable.
- **Ce que garantit ce partage.** La règle de décision vient toujours de `main`. Une erreur dans le code de métriques de la branche change ses grandeurs : elle apparaît comme un écart, donc comme un échec, sauf si l'auteur augmente une version, ce que le propriétaire voit en tête du résumé et par l'étiquette. Une correction voulue d'une métrique s'annonce de la même façon, par `PANEL_REVISION`. Le format des événements n'intervient pas dans la comparaison : la tâche compare toujours, même quand `EVENT_SCHEMA_VERSION` change. Ce n'est pas une protection contre un code de branche délibérément conçu pour tromper la comparaison (modèle de menace, Overview).
- **Les versions.** Quatre constantes sont lues dans le texte du code, sans l'exécuter : `RULES_REVISION` (`core/version.py`, qui entre dans `rules_version`), `POLICY_VERSION` (`policies/scripted_miner.py`), `EVENT_SCHEMA_VERSION` (`schema/events.py`) et `PANEL_REVISION` (`tools/generated_game.py`). Un seul lecteur, `.github/scripts/versions.py`, en bibliothèque standard, sert au script de comparaison et au contrôle de garde. Il accepte une ligne de la forme `NOM = <entier>` ou `NOM: int = <entier>` (la forme que lit déjà le contrôle de garde pour `RULES_REVISION`) et rend `None` si la constante est absente ou écrite deux fois, ou si le fichier est vide ; chaque appelant décide quoi en faire (le script de comparaison échoue, le contrôle de garde l'écrit comme aujourd'hui pour `RULES_REVISION`).
- **Un changement voulu sans version.** Un changement de l'hôte des PNJ, du serveur (la séquence dans laquelle il soumet les ordres à `step`), de l'assemblage de la partie générée ou du calcul d'une grandeur peut déplacer les grandeurs sans qu'aucune autre version ne couvre ce changement. L'auteur augmente alors `PANEL_REVISION` de un.
- **Signal du contrôle de garde** (objectif 9). Le contrôle de garde est lancé depuis le code de `main`, sans exécuter la branche, comme à M0. Il lit les quatre constantes par le même lecteur, et n'écrit dans la description que leurs valeurs entières, jamais un texte venu de la branche.
  - Si l'une a changé, il pose l'étiquette « version changée » et écrit en tête de la description, dans un bloc délimité comme celui des chemins protégés, la liste des versions changées, avec un renvoi en texte au résumé de la tâche `panneau`, qui montre l'écart.
  - Si `src/fourx/tools/ranges.py` a changé, il pose l'étiquette « fourchettes changées ».
- **Canari.** Le canari `metrique-sans-version` de la suite de nuit change le comportement des PNJ sans changer de version : la commande `panneau` des canaris (`panneau_local.py`) doit échouer avec le message « grandeurs différentes sans changement de version ».
- La tâche écrit dans son résumé, pas dans un commentaire : aucune permission d'écriture n'est nécessaire.
- **Devenir obligatoire.** À la fin de M1, la liste des contrôles obligatoires compte 12 contrôles, dont `rejeu` (le rejeu de la partie générée) et `tests-outillage` (les tests de l'outillage). Elle est tenue aux endroits suivants :
  - `.github/protection-main.json`, le fichier de référence ;
  - la tâche `protection` de `nuit.yml`, qui compare chaque nuit la protection réelle à ce fichier ;
  - la copie `REFERENCE_PROTECTION` du hook Claude Code (`.claude/hooks/garde_commandes.py`), que le hook compare à ce même fichier.

  Une quatrième copie, `OBLIGATOIRES`, vit dans `tests/outillage/test_workflows.py`. Passer à 13 contrôles demande de modifier `.github/protection-main.json`, `tests/outillage/test_workflows.py` et `.claude/hooks/garde_commandes.py` dans la même pull request protégée ; `nuit.yml` ne change pas. Le propriétaire modifie lui-même la copie du hook, car il est seul à éditer `.claude/`. La durée de la tâche est mesurée en CI dans cette même pull request : si elle dépasse 5 minutes, la tâche `panneau` n'est pas ajoutée aux contrôles obligatoires et le choix des parties générées est revu. Sinon, le propriétaire applique la protection ; l'agent de code ne la modifie jamais (CLAUDE.md).

### 8. La page d'accueil

- **Production :** une commande de `tools` écrit un dossier statique : `index.html`, et un notebook marimo exporté en HTML par section (trois : `notebooks/economie.py`, `notebooks/parties.py`, `notebooks/avancement.py`). Chaque notebook reçoit ses entrées en paramètres : les dossiers de parties, ou, pour l'avancement, le fichier `github.json` des données GitHub déjà lues pour la page. L'export contient les sorties calculées (Additional Resources). Chaque métrique de la page est un lien vers le notebook qui la calcule, avec la même fonction (Technical Plan, point 4). Les notebooks n'appellent que des fonctions de `tools` ; ils vivent hors du paquet, et un test vérifie qu'ils n'importent rien d'autre du projet.
- **Métadonnées,** lues hors des événements et donc hors de l'objectif 3 et de la règle de l'objectif 4 sur les notebooks : pour une partie, la date (nom horodaté du dossier), la graine (instantané) et la durée en ticks (dernier tick du journal), lues par `run_info` (point 3), et affichées comme manquantes quand leur fichier manque ; pour la page, l'heure de construction et la place occupée.
- **Textes affichés.** Toute chaîne qui n'est pas écrite dans le code de la page est *échappée*, c'est-à-dire transformée pour s'afficher comme du texte sans être interprétée comme du HTML ou un script : la page est écrite en Python de la bibliothèque standard, et chaque valeur insérée passe par `html.escape`. Les nombres sont écrits sans séparateur de milliers. Cela couvre les titres de pull request (écrits par n'importe qui sur un dépôt public), les causes d'échec lues dans `construction.json` et les chemins. Le notebook d'avancement affiche les textes venus de GitHub en texte brut, jamais en Markdown.
- **Section « économie et jeu » (avec statut) :** la dernière partie générée. Ses fourchettes sont calculées par `metric_ranges` sur le monde de la partie générée, `world.generate(1, tunables)`, et sur `npc_count(1, tunables)` PNJ (point 12) : elles ne dépendent pas du dossier de la partie, qui peut n'avoir que son dossier `events/` (objectif 3).
  - rouge si `invariants.jsonl` contient une violation, ou si les invariants n'ont pas pu être vérifiés (point 5), ou si la construction a échoué en jouant la partie générée (point 9). La cause est écrite : invariant et tick, « partie générée incomplète » ou « construction en échec » ;
  - orange si une métrique mesurable sort de sa fourchette sur une fenêtre (l'écart entre la destruction et les taxes compris) ;
  - vert sinon. Les contrôles de nuit ne comptent pas ici : le niveau 1, §9, les rattache à l'avancement du projet.
- **Section « parties jouées » (sans statut) :** pour chaque partie de `.worktrees/stable/runs/`, ses métadonnées et les six métriques sur la partie entière. Une partie incomplète est marquée « en cours » (verrou pris), « sans segments : à régénérer », « segments illisibles : à régénérer » ou « régénération impossible : `rules_version` différente ». À côté d'une partie à régénérer, la page affiche la commande à lancer.
- **Section « avancement du projet » :**
  - le statut se lit sur l'*exécution* (le passage complet d'un fichier de CI, `ci.yml` ou `nuit.yml`, sur GitHub Actions), pas sur chaque tâche. Pour `ci.yml`, les tâches réservées aux pull requests, sautées par GitHub après un push vers `main`, ne comptent pas ;
  - le *résultat net* d'un fichier de CI est celui de sa dernière exécution terminée sur la branche `main` qui a réussi ou échoué : `success`, `failure`, `timed_out` (durée dépassée) ou `startup_failure` (échec au démarrage). Une exécution plus récente annulée ou sautée ne le masque pas ;
  - rouge si un résultat net est `failure`, `timed_out` ou `startup_failure` : c'est un contrôle après fusion en échec ;
  - rouge aussi si l'état des contrôles après fusion ne peut pas être lu, avec sa cause (« réseau injoignable », « API GitHub en erreur », limite de requêtes comprise, ou « aucun résultat net dans les 50 dernières exécutions »). Comme un invariant non vérifiable (point 5), un contrôle illisible compte comme en échec ;
  - orange si la *fraîcheur des contrôles de nuit* sort de sa fourchette : l'âge de l'exécution qui donne le résultat net de `nuit.yml`, de 0 à 48 h. Une série d'annulations fait donc passer à l'orange au bout de 48 h ;
  - vert sinon ;
  - sans statut : le jalon en cours (ligne « Jalon en cours : … » de `docs/feuille-de-route.md`, lue dans le clone), les pull requests ouvertes (titre, âge), et les fusions des sept derniers jours.
- **Relancer :** quand une section n'est pas verte, la page affiche la commande qui relance la construction (`systemctl --user start fourx-accueil.service`).
- **Âge de la page :** l'heure de construction est écrite en tête de la page. Un script dans la page la compare à l'heure d'ouverture et affiche, au-delà de 48 h, un bandeau orange « Données de plus de 48 h ». Les statuts des domaines ne changent pas. C'est aussi par ce bandeau qu'apparaît une construction qui échoue avant d'écrire la page (point 9).
- **Place occupée :** écrite en tête de la page, sans statut, pour les parties générées et pour les parties jouées (point 11). Si la dernière partie générée dépasse 52 Mo, la page écrit « budget dépassé » à côté.

**(amendement 1, précisé)** Le texte d'origine du point 8 reste en vigueur pour le contenu de la page : sections, métadonnées, règles des statuts et causes, commande de relance, âge de la page, place occupée, notebooks. Le lien vers les notebooks est porté par les éléments que nomment l'objectif 4 précisé et le CUJ 5 précisé. Cinq passages sont remplacés :
- « Les nombres sont écrits sans séparateur de milliers » : les nombres *affichés* portent un séparateur et leur unité (point 8 bis) ; la valeur brute, entière et sans séparateur, est portée par l'attribut `data-valeur`. Le texte des causes n'est pas reformaté (objectif 14).
- « la page est écrite en Python de la bibliothèque standard » : la structure de la page reste écrite en Python de la bibliothèque standard, avec `html.escape` ; les graphiques sont produits par Plotly (point 8 bis).
- « un bandeau orange « Données de plus de 48 h » » : le bandeau commence toujours par ce libellé, suivi de la cause probable, de la commande de relance et de celle qui donne la cause d'un échec (point 8 bis).
- « Une partie incomplète est marquée « en cours » […] ou « régénération impossible : `rules_version` différente » » : l'état s'affiche en badge abrégé (« en cours », « à régénérer », « régénération impossible ») ; le libellé complet d'origine reste écrit sous le badge.
- « les fusions des sept derniers jours » : les fusions des sept jours complets qui précèdent le jour de lecture, et celles du jour de lecture, montrées à part (point 13, `merged` ; choix du propriétaire du 2026-12-02, alternative AR).

### 8 bis (amendement 1). La présentation de la page

Décisions du propriétaire du 2026-12-01 : les graphiques sont produits par une bibliothèque, **Plotly** (alternatives AJ, AK et AL ; AN et AO, ajoutées par l'agent de code après l'étape 7 de la revue, n'ont pas été présentées au propriétaire) ; la valeur brute lue par les tests vit dans un attribut **`data-valeur`** (alternative AM). Décisions du 2026-12-02, pendant la revue : le chiffre en tête d'une carte est sa valeur **sur la partie entière**, au sens du point 4 (alternative AP) ; le **thème sombre est gardé**, et les figures suivent le thème (alternative AQ) ; la **fenêtre des fusions** couvre les sept jours complets qui précèdent le jour de lecture, et le jour de lecture à part (alternative AR).

**Vue d'ensemble.** La page suit la maquette validée ([accueil-m2.html](./maquettes/accueil-m2.html)). Elle reste un dossier statique, écrit par `python -m fourx.tools.homepage` pendant la construction quotidienne, et lu dans le navigateur du portable, sans accès au réseau. En cas d'écart, le texte de ce document l'emporte sur la maquette, qui fixe la disposition et l'allure générale. Les textes de présentation que ce document ne fixe pas sont ceux de la maquette : noms des séries, libellés des fenêtres sur les axes et dans les tableaux (« 10001-20000 », comme dans la cause), contenu des bulles, phrases d'introduction ; une valeur absente (graine ou ticks à `None`, partie incomplète) s'écrit « — ». Écarts voulus :
- acceptés par le propriétaire le 2026-12-01, à la fin de la rédaction : les liens vers les notebooks (paragraphe « Structure de la page ») ; les huit valeurs des parties jouées ; la frise jusqu'à M6 ; les libellés de statut (« Statuts en français ») ; la carte de l'écart entre la destruction et les taxes ; le rendu des figures par Plotly (bulles, axes, marges), qui diffère du dessin SVG de la maquette ;
- décidés par le propriétaire le 2026-12-02 : le chiffre en tête des cartes, sur la partie entière (alternative AP) ; la fenêtre des fusions, avec le jour de lecture à part (alternative AR) ;
- proposés par l'agent de code pendant la revue, et acceptés par le propriétaire le 2026-12-02, à l'étape 8 : les quatre états des nuits ; la graine dans le tableau des parties jouées ; le badge abrégé ; les couleurs des séries (« Couleurs ») ; la bande légendée « fourchette de l'émission » ; les dates du notebook d'avancement en UTC et son titre devenu approximatif (« Dates »).

```text
  segments de la partie générée ─┐
  dossiers des parties jouées ───┤        fourx.tools.homepage
  construction.json ─────────────┤     ┌─────────────────────────────┐
  github.json ───────────────────┴──►  │ compute, statuts, valeurs   │  (inchangé)
     ▲ (workflows, nights,             │ figures (tools/figures.py)  │  (nouveau)
     │  milestones, fusions)           │ structure HTML + html.escape│
  fourx.tools.github_status            └──────────────┬──────────────┘
     ▲                                                ▼
  API GitHub, feuille de route du clone   observabilite/accueil/
                                            index.html      structure, tuiles, cartes, figures
                                            plotly.min.js   script de Plotly, copié du paquet
                                            economie.html, parties.html, avancement.html (notebooks)
```

**Plotly.**
- Version `plotly==7.1.0`, la plus récente que permet `exclude-newer = "2026-10-28"` ; elle n'ajoute que `plotly` à `uv.lock`, ses dépendances y étant déjà (Additional Resources).
- Elle entre dans le groupe `notebooks` de `pyproject.toml`, à côté de marimo : la construction et la CI installent ce groupe par défaut (`default-groups`). `figures` importe Plotly, et `homepage` importe `figures` normalement : le groupe `notebooks` est installé partout (construction, CI, contrôle de mutation).
- Plotly 7.1.0 ne livre pas d'annotations de types (`py.typed`) : `mypy.ini` reçoit une exception pour `plotly.*` (plan détaillé, point 12 quater).
- Le paquet contient son script, `plotly.min.js` (4 815 814 octets) : `homepage` l'écrit dans le dossier de la page, et la page le charge par une seule balise `<script>` dans son en-tête. Aucune ressource n'est chargée depuis le réseau, et la page n'écrit aucune adresse `http` (Additional Resources).

**Figures.** Les figures sont construites dans un module à part, `tools/figures.py`, par des fonctions qui ne reçoivent que des valeurs déjà calculées : les `WindowMetrics` de `compute` et les fourchettes de `generated_game_ranges` pour l'économie, `GithubState` pour l'avancement. Aucune métrique n'est calculée deux fois. `homepage` insère chaque figure dans la page avec un identifiant fixe, qui rend la page identique d'une construction à l'autre pour les mêmes entrées. Le survol d'une fenêtre, ou d'un jour, affiche ses chiffres dans une *bulle* (l'infobulle de la figure). Les figures n'offrent pas d'autre interaction : ni barre d'outils, ni export, ni zoom, ni glisser, ni clic sur la légende (Non-Goals). La configuration précise est au plan détaillé, point 12 sexies.

**Couleurs.**
- Deux couleurs de séries, `#2f84e4` (bleu) et `#ee6b2a` (orange), vérifiées le 2026-12-01 sur le fond clair (`#ffffff`) et sur le fond sombre (`#191919`) : elles restent distinctes sous simulation de daltonisme (écart de couleur ΔE de 26,4), et leur contraste est d'au moins 3:1 sur chaque fond (mesures dans Additional Resources).
- La fourchette est une bande verte transparente, légendée « fourchette admise » (« fourchette de l'émission » sur la carte « émission et destruction », où elle ne s'applique pas à la destruction). La bande est une trace remplie, pour pouvoir être légendée : la légende montre toujours la bande, et les séries à partir de deux. Une fenêtre hors fourchette est marquée par une croix dans la couleur d'avertissement `#fbb315`. Cette couleur n'atteint pas 3:1 sur le fond clair : elle est toujours doublée par la forme de la croix et par la mention écrite.
- Le texte, la grille et les axes des figures prennent un gris neutre, `#7f7f7f`, à fond transparent : contraste de 4,0:1 sur le fond clair et de 4,39:1 sur le fond sombre, au-dessus du seuil de 3:1 du WCAG pour les éléments graphiques, mais sous son seuil de 4,5:1 pour le texte courant (aucun gris ne l'atteint sur les deux fonds à la fois ; Additional Resources). Une règle de la feuille de style de la page, marquée `!important` pour prendre le pas sur les couleurs que Plotly écrit dans les éléments, recolore en plus ces éléments dans la couleur de texte secondaire et de grille du thème actif (celles de la maquette) ; si elle ne s'appliquait plus après une mise à jour de Plotly, le gris garderait ses contrastes de 4,0:1 et 4,39:1.

**Statuts en français.** Le `level` de `Status` donne le libellé et la pastille, partout où un statut s'affiche dans la page (le notebook d'avancement, inchangé, garde la valeur interne) :

| `level` (`data-statut`) | Libellé | Pastille |
| :-- | :-- | :-- |
| `green` | Bon | ✓ sur fond vert |
| `orange` | À surveiller | ! sur fond orange |
| `red` | En échec | ✕ sur fond rouge |

**Structure de la page.** De haut en bas :
- **En-tête :** titre, heure de construction en français et à l'heure de Paris (balise `<time>` dont l'attribut `datetime` reste en UTC), âge de la page calculé à l'ouverture, place occupée en Mo (1 Mo = 10⁶ octets, comme le budget du point 11), avec « budget dépassé » le cas échéant, bouton du thème. Le thème par défaut est celui du système (`prefers-color-scheme`) ; le choix du bouton ne vaut que pour l'ouverture en cours.
- **Bandeau des 48 h :** règle inchangée (point 8) ; texte : « Données de plus de 48 h : la construction quotidienne n'a pas tourné, ou a échoué. Lancez `systemctl --user start fourx-accueil.service` ; en cas d'échec, `journalctl --user -u fourx-accueil.service` en donne la cause. »
- **Trois tuiles :** une par section, chacune un lien vers sa section. Les tuiles des deux sections qui ont un statut l'écrivent par son libellé et sa pastille, suivis de la phrase de cause en texte simple ; celle de « parties jouées », sans statut, donne le nombre de parties par état, avec les libellés complets des états (`ETATS`), séparés par « ; », les états sans partie omis. Les tuiles ne portent ni `data-domaine`, ni `data-cause`, ni `data-cle` : les étapes des scénarios refusent un domaine en double, une cause hors de l'élément d'un domaine, et une clé en double.
- **En-tête de chaque section qui a un statut :** l'élément de la section porte `data-domaine` et `data-statut` ; son titre porte la pastille et le libellé ; suit l'élément `data-cause`, puis la commande de relance si la section n'est pas verte (point 8).
- **Section « économie et jeu »** (`data-domaine="economie"`) : en tête, le nom et la date de la partie générée montrée. Puis une carte par ligne du tableau ci-dessous, dans cet ordre ; **ce tableau fait foi** pour le contenu de chaque carte. Chaque carte donne son nom, qui est un lien vers `economie.html` (CUJ 5), puis sa question, sa figure s'il y en a une, et les éléments que le tableau lui donne : chiffre en tête, mention de fourchette, tableau repliable de ses chiffres par fenêtre (`<details>`), dont chaque cellule porte `data-cle="economie/<partie>/<clé>/<premier tick>"` et `data-valeur`. Ces valeurs par fenêtre sont hors du test de l'objectif 4, qui compare au notebook les seules clés de `page_values` ; elles sont vérifiées contre `compute` (objectif 12). La figure d'une carte a pour identifiant `figure-economie-<clé de la carte>`.
  - La mention vaut « hors fourchette sur la fenêtre 10001-20000 » (ou « sur les fenêtres 10001-20000, 30001-40000 », fenêtres séparées par « , ») dès qu'une fenêtre sort de la fourchette, et « dans la fourchette sur les N fenêtres » sinon, N comptant les seules fenêtres mesurables (« dans la fourchette sur la fenêtre » s'il n'y en a qu'une). Elle vient de `windows_out_of_range` (point 13), la fonction sur laquelle repose aussi le statut orange, et écrit les fenêtres sous la même forme que la cause.
  - Une fenêtre non mesurable laisse un trou dans la courbe et n'entre pas dans la mention ; une carte ne devient « non mesurable », sans graphique, que si toutes ses fenêtres le sont. Elle garde alors son chiffre en tête, écrit « non mesurable », avec `data-cle` et `data-valeur`, et son tableau par fenêtre, dont chaque cellule vaut « non mesurable », et donne sa raison, constante par métrique : « au moins un minerai n'a jamais été vendu » pour l'indice de prix ; « aucune masse monétaire ou aucun portefeuille » pour la vitesse, l'argent inactif et l'inégalité.
  - La hauteur des figures est fixée à 200 px, comme dans la maquette.

  | Carte (clé de la carte) | Chiffre en tête : clé de `page_values` et libellé | Figure et clés par fenêtre (`data-cle`) | Fourchette tracée et mention | Tableau par fenêtre | Question affichée |
  | :-- | :-- | :-- | :-- | :-- | :-- |
  | masse monétaire (`money_supply`) | `money_supply`, « en fin de partie » | ligne (`money_supply`) | aucune ; pas de mention | oui | Combien d'argent existe dans le jeu, en fin de fenêtre ? |
  | croissance de la masse (`money_supply_growth`) | aucun : la masse de fin de partie est sur la carte précédente | barres (`money_supply_growth`) | `money_supply_growth` ; mention | oui | Combien d'argent chaque fenêtre a-t-elle ajouté ? |
  | émission et destruction (`issued_destroyed`) | `issued` et `destroyed`, « sur la partie entière, tous motifs » | barres groupées : émission de la vente de minerai (`issued_ore_sale`) et destruction de la taxe (`destroyed_sale_tax`) | `issued_by_reason` sur l'émission ; mention | oui, deux colonnes | D'où vient l'argent, et où disparaît-il ? |
  | écart entre la destruction et les taxes (`destruction_tax_gap`) | `destruction_tax_gap`, « sur la partie entière » | aucune figure ; clés par fenêtre `destruction_tax_gap` | `destruction_tax_gap` (0 à 0) ; mention | oui | La destruction est-elle égale aux taxes ? |
  | vitesse de circulation (`velocity`) | `velocity`, « sur la partie entière : argent sorti des portefeuilles, rapporté à la masse de fin de partie » | ligne (`velocity`) | `velocity` ; mention | oui | Quelle part de l'argent change de main pendant chaque fenêtre ? |
  | inégalité des portefeuilles (`inequality`) | `inequality`, « en fin de partie » | ligne (`inequality`) | `inequality` ; mention | oui | L'argent est-il réparti également entre les PNJ ? |
  | part de l'argent inactif (`idle_share`) | `idle_share`, « en fin de partie » | ligne (`idle_share`) | `idle_share` ; mention | oui | Quelle part de l'argent dort depuis plus d'une fenêtre ? |
  | indice de prix (`price_index`) | `price_index`, « dernière fenêtre » (c'est aussi sa valeur sur la partie entière, point 4) | ligne (`price_index`), ou carte « non mesurable » | `price_index` ; mention sur les fenêtres mesurables | oui | Les prix du minerai montent-ils ou baissent-ils ? |

- **Section « avancement du projet »** (`data-domaine="avancement"`) :
  - la frise des jalons M0 à M6, lue dans `milestones` : « livré » s'affiche comme fait, le jalon de la ligne « Jalon en cours » comme en cours, les autres comme à venir avec leur statut ; un jalon « livré » s'affiche fait même s'il est encore désigné en cours, et sans ligne « Jalon en cours », aucun jalon n'est mis en avant ;
  - un repère pour chaque jour de `nights` : réussi, échoué, aucun passage abouti, ou pas encore passé (le jour de lecture, avant toute exécution terminée). Les nuits n'ont qu'un résultat par jour, et le jour de lecture y reste « pas encore passé » tant que la nuit n'a pas tourné : il n'y a pas, comme pour les fusions, de barre partielle à isoler ;
  - la fraîcheur des contrôles de nuit, en heures et minutes, lien vers `avancement.html` ;
  - une figure des fusions par jour (`figure-avancement-merged`) : les sept jours complets qui précèdent le jour de lecture, puis le jour de lecture en huitième barre, distinguée et libellée « aujourd'hui, en cours » (la construction de 03 h 00 n'en voit que les premières heures) ; sa bulle liste les pull requests du jour, et la même liste reste écrite en HTML sous la figure (`<details>`), lisible sans script ; si `merged_truncated` est vrai, la page écrit « liste tronquée » sous la figure ;
  - les pull requests ouvertes.
- **Section « parties jouées »** (sans statut) : un tableau, la plus récente en premier, avec ces colonnes : date de début ; graine ; ticks joués, avec une barre proportionnelle aux ticks de la partie la plus longue ; état en badge, avec le libellé complet dessous et la commande de régénération sous une partie à régénérer ; puis les huit valeurs de `page_values` sur la partie entière (masse monétaire, émission, destruction, écart entre la destruction et les taxes, indice de prix, vitesse, argent inactif, inégalité), « — » pour une partie incomplète. L'en-tête de chaque colonne de valeur est un lien vers `parties.html`.
- **États dégradés :**
  - économie sans métriques (partie générée incomplète, ou construction en échec sans partie lisible) : le nom de la partie, ou son absence, reste écrit, et un bloc « aucune métrique : <cause> » remplace les cartes ;
  - état GitHub illisible (`error` rempli) : la frise des nuits, la figure des fusions et la liste des pull requests ouvertes sont remplacées par « données GitHub illisibles », avec la cause ; la frise des jalons reste affichée si `milestones` est rempli (la feuille de route est lue localement), et elle est aussi remplacée par « données GitHub illisibles » si `milestones` est vide (un état écrit après une exception ne dit rien de la feuille de route) ;
  - `nights` vide sans erreur (un `github.json` écrit avant l'amendement) : « nuits inconnues » ;
  - feuille de route illisible (`milestones` vide, `milestone` à `None`, `error` nul) : la frise des jalons est remplacée par « feuille de route illisible » ; une feuille de route absente ne met donc plus l'avancement au rouge ; `milestones` vide et `milestone` rempli (un `github.json` écrit avant l'amendement) : la frise est remplacée par la seule ligne « Jalon en cours : … ».

**Valeurs affichées et valeurs lues.**
- Chaque valeur de `page_values` est affichée par un seul élément qui porte `data-cle` (sa clé) et `data-valeur` (l'entier brut sans séparateur, ou « non mesurable ») ; son texte est la forme lisible (« 3 824 217 », « 28 h 02 », « 7 ‰ », « −5 »), produite par une seule fonction de `homepage`, `readable_text`, qui prend l'unité du troisième segment de la clé (la métrique) : unités de monnaie pour la masse, sa croissance (`money_supply_growth`), l'émission, la destruction, l'écart et les clés `issued_ore_sale` et `destroyed_sale_tax` ; ‰ pour les rapports et l'indice ; heures et minutes pour la fraîcheur ; signe moins pour une valeur négative (l'écart entre la destruction et les taxes peut l'être). L'unité de monnaie est écrite dans le libellé de la carte ou de la colonne, jamais dans le chiffre ; le ‰ est écrit dans le chiffre ; une durée est tronquée à la minute, et une durée de 100 h ou plus garde ses heures entières (« 100 h 00 ») ; le séparateur de milliers, l'espace avant « ‰ » et les espaces autour de « h » sont l'espace fine insécable (U+202F), et le signe moins le caractère U+2212 (par exemple « 7 ‰ » s'écrit `7\u202f‰`, « 28 h 02 » `28\u202fh\u202f02`). La place occupée, qui n'est pas une valeur de `page_values` et ne porte pas de `data-cle`, est écrite par une autre fonction, `readable_size` : Mo à une décimale, arrondis au plus proche (moitié vers le haut), virgule décimale, séparateur de milliers U+202F et espace insécable (U+00A0) avant « Mo » (« 103,1 Mo » ; « 1 234,5 Mo »).
- Les étapes des scénarios lisent `data-valeur` quand il est présent ; seule l'étape finale de S4 échoue si une clé de `page_values` n'a pas de `data-valeur`. S5, S6 et S8 ne dépendent pas de cet attribut. `page_values` fournit la valeur et ne change pas, pas plus que le test de recalcul.
- Les notebooks gardent leur forme, et les fonctions de `homepage` qu'ils importent (`values_html`, `valeur_html`, `pulls_html`, `progress_values`, `economy_values`, `played_values`, `ETATS`, `date_du_dossier`, `played_runs`) ne changent pas ; la page a ses propres fonctions de forme française : la page écrit « 3 824 217 », et le notebook lié, inchangé, « 3824217 » ; pour la fraîcheur, la page écrit « 28 h 02 », et le notebook, en secondes, « 100964 ».

**Textes qui ne sont pas écrits dans le code de la page.** Les règles du point 8 s'appliquent aux nouvelles parties de la page :
- dans le HTML écrit par `homepage`, chaque valeur passe par `html.escape`, comme avant ;
- dans les figures, un texte qui n'est pas écrit dans le code de la page (le titre d'une pull request dans la bulle des fusions) entre par les données de la figure (`customdata`), échappé par `html.escape(texte, quote=False)`, et n'est jamais collé au gabarit de la bulle (`hovertemplate`), où `%{…}` serait interprété. L'échappement est nécessaire parce que Plotly interprète un petit sous-ensemble de HTML dans ses textes (gras, retour à la ligne, liens) ;
- Plotly écrit les données de la figure en JSON dans un élément `<script>` et y remplace `<`, `>` et `/` par les séquences `\u003c`, `\u003e` et `\u002f` : un titre qui contient `</script>` ne ferme pas le script (vérifié avec Plotly 7.1.0 le 2026-12-01, Additional Resources). Le test de l'objectif 15 le vérifie sur la page entière.

**Dates.** Les noms des jours et des mois viennent d'une table fixe du code, et non de la locale du service, qui peut être `C` sous systemd. L'heure et le « jour local » sont ceux du fuseau Europe/Paris, fixé dans le code (`ZoneInfo("Europe/Paris")`) par une seule fonction de `status.py`, `local_time`, à côté d'`instant` ; `local_day` en prend le jour. `github_status`, `figures` et `homepage` n'utilisent que ces deux fonctions : toutes les dates et heures affichées (heure de construction, dates des parties, nuits, fusions, bulles) passent par ce fuseau, quel que soit celui du système, et `github_status` comme `figures` classent une fusion le même jour. Formes exactes, d'après la maquette (espaces autour de « h » : U+202F) :

| Usage | Exemple |
| :-- | :-- |
| heure de construction (en-tête) | « 1er décembre 2026 à 17 h 48 » |
| date d'une partie (tableau des parties jouées, nom de la partie générée) | « 1er déc. à 17 h 47 » |
| repère d'une nuit | « 1er déc. » |
| barre des fusions (axe) | « lun. 30 » |
| titre d'une bulle des fusions | « lundi 30 novembre » |

Mois abrégés : janv., févr., mars, avr., mai, juin, juil., août, sept., oct., nov., déc. ; jours abrégés : lun., mar., mer., jeu., ven., sam., dim. ; le premier du mois s'écrit « 1er ». Dans une bulle des fusions, chaque pull request est une ligne « #69 titre ». Le notebook d'avancement, inchangé, a deux écarts avec la page : son titre « Fusions des sept derniers jours » couvre en fait huit jours, puisqu'il affiche tout `merged` sans séparer le jour de lecture ; et il date les fusions en UTC, si bien qu'une fusion faite entre minuit et 1 h (heure d'hiver) ou 2 h (heure d'été), heure de Paris, peut y apparaître la veille.

**Script de la page.** Le seul JavaScript écrit par le projet sert à l'âge de la page et au bandeau (point 8), et au bouton du thème ; il ne contient aucun texte qui ne soit écrit dans le code de la page, et n'insère aucun texte par `innerHTML`.

**Taille.** `plotly.min.js` ajoute 4,8 Mo au dossier de la page, réécrit à chaque construction. Le budget du point 11 ne le compte pas ; c'est moins d'un dixième de ses 52 Mo. `index.html` grandit des données de huit figures, de dix fenêtres ou huit jours au plus chacune (deux séries pour « émission et destruction »).

### 9. La construction quotidienne

- **Unités systemd.** La construction est lancée par systemd, le gestionnaire de services de Linux, à partir de deux fichiers de configuration (des *unités*) : le *service*, qui dit quoi lancer, et le *minuteur*, qui dit quand le lancer. Le minuteur lance le service une fois par jour, à 03 h 00, heure locale (Open Questions ; conséquence sur les contrôles de nuit dans Risks & Mitigations), avec rattrapage au démarrage si le portable était éteint à l'heure prévue. Systemd ne lance jamais deux fois le même service en même temps. Les deux fichiers vivent dans le dépôt. Le propriétaire les installe par copie, avec `make installer-accueil` lancé depuis la version stable (`.worktrees/stable`, une copie de `main`), qui y écrit les chemins propres à la machine (dépôt de travail, `uv`, interpréteur Python du projet). Il relance cette commande quand une pull request change les unités ; la pull request le dit dans son résumé.
- **Dossier de la construction** (décision du propriétaire, 2026-11-30 ; alternative AG). La construction range tout ce qu'elle écrit dans `observabilite/`, un sous-dossier à la racine du dépôt de travail, exclu du dépôt par `.gitignore` (plan détaillé, point 3) : le clone dédié (`depot/`), les parties générées (`parties-generees/`), la page (`accueil/`), `construction.json` et `github.json`. Dans la suite, « `observabilite/` » désigne ce dossier.
  - Les outils lancés depuis le dépôt de travail ne parcourent pas ce dossier, ni la copie du code que contient le clone : `pytest` ne cherche les tests que dans `tests/` (`testpaths` de `pytest.ini`) ; `ruff` respecte `.gitignore` ; `mypy` ne lit que les dossiers de sa liste `files` ; le contrôle des termes interdits ne lit que les fichiers suivis (`git ls-files`), et `gitleaks` que les fichiers indexés.
  - `git clean -fdx`, lancé dans le dépôt de travail, effacerait la page, les parties générées et les fichiers d'état ; la construction suivante les refait. Le clone, dépôt git imbriqué, n'est effacé que par `git clean -ffdx` (second `-f`) ou par une suppression du dossier. Si le dossier `observabilite/` entier disparaît, le service ne peut plus démarrer, car systemd refuse un dossier d'écriture permise absent : le propriétaire relance `make installer-accueil`, qui le recrée, et la construction suivante refait le clone et une partie générée.
- **Clone dédié.** La construction ne touche ni au code ni au `.git/` du dépôt de travail : une erreur ne peut pas les abîmer. Elle tient son propre clone, avec son propre `.git/`, dans `observabilite/depot/`, récupéré **anonymement en HTTPS** (dépôt public), sans invite et sans aucun identifiant. Le service :
  1. met à jour le clone : il le crée s'il n'existe pas, sinon récupère `main` et remet le clone exactement sur ce commit, en supprimant tout fichier ajouté, sauf l'environnement Python ;
  2. lance la cible `accueil` du `Makefile` du clone.

  Le code exécuté est celui de `main` : ni le `Makefile` du dépôt de travail, ni une modification locale.

  Le clone étant rangé sous le dépôt de travail, une commande `git` lancée dans un clone abîmé (un `.git/` invalide après un clone interrompu, par exemple) remonterait jusqu'au `.git/` du dépôt de travail, et `checkout --force` ou `clean -fdx` viseraient alors ce dépôt. Le service l'interdit à git par `GIT_CEILING_DIRECTORIES`, fixé au dossier `observabilite/` : git ne cherche pas de dépôt au-dessus du clone. `outils/accueil.sh` vérifie en outre, avant toute commande qui modifie des fichiers, que la racine du dépôt git vue depuis le clone (`git rev-parse --show-toplevel`) est bien le clone, et s'arrête en erreur sinon. L'écriture limitée (ci-dessous) laisse de toute façon le reste du dépôt de travail en lecture seule.
- **Étapes de `make accueil` :** installer les dépendances (`uv sync --locked`, qui comprend marimo, point 10), puis lancer `python -m fourx.tools.construction`, qui enchaîne : jouer la partie générée dans `observabilite/parties-generees/`, avec `PYTHONHASHSEED` fixé à 0 ; appliquer la règle de conservation (point 11) ; lire GitHub et écrire `github.json` ; écrire la page dans `observabilite/accueil/`. Le chemin des parties jouées (`.worktrees/stable/runs/` du dépôt de travail) arrive par la variable d'environnement `FOURX_PARTIES`, écrite dans le service ; la construction les lit sans les modifier.
- **Échec.** `fourx.tools.construction` écrit le résultat de chaque étape dans un fichier d'état (`construction.json`, format au point 13) ; l'étape `github` est en échec quand `github.json` porte une cause dans `error`. L'écriture de la page s'exécute toujours, même après l'échec d'une étape précédente, et la page affiche l'échec (point 8) ; la commande sort alors avec le code 0, pour que systemd ne relance pas dix parties générées. Elle ne sort en erreur que si la page n'a pas pu être écrite. Si la mise à jour du clone ou l'installation des dépendances échoue, le code du projet ne peut pas tourner : le service échoue sans réécrire la page. Systemd le relance alors toutes les minutes, dix fois au plus (`Restart=on-failure`) : c'est ce qui couvre le cas courant d'un rattrapage au démarrage, avant que le réseau soit connecté. Si l'échec dure, l'ancienne page reste, avec son heure de construction, et le bandeau des 48 h la signale (point 8).
- **Accès à GitHub.** La construction n'utilise aucun identifiant : le clone est récupéré anonymement, et l'API GitHub est lue sans authentification, en HTTPS, ce que permet un dépôt public (60 requêtes par heure ; la construction en fait quatre par passage). Une erreur du code ne peut donc rien faire sur le dépôt.
- **Écriture limitée.** Pour qu'une erreur (dans la règle de conservation, par exemple) ne puisse pas effacer d'autres fichiers du dossier personnel ou du dépôt de travail, le service met le dossier personnel en lecture seule (`ProtectHome=read-only`) et n'autorise l'écriture que dans `observabilite/`, le cache d'`uv` (`~/.cache/uv`) et ses versions de Python (`~/.local/share/uv/python`). Les parties jouées restent en lecture seule pour lui. Le service a accès en lecture à `uv` (`~/.local/bin/uv`) et à l'interpréteur Python 3.15.2 du projet, installé sur le portable par l'outil `mise`, qui gère les versions de Python. Ce n'est pas un bac à sable contre un code malveillant (modèle de menace, Overview).
- **Vérification.** `make installer-accueil` lance `systemd-analyze --user verify` sur les unités, qui signale une directive que systemd ne reconnaîtrait pas, puis tente, avec les mêmes limites que le service, d'écrire un fichier témoin hors des dossiers permis, dans le dossier personnel puis à la racine du dépôt de travail ; l'installation échoue si l'une des deux écritures n'est pas refusée. Avant la livraison, un premier lancement réel (`systemctl --user start fourx-accueil.service`) doit donner un `construction.json` où toutes les étapes ont réussi ; il est cité au compte rendu de M2.
- La construction ne pousse rien et ne modifie aucun réglage du dépôt.

### 10. Ce qui change dans les paquets

- `schema` : `event_columns` (point 2) ; la version des événements reste 0.
- `server` : l'écriture des segments remplace l'écriture JSONL ; le verrou de partie ; la fonction de rappel `on_tick` (point 5).
- `tools` : lecture et régénération des segments, métriques, vérificateur d'invariants, fourchettes, statuts, partie générée et `PANEL_REVISION`, grandeurs du panneau, page, données GitHub, conservation, enchaînement de la construction. Il peut importer `clients` et `policies` (ADR 0008, acceptée) : le *contrat d'imports* de `tools` (la règle, vérifiée en CI, qui dit quels paquets il peut importer) change au plan détaillé, point 3 ; le §1 du niveau 1 a changé avec l'acceptation. `creer_pnj` passe de `fourx/__main__.py` à `tools`, et le lanceur l'importe de là : `tools` n'importe pas le lanceur, ce qui créerait un cycle d'imports.
- `core`, `policies`, `clients` : aucun changement. `rules_version` ne change pas.
- Hors du paquet : les trois notebooks (`notebooks/`, trouvés par la page à partir du dossier du projet, installé en mode éditable comme le fait `uv`) ; le lecteur des versions, le script de comparaison du panneau et son lanceur (`.github/scripts/versions.py`, `panneau.py`, `panneau_local.py`), en bibliothèque standard.
- Dépendances : DuckDB passe du groupe `notebooks` aux dépendances du jeu ; marimo reste dans le groupe `notebooks`, qui devient un groupe installé par défaut (`default-groups`), pour que la CI, le contrôle de mutation et la construction l'aient sans option.

**Ajoutés par l'amendement 1 :**
- Plotly 7.1.0 entre dans le groupe `notebooks` ; `tools` gagne le module `figures` (point 8 bis).

### 11. Le stockage et la conservation

- **Mesures** (2026-11-29, portable) : le dossier d'une partie générée pèse 34 897 801 octets, soit environ 35 Mo, dont 34 340 864 pour le journal des ordres (`orders.sqlite`, une ligne par tick) et 556 039 pour les événements en JSONL. La taille des segments est mesurée au plan détaillé, point 7, et écrite au compte rendu de M2. Une partie jouée d'une heure (environ 1 200 ticks à 3 s par tick) en ferait environ 0,4 Mo (estimation, extrapolée de la mesure).
- **Budget et lecture du niveau 1.** Le niveau 1 demande un budget de volume d'événements par jour, avec une politique de conservation du journal, des instantanés et des segments. Le budget est de **52 Mo par partie générée, soit 52 Mo par jour** (une partie par jour) : la mesure de 35 Mo, plus 50 % de marge. Il englobe les événements (les segments, dont la taille est mesurée au plan détaillé, point 7) avec le journal et l'instantané, parce que la conservation porte sur les trois et que le journal en fait l'essentiel. Les parties jouées ne sont pas comptées : leur volume dépend du temps de jeu du propriétaire, pas de la construction ; leur place est affichée à part.
- **Conservation** (décision du propriétaire, 2026-11-29) : la construction garde les 7 dernières parties générées, entières (journal, instantané, segments, `invariants.jsonl`), soit environ 245 Mo, et supprime les plus anciennes. Elle ne supprime jamais une partie jouée, et refuse de supprimer tout chemin hors de `observabilite/parties-generees/`. En CI, les dossiers disparaissent avec la machine.
- **Au-delà du budget :** si une partie générée dépasse 52 Mo, la page écrit « budget dépassé » (point 8), et le propriétaire décide, avec l'agent de code, de revoir le budget ou la règle.

### 12. La partie générée

- **Ce que c'est :** la partie de référence de M1, rejouée par ses PNJ : la graine 1, le monde qu'elle génère et les réglages de `tunables.toml`, les `npc_count` PNJ de ce monde (créés par `creer_pnj`), chacun piloté par l'hôte des PNJ (`NpcHost`, paquet `clients`) avec la politique `scripted_miner` (paquet `policies`), à travers le serveur sans horloge (les ticks s'enchaînent sans attendre la période de 3 s), pendant 100 000 ticks.
- **Fonction :** `play(runs_dir, tunables, seed=1, ticks=100_000) -> Path` de `tools/generated_game.py`, permise par l'ADR 0008, acceptée. Elle crée un dossier de partie horodaté dans `runs_dir` (avec ses neuf segments à la fermeture), appelle le vérificateur d'invariants à chaque tick par `on_tick` (point 5), écrit `invariants.jsonl` à la fin, et rend le dossier de la partie.
- **Déterminisme :** la règle d'égalité exacte de la tâche `panneau` suppose que la partie générée donne les mêmes résultats d'un lancement à l'autre. Les invariants de déterminisme du projet ne couvrent que `core` ; la partie passe aussi par `server`, `clients` et `policies`. Elle est donc toujours jouée avec `PYTHONHASHSEED` fixé à 0. `PYTHONHASHSEED` est la valeur qui fixe l'ordre dans lequel Python parcourt certains ensembles de textes ; fixée, elle rend cet ordre identique d'un lancement à l'autre. Un test joue une partie générée courte (10 000 ticks) sous deux valeurs de `PYTHONHASHSEED` et compare ses grandeurs.
- **Révision :** `PANEL_REVISION`, dans le même module, augmente quand un changement voulu modifie les grandeurs sans qu'une autre version le couvre (point 7).
- **Appelants :** la tâche `panneau` (`panel jouer`), la construction quotidienne (`make accueil`) et `tests/rejeu/partie_reference.py`, qui l'appelle au lieu de la refaire : il n'en existe qu'une définition.

### 13. Les identifiants fixés par M2

| Terme | Identifiant | Module ou fichier | Forme |
| :-- | :-- | :-- | :-- |
| colonnes d'un type d'événement | `event_columns` | `schema/events.py` | nom de la table, colonnes ordonnées et leurs types DuckDB, pour chaque type |
| préfixe des champs homonymes | `payload_` | `schema/events.py` | devant un champ de la charge utile qui porte le nom d'un champ de l'enveloppe |
| lecture des événements d'une partie | `read_events` | `tools/segments.py` | `read_events(run_dir) -> tuple[Event, ...]`, triés par (`tick`, `seq`) ; lève `IncompleteRun` sur une partie qui n'est pas complète |
| état d'une partie | `RunState`, `run_state` | `tools/segments.py` | énumération `COMPLETE`, `IN_PROGRESS`, `NO_SEGMENTS`, `UNREADABLE`, `OTHER_RULES` ; `run_state(run_dir) -> RunState` ; sans instantané, la règle `OTHER_RULES` lit la `rules_version` des segments |
| partie incomplète | `IncompleteRun` | `tools/segments.py` | exception, attribut `state: RunState` |
| partie verrouillée | `locked` | `tools/segments.py` | `locked(run_dir) -> bool` : ouvre `run.lock` en lecture seule, sans le créer ; absent = `False` |
| événements d'une partie | `Game.events` | `server/game.py` | `events() -> tuple[Event, ...]`, triés par (`tick`, `seq`), pendant la partie et après sa fermeture |
| métadonnées d'une partie | `run_info`, `RunInfo` | `tools/segments.py` | `run_info(run_dir) -> RunInfo(seed, last_tick, rules_version)`, chaque champ `None` s'il ne peut pas être lu ; journal ouvert en `mode=ro` si `orders.sqlite-wal` et `orders.sqlite-shm` existent, en `mode=ro&immutable=1` sinon, avec un second essai (Technical Plan, point 3) |
| partie complète | `complete` | `tools/segments.py` | `complete(run_dir) -> bool` : neuf fichiers présents |
| connexion d'exploration | `connect` | `tools/segments.py` | `connect(run_dir)` : connexion DuckDB sur les segments d'une partie complète |
| régénération des segments | `fourx.tools.segments` | `tools/segments.py` | `python -m fourx.tools.segments regenerer <dossier>`, lancée à la main |
| métriques d'une partie | `compute`, `Metrics`, `WindowMetrics` | `tools/metrics.py` | `compute(events, tunables, same_rules: bool) -> Metrics` ; `Metrics(windows: tuple[WindowMetrics, ...], whole: WindowMetrics)` ; champs de `WindowMetrics` : `first_tick`, `money_supply`, `money_supply_growth`, `issued_by_reason`, `destroyed_by_reason`, `destruction_tax_gap`, `price_index`, `velocity`, `idle_share`, `inequality` (entiers ; `None` si non mesurable) |
| affichage des métriques | `fourx.tools.metrics` | `tools/metrics.py` | `python -m fourx.tools.metrics <dossier de partie>` |
| statuts des domaines | `Status`, `economy_status`, `progress_status` | `tools/status.py` | `Status(level, cause)`, `level` parmi `green`, `orange`, `red`, `cause` en français ; `economy_status(metrics: Metrics ou None, violations: tuple[Violation, ...] ou None, build: BuildState, ranges: Ranges)`, `None` voulant dire « non vérifiable » ; `progress_status(github: GithubState, now: datetime, ranges: Ranges)` |
| contenu des fichiers d'état | `BuildState`, `GithubState` | `tools/status.py` | structures `msgspec` décodées de `construction.json` et de `github.json` |
| vérificateur d'invariants | `InvariantChecker` | `tools/invariants.py` | `InvariantChecker(initial)` ; `check(before, after, events) -> tuple[Violation, ...]` |
| violation d'invariant | `Violation` | `tools/invariants.py` | champs `invariant: int` (1, 2 ou 3 ; le contrôle des compteurs du registre compte pour l'invariant 2), `tick: int`, `detail: str` |
| rappel de chaque tick | `on_tick` | `server/game.py` | paramètre facultatif de `Game` : `on_tick(before, after, events)` |
| seuil d'inactivité (`T_inactif`) | `idle_threshold_ticks` | `tools/ranges.py` | entier, 10 000 |
| fourchettes de métrique | `metric_ranges`, `Ranges` | `tools/ranges.py` | `metric_ranges(initial: State, npc_count: int, tunables: Tunables) -> Ranges`, un couple (minimum, maximum) par métrique, nommé comme les champs de `WindowMetrics`, plus `freshness` ; extrémités incluses ; fraîcheur en secondes (0 à 172 800) ; n'importe que `fourx.core.state`, `fourx.core.tunables`, `fourx.core.arith` et `fourx.schema` |
| partie générée | `play` | `tools/generated_game.py` | `play(runs_dir, tunables, seed=1, ticks=100_000) -> Path` |
| révision du panneau | `PANEL_REVISION` | `tools/generated_game.py` | entier, 1 au départ |
| création des PNJ | `creer_pnj` | `tools/generated_game.py` | déplacée depuis `fourx/__main__.py`, sans être renommée |
| grandeurs d'une partie générée | `fourx.tools.panel`, `grandeurs` | `tools/panel.py` | `python -m fourx.tools.panel jouer <dossier des parties> [--ticks N]` (100 000 par défaut) : joue, écrit `grandeurs.json`, affiche le chemin du dossier de la partie ; code 2 si `PYTHONHASHSEED` n'est pas fixé ; `grandeurs(metrics: Metrics) -> dict[str, int ou None]` |
| fichier des grandeurs | `grandeurs.json` | dossier de partie | objet à plat, clés triées : `"<premier tick>/<grandeur>"` et `"partie/<grandeur>"`, grandeurs `money_supply`, `issued`, `destroyed`, `inequality`, `velocity` ; exemple : `{"1/issued": 415800, "partie/velocity": 7}` (le premier tick de la première fenêtre est 1, comme dans `window_stats`) ; `null` si non mesurable |
| comparaison du panneau | `panneau.py` | `.github/scripts/` | `panneau.py <partie main> <partie branche> <code main> <code branche>` (dossiers de partie et racines des deux versions du code), lancé depuis la copie de `main` ; codes 0, 1, 2 (Technical Plan, point 7) ; bibliothèque standard |
| lanceur du panneau | `panneau_local.py` | `.github/scripts/` | `panneau_local.py --base <commit>`, lancé à la racine du code de la branche : worktree de la *base* (le commit côté `main`), `uv sync --locked`, deux `panel jouer`, puis `panneau.py` de la base ; n'affiche que la sortie de `panneau.py` et rend son code, ou 2 si une installation échoue ; commandes injectables pour les tests, comme `canaris.main` |
| lecteur des versions | `versions.py` | `.github/scripts/` | `lire_version(texte, nom) -> int ou None` ; `VERSIONS`, les quatre couples (chemin, nom) ; `versions.py --chemins` affiche les quatre chemins ; bibliothèque standard |
| page d'accueil | `fourx.tools.homepage` | `tools/homepage.py` | `python -m fourx.tools.homepage --sortie <dossier> --parties-generees <racine> --parties <racine> --github <fichier> --construction <fichier>` ; la dernière partie générée est le dossier le plus récent de la racine ; `page_values(generated_run, played_root, github, build) -> dict[str, int ou None]` rend les métriques affichées, de clés `<section>/<partie>/<métrique>`, que la page et les notebooks portent aussi dans un attribut `data-cle` ; les notebooks reçoivent `--partie`, `--parties` ou `--github` par `mo.cli_args()` |
| enchaînement de la construction | `fourx.tools.construction` | `tools/construction.py` | `python -m fourx.tools.construction --fourx <dossier> --parties <racine>` ; code 0 dès que la page est écrite |
| données GitHub | `fourx.tools.github_status` | `tools/github_status.py` | `python -m fourx.tools.github_status --depot EZPK/4X --feuille-de-route <fichier> --sortie <github.json>` |
| fichier des données GitHub | `github.json` | `observabilite/` | `{"read_at": "…", "error": null, "workflows": {"ci.yml": {"net_conclusion": "success", "net_run_at": "…"}, "nuit.yml": {…}}, "milestone": "M2", "open_pulls": [{"number": 60, "title": "…", "created_at": "…"}], "merged": [{"number": 59, "title": "…", "merged_at": "…"}]}` ; `error` porte la cause quand l'état est illisible |
| conservation | `fourx.tools.retention` | `tools/retention.py` | `python -m fourx.tools.retention <racine> --garder 7` ; refuse tout chemin hors de la racine |
| notebooks | `economie.py`, `parties.py`, `avancement.py` | `notebooks/` | un par section de la page |
| tâche obligatoire | `panneau` | `.github/workflows/ci.yml` | 13e contrôle obligatoire |
| étiquettes | « version changée », « fourchettes changées » | `.github/scripts/garde.py` | posées par le contrôle de garde |
| canari | `metrique-sans-version` | `.github/canaris/` | commande attendue de `canaris.py` : `panneau` |
| unités systemd | `fourx-accueil.service`, `fourx-accueil.timer` | `outils/systemd/` | installées par copie ; minuteur à 03 h 00 |
| cibles `make` | `accueil`, `installer-accueil` | `Makefile` | construction ; installation des unités |
| dossiers de la construction | `depot/`, `parties-generees/`, `accueil/` | `observabilite/`, à la racine du dépôt de travail | clone dédié, parties générées, page |
| tests protégés | `tests/observabilite/` | dépôt | protégé au plan détaillé, point 12 bis |
| verrou de partie | `run.lock` | dossier de partie | verrou exclusif |
| violations d'invariants | `invariants.jsonl` | dossier de partie | une ligne par violation, `{"invariant": 2, "tick": 1234, "detail": "…"}` ; fichier vide sinon |
| état de la construction | `construction.json` | `observabilite/` | `{"commit": "…", "steps": [{"name": "partie_generee", "ok": true, "cause": null, "at": "…"}, …]}` ; étapes `partie_generee`, `conservation`, `github`, `page` |

**(amendement 1, précisé)** Le fichier `github.json` (ligne « fichier des données GitHub » ci-dessus) gagne les champs `nights`, `milestones` et `merged_truncated` (tableau ci-dessous) ; `merged` porte les fusions des sept jours complets qui précèdent le jour local de `read_at`, et celles du jour de `read_at`, au lieu des 7 × 24 dernières heures (point 8, passage « amendement 1, précisé »).

**(amendement 1, précisé)** L'exemple de `grandeurs.json` ci-dessus n'illustre que la forme : sur la partie générée, `partie/velocity` vaut 111 (la vitesse sur la partie entière) et `1/issued` 462 000.

**Ajoutés au tableau par l'amendement 1** (les identifiants qui existaient déjà sont signalés « (existant, inchangé) ») **:**

| Terme | Identifiant | Module ou fichier | Forme |
| :-- | :-- | :-- | :-- |
| valeur brute affichée | `data-valeur` | `index.html` | attribut de l'élément qui porte `data-cle` : l'entier brut sans séparateur, ou « non mesurable » ; le texte de l'élément est la forme lisible |
| clés par fenêtre | `economie/<partie>/<clé>/<premier tick>` | `index.html` | clé `data-cle` d'une cellule du tableau des chiffres par fenêtre d'une carte, avec son `data-valeur` ; `<clé>` parmi `money_supply`, `money_supply_growth`, `issued_ore_sale`, `destroyed_sale_tax`, `destruction_tax_gap`, `velocity`, `inequality`, `idle_share`, `price_index` (tableau des cartes du point 8 bis) ; absente de `page_values`, vérifiée contre `compute` (objectif 12) |
| script de Plotly | `plotly.min.js` | dossier de la page | écrit par `homepage` à partir de `plotly.offline.get_plotlyjs()` ; chargé par une seule balise `<script>` dans l'en-tête de `index.html` |
| figures | `fourx.tools.figures` | `tools/figures.py` | `economy_figures(metrics: Metrics, ranges: Ranges) -> dict[str, go.Figure]`, par clé de carte (tableau des cartes du point 8 bis) ; `progress_figure(github: GithubState) -> go.Figure`, les fusions par jour ; textes de présentation en constantes du module |
| identifiant d'une figure | `figure-economie-<clé de la carte>`, `figure-avancement-merged` | `index.html` | identifiant fixe de l'élément d'une figure, par exemple `figure-economie-velocity` |
| forme lisible | `readable_text` | `tools/homepage.py` | `readable_text(cle: str, valeur: int ou None) -> str` : unité tirée du troisième segment de la clé (`ValueError` pour une clé inconnue) ; séparateur de milliers (espace fine insécable), unité, heures et minutes pour la fraîcheur, signe moins, « non mesurable » |
| taille lisible | `readable_size` | `tools/homepage.py` | `readable_size(octets: int) -> str` : Mo arrondis à une décimale (1 Mo = 10⁶ octets), séparateur de milliers au-delà de 1 000 Mo, pour la place occupée, qui n'a pas de clé |
| date d'une partie | `date_locale_du_dossier` | `tools/homepage.py` | `date_locale_du_dossier(dossier: Path) -> str` : la date et l'heure de début d'une partie, à l'heure de Paris, en français ; `date_du_dossier` (UTC) reste celle du notebook des parties |
| lecture de la feuille de route | `lire_feuille_de_route` | `tools/github_status.py` | `lire_feuille_de_route(fichier: Path) -> tuple[str ou None, tuple[MilestoneState, ...]]` : `milestone` et `milestones`, en une lecture, sans exception ; `jalon()` reste inchangée |
| élément affiché | `valeur_affichee_html` | `tools/homepage.py` | `valeur_affichee_html(cle: str, valeur: int ou None) -> str` : l'élément avec `data-cle`, `data-valeur` et le texte lisible |
| élément des notebooks | `valeur_html`, `values_html` | `tools/homepage.py` | (existant, inchangé) `<span data-cle="…">3824217</span>`, l'entier brut en texte ; utilisés par les notebooks, et lus sous cette forme par `tests/observabilite/aide_page.py` |
| libellés de statut | `LIBELLES_DE_STATUT` | `tools/homepage.py` | `green` → « Bon » ✓, `orange` → « À surveiller » !, `red` → « En échec » ✕ (Technical Plan, point 8 bis) |
| fenêtres hors fourchette | `windows_out_of_range` | `tools/status.py` | `windows_out_of_range(metrics: Metrics, ranges: Ranges) -> dict[str, tuple[OutOfRange, ...]]` : une clé par nom de `valeurs()` (sans `freshness`), et pour chacune les fenêtres hors fourchette dans leur ordre, chacune un `OutOfRange` (tuple vide si aucune) ; `hors_fourchette` l'appelle et garde exactement sa cause ; la mention des cartes s'en sert, et écrit la fenêtre `"10001-20000"` comme la cause |
| heure locale | `local_time` | `tools/status.py` | `local_time(moment: datetime) -> datetime` : le moment dans le fuseau Europe/Paris ; seule fonction qui nomme ce fuseau |
| jour local | `local_day` | `tools/status.py` | `local_day(moment: datetime) -> date` : `local_time(moment).date()` ; seule source du jour local pour `github_status`, `figures` et `homepage` |
| fenêtre hors fourchette | `OutOfRange` | `tools/status.py` | structure : `first_tick`, `last_tick`, `value`, `minimum`, `maximum` |
| fourchettes de la partie générée | `generated_game_ranges` | `tools/status.py` | (existant, inchangé) `generated_game_ranges(tunables=None) -> Ranges` : `metric_ranges` sur le monde de la graine 1 et ses PNJ (point 8) |
| nuits | `nights`, `NightState` | `github.json`, `tools/status.py` | le jour local de `read_at` et les six jours précédents, du plus ancien au plus récent : `{"date": "AAAA-MM-JJ", "result": …}` ; une nuit est datée par le jour local de `created_at`, qui ne change pas quand l'exécution est relancée (contrairement à `run_started_at`) ; `result` est celui de la dernière exécution de la nuit qui a réussi ou échoué, dans sa dernière tentative, même règle que le résultat net du point 8 : `failure` pour `failure`, `timed_out` ou `startup_failure`, `success` pour `success` ; sans telle exécution, `pending` pour le jour de `read_at` sans exécution terminée, sinon `none` (aucun passage abouti, exécutions annulées ou sautées comprises) ; vide si `error` n'est pas nul ; valeur par défaut vide |
| jalons | `milestones`, `MilestoneState` | `github.json`, `tools/status.py` | les lignes du tableau de la feuille de route du clone, `{"id": "M2", "status": "approuvé"}` ; vide, et `milestone` à `None`, si la feuille de route est illisible : fichier absent ou illisible, ou aucune ligne de tableau dont la première cellule est `M<n>` et la dernière non vide ; cette dernière cellule est prise telle quelle comme statut, sans contrôle de sa valeur ; l'en-tête et la ligne de séparation du tableau sont ignorés ; `error` n'est pas rempli, et aucune exception ne sort de `github_status` ; valeur par défaut vide |
| liste tronquée | `merged_truncated` | `github.json`, `tools/status.py` | booléen : vrai quand la réponse des pull requests fermées compte 50 éléments (`PAR_PAGE`) **et** que son plus ancien `updated_at` est postérieur ou égal au début de la fenêtre de `merged` (minuit local du premier des sept jours complets) ; comme `updated_at` suit toujours `merged_at`, un dernier élément plus ancien prouve que toutes les fusions de la fenêtre sont dans la réponse ; la page écrit alors « liste tronquée » ; valeur par défaut `false` |

## Alternatives Considered

Chaque choix du Technical Plan, point 1, qui a des options pesées a été présenté au propriétaire avec ses options écartées, leurs avantages et leurs inconvénients, sans recommandation, sauf les propositions de l'agent de code (P, T, U, AB, AC et AD, l'étiquette de O, les invariants de G, `PYTHONHASHSEED` de I, la lecture par exécution et l'état illisible au rouge de J) et les simplifications de l'étape 8 de la revue (S, V, W, Y, et une partie de J et de Q), proposées par le relecteur et recommandées par l'agent de code, et les questions tranchées à l'approbation (AG et AH), où l'agent de code recommandait l'option écartée ; AI est une correction de l'agent de code, faite à la demande du propriétaire. Une entrée par choix ; la complétude des segments en a deux (B et C). Les lettres ne suivent pas l'ordre du tableau du point 1.

**(amendement 1, précisé)** Les alternatives AJ à AM et AP à AR portent sur des choix du propriétaire (Technical Plan, point 1) ; leurs options lui ont été présentées avec leurs avantages et leurs inconvénients, sans recommandation (AJ à AM le 2026-12-01, à la rédaction ; AP à AR le 2026-12-02, pendant la revue). La production des graphiques a cinq options écartées (AJ, AK, AL, AN et AO) ; AN et AO, ajoutées par l'agent de code après l'étape 7 de la revue, ne lui ont pas été présentées.

### Alternative A : une seule table pour tous les types d'événements

- **Options écartées :** (a) une table large, avec toutes les colonnes de tous les types, vides quand elles ne concernent pas l'événement ; (b) une table avec l'enveloppe en colonnes et la charge utile dans une colonne imbriquée.
- **Avantages :** un seul fichier par partie, et l'ordre global des événements conservé sans réunir plusieurs tables.
- **Inconvénients :** (a) une vingtaine de colonnes, en majorité vides, dont certaines changent de sens selon le type (`quantity`) ; (b) des requêtes moins courantes dans les notebooks, et l'écriture puis la relecture d'une colonne qui mêle des types différents n'ont pas été essayées.
- **Raison du rejet :** le propriétaire a choisi une table par type : des colonnes typées sans trous et des requêtes simples, au prix de neuf fichiers par partie.

### Alternative B : un dossier d'événements par partie, renommé d'un coup

- **Options écartées :** (a) écrire les neuf fichiers dans `events.tmp/`, puis renommer le dossier en `events/` ; (b) un lien symbolique `events` qui pointe vers un dossier versionné, remplacé d'un coup par `os.replace`.
- **Avantages :** les neuf types d'une partie apparaissent ensemble ou pas du tout, sans limite acceptée ; avec (b), même lors d'une régénération.
- **Inconvénients :** (a) sous Linux, on ne peut pas renommer un dossier par-dessus un dossier non vide : régénérer une partie qui a déjà des segments obligerait à supprimer `events/` avant de renommer, ce qui ouvre un moment sans aucun segment ; (b) un lien symbolique et des dossiers versionnés à nettoyer, pour un enjeu faible : la fermeture dure moins d'une seconde, et une régénération n'est lancée qu'à la main.
- **Raison du rejet :** le renommage fichier par fichier remplace chaque segment de façon atomique, y compris lors d'une régénération. Le propriétaire a choisi le renommage fichier par fichier (2026-11-26, maintenu le 2026-11-29).

### Alternative C : un manifeste des segments complets, ou une plage de ticks commune

- **Options écartées :** (a) un fichier manifeste qui liste les segments complets, réécrit après chaque segment ; (b) une plage de ticks commune à tous les types, chaque type écrivant un fichier par plage, même vide.
- **Avantages :** cohérence entre les types d'une même partie, sans dépendre du système de fichiers.
- **Inconvénients :** (a) un fichier de plus à écrire et à tenir à jour sans erreur ; (b) des fichiers vides et un découpage par plage.
- **Raison du rejet :** un fichier ou un découpage de plus, pour un risque (une lecture pendant les renommages) que le propriétaire accepte.

### Alternative D : ne mesurer que les parties jouées, ou que les parties générées

- **Options écartées :** (a) les parties jouées seules ; (b) les parties générées seules.
- **Avantages :** (a) parle du jeu réel ; (b) donne un seul chemin de calcul.
- **Inconvénients :** (a) les parties jouées sont rares et toutes différentes, ce qui rend les fourchettes sans objet et la page souvent vide ; (b) ne dit rien des parties réelles.
- **Raison du rejet :** le propriétaire a choisi les deux : le statut sur les parties générées, les parties jouées affichées à part, sans statut.

### Alternative E : des segments par tranche de ticks (10 000 ou 1 000)

- **Options écartées :** des segments fermés tous les 10 000 ticks, ou tous les 1 000 ticks, et à la fin de la partie.
- **Avantages :** les événements d'une partie en cours deviennent lisibles au fil de la partie, et un plantage ne fait perdre que la tranche en cours.
- **Inconvénients :** plus de fichiers (jusqu'à 900 pour une partie de 100 000 ticks avec des tranches de 1 000) ; avec des tranches de 10 000 ticks, un événement n'est lisible qu'après plus de 8 h de jeu (3 s par tick).
- **Raison du rejet :** le propriétaire a choisi un segment par partie (neuf fichiers par partie, aucune règle de lecture de plus), en acceptant qu'une partie plantée se régénère par rejeu et que ce découpage soit revu pour le serveur persistant de M5 (Future Improvements).

### Alternative F : ne garder que les métriques qui ont un sens dans la tranche 0

- **Options écartées :** (a) masse monétaire, émission et destruction, inégalité, plus des métriques de jeu (ventes, refus, épuisement), les trois autres métriques du §9 étant reportées ; (b) le minimum déjà calculé à M1.
- **Avantages :** aucune fourchette sans fondement ; (a) une vue du jeu, pas seulement de l'argent.
- **Inconvénients :** un écart à la liste du §9 pour M2 ; (b) rien sur le jeu lui-même.
- **Raison du rejet :** le propriétaire a choisi les six métriques du §9. Les fourchettes des métriques peu variables dans la tranche 0 sont dérivées par raisonnement (Technical Plan, point 6).

### Alternative G : une tâche `panneau` qui n'échoue qu'hors fourchette, au-delà d'une tolérance, ou sur la partie entière seulement

- **Options écartées :** échec seulement hors fourchette ; échec au-delà d'une tolérance relative ; comparaison sur la partie entière seulement.
- **Avantages :** hors fourchette, une seule règle pour la page et le panneau ; avec une tolérance, un déplacement notable est attrapé même dans les fourchettes ; la partie entière seule donne un tableau plus court.
- **Inconvénients :** hors fourchette, un grand déplacement dans des fourchettes larges passe sans bloquer ; la tolérance est un chiffre arbitraire, et une petite dérive répétée s'accumule sous elle ; sur la partie entière seule, deux écarts de sens opposé entre fenêtres se compensent.
- **Raison du rejet :** la partie générée est déterministe (Technical Plan, point 12) : tout écart non annoncé par une version est un changement de comportement caché. Le propriétaire a choisi l'égalité exacte (2026-11-26), par fenêtre et sur la partie entière (2026-11-29).

### Alternative H : un autre choix de grandeurs pour le panneau

- **Options écartées :** trois grandeurs (masse, émission, destruction) ; deux grandeurs de jeu (ventes, refus) à la place de l'inégalité et de la vitesse ; l'indice de prix à la place de la vitesse ou de l'inégalité ; la part de l'argent inactif à la place de la vitesse ou de l'inégalité.
- **Avantages :** trois grandeurs sont déjà calculées par `window_stats` ; des grandeurs de jeu montreraient l'effet d'un changement sur la façon de jouer ; l'argent inactif nommerait un PNJ bloqué. Pour les options qui retirent la vitesse : dans la tranche 0, elle se déduit de la destruction et de la masse, et la retirer ne fait rien perdre à la détection.
- **Inconvénients :** trois grandeurs ne disent rien de la répartition de l'argent ; des grandeurs de jeu absentes de la page feraient diverger la page et le panneau ; remplacer l'inégalité ferait perdre la répartition.
- **Raison du rejet :** le propriétaire a choisi masse monétaire, émission totale, destruction totale, inégalité et vitesse (2026-11-26, confirmé le 2026-11-27, après avoir appris que l'indice de prix est non mesurable sur la partie générée, et que la part de l'argent inactif, nulle sur cette partie, en serait exclue elle aussi). La vitesse est gardée parce qu'elle mesurera la circulation quand les joueurs échangeront entre eux.

### Alternative I : plusieurs graines pour les parties générées

- **Options écartées :** cinq graines de 100 000 ticks ; vingt graines de 20 000 ticks.
- **Avantages :** plusieurs mondes, donc des écarts qui n'apparaissent que dans certains mondes.
- **Inconvénients :** deux à trois minutes de calcul pour cinq graines, des fourchettes à dériver pour chaque monde ; des parties de 20 000 ticks trop courtes pour les phénomènes lents.
- **Raison du rejet :** le propriétaire a choisi la seule graine 1 (environ 30 s par partie, estimation extrapolée d'une mesure de 2,8 s pour 10 000 ticks sur le portable). La limite d'un seul monde est rangée dans Risks & Mitigations.

### Alternative J : un autre domaine « avancement du projet »

- **Options écartées :** (a) les contrôles de nuit seuls ; (b) les contrôles de nuit plus leur fraîcheur, sans le travail en cours ; (c) un état GitHub illisible à l'orange ; (d) deux métriques de plus à côté de la fraîcheur : les exécutions sans résultat net (annulées, sautées) et l'âge du code de la construction (retenues au tour 5 de la revue, retirées après l'étape 8).
- **Avantages :** (a) au plus près du niveau 1, sans seuil à fixer ; (c) l'orange pour un état illisible signale une panne de lecture plutôt qu'un échec ; (d) une annulation isolée passe à l'orange tout de suite.
- **Inconvénients :** (a) la page ne dit rien de l'avancement réel, et un contrôle de nuit qui ne tourne plus laisse la page verte ; (c) un état illisible à l'orange masquerait un canari rouge pendant une panne de GitHub ; (d) deux métriques, deux fourchettes et deux termes de plus, quand la fraîcheur, prise sur la dernière exécution qui a réussi ou échoué, passe déjà à l'orange après 48 h d'annulations.
- **Raison du rejet :** le propriétaire a choisi la fraîcheur et le travail en cours, affiché sans statut (2026-11-26) ; l'état illisible au rouge, proposé par l'agent de code, a été accepté le 2026-11-29 ; la fraîcheur seule, après l'étape 8 (2026-11-29). La fraîcheur est une métrique avec sa fourchette, ce qui reste dans la règle des statuts du niveau 1, §9.

### Alternative K : un âge de la page sans signal, ou qui fait passer les domaines à l'orange

- **Options écartées :** (a) la date seule ; (b) les domaines verts passent à l'orange au-delà de 48 h.
- **Avantages :** (a) ne fausse aucun statut ; (b) rend une page périmée impossible à prendre pour saine.
- **Inconvénients :** (a) un vert vieux d'une semaine reste vert ; (b) mélange l'âge de la page et l'état du projet dans le même statut.
- **Raison du rejet :** le propriétaire a choisi la date et un bandeau, sans toucher aux statuts des domaines.

### Alternative L : pyarrow pour écrire les segments

- **Options écartées :** pyarrow, une autre bibliothèque Python, qui écrit le Parquet au fil de la partie.
- **Avantages :** mémoire bornée quelle que soit la durée de la partie ; une version compatible avec la date limite de résolution des dépendances (`exclude-newer` de `pyproject.toml`) existe.
- **Inconvénients :** une dépendance de plus, à épingler et à suivre.
- **Raison du rejet :** le propriétaire a choisi DuckDB, le même outil pour écrire et lire (2026-11-26). Les volumes de la tranche 0 sont faibles (152 événements pour 10 000 ticks de PNJ).

### Alternative M : un script, un module racine, ou un mode du lanceur, pour les parties générées

- **Options écartées** (lettres de l'ADR 0008) : (a) un script hors du paquet ; (b) un module à la racine du paquet ; (d) un mode « partie générée » du lanceur du jeu (`python -m fourx --partie-generee`), sans écran, `tools` ne faisant que lire des dossiers de parties déjà jouées. L'option (c) est l'option retenue.
- **Avantages :** aucune règle d'import ni section du niveau 1 à changer ; avec (d), `src/fourx/__main__.py` assemble déjà serveur, PNJ et politiques.
- **Inconvénients :** (a) du code exécuté chaque jour échappe aux contrats d'imports, et fait doublon avec `tests/rejeu/partie_reference.py` ; (b) le dossier racine du paquet, qui ne contient à la fin de M1 que le lanceur, reçoit un second module, sans que le niveau 1 le prévoie ; (d) le lanceur, prévu pour jouer, gagne un second usage.
- **Raison du rejet :** le propriétaire a maintenu l'ADR 0008 (2026-11-26, puis 2026-11-27, après la présentation de (d)) : tout le code de l'observabilité dans un seul paquet, les notebooks n'appelant que des fonctions de ce paquet. `tests/rejeu/partie_reference.py` appellera la fonction de `tools` qui joue la partie générée (Technical Plan, point 12).

### Alternative N : un autre panier pour l'indice de prix

- **Options écartées :** (a) un panier variable, fait des minerais vendus dans chaque fenêtre ; (b) un panier fixe pour une partie, fait des minerais vendus au moins une fois dans la partie, avec report du dernier prix connu.
- **Avantages :** l'indice est calculable sur la partie générée, où seul l'`ore_b` se vend.
- **Inconvénients :** (a) s'écarte du « panier fixe » du niveau 1, §9, et l'indice change quand un minerai entre ou sort du panier sans aucun changement de prix ; (b) le panier dépend de la partie, et deux parties ne sont pas comparables.
- **Raison du rejet :** le propriétaire a choisi un panier fixe absolu, une unité de chaque minerai du jeu (2026-11-27), en acceptant que l'indice soit « non mesurable » dans la tranche 0. Les prix affichés par les stations ne sont pas dans les événements : un indice qui les utiliserait ne se recalculerait pas à partir des événements (objectif 3).

### Alternative O : protéger le fichier des fourchettes

- **Options écartées :** ajouter `ranges.py` aux chemins protégés.
- **Avantages :** aucune fourchette ne bougerait sans une pull request protégée, une revue EGM et un résumé pour le propriétaire, comme les fourchettes de M1 sous `tests/economie/`.
- **Inconvénients :** changer une fourchette coûterait une pull request protégée, et une pull request de fonctionnalité qui en a besoin devrait l'attendre.
- **Raison du rejet :** le propriétaire a choisi de ne pas protéger `ranges.py` (2026-11-27). Une modification est signalée par l'étiquette « fourchettes changées », proposée par l'agent de code et acceptée le 2026-11-29.

### Alternative P : vérifier les invariants ailleurs

- **Options écartées :** dans le serveur, pour toute partie, parties jouées comprises ; en fin de partie seulement ; à partir des seuls événements.
- **Avantages :** dans le serveur, les parties jouées seraient vérifiées aussi ; en fin de partie, le coût serait nul pendant la partie.
- **Inconvénients :** dans le serveur, une vérification à chaque tick ralentirait le jeu réel ; en fin de partie, l'invariant 2, qui porte sur chaque tick, ne se vérifie pas ; à partir des événements, les vérifications ne peuvent pas échouer (Technical Plan, point 5).
- **Raison du rejet :** proposition de l'agent de code après l'étape 5 de la revue, acceptée par le propriétaire le 2026-11-29 : un seul vérificateur, appelé par les tests et par la partie générée.

### Alternative Q : rendre les versions changées visibles autrement

- **Options écartées :** (a) protéger les fichiers qui portent les versions (toute montée passerait par une pull request protégée) ; (b) pas de numéro pour les changements voulus sans version ; (c) recopier l'écart du panneau dans la description de la pull request, par une tâche lancée après la tâche `panneau` ; (d) un lecteur des versions dans `tools`, recopié dans le contrôle de garde, avec un test qui vérifie que les deux copies sont identiques ; (e) un canari qui vérifie l'étiquette chaque nuit. (d) et (e) avaient été retenus au tour 5 de la revue.
- **Avantages :** (a) une revue EGM à chaque montée ; (b) une version de moins à tenir ; (c) l'écart visible directement dans la description ; (d) la tâche `panneau` lit les versions avec le code du paquet ; (e) l'étiquette est revérifiée chaque nuit.
- **Inconvénients :** (a) une pull request de fonctionnalité qui change le comportement des PNJ devrait attendre une pull request protégée ; (b) un changement voulu hors des versions ne pourrait jamais faire réussir la tâche `panneau` ; (c) une tâche de plus, et une donnée venue de la branche écrite dans la description d'un dépôt public, à valider contre l'injection ; (d) deux copies du même code ; (e) une commande de canari de plus pour une étiquette qui ne bloque rien, déjà testée par `tests/outillage/test_garde.py` et par l'essai E7.
- **Raison du rejet :** le propriétaire a choisi le signal par le contrôle de garde, avec un renvoi au résumé de la tâche `panneau`, et le numéro `PANEL_REVISION` (2026-11-29) ; puis, après l'étape 8, un seul lecteur dans `.github/scripts/` et les versions changées en tête du résumé de la tâche.

### Alternative R : une autre règle de conservation

- **Options écartées :** garder les 30 dernières parties générées, en supprimant leur journal et leur instantané une fois la page écrite (une partie générée se rejoue à l'identique) ; aucune suppression.
- **Avantages :** 30 parties donnent un mois d'historique pour environ 30 Mo d'événements.
- **Inconvénients :** une partie sans journal ne se rejoue plus pour l'outil de divergence sans la refaire ; sans suppression, environ 1 Go par mois.
- **Raison du rejet :** le propriétaire a choisi les 7 dernières parties entières (2026-11-29).

### Alternative S : un autre accès pour la construction

- **Options écartées :** (a) l'authentification habituelle de `gh`, l'outil de GitHub en ligne de commande, connecté avec tous les droits du propriétaire ; (b) un jeton limité à la lecture de ce seul dépôt, rangé hors du dépôt (retenu le 2026-11-29, retiré après l'étape 8) ; (c) un bac à sable complet, qui remplace le dossier personnel par un dossier vide et n'y rend visibles que quelques chemins ; (d) aucune limite d'écriture.
- **Avantages :** (a) rien à créer ; (b) 5 000 requêtes par heure au lieu de 60 ; (c) une protection contre un code qui lirait des secrets du dossier personnel ; (d) aucune configuration.
- **Inconvénients :** (a) une erreur du code pourrait agir sur le dépôt avec tous les droits du propriétaire, fusion et réglages compris ; (b) un jeton à créer, à renouveler et à surveiller, et un identifiant que le code pourrait utiliser, pour des données qu'un dépôt public donne sans identifiant ; (c) chaque montage oublié casse la construction, et la protection reste incomplète tant que des dossiers partagés (cache d'`uv`) sont ouverts en écriture : les tours 2 à 4 de la revue ont chacun relevé une nouvelle faille après correction ; (d) une erreur de la règle de conservation pourrait effacer d'autres fichiers.
- **Raison du rejet :** le propriétaire a choisi le modèle « erreurs » (2026-11-29), puis, après l'étape 8, aucun identifiant : lecture anonyme du dépôt et de l'API GitHub, et écriture limitée aux dossiers de la construction et d'`uv`.

### Alternative T : une construction lancée à la main

- **Options écartées :** une commande que le propriétaire lance lui-même, ou une ligne `cron`.
- **Avantages :** aucune unité à installer.
- **Inconvénients :** à la main, la page n'est construite que si le propriétaire y pense ; `cron` ne rattrape pas un passage manqué quand le portable était éteint, et ne relance pas un service en échec.
- **Raison du rejet :** proposition de l'agent de code, acceptée le 2026-11-29 : le minuteur systemd rattrape les passages manqués, et systemd relance le service après un échec.

### Alternative U : construire depuis le dépôt de travail

- **Options écartées :** un worktree du dépôt de travail (`.worktrees/accueil`), mis à jour depuis le dépôt distant habituel.
- **Avantages :** pas de second clone ; même mécanisme que la version stable.
- **Inconvénients :** les commandes `git` de la construction écriraient dans le `.git/` du dépôt de travail, qu'une erreur pourrait abîmer ; le dépôt distant habituel passe par SSH, avec la clé du propriétaire, alors qu'un dépôt public se lit sans authentification.
- **Raison du rejet :** proposition de l'agent de code après le tour 3 de la revue, acceptée le 2026-11-29 : un clone dédié, récupéré anonymement en HTTPS.

### Alternative V : régénérer les parties jouées pendant la construction

- **Options écartées :** (a) régénérer, à chaque construction, les parties jouées sans segments ou aux segments illisibles, dans le dossier de chaque partie sous `.worktrees/stable/runs/` (retenu le 2026-11-29, retiré après l'étape 8) ; (b) les régénérer dans `~/.local/share/fourx/regenerees/<partie>/events/`.
- **Avantages :** une partie plantée réapparaît d'elle-même sur la page, sans commande à lancer.
- **Inconvénients :** (a) le service écrit dans le dépôt de travail, contre la raison même du clone dédié, et il faut des verrous de plus pour qu'une régénération ne croise ni une partie en cours ni une lecture (dossier créé sous un nom temporaire, verrou partagé pendant la lecture, tests de concurrence) ; (b) les segments d'une partie vivent à deux endroits, que la page et les notebooks doivent chercher.
- **Raison du rejet :** le propriétaire a choisi la régénération à la main (2026-11-29, après l'étape 8) : les parties jouées sont rares, et la page affiche la commande à lancer.

### Alternative W : un autre partage du travail dans la tâche `panneau`

- **Options écartées :** (a) la branche calcule les grandeurs des deux côtés et décide ; (b) le code de `main` lit les segments et `invariants.jsonl` des deux parties, calcule les grandeurs des deux côtés et décide (retenu le 2026-11-29, remplacé après l'étape 8) ; (c) deux tâches séparées, la branche téléversant ses seuls segments.
- **Avantages :** (a) une correction de métrique s'applique dès la pull request qui la propose, sans montée de version ; (b) une erreur dans le code de métriques de la branche ne peut pas altérer les grandeurs comparées ; (c) le code de la branche ne peut pas influencer l'environnement de la comparaison.
- **Inconvénients :** (a) la règle de décision viendrait de la branche ; (b) quand `EVENT_SCHEMA_VERSION` change, le code de `main` ne sait pas lire les segments de la branche, et le contrôle obligatoire doit réussir sans comparer ; et les segments et `invariants.jsonl` qu'il lit sont de toute façon produits par le code de la branche ; (c) deux tâches et un transfert de fichiers, pour une protection contre un code délibérément trompeur, hors du modèle de menace.
- **Raison du rejet :** le propriétaire a choisi (2026-11-29, après l'étape 8) que chaque côté calcule ses grandeurs avec son propre code, et qu'un script de `main` compare les deux fichiers. Une erreur de métrique de la branche apparaît comme un écart ; une correction voulue s'annonce par `PANEL_REVISION`.

### Alternative X : se protéger aussi d'un code délibérément malveillant

- **Options écartées :** concevoir la construction quotidienne et la tâche `panneau` pour résister à un code de `main` ou de branche délibérément malveillant.
- **Avantages :** une protection plus forte des secrets du portable et du verdict de la tâche.
- **Inconvénients :** un bac à sable complet et deux tâches séparées, dans lesquels les tours 2 à 4 de la revue ont chacun relevé une nouvelle faille après correction ; une exigence que le niveau 1, §10, et `CLAUDE.md` ne posent pas (« aucun mécanisme technique n'empêche un script de fusionner une pull request aux contrôles verts »).
- **Raison du rejet :** le propriétaire a choisi le modèle « erreurs » (2026-11-29).

### Alternative Y : signaler autrement une construction en échec

- **Options écartées :** (a) un script de secours en bibliothèque standard, lancé par systemd en cas d'échec du service, qui écrit une page rouge « construction en échec » ; (b) écrire la page avec le code déjà présent quand la mise à jour du clone échoue, et afficher l'âge de ce code ; (c) signaler sur la page des unités installées devenues anciennes. Ces trois options avaient été retenues aux tours 4 et 5 de la revue.
- **Avantages :** un échec se voit le jour même, et non au bout de 48 h au plus.
- **Inconvénients :** un second programme et une seconde unité, une métrique de plus et une comparaison des unités installées, avec leurs tests, pour une information que le bandeau des 48 h donne déjà ; la relance automatique de systemd couvre le cas courant (réseau absent au démarrage).
- **Raison du rejet :** le propriétaire a choisi (2026-11-29, après l'étape 8) : un échec avant l'écriture de la page laisse l'ancienne page, que le bandeau signale.

### Alternative AA : préfixer tous les champs de la charge utile

- **Options écartées :** le préfixe `payload_` devant chaque champ de la charge utile, homonyme ou non.
- **Avantages :** une seule règle, sans aucune collision possible quand de nouveaux types apparaissent.
- **Inconvénients :** des noms plus longs dans toutes les requêtes et tous les notebooks (`payload_ship_id`, `payload_quantity`…).
- **Raison du rejet :** le propriétaire a choisi de ne préfixer que les champs homonymes (2026-11-29) ; un test d'unicité des noms attrape une collision future.

### Alternative AB : un fichier marqueur au lieu d'un verrou de partie

- **Options écartées :** un fichier marqueur contenant le numéro du processus du serveur, supprimé à la fermeture.
- **Avantages :** visible avec un simple listage du dossier.
- **Inconvénients :** un marqueur laissé par un plantage fait croire à une partie en cours, et il faut vérifier que le processus existe encore ; un verrou de fichier du système disparaît de lui-même avec le processus.
- **Raison du rejet :** proposition de l'agent de code, acceptée le 2026-11-29 : le verrou de fichier.

### Alternative AC : un invariant non vérifiable à l'orange, ou dans un état à part

- **Options écartées :** l'orange ; un état « inconnu », gris, hors des trois statuts.
- **Avantages :** l'orange distingue une vérification impossible d'une violation ; l'état à part le dit encore plus clairement.
- **Inconvénients :** l'orange laisserait une partie générée plantée moins grave qu'une métrique hors fourchette ; un état à part sort des trois statuts du niveau 1, §9.
- **Raison du rejet :** proposition de l'agent de code, acceptée le 2026-11-29 : un invariant non vérifiable compte comme violé, comme l'état illisible des contrôles après fusion (alternative J).

### Alternative AD : un budget limité aux seuls segments

- **Options écartées :** un budget de volume portant sur les seuls segments d'événements.
- **Avantages :** au plus près du texte du niveau 1 (« un budget de volume d'événements »).
- **Inconvénients :** il laisse hors budget le journal, qui fait l'essentiel de la place (34 Mo sur 35), alors que la politique de conservation demandée par le même passage porte sur lui.
- **Raison du rejet :** proposition de l'agent de code, acceptée le 2026-11-29 : un budget par dossier de partie générée, qui englobe les segments (Technical Plan, point 11).

### Alternative AE : monter la version des événements

- **Options écartées :** passer `EVENT_SCHEMA_VERSION` à 1 avec le passage au Parquet, et `RULES_REVISION` à 2, avec des empreintes de référence régénérées.
- **Avantages :** la version dit aussi la forme de stockage.
- **Inconvénients :** `step` écrit la version dans chaque événement, et les événements entrent dans l'empreinte de l'état : toutes les empreintes changent, M2 change `rules_version`, les références de M1 sont régénérées, et les parties jouées de M1 ne se régénèrent plus (autre `rules_version`) ; la forme se reconnaît déjà aux fichiers.
- **Raison du rejet :** le propriétaire a choisi de garder la version 0 (2026-11-30), après que l'étape 9 de la revue a relevé l'effet sur les empreintes.

### Alternative AF : des scénarios pour la tâche `panneau`

- **Options écartées :** (a) deux scénarios qui lancent le script de comparaison de `.github/scripts/` ; (b) les mêmes scénarios, passant par une fonction de `fourx.tools.panel` livrée par une pull request de fonctionnalité après les scripts.
- **Avantages :** le comportement du panneau serait écrit en français, lisible par le propriétaire, comme les autres règles.
- **Inconvénients :** (a) un scénario en attente doit échouer ; il réussirait dès la pull request protégée qui ajoute le script, sans pouvoir sortir de la liste des scénarios en attente, qui n'est pas un chemin protégé : la CI resterait rouge ; (b) une pull request de plus, et une fonction créée pour le seul scénario.
- **Raison du rejet :** le propriétaire a choisi de retirer ces scénarios (2026-11-30), après que la relecture de l'étape 9 a relevé le blocage.

### Alternative AG : un dossier hors du dépôt pour la construction

- **Options écartées :** `~/.local/share/fourx/`, l'emplacement habituel des données d'une application sous Linux, proposé par l'agent de code jusqu'à l'approbation.
- **Avantages :** le dépôt de travail ne contient rien de ce qu'écrit la construction ; `git clean`, lancé dans le dépôt de travail, ne peut effacer ni la page, ni les parties générées, ni le clone ; une commande `git` lancée dans un clone abîmé ne peut pas remonter jusqu'au dépôt de travail.
- **Inconvénients :** la page et les parties générées sont rangées loin du projet, dans un dossier caché du dossier personnel.
- **Raison du rejet :** choix du propriétaire, à l'approbation (2026-11-30) : un sous-dossier du dépôt de travail, exclu par `.gitignore`.

### Alternative AH : une autre heure pour la construction

- **Options écartées :** 06 h 00, heure locale, proposée par l'agent de code jusqu'à l'approbation.
- **Avantages :** la construction passe après les contrôles de nuit (`nuit.yml`, 03 h 00 UTC) : la page du matin montre ceux de la nuit même.
- **Inconvénients :** aucun n'a été pesé : la conséquence sur les contrôles de nuit a été relevée après la décision, par la revue de l'approbation.
- **Raison du rejet :** choix du propriétaire, à l'approbation (2026-11-30) : 03 h 00. L'effet sur l'affichage des contrôles de nuit est écrit dans Risks & Mitigations.

### Alternative AI : un seul mode d'ouverture du journal

- **Options écartées :** (a) toujours `mode=ro&immutable=1` (retenu jusqu'à la revue des scénarios) ; (b) toujours `mode=ro`.
- **Avantages :** un seul chemin de lecture.
- **Inconvénients :** (a) ignore le WAL : le journal d'une partie en cours ou plantée paraît vide, ou son dernier tick périmé, et la régénération d'une partie plantée échoue ; (b) échoue sur une partie fermée, et sur un `-wal` sans `-shm`, dans un dossier sans droit d'écriture comme celui du service de construction (essais du 2026-11-30).
- **Raison du rejet :** correction proposée par l'agent de code après la revue des scénarios (plan détaillé, point 4), faite à la demande du propriétaire le 2026-11-30, puis précisée par la revue de cette correction : le mode dépend de la présence de `orders.sqlite-wal` et de `orders.sqlite-shm`, avec un second essai (Technical Plan, point 3).

### Alternative AJ (amendement 1) : dessiner les graphiques en SVG, en Python, à la construction

- **Options écartées :** `homepage` écrit chaque graphique en SVG avec la bibliothèque standard ; les bulles sont les infobulles natives du navigateur (élément SVG `<title>`).
- **Avantages :** aucune dépendance ; les graphiques s'affichent sans JavaScript ; tout se teste en Python ; l'échappement reste `html.escape`.
- **Inconvénients :** 200 à 300 lignes de code de dessin (estimation) : échelles, axes, barres arrondies, à écrire et à maintenir ; des bulles natives qui apparaissent après un délai et dont le navigateur impose le style.
- **Raison du rejet :** choix du propriétaire (2026-12-01), qui préfère confier le dessin à une bibliothèque. Réexaminé le 2026-12-02, à l'étape 8 de la revue, avec la liste de ce que Plotly impose (pull request protégée et exception `mypy`, 4,8 Mo, réglages d'interaction à désactiver, règles d'échappement, recoloration du thème, rendu non testable) : Plotly est maintenu.

### Alternative AK (amendement 1) : écrire les données en JSON dans la page, et les dessiner par un script sans bibliothèque

- **Options écartées :** la technique de la maquette : la construction écrit les chiffres en JSON, et un script de la page dessine les graphiques en SVG.
- **Avantages :** le rendu et les bulles de la maquette, repris presque tels quels.
- **Inconvénients :** les tests et la CI n'ont pas de navigateur : le dessin ne serait jamais testé, seulement les données. La sécurité reposerait sur une discipline (`textContent`, JSON protégé contre `</script>`) qu'aucun outil du dépôt ne vérifie, et le JavaScript n'a ni lint ni typage dans le projet.
- **Raison du rejet :** choix du propriétaire (2026-12-01). Avec Plotly non plus, le dessin dans le navigateur n'est pas testé en CI : seules les données des figures le sont. La différence est que ce code de dessin est celui d'une bibliothèque externe, testée par ses mainteneurs, et non du code du projet sans lint ni test.

### Alternative AL (amendement 1) : Altair (Vega-Lite) au lieu de Plotly

- **Options écartées :** Altair, qui décrit le graphique en Python et le fait dessiner par les scripts vega, vega-lite et vega-embed.
- **Avantages :** des barres et des lignes minces, des bandes et des couleurs proches de la maquette ; des bulles qui échappent le HTML par défaut.
- **Inconvénients :** le paquet ne contient pas les trois scripts de dessin. Par défaut, la page les charge depuis un CDN et ne s'affiche plus sans réseau. Les embarquer demande une seconde dépendance, `vl-convert-python`, ou une copie manuelle des scripts dans le dépôt, dont la version peut diverger de celle d'Altair.
- **Raison du rejet :** choix du propriétaire (2026-12-01) ; Plotly fournit son script dans le paquet, et la page reste lisible hors ligne sans autre dépendance.

### Alternative AM (amendement 1) : garder la valeur brute dans un élément masqué

- **Options écartées :** la page garde `<span data-cle="…" hidden>3824217</span>`, lu par les étapes, à côté d'un élément qui affiche « 3 824 217 ».
- **Avantages :** les étapes protégées des scénarios ne changent pas ; pas de pull request de scénarios.
- **Inconvénients :** chaque valeur est écrite deux fois ; une erreur qui ne toucherait que le chiffre affiché passerait les scénarios.
- **Raison du rejet :** choix du propriétaire (2026-12-01) ; avec `data-valeur`, le chiffre affiché et la valeur lue sont portés par le même élément.

### Alternative AN (amendement 1) : une bibliothèque qui produit un SVG statique (matplotlib)

- **Options écartées :** la construction dessine chaque graphique en SVG avec matplotlib.
- **Avantages :** une image fixe, sans JavaScript, identique dans tous les navigateurs.
- **Inconvénients :** pas de survol ; une dépendance de plus, avec ses propres dépendances ; un rendu à régler pour chaque thème.
- **Raison du rejet :** le survol fait partie de la maquette validée. Option ajoutée par l'agent de code après l'étape 7 de la revue, non présentée au propriétaire.

### Alternative AO (amendement 1) : mettre les graphiques dans les notebooks, et garder la page en texte

- **Options écartées :** la page reste celle du plan détaillé, point 10, avec des statuts lisibles ; les graphiques vont dans les notebooks exportés.
- **Avantages :** aucune dépendance ; les notebooks montrent déjà les calculs.
- **Inconvénients :** la page garde les chiffres bruts et les listes de texte que le propriétaire a jugés incompréhensibles ; il faudrait ouvrir un notebook pour voir une évolution.
- **Raison du rejet :** contraire au verdict du 2026-12-01 et à la maquette validée. Option ajoutée par l'agent de code après l'étape 7 de la revue, non présentée au propriétaire.

### Alternative AP (amendement 1) : afficher en tête de carte la valeur de la dernière fenêtre

- **Options écartées :** comme la maquette, la carte affiche la valeur de la dernière fenêtre (7 ‰ pour la vitesse) ; `page_values` gagne une clé par métrique pour cette valeur.
- **Avantages :** le chiffre en tête est le dernier point de la courbe ; c'est la lecture de la maquette validée.
- **Inconvénients :** des clés nouvelles dans `page_values`, ce qui change l'objectif 3 et la liste des valeurs que S4 compare ; deux valeurs par métrique à expliquer.
- **Raison du rejet :** choix du propriétaire (2026-12-02, pendant la revue) : la valeur sur la partie entière, déjà calculée et vérifiée, avec un libellé qui dit ce qu'elle mesure. Pour l'indice de prix, la valeur sur la partie entière est déjà celle de la dernière fenêtre (Technical Plan, point 4) : l'écart ne concerne que les autres métriques.

### Alternative AQ (amendement 1) : renoncer au thème sombre

- **Options écartées :** une seule apparence, claire, sans bouton de thème.
- **Avantages :** moins de JavaScript ; une seule apparence à valider ; aucune règle de style pour recolorer les figures.
- **Inconvénients :** s'écarte de la maquette validée, qui a un bouton de thème.
- **Raison du rejet :** choix du propriétaire (2026-12-02, pendant la revue) ; les figures prennent un gris d'au moins 3:1 sur les deux fonds, et la feuille de style les recolore selon le thème.

### Alternative AR (amendement 1) : la fenêtre des fusions

- **Options écartées :** (a) la fenêtre d'origine, les 7 × 24 heures qui précèdent la lecture de GitHub, comptée par jour local dans la figure ; (b) le jour de lecture et les six jours précédents, texte de l'amendement avant le tour 3 de l'étape 7.
- **Avantages :** (a) aucun changement de collecte ; (b) sept barres seulement.
- **Inconvénients :** (a) les deux barres extrêmes sont partielles, sans que la figure le dise ; (b) avec une construction à 03 h 00, la dernière barre ne compte que les fusions de minuit à 3 h, et la fenêtre ne couvre que six jours et trois heures.
- **Raison du rejet :** choix du propriétaire (2026-12-02, pendant la revue) : sept jours complets, et le jour de lecture à part, marqué « aujourd'hui, en cours ». Réexaminé le 2026-12-02, à l'étape 8, face à une fenêtre unique de sept jours complets pour les nuits et les fusions : maintenu.

## Non-Functional Requirements

- **Durée de la tâche `panneau` en CI :** deux parties de 100 000 ticks (branche et `main`) ; estimation : environ 30 s chacune, extrapolée d'une mesure de 10 000 ticks sur le portable, sans le vérificateur d'invariants ni la seconde installation des dépendances. Mesurée en local au plan détaillé, point 9, puis en CI au plan détaillé, point 12 bis, avant que la protection soit appliquée. La tâche doit rester sous 5 minutes ; sa durée maximale est fixée à 10 minutes.
- **Déterminisme :** les métriques sont des entiers, calculées dans l'ordre des identifiants ; deux calculs sur les mêmes segments donnent les mêmes valeurs. La partie générée est jouée avec `PYTHONHASHSEED` fixé, et un test vérifie qu'elle donne les mêmes grandeurs sous deux valeurs de `PYTHONHASHSEED` (Technical Plan, point 12).
- **Aucun secret :** la construction n'utilise aucun identifiant ; aucun jeton dans le dépôt, les unités systemd ou la page.
- **Aucune donnée du monde en ligne :** il n'existe pas avant M5 ; la page ne lit que des parties locales.
- **Mémoire :** les événements d'une partie restent en mémoire jusqu'à sa fermeture (décision du propriétaire) ; 1 814 événements pour la partie générée de 100 000 ticks.
- **Durabilité :** un segment visible est complet, même après une coupure de courant (`fsync` du fichier et du dossier, Technical Plan, point 3).
- **Stockage :** budget et conservation au Technical Plan, point 11.
- **Mise à jour et retour arrière :** après la mise à jour, les parties jouées de M1 (fichiers `events.jsonl`) apparaissent « sans segments : à régénérer », et se régénèrent à la main : leur `rules_version` est celle du code, puisque M2 ne la change pas. Un retour arrière vers le code de M1 relit les `events.jsonl` des parties antérieures à M2, qui ne sont pas supprimés ; les parties jouées après M2 n'en ont pas, et le code de M1 n'a pas d'outil pour les écrire.

**Ajoutés par l'amendement 1 :**
- **Page lisible hors réseau :** aucune ressource chargée depuis le réseau, et aucune adresse `http` dans la page (Technical Plan, point 8 bis).
- **Poids :** 4,8 Mo de plus dans le dossier de la page (`plotly.min.js`, réécrit à chaque construction), hors du budget du Technical Plan, point 11.
- **Contraste :** séries d'au moins 3:1 sur les deux fonds ; texte, grille et axes des figures de 4,0:1 sur le fond clair et de 4,39:1 sur le fond sombre, sous le seuil de 4,5:1 du WCAG pour le texte courant ; aucun statut porté par la couleur seule (Technical Plan, point 8 bis).
- **Déterminisme de la page :** deux constructions sur les mêmes entrées donnent le même `index.html` (identifiants fixes des figures, fuseau Europe/Paris fixé dans le code).

## Risks & Mitigations

| Risque | Effet | Mesure |
| :-- | :-- | :-- |
| Lecture pendant les renommages d'une fermeture ou d'une régénération | un chiffre croisant plusieurs types peut être faux pour cette lecture | la page, la tâche `panneau` et les notebooks lisent par le module de lecture, qui exige une partie complète ; une fermeture dure moins d'une seconde, et une régénération n'est lancée qu'à la main |
| La partie générée cesse d'être déterministe (un ensemble de textes, dont Python change l'ordre d'un lancement à l'autre, ou une horloge dans une politique) | la tâche `panneau` échoue au hasard, ou laisse passer par chance | `PYTHONHASHSEED` fixé ; test de deux lancements sous deux valeurs de `PYTHONHASHSEED` |
| Une pull request augmente une version pour faire réussir la tâche `panneau` | un changement de comportement passe | le contrôle de garde signale la version changée (étiquette et liste) ; la tâche l'écrit en tête de son résumé ; essai E7 |
| Une erreur dans le code de métriques de la branche | des grandeurs fausses côté branche | elles diffèrent de celles de `main` : écart, donc échec, sauf montée de version, visible du propriétaire ; la règle de décision vient du script de `main` |
| Une partie de la branche viole un invariant | une violation fusionnée | la tâche `panneau` échoue sur les violations de la partie de la branche |
| Une fourchette élargie dans une pull request de fonctionnalité | une dérive passe sans orange | étiquette « fourchettes changées » ; `ranges.py` n'importe que les réglages et les types ; les fourchettes de M1 sont gardées égales à celles de `tests/economie/bornes.py` par un test protégé ; `ranges.py` reste non protégé (décision du propriétaire) |
| Un PNJ qui n'a jamais vendu | invisible pour l'argent inactif et l'inégalité | l'émission plus faible apparaît dans les métriques et dans le panneau ; une grandeur « PNJ sans vente » est en Future Improvements |
| Une régénération vise une partie en cours, ou deux régénérations visent la même partie | fermeture cassée, ou segments mélangés | le serveur tient le verrou de la partie ; la régénération prend le même verrou et refuse un dossier verrouillé |
| La construction échoue avant d'écrire la page (clone, dépendances), par exemple au rattrapage du démarrage, avant que le réseau soit connecté | la page de la veille reste affichée | systemd relance le service toutes les minutes, dix fois au plus ; au-delà, le bandeau des 48 h signale la page ancienne ; la page affiche la commande de relance |
| La partie générée échoue pendant la construction | aucune mesure du jour | « économie et jeu » rouge (« construction en échec ») ; la page est écrite quand même |
| Une directive de systemd sans effet (mal écrite, ou non prise en charge) | l'écriture n'est pas limitée sans que personne le voie | `systemd-analyze --user verify` et deux essais d'écriture d'un fichier témoin à l'installation (dossier personnel, dépôt de travail) ; premier lancement réel |
| La construction (03 h 00, heure de Paris) passe avant les contrôles de nuit (`nuit.yml`, 03 h 00 UTC, soit 04 h 00 en hiver et 05 h 00 en été à Paris) | la section « avancement du projet » montre les contrôles de la nuit précédente : un échec de nuit n'apparaît sur la page que le lendemain, et la fraîcheur affichée vaut déjà environ 24 h | effet accepté avec l'heure choisie par le propriétaire (2026-11-30, alternative AH) ; le statut d'un échec de nuit reste rouge dès la construction suivante ; GitHub envoie toujours son courriel d'échec |
| Unités installées devenues anciennes | la construction tourne avec une ancienne configuration | la pull request qui change les unités demande, dans son résumé, de relancer `make installer-accueil` |
| Coupure de courant pendant l'écriture des segments | un segment visible mais incomplet | `fsync` du fichier et du dossier ; un segment illisible marque la partie « à régénérer » ; une partie générée est rejouée le lendemain, une partie jouée se régénère à la main |
| Une erreur du code de la construction efface ou modifie des fichiers | perte de données du dossier personnel, du dépôt de travail ou des parties jouées | écriture limitée aux dossiers de la construction et d'`uv`, vérifiée à l'installation ; la conservation refuse tout chemin hors de son dossier ; clone dédié, avec son propre `.git/` |
| Une erreur du code de la construction agit sur le dépôt GitHub | fusion ou réglage modifié | aucun identifiant : la construction lit le dépôt et l'API GitHub anonymement |
| API GitHub injoignable, ou limite de 60 requêtes par heure atteinte (adresse partagée) | « avancement du projet » sans données | rouge, avec la cause ; la construction suivante relit l'état |
| Texte venu de tiers ou d'une erreur dans la page | du HTML ou un script injecté | gabarit qui échappe tout par défaut, dans `index.html` et dans le notebook exporté ; textes de GitHub en texte brut dans le notebook ; test d'un titre de pull request qui contient des balises |
| Les tests de `tests/observabilite/` modifiés avant leur protection | un test affaibli entre sa création et sa protection (plan détaillé, point 12 bis, palier 5) | ils ne sont créés qu'au plan détaillé, points 9 à 11, et protégés au plan détaillé, point 12 bis ; le propriétaire relit leur création |
| Une seule graine pour les parties générées | un écart propre à d'autres mondes passe inaperçu | le contrôle `rejeu` et les tests de propriétés (qui tirent au hasard des mondes et des graines) couvrent d'autres graines ; revoir le choix si un tel écart est trouvé |
| Disque plein | parties ou page perdues | conservation des 7 dernières parties générées ; place occupée affichée ; « budget dépassé » au-delà de 52 Mo par partie |
| Le portable reste éteint | page périmée | rattrapage au démarrage et bandeau au-delà de 48 h |
| Navigateur qui bloque les scripts | pas de bandeau | l'heure de construction reste écrite en clair |
| Type des comptes absent des événements | métriques fausses quand un nouveau type de compte apparaît | test qui vérifie la règle de la tranche 0 ; un événement d'ouverture de compte est prévu (Future Improvements) |
| Partie plantée | aucun segment | partie générée : rouge, « partie générée incomplète » ; partie jouée : listée « sans segments : à régénérer », avec la commande |

**Risques ajoutés par l'amendement 1 :**

| Risque | Effet | Mesure |
| :-- | :-- | :-- |
| Le rendu de Plotly s'éloigne de la maquette (bulles, axes, marges) | la page reste difficile à lire | réglages du Technical Plan, point 8 bis ; deux pages construites par la branche (données réelles, cas orange et rouge) soumises au propriétaire avant la fusion, puis verdict sur la page réelle (plan détaillé, points 12 sexies et 12 septies) |
| Une figure illisible dans un des deux thèmes | texte ou grille invisibles | gris neutre de 4,0:1 et 4,39:1 sur les deux fonds, recoloré par la feuille de style selon le thème ; les deux thèmes sont regardés aux verdicts |
| Le chiffre en tête d'une carte (sur la partie entière) diffère du dernier point de la courbe | lecture faussée : 111 ‰ à côté d'une courbe de vitesse qui finit à 7 ‰ ; une émission de 4 249 140 sur la partie au-dessus d'une bande par fenêtre de 1 à 900 000 | libellé qui dit sur quoi porte le chiffre (choix du propriétaire, alternative AP) ; verdicts du propriétaire |
| Un titre de pull request entre dans une bulle sans échappement | du HTML interprété par Plotly (gras, liens), ou `%{…}` interprété | titres par `customdata`, échappés, jamais collés au gabarit ; test de l'objectif 15 |
| Plotly sans annotations de types | `mypy --strict` refuse l'import, et la pull request de fonctionnalité ne peut pas toucher `mypy.ini` | exception `[mypy-plotly.*]` dans la pull request protégée de la dépendance (plan détaillé, point 12 quater) |
| Le contrôle `mutation` échoue sur `homepage.py` | des textes de présentation non testés font survivre des mutants | figures dans `tools/figures.py` ; textes de présentation en constantes de module ; tests de la mise en page et de la configuration des figures ; scores notés dans la pull request |
| Une mise à jour de Plotly change le rendu, l'API ou les classes que recolore la feuille de style | figures absentes, déformées ou mal colorées | version fixée (`plotly==7.1.0`) ; une mise à jour passe par une pull request protégée (`pyproject.toml`, `uv.lock`) et par la construction réelle ; le gris des figures garde ses contrastes sans la feuille de style |
| Navigateur qui bloque les scripts (graphiques) | pas de graphiques ni de bulles | les valeurs, les mentions de fourchette, les tableaux des chiffres et la liste des fusions restent écrits en HTML ; complète la ligne du tableau d'origine (bandeau) |
| Le chiffre affiché diffère de la valeur lue par les tests | un chiffre faux à l'écran, tests verts | un seul élément porte le texte et `data-valeur` ; un test vérifie que le texte est la forme lisible de `data-valeur` |
| La construction (03 h 00, heure de Paris) passe avant l'exécution de `nuit.yml` qui la suit (03 h 00 UTC) | le repère du jour serait vide chaque matin, ou contredirait le statut | le jour de lecture sans exécution terminée est « pas encore passé », neutre ; il prend son résultat dès qu'une exécution de ce jour existe (rattrapage au démarrage, lancement à la main) |
| `github_status` ne lit que 50 pull requests fermées | des jours affichés à zéro à tort dans la figure des fusions | `merged_truncated` ; la page écrit « liste tronquée » |
| Le jour de lecture ne couvre que les heures qui précèdent la construction (03 h 00) | une barre du jour presque vide, lue comme une baisse | barre du jour à part, distinguée et libellée « aujourd'hui, en cours » (alternative AR) |
| Une modification future de `figures.py` ou de la feuille de style casse le rendu sans qu'aucun test le voie | page illisible, découverte seulement quand le propriétaire l'ouvre | Plotly valide les propriétés des figures en Python ; une pull request qui touche `figures.py` ou la feuille de style de la page joint une page construite, que le propriétaire regarde avant de fusionner |

## Additional Resources

- Mesures exploratoires du 2026-11-26 sur le portable : partie de PNJ de 10 000 ticks en 2,8 s (152 événements) ; partie générée de 100 000 ticks : métriques du Technical Plan, point 4.
- Mesure du 2026-11-29 : taille d'un dossier de partie générée (Technical Plan, point 11).
- Calculs du 2026-11-29 : borne de la vitesse de circulation sur tous les prix des stations et les quantités de 1 à 2 000 (200 ‰, pour une vente d'une unité à 12) ; contre-exemple de l'indice de prix (une formule pondérée par les quantités donne 1 181 ‰ au lieu de 1 400 ‰ : d'où la formule exacte du Technical Plan, point 4).
- Essai du 2026-11-29 avec les versions fixées par `uv.lock` (DuckDB 2.0.0, marimo 0.25.2, Python 3.15.2, pyarrow absent) : écriture par `COPY … TO '….parquet.tmp' (FORMAT PARQUET)` puis renommage, relue avec ses valeurs nulles ; fichier vide avec colonnes relu (0 ligne) ; un notebook reçoit ses paramètres par `mo.cli_args()`, et `marimo export html carnet.py -- --partie runs/test-123` donne un HTML qui contient la sortie calculée (« dossier recu : runs/test-123 ; valeur-test : 2468 »).
- Essais du 2026-11-30 sur le portable (Python 3.15.2 du projet, SQLite 3.53.1), sur des bases en mode WAL écrites ligne à ligne avec un `commit` par ligne, fichiers et dossier rendus non inscriptibles par `chmod` : base fermée normalement, lue par `immutable=1` (300 lignes) et refusée par `mode=ro` (« attempt to write a readonly database ») ; base d'un processus arrêté par `os._exit`, refusée par `immutable=1` (« no such table ») et lue par `mode=ro` (500 lignes) ; base écrite par un processus encore ouvert, refusée par `immutable=1` et lue par `mode=ro` depuis un autre processus (700 lignes) ; `-wal` sans `-shm`, refusé par `mode=ro` (« unable to open database file »).
- Emplacements relevés sur le portable le 2026-11-29 : `uv` dans `~/.local/bin/uv`, ses Python dans `~/.local/share/uv/python`, son cache dans `~/.cache/uv` ; Python 3.15.2 du projet installé par `mise` ; dépôt distant habituel en SSH (`git@github.com:EZPK/4X.git`).

**Ajoutés par l'amendement 1 :**
- Maquette du 2026-12-01 ([accueil-m2.html](./maquettes/accueil-m2.html)), faite avec les chiffres de la construction réelle du même jour (partie générée 20261201-084203, 11 parties jouées, 24 fusions sur sept jours), validée par le propriétaire.
- Essai du 2026-12-01 avec Plotly 7.1.0 (Python 3.15, environnement séparé) : `plotly.io.to_html(…, include_plotlyjs="directory", full_html=False)` référence `plotly.min.js` par un chemin relatif ; un texte `</script><img …>` placé dans une figure est écrit en `\u003c\u002fscript\u003e…` dans le JSON de la page ; `plotly.min.js` pèse 4 815 814 octets. Résolution des dépendances par `uv` : `plotly==7.1.0` est la plus récente version que permet `exclude-newer = "2026-10-28"` ; ses dépendances, `narwhals` 2.28.0 et `packaging` 26.3, sont déjà dans `uv.lock`. Vérifié le 2026-12-02 : Plotly 7.1.0 ne livre pas de fichier `py.typed` ; `plotly.io.to_html(figure, full_html=False, include_plotlyjs=False, div_id=…, config={"displayModeBar": False})` n'écrit aucune adresse `http` (recherche de `https?://` dans la sortie : aucune).
- Validation des couleurs du 2026-12-01, par le validateur de palette du skill `dataviz` de Claude Code (hors du dépôt) : `#2f84e4` et `#ee6b2a` passent ses cinq vérifications sur `#ffffff` et sur `#191919` (luminance adaptée au fond, saturation suffisante, écart de couleur ΔE de 26,4 sous simulation de daltonisme, seuil 8, et de 33,8 en vision normale, seuil 15, contraste d'au moins 3:1). Calcul du 2026-12-02 (formule de contraste du WCAG) : le gris `#7f7f7f` fait 4,0:1 sur `#ffffff` et 4,39:1 sur `#191919` ; aucun gris n'atteint 4,5:1 sur les deux fonds ; `#fbb315` fait environ 1,8:1 sur `#ffffff`.

## Future Improvements

- **Segments par tranche de ticks pour le serveur persistant (M5)**, qui ne s'arrête jamais : un segment par partie n'y tient plus.
- **Un événement d'ouverture de compte**, avec son type, dès qu'un autre type que le portefeuille personnel apparaît.
- **Une grandeur « PNJ sans vente sur la fenêtre »**, si un PNJ qui ne vend jamais doit être détecté directement.
- **Plusieurs graines pour les parties générées**, si un écart propre à d'autres mondes est trouvé.
- **Les domaines « joueurs IA » (M4) et « santé technique » (M5)** sur la même page.

**Ajoutés par l'amendement 1 :**
- **Des causes écrites avec des nombres lisibles** (séparateur de milliers, unités), en changeant `status.py` et en vérifiant les sous-chaînes que cherchent les scénarios.

## Detailed Implementation Plan

Le plan suit le circuit des pull requests de `CLAUDE.md` : une seule pull request de chaque type ouverte à la fois ; une pull request de fonctionnalité ne s'ouvre qu'après la fusion de la pull request de scénarios correspondante ; une pull request de fonctionnalité ne touche aucun chemin protégé (la liste qui fait foi est `.github/chemins-proteges.txt`). Chaque pull request laisse verts les 12 contrôles obligatoires de M1. Quatre conséquences :
- le passage du JSONL au Parquet se fait en trois temps (points 5, 6 et 7) : à la fin de M1, deux fichiers protégés lisent les événements dans `events.jsonl` : le test `tests/rejeu/partie_reference.py`, après la partie, et la définition d'étapes `Serveur.evenements()` de `tests/scenarios/steps/steps_partie.py`, pendant ou après la partie (appelée aussi par `steps_ecrans.py` et `steps_rejeu.py`). D'abord le code donne les événements par `Game.events()` et `read_events`, encore sur le JSONL ; puis les fichiers protégés passent par ces fonctions ; enfin l'écriture passe au Parquet. Trois tests non protégés lisent aussi `events.jsonl` (`tests/server/test_partie.py`, `tests/server/test_evenements.py`, `tests/tools/test_economy.py`) : ils changent au point 7 ;
- les tests de `tests/observabilite/` sont créés par des pull requests de fonctionnalité, puis protégés au point 12 bis (palier 5), une fois fusionnés ;
- le script de comparaison du panneau, son lanceur et le lecteur des versions vivent sous `.github/scripts/`, un chemin protégé, avec leurs tests sous `tests/outillage/`, protégé aussi : ils arrivent au palier 5, en deux pull requests protégées (les scripts, puis la tâche). Le panneau n'a pas de scénario (décision du propriétaire, 2026-11-30) : un scénario qui lance un script de `.github/` réussirait dès la pull request protégée qui l'ajoute, sans pouvoir sortir de la liste des scénarios en attente ; il est couvert par `tests/outillage/test_panneau.py`, le canari `metrique-sans-version` et les essais E6 et E7 ;
- le contrôle de mutation compare chaque fichier modifié de `src/fourx/` à sa version de `main` (`.github/scripts/mutation.py`) : le score de mutation (la part des erreurs introduites que les tests attrapent) ne doit pas baisser pour `schema/events.py`, `server/game.py`, `server/events_writer.py`, et pour `tools/segments.py` et `tools/status.py` quand ils sont modifiés une deuxième fois (points 7 et 10) ; `schema/events.py` doit en outre atteindre 80 %, le plancher que la tâche de nuit applique à tout `schema/`. Les tests qui lisent `notebooks/` ou `outils/` en ont besoin dans la copie de travail de mutmut (point 3) ; les tests longs portent la marque pytest `lent`, qui les sort de la mutation et les fait tourner dans la tâche `rejeu`.

Si le propriétaire refuse l'ADR 0008 ou l'ADR 0009 au point 2, l'agent de code s'arrête avant le point 3 et revient vers lui : le point 3 applique le contrat d'imports de l'ADR 0008, les points 9 à 13 en dépendent, et le point 7 suppose l'ADR 0009.

### Palier 1 : documents (pull requests protégées)

#### 1. Action : ce document, l'ADR 0008 et la revue

- `docs/designs/niveau-2-m2-observabilite.md` (Create) : ce document, au statut Proposed.
- `docs/adr/0008-tools-importe-clients-et-policies.md` et `docs/adr/0009-evenements-parquet-en-version-0.md` (Create) : les deux ADR, au statut « proposée ».
- `docs/adr/README.md` (Modify) : les lignes 0008 et 0009 dans l'index.
- `docs/feuille-de-route.md` (Modify) : M2 passe à « en revue ».
- `docs/revues/2026-11-26-niveau-2-m2-observabilite/` (Create) : les rapports de la revue EGM complète (étapes 5 à 9).

#### 2. Action : approbation (sur décision du propriétaire)

- `docs/designs/niveau-2-m2-observabilite.md` (Modify) : statut Approved ; les questions ouvertes tranchées.
- `docs/adr/0008-tools-importe-clients-et-policies.md`, `docs/adr/0009-evenements-parquet-en-version-0.md` et `docs/adr/README.md` (Modify) : « acceptée ».
- `docs/designs/architecture-niveau-1.md` (Modify) : §1, la ligne de `tools` écrite dans l'ADR 0008, et le schéma ; §9 et §11, les mentions des événements de M2 écrites dans l'ADR 0009.
- `docs/glossaire.md` (Modify) :
  - paquet `tools` ;
  - les identifiants du Technical Plan, point 13 ;
  - les termes : modèle de menace, segment d'événements, renommage atomique, partie complète, verrou de partie, partie générée, partie jouée, version stable, construction quotidienne, clone dédié, contrôle après fusion (lu sur les exécutions), contrôles de nuit, exécution, résultat net, panneau, grandeur du panneau, fourchette de métrique, écart entre la destruction et les taxes, champ homonyme et préfixe `payload_`, enveloppe, charge utile, fenêtre, fin de partie, non mesurable, invariant non vérifiable, état illisible, règle de conservation, indice de prix, vitesse de circulation, part de l'argent inactif, inégalité des portefeuilles, fraîcheur des contrôles de nuit, notebook, âge de la page, place occupée, budget de stockage ;
  - `T_inactif` reçoit son nom définitif.
- `docs/feuille-de-route.md` (Modify) : M2 passe à « approuvé ».

### Palier 2 : outillage (pull request protégée)

#### 3. Action : contrat d'imports et dépendances

- `.importlinter` (Modify) : le contrat d'imports de `tools` n'interdit plus que `fourx.training`.
- `pyproject.toml` (Modify) : `duckdb==2.0.0` passe du groupe `notebooks` aux dépendances du jeu ; marimo reste dans `notebooks` ; `[tool.uv]` reçoit `default-groups = ["dev", "notebooks"]`, pour que `uv sync --locked` installe marimo en CI (tâches `tests` et `mutation`, et la base extraite par `mutation.py`) et dans la construction (Technical Plan, point 10).
- `uv.lock` (Modify) : régénéré par `uv lock`, sans autre changement de version (`exclude-newer` inchangé). pyarrow n'y entre pas. DuckDB 2.0.0 fournit ses annotations de types (`py.typed`, vérifié le 2026-11-30) : `mypy.ini` ne change pas.
- `.gitignore` (Modify) : `/observabilite/`, le dossier de la construction (Technical Plan, point 9 ; décision du propriétaire, 2026-11-30).
- `setup.cfg` (Modify) : `also_copy` reçoit `notebooks` et `outils`, pour que les tests qui les lisent trouvent ces dossiers dans la copie de travail de mutmut.

### Palier 3 : scénarios (pull request de scénarios)

#### 4. Action : scénarios de M2, en attente

- `tests/scenarios/observabilite.feature` (Create) : huit scénarios en français, en attente, numérotés ici ; les points suivants les retirent de la liste des scénarios en attente :
  - S1 « Une partie fermée laisse un segment par type d'événement, et aucun fichier temporaire » ;
  - S2 « Une partie plantée ne laisse aucun segment visible, et ses segments se régénèrent depuis son journal » ;
  - S3 « La régénération refuse un journal d'une autre rules_version, et une partie verrouillée » ;
  - S4 « Chaque métrique de jeu ou d'économie de la page se recalcule à partir des seuls segments de la partie générée » ;
  - S5 « Le domaine économie et jeu passe au rouge quand la partie générée viole un invariant, quand elle est incomplète, ou quand la construction a échoué en la jouant » ;
  - S6 « Le domaine économie et jeu passe à l'orange quand une métrique sort de sa fourchette » ;
  - S7 « L'indice de prix est non mesurable tant qu'au moins un minerai n'a jamais été vendu » ;
  - S8 « Le domaine avancement du projet passe au rouge quand un résultat net est un échec ou que l'état des contrôles après fusion est illisible, et à l'orange quand la fraîcheur des contrôles de nuit dépasse 48 h ».
- `tests/scenarios/steps/steps_observabilite.py` (Create) : leurs définitions d'étapes, qui n'appellent que les interfaces du Technical Plan, point 13, et n'importent `fourx` qu'à l'intérieur des fonctions, par `importlib`, comme les autres modules d'étapes. Les étapes de S4, S5, S6 et S8 construisent la page par `fourx.tools.homepage` et lisent ses valeurs par `page_values` et ses statuts dans `index.html` : elles ne peuvent pas réussir avant le point 10. L'état GitHub est simulé en écrivant un `github.json` de test, et l'état de la construction en écrivant un `construction.json` de test, jamais par un appel réseau.
- `tests/scenarios/test_scenarios.py` (Modify) : `from tests.scenarios.steps.steps_observabilite import *  # noqa: F403`.
- `tests/scenarios/en_attente.txt` (Modify) : ajoute S1 à S8, une ligne `observabilite.feature::<titre>` chacun.

### Palier 4 : fonctionnalités

#### 5. Action : accès aux événements, encore sur le JSONL (pull request de fonctionnalité)

- `src/fourx/server/game.py` (Modify) : garde en mémoire les événements écrits, et `events()` les rend, pendant la partie et après sa fermeture ; l'écriture de `events.jsonl` ne change pas.
- `src/fourx/tools/segments.py` (Create) : `read_events(run_dir)`, qui lit pour l'instant `events.jsonl` et rend les objets `Event` triés par (`tick`, `seq`).
- `tests/server/test_partie.py` (Modify) et `tests/tools/test_segments.py` (Create) : `events()` rend les mêmes événements que le fichier, pendant la partie et après la fermeture ; lecture d'un dossier de partie de test par `read_events`.

#### 6. Action : les fichiers protégés passent par `Game.events()` et `read_events` (pull request protégée, puis pull request de scénarios)

- `tests/rejeu/partie_reference.py` (Modify, pull request protégée) : lit les événements par `fourx.tools.segments.read_events` après la fermeture, au lieu de `events.jsonl`.
- `tests/scenarios/steps/steps_partie.py` (Modify, pull request de scénarios, sans scénario nouveau ; une pull request protégée ne peut pas contenir de définitions d'étapes) : `Serveur.evenements()` rend `list(self.jeu.events())` (une liste, comme aujourd'hui : `steps_rejeu.py` la compare à une liste, après la fermeture de la partie) ; la docstring (le commentaire en tête du fichier) ne dit plus que les événements sont lus dans `events.jsonl`, mais par `Game.events()`. `steps_ecrans.py` ne change pas.
- `tests/scenarios/steps/steps_rejeu.py` (Modify, même pull request) : la convention de sa docstring sur la lecture des événements dit la même chose.

#### 7. Action : le passage au Parquet (pull request de fonctionnalité)

- `src/fourx/schema/events.py` (Modify) : `event_columns`, qui donne, pour chaque type, le nom de sa table et ses colonnes ordonnées avec leurs types DuckDB, déduites des types `msgspec` par les règles de dépliage et du préfixe `payload_` du Technical Plan, point 2 ; `EVENT_SCHEMA_VERSION` reste 0 ; les docstrings qui parlent de JSONL disent les segments.
- `src/fourx/server/events_writer.py` (Modify) : `EventsWriter(events_dir)` garde les événements en mémoire ; à la fermeture, pour chaque type :
  1. crée une table DuckDB en mémoire avec les colonnes de `event_columns`, et la remplit par `executemany` ;
  2. l'écrit par `COPY … TO 'events/<type>.parquet.tmp' (FORMAT PARQUET)` ;
  3. fait un `fsync` du fichier, le renomme, puis fait un `fsync` du dossier.

  Un type sans événement donne un fichier sans ligne, avec ses colonnes. `events.jsonl` n'est plus écrit.
- `src/fourx/server/game.py` (Modify) : dès la création du dossier de la partie, prend `fcntl.flock(LOCK_EX | LOCK_NB)` sur `run.lock` et le garde jusqu'à la fermeture ; crée le dossier `events/` ; `events()` rend les événements gardés par `EventsWriter`, aussi après la fermeture.
- `src/fourx/tools/segments.py` (Modify) :
  - `read_events` lit les neuf segments avec DuckDB, et lève `IncompleteRun` sur une partie qui n'est pas complète ;
  - `run_state(run_dir)` rend l'état de la partie (`RunState`), dans l'ordre de décision du Technical Plan, point 3 ;
  - `run_info(run_dir)` lit la graine et la `rules_version` dans l'instantané (comme `tools/replay.py`), et le dernier tick dans le journal, ouvert par `sqlite3.connect("file:…?mode=ro", uri=True)` si `orders.sqlite-wal` et `orders.sqlite-shm` existent, et par `sqlite3.connect("file:…?mode=ro&immutable=1", uri=True)` sinon, avec un second essai sur une `sqlite3.Error` (Technical Plan, point 3), hors d'`OrderLog`, qui l'ouvrirait en écriture ; chaque champ vaut `None` s'il ne peut pas être lu ;
  - `complete(run_dir)` dit si les neuf fichiers sont présents ;
  - `locked(run_dir)` ouvre `run.lock` en lecture seule, sans le créer, et essaie `LOCK_SH | LOCK_NB` ;
  - `connect(run_dir)` rend une connexion DuckDB sur les seuls segments d'une partie complète ;
  - une erreur de lecture Parquet, ou une colonne `event_schema_version` différente de la version du code, donne `UNREADABLE` ;
  - `python -m fourx.tools.segments regenerer <dossier>`, dans cet ordre : prend le verrou de la partie (`LOCK_EX | LOCK_NB`) et refuse le dossier s'il est pris ; puis supprime les `.tmp` de ce seul dossier ; puis refuse un journal d'une autre `rules_version` que celle du code (la `rules_version` de l'instantané, lue par `run_info`), et un dossier sans instantané ni journal, avec un code différent de 0, sans trace d'exception ; puis rejoue le journal à partir de l'instantané par la fonction de rejeu de M1 (`replay_orders`) et écrit les segments par `EventsWriter`.
- `notebooks/economie_m1.py` (Delete) et `notebooks/economie.py` (Create) : le notebook de l'économie lit les segments par `read_events` et `connect` ; son dossier de partie lui arrive en paramètre (`mo.cli_args()`).
- Tests (Modify : `tests/schema/test_schema.py`, `tests/server/test_evenements.py`, `tests/server/test_partie.py`, `tests/tools/test_economy.py`, `tests/tools/test_segments.py`) :
  - aller-retour exact écriture-lecture pour chaque type, identifiants d'ordre absents compris ; noms de colonnes uniques dans chaque table (`payload_actor_id` et `payload_actor_kind` pour `character_created`) ;
  - fichier sans ligne par type ; aucun `.tmp` lisible ; interruption simulée avant chaque renommage ; segment illisible ; colonne `event_schema_version` différente ;
  - régénération identique aux segments d'origine, y compris par-dessus des segments illisibles et pour une partie qui n'a que `events.jsonl` ; refus d'une autre `rules_version` ; refus d'un dossier verrouillé ; verrou libéré à la fermeture ; `locked` sur un dossier sans `run.lock` ; une ligne de test par règle de `run_state` ; `run_state` et `run_info` sur un dossier qui ne contient que `events/` ; `run_info` sur un dossier et des fichiers rendus non inscriptibles (`chmod -w`) : partie fermée ; partie plantée dont le journal garde `-wal` et `-shm` ; partie en cours, le journal étant écrit par un autre processus ; `-wal` sans `-shm` ; journal illisible (`last_tick` à `None`) ; `run_state` sur un dossier réduit à `events/` d'une autre `rules_version` (`OTHER_RULES`).

  Ces tests tournent dans l'environnement de la CI, où pyarrow n'est pas installé.
- L'agent de code mesure la taille des segments de la partie générée (jouée par `tests/rejeu/partie_reference.jouer`, en attendant `play` au point 9) et la note dans la description de la pull request ; il vérifie aussi que `schema/events.py` garde un score de mutation d'au moins 80 %.
- `tests/scenarios/en_attente.txt` (Modify) : retire S1, S2 et S3.

#### 8. Action : métriques, invariants et fourchettes (pull request de fonctionnalité)

- `src/fourx/tools/metrics.py` (Create) : `compute(events, tunables, same_rules)`, qui rend `Metrics` (Technical Plan, point 13) : les six métriques du Technical Plan, point 4, par fenêtre et sur la partie entière, la croissance de la masse et l'écart entre la destruction et les taxes, en entiers avec une seule division finale ; l'émission, la destruction et la masse viennent de `window_stats`, inchangée ; « non mesurable » (`None`) quand le dénominateur est nul, et pour l'indice tant qu'au moins un minerai n'a jamais été vendu ou quand `same_rules` est faux (la `rules_version` des événements diffère de celle du code, Technical Plan, point 4) ; indice et Gini par les formules du Technical Plan, point 4. `python -m fourx.tools.metrics <dossier de partie>` affiche les métriques d'une partie.
- `src/fourx/tools/invariants.py` (Create) : `Violation` et `InvariantChecker` (Technical Plan, points 5 et 13) : les trois invariants, avec les totaux cumulés de l'invariant 3, et le contrôle des compteurs du registre, avec ses deux textes de violation (Technical Plan, point 5), comptés pour l'invariant 2.
- `tests/proprietes/test_proprietes.py` (Modify, chemin non protégé) : appelle `InvariantChecker` au lieu de sa copie des trois invariants ; garde ses contrôles propres (capacité des soutes, budget, suite des `seq`).
- `src/fourx/tools/ranges.py` (Create) : `idle_threshold_ticks = 10_000`, et `metric_ranges(initial, npc_count, tunables)`, qui rend les fourchettes du Technical Plan, points 6 et 8, extrémités incluses :
  - croissance de la masse et émission : les fourchettes de M1, par la même méthode que `tests/economie/bornes.py` ;
  - écart entre la destruction et les taxes : de 0 à 0 ;
  - indice de prix et vitesse de circulation : les bornes du Technical Plan, point 6, sur les prix des stations de l'état initial, la taxe arrondie par `mul_div_ceil` ;
  - émission : de 1 à `emission_max` ;
  - part de l'argent inactif et inégalité : de 0 à 100 ‰ ;
  - fraîcheur des contrôles de nuit : de 0 à 172 800 s (48 h).

  `ranges.py` n'importe que `fourx.core.state`, `fourx.core.tunables`, `fourx.core.arith` et `fourx.schema`.
- `src/fourx/tools/status.py` (Create) : `Status`, `BuildState` et `economy_status` (Technical Plan, points 8 et 13) ; `GithubState` et `progress_status` viennent au point 10.
- `notebooks/economie.py` (Modify) : affiche les six métriques par fenêtre, la croissance de la masse, les fourchettes et les violations d'invariants, en appelant les mêmes fonctions.
- `tests/tools/test_metrics.py`, `tests/tools/test_invariants.py`, `tests/tools/test_ranges.py`, `tests/tools/test_status.py` (Create) :
  - chaque métrique sur des événements construits à la main, dont les cas limites (aucune vente, un minerai jamais vendu, un seul portefeuille, masse nulle, vente d'une seule unité à 12, nombres de fenêtres différents) ; l'indice sur l'exemple de test du Technical Plan, point 4 (1 400 ‰) ; le maximum du Gini pour 5 portefeuilles (800 ‰) ; la règle « tout compte autre que l'émission et la destruction est un portefeuille personnel » ;
  - chaque violation d'invariant détectée, dont un compteur de destruction augmenté sans écriture (texte exact) ; les états des tests sont construits avec `tests/aide_monde.py` ;
  - les bornes de l'indice (814 et 1 227 ‰) et de la vitesse (200 ‰) sur le monde de la graine 1 avec les réglages actuels ; les imports de `ranges.py` limités à la liste ci-dessus ;
  - `economy_status` cas par cas ;
  - mêmes métriques sous deux valeurs de `PYTHONHASHSEED` (deux sous-processus).
- `tests/scenarios/en_attente.txt` (Modify) : retire S7.

#### 9. Action : la partie générée et ses grandeurs (pull request de fonctionnalité)

- `src/fourx/server/game.py` (Modify) : paramètre facultatif `on_tick(before, after, events)`, appelé à chaque tick.
- `tests/server/test_partie.py` (Modify) : `on_tick` appelé une fois par tick, avec l'état avant, l'état après et les événements du tick ; aucun appel sans rappel.
- `src/fourx/tools/generated_game.py` (Create) : `PANEL_REVISION = 1` ; `creer_pnj`, déplacée depuis `fourx/__main__.py` ; `play(runs_dir, tunables, seed=1, ticks=100_000) -> Path`, la partie générée du Technical Plan, point 12, qui appelle `InvariantChecker` à chaque tick par `on_tick`, écrit `invariants.jsonl` à la fin et rend le dossier de la partie.
- `src/fourx/__main__.py` (Modify) : `from fourx.tools.generated_game import creer_pnj as creer_pnj` (réexportation explicite, exigée par `mypy` en mode strict : `tests/rejeu/partie_reference.py`, protégé, l'importe encore de là jusqu'au point 12 bis) ; retire les imports devenus inutiles (`npc_count`, `Tunables`), sans quoi `lint` échoue.
- `tests/test_point_d_entree.py`, `tests/server/test_partie.py`, `tests/tools/test_economy.py` (Modify) : importent `creer_pnj` depuis `fourx.tools.generated_game`.
- `src/fourx/tools/panel.py` (Create) : `grandeurs(metrics)`, qui rend les cinq grandeurs sous les clés de `grandeurs.json` ; `python -m fourx.tools.panel jouer <dossier des parties> [--ticks N]` (Technical Plan, points 7 et 13) : refuse de tourner (code 2) si `PYTHONHASHSEED` n'est pas fixé ; joue la partie générée par `play` ; lit ses segments par `read_events` ; calcule les grandeurs par `compute` et `grandeurs` ; écrit `grandeurs.json` ; affiche le chemin du dossier de la partie.
- `tests/tools/test_panel.py` (Create) : `grandeurs` sur des événements construits à la main (clés et valeurs exactes) ; le refus sans `PYTHONHASHSEED`.
- `tests/observabilite/test_determinisme_partie_generee.py` (Create, marque `lent`) : deux sous-processus `panel jouer --ticks 10000`, avec `PYTHONHASHSEED=0` et `PYTHONHASHSEED=1`, écrivent le même `grandeurs.json`.
- L'agent de code mesure en local la durée de `panel jouer`, refait les mesures du Technical Plan, point 4, par `python -m fourx.tools.metrics`, et note les deux dans la description de la pull request.

#### 10. Action : la page d'accueil (pull request de fonctionnalité)

- `src/fourx/tools/status.py` (Modify) : `GithubState` et `progress_status` (Technical Plan, points 8 et 13).
- `src/fourx/tools/homepage.py` (Create) : `python -m fourx.tools.homepage` (options au Technical Plan, point 13) :
  - calcule les fourchettes par `metric_ranges(world.generate(1, tunables), npc_count(1, tunables), tunables)` (Technical Plan, point 8) ;
  - choisit la dernière partie générée (dossier le plus récent de la racine) et liste les parties jouées avec leur état (`run_state`, `locked`) et la commande de régénération des parties à régénérer ;
  - calcule le statut et sa phrase des deux sections qui en ont un (« économie et jeu », « avancement du projet »), puis le contenu de la section « parties jouées », les métadonnées des parties (`run_info`) et de la page, la place occupée et « budget dépassé » ; lit `construction.json` et `github.json` ;
  - écrit `index.html` en bibliothèque standard, chaque valeur insérée passant par `html.escape`, nombres sans séparateur, avec l'heure de construction, le script du bandeau et la commande de relance quand une section n'est pas verte ;
  - exporte les trois notebooks par `marimo export html … -- <paramètres>`, en trouvant `notebooks/` à partir du dossier du projet ;
  - chaque valeur affichée porte sa clé dans un attribut `data-cle` ; `page_values` rend ces valeurs par clé, pour le test de recalcul et le test des notebooks.
- `src/fourx/tools/github_status.py` (Create) : lit l'API GitHub sans identifiant, en HTTPS avec `urllib` (sur le modèle de `.github/scripts/protection.py`), en quatre appels (les deux premiers pour les exécutions, les deux suivants pour les pull requests), puis lit le jalon et écrit `github.json` :
  - pour `nuit.yml` puis `ci.yml` : les 50 dernières exécutions terminées sur la branche `main` (`/actions/workflows/<fichier>/runs?branch=main&status=completed&per_page=50`) ; le résultat net est la première dont la conclusion est `success`, `failure`, `timed_out` ou `startup_failure`, et son heure est celle de `updated_at` ; aucune trouvée donne l'état illisible, cause « aucun résultat net dans les 50 dernières exécutions » ;
  - les pull requests ouvertes (`/pulls?state=open&per_page=50`) : numéro, titre, date de création ;
  - les fusions des sept derniers jours (`/pulls?state=closed&sort=updated&direction=desc&per_page=50`, filtrées sur `merged_at`) ;
  - le jalon en cours, lu localement dans la ligne « Jalon en cours : … » de la feuille de route du clone ;
  - écrit `github.json` (Technical Plan, point 13), avec la cause dans `error` si un appel échoue (« réseau injoignable », « API GitHub en erreur »).

  L'agent de code vérifie, par un appel réel noté dans la description de la pull request, que les quatre appels répondent sans identifiant.
- `notebooks/avancement.py`, `notebooks/parties.py` (Create) : les deux autres notebooks de section ; tous trois appellent les mêmes fonctions que la page ; le notebook d'avancement affiche les textes venus de GitHub en texte brut.
- `tests/tools/test_homepage.py`, `tests/tools/test_github_status.py` (Create) :
  - statuts cas par cas : un test par conclusion d'exécution (`success`, `failure`, `timed_out`, `startup_failure`, et `cancelled`, `skipped`, `action_required`, `neutral`, `stale`, ignorées pour le résultat net) ; une exécution annulée après un échec (le rouge reste) ; des annulations pendant plus de 48 h (orange) ; aucune exécution qui donne un résultat net ; un état illisible pour chaque cause ; une construction en échec ;
  - heure de construction et seuil de 48 h présents dans la page ;
  - un titre de pull request qui contient des balises, et une cause d'échec qui en contient, sont échappés, dans la page et dans le notebook exporté ;
  - réponses GitHub enregistrées, aucun appel réseau.
- `tests/observabilite/test_recalcul.py` (Create) : les deux tests de l'objectif 3 : sur une partie générée de 10 000 ticks (marque `lent` ; dossier `events/` seul, comparé au dossier complet par `page_values`) et sur des événements construits à la main.
- `tests/observabilite/test_notebooks.py` (Create, marque `lent`, à cause de l'export) : exporte les trois notebooks sur un dossier de test et vérifie, clé par clé (`data-cle`), que chaque valeur de `page_values` figure avec la même valeur dans le notebook lié ; vérifie que les notebooks n'importent du projet que des modules de `tools`.
- `tests/observabilite/test_bornes_m1.py` (Create) : les fourchettes de `metric_ranges` pour la croissance de la masse et l'émission, sur la graine 1, sont égales à celles de `tests/economie/bornes.py`.
- `tests/scenarios/en_attente.txt` (Modify) : retire S4, S5, S6 et S8.

#### 11. Action : la construction quotidienne (pull request de fonctionnalité)

- `src/fourx/tools/construction.py` (Create) : `python -m fourx.tools.construction --fourx <dossier> --parties <racine>` enchaîne les étapes du Technical Plan, point 9 (`panel jouer` en sous-processus avec `PYTHONHASHSEED=0`, conservation, `github_status`, `homepage`), écrit le résultat de chacune dans `construction.json`, écrit toujours la page, et sort avec le code 0 dès que la page est écrite.
- `src/fourx/tools/retention.py` (Create) et `tests/tools/test_retention.py` (Create) : `python -m fourx.tools.retention <racine> --garder 7` (7 dernières parties générées, aucune partie jouée, refus de tout chemin hors de la racine), testée sur des dossiers de test.
- `tests/tools/test_construction.py` (Create) : une étape en échec n'empêche ni les suivantes ni la page ; code de sortie ; contenu de `construction.json`.
- `Makefile` (Modify) : cibles `accueil` et `installer-accueil`, ajoutées à `.PHONY` et à l'aide :
  - `accueil`, lancée dans le clone dédié : `uv sync --locked`, puis `uv run python -m fourx.tools.construction --fourx "$$FOURX_DIR" --parties "$$FOURX_PARTIES"` ;
  - `installer-accueil`, lancée par le propriétaire depuis la version stable (`.worktrees/stable`), dans cet ordre :
    1. crée `observabilite/` (dans `RACINE`, le dépôt de travail), `~/.cache/uv` et `~/.local/share/uv/python` s'ils manquent ;
    2. relève les chemins du dépôt de travail (`RACINE` du `Makefile`), de `uv` et de l'interpréteur Python 3.15.2 du projet (`uv python find`) ; refuse un chemin qui contient une espace ou un `%`, que les unités n'entourent pas de guillemets ;
    3. remplace, dans une copie des deux unités, les marqueurs `@FOURX_DIR@` (le dossier `observabilite/` du dépôt de travail), `@FOURX_PARTIES@` (le `.worktrees/stable/runs/` du dépôt de travail), `@UV_DIR@` (le dossier de `uv`) et `@PYTHON@` (l'interpréteur) ;
    4. place cette copie dans `~/.config/systemd/user/` et lance `systemd-analyze --user verify` sur elle ;
    5. tente, par `systemd-run --user --wait` avec les mêmes limites d'écriture que le service, d'écrire un fichier témoin dans `~/`, puis un autre à la racine du dépôt de travail ; échoue si l'une des deux écritures n'est pas refusée ;
    6. recharge systemd (`systemctl --user daemon-reload`).
- `outils/systemd/fourx-accueil.service` (Create) :
  - `Type=oneshot` (un seul passage), `WorkingDirectory=@FOURX_DIR@` ;
  - `Environment=FOURX_DIR=@FOURX_DIR@`, `Environment=FOURX_PARTIES=@FOURX_PARTIES@`, `Environment=PATH=@UV_DIR@:/usr/bin:/bin`, `Environment=UV_PYTHON=@PYTHON@`, `Environment=UV_PYTHON_DOWNLOADS=never`, `Environment=GIT_TERMINAL_PROMPT=0`, `Environment=GIT_CEILING_DIRECTORIES=@FOURX_DIR@` ;
  - `ExecStartPre=/bin/sh -c 'test -d @FOURX_DIR@/depot/.git || git clone --quiet https://github.com/EZPK/4X.git @FOURX_DIR@/depot'` ;
  - `ExecStart=/bin/sh @FOURX_DIR@/depot/outils/accueil.sh` ;
  - `Restart=on-failure`, `RestartSec=60` ; dans `[Unit]`, `StartLimitIntervalSec=15min` et `StartLimitBurst=10` ;
  - écriture limitée : `ProtectHome=read-only` et `ReadWritePaths=@FOURX_DIR@ %h/.cache/uv %h/.local/share/uv/python`.
- `outils/accueil.sh` (Create) : dans le clone, la vérification que `git rev-parse --show-toplevel` rend le dossier du clone, puis la mise à jour (récupération anonyme de `main` en HTTPS, sans identifiant enregistré, puis `checkout --force --detach FETCH_HEAD` et `clean -fdx -e .venv`), puis `make accueil` ; sort en erreur si l'une des trois échoue.
- `outils/systemd/fourx-accueil.timer` (Create) : chaque jour à 03 h 00, avec `Persistent=true` (rattrapage).
- `tests/observabilite/test_unites_accueil.py` (Create) : le contenu des unités et de `outils/accueil.sh` (étapes, relance, écriture limitée, aucun chemin en écriture dans le dépôt de travail hors d'`observabilite/`, `GIT_CEILING_DIRECTORIES`, vérification de la racine du clone, marqueurs, minuteur). Une fois ce dossier protégé (point 12 bis), toute modification des unités passera par une pull request protégée, puisqu'elle demande de modifier ce test.
- `README.md` (Modify) : `make installer-accueil` (à relancer quand une pull request change les unités), activation du minuteur (`systemctl --user enable --now fourx-accueil.timer`), premier lancement et vérification, ouverture de la page, régénération à la main d'une partie jouée.

### Palier 5 : le contrôle obligatoire, les signaux et les protections

#### 12. Action : les scripts du panneau et le signal du contrôle de garde (pull request protégée)

- `.github/scripts/versions.py` (Create) : `lire_version(texte, nom)`, `VERSIONS` et l'option `--chemins` (Technical Plan, points 7 et 13).
- `.github/scripts/panneau.py` (Create) : la comparaison du Technical Plan, point 7, avec ses codes de sortie et ses deux messages exacts.
- `.github/scripts/panneau_local.py` (Create) : `panneau_local.py --base <commit>`, lancé à la racine du code de la branche :
  1. extrait la *base* (le commit côté `main`) dans un worktree temporaire et y lance `uv sync --locked` (même procédé que `mutation.py`) ;
  2. lance `panel jouer` de chaque côté, avec `PYTHONHASHSEED=0`, en gardant leur sortie pour lui ;
  3. lance `panneau.py` de la base sur les deux dossiers de partie, n'affiche que sa sortie et rend son code (2 si une installation ou une partie échoue) ;
  4. retire le worktree.

  Ses commandes sont injectables (`main(argv, commandes)`), sur le modèle de `canaris.main`, pour les tests.
- `.github/scripts/garde.py` (Modify) :
  - lit les quatre constantes par `versions.lire_version`, qui remplace `MOTIF_REVISION` et `lire_revision` (l'expression et la fonction qui lisaient jusqu'ici `RULES_REVISION`) ; `analyser` reçoit `versions_base` et `versions_tete`, des dictionnaires chemin → texte, à la place de `version_base` et `version_tete` ;
  - deux options, `--versions-base <dossier>` et `--versions-tete <dossier>`, remplacent `--version-base` et `--version-tete` ;
  - si une constante a changé : étiquette « version changée », et, après le bloc des chemins protégés, un bloc délimité par `<!-- garde-versions:debut -->` et `<!-- garde-versions:fin -->`, retiré et réécrit à chaque passage par `retirer_bloc` et `construire_bloc`, paramétrés par leurs délimiteurs : la liste des versions changées (des entiers seulement) et le texte « L'écart est dans le résumé de la tâche panneau. » ;
  - si `src/fourx/tools/ranges.py` a changé : étiquette « fourchettes changées ».
- `.github/workflows/garde.yml` (Modify) : l'étape « Lire la révision des règles » devient « Lire les versions » : obtient la liste des quatre chemins par `python .github/scripts/versions.py --chemins` (un seul endroit les tient) ; copie les fichiers de la base extraite dans `$RUNNER_TEMP/versions-base/<chemin>`, un fichier vide s'il manque ; récupère ceux de la tête par `gh api …contents/<chemin>?ref=$HEAD_SHA` dans `$RUNNER_TEMP/versions-tete/<chemin>`, un fichier vide si GitHub répond que le fichier n'existe pas (code 404), comme aujourd'hui ; passe les deux dossiers à `garde.py`. Le workflow ne récupère toujours que la base (`github.base_ref`), comme l'exige `tests/outillage/test_workflows.py`.
- `tests/outillage/test_versions.py`, `tests/outillage/test_panneau.py`, `tests/outillage/test_panneau_local.py` (Create) et `tests/outillage/test_garde.py` (Modify), avec la fixture `charger_script` :
  - le lecteur sur les deux formes, une constante absente, en double, un fichier vide ;
  - la règle de sortie de `panneau.py`, cas par cas : un écart sur une seule fenêtre, une clé présente d'un seul côté, une violation d'invariant de la branche, un `invariants.jsonl` ou un `grandeurs.json` manquant, une version changée, une constante introuvable ;
  - `panneau_local.py` sur un petit dépôt git de test, avec des commandes injectées (aucune vraie partie) ;
  - les deux signaux du contrôle de garde et leur bloc dans la description ; `test_regle_plus_un_refusee`, `test_lecture_de_la_revision_sans_executer` et `test_principal_avec_les_fichiers_de_la_tete` repris avec les nouvelles options et `lire_version`.

#### 12 bis. Action : la tâche `panneau`, le canari et les protections (pull request protégée, puis pull requests de scénarios et de fonctionnalité)

- `.github/workflows/ci.yml` (Modify) : tâche `panneau`, écrite sur le modèle de la tâche `mutation` : sans clé `name:` (le contrôle garde le nom `panneau`), `if: github.event_name == 'pull_request'`, `timeout-minutes: 10`, `env: PYTHONHASHSEED: 0` ; `actions/checkout` épinglé par SHA, du commit de fusion, avec `fetch-depth: 0` et `persist-credentials: false` ; `astral-sh/setup-uv` épinglé par SHA ; `uv python install` ; `uv sync --locked` ; puis `set -o pipefail` et `uv run --no-project python .github/scripts/panneau_local.py --base HEAD^1 | tee -a "$GITHUB_STEP_SUMMARY"`. `panneau.py` existe sur `main` depuis le point 12.
- L'agent de code ajoute d'abord la seule tâche, et mesure sa durée en CI (de la récupération du code à la fin de `panneau_local.py`). Si elle dépasse 5 minutes, la pull request s'arrête là : la tâche reste facultative, et le choix des parties générées est revu (Technical Plan, point 7). Sinon, la même pull request ajoute :
- `.github/protection-main.json` (Modify) : `panneau` en dernier, après `mutation`, dans les contrôles obligatoires (13).
- `tests/outillage/test_workflows.py` (Modify) : `panneau` dans `OBLIGATOIRES` ; un test de la tâche (`if`, `timeout-minutes`, `PYTHONHASHSEED`).
- `.claude/hooks/garde_commandes.py` (Modify, par le propriétaire, dans la même pull request) : ajoute `panneau` en dernier à `REFERENCE_PROTECTION`, et « version changée » et « fourchettes changées » à `ETIQUETTES_DU_GARDE`, avec leurs tests dans `tests/outillage/test_garde_commandes.py`. L'agent de code n'édite pas `.claude/` : le propriétaire lève la règle `deny`, fait la modification, remet la règle (CLAUDE.md).
- `.github/scripts/canaris.py` (Modify) : `COMMANDES["panneau"] = "uv sync --locked && uv run --no-project python .github/scripts/panneau_local.py --base {base}"`.
- `.github/canaris/metrique-sans-version.json` (Create) : contrôle `panneau` ; attendu « grandeurs différentes sans changement de version » ; une modification de `src/fourx/policies/scripted_miner.py`, fonction `_gisement_vise`, ancre de type expression sur l'appel `min` qui contient `dist[d.system_id]`, remplacé par `max(candidats, key=lambda d: (dist[d.system_id], d.id))` : les PNJ visent le gisement le plus lointain, sans changer `POLICY_VERSION`.
- `tests/outillage/test_canaris.py` (Modify) : la liste des contrôles des canaris du dépôt comprend `panneau`.
- `.github/chemins-proteges.txt` (Modify) : ajoute `tests/observabilite/**` ; tous ses tests sont fusionnés à ce stade.
- `tests/rejeu/partie_reference.py` (Modify) : `jouer` rend `play(runs_dir, tunables, seed=GRAINE, ticks=ticks)` ; les imports de `creer_pnj`, `Game`, `NpcHost` et `decide` sont remplacés par `from fourx.tools.generated_game import play` : il n'existe qu'une définition de la partie générée.
- L'agent de code note la durée mesurée dans la description de la pull request.
- `tests/scenarios/steps/steps_noyau.py` (Modify, pull request de scénarios séparée, sans scénario nouveau) : la partie de test garde un `InvariantChecker`, créé sur l'état initial ; `verifier_invariants` l'appelle et lève une `AssertionError` qui porte le texte de chaque violation (le canari `vente-sans-taxe-ecrite` attend toujours le sien) ; l'assertion locale « money_supply contraire à sa définition » est gardée.
- Protection de `main` : le propriétaire l'applique avec les 13 contrôles, juste après la fusion et avant le passage de nuit (03 h UTC), sans quoi la tâche de nuit `protection` échoue ; l'agent de code ne modifie jamais la protection.

### Palier 5 bis (amendement 1) : la page de la maquette

État à la rédaction de l'amendement : les points 1 à 12 bis sont livrés (pull requests n° 59 à 74). L'amendement insère les points 12 ter à 12 septies entre le point 12 bis (protection de `main` à 13 contrôles appliquée le 2026-12-01) et le point 13, qui reste le dernier. Les essais E6 et E7 du point 13 sont déjà faits (pull requests n° 75 et 76, fermées sans fusion le 2026-12-01) ; le reste du point 13 attend le point 12 septies.

**Ordre des pull requests.** Le propriétaire approuve l'amendement dans la pull request 12 ter, avant de la fusionner : sur sa demande, l'agent de code y passe la ligne de statut de l'en-tête à « amendement 1 approuvé le <date> » et ajoute « approuvé le <date> » dans la colonne Date du tableau des amendements. Les pull requests 12 quater (protégée) et 12 quinquies (de scénarios) ne s'ouvrent qu'après la fusion de 12 ter approuvée ; elles sont de types différents et peuvent être ouvertes ensemble. La pull request 12 sexies (de fonctionnalité) ne s'ouvre qu'après la fusion de 12 quater et de 12 quinquies. Si le propriétaire refuse l'amendement, l'agent de code s'arrête avant 12 quater. Déroulé effectif : la pull request 12 ter (n° 77) a été fusionnée le 2026-12-02 sans le passage à « approuvé » ; le propriétaire a approuvé l'amendement le même jour, et l'approbation a été inscrite par une pull request protégée à part ; 12 quater et 12 quinquies s'ouvrent après la fusion de cette pull request d'approbation.

#### 12 ter. Action : l'amendement et sa revue (pull request protégée)

*   **Type / Scope :** documents.
*   **Proposed Changes :**
    - `docs/designs/niveau-2-m2-observabilite.md` (Modify) : le texte de l'amendement, rédigé dans un brouillon puis reporté passage par passage avec les marques d'amendement ; en tête, un paragraphe « Amendements » qui reprend la convention du [niveau 2 de M1](./niveau-2-m1-noyau.md) (préséance, légende des marques, pas de renumérotation) et le tableau des amendements (numéro, date, objet, passages touchés, dossier de revue). La ligne de statut garde Approved pour le texte d'origine et porte « amendement 1 proposé » jusqu'à l'approbation par le propriétaire ; la date est mise à jour.
    - `docs/glossaire.md` (Modify) : les identifiants ajoutés au tableau du Technical Plan, point 13 ; les termes carte, tuile, pastille, bulle, badge, frise des jalons, repère de nuit, bande de fourchette, mention de fourchette, forme lisible, heure locale, jour local et liste tronquée ; la définition de « données GitHub », corrigée pour la fenêtre des fusions (sept jours complets et jour de lecture à part).
    - `docs/designs/maquettes/accueil-m2.html` (Create) : la maquette validée par le propriétaire le 2026-12-01, référence visuelle de l'amendement. Elle ne contient aucune donnée du monde en ligne ; sa seule graine est la graine 1, graine publique de la partie générée (vérifié le 2026-12-01).
    - `docs/revues/2026-12-01-niveau-2-m2-observabilite-amendement-1/` (Create) : le brouillon de l'amendement (`design_draft.md`) et les rapports de la revue EGM (étapes 5 à 9).
    - `docs/feuille-de-route.md` (non modifié) : M2 reste « approuvé ». Si le propriétaire veut le passer à « en revue » pendant la revue, ce changement entre dans cette pull request.
*   **Rationale :** selon le circuit des documents de niveau 2 (`CLAUDE.md`), tout changement d'un document approuvé passe par une revue EGM et une pull request protégée, puis par l'approbation du propriétaire.

#### 12 quater. Action : la dépendance Plotly (pull request protégée)

*   **Type / Scope :** configuration des outils.
*   **Proposed Changes :**
    - `pyproject.toml` (Modify) : `plotly==7.1.0` dans le groupe `notebooks`, à côté de `marimo==0.25.2`.
    - `uv.lock` (Modify) : régénéré par `uv lock` ; seul `plotly` 7.1.0 s'ajoute (`narwhals` 2.28.0 et `packaging` 26.3 y sont déjà). `tzdata` n'est pas ajouté : `ZoneInfo` lit la base des fuseaux du système, présente sur `ubuntu-24.04` et sur le portable.
    - `mypy.ini` (Modify) : une section `[mypy-plotly.*]` avec `ignore_missing_imports = True`, parce que Plotly 7.1.0 ne livre pas `py.typed` (vérifié le 2026-12-02).
    - Vérification, dans la CI de cette pull request : `uv sync --locked` installe Plotly 7.1.0, et `mypy` passe avec un module d'essai, `tests/outillage/essai_plotly.py` (chemin protégé que lit `mypy`, sans test), qui importe `plotly.graph_objects` (avec `# noqa: F401`, sans quoi `lint` échoue) et est retiré avant la fusion. Comme `ignore_missing_imports` laisse passer `mypy` même sans Plotly, l'installation est prouvée à part : `uv run python -c "import plotly; assert plotly.__version__ == '7.1.0'"`, lancée en local et citée avec sa sortie. L'agent de code cite ces contrôles dans la description de la pull request, avec la durée de la tâche `panneau`, qui installe désormais Plotly (entre 40 et 46 s avant l'amendement).
*   **Rationale :** `pyproject.toml`, `uv.lock` et `mypy.ini` sont des chemins protégés ; une pull request de fonctionnalité ne peut pas les toucher.

#### 12 quinquies. Action : les étapes lisent `data-valeur` (pull request de scénarios)

*   **Type / Scope :** une étape de S4 et les définitions d'étapes, sans scénario nouveau.
*   **Proposed Changes :**
    - `tests/scenarios/observabilite.feature` (Modify) : la dernière étape de S4 devient « Et l'index.html de chaque page affiche chacune de ces métriques dans l'attribut data-valeur d'un élément data-cle » ; le titre de S4 ne change pas. Cette modification est nécessaire : la tâche obligatoire `en-attente` refuse un ajout à la liste des scénarios en attente dans une pull request qui ne modifie aucun `.feature` (`.github/scripts/en_attente.py`).
    - `tests/scenarios/steps/steps_observabilite.py` (Modify) :
      - le lecteur de `index.html` prend la valeur d'un élément `data-cle` dans son attribut `data-valeur` : `Page.valeurs` devient `dict[str, str ou None]`, avec `None` quand l'attribut manque, sans lever d'erreur ; le texte des éléments `data-cle` n'est plus collecté ; la vérification des clés et des domaines en double reste ;
      - seule la dernière étape de S4 (`cles_dans_la_page`, dont le texte du décorateur suit le `.feature`) échoue sur une clé de `page_values` sans `data-valeur`, avec un message qui nomme cette clé ; S5, S6 et S8 ne dépendent pas de cet attribut et restent verts ;
      - la docstring dit désormais que la valeur d'un élément `data-cle` est dans son attribut `data-valeur` ; la lecture des statuts (`data-domaine`, `data-statut`, `data-cause`) ne change pas.
    - `tests/scenarios/en_attente.txt` (Modify) : ajoute `observabilite.feature::Chaque métrique de jeu ou d'économie de la page se recalcule à partir des seuls segments de la partie générée` (S4). La CI exige qu'un scénario en attente échoue, et S4 échoue tant que la page n'écrit pas `data-valeur`.
*   **Rationale :** décision du propriétaire du 2026-12-01 : l'attribut `data-valeur` plutôt que l'élément masqué (alternative AM, écartée). Les étapes sont protégées, donc la modification passe par une pull request de scénarios, que le propriétaire lit avant de fusionner.

#### 12 sexies. Action : la nouvelle page (pull request de fonctionnalité)

*   **Type / Scope :** modules `tools`, tests.
*   **Proposed Changes :**
    - `src/fourx/tools/status.py` (Modify) :
      - `local_time(moment) -> datetime` (fuseau `ZoneInfo("Europe/Paris")`) et `local_day(moment) -> date`, à côté d'`instant` ;
      - `OutOfRange` et `windows_out_of_range(metrics, ranges)` (Technical Plan, point 13), que `hors_fourchette` appelle sans changer le texte de sa cause ;
      - `GithubState` gagne `nights` (tuple de `NightState` : `date`, `result`), `milestones` (tuple de `MilestoneState` : `id`, `status`) et `merged_truncated` (booléen), à la fin de la structure, avec des valeurs par défaut vides ou fausses, pour qu'un `github.json` écrit avant l'amendement, dont ceux des tests protégés, se lise encore. Aucune règle de statut ne change.
    - `src/fourx/tools/github_status.py` (Modify) : `etat(depot, feuille_de_route, now, lecteur)` (existant) garde sa signature, et aucun appel réseau ne s'ajoute :
      - `nights` : à partir des 50 exécutions de `nuit.yml` déjà lues, selon la règle du Technical Plan, point 13 (le jour local de `read_at` et les six jours précédents, datés par `created_at` ; quatre résultats possibles : `failure`, `success`, `pending`, `none`) ; une exécution lue sans `created_at`, quelle que soit sa date, donne `API_EN_ERREUR`, comme les autres réponses mal formées (`resultat_net`) ;
      - `milestones` et `milestone` : une nouvelle fonction, `lire_feuille_de_route(fichier) -> (milestone, milestones)`, lit le fichier une fois et ne lève pas d'exception ; la dernière cellule d'une ligne de jalon est prise telle quelle, sans contrôle de sa valeur ; si la feuille de route est illisible (Technical Plan, point 13), elle rend `None` et `()`, et `error` n'est pas rempli. Une feuille de route absente ne met donc plus l'avancement au rouge (Technical Plan, point 8 bis, « États dégradés »). `etat` lit la feuille de route par cette fonction, même quand un appel à GitHub échoue, comme il lit aujourd'hui le jalon. `jalon()` garde son comportement, et `test_jalon` ne change pas ;
      - fusions : filtrées sur les sept jours complets qui précèdent le jour local de `read_at` et sur ce jour ; `merged_truncated` suit la règle du Technical Plan, point 13, et `updated_at` n'est lu que si la réponse compte `PAR_PAGE` éléments, sur chacun d'eux (le plus ancien est cherché) ; une pull request sans `updated_at`, quand il est lu, donne `API_EN_ERREUR`.
    - `src/fourx/tools/figures.py` (Create) :
      - docstring : une pull request qui touche ce fichier ou `homepage.py` (y compris la feuille de style de la page, une constante de `homepage.py`) joint une page construite, que le propriétaire ouvre sur le portable avant de fusionner (la pull request dit le chemin et la commande) ;
      - fonctions : `economy_figures(metrics, ranges)`, dont le dictionnaire rendu n'a de clé que pour les cartes qui ont une figure (ni `destruction_tax_gap`, ni une carte dont aucune fenêtre n'est mesurable), et `progress_figure(github)` (Technical Plan, point 13) ;
      - configuration : `displayModeBar=False`, `scrollZoom=False`, `doubleClick=False`, `responsive=True` ;
      - mise en page : `template="none"`, `dragmode=False`, axes à `fixedrange=True`, fond transparent, texte, grille et axes en `#7f7f7f`, légende qui montre toujours la bande (une trace remplie) et les séries à partir de deux, `legend.itemclick=False` et `legend.itemdoubleclick=False`, hauteur de 200 px ;
      - marques et bulles : trous aux fenêtres non mesurables ; bande de fourchette ; croix sur les fenêtres hors fourchette, tirées de `windows_out_of_range` ; bulles par `hovertemplate` qui ne lit que `customdata` et les valeurs ; titres de pull request échappés par `html.escape(…, quote=False)` ; jour local par `local_day` ;
      - les couleurs, les libellés et la configuration sont des constantes du module.
    - `src/fourx/tools/homepage.py` (Modify) :
      - la docstring est réécrite : elle décrit la convention de la nouvelle page (`data-valeur` porte l'entier brut ou « non mesurable », le texte de l'élément est `readable_text` ; les tuiles ne portent ni `data-domaine`, ni `data-cause`, ni `data-cle`) et porte le même rappel que celle de `figures.py` ;
      - `readable_text(cle, valeur)`, `readable_size(octets)`, `valeur_affichee_html(cle, valeur)` et `date_locale_du_dossier(dossier)` (Technical Plan, point 13) ; `LIBELLES_DE_STATUT` ; une table fixe des noms de jours et de mois en français ; de nouvelles constantes pour les libellés des cartes et des colonnes ;
      - restent inchangés : `page_values` et tout ce qu'il appelle ; ce qu'importent les notebooks et `tests/observabilite/test_notebooks.py` (`valeur_html`, `values_html`, `pulls_html`, `progress_values`, `economy_values`, `played_values`, `ETATS`, `date_du_dossier`, `played_runs`, `NOTEBOOKS`) et ce que ces fonctions utilisent (dont `LIBELLES`, `NON_MESURABLE` et `e`) ; `RACINE_DU_PROJET` ; les signatures `construire(sortie, generated_root, played_root, github_file, build_file, now)`, qu'appellent `construction.py` et `test_notebooks.py`, et `index_html(generated_root, played_root, github, build, now)` ; `construction.py` ne change pas ;
      - l'écriture de `index.html` suit le Technical Plan, point 8 bis : en-tête avec une seule balise `<script src="plotly.min.js">`, bandeau, tuiles, en-têtes de section, nom de la partie générée, cartes, mentions tirées de `windows_out_of_range`, tableaux par fenêtre avec leurs clés, avancement, parties jouées, états dégradés ; chaque figure insérée par `plotly.io.to_html(figure, full_html=False, include_plotlyjs=False, div_id="figure-<section>-<clé>", config=…)`, dont le résultat passe par `str(…)` (Plotly n'est pas typé, et `mypy` en mode strict refuse de rendre un `Any`) ; la frise des jalons suit la règle des états dégradés du point 8 bis : affichée dès que `milestones` est rempli ; vide, « feuille de route illisible » si `error` est nul, « données GitHub illisibles » sinon ;
      - la feuille de style de la page recolore le texte, la grille et les axes des figures selon le thème, par des règles marquées `!important` ; le script de la page conserve le calcul de l'âge et l'affichage du bandeau, et ajoute le bouton du thème, sans `innerHTML` ; CSS et textes en constantes du module ;
      - `construire` écrit `plotly.min.js` dans `--sortie`, à partir de `str(plotly.offline.get_plotlyjs())` ; si une adresse apparaissait un jour dans la sortie de `to_html`, l'option de `to_html` ou de `config` qui la produit serait fixée à une valeur vide (aucune en 7.1.0, vérifié le 2026-12-02).
    - `tests/tools/test_status.py` (Modify) : `windows_out_of_range` sur des métriques de test (une clé par nom de `valeurs()`, tuple vide si aucune fenêtre, sans `freshness`) ; la cause de `hors_fourchette` reste identique, et `test_premiere_fenetre_et_premiere_metrique_hors_fourchette` reste tel quel (il garde l'ordre fenêtre puis métrique) ; `local_time` et `local_day` : le 2026-12-01 à 23 h 30 UTC donne le 2 décembre à Paris ; autour du changement d'heure du 25 octobre 2026, le 24 octobre à 22 h 30 UTC donne le 25 (00 h 30, heure d'été) et le 25 octobre à 22 h 30 UTC donne le 25 (23 h 30, heure d'hiver).
    - `tests/tools/test_figures.py` (Create) :
      - pour chaque carte qui a une figure, les données de la figure (`to_dict()`) sont les valeurs de `compute` fenêtre par fenêtre, et la bande est la fourchette ; une partie de test hors fourchette donne une croix sur la bonne fenêtre ;
      - `economy_figures` n'a pas de clé `destruction_tax_gap`, ni de clé `price_index` quand aucune fenêtre n'est mesurable ;
      - la configuration et la mise en page attendues (pas de barre d'outils, pas de zoom, `template`, couleurs, hauteur, légende de la bande) ;
      - un titre de pull request qui contient une balise, une apostrophe et `%{` arrive échappé dans `customdata` et n'apparaît pas dans `hovertemplate`.
    - `tests/tools/test_homepage.py` (Modify) :
      - restent tels quels : `test_values_html_et_pulls_html`, `test_date_du_dossier`, `test_page_values_cles_et_valeurs`, `test_fraicheur` et les tests de `progress_status` (`test_avancement_…`) ;
      - réécrits pour la nouvelle page, avec ces textes attendus :
        - `test_page_heure_de_construction_bandeau_et_seuil` : l'heure de construction sous la forme du point 8 bis (« Dates »), le bandeau et le seuil de 48 h ;
        - `test_page_construction_en_echec` : la section « économie et jeu » au libellé « En échec », avec la cause de l'étape en échec ;
        - `test_page_echappe_les_titres_de_pull_request` : la ligne d'une pull request ouverte garde sa forme, « #70 <titre> (ouverte depuis 3 j) », et le titre échappé figure dans la liste des fusions sous la figure ; « Jalon en cours : M2 » n'est attendu que dans la forme « `milestones` vide et `milestone` rempli » (la fixture `github()` du test n'a pas de `milestones`) ;
        - `test_page_place_occupee_et_budget` : la place occupée par `readable_size`, et « budget dépassé » ;
        - `test_page_parties_jouees_et_regeneration` : le tableau des parties jouées, le badge, le libellé complet et la commande de régénération ;
        - `test_page_sans_partie_jouee` : « Aucune partie jouée. » ; `test_page_sans_partie_generee` : « En échec », « aucune partie générée » à la place du nom de la partie, et le bloc « aucune métrique : partie générée incomplète » ;
        - `test_commande_echappe_aussi_dans_le_notebook_exporte` : inchangé dans son principe, il garde sa marque `lent` ;
        - la liste des fichiers de sortie contient désormais `plotly.min.js` ;
      - les tests de la page qui passent par `construire` remplacent `homepage.exporter` par une fonction factice (`monkeypatch`) et ne portent pas la marque `lent`, pour que le contrôle de mutation les voie ;
      - libellé et pastille de chacun des trois statuts dans chaque section qui en a un ; les tuiles ne portent ni `data-domaine`, ni `data-cause`, ni `data-cle` (objectif 11) ;
      - chaque élément `data-cle` de `index.html` porte un `data-valeur` ; pour les clés de `page_values`, il vaut la valeur de `page_values` ; pour les clés par fenêtre, la valeur de `compute` ; son texte vaut `readable_text(cle, data-valeur)` (objectifs 12 et 14) ;
      - `readable_text` sur des valeurs choisies, chaînes comparées caractère par caractère selon le point 8 bis : 0, 999, 1 000, 3 824 217, −5 (écart négatif), `None` (« non mesurable »), 7 ‰, une fraîcheur de 100 964 s (« 28 h 02 ») et une de 360 000 s (« 100 h 00 »), une clé inconnue (`ValueError`) ; `readable_size` sur 103 130 226 octets (« 103,1 Mo »), sur 103 150 000 octets (arrondi vers le haut, « 103,2 Mo ») et sur 1 234 500 000 octets (« 1 234,5 Mo ») ;
      - mention de fourchette : section verte, aucune mention hors fourchette ; section orange, au moins une, avec la fenêtre écrite comme dans la cause, au singulier pour une seule fenêtre ; cas mixte de l'indice de prix (trous, mention sur les fenêtres mesurables) ; carte entièrement non mesurable (pas de figure, chiffre en tête et cellules « non mesurable », raison) ; carte de l'écart sans figure (objectif 12) ;
      - avancement : règles de la frise des jalons (un jalon « livré » s'affiche fait même s'il est désigné en cours ; sans ligne « Jalon en cours », aucun jalon mis en avant) ; huitième barre « aujourd'hui, en cours » ; liste des fusions écrite sous la figure (`<details>`) (objectif 13) ;
      - liens vers les notebooks : `href` du nom de chaque carte, de la fraîcheur et de l'en-tête de chaque colonne de valeur (objectif 4 précisé) ;
      - états dégradés : partie générée incomplète, état GitHub illisible (frise des jalons affichée si `milestones` est rempli), `nights` vide sans erreur, feuille de route illisible (avec et sans `error`), `milestones` vide et `milestone` rempli (ligne « Jalon en cours : … »), liste des fusions tronquée ;
      - échappement (objectif 15) : un titre de pull request `</script><img src=x onerror=alert(1)>` avec une apostrophe et `%{`, et une cause d'échec qui contient une balise, ne produisent aucune balise `img` ni aucun `</script>` en dehors des scripts attendus, et l'apostrophe s'affiche telle quelle ; le script écrit par le projet (la constante du module, hors `plotly.min.js`) ne contient pas `innerHTML` ;
      - deux constructions sur les mêmes entrées donnent un `index.html` identique ;
      - `plotly.min.js` est écrit dans le dossier de sortie, `index.html` le référence une seule fois et ne contient aucune adresse `http://` ni `https://`, ni sous forme simple, ni sous la forme échappée du JSON de Plotly (`https:\u002f\u002f`) ;
      - le bandeau commence par « Données de plus de 48 h » ; les dates s'écrivent en français sous la locale `C` ;
      - fuseau : les tests mettent le processus dans un autre fuseau que Paris (`monkeypatch.setenv("TZ", "America/New_York")` puis `time.tzset()`) et vérifient les jours et heures de Paris ; une fixture partagée avec `test_github_status.py` rappelle `time.tzset()` au démontage, pour que le fuseau ne déborde pas sur les tests suivants.
    - `tests/tools/test_github_status.py` (Modify) :
      - fixtures : `executions()` reçoit `created_at`, et les pull requests fermées de `reponses()` reçoivent `updated_at` ; l'égalité de `test_etat_lu_en_quatre_appels` inclut `nights`, `milestones` (pour la fixture `feuille()`, qui écrit `| M2 | … |` : `(MilestoneState(id="M2", status="…"),)`) et `merged_truncated=False` ; `tests/tools/test_construction.py`, qui réutilise ces fixtures, reste vert sans modification ;
      - `nights`, sous un autre fuseau que Paris : une nuit réussie, une en échec, une `timed_out`, une annulée, une sans passage ; deux exécutions le même jour ; une nuit échouée puis réussie ; une exécution relancée un autre jour, qui garde sa nuit d'origine ; le jour de lecture avant et après son exécution ; une exécution sans `created_at` (`API_EN_ERREUR`) ; `nights` vide si `error` est rempli ;
      - `milestones` : sur une feuille de route de test, et vides sans `error` sur une feuille de route illisible ; `jalon()` inchangée ;
      - fusions : sur les sept jours complets qui précèdent le jour de lecture et sur ce jour ; une fusion à 23 h 30 UTC, comptée le lendemain (heure de Paris), au même jour par `github_status` et par `figures` ; un jour sans fusion ; `merged_truncated` : `false` pour 50 pull requests fermées dont la plus ancienne par `updated_at` précède la fenêtre, `true` pour 50 toutes dans la fenêtre ;
      - un `github.json` sans les nouveaux champs se lit encore.
    - `tests/scenarios/en_attente.txt` (Modify) : retire S4.
    - Avant de demander la fusion, l'agent de code construit, avec le code de la branche, les pages que le propriétaire examine pour son premier verdict, et donne dans la description de la pull request leurs chemins et les commandes. Les commandes se lancent à la racine du dossier de la branche ; `<racine>` désigne le dépôt de travail, qui contient `observabilite/` et `.worktrees/stable/runs/` :
      - A, données réelles : après la régénération d'au moins une partie jouée, lancée par le propriétaire ou à sa demande, `uv run python -m fourx.tools.github_status --depot EZPK/4X --feuille-de-route docs/feuille-de-route.md --sortie <dossier>/github.json`, puis `uv run python -m fourx.tools.homepage --sortie <dossier>/page --parties-generees <racine>/observabilite/parties-generees --parties <racine>/.worktrees/stable/runs --github <dossier>/github.json --construction <racine>/observabilite/construction.json` ;
      - B à E : un script de l'agent de code, hors du dépôt (dans son dossier de travail temporaire), qui appelle `construire` sur des dossiers de test ; sa commande va dans la description. Données de chaque page :
        - B, économie et avancement au rouge : la partie de `tests/observabilite/aide_page.partie_a_la_main`, avec une violation écrite par `write_violations` (la fenêtre hors fourchette de l'écart reste marquée), et un `github.json` tiré de `aide_page.github_de_test()` où `workflows["nuit.yml"].net_conclusion` vaut `failure` et la nuit du jour `failure` dans `nights` (le statut se lit sur `net_conclusion`, `nights` ne sert qu'à l'affichage) ;
        - C, économie à l'orange seule : la même partie, avec un `invariants.jsonl` vide (`write_violations(dossier, ())` ; sans ce fichier, l'économie serait rouge, « invariants non vérifiables »), dont l'écart de 5 sort de la fourchette 0 à 0, avec `github_de_test()` et `construction_de_test()` (avancement vert) ;
        - D, partie générée incomplète : une copie de la dernière partie générée de `<racine>/observabilite/parties-generees/`, sans `events/sale.parquet` ;
        - E, bandeau : la page C construite par `construire(…, now)` avec un `now` antérieur de 49 h à l'ouverture.
    - Le propriétaire ouvre ces pages, dans les deux thèmes, et rend un premier verdict. S'il demande de changer ce que fixe ce document, c'est une correction de l'amendement 1 : une pull request protégée corrige d'abord le document (une ligne au tableau des amendements, un tour de l'étape 7 de la revue EGM sur les passages touchés), et la pull request de fonctionnalité suit le texte corrigé avant sa fusion. Le verdict est noté dans la description, avec les scores de mutation de `status.py`, `github_status.py` et `homepage.py` (base et branche ; le contrôle `mutation` exige pour chacun un score au moins égal à celui de `main`) et celui de `figures.py`.
*   **Rationale :** les objectifs 11 à 15, et un verdict du propriétaire avant la fusion, sur des états dégradés (orange, rouge, partie générée incomplète). La pull request ne touche aucun chemin protégé.

#### 12 septies. Action : la page réelle et le verdict du propriétaire

*   **Type / Scope :** essai manuel, sans pull request.
*   **Proposed Changes :** après la fusion du point 12 sexies, la construction quotidienne tourne sur `main` (ou le propriétaire la lance par `systemctl --user start fourx-accueil.service`) ; le propriétaire ouvre `observabilite/accueil/index.html`, dans les deux thèmes, puis une page que l'agent de code construit avec une heure de construction de plus de 48 h, pour voir le bandeau, et rend son verdict. L'agent de code note la taille de `plotly.min.js` et d'`index.html`. Verdict et mesures vont au compte rendu de M2 (point 13). L'installation et le premier lancement réel du 2026-12-01 valent preuve pour l'objectif 10 et ne sont pas refaits. Si le verdict est défavorable, M2 n'est pas livré : l'agent de code revient vers le propriétaire, et un nouvel amendement, en pull request protégée, précède toute correction.
*   **Rationale :** objectif 4 précisé : le verdict du propriétaire sur la page réelle est la vérification finale du CUJ 5.

### Palier 6 : compte rendu

#### 13. Action : essais, preuves et compte rendu de M2

- Essai E6 : une pull request d'essai qui applique le canari `metrique-sans-version` ; la tâche `panneau` doit échouer ; le propriétaire tente la fusion en administrateur, et GitHub doit la refuser.
- Essai E7 : une pull request d'essai qui augmente `POLICY_VERSION` (et met à jour `tests/policies/test_scripted_miner.py`, qui la fixe) ; le contrôle de garde doit poser l'étiquette « version changée », et la tâche `panneau` écrire la version changée en tête de son résumé.
- Installation (`make installer-accueil` : vérification des unités et deux fichiers témoins refusés) et premier lancement réel de la construction sur le portable (`systemctl --user start fourx-accueil.service`) : un `construction.json` où toutes les étapes ont réussi ; ce lancement se fait pendant une partie jouée en cours (`make jouer`), dont la page doit afficher le dernier tick (lecture du journal en WAL sous `ProtectHome=read-only`, Technical Plan, point 3).
- `docs/revues/<date>-compte-rendu-m2/compte-rendu-m2.md` (Create, pull request protégée) : objectifs et preuves (liens CI), essais E6 et E7, installation et premier lancement de la construction, durée mesurée de la tâche `panneau` en CI, taille des segments, mesures du Technical Plan, point 4, refaites, place occupée après une semaine de construction, verdict du propriétaire sur la page réelle (CUJ 5) et sur le bandeau (objectif 6).
- `docs/feuille-de-route.md` (Modify, sur décision du propriétaire) : M2 « livré », « Jalon en cours : J1, U1 » (ADR 0010).

**(amendement 1, précisé)** La puce « Installation … » ci-dessus est remplacée : l'installation et le premier lancement réel du 2026-12-01 (09 h 41-09 h 45, heure de Paris ; partie générée `20261201-084203-229402`) en tiennent lieu (point 12 septies), et la construction pendant une partie jouée en cours a été faite le même jour (16 h 47-16 h 48 UTC ; la page affichait le dernier tick de la partie). Le compte rendu ajoute : le verdict du 2026-12-01 sur la page d'origine ; un lien vers la maquette et vers l'amendement 1 ; le premier verdict du point 12 sexies ; la taille de `plotly.min.js` et d'`index.html` (point 12 septies) ; la durée de la tâche `panneau` après l'ajout de Plotly (point 12 quater). Le verdict sur la page réelle est celui du point 12 septies.

### Verification Plan

- **Contrôles de CI :** les 12 contrôles de M1 restent verts à chaque pull request ; `panneau` devient le 13e au point 12 bis, après la mesure de sa durée en CI.
- **Tests nouveaux :** points 5 et 7 à 12 bis ; les tests de recalcul, des notebooks, des fourchettes de M1, du déterminisme de la partie générée et des unités systemd vivent sous `tests/observabilite/`, protégé au point 12 bis ; ceux de la comparaison du panneau, de son lanceur et du lecteur des versions sous `tests/outillage/`.
- **Scénarios :** S1 à S8 passent tous, et `tests/scenarios/en_attente.txt` n'en contient plus aucun.
- **Canaris :** la tâche de nuit `canari` attrape `metrique-sans-version` dès le point 12 bis, et toujours `vente-sans-taxe-ecrite`.
- **Essais E6 et E7 :** la tâche `panneau` rouge et le refus de fusion de GitHub ; l'étiquette « version changée » posée et la version changée en tête du résumé ; tous deux cités dans le compte rendu (objectifs 7 et 9).
- **Construction :** installation vérifiée et premier lancement réel réussi, cités au compte rendu (objectif 10).
- **Manuel :** le propriétaire ouvre la page réelle (CUJ 5) et une page construite avec une heure ancienne (bandeau), et rend son verdict.
- **Critère de sortie (niveau 1, §11) :** le CUJ 5 passe, et chaque métrique de jeu ou d'économie se recalcule à partir des événements (`tests/observabilite/test_recalcul.py`).

**(amendement 1, précisé)**
- **Contrôles de CI :** les 13 contrôles restent verts à chaque pull request de l'amendement ; au point 12 quater, `uv sync --locked` installe Plotly 7.1.0 et `mypy` passe avec le module d'essai ; au point 12 sexies, le contrôle `mutation` garde, pour `status.py`, `github_status.py` et `homepage.py`, un score au moins égal à celui de `main`.
- **Tests nouveaux ou étendus :** `tests/tools/test_figures.py` (nouveau), `tests/tools/test_homepage.py`, `tests/tools/test_github_status.py` et `tests/tools/test_status.py` (point 12 sexies).
- **Scénarios :** la dernière étape de S4 nomme `data-valeur`, et les étapes le lisent (point 12 quinquies, la tâche `en-attente` verte) ; S1 à S8 passent, et `tests/scenarios/en_attente.txt` ne contient plus aucun scénario de M2 à la fusion du point 12 sexies.
- **Tests protégés inchangés :** `tests/observabilite/test_recalcul.py`, `tests/observabilite/test_notebooks.py` et `tests/observabilite/aide_page.py` restent tels quels, et `test_recalcul.py` et `test_notebooks.py` passent.
- **Manuel :** un premier verdict du propriétaire, avant la fusion, sur les pages A à E construites par la branche (données réelles ; rouge ; orange ; partie générée incomplète ; bandeau), dans les deux thèmes (point 12 sexies) ; puis son verdict sur la page réelle et sur le bandeau (point 12 septies).
