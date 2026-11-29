# Étape 7 : revue critique, tour 1

**Cible :** `docs/designs/niveau-2-m2-observabilite.md`, lignes 1 à 377 (FeatureRange, version du commit `b737164`), et `docs/adr/0008-tools-importe-clients-et-policies.md`.
**Relecteurs, sans contexte, en parallèle :**
- conception (`agents/design_critic.md`), standard `feature-spec-standard.md` : 2 Blocker, 11 Major, 5 Nit ;
- structure (`agents/structural.md`), standard `feature-spec-standard.md` : 1 Blocker, 6 Major, 11 Nit ;
- style (`agents/style.md`) : 0 Blocker, 10 Major, 21 Nit.

**Contexte fourni :** `CLAUDE.md`, `docs/glossaire.md`, `.github/chemins-proteges.txt`, et les fichiers liés. Aucun relecteur n'a signalé de fichier illisible. Les trois ont rendu leur rapport : aucun n'est « non exécuté ».

Les constats sont dédoublonnés ci-dessous ; l'identifiant entre crochets renvoie au relecteur et à son numéro (`conception-1`, `structure-4`, `style-M2`…). Les constats encore ouverts du second tour de l'étape 6 (`comprehension_report_tour2.md`) qui recoupent un constat ci-dessous y sont rattachés (`comprehension2-N`).

**Vérifications de l'agent de code :** le niveau 1, ligne 625, dit bien « un budget de volume d'événements par jour est mesuré et fixé au niveau 2 de M2, avec une politique de conservation du journal, des instantanés et des segments » (B1) ; `src/fourx/core/step.py`, ligne 395, calcule bien la taxe par `mul_div_ceil`, arrondie vers le haut (M2) ; `POLICY_VERSION` vit dans `src/fourx/policies/scripted_miner.py`, chemin non protégé (B2).

---

## 🔴 Blocker

