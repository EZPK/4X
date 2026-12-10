# Test de compréhension (étape 6) : amendement 1 de J1

**Cible :** `docs/designs/niveau-2-j1-commerce.md` (FeatureRange : lignes 1-735 ; DetailedRange : lignes 736-1338), document de travail du 2026-12-10, non commité.
**Relecteur :** `egm-comprehension`, sans contexte. Liste de lecture : `CLAUDE.md`, `docs/glossaire.md`, `docs/feuille-de-route.md`, `.github/chemins-proteges.txt`.

**What this proposes**

L'amendement 1 répond à la partie d'essai du 2026-12-09, où le critère de sortie de J1 n'a pas été atteint. Il remplace le prix unique de chaque station par un marché à files d'ordres, sur le modèle d'EVE Online. Pour chaque couple (station, objet), il y a une file d'achat et une file de vente. Une exécution se fait au prix de l'ordre déjà en file. La station y participe par une « marche » de 5 blocs de 1 000 unités de chaque côté. Cette marche n'est pas stockée : elle est recalculée à partir du stock, sur la courbe 150 %/50 % de J1. Les joueurs et les PNJ placent des ordres à quai, c'est-à-dire amarrés à la station par `Dock`/`Undock`, une nouvelle mécanique du noyau. Ces ordres ont un prix limite, une durée de 1, 3 ou 7 jours, des frais de mise en file et de l'argent bloqué sur un compte de dépôt (`ESCROW`). Les objets deviennent situés : soute, hangar par station (avec un loyer et un état « retrait seulement » si le loyer n'est pas payé), objets bloqués dans un ordre, module monté. Le monde passe à une soixantaine de systèmes, 14 ressources (minerais, gaz, plasma) et 3 modules d'extraction vendus à partir d'un stock créé avec le monde. Deux politiques de PNJ jouent ces mécaniques, comme l'exige l'ADR 0014 : `scripted_miner` v4 et `hauler` v1. L'écran est refait : carte à losanges avec zoom, écran de station avec ses services, barre des actions avec la puce « NOUVEAU », cadres décrits par une liste. La construction ajoute les paliers 3 bis à 3 quater : documents et ADR 0014 à 0017, puis tests protégés via `compat_j1.py`, puis code. Le code se découpe en observation en deux parties, une grosse PR de règles, le canari, l'écran, puis l'analyse. Une nouvelle partie d'essai vient à la fin.

**How the existing system works, per this document**

J1 (points 1 à 8, livrés par les PR 86 à 90) a introduit une liste d'objets dans `tunables.toml`, limitée aux deux minerais `ore_a`/`ore_b`, avec un prix de base par station. Le prix d'un objet dans une station dépend de son stock, en ligne droite de 150 % à stock nul à 50 % à stock plein. Le calcul vit dans `schema/market.py` (ADR 0013). Les ordres immédiats `Sell`/`Buy` passent dans un ordre tiré au sort par le générateur à clé. Les stations consomment une part de leur stock tous les 200 ticks. La conservation des biens se vérifie objet par objet (ADR 0011). Les PNJ mineurs `scripted_miner` v3 vendent mais n'achètent pas. Le client a un onglet Marché (recherche, comparaison des stations, `ClientModel.trade`), une fenêtre d'analyse construite par le client à partir des stocks, et des icônes d'unités. Une vente crée de l'argent par le compte d'émission ; un achat à une station en détruit.

---

## Constats

Aucun bloqueur. L'ensemble se paraphrase : les concepts nouveaux (file, carnet, marche, bloc, hangar, à quai, module, retrait seulement) sont définis dans le texte, et les parties s'articulent. Les écarts ci-dessous sont des renvois faux, des grandeurs ambiguës et des passages d'origine que l'amendement rend faux sans le dire.

### 1. Major : les vérifications des objectifs amendés visent des scénarios qui ont changé de sens
- **Portée :** objectifs 5, 7 et 12 amendés (l. 100-101, 108-109, 126-127) ; objectif 4 et CUJ C, non amendés (l. 96-97, 198-202) ; liste des nouveaux scénarios (l. 1154-1164).
- **Description :** l'en-tête (l. 15) dit que S1 à S10 remplacent S1 à S7. Les objectifs amendés gardent pourtant les anciens numéros, suivis de « révisé » :
  - l'objectif 5 (comparer les stations) cite « S5 révisé », mais le nouveau S5 est le loyer impayé ; la comparaison de loin est le nouveau S7 ;
  - l'objectif 7 (soute et hangars) cite « S6 révisé », mais le nouveau S6 est le changement de module ;
  - l'objectif 12 (fenêtre d'analyse) cite « S7 révisé », mais l'historique est le nouveau S8.

  L'objectif 4 (ajouter un objet sans toucher au code) n'est pas amendé, et sa vérification, l'ancien S4, n'a plus d'équivalent : le nouveau S4 porte sur l'annulation et l'expiration. Le CUJ C parle encore de « la liste des objets contient les deux minerais ». Avec les sortes d'objets, les gisements tirés par ressource et les stations qui n'échangent que 8 ressources, rien ne dit si l'objectif 4 tient encore, ni comment il est vérifié. Un lecteur ne peut pas relier objectifs et scénarios. Accessoirement, S10 est listé entre S7 et S8.

