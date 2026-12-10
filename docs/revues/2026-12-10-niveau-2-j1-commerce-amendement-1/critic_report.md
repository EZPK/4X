# Rapport de revue Goldfish : étape 7 (revue critique)

**Cible :** `/home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md`, lignes 1 à 735 (FeatureRange). La revue porte sur l'amendement 1 du 2026-12-10. Le texte d'origine sert de contexte : il n'est signalé que là où l'amendement le contredit sans le dire.

**Lecture préalable des relecteurs :** `/home/ezpk/Projects/4X/CLAUDE.md`, `/home/ezpk/Projects/4X/docs/glossaire.md`, `/home/ezpk/Projects/4X/docs/feuille-de-route.md`, `/home/ezpk/Projects/4X/.github/chemins-proteges.txt`, puis les fichiers liés : les ADR 0005, 0011 à 0017, le niveau 1 (par extraits), les maquettes j1a1, et `/home/ezpk/Projects/4X/docs/termes-interdits.md` et `/home/ezpk/Projects/4X/docs/noms-valides.md` pour le style. Les relecteurs n'ont lu le plan détaillé (lignes 736 et suivantes) que pour vérifier des renvois.

**Bilan : 0 Blocker, 21 Major, 35 Nit.** Le synthétiseur a relu dans la cible les passages qui fondent les constats Major 1 à 15. Aucun terme interdit ni aucun nom propre inventé n'a été relevé.

Trois constats pourraient passer en Blocker si le propriétaire le décide :
- **Major 3 :** tel qu'il est écrit, le contrôle obligatoire de destruction échouera.
- **Major 5 :** l'objectif 4 n'a plus de vérification.
- **Major 2 :** les frais de mise en file s'évitent.

## Statut des relecteurs

| Relecteur | Statut | Constats bruts |
| --- | --- | --- |
| `egm-design` | completed | 9 Major, 3 Nit (le dernier regroupe une dizaine de points) |
| `egm-structural` | completed | 10 Major, 11 Nit |
| `egm-style` | completed | 18 Major, 22 Nit |

Les constats en double ont été fusionnés, ce qui donne 21 Major et 35 Nit. Quand les relecteurs proposaient des sévérités différentes, le synthétiseur a tranché. Le changement est noté dans le constat.

---

## Constats classés (Blocker, puis Major, puis Nit)

### Major 1 : le carnet peut se croiser sans qu'aucun rapprochement ne se déclenche
* **Relecteur :** `egm-design`
* **Portée :** lignes 299-301, 342-347, 404, 188, 435.
* **Problème :**
  - Le rapprochement ne traite que les ordres nouveaux du tick (l. 344-345). Pourtant, la marche des stations se recalcule « chaque fois que le stock change » (l. 301), y compris quand la station consomme.
  - Quand le stock baisse, le prix d'achat de la station monte. Un ordre de vente d'acteur peut rester en file jusqu'à 201 600 ticks (l. 353). Le meilleur achat de la station peut donc passer au-dessus de cet ordre : le carnet est croisé, et rien ne s'exécute.
  - En « retrait seulement » (l. 404), les ordres d'achat de l'acteur restent en tête de la file sans jamais s'exécuter. Le carnet public montre alors une profondeur fausse. Le reste d'un ordre de vente qui passe devant ces ordres entre en file sous eux, donc lui aussi croisé.
  - Le document ne dit pas si un carnet croisé est permis. Il ne dit pas non plus comment « Ce qui va se passer » (l. 188) et le PNJ, qui calcule son prix limite sur le carnet observé (l. 435), en tiennent compte.
* **Recommandation :** écrire une règle. Trois choix possibles :
  - (a) après chaque changement de stock, rapprocher les blocs de la station de la file opposée ;
  - (b) arrêter la marche de la station au prix du meilleur ordre d'acteur opposé ;
  - (c) accepter le croisement, le dire, et ajouter un invariant de test qui en tient compte.

  Pour le retrait seulement : retirer de la vue publique les ordres d'achat bloqués, ou les annuler.

### Major 2 : un prix limite bas évite les frais de mise en file
* **Relecteur :** `egm-design`
* **Portée :** lignes 351, 345, 301, 188, 196, 658. Le plan détaillé s'appuie sur ce cas à la ligne 1167.
* **Problème :**
  - Les frais valent 1 % de « quantité × prix limite » (l. 351), mais l'exécution se fait au prix de l'ordre déjà en file (l. 345).
  - Le côté achat d'une station n'a pas de fond, puisqu'un bloc nouveau apparaît après chaque exécution (l. 301). Une vente au prix limite 1 s'exécute donc en entier et ne paie presque rien. `compat_j1.ordre_de_vente` fait exactement cela (l. 1167).
  - Côté achat, c'est l'inverse : un prix limite de sécurité élevé coûte plus de frais.
  - Les frais annoncés par les CUJ A et B (l. 188, 196) ne pèsent donc que sur les vendeurs naïfs, PNJ compris. La raison de l'alternative T (l. 658) ne vise que les ordres qui restent en file.