**B1. Le budget de stockage et la politique de conservation, confiés à M2 par le niveau 1, manquent.** [conception-1, structure-1]
- Le niveau 1 (Non-Functional Requirements, « Stockage ») attribue nommément ce point au niveau 2 de M2. Le document n'en dit rien. La tâche planifiée crée chaque jour un dossier de partie générée (instantané, `orders.sqlite` avec une ligne par tick, segments, `invariants.jsonl`), dans un dossier que le document ne nomme pas : sans règle, le disque se remplit sans signal.
- Correction : mesurer la taille d'un dossier de partie générée et d'une heure de partie jouée ; fixer un budget par jour ; nommer le dossier des parties générées ; fixer une règle de conservation (par exemple les N dernières parties générées, jamais de suppression d'une partie jouée) ; ajouter le risque « disque plein ». Sinon, reporter par une ADR proposée et le citer dans les Non-Goals.

**B2. Le panneau se contourne par une montée de version, et la mesure citée contre ce risque est fausse.** [conception-2 ; comprehension2-5]
- Le panneau réussit dès qu'une version change. La ligne de risque affirme que « le garde signale toute modification de `tunables.toml` et des références » : `tunables.toml` n'est pas protégé, et `POLICY_VERSION` et `EVENT_SCHEMA_VERSION` vivent dans des fichiers non protégés que rien ne signale. Une pull request peut changer le comportement des PNJ et passer `POLICY_VERSION` de 2 à 3 en une ligne : panneau vert, rien en tête de la pull request.
- Correction : corriger la ligne de risque ; quand une version change, faire signaler l'écart en tête de la pull request par une tâche exécutée depuis `main`, sur le modèle du contrôle de garde (qui lit déjà `version.py` comme du texte), ou par une étiquette « version changée » ; vérifier ce signal par un canari.

## 🟡 Major

**M1. Un changement voulu qui ne relève d'aucune version n'a aucun moyen de passer.** [conception-3 ; comprehension2-3]
- L'hôte des PNJ (`clients/npc_host.py`, mémoire `seen_empty`), l'assemblage de la partie générée dans `tools`, ou l'ordre de soumission des ordres (`server/game.py`) changent la partie sans relever d'aucune version. L'Alternative G (« tout écart est un changement de comportement caché ») est fausse pour ces cas.
- Correction : dire, pour chaque paquet, quelle version monter (par exemple un numéro dédié pour l'assemblage de la partie générée, lu par le panneau), ou nommer le mécanisme d'acceptation et sa trace pour le propriétaire.

**M2. La borne haute de la vitesse de circulation est fausse : la taxe est arrondie vers le haut.** [conception-4]
- `step` calcule la taxe par `mul_div_ceil` : un paiement de 5 donne une taxe de 1 et un net de 4 (250 ‰). La première fenêtre mesurée est à 111 ‰, pile sur la borne : une vente partielle peut faire passer à l'orange sans cause réelle.
- Correction : refaire la borne en tenant compte de l'arrondi, ou prendre une borne mesurée avec une marge écrite ; tester une vente au paiement non multiple de 10.

**M3. Métriques non définies quand le dénominateur est nul ; formule du Gini absente.** [conception-5]
- Correction : métrique « non mesurable » (sans fourchette ni statut) quand le dénominateur est nul ; écrire la formule entière du Gini et sa population.

**M4. Les événements ne disent pas quels portefeuilles existent ; l'exemple du « PNJ bloqué » ne tient pas.** [conception-6]
- Un PNJ bloqué dès le début n'a aucune écriture : il sort du Gini et ne pèse rien dans l'argent inactif. Un PNJ bloqué au milieu voit sa part baisser sous 100 ‰ à mesure que la masse croît : il peut ne jamais faire passer à l'orange.
- Correction : définir la population (« portefeuilles ayant au moins une écriture »), ou avancer l'événement d'ouverture de compte ; corriger l'argumentaire ; envisager une grandeur « nombre de PNJ sans vente sur la fenêtre ».

**M5. Les raisons de rejet des Alternatives B et C s'appliquent aussi à l'option retenue.** [conception-7, structure-3]
- B : `os.replace` dépend lui aussi du même disque sous Linux, et des `.tmp` restent aussi après un plantage ; B tenait le niveau 1 sans redéfinir le segment. C : l'option retenue impose elle aussi une fonction de lecture du projet.
- Correction : donner une raison qui départage vraiment, ou revenir à B (un dossier `events.tmp/` renommé en `events/`).

**M6. Les notebooks contournent-ils la fonction de lecture ?** [structure-2, conception-7 ; comprehension2-10]
- Les lignes 154 et 355 disent que tous les lecteurs passent par la fonction de `tools` ; la ligne 162 laisse les notebooks lire avec DuckDB directement.
- Correction : les notebooks n'ouvrent DuckDB que sur une partie validée par `complete(run_dir)`, ou les notebooks sont nommés parmi les lecteurs exposés.

**M7. L'objectif 3 vise des chiffres qui ne sont pas dans les événements.** [conception-8 ; comprehension2-2]
- La graine, la date (nom du dossier) et la durée en ticks d'une partie jouée ne se retrouvent pas à partir du seul dossier `events/`.
- Correction : les déclarer métadonnées de la partie, hors de l'objectif 3, ou les dériver d'un événement de début de partie.

**M8. Les parties qui se terminent mal ne sont pas traitées.** [conception-9]
- Partie générée plantée : ce que montre « économie et jeu » n'est pas dit ; `invariants.jsonl` absent et vide ne sont pas distingués. Partie jouée fermée par le terminal ou par une coupure : aucun segment, et elle disparaît de la page sans signal. Régénération : rien ne refuse un journal d'une autre `rules_version` (niveau 1, §3).
- Correction : rouge ou orange si la dernière partie générée est incomplète ; lister les parties jouées incomplètes, « à régénérer » ; régénération lancée par la tâche planifiée ; refus d'un journal d'une autre `rules_version`.

**M9. La règle des statuts de l'objectif 4 et les cas d'orange du domaine « avancement » s'écartent du niveau 1.** [conception-10, structure-4, style-M6, style-M7 ; comprehension2-7]
- L'objectif 4 reprend la règle générique du niveau 1, que le point 8 répartit autrement. Le point 8 ajoute deux cas d'orange (nuit de plus de 48 h, données GitHub indisponibles) qui ne sont pas « une métrique hors fourchette ». Le lien entre « contrôles de nuit » et « contrôle après fusion » n'est posé qu'en passant.
- Correction : écrire la règle par domaine à l'objectif 4 ; traiter la fraîcheur comme une métrique (âge de la dernière nuit, avec fourchette) et l'indisponibilité comme « non mesurable », ou porter l'écart par une ADR ; poser une fois l'équivalence « contrôles après fusion = trois tâches de nuit + CI du dernier commit de `main` ».

**M10. Deux risques de sécurité ne sont pas traités.** [conception-11, structure-6]
- La tâche planifiée exécute chaque jour, sans surveillance, le code de `main` avec l'authentification `gh` du propriétaire, qui a tous les droits. Les titres des pull requests, choisis par des tiers sur un dépôt public, entrent dans `index.html` sans échappement.
- Correction : un jeton à grain fin en lecture seule, hors du dépôt, réservé à la tâche (ou l'acceptation explicite du risque par le propriétaire) ; échapper tout texte venu de GitHub, et n'afficher que les pull requests du propriétaire ; deux lignes de risque.

**M11. Les bornes de M1 existent en deux copies, l'une protégée, l'autre non.** [conception-12]
- `ranges.py` reprend les bornes de `tests/economie/bornes.py` (protégé) sans rien qui les garde cohérentes ; la règle de M1 pour la destruction est une égalité, pas une fourchette.
- Correction : un test protégé qui exige l'égalité (ou l'inclusion) des bornes de `ranges.py` et de `bornes.py` pour la graine 1 ; dire comment l'égalité de la destruction est traduite.

**M12. Rien ne vérifie automatiquement que le notebook affiche le même chiffre que la page.** [conception-13 ; comprehension2-12]
- Correction : un test qui exporte les notebooks sur un dossier de test, extrait leurs chiffres et les compare à ceux d'`index.html` ; passer au notebook d'avancement les données GitHub déjà lues.

**M13. Les versions essayées ne sont pas celles du lockfile.** [structure-5, conception-15, style-N13 ; comprehension2-16]
- Lockfile : `duckdb==2.0.0`, `marimo==0.25.2`. Essai : DuckDB 2.0.1, marimo 0.26.0. pyarrow : 26.0.0 (l. 319) contre 26.0.1 (l. 369). `mo.cli_args()` et `marimo export html … --` ne sont pas vérifiés sur la version épinglée.
- Correction : refaire l'essai avec les versions du lockfile, et aligner les numéros.

**M14. Des choix d'architecture sans alternatives.** [structure-7]
- Emplacement de la vérification des invariants, forme de la page (`index.html` et notebooks exportés), minuteur systemd, valeur de `idle_threshold_ticks`.
- Correction : ajouter au moins le choix des invariants au tableau du point 1 avec une alternative ; pour les autres, dire que la voie est imposée, ou donner une option écartée.

**M15. Les trois invariants ne sont pas énoncés.** [comprehension2-1]
- Correction : les citer au début du point 5, une ligne chacun.

**M16. Le `Makefile` exécuté par la tâche planifiée peut ne pas être celui de `main`.** [comprehension2-4]
- Correction : donner le `WorkingDirectory` de l'unité ; mettre d'abord à jour `.worktrees/accueil`, puis `make -C .worktrees/accueil accueil`.

**M17. Termes employés dans deux sens.** [style-M1, style-M2, style-M3, style-M5]
- « Segment » garde son ancien sens dans les Alternatives A et B ; « grandeur » et « métrique » sont employés l'un pour l'autre ; « tâche » désigne une tâche GitHub et le minuteur du portable ; deux seuils de 48 h (fraîcheur des nuits, âge de la page) portent des noms flottants.
- Correction : définir une fois et s'y tenir (« grandeur du panneau = métrique sur la partie entière » ; renommer le minuteur ; « fraîcheur des contrôles de nuit » et « âge de la page »).

**M18. Les lettres des options diffèrent entre l'Alternative M et l'ADR 0008.** [style-M4, structure-12 ; comprehension2-15]
- Correction : reprendre les lettres de l'ADR, ou nommer les options.

**M19. Phrase « trois éléments… les deux fichiers ».** [style-M8, structure-16 ; comprehension2-11]
- Correction : nommer `.github/protection-main.json` et `.claude/hooks/garde_commandes.py` ; `nuit.yml` ne change pas.

**M20. Alternative H : un argument pour retirer la vitesse figure dans les « Avantages ».** [style-M9, structure-11]
- Correction : le déplacer et dire pourquoi la vitesse est gardée.

**M21. Renvois ambigus.** [style-M10, structure-8 ; comprehension2-14]
- « alternative J » (l. 63) renvoie au niveau 1 ; « points 9, 10, 12 » et « palier 5 » (l. 357) renvoient au plan détaillé.
- Correction : « alternative J du niveau 1 » ; « plan détaillé, palier 5, points 9, 10 et 12 ».

## 🟢 Nit

- **Panneau :** les cinq grandeurs ne portent que trois informations dans la tranche 0, et des écarts de signe opposé se compensent sur la partie entière ; comparer par fenêtre ne coûte rien. [conception-14]
- **Durée du panneau :** l'estimation de 30 s omet `check_invariants` à chaque tick, la vitesse des machines de GitHub et la seconde installation ; mesurer en CI. [conception-16, structure-17]
- **ADR 0008 :** la décision ne donne pas sa raison ; « double », « moins contraint », « paquet d'assemblage » sont vagues ; donner un nom court aux options. [conception-17, style-N20, style-N21]
- **« Échoué » :** dire ce que valent un passage annulé, ignoré ou en cours. [conception-18]
- **CUJ B** sans CUJ A. [structure-9]
- **Tableau des décisions :** ajouter des colonnes « Alternative » et « Date » ; « une entrée par choix » est inexact. [structure-10]
- **Champ « Options écartées »** irrégulier entre les alternatives. [structure-11]
- **Schéma ASCII :** un « + » décalé d'une colonne ; la boucle « parties jouées » sans source. [structure-13]
- **Puces mélangées** (`-` et `*`). [structure-14]
- **`T_inactif` « définitif » et « proposé »** à la fois. [structure-15]
- **NFR :** pas de rubrique « mise à jour et retour arrière » (passage v0 à v1). [structure-17]
- **« Fourchette (de métrique) »** à ajouter au glossaire, distincte des fourchettes de l'ADR 0004. [structure-18]
- **Jargon à gloser :** coefficient de Gini, points de base, minuteur systemd, `Persistent=true`, `PYTHONHASHSEED`, lockfile, `BIGINT`, `NULL`, `COPY … TO`, charge utile, enveloppe, soute. [style-N1]
- **Ordre des définitions :** « partie générée » et « segment » avant leur définition ; « partie de référence » et « partie générée » pour la même partie. [style-N2, style-N3 ; comprehension2-6]
- **Historique des décisions** qui encombre la spécification ; le déplacer dans `docs/revues/`. [style-N4]
- **Formulations :** « sont abandonnées » (l. 188) ; « tient l'exigence à la lettre » ; « tant qu'un minerai ne s'est jamais vendu » ; « un PNJ bloqué sur cinq » ; Alternative E trop comprimée ; « petit script », « le plus simple », « le plus courant » ; « Une PR », « le garde », « diff », « évén. » ; « le dit en tête » ; « lecteur » pour un programme ; objectif 6 sans le bandeau dans son énoncé ; « neuf familles de fichiers » ; phrases trop longues (l. 37, 49, 57, 154). [style-N5 à N12, N14 à N19]
- **Mesures :** unité de la masse monétaire, ordre des fenêtres de la vitesse, calcul de l'indice détaillé. [style-N8, style-N9]
- **Sens de « débité »** à dire ; modèle de prix des stations et liste des minerais du panier à expliquer. [comprehension2-8, comprehension2-9]
- **Emplacement et conservation de la partie générée.** [comprehension2-13, rejoint B1]