### 2. Major : la grandeur de l'objectif 9 a trois noms différents, et la fourchette de la destruction n'est pas mise à jour
- **Portée :** objectif 9 amendé (l. 116) ; point 2 précisé (l. 288) ; risques ajoutés (l. 527) ; point 8 quinquies, `test_prix.py` (l. 1180) et « Mesure avant la fusion » (l. 1187) ; tableau du point 8 (l. 487-493).
- **Description :** la même limite de 25 % porte des noms différents selon le passage :
  - « aucune file de station ne reste **vide** » (objectif 9) ;
  - « files [...] restaient **sans vente** » (point 2) ; « une file de station est **sans vente** » (test) ;
  - « une file reste **pleine** » (risque, mesure, avec un remède sur `full_stock`).

  Une file vide (aucun ordre ?), une file sans exécution (sur quelle durée ?) et un stock plein sont trois mesures distinctes. Le point 2 donne « aucune ne dépasse 8 % » quand la mesure dit « une file pleine plus de 25 % » : les deux ne mesurent visiblement pas la même chose. Celui qui écrit `test_prix.py`, un test protégé écrit avant le code, ne sait pas quoi calculer.

  Par ailleurs, la fourchette obligatoire « destruction égale aux taxes et aux achats » (l. 490) n'est pas reprise par le point 8 précisé. Or le point 4 précisé ajoute les frais de mise en file et le loyer aux motifs de destruction. Le point 8 précisé ne parle que des fourchettes « de la page d'accueil ». Lue telle quelle, la règle obligatoire devient fausse dès le premier frais payé.

### 3. Major : le « PNJ marchand » n'est relié explicitement à aucune politique
- **Portée :** Overview (l. 48) ; objectif 23 (l. 149) ; schéma (l. 241) ; point 6 précisé (l. 433-440) ; alternative AA (l. 696-700).
- **Description :** l'Overview et l'objectif 23 annoncent « un prototype de PNJ marchand » qui « place et annule des ordres d'achat et de vente ». Le Technical Plan ne définit que `scripted_miner` v4 et `hauler` v1 (« transporteur »). L'alternative AA rejette un « teneur de marché ». Le glossaire distingue les métiers « transporteur » et « marchand ». Rien ne dit que le « PNJ marchand » est le `hauler`. Un lecteur peut croire qu'une troisième politique manque au plan.

### 4. Major : l'unité et l'assiette des frais de mise en file sont ambiguës
- **Portée :** point 3 précisé, « Argent d'un ordre » (l. 351) ; Interfaces, `order_fee` (l. 869) et phrase d'en-tête (l. 813) ; CUJ B amendé (l. 196) ; `compat_j1.ordre_de_vente` (l. 1167) ; `scripted_miner` v4 (l. 435, 1237).
- **Description :** le Technical Plan dit « au moins 1 centième ». Les Interfaces disent « au moins 1 », et posent que « les montants sont en unités d'argent entières ». La valeur de l'ordre (quantité × prix limite) est en centièmes : le lecteur ne sait pas si `order_fee` rend des centièmes ou des unités, ni quel est le minimum réel.

  Le texte dit aussi que les frais sont « payés à la mise en file ». Il ne dit pas s'ils s'appliquent à un ordre exécuté en entier tout de suite, qui n'entre jamais dans la file. Il ne dit pas non plus si `OrderPlaced` est alors émis. Comme l'assiette est le prix limite et non le prix d'exécution, un vendeur qui fixe sa limite à 1 (ce que fait `compat_j1`, et ce que fait en pratique le mineur v4 qui « écoule toute sa soute ») ne paie presque rien. Un acheteur à limite haute paie beaucoup. Le lecteur ne peut pas savoir si c'est voulu.