* **Recommandation :** ne prendre les frais que sur la partie qui entre en file, au prix limite, au moment où elle y entre. Autre solution : les prendre sur la valeur exécutée, plus la valeur de ce qui reste en file. Revoir ensuite S2, les CUJ A et B, et le calcul de « Ce qui va se passer ».

### Major 3 : les fourchettes obligatoires du point 8 ne tiennent compte ni des frais ni du loyer
* **Relecteurs :** `egm-design`, `egm-structural`, `egm-style`
* **Portée :** ligne 372, contre les lignes 489-490 et 499-502. Voir aussi l'entrée `destruction_tax_gap` du glossaire, et le plan détaillé aux lignes 966 et 1179.
* **Problème :**
  - Le point 4 précisé ajoute les frais de mise en file et le loyer aux motifs de destruction (l. 372). La ligne obligatoire « destruction | égale aux taxes et aux achats de la fenêtre » (l. 490) n'a pas changé, et le point 8 précisé (l. 499-502) n'y touche pas. `destruction_tax_gap`, de fourchette 0 à 0, échouera dès le premier frais payé.
  - Les achats aux stations passent désormais par le séquestre : la grandeur « achats » doit être redéfinie.
  - La borne d'émission « 150 % du plus haut prix de base » (l. 489) ne compte pas le coefficient de station. Seul le plan détaillé le fait (l. 1179).
  - Avec le plasma à 400 contre 10 à 15 pour les minerais (l. 423), cette borne devient plus de vingt fois trop large. Ce garde-fou obligatoire s'affaiblit sans que le texte le dise.
* **Recommandation :** dans le point 8 précisé, écrire « destruction = taxes + frais de mise en file + loyers + achats aux stations », et redéfinir `destruction_tax_gap`. Fixer dans le Technical Plan la nouvelle borne d'émission, coefficient compris. Dire si on accepte la perte de finesse, ou s'il faut une borne par objet.

### Major 4 : le critère de stabilité de l'objectif 9 a trois définitions
* **Relecteurs :** `egm-design`, `egm-structural`, `egm-style`
* **Portée :** lignes 116, 288, 491, 527. Plan détaillé, lignes 1180 et 1187.
* **Problème :**
  - La même mesure est décrite trois fois, de trois façons :
    - l'objectif 9 parle d'une file « vide » (l. 116) ;
    - le point 2 précisé et le test parlent d'une file « sans vente » (l. 288, 1180) ;
    - le risque ajouté parle d'une file « pleine » (l. 527).
  - Une file vide, une file sans exécution et un stock plein sont trois grandeurs différentes.
  - Le compte « 57 sur 98 » porte sur des couples station-objet, pas sur des files.
  - Prise à la lettre, la règle « vide » ne tient pas. Le côté achat d'une station n'est jamais vide. Les modules n'ont pas de côté achat (l. 305), et leur côté vente se vide pour de bon (l. 412).
  - La ligne « stock plein » du tableau (l. 491) n'a été ni gardée ni remplacée explicitement, et le tableau n'a reçu aucune ligne pour le nouveau critère.
* **Recommandation :** choisir une seule mesure et la définir, par exemple « part du temps où un couple station-ressource échangé reste sans exécution : au plus 25 % ». Exclure les modules. L'employer aux lignes 116, 288 et 527. Ajouter au tableau du point 8 une ligne « Ajoutés par l'amendement 1 », et dire ce que devient la ligne « stock plein ».

### Major 5 : les vérifications renvoient aux mauvais scénarios, et l'objectif 4 n'est plus vérifié
* **Relecteurs :** `egm-design`, `egm-structural`, `egm-style` (`egm-style` propose un Blocker)
* **Portée :** lignes 15, 87, 97, 101, 109, 127, 130, 134, 140, et le CUJ C (l. 198-202). Plan détaillé, lignes 1154-1164.
* **Problème :**
  - Les scénarios S1 à S10 de l'amendement ont un autre contenu que S1 à S7 de J1 :
    - l'objectif 5, « S5 révisé », pointe sur le loyer, alors que la consultation de loin est S7 ;
    - l'objectif 7, « S6 révisé », pointe sur `FitModule`, alors que la soute et le hangar sont dans S3 ;
    - l'objectif 12, « S7 révisé », pointe sur la consultation, alors que l'historique est S8 ;
    - l'objectif 1, « S1 révisé », pointe sur la priorité dans la file, pas sur l'effet du stock sur le prix ;
    - les objectifs 13, 15 et 18 disent seulement « scénarios nouveaux ».
  - L'objectif 4 n'est pas amendé. Il renvoie à l'ancien S4, qui est supprimé, et aucun scénario nouveau ne le couvre. Il perd sa vérification sans que le texte le dise.
  - Le CUJ C n'est pas amendé. Sa phrase « la liste contient les deux minerais » contredit les 17 objets.
