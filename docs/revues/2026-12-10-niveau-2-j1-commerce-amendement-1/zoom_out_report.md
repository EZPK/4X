# Revue « Zoom Out » (étape 5) : amendement 1 du niveau 2 de J1

*   **Cible :** `docs/designs/niveau-2-j1-commerce.md`, document entier (lignes 1 à 1338), dossier de travail de la branche `amendement-1-j1`, non commité au moment de la revue. La revue porte sur les passages de l'amendement 1 et sur le texte d'origine qu'ils contredisent.
*   **Relecteur :** `egm-zoom-out`, sans contexte, persona `agents/zoom_out.md`, standard `zoom-out-standard.md`. Deux instances indépendantes (A et B), dédoublonnées par le synthétiseur.
*   **Liste de lecture :** `CLAUDE.md`, `docs/glossaire.md`, `docs/feuille-de-route.md`, `.github/chemins-proteges.txt`, puis les fichiers liés par la cible : ADR 0014 à 0017, maquettes `station-marche-j1a1.png` et `station-hangar-j1a1.png` (instance A seulement ; B n'a regardé aucune maquette), `architecture-niveau-1.md` (§11, lignes 501 à 510). Code consulté : `src/fourx/clients/map_view.py`, `textual_app.py`, `frames.py`, `units.py`, `src/fourx/core/world.py`, `src/fourx/schema/ledger.py`, `.github/workflows/ci.yml`.
*   **Date :** 2026-12-10.

## Statut des relecteurs

| Relecteur | Statut |
| --- | --- |
| `egm-zoom-out` (instance A) | terminé |
| `egm-zoom-out` (instance B) | terminé |

**Bilan après dédoublonnage :** 0 bloquant, 10 majeurs, 9 mineurs.

**Contexte suffisant :** oui, pour les deux instances. L'objectif est clair : atteindre le critère de sortie de J1 après la partie d'essai non concluante du 2026-12-09, dont les constats sont cités (lignes 69 à 80).

**Verdict commun :** à réviser. Les deux instances, sans se concerter, arrivent au même constat central. Les quatre constats de la partie d'essai portent sur la présentation, et l'amendement y répond par une dizaine de mécaniques nouvelles. Trois d'entre elles ont peu d'effet dans J1, ou visent un besoin futur : le loyer avec le « retrait seulement », les modules à stock fini, et l'amarrage dans le noyau. Le reste de l'amendement est jugé sobre : la marche recalculée à partir du stock (alternative AB), un seul chemin d'échange (AC), le teneur de marché écarté après simulation (AA), des carnets bornés à 10 niveaux (AE), le compte `ESCROW` existant réutilisé, et l'observation en deux parties, justifiée par une mesure et isolée dans sa propre pull request (8 sexies).

**Vérifications du synthétiseur.** Trois affirmations factuelles des relecteurs ont été contrôlées dans le dépôt, et sont exactes :
- `zoom`, `pan` et `center_on` existent dans `src/fourx/clients/map_view.py` (lignes 93, 113 et 120), et l'aide affiche « z / x : zoomer, dézoomer la carte » (`src/fourx/clients/texts.py`, ligne 225) ;
- `ICONES`, `SYMBOLES_SIMPLES` et `choisir_symboles` existent dans `src/fourx/clients/units.py` (lignes 14, 21 et 32) ;
- `timeout-minutes: 10` est à la ligne 195 de `.github/workflows/ci.yml`, et le niveau 2 de M2 écrit que la tâche `panneau` « doit rester sous 5 minutes » (`docs/designs/niveau-2-m2-observabilite.md`, ligne 965).

---

## Constats classés (bloquants, puis majeurs, puis mineurs)

### 🟡 M1. La réponse dépasse de loin le diagnostic, et la prochaine partie d'essai recule d'autant - Gravité : majeur
* **Relecteurs :** `egm-zoom-out` A (constat 1) et B (M1)
* **Passages :** lignes 36-48, 69-80, 120, 594-598 (alternative J), 612-616 (alternative M), 742, 1199-1201, 1330-1332 ; niveau 1, §11, lignes 501 et 510
* **Écart :**
  - Les quatre constats du 2026-12-09 (lignes 71-74) portent sur la présentation : prix mal présentés, stations dures à trouver, actions invisibles, marché au mauvais endroit.
  - L'amendement y répond par une dizaine de mécaniques : files d'ordres, hangars, loyer, retrait seulement, amarrage, 14 ressources, modules, carte de 60 systèmes, transporteur, mineur version 4, observation en deux parties, `panneau` en trois tâches.
  - Les trois problèmes ajoutés (lignes 76-80) sont des souhaits du propriétaire, pas des causes mesurées de l'échec. Aucun mécanisme n'est rattaché à un constat.
  - Le critère de sortie devient plus dur à atteindre : 13 minerais et gaz, 12 stations, des carnets à 10 niveaux, au lieu de 2 minerais.
  - Il ne sera réessayé qu'après le point 8 decies, soit au moins six pull requests, dont une très grosse (8 septies). Si la partie d'essai échoue encore, on ne saura pas quelle pièce en est la cause.
  - Le niveau 1 fait démarrer M4 après la livraison de J1 (ligne 510). Le document ne dit rien du retard imposé à la voie entraînement.
  - Les alternatives J (corriger seulement l'écran) et M (garder deux minerais) ne sont écartées que par la préférence du propriétaire, sans lien avec les constats.
* **Raison et recommandation :**
  - Découper l'amendement en deux étapes, chacune suivie de sa partie d'essai. (a) Files d'ordres, écran de station, barre des actions et transporteur, sur le monde actuel : c'est ce qui répond aux constats. (b) Ressources, monde agrandi, modules et hangar payant, dans un amendement 2 ou au début de J2.
  - À défaut, ajouter une partie d'essai intermédiaire avant le point 8 nonies.
  - Si le propriétaire garde un seul bloc, écrire dans l'Overview l'effet sur M4, et pour chaque mécanisme le constat ou le problème auquel il répond.

### 🟡 M2. Le loyer et le « retrait seulement » : un mécanisme lourd, sans effet aux valeurs choisies, qu'aucun PNJ ne joue - Gravité : majeur
* **Relecteurs :** `egm-zoom-out` A (constat 3) et B (M2)
* **Passages :** lignes 323, 358, 372, 392, 396-406 (point 5 bis), 840-842, 870, 880, 911-914, 1159 (S5), 1164 (S9), 1220 ; alternatives V à Z (lignes 666-694)
* **Écart :**
  - Aucun constat de la partie d'essai ne parle de stockage. Le problème visé (« rien n'oblige à transporter », ligne 669) n'a pas été observé.
  - Le coût est élevé : un champ `Actor.withdraw_only`, deux événements (`RentCharged`, `StorageChanged`), un motif `RENT`, un refus `WITHDRAW_ONLY`, `rent_due` dans `schema` (qui étend l'ADR 0013), le scénario S5.
  - Il ajoute surtout une exception au cœur du rapprochement (ligne 404) : un ordre d'achat d'un acteur en retrait seulement qui rencontre la file ne s'exécute pas, et y reste. La priorité au prix puis à l'ancienneté est rompue, et le carnet peut se croiser (achat plus haut que vente). Il devient moins lisible, à l'inverse du but de l'amendement.
  - Aux valeurs proposées, le loyer ne pèse rien. La part gratuite vaut 10 000, soit 5 soutes (ligne 840). Le loyer vaut 1 ¤ par 100 de volume et par jour (ligne 842) : 100 ¤ par jour pour 10 000 unités de plus, qui valent de l'ordre de 120 000 ¤ aux prix de base des minerais.
  - Aucun PNJ ne paie de loyer ni ne passe en retrait seulement, et le test de l'ADR 0014 (ligne 438, S9 ligne 1164) ne le vérifie pas. C'est un écart à l'ADR que l'amendement adopte lui-même (ligne 48).
* **Raison et recommandation :** retenir l'alternative V (hangar illimité et gratuit) dans J1, ou au plus W (volume plafonné, avec un refus). Renvoyer le loyer au jalon qui aura besoin de puits de monnaie (J4, ou le monde en ligne). Cela retire le point 5 bis, S5, `RENT`, `RentCharged`, `StorageChanged`, `withdraw_only`, `WITHDRAW_ONLY`, `rent_due` et l'exception du rapprochement. Si le propriétaire le garde : un PNJ qui l'exerce dans S9, et une règle plus simple pour le moteur (refuser les seuls ordres nouveaux, sans exception dans le rapprochement).

### 🟡 M3. Des modules à stock fini, conçus pour s'épuiser avant J2 - Gravité : majeur
* **Relecteurs :** `egm-zoom-out` A (constat 4) et B (M4)
* **Passages :** lignes 43, 139, 167, 210-214 (CUJ E), 408-412 (point 5 ter), 435, 533, 827, 858, 1237, 1310 ; alternatives N à Q (lignes 618-640)
* **Écart :**
  - Le stock de départ vaut 5 × 4 + 3 × 2 + 1 × 1 = 27 modules pour tout le monde : 20 de minage, 6 collecteurs de gaz, 1 capteur de plasma (lignes 827 et 858). Rien ne le reconstitue (ligne 412).
  - Le mineur version 4 change de module dès qu'il gagnerait 20 % de plus (ligne 1237). Le stock risque de partir tôt, peut-être pendant la partie de référence elle-même. La mécanique est alors morte jusqu'à J2, ce que le risque de la ligne 533 accepte.
  - Le coût : `ItemKind.MODULE`, `FitModule`, `ModuleFitted`, trois refus, `module_ask`, `module_stations`, deux termes de conservation (« monté sur les vaisseaux », « créé avec le monde »), le service Équipement, la logique d'achat et de changement dans le mineur, une exception à « une station ne vend que ce qu'on lui a livré ».
  - L'alternative O (gisements à part et rythme d'extraction propre) distingue déjà gaz et minerais, et le point 5 quater la garde de toute façon (ligne 628). Son rejet (« rien ne s'achète pour changer de ressource ») est faible, puisque cet achat cesse vite d'être possible. L'alternative Q est écartée « pour la même raison qu'à P », c'est-à-dire par préférence.
* **Raison et recommandation :** reporter les modules à J2, avec la fabrication qui les produit (la ligne 533 le dit déjà : « J2 fabrique les modules »). Dans J1, distinguer les ressources par leurs gisements et leur `mining_period`, et garder un rôle fixe à chaque PNJ. Si les modules restent : mesurer l'épuisement du stock sur la partie de référence, et l'écrire dans les risques.

### 🟡 M4. L'amarrage dans le noyau prépare un cas que J1 ne produit pas - Gravité : majeur
* **Relecteurs :** `egm-zoom-out` A (constat 5) et B (M3)
* **Passages :** lignes 327-333, 336, 358, 529, 726-734 (alternative AF), 1162 (S10), 1171, 1226, 1294, 1302
* **Écart :**
  - Le rejet de l'alternative AF (a) repose sur le cas de deux stations dans un système (ligne 730). Or la génération de J1 garde une station au plus par système (ligne 332), et ce cas n'est couvert que par un état construit à la main (S10). C'est de la généralité spéculative.
  - Le coût : `Dock` et `Undock`, deux événements, trois refus (`ALREADY_DOCKED`, `NOT_DOCKED`, `SHIP_DOCKED`), un ordonnancement délicat dans `step` (désamarrage avant les déplacements, amarrage après, ligne 1226), des changements dans les deux politiques de PNJ, et `a_quai` à brancher dans toutes les étapes de test protégées (ligne 1171).
  - Comme `Dock` et `Undock` prennent l'ordre unique du vaisseau dans le tick, vendre demande au moins trois ticks et trois actions (amarrer, placer, désamarrer). Le document reconnaît lui-même que le jeu s'alourdit (risque de la ligne 529).
  - Monter la version du protocole le jour où un système aura deux stations est une opération courante dans le projet.
* **Raison et recommandation :** retenir AF (a) : « à quai » veut dire « arrêté dans le système d'une station ». L'onglet 3 apparaît alors dans ce cas, ce qui garde l'effet « entrer à quai » des maquettes sans mécanique nouvelle. Ajouter l'amarrage dans le jalon qui générera plusieurs stations par système.

### 🟡 M5. Le monde de 60 systèmes entraîne des travaux d'infrastructure, et des solutions plus simples sont ignorées - Gravité : majeur
* **Relecteur :** `egm-zoom-out` A (constat 6)
* **Passages :** lignes 44, 141, 394, 420, 502, 528, 534, 850, 1182, 1187, 1191-1197 ; alternative M (lignes 612-616)
* **Écart :**
  - La simulation du marché ne demande que 12 stations (ligne 420). Les quelque 48 autres systèmes n'ajoutent que du trajet et de la carte.
  - Ils font aussi passer la partie générée au-delà de la limite de la tâche `panneau`. D'où l'observation en deux parties (justifiée et mesurée, non contestée), et surtout `panneau` découpé en trois tâches, avec artefacts et `if: always()`, dans un chemin protégé (ligne 1182).
  - La limite de 10 minutes n'est pas une limite de GitHub : c'est un choix du niveau 2 de M2 (`timeout-minutes: 10`, ligne 195 de `.github/workflows/ci.yml`). Ce même document demandait que la tâche « reste sous 5 minutes » (`niveau-2-m2-observabilite.md`, ligne 965). L'amendement ne le cite pas, alors qu'il le dépasse déjà avec 7,4 minutes par partie (lignes 394 et 502). La marge entre ces 7,4 minutes, mesurées avant le marché à files, et le budget de 8 minutes (ligne 1187) est mince.
  - Deux solutions plus simples ne sont pas examinées : relever `timeout-minutes`, ou raccourcir la partie de comparaison du panneau (par exemple à 50 000 ticks).
* **Raison et recommandation :** examiner, dans une alternative écrite, un monde plus petit (20 à 30 systèmes pour 12 stations) avec les 14 ressources. Pour `panneau`, préférer relever la durée maximale ou raccourcir la partie de comparaison plutôt que de découper la tâche en trois. Dans tous les cas, dire explicitement que l'objectif « sous 5 minutes » de M2 est abandonné ou modifié.

### 🟡 M6. Le zoom et le déplacement de la carte existent déjà : la parade au risque de la carte est vide, et des touches changent sans que ce soit dit - Gravité : majeur
* **Relecteur :** `egm-zoom-out` B (M5)
* **Passages :** lignes 461, 534, 1282, 1297 ; ADR 0015, ligne 29
* **Écart :**
  - Le client a déjà le zoom, le déplacement et le recentrage : `zoom`, `pan` et `center_on` dans `src/fourx/clients/map_view.py`, les touches `z` / `x` et les flèches dans `textual_app.py`, la molette et le glisser dans `frames.py` (vérifié par le synthétiseur).
  - Le document les présente comme nouveaux (lignes 461 et 1282), et en fait la parade au risque « carte illisible » (ligne 534). Ce risque reste donc sans parade réelle.
  - Le tableau des touches remplace `z` / `x` par `+` / `-` (ligne 1297) sans signaler qu'il change des touches existantes.
* **Raison et recommandation :** écrire que le zoom et le déplacement sont réutilisés tels quels ; garder `z` / `x` ou justifier le changement ; donner une vraie parade à la lisibilité de 60 systèmes, par exemple un critère de lisibilité explicite pour la validation sur maquette prévue à la ligne 461. Corriger la conséquence correspondante de l'ADR 0015.

### 🟡 M7. Frais, trois durées, expiration, plafond et remise en vente du transporteur : la mécanique d'EVE copiée en entier - Gravité : majeur
* **Relecteurs :** `egm-zoom-out` A (constat 7, majeur) et B (N1, mineur) ; le synthétiseur retient majeur, la gravité la plus haute
* **Passages :** lignes 351-354, 436, 654-664 (alternatives T et U), 838-839, 1304
* **Écart :**
  - Les frais sont justifiés par « rien ne freine les changements de prix incessants » (ligne 657). Ce risque n'existe pas avec un joueur, 4 transporteurs, et une mise en file bornée par le budget d'actions.
  - Frais, trois durées au choix, expiration et plafond de 50 ordres se cumulent. Les trois durées (ligne 353) et les règles de remise en vente du transporteur (95 %, 2 % plus bas, au plus deux fois, ligne 436) servent surtout à faire jouer l'expiration et l'annulation pour l'ADR 0014.
  - Chaque réglage ajoute une valeur à équilibrer et à tester, plus `UNKNOWN_DURATION` et la touche `o`.
* **Raison et recommandation :** une seule durée d'ordre (`order_durations` à un élément). Frais nuls par défaut, ou retirés, l'alternative T étant à revoir après la partie d'essai. Garder `max_open_orders`, qui borne l'état. Réduire la politique du transporteur à : vendre ce qui s'exécute, sinon mettre en file et laisser expirer. Cela suffit à faire jouer l'expiration.

### 🟡 M8. L'alternative A et deux risques d'origine sont contredits sans que ce soit dit - Gravité : majeur
* **Relecteur :** `egm-zoom-out` A (constat 2)
* **Passages :** lignes 538-542 (alternative A), 592, 518, 520, 279
* **Écart :**
  - La ligne 592 dit que l'amendement remplace les alternatives D et E. Elle ne dit rien de l'alternative A (« tout le marché dans J1, offres des joueurs et des PNJ comprises »), que l'amendement adopte pourtant. La raison du rejet d'origine (« les offres entre joueurs n'ont de sens qu'avec la fabrication ») n'est ni réfutée ni reprise, et reste vraie : sans fabrication, seuls les stations et le transporteur achètent.
  - Le risque de la ligne 520 (« Les PNJ n'achètent jamais ») devient faux avec le transporteur, et celui de la ligne 518 change de sens.
  - La mesure de la ligne 279 (l'achat-revente rapporte 4 % du minage en médiane) contredit l'existence d'un PNJ dont c'est le seul métier. Rien ne montre que le transporteur gagne de l'argent malgré la taxe de 10 % et les frais.
* **Raison et recommandation :** marquer l'alternative A et les risques des lignes 518 à 520 comme remplacés ou précisés par l'amendement 1, et dire pourquoi la raison du rejet de A ne tient plus. Donner la mesure de la simulation qui montre que le transporteur gagne de l'argent. Sinon, S9 risque de ne jamais voir d'achat de PNJ.

### 🟡 M9. L'objectif 4 perd sa vérification sans que ce soit dit - Gravité : majeur
* **Relecteur :** `egm-zoom-out` B (M6)
* **Passages :** lignes 15, 19, 96-97 (objectif 4), 198-202 (CUJ C), 827, 853-855, 1154-1164
* **Écart :**
  - Le tableau des amendements touche les « objectifs 1 à 3, 5 à 10 et 12 à 23 », pas l'objectif 4, ni le CUJ C (ligne 19). Pourtant, S1 à S10 remplacent S1 à S7 (ligne 15), et aucun ne reprend l'ancien S4, qui vérifiait l'objectif 4 (« un objet ajouté aux seuls réglages s'achète, se transporte et se revend »).
  - L'objectif lui-même est affaibli. Ajouter un objet demande désormais `kind`, `mining_period`, `deposit_stock`, `regen_ticks`, `consumed`, `extracts` et les bornes du stock de départ (ligne 827). Une nouvelle sorte de ressource demande une valeur d'`ItemKind`, un module et une icône. `resources_per_station` est fixé « parmi les 13 minerais et gaz » (ligne 853), et les gisements sont comptés par sorte (ligne 855).
* **Raison et recommandation :** garder un scénario équivalent à l'ancien S4 (par exemple un 14e minerai ajouté aux seuls réglages), ou marquer l'objectif 4 et le CUJ C « (amendement 1, précisé) » en disant ce qui demande désormais du code.

### 🟡 M10. La mesure de l'objectif 9 a trois définitions, et la limite de J1 sur les stocks pleins est gardée à côté sans le dire - Gravité : majeur
* **Relecteurs :** `egm-zoom-out` B (M7, majeur) et A (constat 12, partie, mineur) ; le synthétiseur retient majeur, parce qu'un test protégé en dépend
* **Passages :** lignes 116, 288, 491, 527, 1180, 1187
* **Écart :**
  - La même limite de 25 % vise tour à tour une file « vide » (ligne 116), une file « sans vente » (lignes 288 et 1180) et une file « pleine » (lignes 527 et 1187).
  - La limite de J1 sur les stocks pleins (ligne 491) est en plus gardée dans la mesure avant fusion (ligne 1187), sans que l'amendement dise si elle reste un contrôle obligatoire.
  - Le test protégé `tests/economie/test_prix.py` (ligne 1180) sera écrit à partir de ces définitions.
* **Raison et recommandation :** une seule définition, par exemple « couple station-objet échangé sans exécution plus de 25 % du temps ». Dire explicitement si la limite de J1 sur les stocks pleins est gardée ou retirée. Aligner les lignes 116, 288, 527, 1180 et 1187.

### 🟢 N1. L'état des ADR 0015 à 0017 n'est pas le même selon les passages - Gravité : mineur
* **Relecteurs :** `egm-zoom-out` A (constat 11) et B (N5, partie)
* **Passages :** lignes 9, 507-509, 1135-1138
* **Écart :** l'en-tête dit les ADR 0014 à 0017 « proposées », et les quatre fichiers existent. Le point 9 dit 0015 à 0017 « à rédiger », et le point 8 bis ne dit « déjà rédigée » que de 0014.
* **Raison et recommandation :** aligner les trois passages.

### 🟢 N2. Deux autres incohérences internes - Gravité : mineur
* **Relecteur :** `egm-zoom-out` B (N5, partie)
* **Passages :** lignes 320-323 et 880-883 ; ligne 1162
* **Écart :** le point 3 précisé annonce « trois tables nouvelles », dont « l'état de stockage » ; les interfaces n'en créent que deux (`OpenOrder`, `Hangar`), plus un champ `Actor.withdraw_only`. Dans la liste des scénarios, S10 est placé entre S7 et S8.
* **Raison et recommandation :** écrire « deux tables nouvelles et un champ d'acteur » ; remettre les scénarios dans l'ordre de leurs numéros.

### 🟢 N3. L'exception à « une station ne vend que ce qu'on lui a livré » est décrite deux fois, différemment - Gravité : mineur
* **Relecteur :** `egm-zoom-out` A (constat 12, partie)
* **Passages :** lignes 90, 139, 290
* **Écart :** l'objectif 18 (ligne 139) présente les modules comme « l'exception écrite ». L'objectif 2 précisé (ligne 90) et le stock de départ (ligne 290) en font tout le stock de départ, ressources comprises.
* **Raison et recommandation :** une seule phrase, à un seul endroit, à laquelle les autres renvoient.

### 🟢 N4. Deux registres d'icônes - Gravité : mineur
* **Relecteur :** `egm-zoom-out` A (constat 8)
* **Passages :** lignes 477, 945, 1270-1280
* **Écart :** la ligne 477 dit que le registre « s'étend des grandeurs aux sortes de choses, dans le même module ». Les interfaces créent pourtant `clients/icons.py` (`icons.THINGS`), à côté de `src/fourx/clients/units.py`, qui porte déjà `ICONES`, `SYMBOLES_SIMPLES` et `choisir_symboles` (vérifié par le synthétiseur). Cela donne deux registres, et deux endroits où l'option `--symboles-simples` s'applique.
* **Raison et recommandation :** étendre les tables de `units.py`, ou dire que `icons.py` les reprend et les remplace. Mettre les lignes 477 et 1270 d'accord.

### 🟢 N5. `layout.SCREENS` refait la mise en page de Textual - Gravité : mineur
* **Relecteurs :** `egm-zoom-out` A (constat 9) et B (N2)
* **Passages :** lignes 147-148 (objectif 22), 470-471, 479, 944, 1269
* **Écart :** le client place déjà ses cadres par `compose` et la feuille de style Textual (`feuille_de_style`, `textual_app.py`). Une table maison (colonne, rang, largeur, hauteur), vérifiée par un test qui n'éprouve que cette abstraction, double ce que le framework fournit. La « place pour les services à venir » (ligne 471) et la « sorte nouvelle (pirates…) » (ligne 470) préparent des besoins futurs.
* **Raison et recommandation :** un widget par cadre, placé par la feuille de style. Ramener la vérification de l'objectif 22 à la revue du code.

### 🟢 N6. `Holder` double `ActorKind` - Gravité : mineur
* **Relecteur :** `egm-zoom-out` B (N3)
* **Passages :** lignes 905, 923
* **Écart :** `Holder` reprend `HUMAN`, `AI_PLAYER` et `NPC`, et y ajoute `STATION`. C'est un second type à garder aligné sur le type d'acteur.
* **Raison et recommandation :** employer le type d'acteur existant, avec une valeur absente pour la station, ou dire pourquoi un type à part est préférable.

### 🟢 N7. `core/market/` découpé trop finement - Gravité : mineur
* **Relecteur :** `egm-zoom-out` B (N4)
* **Passages :** lignes 360, 1213-1222
* **Écart :** `fees.py` ne fera qu'appeler `order_fee`, déjà dans `schema/market.py` (ligne 869). Un fichier par mécanique produit des fichiers d'une ligne.
* **Raison et recommandation :** fusionner les fichiers trop minces (par exemple les frais dans `matching.py`), et garder l'objectif 22 au niveau des fonctions plutôt que des fichiers.

### 🟢 N8. Vocabulaire flottant : « marchand », « transporteur », « teneur de marché » - Gravité : mineur
* **Relecteur :** `egm-zoom-out` A (constat 10)
* **Passages :** lignes 48, 149, 241, 436, 696
* **Écart :** la ligne 48 et l'objectif 23 parlent d'un « PNJ marchand » ; le schéma (ligne 241) et le point 6 disent « transporteur » (`hauler`) ; l'alternative AA rejette un « teneur de marché ». Le glossaire distingue déjà les métiers « transporteur » et « marchand » (M4).
* **Raison et recommandation :** n'employer que « transporteur » dans l'amendement.

### 🟢 N9. Des raisons de rejet réduites à la décision du propriétaire - Gravité : mineur
* **Relecteur :** `egm-zoom-out` B (N6) ; rejoint M1
* **Passages :** lignes 598, 604, 616, 622, 634, 640, 646, 658, 670, 682, 688, 734
* **Écart :** la décision du propriétaire fait foi. Mais sans motif rattaché aux constats de la partie d'essai, ces alternatives ne pourront pas être réexaminées utilement si la prochaine partie d'essai échoue.
* **Raison et recommandation :** ajouter à chaque alternative une phrase de motif, à côté de la décision datée.

---

## À retenir pour le propriétaire

- **Le point central (M1) :** les constats du 2026-12-09 portent sur la présentation. Selon les deux instances, ce qui y répond, ce sont les files d'ordres, l'écran de station, la barre des actions et le transporteur. Le reste peut attendre une seconde étape. Elles recommandent de remettre une partie d'essai plus tôt.
- **Les trois retraits les plus rentables :** le loyer avec le retrait seulement (M2), les modules (M3) et l'amarrage dans le noyau (M4). Chacun a été choisi par le propriétaire le 2026-12-10. Les relecteurs ne contestent pas ces décisions : ils relèvent qu'aucune ne montre que le mécanisme est nécessaire au critère de sortie.
- **Les écarts à corriger quel que soit le périmètre :** M6 (zoom existant), M8 (alternative A et risques), M9 (objectif 4), M10 (définition de l'objectif 9), et les mineurs N1 à N3.