### 5. Major : rien ne dit s'il existe un carnet pour un objet qu'une station n'échange pas
- **Portée :** point 2 bis (l. 294) ; point 5 ter (l. 412) ; `Station.trades` (l. 878) ; refus de `PlaceOrder` (l. 358, 916, 1233) ; `market.books_for` (l. 946) ; alternative AA (l. 699).
- **Description :** chaque station n'échange que 8 des 13 minerais et gaz, plus le plasma pour 2 d'entre elles et des modules pour certaines. Aucune ne rachète de module. Le Technical Plan ne dit pas si un acteur peut placer un ordre sur un objet que la station n'échange pas : aucun refus du type « objet non échangé ici » ne figure dans la liste. Seule l'alternative AA le laisse supposer (« sur un objet que sa station n'échange pas, personne ne lui vend »). La question décide, entre autres :
  - où un joueur peut revendre son ancien module ;
  - ce que montre `books_for` (« chaque station qui a un carnet ») ;
  - ce qu'est une « file de station » à l'objectif 9.

### 6. Major : les codes de refus de l'amarrage se recouvrent sans règle d'emploi
- **Portée :** refus ajoutés (l. 916) ; S10 (l. 1162) ; contrôles de `PlaceOrder` (l. 1233).
- **Description :** `NOT_DOCKED` est ajouté, et `NOT_AT_STATION` est redéfini comme « pas amarré à une station ». S10 attend `NOT_AT_STATION` hors quai. L'emploi de `NOT_DOCKED` n'est jamais donné (`Undock` d'un vaisseau libre ? `CancelOrder` ?). La différence entre `UNKNOWN_STATION`, `STATION_NOT_HERE` et `NOT_AT_ORDER_STATION` n'est pas donnée non plus, ni l'ordre des contrôles de `Dock`, `Undock`, `Transfer`, `FitModule` et `CancelOrder` (seul celui de `PlaceOrder` est fixé). Les tests protégés sont écrits avant le code et vérifient des codes précis : l'auteur des scénarios ne peut pas choisir.

### 7. Major : « créé avec le monde » ne couvre pas les modules créés avec un personnage
- **Portée :** point 4 précisé (l. 370) ; point 5 ter (l. 411) ; `CreateCharacter.module_id` (l. 897) ; ADR 0016.
- **Description :** la formule de conservation compte les modules montés dans « créé avec le monde ». Or le module d'un vaisseau arrive avec `CreateCharacter`, un ordre d'administration. C'est vrai pour le joueur, et pour les PNJ que `creer_pnj` crée après la génération du monde. Le texte ne dit pas que ces créations entrent dans le terme « créé avec le monde ». Il ne dit pas non plus comment `tools/invariants.py` les compte : par un événement, ou par lecture de l'ordre. Le vérificateur d'invariants risque de signaler une violation, ou bien le terme est mal nommé.

### 8. Major : des passages d'origine que l'amendement contredit ne sont pas marqués
- **Portée :** alternative A (l. 538-542) ; note des alternatives (l. 592) ; risques d'origine (l. 519-520) ; point 7 d'origine, « raison du prix » (l. 449) ; 8 ter, liste des corrections du glossaire (l. 1148).
- **Description :**
  - La note de la l. 592 dit que seules les alternatives D et E sont remplacées. L'alternative A, rejetée, est pourtant ce que l'amendement adopte : les offres des joueurs et des PNJ entrent dans J1. Le lecteur lit qu'elle est rejetée, sans renvoi vers l'alternative K ni vers l'ADR 0017.
  - Les risques « Les PNJ n'achètent jamais » et « Acheter quand une station est pleine, attendre, puis y revendre » ne sont plus vrais (le `hauler` achète), mais ne sont pas marqués.
  - Le sort de la « raison du prix » (« plus haut que d'habitude ici ») n'est pas dit. Le texte ne dit pas non plus quel prix est affiché pour un objet qui n'a encore jamais été échangé, puisque le prix affiché devient « la dernière exécution ».
  - Au 8 ter, les corrections du glossaire omettent des entrées que l'amendement rend fausses : vente, achat (`Sell`/`Buy`/`Sale`/`Purchase` disparaissent, `STOCK_TOO_LOW` aussi), onglet Marché (`offers`, `trade`), historique des prix (`delivered` devient `volume`), réglages publics (`mining_rate` disparaît), motif, destruction, écart entre la destruction et les taxes, référence scriptée (v4), calcul du prix, gisement (`deposit_stock` et `regen_ticks` passent par objet). Or le glossaire est sur la liste de lecture obligatoire de l'agent de code.

### 9. Nit : le prix d'un bloc est décrit sans l'unité, et le bloc partiel est absent
- **Portée :** point 2 bis (l. 296-297) ; `station_asks`/`station_bids` (l. 864-865) ; `tests/schema/test_market.py` (l. 1251).
- **Description :** le texte dit « coût de la tranche ÷ 1 000 ». Les Interfaces disent « × 100 ÷ quantité », en centièmes. Le texte dit « moins de blocs si le stock est faible », mais les tests attendent « un bloc partiel ». Le lecteur doit croiser les deux passages pour comprendre.

### 10. Nit : le « rang de départage » n'est pas défini
- **Portée :** objectif 8 amendé (l. 112) ; point 3 précisé (l. 321, 346) ; `matching.py` (l. 1217) ; `OpenOrder.rank` (l. 881).
- **Description :** on comprend qu'il vient du tirage à clé du tick, mais aucune phrase ne dit ce qu'il vaut : la position dans le tirage ? la valeur tirée ?

### 11. Nit : le statut des ADR 0015 à 0017 se contredit
- **Portée :** en-tête (l. 9) ; point 9 (l. 507-509) ; 8 bis (l. 1136-1138).
- **Description :** l'en-tête les donne « proposées », avec des liens vers des fichiers qui existent. Le point 9 les dit « à rédiger ».

### 12. Nit : petites incohérences de formulation
- **Objectif 3 amendé (l. 94) :** « son prix de vente reste au-dessus de son prix d'achat » ; le point 2 bis (l. 299) dit « au moins égal », et égal au-delà du stock plein.
- **Coefficient (l. 259, 878) :** il est dit « par ressource » au point 1, mais `Station.coefficients_bp` en a « un par objet », et `module_ask` reçoit un `coef_bp`. Les modules ont-ils donc un coefficient ?
- **`rent_per_volume_bp` (l. 842) :** le suffixe `_bp` désigne ailleurs des dix-millièmes, alors que ce réglage est en centièmes d'unité.
- **Amarrage et transferts dans le tick (l. 1224-1231) :** le texte ne dit pas dans quelle `Phase` (M1) ils se placent.
- **Ordres de vente et loyer (l. 399) :** rien ne dit si les objets bloqués dans un ordre de vente comptent dans le volume soumis au loyer.

### 13. Nit : S9 laisse peu de place à une expiration
- **Portée :** S9 (l. 1164) ; politique `hauler` (l. 436).
- **Description :** S9 exige qu'au moins un ordre expire dans une partie de 30 000 ticks. Les ventes du `hauler` durent un jour, soit 28 800 ticks : il faut donc qu'un ordre soit placé avant le tick 1 200 et ne soit jamais exécuté. Le texte ne dit pas pourquoi 30 000 ticks suffisent. Ce point relève plus de la conception que de la compréhension.

---

**Fichiers lus par le relecteur :** `agents/comprehension.md` (EGM), `CLAUDE.md`, `docs/glossaire.md`, `docs/feuille-de-route.md`, `.github/chemins-proteges.txt`, `docs/designs/niveau-2-j1-commerce.md` (l. 1-1338), `docs/adr/0014-chaque-mecanique-avec-son-pnj.md` et `docs/adr/0016-conservation-des-ordres-et-calculs-du-marche.md`. Pour les ADR 0015 et 0017, seule la ligne de statut a été lue (par recherche) : leur contenu n'a pas été examiné.