* **Recommandation :**
  - Citer les bons numéros, sans le mot « révisé » :
    - objectif 5 → S7 ;
    - objectif 7 → S3 (et S4) ;
    - objectif 12 → S8 ;
    - objectif 13 → S1, S2 et S4 ;
    - objectif 15 → S3 et S10 ;
    - objectif 18 → S6.
  - Ajouter un scénario « objet ajouté aux seuls réglages », ou amender l'objectif 4 pour lui donner une autre vérification.
  - Amender le CUJ C.

### Major 6 : dans la conservation, « stock de départ » et « créé avec le monde » se recouvrent
* **Relecteurs :** `egm-design`, `egm-structural`, `egm-style`
* **Portée :** lignes 90, 139, 274, 290, 370, 411. Interfaces, ligne 897.
* **Problème :**
  - La ligne 290 range les stocks de modules des stations dans le « stock de départ ». La ligne 411 range ce même stock dans « créé avec le monde ». La formule de la ligne 370 additionne les deux termes sans les définir : un module peut être compté deux fois.
  - `CreateCharacter` reçoit un `module_id` (l. 897). Le module d'un personnage créé après la génération du monde n'entre dans aucun terme.
  - L'objectif 18 (l. 139) présente les modules comme « l'exception ». L'objectif 2 (l. 90) et la ligne 290 font aussi une exception de tout le stock de départ des ressources.
  - La ligne « stock au départ : 0 » du tableau d'origine (l. 274) est remplacée sans que le texte le dise.
* **Recommandation :**
  - Définir chaque terme une fois. Par exemple, « stock de départ » : les stocks des stations à la génération, modules compris ; « créé avec le monde » : les modules montés sur les vaisseaux.
  - Dire d'où vient le module donné par `CreateCharacter`.
  - Aligner les lignes 90, 139, 290, 370 et 411, ainsi que l'ADR 0016.
  - Déclarer que la ligne 274 est remplacée.

### Major 7 : le transporteur ne joue jamais le déchargement que le test de l'ADR 0014 exige
* **Relecteur :** `egm-design`
* **Portée :** lignes 436, 438, 340, 347, 208, 411.
* **Problème :**
  - À l'arrivée, le transporteur vend toute sa soute, soit tout de suite, soit par un ordre qui reste en file (l. 436). Une annulation rend les objets au hangar (l. 208). « Décharge le reste au hangar (`Transfer`) » n'a donc rien à décharger.
  - `FitModule` dépose l'ancien module au hangar sans passer par `Transfer` (l. 340).
  - Aucun PNJ n'envoie donc de `Transfer` de la soute vers le hangar. Le test de l'ADR 0014 (l. 438) et S9 l'exigent pourtant (« dans les deux sens »).
  - Le texte ne dit pas ce que fait le transporteur pendant qu'une vente attend : il reste à quai, ou il part et revient. Il ne fixe pas non plus son module (« celui de son rôle », l. 411).
* **Recommandation :** donner au transporteur un vrai cas de déchargement. Par exemple, il garde au hangar une partie de sa soute quand le carnet est trop mince, puis la met en vente depuis le hangar. Préciser aussi ce qu'il fait pendant l'attente, et son module.

### Major 8 : le test « au moins un ordre expire » ne peut presque pas réussir
* **Relecteur :** `egm-design`
* **Portée :** lignes 353, 438, 121. Plan détaillé, ligne 1164.
* **Problème :**
  - La durée la plus courte d'un ordre est de 28 800 ticks (l. 353), et S9 joue 30 000 ticks. Pour qu'un ordre expire, il faut qu'il entre en file dans les 1 200 premiers ticks et qu'il ne soit ni exécuté ni annulé.
  - Or un mineur ne vend qu'après environ 2 000 ticks de minage et un trajet. Le transporteur voyage d'abord, et ses ordres d'achat s'exécutent aussitôt.
  - Pour la même raison, aucune expiration ne peut se produire pendant la partie d'essai de 20 000 ticks (l. 121).
* **Recommandation :** allonger S9 au-delà de 28 800 ticks, plus le temps mesuré avant le premier ordre en file. Autre solution : donner aux réglages de test une durée courte. Dire aussi que la partie d'essai ne montre pas l'expiration.

