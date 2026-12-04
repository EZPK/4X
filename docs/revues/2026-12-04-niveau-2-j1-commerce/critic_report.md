# Revue structurelle : `/home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md`, lignes 1-225

**Bilan : 0 Blocker, 4 Major, 7 Nit.** Le document ne respecte pas encore la norme : l'exigence « Risks & Limits » n'est que partiellement couverte. La cible, la norme et le glossaire ont été lus en entier, ainsi que les ADR 0011 et 0012 et les deux maquettes. Le niveau 1, M1 et M2 n'ont été lus que par extraits. Je n'ai pas vérifié les affirmations sur le code ni les résultats de simulation.

## Major

### 1. Aucune section sur les risques
- **Portée :** section absente. Elle devrait se trouver entre « Alternatives Considered » et la ligne 226.
- **Problème :** la norme exige les modes de panne, les implications de sécurité, les limites de montée en charge et leurs parades.
    - Le document n'en donne que des morceaux : « Open Questions » (68-70) et « Limite » (128). Ces points sont des risques à surveiller, pas des questions, et leur parade est surtout « à revoir » ou « à surveiller ».
    - Le niveau 1, M0, M1 et M2 ont tous une section « Risks & Mitigations ».
- **Correction :** ajouter `## Risks & Mitigations`, avec un tableau Risque / Effet / Mesure comme dans M2. Y déplacer les lignes 68-70 et 128. Ajouter au moins :
    - l'instabilité des prix avec plus de joueurs ;
    - le stock public, qui révèle les livraisons des autres ;
    - les PNJ, qui n'achètent jamais : la partie générée n'exerce donc pas `Buy` ;
    - la police Nerd Font absente.

### 2. L'objectif 9 renvoie à des fourchettes que le document ne donne pas
- **Portée :** lignes 43-44 et 168.
- **Problème :** l'objectif exige des valeurs « dans des fourchettes fixées par ce document ». Aucune n'y figure, et la ligne 168 dit seulement qu'elles « sont recalculées ». Le critère n'est donc pas vérifiable à la lecture.
    - De plus, la fourchette de la vitesse de circulation de M2 (§6) suppose que la taxe est le seul argent qui sort des portefeuilles. Les achats rendent cette hypothèse fausse.
- **Correction :** ajouter au Technical Plan un tableau avec la fourchette de chaque grandeur, ou sa formule : masse monétaire, émission, destruction, prix. Dire aussi ce que devient la vitesse de circulation.

### 3. La fenêtre d'analyse n'est pas décrite
- **Portée :** objectif 12 (49-50) et Technical Plan, point 7 (155-162).
- **Problème :** l'objectif promet des bougies, une moyenne mobile et l'écart entre stations. Le point 7 ne décrit que la touche `g` et l'historique.
    - La maquette `analyse-j1.png` ne montre aucun de ces trois éléments, seulement une touche « o outils ». La mention « validation sur la maquette (faite le 2026-12-04) » ne peut donc pas les couvrir.
    - L'écart entre stations manque aussi au plan détaillé (ligne 385, lue comme contexte).
- **Correction :** décrire au point 7 ce que le menu « outils » affiche et comment. Limiter la validation déjà faite à ce que montre la maquette, ou ajouter une maquette de ces outils.

### 4. Le schéma d'architecture contredit le texte
- **Portée :** lignes 94-102.
- **Problème :** la flèche « ordres acheter / vendre » part des seuls PNJ. Or les PNJ n'achètent pas (ligne 151), et c'est le joueur qui achète et vend depuis l'écran Marché. Le flux principal de la fonctionnalité manque.
- **Correction :** faire partir « acheter / vendre » du Marché (joueur) et « vendre » des PNJ.

## Nit

