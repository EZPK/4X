# Étape 6 : test de compréhension

**Persona :** comprehension, mode REVIEW, sans contexte. Aucun standard de document appliqué à cette étape.
**Cible :** `docs/designs/niveau-2-m2-observabilite.md` (version du commit `61ed4d4`) ; FeatureRange : lignes 1 à 340, DetailedRange : lignes 341 à la fin ; et `docs/adr/0008-tools-importe-clients-et-policies.md`.
**Contexte fourni :** `CLAUDE.md`, `docs/glossaire.md`, `.github/chemins-proteges.txt`.
**Fichiers lus par le relecteur :** la persona, la cible, l'ADR 0008, le contexte fourni ; les passages cités du niveau 1 (CUJ 5, §3, §4, §6, §7, §9, §9bis, §10, §11) ; du niveau 2 de M1 (contrôle `protection`, essais E1 à E5, point 27) ; le `Makefile` (cible `stable`) ; `.github/workflows/nuit.yml` (noms des tâches).

---

## What this proposes

M2 crée une page d'accueil statique, construite chaque jour sur le portable du propriétaire par un minuteur systemd qui part de `main`. La page a deux domaines avec statut (« économie et jeu », « avancement du projet ») et une section sans statut (« parties jouées »). Chaque chiffre renvoie à un notebook marimo exporté, qui le calcule avec la même fonction.

Le statut de l'économie vient d'une seule partie générée de façon déterministe (graine 1, 100 000 ticks, PNJ scriptés). On y calcule six métriques entières, par fenêtre de 10 000 ticks, à comparer à des fourchettes fixées dans ce document, et on recalcule les invariants à partir des événements. Pour rendre ce calcul possible, les événements passent de JSONL (v0) à Parquet (v1) : un fichier par type et par partie, écrit par DuckDB à la fermeture de la partie, sous un nom `.tmp` puis renommé. Un fichier visible est donc toujours complet.

Enfin, une nouvelle tâche de CI, `panneau`, joue la même partie sur la branche et sur `main`, et compare cinq grandeurs. Elle échoue sur toute différence si ni `rules_version` ni une `policy_version` n'a changé. Le propriétaire en fait le 13e contrôle obligatoire. L'ADR 0008 autorise `tools` à importer `clients` et `policies` pour que la partie générée vive dans le paquet.

## How the existing system works, per this document

À la fin de M1, le serveur écrit les événements ligne à ligne dans un `events.jsonl` par partie (`EventsWriter`). Rien n'indique qu'un fichier est complet, et aucune requête ne réunit plusieurs parties. Les calculs d'économie (`fourx.tools.economy`, `window_stats` : émission, destruction et masse monétaire par fenêtre de 10 000 ticks) ne servent que dans les tests, dont les fourchettes de la partie de référence sous `tests/economie/`.

Les contrôles de nuit (`nuit.yml` : canari, mutation complète) ne signalent un échec que par courriel. CI et protection de `main` exigent 12 contrôles. `tools` ne peut importer que `core`, `schema` et `server`, si bien que la partie de référence, qui assemble `server`, l'hôte des PNJ (`clients`) et `scripted_miner` (`policies`), vit sous `tests/rejeu/partie_reference.py`. Trois tests protégés lisent aujourd'hui `events.jsonl`.

---

## Constats

### Major

**1. Une pull request de fonctionnalité crée des fichiers dans un chemin protégé.**
- Portée : lignes 343, 370, 422, 431 (DetailedRange).
- Constat : la ligne 343 rappelle qu'« une pull request de fonctionnalité ne touche aucun chemin protégé ». Le point 3 (ligne 370) ajoute `tests/observabilite/**` aux chemins protégés. Ensuite, `tests/observabilite/test_panneau.py` (point 9) et `tests/observabilite/test_recalcul.py` (point 10) sont créés dans des pull requests de fonctionnalité, avec la mention « chemin protégé depuis le point 3 ». Le lecteur ne peut pas concilier les deux règles : soit l'exception existe et elle n'est pas dite, soit le plan viole le circuit des pull requests.
- Correction : créer ces deux tests dans une pull request protégée ou de scénarios qui précède la pull request de fonctionnalité, sur le modèle du point 6. Sinon, écrire explicitement l'exception et sa justification, puis mettre la ligne 343 en accord.