### Major 9 : les carnets publics révèlent où un acteur est amarré, contre l'ADR 0005, sans le dire
* **Relecteurs :** `egm-design` ; `egm-style` pour le type d'acteur
* **Portée :** lignes 104, 388, 390, 500, 382. Interfaces, ligne 881.
* **Problème :**
  - Un ordre ne se place qu'à quai. Chaque niveau du carnet, visible de partout, dit qui y est (l. 388), et `Trade` est public, avec le type d'acteur de chaque côté (l. 500).
  - Un niveau « joueur » qui apparaît à une station révèle donc qu'un humain y est amarré. Avec peu d'humains, cela suffit à l'identifier.
  - La ligne 390 réserve pourtant « la station où il est amarré » à la proximité, comme l'ADR 0005. Le plan détaillé ajoute une fuite : il rend publics l'identifiant, le tick d'arrivée et le rang de chaque `OpenOrder` (l. 881).
  - Le point 5 d'origine assumait par écrit une fuite plus faible (l. 382). Celle-ci n'est ni assumée ni réduite.
  - « Station, joueur ou PNJ » (l. 104, 388) ne suit pas les valeurs de `actor_kind` du glossaire (humain, joueur IA, PNJ).
* **Recommandation :** l'écrire en « conséquence assumée », avec l'accord du propriétaire. Sinon, réduire l'information à « station ou acteur », ou montrer un ordre nouveau après un délai. Revoir la visibilité des champs d'`OpenOrder`. Employer les valeurs de `actor_kind`.

### Major 10 : le PNJ de l'amendement s'appelle tantôt « marchand », tantôt « transporteur »
* **Relecteurs :** `egm-design`, `egm-structural`, `egm-style`
* **Portée :** lignes 48, 116, 149, 602, 615, contre les lignes 241, 436, 440, 696-700. Glossaire, entrée « métier ».
* **Problème :**
  - L'Overview, les objectifs 9 et 23 et les alternatives K et M annoncent un « PNJ marchand ». Le schéma, le point 6 et l'alternative AA livrent `hauler`, le transporteur.
  - Le glossaire distingue trois métiers : mineur, transporteur et marchand. L'alternative AA rejette justement un PNJ de marché.
  - Le lecteur ne sait pas ce que J1 livre.
* **Recommandation :** écrire « transporteur (`hauler`) » partout. Dire une fois, ligne 48, que le prototype de PNJ marchand demandé est le transporteur.

### Major 11 : le point 5 précisé contredit l'ADR 0016 et les interfaces sur la place de la marche des stations
* **Relecteur :** `egm-structural`
* **Portée :** lignes 360, 392, 508. Interfaces, lignes 864-866 et 1216.
* **Problème :**
  - La ligne 392 dit : « La marche des stations et le rapprochement restent dans `core` ».
  - L'ADR 0016 met pourtant dans `schema/market.py` les blocs d'une station, le montant d'une exécution et l'argent bloqué. Les interfaces y placent aussi `station_asks`, `station_bids` et `module_ask`.
  - Le résumé du point 9 (l. 508) ne parle que des frais et du loyer.
* **Recommandation :** corriger la ligne 392 : le calcul des blocs est dans `schema`, et seuls le rapprochement, l'expiration et l'amarrage restent dans `core`. Compléter la ligne 508, et préciser à la ligne 360 que `ladder` applique le calcul de `schema`.

### Major 12 : le point 9 dit « à rédiger » pour des ADR qui existent au statut « proposée »
* **Relecteurs :** `egm-structural`, `egm-style` (`egm-design` propose un Nit)
* **Portée :** lignes 9 et 507-509.
* **Problème :** l'en-tête donne les ADR 0015 à 0017 comme proposées, avec un lien vers chacune, et les fichiers existent. Le point 9 les dit « (à rédiger) ».
* **Recommandation :** écrire « (proposée) » et ajouter les liens.

### Major 13 : le préambule des alternatives décrit mal D et E, et ne dit pas que A est adoptée
* **Relecteurs :** `egm-design`, `egm-structural`, `egm-style`
* **Portée :** ligne 592, contre les lignes 538-542 et 556-566. Tableau des amendements, ligne 19.
* **Problème :**
  - D et E ont été rejetées en J1. Ce que l'amendement remplace, c'est le choix retenu au point 2, le prix tiré du stock.
  - E (« des offres limitées, à plusieurs prix ») n'est pas « un prix unique par station ». Elle ressemble à la marche d'ordres retenue.
  - L'alternative A (tout le marché dans J1) est désormais choisie, et sa raison de rejet ne vaut plus. Rien ne le dit.
  - « La partie d'essai les a jugées » : c'est le propriétaire qui a jugé.
* **Recommandation :** réécrire la ligne 592 :
  - le prix unique du point 2 est remplacé ;
  - A est désormais retenue (ADR 0017, décision du 2026-12-10) ;
  - E est en partie reprise par la marche d'ordres.

  Ajouter « préambule des alternatives » aux passages touchés du tableau.

### Major 14 : les règles de l'amendement interdisent l'ordre des étapes du CUJ E
* **Relecteurs :** `egm-design`, `egm-structural`, `egm-style`
* **Portée :** ligne 213, contre les lignes 133, 170 et 329.
* **Problème :** « il en achète un, s'amarre à cette station et le monte ». Or un ordre ne se place qu'à quai.
* **Recommandation :** « il s'amarre à cette station, en achète un, qui arrive dans son hangar, et le monte (`FitModule`) ».