1. **Ligne 64, paragraphe mal placé.** Cette décision de découpage n'est pas un non-objectif. De plus, le niveau 1 (§11) place le marché entre joueurs et les pirates en M6, alors que les lignes 54-55 les mettent en J2 et J3, et le niveau 1 « fait foi » (ligne 6). *Correction :* déplacer la phrase dans l'en-tête ou l'Overview, et dire que le découpage reprend une partie de M6.
2. **Lignes 161 et 224, dépendance non signalée.** Les icônes et les courbes en Braille dépendent de l'ADR 0012, encore « proposée ». Le point 4 le dit pour l'ADR 0011, rien ne le dit ici. *Correction :* ajouter le lien et ce qui se passe en cas de refus.
3. **Lignes 182, 188, 194 et 206, raisons de rejet faibles.** La norme demande des raisons précises. A « accepté un découpage » et « même choix du propriétaire » citent une décision, pas sa raison. La ligne 206 est un report. *Correction :* reprendre l'inconvénient décisif, puis citer la décision.
4. **Lignes 126 et 196-200, répétition.** Le rejet de la consommation fixe est expliqué deux fois. *Correction :* remplacer la dernière phrase de la ligne 126 par un renvoi à l'alternative E.
5. **Lignes 70, 158 et 168, références sans lien.** M1, M2 et le plan de game design de la branche `mechanics` sont cités sans lien, contrairement au niveau 1 et aux ADR. *Correction :* lier `./niveau-2-m1-noyau.md` et `./niveau-2-m2-observabilite.md`, et donner le chemin du fichier sur la branche.
6. **Ligne 123, cellule vide** dans la colonne « Effet ». *Correction :* écrire l'effet ou « — ».
7. **Après la ligne 7, séparateur absent.** Le gabarit EGM, le niveau 1, M0 et M1 placent une ligne horizontale entre l'en-tête et l'Overview. *Correction :* l'ajouter.

## Conforme

- Les autres sections demandées par la norme sont présentes et dans l'ordre du gabarit.
- Aucun niveau de titre n'est sauté.
- Les trois CUJ ont Given / When / Then, et les neuf alternatives ont leurs trois rubriques.
- Les tableaux et le bloc de code sont bien formés, et tous les liens relatifs mènent à un fichier existant.
- L'absence de « Non-Functional Requirements » est permise par le gabarit.


---

# Revue de style : /home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md, lignes 1 à 225

**Bilan : 0 Blocker, 12 Major, 23 Nit.** Le ton est factuel et les phrases sont courtes. Les défauts principaux sont des phrases à double lecture, des termes à deux sens et quelques affirmations que le document contredit.

J'ai lu en entier le document et `/home/ezpk/Projects/4X/docs/glossaire.md`. Je n'ai pas ouvert les autres documents liés (niveau 1, ADR, maquettes).

## Major

### Affirmations contredites ou non étayées

**1. Ligne 43 (objectif 9).** Les « fourchettes fixées par ce document » n'y figurent pas. La ligne 168 dit seulement qu'elles « sont recalculées ». L'objectif n'est donc pas vérifiable à la lecture.
- Proposition : écrire les valeurs, ou « restent dans les fourchettes de `tools/ranges.py`, recalculées pour J1 (Technical Plan, point 8) ». Dire aussi où se trouve la fourchette des prix.

**2. Ligne 84 (CUJ B).** « S'il revend sur place, il perd la taxe » contredit la ligne 68, selon laquelle attendre avant de revendre sur place peut rapporter.
- Proposition : « S'il revend **aussitôt** sur place, il perd la taxe. »

**3. Ligne 121.** « Fait baisser le prix d'environ 11 % » ne dit pas par rapport à quoi. D'après la ligne 113, la baisse relative va d'environ 8 % (stock vide) à 20 % (stock presque plein).
- Proposition : « une soute pleine (2 000) fait baisser le prix de 12,5 % du prix de base, tant que le stock plein n'est pas atteint ».

**4. Lignes 128 et 200.** La ligne 200 dit que la consommation « s'adapte au nombre de joueurs ». La ligne 128 dit que cinq joueurs de plus rendent les prix « nettement plus instables ». De plus, « réglages voisins » ne dit pas si les réglages retenus ont été mesurés, et « nettement » n'est pas chiffré.
- Proposition, ligne 128 : « avec cinq joueurs de plus, [les réglages retenus / des réglages proches] donnent des prix plus instables ([chiffre]). »
- Proposition, ligne 200 : « avec une consommation proportionnelle au stock, les prix restent moins souvent bloqués. »

