# Étape 7 : revue critique de l'amendement 2

- **Cible :** /home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md, lignes 1 à 951, avant « Detailed Implementation Plan ». Seuls les passages de l'amendement 2 sont relus. L'ADR 0019 aussi : /home/ezpk/Projects/4X/docs/adr/0019-taille-du-monde-ressources-et-modules.md.
- **Version relue :** commit efef5d5, branche `amendement-2-j1`.
- **Relecteurs sans contexte, tous terminés :**

  | Relecteur | Norme | Constats |
  |---|---|---|
  | egm-design (conception) | feature-spec-standard | 15 |
  | egm-structural (structure) | feature-spec-standard | 20, plus 5 sur l'ADR |
  | egm-style (rédaction) | sa persona | 27 |

- **Après fusion des doublons :** 1 bloquant 🔴, 21 majeurs 🟡 et une trentaine de détails 🟢.

## Vérification de l'agent

J'ai vérifié le constat bloquant D1 dans le code. L'écart existe, mais son mécanisme n'est pas celui que décrit le relecteur.

La fonction `ticks_pleins` de /home/ezpk/Projects/4X/tests/economie/test_prix.py :
- ne compte que les couples (station, objet) qui ont au moins un échange ;
- fait partir le stock de 0, sans le stock de départ ;
- utilise le seul `full_stock` global (`tunables.full_stock`).

Un module que personne n'échange ne fait donc pas échouer le test. Mais ce test protégé ne voit ni le stock de départ tiré au lot A, ni le `full_stock` propre à chaque objet au lot C. Il faut une décision écrite sur la règle des 25 % pour ces deux cas, et sur l'adaptation du test. Le constat reste bloquant : sans elle, le test serait réécrit au jugé dans une pull request protégée.

## 🔴 Bloquant

**C1 (D1). La règle « stock plein au plus 25 % du temps » face aux stocks de départ et aux modules.** Lignes 170, 384, 391, 424 et 686.
- **Ce qui manque :** un module n'est pas consommé, et aucun PNJ n'en achète. Son `full_stock` vaut 6, et son stock de départ est tiré entre 3 et 6.
- **Conséquence :** une station qui tire 6 a un stock plein toute la partie. Le remède de la ligne 686, régler `consumption_bp`, ne s'applique pas à un objet non consommé. Le test actuel ignore aussi le stock de départ et le `full_stock` propre à chaque objet (voir la vérification ci-dessus).
- **Correction :** décider, puis l'écrire à l'objectif 9 et aux points 2 et 8, avec l'adaptation du test :
  - soit la règle exclut les objets non consommés ;
  - soit le stock de départ d'un module reste strictement sous `full_stock`.

## 🟡 Majeurs, sur la conception

**C2 (D3). Le changeur pourrait vendre ses modules de rechange.** Lignes 570 et 588.
- **Ce qui manque :** le mineur v4 met toute sa soute en vente. Rien n'empêche le changeur, qui en est une variante, de vendre ses 2 `module_mine_gas`.
- **Conséquence :** `FitModule` et `UnfitModule` ne seraient plus joués dans la partie de référence.
- **Correction :** sa vente ne porte que sur les ressources, et un test de politique le vérifie.

**C3 (D4). La borne d'émission compte un module donné dans la mauvaise fenêtre.** Ligne 424.
- **Ce qui manque :** la borne ajoute la valeur de rachat d'un module dans la fenêtre de son `ItemGranted`. Or l'argent n'est créé qu'à la revente, qui peut tomber bien plus tard.
- **Correction :** borner par le cumul depuis le début de la partie. Ou bien écrire, et vérifier, qu'aucun module donné n'est revendu dans la partie de référence. C'est vrai si C2 est corrigé, et si aucun acteur IA ne revend de module.

**C4 (D5). La formule de la borne de minage au lot C n'est pas écrite.** Lignes 391 et 424.
- **Ce qui manque :** `ranges.emission_max` utilise `cargo_capacity / mining_rate`, et le lot C retire `mining_rate`. Le changeur mine aussi 2 unités par tick.
- **Conséquence :** prendre le plasma (400) comme « plus haut prix des ressources » rend la borne environ 30 fois plus lâche.
- **Correction :** écrire la formule (rythme maximal = `module_slots` ÷ période minimale, prix par sorte), ou chiffrer et assumer la perte de sensibilité.

**C5 (D6). Aux lots B et A, le plasma se mine aussi vite que le minerai.** Lignes 71 et 391.
- **Ce qui manque :** sans module, toute sorte se mine à `mining_rate`. Les mineurs v4 iront donc tous sur l'unique gisement de plasma (prix 400, 1 500 unités). Une fois vide, il met 50 000 ticks à se reconstituer.
- **Conséquence :** l'essai et la mesure du lot A porteraient sur une économie déformée.
- **Correction :** une période sans module par sorte dès le lot A, ou pas de minage du plasma avant le lot C. Le risque entre dans le tableau.