**2. Combien de métriques compte le panneau, et lesquelles sont exclues.**
- Portée : lignes 22, 126, 191, 274.
- Constat : le §4 compte six métriques, dont « émission et destruction par motif » forme une seule. Le panneau en compte « cinq » parce qu'il sépare émission et destruction. Il ne garde donc que quatre des six métriques et en exclut deux : l'indice de prix et la part de l'argent inactif. Or l'alternative H (ligne 274) dit « les cinq métriques économiques, sans l'indice de prix ». Le lecteur comprend que seul l'indice est exclu. L'exclusion de l'argent inactif n'est ni signalée ni justifiée. On ne sait pas non plus si l'émission et la destruction du panneau sont des totaux ou des valeurs par motif.
- Correction (ligne 126 et alternative H) : « cinq grandeurs : masse monétaire, émission totale, destruction totale, vitesse de circulation, inégalité. Deux des six métriques du §4 sont exclues : l'indice de prix (raison : …) et la part de l'argent inactif (raison : …). »

**3. Pourquoi un échec de nuit fait-il passer l'économie au rouge ?**
- Portée : lignes 46, 200, 203 ; niveau 1, §9 (ligne 385).
- Constat : le niveau 1 attribue l'échec de la suite canari ou de la mutation nocturne au domaine « avancement du projet ». Le document le met aussi dans « économie et jeu » (ligne 200), en plus de l'avancement (ligne 203). Un même échec rend donc deux domaines rouges, et la raison n'est pas donnée. De plus, `nuit.yml` contient aussi la tâche `protection` : son échec rend l'avancement rouge, mais pas l'économie, et cela n'est pas dit.
- Correction : justifier en une phrase le double effet, ou retirer `canari` et `mutation-complete` de la règle de l'économie. Dans les deux cas, nommer les trois tâches de `nuit.yml` et dire l'effet de chacune.

**4. « L'écart qu'il crée au niveau 1 » n'est pas nommé.**
- Portée : ligne 237 (alternative B) ; ligne 20.
- Constat : l'alternative B dit que le choix a été « présenté une seconde fois, avec l'écart qu'il crée au niveau 1 », puis « maintenu en redéfinissant le segment comme un seul fichier ». Le lecteur ne sait pas quelle phrase du niveau 1 est en cause, ni si l'écart est résolu ou s'il faudrait une ADR. Par ailleurs, l'Overview (ligne 20) reprend la formule « segments Parquet ajoutés par le serveur », qui laisse entendre une écriture au fil de l'eau, alors que le document décide une écriture unique à la fermeture.
- Correction : à la ligne 237, citer la phrase du niveau 1 concernée et expliquer pourquoi la redéfinition suffit sans ADR. À la ligne 20, remplacer par « écrits par le serveur à la fermeture de chaque partie ».

**5. « Sur la partie entière » n'est pas défini pour les métriques de stock.**
- Portée : lignes 153, 191, 201, 411.
- Constat : chaque métrique est définie « en fin de fenêtre » ou « pendant la fenêtre ». Le panneau et la section « parties jouées » utilisent pourtant les valeurs « sur la partie entière ». Pour la masse monétaire, l'inégalité, l'argent inactif, la vitesse et l'indice de prix, le sens est ambigu : valeur à la dernière fenêtre, moyenne, ou calcul sur une seule fenêtre de 100 000 ticks ?
- Correction : ajouter une colonne « sur la partie entière » au tableau du point 4, avec la règle de chaque métrique.

**6. « Partie jouée » et « version stable » ne sont pas définies.**
- Portée : lignes 76, 122, 201, 211, 247, 436.
- Constat : le document oppose partout parties générées et parties jouées, sans dire qui joue ces dernières, comment, ni où elles sont rangées. « Version stable » et « la cible `stable` du `Makefile` » supposent connu le `Makefile`.
- Correction : définir « partie jouée » (lancée par le propriétaire par `make jouer`, qui lance la version stable, le dernier `main` de GitHub dans `.worktrees/stable`, dossiers dans `.worktrees/stable/runs/`), et prévoir l'entrée dans le glossaire (point 2).