**5. Lignes 94 à 102 (schéma).** La flèche « ordres acheter / vendre » ne part que des PNJ. Le lecteur comprend que le joueur n'envoie aucun ordre et que les PNJ achètent, alors que la ligne 151 dit qu'ils n'achètent pas.
- Proposition : faire partir une flèche « vendre » des PNJ et une flèche « acheter / vendre » du Marché, toutes deux vers `step`.

### Phrases à double lecture

**6. Ligne 27 (objectif 1).** « Reçoit plus d'un objet » se lit d'abord « plus d'une unité ». « Son prix » semble être celui de la station. « Quand elle en manque » ne couvre pas le cas décrit aux lignes 113 à 117, où le prix monte dès que le stock baisse.
- Proposition : « Quand une station consomme moins d'unités d'un objet qu'elle n'en reçoit, le prix de cet objet y baisse. Dans le cas contraire, il monte. »

**7. Ligne 21.** Dans « désigne la station à sa place, alors qu'il veut », « il » renvoie grammaticalement au cadre, et « sa » peut viser le joueur ou le propriétaire.
- Proposition : « Le cadre « Prochaine étape » désigne la station où vendre. Le propriétaire veut que le joueur la trouve seul (2026-11-25). »

**8. Ligne 160.** « En heures et minutes, plus en ticks » peut vouloir dire « et aussi en ticks », soit l'inverse du sens voulu.
- Proposition : « Les durées s'affichent en heures et minutes, et non en ticks. »

**9. Ligne 126.** « La station la mieux payée » inverse le sens : c'est la station qui paie. « Entre le départ et l'arrivée » ne dit pas de quoi.
- Proposition : « Pendant un trajet vers une station, le prix y varie de 2 % (médiane), et de plus de 14 % une fois sur dix. Pour chaque minerai, la station qui paie le mieux change 24 fois en 100 000 ticks. »

**10. Lignes 113, 117 et 68.** « Stock de la station », « station vide » et « stock plein » laissent croire à un stock unique, tous objets confondus. Le stock par objet n'apparaît qu'à la ligne 132.
- Proposition, ligne 113 : « Dans chaque station, le prix d'un objet dépend du stock **de cet objet**, de façon linéaire : 150 % du prix de base quand ce stock est vide, 50 % à partir du stock plein. Au-delà, la station achète toujours, au prix le plus bas. »

### Termes à deux sens

**11. Lignes 47, 49, 106 et 108, « volume ».** Le mot désigne la place prise en soute (47, 106, 108) et la quantité vendue à une station (49).
- Proposition, ligne 49 : « quantités livrées », comme à la ligne 375.

**12. Lignes 49, 101, 155, 157 et 218, « fenêtre ».** Le glossaire définit « fenêtre » comme une tranche de 10 000 ticks servant aux métriques. « Fenêtre d'analyse » se lit donc naturellement dans ce sens.
- Proposition : ajouter à la ligne 15 « La *fenêtre d'analyse* est un écran ouvert par-dessus le marché, sans rapport avec la fenêtre de 10 000 ticks des métriques », et l'inscrire au glossaire. La liste de la ligne 265 ne la prévoit pas.

## Nit

### Termes

13. **Lignes 15, 30, 139, « objet » et « bien ».** Le lien entre les deux n'est pas dit. Proposition, ligne 15 : « La *conservation des biens* porte sur ces objets. »
14. **Lignes 47 et 48, « unité ».** Argent, distance et durée sont des grandeurs. « Unité » désigne aussi un exemplaire d'objet (115). Proposition : « Chaque grandeur a son icône ».
15. **Lignes 54, 70, 78 et 135, « échange ».** Le mot désigne un achat ou une vente à une station, et un échange entre joueurs. Proposition, 78 : « si personne d'autre n'a acheté ni vendu cet objet » ; 135 : « Plusieurs achats ou ventes au même tick ».
16. **Ligne 62, « monde permanent ».** Le glossaire dit « monde en ligne ».
17. **Ligne 84, « la taxe ».** Première mention, sans définition avant la ligne 115. Proposition : « la taxe de vente (10 %) ».
18. **Ligne 107, « son numéro ».** La ligne 106 ne donne aucun numéro aux objets. Proposition : « Le numéro d'un objet est son rang dans la liste. Pour un minerai, il sert aussi à l'ordre de minage. »
19. **Ligne 151, « aux prix affichés ».** Un PNJ n'a pas d'affichage. Proposition : « aux prix du tick en cours ».