**C6 (D2). La mesure du risque « le stock de modules s'épuise » ne peut rien observer.** Ligne 738.
- **Ce qui manque :** aucun PNJ n'achète de module, donc le stock ne baisse jamais dans la partie de référence.
- **Correction :** un test de propriétés sur l'épuisement. Ou bien assumer que seul le joueur joue le marché des modules, comme exception écrite à l'ADR 0014.

**C7 (D7). L'arbre de décision du temps de rejeu a trois trous.** Lignes 263, 342 et 549 à 552.
- La mesure est locale, alors que le seuil protège une limite de CI : il manque le facteur entre la machine locale et la CI.
- Le coût des politiques (`decide`) n'est pas mesuré.
- Rien ne dit quoi faire si l'optimisation d'`observe` ne suffit pas. Le découpage de `panneau` n'est cité qu'au tableau des risques.
- **Correction :** mesurer sur la CI ou avec un facteur écrit, mesurer `decide` à part, et ajouter ces branches.

**C8 (D8, S-04). La sorte est une liste fermée, ce qui casse l'objectif 4 sans le dire.** Lignes 75, 228, 302 et 379.
- **Ce qui manque :** un objet hors des sortes existantes, comme un carburant, ne s'ajoute plus sans code. Par ailleurs, la ligne 75 donne 3 sortes, la ligne 379 en donne 4.
- **Correction :** préciser l'objectif 4 (seules les sortes existantes s'ajoutent sans code), ou ajouter une sorte générique. Aligner les deux définitions.

## 🟡 Majeurs, sur la structure

**C9 (S1, S18). CUJ C précisé est un second titre placé après CUJ D.** Lignes 300 à 302.
- Le titre crée une ancre en collision, et le passage contredit la convention « à la suite » de la ligne 15. Son « Given », « les deux minerais », n'est pas mis à jour.
- **Correction :** en faire un paragraphe « **(amendement 2, précisé)** » juste après la ligne 292.

**C10 (S2). La ligne Statut ne dit rien de l'amendement 2.** Ligne 4. C'est le constat N8 de l'étape 6, qui est ta décision.

**C11 (S3). Des passages approuvés deviennent faux sans marque « précisé ».**
- Ligne 228 : « Seul le minage produit des objets ». Or le stock de départ et `ItemGranted` en produisent aussi.
- Ligne 238 : les 14 ressources et les modules y sont renvoyés à un amendement suivant, qui est celui-ci.
- Ligne 558 : « le loyer viendra avec l'amendement suivant ». Or l'amendement 2 le laisse hors de J1.
- Ligne 618 : le renommage des couleurs `ore_a` et `ore_b` « avec les gaz » n'est pas traité.
- Ligne 49 : « Le monde ne change pas (ADR 0004) ».

**C12 (S4, S-27). Les objectifs 22 à 30 ne citent pas leurs scénarios.** La ligne 16 annonce S10 à S16 et la précision de S8 et S9, mais aucun objectif n'en cite un numéro.

**C13 (S5, S-11). Les alternatives AA à AL sont en prose.** Les alternatives A à Z suivent le gabarit « Avantage / Inconvénient / Raison du rejet ». Les mentions de rejet varient aussi (date, décideur), et le paragraphe d'introduction manque.

**C14 (S6, S-24). La ligne 115 renvoie à « Points faibles déjà vus », qui n'existe pas.** Le document se cite aussi par son propre nom.

**C15 (S7). Le point 8 ne liste pas ce qui change de version.** Il manque :
- les versions du protocole, des événements, de l'instantané et du journal ;
- les nouveaux événements : `ModuleFitted`, `ModuleUnfitted`, `ItemGranted` ;
- les versions de `scripted_miner`, de `hauler` et du changeur.

**C16 (S8, S-02, S-03, S-15). Du vocabulaire nouveau, non défini, ou en conflit avec le glossaire.**
- *Dotation* : le glossaire la réserve à l'argent (`STARTING_GRANT`).
- *Rôle* : le glossaire le réserve et renvoie à « métier ».
- *Rang* : le mot a déjà deux sens.
- *Changeur* : sa forme varie, et le terme sert avant d'être défini.
- **Correction :** fixer « dotation d'objets », « rôle » et « changeur » au vocabulaire de la ligne 74, puis au glossaire, et remplacer « rang » par « position ».

**C17 (S9, D9, S-27). `stations_min` n'est pas défini dans la spécification.** Ligne 302. On ne sait pas non plus pourquoi la valeur 0 de `stations_trading` y est interdite.

## 🟡 Majeurs, sur l'ADR 0019

**C18 (A1).** L'ADR dit que le CUJ 1 « reprend ces fourchettes », mais ne dit pas ce que devient « 4 à 6 gisements ».

