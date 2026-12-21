# La charte de l'interface

- **Ce qu'elle fixe :** la présentation du client (disposition, cadres, onglets, couleurs, icônes, textes, touches, souris, aide). Elle fait foi pour la présentation depuis l'[ADR 0018](../adr/0018-circuit-allege-de-l-interface.md).
- **Ce qu'elle ne fixe pas :** ce que le joueur peut faire et savoir, le protocole et l'observation. Ils restent dans les documents de niveau 2.
- **Ce qu'elle remplace :** le point 7 ter du [niveau 2 de M1](../designs/niveau-2-m1-noyau.md) et le point 7 du [niveau 2 de J1](../designs/niveau-2-j1-commerce.md), pour leurs phrases sur la présentation, et les maquettes de `docs/designs/maquettes/`. Ils deviennent de l'historique.
- **Comment elle change :** chaque changement d'interface la met à jour dans sa pull request, par le circuit allégé. Une pull request du circuit complet qui la modifie le dit en tête de sa description.
- **Où est le détail :** le code du client et ses tests, cités dans chaque section : les cotes des cadres, les valeurs des couleurs, l'algorithme de la disposition de la carte. Cette charte dit ce que chaque élément signifie, et où il sert.

Première version, du 2026-12-21 : elle décrit l'interface telle qu'elle est sur `main`, sans rien changer. Les écarts aux principes sont listés à la fin. Les changements d'interface qui suivent les corrigeront.

## 1. Les principes

1. **Une icône plutôt qu'un mot,** quand l'icône est dans la table de la section 3.
2. **Des textes courts.** Une ligne dit une chose. Un libellé qui se répète d'un écran à l'autre devient une icône.
3. **Rien ne se lit à la couleur seule.** Une icône, une lettre ou un mot accompagne toujours la couleur. Exemple : le côté d'un ordre est en couleur, et aussi écrit.
4. **Une touche a un seul sens dans tout le jeu.** La section 4 donne le sens de chaque touche.
5. **La zone active est toujours visible :** le cadre qui reçoit les touches, et la ligne choisie dans ce cadre.
6. **Le clavier suffit à tout faire, et la souris sert partout.**
7. **Une couleur garde un seul sens partout** (section 2).

## 2. La palette

Seize couleurs, une par rôle, rendues en couleurs 24 bits (et non les seize couleurs ANSI du terminal), au style rétro 8 bits de l'[ADR 0006](../adr/0006-client-retro-8-bits.md). Les valeurs sont dans `src/fourx/clients/palette.py`, qui fait foi.

| Rôle | Valeur | Sens |
| :-- | :-- | :-- |
| `fond` | `#0B0E1A` | fond de l'écran, de la carte, des barres ; texte sur une étiquette colorée |
| `cadre` | `#121830` | fond des cadres, de l'aide et des bulles |
| `cadre_clair` | `#1B2444` | ligne choisie ; fond sous la courbe choisie de l'analyse |
| `ombre` | `#000000` | ombre de l'aide |
| `trait` | `#2B3557` | bord des cadres ordinaires (décoratif : les cadres se distinguent aussi par leur fond) |
| `trait_faible` | `#5E6A99` | liens lointains de la carte, en pointillé ; partie à faire d'une barre |
| `trait_fort` | `#7B89C2` | liens de la carte à portée, en trait plein ; courbes secondaires |
| `texte_attenue` | `#8B97C3` | libellés, système lointain, onglet fermé, ce qui est secondaire |
| `texte` | `#E8ECF8` | valeurs, système à portée |
| `accent` | `#3FD0E0` | touches, onglet ouvert, cadre où l'on agit, ligne choisie (▸), partie faite d'une barre, message d'aide |
| `ore_a` | `#F2A33A` | le minerai `ore_a` |
| `ore_b` | `#5AA0FF` | le minerai `ore_b` |
| `succes` | `#5BD46A` | on achète : prix d'achat, offres d'achat, vente faite ; réussite, alerte à acquitter |
| `alerte` | `#F0506E` | on vend : prix de vente, offres de vente ; refus, erreur, manque (« pleine », argent insuffisant) |
| `vaisseau` | `#F5E14A` | toi : ton vaisseau, sa route, ton argent, tes ordres en cours de saisie, la puce « NOUVEAU » |
| `station` | `#A98BFF` | stations, système avec station, cadre de la station |