### Formulations ambiguës

20. **Ligne 21, « ne voit pas de quoi décider ».** Peut se lire « ne voit pas quoi décider ». Proposition : « Le joueur n'a pas les informations pour décider. »
21. **Ligne 34, « en place dans une station ».** Le verbe « placer » se lit comme la locution « en place ». Proposition : « un test ajoute un objet dans les seuls réglages, en met dans le stock d'une station, puis l'achète, le transporte et le revend. »
22. **Lignes 38 et 40, « la même validation ».** Le renvoi se perd quand on lit un objectif isolément. Proposition : « validation du propriétaire, comme à l'objectif 5 ».
23. **Ligne 41, « Personne n'est avantagé par son numéro ».** Le numéro de quoi ? Proposition : « L'ordre de passage ne dépend pas du numéro du vaisseau. »
24. **Ligne 57, « Seul le minage en produit ».** « En » renvoie à « nouveaux objets ». Proposition : « Seul le minage produit des objets aujourd'hui. »
25. **Ligne 58, « Des prix connus avec retard, ou payants ».** Un prix n'est pas payant. Proposition : « Des prix connus avec retard, ou dont la consultation est payante. »
26. **Ligne 61, « aucun objet n'en a encore ».** « En » peut viser le poids, l'icône ou l'effet. Proposition : « mais aucun objet n'a encore de poids ».
27. **Ligne 62, « périodes trop longues pour l'historique ».** Proposition : « les périodes plus longues que l'historique disponible ». À accorder avec la règle de la ligne 384.
28. **Ligne 162, « 5 minutes » et « points plus espacés ».** Proposition : « un point toutes les 100 ticks (5 minutes) », avec un renvoi au tableau du point 8 du plan détaillé.
29. **Ligne 223, « tous les terminaux ne les affichent pas ».** Peut vouloir dire « aucun ». Le lien avec SSH n'est pas expliqué. Proposition : « certains terminaux ne les affichent pas, notamment [à préciser] par SSH ».

### Objectivité et concision

30. **Ligne 19.** Le titre parle de **où** vendre, mais le chiffre (159 ventes du même minerai) montre **quoi** vendre. Proposition : citer la répartition des ventes par station, ou élargir le titre à « Choisir quoi vendre, et où ».
31. **Ligne 68, « peut rapporter un peu ».** « Un peu » minimise le quart du minage annoncé ensuite. Proposition : « peut rapporter de l'argent ».
32. **Lignes 126 et 199, « bien plus souvent ».** Comparaison non chiffrée, écrite deux fois. Proposition : donner les deux pourcentages à la ligne 126 et y renvoyer à la ligne 199.
33. **Ligne 168.** « Devrait devenir mesurable » est prudent, « les PNJ vendront » est certain. Proposition : « L'indice de prix deviendra mesurable si les PNJ vendent les deux minerais. »
34. **Lignes 182, 194 et 218.** La raison du rejet est la décision du propriétaire, sans son motif. Proposition, 182 : « J1 serait plus long, et la bourse a besoin de prix déjà réglés. Découpage accepté par le propriétaire (2026-12-04). » Même forme pour les deux autres.
35. **Expressions familières ou superflues.**
    - Ligne 64 : supprimer « en session ».
    - Ligne 147 : « en direct » devient « à chaque tick ».
    - Ligne 174 : « posé une fois pour toutes » devient « qui n'est pas à refaire en J2 ».
    - Ligne 206 : « une fois que le propriétaire sait où vendre » devient « après la partie d'essai de J1 ».
    - Ligne 208 : « tout faits » devient « précalculés ».