**C19 (A2).** Les conditions de révision de l'ADR 0004 sont mal citées :
- celle sur la taille vise le monde **en ligne** ;
- celle sur la durée du rejeu n'est pas atteinte, elle est seulement à mesurer.

Il vaut mieux fonder la révision sur ta décision, ce que le README des ADR permet.

**C20 (A3).** L'ADR ne dit pas si l'ADR 0004 devient « remplacée par n° 0019 », ou pourquoi elle reste acceptée si le remplacement n'est que partiel.

**C21 (S-12, D14, S16).** Deux points :
- la ligne 703 dit « acceptée avant le lot B », alors que l'ADR est « proposée », et sans lien ;
- la condition de révision ne dit pas laquelle des deux limites de CI elle vise, `panneau` ou `rejeu`.

**C22 (S-13).** L'option retenue fixe des nombres (14 ressources, 3 modules) que la Décision renvoie ensuite aux réglages. « Le structurant » n'est pas défini.

## 🟡 Majeurs, sur la rédaction

- **S-01, ligne 526 :** « propriétaire du vaisseau ». Le glossaire réserve « propriétaire » à la personne qui dirige le projet.
- **S-05 et S-21, lignes 78, 302 et 423 :** une station « place » des ordres ou son échelle. Le glossaire dit qu'elle « présente » une échelle.
- **S-06, ligne 69 :** la phrase laisse croire que l'alternative L a été retenue, alors qu'elle a été rejetée.
- **S-07, lignes 211 et 526 :** au lot C, l'invariant de conservation est celui de l'ADR 0019, pas celui de l'ADR 0015.
- **S-08, ligne 424 :**
  - le paragraphe porte une dizaine d'idées ;
  - « un module donné crée de l'argent » est faux : c'est sa revente qui en crée ;
  - « borne de minage » n'est défini nulle part.
- **S-09, ligne 391 :** `module_slots` ne remplace pas `mining_rate`. Ce sont les périodes des modules qui le remplacent.
- **S-10, S15 et D11, lignes 587 et 588 :**
  - les paragraphes font environ 250 et 200 mots, avec des incises emboîtées ;
  - « remplace son module de minerai » ne dit pas si ce module est donné puis retiré ;
  - « presque jamais » est vague (D12).

## 🟢 Détails, regroupés

- **Conception :**
  - D10 : l'ordre des tirages pour un objet à `stations_trading` positif.
  - D12 : le critère du changeur ignore la distance aux gisements.
  - D13 : la vérification de l'objectif 28 n'a pas de preuve que les mineurs ne minent que ce que permet leur module.
  - D15 : l'observation doit montrer `full_stock` et `ladder_block` par objet, et dire que `mining_rate` la quitte au lot C.
- **Structure :**
  - S10 et S-19 : le schéma dit « garde sa forme » alors qu'il change ; une flèche ne mène nulle part ; ses signatures diffèrent de celles du point 5.
  - S11 : l'objectif 30 n'indique pas son lot.
  - S12 : la vérification de l'objectif 29 ne porte que sur le lot B.
  - S13 : il manque un renvoi « précisé » au point 2 bis.
  - S14 : la formule de conservation devrait être recopiée au point 4.
  - S17 : la convention de la ligne 13 ne cite pas AA à AL.
  - S19 : The Problem n'a pas de tableau « mécanique → constat ».
  - S20 : deux décisions n'ont pas d'alternative écartée (module monté hors soute, marché partiel).
  - A4 : les comptes par rôle sont au point 6, pas seulement au point 1.
  - A5 : des liens manquent dans l'ADR, et un intitulé s'écarte du modèle.
  - Hors périmètre : au plan détaillé, les points « bis » précèdent leur point.
- **Rédaction :**
  - S-14 : « stock de départ » a trois noms dans le texte.
  - S-16 : « journal de l'argent » devrait être « registre ».
  - S-17 : « émission » est employé pour des objets.
  - S-18 : le critère d'`observe` est écrit de deux façons, et un pronom n'a pas d'antécédent.
  - S-20 : « tâche » et « contrôle » alternent.
  - S-22 : « aujourd'hui » est un repère flou.
  - S-23 : des affirmations n'ont pas de mesure ; « carnet d'ordres » devrait être « carnet ».
  - S-25 : le sujet du CUJ E change en cours de phrase.
  - S-26 : le raisonnement sur les 12 stations est répété trois fois.
  - S-27, retouches ponctuelles : chiffres en lettres, « de quoi vivre », « retrait seulement » non défini, etc.

## Points solides relevés

- Les retours de l'essai sont reliés un à un à des décisions datées.
- Les alternatives AF (le cache global) et AJ (les modules à la création) sont précises et motivées.
- L'invariant 3 de l'ADR 0019 est clair et suivi par un événement dédié.
- L'insertion suit la convention du document sur l'essentiel.