- **Contraste :** `CONTRAST_PAIRS` liste les couples (texte, fond) employés, à 4,5 pour 1 au moins ; `GRAPHIC_PAIRS` les traits, les barres et les courbes, à 3 pour 1 au moins (WCAG 2.1). `tests/clients/test_palette.py` les calcule. Un couple nouveau entre dans l'une des deux listes.
- **Une sorte sans couleur à elle** prend la couleur du texte (`role_objet`), et se reconnaît à son icône.
- **Le monde plus riche** renommera `ore_a` et `ore_b`, avec les gaz. La planche `docs/designs/maquettes/couleurs-j1a1.png` montre déjà les noms prévus (`minerai`, `gaz`). Le renommage passera par le circuit complet, avec cet amendement.

## 3. L'iconographie

Toutes les icônes du jeu viennent de `src/fourx/clients/units.py`, le seul module du client qui en contient. Ce sont des glyphes de la police Nerd Font. L'option `--symboles-simples` les remplace partout par un symbole ordinaire. Un glyphe peut déborder sur la case suivante : il est suivi d'une espace là où il précède du texte. Une grandeur s'écrit : l'icône, deux espaces, la valeur.

### Les grandeurs

| Nom | Glyphe | Symbole simple | Sens | Où |
| :-- | :-- | :-- | :-- | :-- |
| `argent` | U+EDE8 | `¤` | une somme ; en `vaisseau` | barre d'état (solde), bulle, fenêtre d'analyse |
| `distance` | U+EDA6 | `↦` | un trajet en sauts | bulle de la carte, « Stations, de la plus proche », destinations |
| `durée` | U+F017 | `◔` | une durée en heures et minutes | bulle de la carte, « En cours », aide |
| `volume` | U+F1B2 | `◫` | un volume (soute, hangar) | soute, hangar, bulle d'un objet |
| `poids` | U+EE94 | `▼` | une masse | défini, pas encore employé |

### Les choses

| Nom | Glyphe | Symbole simple | Sens | Où |
| :-- | :-- | :-- | :-- | :-- |
| `système` | U+25C6 `◆` | `◆` | un système ; sa couleur dit son état (avec station, à portée, lointain) | carte, légende |
| `vaisseau` | U+F0463 | `▲` | ton vaisseau, en `vaisseau` | carte (à gauche du losange de son système, ou sur son lien en route), légende |
| `station` | U+F0471 | `⌂` | une station, en `station` | cadre du système, bulle de la carte, onglet 3, titre du cadre « Station » |
| `gisement` | U+F0629 | `∴` | un gisement, dans la couleur de son minerai | cadre du système, bulle de la carte |

### Les marques

Des caractères ordinaires, les mêmes avec ou sans `--symboles-simples`.

| Marque | Sens | Où |
| :-- | :-- | :-- |
| `▸` en `accent` | la ligne choisie | listes : stations, destinations, objets, ordres, hangar, services |
| `◂ 12 ▸` | une valeur qu'on règle avec ← → | quantité, prix, durée d'un ordre ; quantité d'un transfert |
| `█` et `░` | barre de progression : fait en `accent`, à faire en `trait_faible` | saut, minage, remplissage de la soute |
| `▁` à `█` | la quantité échangée, en huitièmes de case | fenêtre d'analyse |
| Braille (U+2800 à U+28FF) | liens et courbes tracés point par point, 2 × 4 points par case ([ADR 0007](../adr/0007-liens-de-la-carte-en-braille.md), [ADR 0012](../adr/0012-courbes-en-braille-et-icones.md)) | carte, fenêtre d'analyse |
| `●` | la couleur d'une station dans l'analyse, suivie de son nom | fenêtre d'analyse |
| ` ✓ ` sur `succes` | une alerte à acquitter (Entrée) | barre d'état, ligne 2 |
| ` i ` sur `accent` | où en est le joueur | barre d'état, ligne 2 |
| `NOUVEAU` en `vaisseau` | une action qui vient de devenir possible | barre des actions |
| `—` | pas de valeur | prix sans offre |

### Les icônes prévues

La planche `couleurs-j1a1.png` montre des icônes qui viendront avec le monde plus riche : gisement de minerai, de gaz, de plasma, et module (ou station qui en vend). Elles entreront dans cette table avec l'amendement qui les introduit.

## 4. Le lexique des touches

Sur un clavier AZERTY, les mêmes touches sans Majuscule marchent aussi : `&` `é` `"` pour les onglets, `:` pour la recherche, `,` pour l'aide à quai. Aucune action ne demande la Majuscule, sauf le pas de 100.

### Partout