---

# Revue de conception : J1, le marché des stations (lignes 1-225)

**Verdict : à corriger avant approbation.** 1 Blocker, 12 Major, 9 Nit.

Lus : la cible, le standard, le glossaire, le niveau 1, les ADR 0003, 0005, 0011 et 0012, les deux maquettes et le code concerné. Tous les calculs ci-dessous sont faits à la main avec la formule du document. Je n'ai rien exécuté.

**Vérifié et juste :**
- La recette ne dépend pas du découpage d'une vente.
- Le stock diminue bien de moitié en 5 000 ticks (4 h 10).
- L'égalité entre deux acteurs est aujourd'hui tranchée par `ship_id` (`core/step.py`, `_commerce`). L'objectif 8 corrige donc un vrai défaut.

**Non vérifiable :** les mesures de la simulation simplifiée (l. 126-128), le « quart du minage » (l. 68) et les 159 ventes (l. 19). Aucun script ni sortie n'est lié.

## Blocker

**B1. L'objectif 9 n'a pas de fourchettes (l. 43-44, 168).**
- Il promet des « fourchettes fixées par ce document », vérifiées par un contrôle obligatoire. Le document n'en fixe aucune, et « stable » n'est pas défini.
- Le seul élément est dans le plan (l. 290) : multiplier le prix le plus haut par 150 %. Sur la graine 1, le plafond d'émission passe de 900 000 à 1 350 000 par fenêtre, et le contrôle devient plus lâche.
- Les prix sont déjà bornés entre 50 % et 150 % par construction. Une fourchette égale à ces bornes ne pourrait jamais échouer.
- Les PNJ n'achètent pas (l. 151) : le contrôle ne teste jamais un achat.

*Correction :*
- Écrire un tableau métrique, minimum, maximum.
- Y mettre un critère de prix qui peut échouer, par exemple la part maximale du temps passée au plafond ou au plancher.
- Ajouter une partie générée avec un acheteur scripté, réservé aux tests.

## Major

**M1. L'objectif 3 est faux avec les réglages proposés (l. 31, 115, 117, 122).**
- `step` n'examine qu'un ordre par vaisseau et par tick (`SUPERSEDED`). L'achat et la revente prennent donc au moins deux ticks, et une consommation peut passer entre les deux.
- Exemple, prix de base 10, stock 16 000 :
  1. Acheter 700 coûte 3 654.
  2. La consommation en retire 1 026.
  3. Revendre 700 au tick suivant rapporte 4 102, moins 411 de taxe, soit 3 691.
  4. Le gain est de 37.