### Major 15 : l'écran de station « remplace la carte », ou c'est un onglet de plus ?
* **Relecteurs :** `egm-structural`, `egm-style`, `egm-design`
* **Portée :** lignes 143, 462, 468. Texte d'origine, lignes 446 et 449.
* **Problème :**
  - L'objectif 20 et la ligne 462 disent qu'à quai l'écran de station remplace la carte. La ligne 468, tirée des maquettes, décrit trois onglets : 1 Carte, 2 Marché, 3 Station. La carte reste donc accessible.
  - « Deux onglets » (l. 446) n'est pas déclaré remplacé.
  - La raison du prix (l. 449) n'est ni gardée ni remplacée. Or la marque « précisé » exige que tout remplacement soit explicite.
* **Recommandation :**
  - Aligner l'objectif 20 et la ligne 462 sur la ligne 468, par exemple : « à quai, l'onglet 3 s'ouvre ».
  - Déclarer que la ligne 446 est remplacée.
  - Dire si la raison du prix reste, ou si la lecture des files la remplace (objectif 6).

### Major 16 : le mot « ordre » a trois sens, dont un déjà fixé par le glossaire
* **Relecteur :** `egm-style`
* **Portée :** lignes 51, 112, 150, 330, 335, 343-344, 438. Glossaire, entrée `Order`.
* **Problème :**
  - Le glossaire définit l'ordre comme toute entrée qui modifie l'état. La ligne 51 le redéfinit comme une offre d'achat ou de vente.
  - Le mot sert aussi pour une séquence : « dans un ordre tiré par le générateur », l. 344.
  - « Ordre nouveau » désigne un ordre de marché du tick à la ligne 344, et un type d'ordre du protocole aux lignes 150 et 438.
* **Recommandation :** dans le vocabulaire, employer « ordre de marché » pour ce sens, et garder « ordre » seul pour le sens du glossaire. Ligne 344 : « dans une séquence tirée ». Lignes 150 et 438 : « chaque type d'ordre ajouté par l'amendement ». Prévoir l'entrée du glossaire.

### Major 17 : « rencontrer », le verbe clé du rapprochement, n'est jamais défini
* **Relecteur :** `egm-style`
* **Portée :** lignes 37, 129, 188, 335, 345, 404, 712.
* **Problème :** le sujet change d'une phrase à l'autre : un ordre, un prix, une file. Surtout, la condition de prix n'est écrite nulle part : un achat rencontre une vente quand son prix limite est au moins égal au sien.
* **Recommandation :** ajouter au vocabulaire : « Deux ordres opposés se *rencontrent* quand le prix limite de l'achat est supérieur ou égal à celui de la vente. » Employer ensuite une seule forme.

### Major 18 : « marche d'ordres » se confond avec « marché »
* **Relecteur :** `egm-style`
* **Portée :** lignes 131, 234, 286, 292-305, 360, 646, 702-706.
* **Problème :**
  - Un seul accent sépare « marche » de « marché », dans un document sur « le marché des stations ».
  - « La marche des stations » (l. 360) se lit facilement « le marché des stations ».
  - Le terme est employé à l'objectif 14 avant d'être défini, et il manque au vocabulaire, comme « bloc ».
* **Recommandation :** écrire « échelle d'ordres » (traduction de *ladder*, nom des réglages `ladder_*`). L'ajouter au vocabulaire avec « bloc ».

### Major 19 : « compte de dépôt » et « compte » remplacent « séquestre » et « portefeuille », les termes du glossaire
* **Relecteur :** `egm-style`
* **Portée :** lignes 347, 350, 372, 400, 680.
* **Problème :** le glossaire dit « séquestre » pour `ESCROW` et « portefeuille personnel » pour le compte d'un acteur. « Compte de dépôt » fait croire à un compte nouveau. « Si son compte peut payer » (l. 400) ne dit pas si l'argent en séquestre compte pour payer le loyer.
* **Recommandation :** écrire « séquestre » et « portefeuille ». Ligne 400 : « Si son portefeuille couvre le loyer… ».