**7. « Une pull request de fonctionnalité visible » est vague.**
- Portée : ligne 184 ; ligne 322.
- Constat : `src/fourx/tools/ranges.py` n'est pas un chemin protégé : le contrôle de garde ne signale pas sa modification. Élargir une fourchette pour éviter l'orange passerait sans signal particulier.
- Correction : écrire ce qui rend le changement visible (rien d'autre que la relecture du propriétaire), ou protéger `ranges.py` et faire passer ses changements par une pull request protégée.

**8. L'indice de prix n'utilise pas un « panier fixe ».**
- Portée : ligne 159 ; niveau 1, §9.
- Constat : le panier défini (les minerais vendus dans la fenêtre) varie d'une fenêtre à l'autre, sans que l'écart au niveau 1 soit signalé ni justifié. On ne sait pas si les « paiements » sont bruts ou nets de taxe.
- Correction : écrire « panier variable » avec sa raison, ou définir un panier fixe ; préciser « paiements bruts, avant taxe ».

### Nit

9. **« Neuf segments » arrive avant sa définition** (ligne 76). Correction : « ses neuf segments (un par type d'événement, voir Technical Plan, point 2) ».
10. **« Le cas restant » n'est pas expliqué** (lignes 147, 320). Correction : dire qui reste exposé (notebooks ou lecteurs qui ne passent pas par le test de complétude).
11. **Le contrôle de nuit de la protection est supposé connu** (lignes 53, 195, 445, 447). Correction : une phrase sur la tâche `protection` de `nuit.yml` et sur la copie `REFERENCE_PROTECTION` du hook, qu'un test d'outillage oblige à rester égale à `.github/protection-main.json` ; la modification du hook doit arriver dans la même pull request que `protection-main.json`, sinon `tests-outillage` échoue ; lister ou lier les 12 contrôles actuels.
12. **E1 à E5 ne sont pas expliqués** (ligne 53). Correction : lien vers le niveau 2 de M1, point 32 bis, et une demi-phrase.
13. **Non-Goals opaques** (ligne 63) : « le cadre modulaire » ne veut rien dire pour un nouveau lecteur. Correction : une demi-phrase, ou un lien vers le compte rendu de M1.
14. **Noms de tâches introduits sans contexte** (ligne 200) : `canari` et `mutation-complete` sont deux des trois tâches de `nuit.yml`.
15. **GitHub indisponible et règle des statuts** (lignes 203 et 325) : l'orange en cas de données GitHub indisponibles figure dans Risks, pas dans la règle du point 8. Correction : l'ajouter à la règle.
16. **Un notebook par domaine ou par section ?** (lignes 199 et 429). Correction : « un par section ».
17. **« Chiffre de jeu »** (lignes 44, 465) : aucune métrique de jeu distincte n'est définie. Correction : dire quels chiffres sont visés.
18. **Unité de la taxe et bornes des fourchettes** (lignes 181, 413) : la taxe est en points de base ; l'inclusion des bornes n'est pas précisée. Correction : « bornes incluses » (ou exclues), écrit une fois au point 6.
19. **Notebook M1 oublié** (ligne 33) : `notebooks/economie_m1.py` existe. Correction : le mentionner et dire ce qui lui manque.
20. **Pourquoi recalculer les invariants ?** (ligne 171). Correction : une phrase sur le but. *Note de l'agent de code :* ce constat reprend l'affirmation du document selon laquelle `step` vérifie les invariants à chaque tick ; elle est fausse (constat M3 de l'étape 5).
21. **ADR 0008, sort de la partie de référence** (ligne 10 de l'ADR ; alternative M) : ni l'ADR ni le plan ne disent si `tests/rejeu/partie_reference.py` appellera `fourx.tools.generated_game` après M2. Correction : le dire.

---

## Bilan du relecteur

Aucun Blocker : chaque section se paraphrase. Huit Major ; les plus importants sont la contradiction du circuit des pull requests autour de `tests/observabilite/**` (constat 1), le compte et les exclusions des métriques du panneau (constat 2), le double rouge sur un échec de nuit (constat 3), et l'écart au niveau 1 annoncé sans être nommé (constat 4).