- Le montant est négligeable et la fenêtre étroite (stock d'environ 15 000 à 16 200), mais « jamais » est faux. La vérification de la l. 310 n'a pas pu le voir si elle ne teste que la formule.

*Correction :*
- Consommer 5,4 % tous les 400 ticks. La demi-vie reste la même et le gain disparaît.
- Refuser au chargement les réglages qui ne respectent pas : part consommée × (1 − taxe) × (H − L) ≤ taxe × L.
- Définir « aussitôt » : deux ticks consécutifs, sans échange d'un autre acteur.

**M2. L'achat n'est ni justifié ni mesuré (l. 29, 80-84, 172-176).**
- L'alternative A est rejetée parce que « sans fabrication, personne n'a besoin d'acheter du minerai ». Cet argument vaut aussi contre l'achat dans J1, que la ligne J1 du niveau 1 ne demande pas. « J1 sans achat » n'est pas évalué.
- Le CUJ B est faux en général. À prix de base égaux, en achetant au prix de base, une soute pleine n'est rentable qu'au-delà d'environ 24 % d'écart (taxe et variation du prix des deux côtés). Même une seule unité demande 11 %.
- À l'inverse, entre une station saturée et une station vide à un saut, l'achat-revente peut rapporter environ deux fois le minage, car la soute se remplit en un tick au lieu de 2 000.

*Correction :*
- Ajouter l'alternative « J1 sans achat ».
- Mesurer la part du temps où l'achat est rentable, et son gain par tick comparé au minage.
- Corriger le Given du CUJ B.

**M3. Les réglages ne tiennent pas l'échelle de M4 (l. 128, 200).**
- Le document repousse la révision à « la mise en ligne » (M5). Or M4 vient avant, fige la `rules_version` (niveau 1, §11) et s'entraîne avec « quelques dizaines d'entités » (§8).
- Une station absorbe au plus 2,1 unités par tick et par objet avant le prix plancher. Dans un monde à 2 stations, 9 à 14 mineurs permanents saturent tout.
- La l. 200 dit que la consommation « s'adapte au nombre de joueurs ». La l. 128 dit le contraire.

*Correction :* fixer le nombre d'acteurs supporté, et placer la révision avant M4 ou faire dépendre `full_stock` de la taille du monde.

**M4. La partie d'essai risque de ne rien montrer (l. 45, 124, 126).**
- La meilleure station change 24 fois en 100 000 ticks, soit une fois tous les 4 200 ticks environ (3 h 30).
- L'essai de M1 (2026-11-22) a duré 4 426 ticks. À durée égale, le propriétaire verrait environ un changement.
- Tous les stocks partent de 0. Au début, chaque station est à 150 % et « en manque ».

*Correction :* fixer une durée minimale d'essai (par exemple 20 000 ticks en `--dev`), ou faire jouer les PNJ avant l'entrée du joueur.

**M5. Le stock public contredit la raison de l'ADR 0005 (l. 70, 147).**
- L'ADR 0005 cache le stock des gisements lointains parce que sa baisse trahirait les mineurs. Un stock de station public en direct fait pareil : un saut de +2 000 révèle partout, au tick près, qu'un vaisseau est là et ce qu'il livre. Or la position est de classe proximité, et `Sale` est privé.
- L'Open Question ne parle que des quantités, pas de la position.

*Correction :* trancher maintenant, car le format de l'observation en dépend. Deux options : publier un stock arrondi ou rafraîchi périodiquement, ou assumer la fuite dans une ADR qui révise l'ADR 0005.

**M6. Placer le calcul du prix dans `schema` s'écarte du niveau 1 (l. 143-145, 208-212).**
- Le niveau 1, §1, limite `schema` aux types, messages, validation sans état, encodeur et décodeur. Le §2 réserve les divisions aux fonctions du projet et limite un portage Rust à `core`.
- Le prix est une règle du jeu. Le choix peut être bon, mais le document ne signale pas l'écart, alors que le niveau 1 fait foi.

*Correction :* une ADR qui modifie le §1, et une alternative « fonctions entières partagées dans `schema` ».

**M7. L'objectif 4 est contradictoire (l. 33-34, 86-90, 106-109).**
- Le test ajoute un objet « aux seuls réglages, en place dans une station ». Or le stock de départ est 0, et seul le minage produit des objets. Aucun réglage ne permet donc cette mise en place.
- L'égalité de l'ADR 0011 n'a pas de terme pour le stock initial : un objet posé au départ la viole.
- `tools/metrics.py` prend comme panier tous les objets de la liste de prix. Un troisième objet jamais vendu rendrait l'indice de prix non mesurable.
- `clients/palette.py` ne connaît que `ore_a` et `ore_b`.
- L'infobulle de la maquette affiche « minerai », mais la liste n'a pas de champ de catégorie.

*Correction :*
- Dire que le test construit un état avec du stock, et ajouter le stock initial à l'invariant.
- Ajouter une catégorie à l'objet et limiter le panier aux minerais.
- Prévoir une couleur par défaut.

**M8. La conservation n'est pas exigée objet par objet (l. 29-30, 141, ADR 0011).**
- `InvariantChecker` additionne tous les minerais, et `MiningEnded` ne dit pas lequel. Un bug qui transforme un objet bon marché en objet cher passerait l'invariant.

*Correction :* écrire « pour chaque objet » dans l'ADR et dans l'objectif 2, et ajouter l'objet à `MiningEnded`.

**M9. La précision du prix n'est pas définie (l. 113, 126, 145).**
- Les prix de base vont de 8 à 18, en entiers. La variation médiane de 2 % vaut moins d'une unité : elle serait invisible.
- La maquette d'analyse montre « 10, +4 % » et des courbes fines. Un prix entier donnerait un escalier.

*Correction :* fixer la résolution du prix affiché et de l'historique (centièmes, ou points de base), distincte des montants payés.

**M10. « Prix haut » et « prix bas » peuvent tromper le joueur (l. 37, 78, maquette du marché).**
- L'étiquette se rapporte au prix de base de chaque station, que l'écran ne montre pas. Exemple pour `ore_a` : station_3 vide paie 12 (« prix haut »), station_2 avec 5 000 en stock paie 14.
- Le prix a deux causes, et l'écran n'en explique qu'une. Cela touche directement le critère de sortie (« et pourquoi »).

*Correction :* afficher le prix habituel de la station, ou écrire « plus haut que d'habitude ici ».

**M11. Il manque une section Risks & Mitigations.**
- Le standard l'exige. Les risques sont dispersés entre Open Questions et « Limite », sans signal ni parade.

*Correction :* un tableau risque, signal, parade, jalon. Y mettre au moins M2 à M5, l'émission sans plafond (une station pleine achète toujours) et l'absence de Nerd Font.

**M12. L'objectif 12 n'est pas vérifiable tel qu'écrit (l. 49, 62, 162).**
- Il promet un jour, une semaine, un mois et un an. Les Non-Goals disent que les périodes longues seront grisées. À 3 s par tick, la vue « semaine » demande plus de 24 h de jeu continu, « mois » 7 jours et « an » 30 jours.
- Reporter les bougies et les périodes longues à J4 ou M5 n'est pas évalué comme alternative.

*Correction :* limiter l'objectif au jour (et à la semaine en `--dev`), et ajouter l'alternative du report.

## Nit

1. **Maquette du marché périmée (l. 155).** Ses montants (12 127 et 20 286) correspondent à un stock plein de 12 000, pas 16 000. Avec 16 000, on obtient environ 16 182 et 20 884 : l'écart entre stations passe de 67 % à 29 %. La refaire et la remontrer au propriétaire.
2. **Achat refusé à l'exécution (l. 134).** Dans `_appliquer`, le minage s'arrête et le résultat « accepté » part avant la phase de commerce. Préciser que le résultat est différé, et si le minage reprend.
3. **Pas de prix limite (l. 78, 134).** Un ordre s'exécute même si le prix a bougé. Ajouter un montant minimal ou maximal à `Sell` et `Buy`, ou écrire que c'est accepté jusqu'à J2.
4. **Consommation simultanée partout (l. 117).** Un script peut vendre juste après chaque multiple de 500. Décaler les stations.
5. **PNJ (l. 145, 151).** Le point 5 dit qu'ils estiment avec la formule, le point 6 qu'ils choisissent « aux prix affichés ». Choisir, et fixer la règle d'égalité.
6. **« Volumes livrés » (l. 49).** La hausse du stock est nette des achats, qui sont privés. Dire « variation du stock », ou publier un événement anonyme.
7. **Stock au-delà du plein (l. 113).** À 32 000, le prix ne bouge pas pendant environ 5 000 ticks, et une barre pleine ne l'explique pas. Plafonner, ou l'afficher.
8. **Durées (l. 160).** Elles supposent 3 s par tick, donc sont fausses avec `--periode` ou `--dev`. Le préciser.
9. **« Environ 11 % » (l. 121).** Une soute pleine fait baisser le prix de 12,5 points du prix de base, soit 8 % dans une station vide et 20 % dans une station presque pleine. Corriger le tableau.

## Ordre conseillé
1. B1, M1 et M3 : les réglages et leurs seuils.
2. M2, M5 et M6 : des décisions du propriétaire, dont deux ADR.
3. Le reste, qui relève surtout de la rédaction.

Document revu : `/home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md`