### Major 20 : des marques sortent de la convention, et des objectifs « précisés » sont en fait réécrits
* **Relecteurs :** `egm-style`, `egm-structural`, `egm-design`
* **Portée :**
  - ligne 50 : « Vocabulaire ajouté par l'amendement 1 » ;
  - ligne 56 : « (précisé) » seul ;
  - ligne 112 : « (amendement 1, précisé : remplace le texte d'origine) » ;
  - ligne 288 : « (précisée par la simulation) » ;
  - lignes 290 et 327 : « (amendement 1, décidé le 2026-12-10) » ;
  - les titres « Amendement 1, précisé » suivis de la même marque en gras (l. 284, 318, 368, 386, 431, 457, 497).
* **Problème :**
  - La ligne 14 définit les seules marques admises, et c'est elle qui décide quelle phrase l'emporte.
  - Les objectifs 1, 3, 8, 9 et 12 « précisés » réécrivent le titre et la vérification, au lieu de compléter le texte à la suite.
  - On ne sait plus si certaines phrases d'origine tiennent encore : « y compris quand la station consomme » (l. 93), « aucun prix au plus bas » (l. 114), « bougies, moyenne mobile… » (l. 124).
* **Recommandation :** ajouter à la ligne 14 une marque « (amendement N, remplacé) », et l'appliquer à ces objectifs. Sinon, n'écrire que le complément. Ramener les autres variantes à la forme standard, en mettant la date dans le texte, et retirer la marque en gras qui répète le titre.

### Major 21 : « production » et « réglage de développement » sont ambigus
* **Relecteur :** `egm-style`
* **Portée :** lignes 172 et 290.
* **Problème :**
  - « Stock de départ de production » et « En production » se lisent aussi comme un stock produit, dans un jeu dont le jalon suivant porte sur la fabrication.
  - « Réglage de développement » n'est pas défini, et se confond avec le mode développement (`--dev`) du glossaire. On ne sait pas si le stock de départ dépend de `--dev`.
* **Recommandation :** écrire « monde en ligne », le terme du glossaire. Ligne 290 : « valeur provisoire, choisie pour les essais ; elle ne dépend pas du mode développement ».

---

### Nit 1 : l'objectif 3 dit « au-dessus », le point 2 bis dit « au moins égal »
* **Relecteurs :** `egm-style` (Major), `egm-structural`, `egm-design`. Classé Nit, car le test de propriétés ne change pas : la taxe couvre l'égalité.
* **Portée :** lignes 94 et 299.
* **Recommandation :** « …reste au moins égal à son prix d'achat ; la taxe et les frais empêchent le gain en cas d'égalité ».

### Nit 2 : « s'annule à tout moment »
* **Relecteurs :** `egm-structural`, `egm-design`
* **Portée :** ligne 129, contre les lignes 170, 329 et 338.
* **Recommandation :** « s'annule à tout moment depuis la station de l'ordre ».

### Nit 3 : le bloc partiel n'est pas défini
* **Relecteur :** `egm-design`
* **Portée :** ligne 296. Plan détaillé, ligne 1251.
* **Problème :** le plasma a un stock de 200 à 400, pour des blocs de 1 000 unités. Lue à la lettre, la règle « moins de blocs si le stock est faible » ne donne aucun bloc de vente.
* **Recommandation :** définir le bloc partiel dans le Technical Plan.

### Nit 4 : la marche des modules ne correspond pas aux interfaces
* **Relecteur :** `egm-structural`
* **Portée :** ligne 305. Interfaces, ligne 866.
* **Problème :** la ligne 305 dit « par une marche du même genre », mais `module_ask` donne un seul bloc, à prix fixe.
* **Recommandation :** « un seul bloc, au prix de base × coefficient ».

### Nit 5 : l'alternative Z, rejetée, ressemble au « retrait seulement » retenu
* **Relecteur :** `egm-style` (Major). Classé Nit, car il ne touche qu'une description d'alternative.
* **Portée :** lignes 404 et 690-694.
* **Recommandation :** préciser ce qui distingue Z (bloquer aussi les ventes, ou annuler les ordres), ou dire ce que le point 5 bis en garde.

### Nit 6 : « l'ADR du point 9 » est ambigu
* **Relecteur :** `egm-style` (Major)
* **Portée :** lignes 392, 411, 416, 440.
* **Recommandation :** citer le numéro : « les fourchettes de l'ADR 0015 », « l'ADR 0016 l'autorise ».

### Nit 7 : des risques d'origine sont dépassés sans que le texte le dise
* **Relecteurs :** `egm-structural`, `egm-style`, `egm-design`
* **Portée :**
  - ligne 520 : « Les PNJ n'achètent jamais » est devenu faux ;
  - ligne 516 : « deux stations » ;
  - ligne 519 : le gain sans transport n'est pas réévalué avec 70 points de base et les frais ;
  - ligne 515 : le risque est repris par la ligne 527 sans que le texte le dise.
* **Recommandation :** le dire dans les risques ajoutés : risque levé, remplacé ou réévalué.

### Nit 8 : la durée de la partie générée a été mesurée sur le portable, sans le marché à files
* **Relecteur :** `egm-design`
* **Portée :** lignes 394, 502, 528. Plan détaillé, ligne 1187.
* **Problème :** la mesure de 7,4 minutes a été faite avant le marché à files. Les 10 niveaux de carnet et le rapprochement n'y sont donc pas, alors que la limite de 10 minutes s'applique à la tâche de CI.
* **Recommandation :** mesurer sur la tâche de CI, et écrire ce qu'on fait au-delà de la limite.

### Nit 9 : le PNJ mineur v4 peut épuiser le stock de modules
* **Relecteur :** `egm-design`
* **Portée :** lignes 435, 412, 533.
* **Problème :** 20 mineurs changent de module dès qu'un autre rapporte 20 % de plus, et l'ancien module n'est jamais revendu. Le CUJ E risque de devenir impossible pendant la partie d'essai.
* **Recommandation :** mesurer l'épuisement sur les 10 graines. Faire revendre l'ancien module, ou limiter les changements.

### Nit 10 : le suffixe de `rent_per_volume_bp` trompe
* **Relecteur :** `egm-design`
* **Portée :** ligne 399.
* **Problème :** ailleurs, `_bp` désigne des points de base (`consumption_bp`, `order_fee_bp`). Ici, il s'agit de centièmes d'argent par unité de volume.
* **Recommandation :** renommer, ou préciser l'unité.

### Nit 11 : le renvoi « Overview, principe 4 » ne correspond à rien dans le niveau 1
* **Relecteur :** `egm-structural`
* **Portée :** ligne 6. Même renvoi dans l'ADR 0014 et à la ligne 1146.
* **Recommandation :** écrire « Goals, objectif 4 ».

### Nit 12 : l'indentation des objectifs 10 et 12 est différente
* **Relecteurs :** `egm-structural`, `egm-style`
* **Portée :** lignes 120-121, 126-128.
* **Problème :** 3 espaces au lieu de 4, et une ligne vide ligne 128.
* **Recommandation :** passer à 4 espaces et retirer la ligne vide.

### Nit 13 : les Open Questions sont en double
* **Relecteur :** `egm-structural`
* **Portée :** lignes 176 et 178.
* **Recommandation :** fondre les deux phrases en une seule.

### Nit 14 : le tableau des amendements n'est pas à jour
* **Relecteurs :** `egm-structural`, `egm-style`
* **Portée :** ligne 19.
* **Recommandation :** remplacer `<date>` « (à faire) » par le dossier réel, `docs/revues/2026-12-10-niveau-2-j1-commerce-amendement-1/`. Ajouter « préambule des alternatives ».

### Nit 15 : les renvois « point N » sont ambigus
* **Relecteurs :** `egm-style`, `egm-structural`
* **Portée :** lignes 69, 528, 531, 532.
* **Problème :** les numéros existent à la fois dans le Technical Plan et dans le plan détaillé. Le Technical Plan n'a pas de point 8 sexies (l. 528).
* **Recommandation :** préfixer chaque renvoi par « Technical Plan » ou « plan détaillé ».

### Nit 16 : le schéma des flux n'a ni `Dock` ni `Undock`
* **Relecteurs :** `egm-structural`, `egm-style`
* **Portée :** lignes 234-237.
* **Recommandation :** les ajouter à la liste des ordres.

### Nit 17 : des passages se répètent
* **Relecteurs :** `egm-style`, `egm-structural`
* **Portée :**
  - « Les files se voient de partout » est écrit trois fois (l. 39, 133, 170) ;
  - les maquettes sont listées deux fois (l. 10, 466) ;
  - la ligne 499 recopie la ligne 485 ;
  - « à quai » est défini trois fois (l. 57, 133, 327) ;
  - la ligne 499 fait « monter d'une version » `hauler`, qui est nouveau.
* **Recommandation :** remplacer les répétitions par des renvois.

### Nit 18 : l'objectif 8 omet un cas du départage
* **Relecteur :** `egm-style`
* **Portée :** ligne 112, contre la ligne 345.
* **Problème :** l'objectif ne dit pas qu'à prix égal, les blocs de la station passent avant les ordres des acteurs.
* **Recommandation :** l'ajouter.

### Nit 19 : « le meilleur ordre d'achat de la station » est ambigu
* **Relecteur :** `egm-style`
* **Portée :** ligne 206.
* **Recommandation :** « dans le carnet de la station ».

### Nit 20 : les renvois à EVE
* **Relecteur :** `egm-style`
* **Portée :** lignes 36 et 658.
* **Problème :** un lecteur qui ne connaît pas le jeu n'en tire rien. Le terme n'est pas interdit.
* **Recommandation :** n'en garder qu'une mention au plus.

### Nit 21 : des approximations, alors que le chiffre est fixé
* **Relecteur :** `egm-style`
* **Portée :** lignes 42 et 137.
* **Recommandation :** « 10 minerais, 3 gaz et 1 plasma rare (un ou deux gisements par monde) ».

### Nit 22 : l'anglicisme « lore »
* **Relecteur :** `egm-style`
* **Portée :** lignes 59, 168, 606-610.
* **Recommandation :** « l'histoire de l'univers », ou « le cadre narratif ».

### Nit 23 : « aujourd'hui » vieillira
* **Relecteur :** `egm-style`
* **Portée :** lignes 256, 259, 303, 394, 421, 502.
* **Recommandation :** « dans le code des points 1 à 8 du plan détaillé », ou « depuis J1 ».

### Nit 24 : des valeurs données « par exemple »
* **Relecteur :** `egm-style`
* **Portée :** lignes 259 et 398.
* **Recommandation :** dire si la valeur est retenue, ou si l'ADR 0015 la fixera.

### Nit 25 : « partie » a deux sens
* **Relecteur :** `egm-style`
* **Portée :** lignes 188, 394, 502.
* **Recommandation :** « la quantité qui… », « l'observation en deux volets ».

### Nit 26 : « module » et « sorte » servent aussi dans d'autres sens
* **Relecteur :** `egm-style`
* **Portée :** lignes 147, 257, 470, 477.
* **Problème :** « modulaires » et « module » Python côtoient le module d'équipement. « Sorte » désigne un attribut d'objet, puis des « sortes de choses » sur la carte.
* **Recommandation :** « découpés en parties indépendantes », « dans le même fichier », « type d'élément de la carte ».

### Nit 27 : `ore_a` désigne deux choses
* **Relecteur :** `egm-style`
* **Portée :** ligne 475, contre les lignes 247 et 258.
* **Recommandation :** « la couleur `ore_a` de la palette ».

### Nit 28 : des fautes de grammaire et des pronoms sans antécédent
* **Relecteur :** `egm-style`
* **Portée et corrections :**
  - ligne 435 : « S'il gagnerait » → « S'il gagnait » ;
  - ligne 356 : « Il les charge » n'a pas d'antécédent. Écrire « Les objets d'un achat exécuté arrivent… ; l'acheteur les charge… » ;
  - lignes 399-401 : « doit le loyer », puis « n'est pas dû » ;
  - ligne 468 : « à quai » est répété ;
  - ligne 147 : « remplaçables chacune seule ».

### Nit 29 : des paragraphes trop denses
* **Relecteur :** `egm-style`
* **Portée :** lignes 394, 436, 500, 502.
* **Recommandation :** faire une liste des règles du transporteur (l. 436), et une liste des événements par visibilité (l. 500).

### Nit 30 : des jugements subjectifs ou non attribués
* **Relecteur :** `egm-style`
* **Portée :** lignes 80, 423, 461, 597, 615, 650, 657, 686, 699.
* **Recommandation :** les attribuer au propriétaire, ou les chiffrer.

### Nit 31 : des unités différentes pour la même grandeur
* **Relecteur :** `egm-style`
* **Portée :** ligne 288 (« points de base »), contre la ligne 272 (« 2,73 % »).
* **Recommandation :** « de 2,73 % à 0,70 % ».

### Nit 32 : du vocabulaire hors du glossaire
* **Relecteur :** `egm-style`
* **Portée et corrections :**
  - ligne 420 : « tirés au hasard » → « tirés par le générateur à clé » ;
  - ligne 411 : « son rôle » → « sa politique ».

### Nit 33 : des libellés d'écran cités sans être présentés
* **Relecteur :** `egm-style`
* **Portée :** lignes 188 et 208.
* **Recommandation :** « le cadre "Ce qui va se passer" », « la liste "Tes ordres ici" ».

### Nit 34 : des formulations floues
* **Relecteur :** `egm-style`
* **Portée et corrections :**
  - ligne 392 : « l'ADR du point 9 le dit » → « l'ADR 0016 l'autorise » ;
  - ligne 459 : « sont faites » → « ont été validées le 2026-12-10 » ;
  - ligne 533 : « la conservation le montre » : dire ce qui le montre ;
  - ligne 632 : citer le principe du niveau 1.

### Nit 35 : le tableau du point 8 garde une borne « obligatoire » que le plan détaillé est seul à préciser
* **Relecteur :** `egm-style`. Le reste de ce constat figure au Major 3.
* **Portée :** ligne 489. Plan détaillé, ligne 1179.
* **Problème :** le plan détaillé donne une précision qui manque au Technical Plan. Or le Technical Plan doit se suffire.
* **Recommandation :** reporter « coefficient maximal compris » dans le Technical Plan.

---

## Conforme

- Les sections exigées par le standard sont présentes : Overview, Problem, Goals, Non-Goals, CUJ, Technical Plan, Risks, Alternatives.
- La hiérarchie des titres est correcte.
- Les blocs de code sont fermés, et les tableaux bien formés.
- Les liens vers les maquettes j1a1, les ADR 0011 à 0017, le rapport du 2026-12-04, le niveau 1, M1 et M2 aboutissent tous.
- Aucun terme de `/home/ezpk/Projects/4X/docs/termes-interdits.md` n'apparaît.
- Aucun nom propre ne manque à `/home/ezpk/Projects/4X/docs/noms-valides.md` : les clés restent neutres.
- Chaque alternative J à AF a ses trois rubriques, avec une décision datée du propriétaire.