| Touche | Action | Où |
| :-- | :-- | :-- |
| `1` `2` `3` | onglets Carte, Marché, Station (l'onglet 3 n'existe qu'à quai) | hors saisie |
| `h` | ouvrir ou fermer l'aide | hors quai |
| `?` | ouvrir ou fermer l'aide | à quai |
| `q` | quitter le jeu, après confirmation ; à quai : quitter le quai et revenir à la carte | hors saisie |
| Entrée | confirmer ; acquitter l'alerte la plus ancienne | saisies ; barre d'état |
| Échap | annuler, fermer | saisies, aide, analyse |
| `p` `a` `r` Espace | pause, accélérer, ralentir, avancer jusqu'à la prochaine alerte | mode développement |

### Par écran

| Écran | Touches |
| :-- | :-- |
| Aide | ↑ ↓ défiler ; Entrée, Échap, `h` (ou `?` à quai) fermer ; `q` fermer et demander de quitter |
| Carte | Entrée s'amarrer à la station du système ; Tab station suivante ; `d` aller à… ; `m` miner ; `z` `x` zoom avant, arrière ; `c` recentrer sur le vaisseau ; flèches déplacer la vue |
| Liste des destinations | ↑ ↓ choisir ; Entrée y aller ; Échap annuler |
| Minage | Entrée confirmer ; sans gisement ici : `a` `b` choisir le minerai ; Échap annuler |
| Marché de loin | ↑ ↓ station ; `/` chercher un objet ; `d` aller à la station choisie ; `g` analyse |
| Recherche d'un objet | lettres ; Retour arrière effacer ; ↑ ↓ objet ; Entrée, Échap fermer |
| Station | `m` service Marché ; `h` service Hangar et soute |
| Service Marché | ↑ ↓ objet, ou ordre quand « Tes ordres ici » est choisi ; Tab acheter, vendre, puis « Tes ordres ici » ; ← → quantité (1 ; 100 avec Majuscule) ; Page préc., Page suiv. prix limite ; `o` durée ; Entrée placer l'ordre ; Échap effacer ; `x` annuler l'ordre choisi ; `c` charger ce qu'un achat vient de livrer ; `/` chercher ; `g` analyse |
| Service Hangar et soute | ↑ ↓ objet ; ← → quantité (1 ; 100 avec Majuscule) ; Fin tout ; Tab charger ou décharger ; Entrée transférer |
| Fenêtre d'analyse | ↑ ↓ station ; ← → période ; `o` outils ; Échap fermer |

La barre des actions, en bas de l'écran, montre à chaque instant les touches possibles et ce qu'elles font. Une touche sans effet affiche, sur la ligne 2 de la barre d'état, « sans effet ici : les touches utiles sont en bas de l'écran ».

### La souris

- **Carte :** la molette zoome autour du pointeur ; glisser déplace la vue ; le survol d'un système ouvre sa bulle ; un clic sur un système ouvre la liste des destinations sur sa ligne.
- **Marché :** le survol du nom d'un objet ouvre sa bulle.

## 5. Les écrans

La taille minimale est de 120 colonnes × 36 lignes. En dessous, seul un message s'affiche (« Agrandis la fenêtre… »), et seule `q` agit. Au-delà, les cadres extensibles grandissent.

Chaque écran est une liste de cadres. Leurs places sont dans `layout.SCREENS` (`src/fourx/clients/layout.py`), qui fait foi pour les cotes. Ajouter, retirer ou déplacer un cadre ne demande de changer que cette liste. Un cadre ne lit que le modèle du client.

### Autour de chaque écran

- **Barre d'état** (2 lignes, en haut) :
  - ligne 1 : les onglets ouverts (l'onglet ouvert en `fond` sur `accent`), puis, à droite, le solde, et en mode développement la vitesse demandée ;
  - ligne 2 : le message d'aide d'une touche ; sinon l'alerte la plus ancienne et son âge ; sinon où en est le joueur (« En cours »).
- **Barre des actions** (2 lignes, en bas) : chaque touche sur fond `accent`, puis ce qu'elle fait.
- **Aide** (90 × 28, centrée, avec une ombre) : « Comment jouer ». Elle s'ouvre au lancement de chaque partie.
- **Bulle** (40 × 7 au plus, deux cases à droite et en dessous du pointeur ; à gauche ou au-dessus près des bords).
- **Bandeau de l'essai :** seulement avec `make essai`, le nom de la situation et ce qu'il faut essayer.

### Les écrans et leurs cadres

| Écran | Cadres, avec leur titre |
| :-- | :-- |
| Carte (onglet 1) | la carte (« Carte » : en-tête, canevas, légende) ; le cadre du système (ce que contient le système du vaisseau, une ligne et une icône par chose, avec ce qu'on peut y faire) ; « Stations, de la plus proche » (qui devient « Destinations » quand la liste est ouverte) |
| Marché de loin (onglet 2) | le titre de l'écran ; « Objets » ; « Les stations » qui échangent l'objet choisi ; « Carnet » de la station choisie ; « Si tu y vas » |
| Station, service Marché (onglet 3) | « Station » (services, résumé du hangar et des ordres) ; le titre de l'écran ; « Objets » ; « Carnet » ; « Tes ordres ici » ; « Nouvel ordre » |
| Station, service Hangar et soute (onglet 3) | « Station » ; le titre de l'écran ; « Ton hangar à … » ; « Transférer » ; « Ta soute » |
| Fenêtre d'analyse | par-dessus le marché : les courbes des prix et les quantités, par station |

Les cadres « En cours », « Vaisseau » et « Historique » existent, mais ne sont placés sur aucun écran.

**Bordures :** `trait` pour un cadre ordinaire. Une couleur pour les cadres qui ont un rôle : `station` pour « Station » ; `accent` pour « Carnet » et le cadre du système ; `vaisseau` pour « Nouvel ordre » et « Transférer », où le joueur prépare une action.

### La carte

- **Les systèmes :** un losange d'une case, sans nom ni numéro. Il est en `station` s'il a une station, en `texte` à portée, en `texte_attenue` au loin, et en `fond` sur `accent` sous le pointeur. La portée est le système du vaisseau et ses voisins.
- **Le vaisseau :** à gauche du losange de son système ; en route, sur son lien.
- **Les liens :** en Braille, pleins en `trait_fort` à portée, pointillés en `trait_faible` au loin. La route du vaisseau est en `vaisseau`, seulement ce qui reste à parcourir.
- **En-tête :** le nombre de systèmes, combien sont à portée, le zoom, et les gestes de la souris. **Légende :** les trois états d'un système et le vaisseau.
- **Zoom :** cinq niveaux, de ×1 à ×4.
- **Disposition :** par forces, calculée une fois par partie (`src/fourx/clients/force_layout.py`). Chaque système occupe une boîte réservée (`LARGEUR_BOITE`, `HAUTEUR_BOITE`) ; deux boîtes ne se recouvrent pas. `tests/clients/test_force_layout.py` et les tests de propriétés le vérifient. Tant que le scénario « La disposition de la carte… » de `tests/scenarios/ecrans.feature` existe, il fixe aussi la taille de la boîte : une pull request de scénarios le retire (ADR 0018, transition).

### Les textes

- **Durées :** en heures et minutes (« 1 h 20 min »), jamais en ticks ; une durée d'ordre en jours (« 3 jours »).
- **Nombres :** groupés par milliers avec une espace (« 48 200 ») ; les prix avec deux décimales et une virgule (« 8,10 »).
- **Tutoiement :** le jeu s'adresse au joueur par « tu ».
- **Langue :** le vocabulaire du [glossaire](../glossaire.md). Les noms des systèmes, des stations et des objets viennent de l'observation.

### Les captures

Chaque écran aura une capture de référence en SVG, dans `docs/interface/captures/`. Un test de `tests/clients/` les produit : il lance l'application sur une partie préparée et enregistre l'écran (`save_screenshot` de Textual). Elles arriveront avec la première pull request d'interface qui change un écran.

## 6. Les situations d'essai

Les situations d'essai sont dans `src/fourx/tools/essai.py`, et se lancent avec `make essai NOM=<situation>`. Le tableau du point 9 bis du [niveau 2 de J1](../designs/niveau-2-j1-commerce.md) liste celles qui existent déjà. Ce tableau-ci liste celles qu'ajoutent les changements d'interface.

| Situation | Ce qu'elle prépare | Ajoutée par |
| :-- | :-- | :-- |
| (aucune pour l'instant) | | |

## 7. Les écarts connus

Ce que l'interface de `main` ne respecte pas encore. La session de test du 2026-12-19 et l'essai du 2026-12-20 les ont relevés. Chacun se corrige par un changement d'interface, qui le retire de cette liste.

- **Une touche, plusieurs sens (principe 4) :**
  - Tab : station suivante sur la carte ; acheter, vendre, « Tes ordres ici » au marché ; charger ou décharger au hangar ;
  - `h` : l'aide hors quai, le service Hangar à quai ; l'aide à quai est alors `?` ;
  - `m` : miner sur la carte, le service Marché à quai ;
  - `c` : recentrer la carte, charger une livraison au marché ;
  - `x` : zoom arrière sur la carte, annuler un ordre au marché ;
  - `o` : la durée d'un ordre au marché, les outils dans l'analyse.
- **La zone active (principe 5) :** au service Marché, rien ne montre clairement quel cadre reçoit ↑ ↓ (« Objets » ou « Tes ordres ici ») ; on ne choisit pas le cadre directement.
- **Des textes longs (principes 1 et 2) :** la barre des actions et certains cadres du marché écrivent en mots ce qu'une icône dirait.
- **La taille des cadres :** « Nouvel ordre » prend beaucoup de place ; les ordres placés sur le marché sont à l'étroit.
