# Revue Zoom Out : J1, le marché des stations

**Verdict : aucun Blocker, 8 Major, 6 Nit.** L'objectif et sa raison se comprennent à la lecture, et des prix liés au stock traitent bien le problème de départ. Deux défauts dominent :
- le périmètre dépasse le critère de sortie (achat, fenêtre d'analyse, volume) ;
- le plan réécrit du code qui existe déjà.

Cible : `/home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md`. Les constats sur le code ont été vérifiés dans `/home/ezpk/Projects/4X/src/fourx/`. Du niveau 1, j'ai lu les lignes 1 à 584. Je n'ai pas lu le `README.md` du projet.

## Major

### 1. L'écran continuerait de désigner la meilleure station
- **Portée :** objectif 10 (l. 45), Technical Plan §7 (l. 158-159), action 6 (l. 355-356).
- **Constat :** le plan retire « Prochaine étape ». Mais `texte_stations` (`clients/frames.py`, l. 221-237) marque d'une ★ le meilleur prix de chaque minerai, et rien ne prévoit de la retirer. La touche `d` ouvre aussi la liste des destinations sur le système conseillé (`clients/textual_app.py`, l. 321-324).
- **Pourquoi c'est important :** le critère de sortie échouerait sur l'onglet Carte.
- **Correction :** citer le retrait de la ★ et du système présélectionné dans l'action 6.

### 2. `guide.py` est supprimé sur une affirmation fausse, puis sa logique est réécrite
- **Portée :** l. 151, 330, 336, 355.
- **Constat :** « il ne désignait que la meilleure station » est inexact.
  - Les règles 0 à 4 de `next_step` (alerte, ordre envoyé, en route, en minage) sont le contenu du futur cadre « En cours ».
  - `best_sale`, `_candidats` et `_comparer` choisissent déjà le gisement et la station au meilleur gain par tick. C'est la règle prévue pour `scripted_miner` version 3.
- **Effet :** l'action 5 adapte `guide.py`, l'action 6 le supprime, et la même logique est réécrite dans `policies`.
- **Correction :** déplacer le calcul du gain dans `policies`, que `clients` peut importer. Garder les règles 0 à 4 pour « En cours ».

### 3. L'achat n'est pas justifié dans J1
- **Portée :** objectif 2, CUJ B, §3, actions 5 et 7.
- **Constat :**
  - le document écrit lui-même que « sans fabrication, personne n'a besoin d'acheter du minerai » (l. 175) ;
  - la ligne J1 du niveau 1 (§11) ne parle que de vente et de soute ;
  - les PNJ n'achètent pas ;
  - aucune mesure ne dit si acheter ici pour revendre ailleurs est rentable face au minage.
- **Coût :** un ordre, un événement, un motif, trois refus, un double contrôle dans `step`, une métrique de M2 redéfinie et une moitié d'écran. Sans revente, un minerai n'est vendu qu'une fois : l'invariant actuel reste vrai, et l'ADR 0011 n'est plus un préalable.
- **Correction :** reporter `Buy` à J2, en gardant `Station.stocks` qui n'y fait pas obstacle. Sinon, écrire pourquoi l'achat est nécessaire maintenant, mesurer le CUJ B, et ajouter « vente seule » aux alternatives.

### 4. La fenêtre d'analyse dépasse le besoin, et une partie est inatteignable avant M5
- **Portée :** objectif 12, §7 (l. 162), action 8.
- **Constat sur les périodes :** à 3 s par tick, « 1 mois » s'ouvre après 7 jours de partie continue, et « 1 an » après 30 jours. La partie générée de 100 000 ticks dure environ 3,5 jours. L'historique ne survit pas à la partie, et M5 demandera sans doute un autre stockage.
- **Constat sur les outils :** bougies et moyenne mobile sont retenues, alors que RSI et Bollinger sont renvoyés à J4. La maquette validée ne montre ni bougies, ni moyenne mobile, ni écart entre stations.
- **Constat sur l'utilité :** le prix bouge de 2 % (médiane) entre départ et arrivée (l. 126). Le prix actuel suffit donc le plus souvent pour choisir.
- **Correction :** livrer la courbe et les volumes sur « 1 jour », et au plus « 1 semaine ». Afficher les autres onglets grisés, sans stockage derrière. Décider du reste après la partie d'essai. La maquette étant validée, ce choix revient au propriétaire.

### 5. L'objectif 9 renvoie à des fourchettes absentes
- **Portée :** l. 43-44, 168, 290.
- **Constat :** les prix, la masse monétaire, l'émission et la destruction doivent rester « dans des fourchettes fixées par ce document ». Le document n'en fixe aucune. Le plan adapte seulement les bornes larges de `tests/economie/bornes.py`, qui ne portent pas sur les prix. Un prix borné entre 50 % et 150 % par construction ne prouve pas la stabilité.
- **Correction :** donner un critère chiffré, par exemple la part du temps passée au prix plancher ou plafond, ou réduire l'objectif à ce qui est contrôlé.

### 6. Ajouter un objet casserait l'indice de prix
- **Portée :** objectif 4, CUJ C, l. 332.
- **Constat :** `tools/metrics.py` (l. 92 et 121) ne fixe la base de l'indice que si tous les objets de la liste ont été vendus dans une même fenêtre. Un carburant, que personne ne peut fabriquer avant J2, rendrait l'indice « non mesurable » pour toujours. Le plan ne prévoit que « les nouveaux noms » pour l'indice.
- **Correction :** écrire que le panier ne contient que les minerais.

### 7. Le volume des objets est spéculatif
- **Portée :** l. 106-108, 236, 325.
- **Constat :** les deux objets ont un volume de 1, et aucun autre n'arrive dans J1. Le champ ajoute pourtant des calculs dans le minage, l'achat et la soute, qu'aucune partie n'exercera.
- **Correction :** l'ajouter en J2, avec le premier objet qui en a besoin. Les formats peuvent encore changer librement avant M5.

### 8. Le tracé en Braille existe déjà
- **Portée :** action 8, `clients/chart.py` (Create).
- **Constat :** `clients/map_view.py` contient la table des points (`BITS_BRAILLE`), le tracé de traits (`_points`) et la grille (`_Grille.tracer`). Le plan n'en dit rien.
- **Correction :** sortir ce tracé dans un module commun à la carte et aux courbes.

## Nit

1. **Icône du poids** (objectif 11, l. 61) : aucun objet n'a de poids. À ajouter avec le premier poids.
2. **Option `--symboles-simples`** (l. 161, 357, ADR 0012) : elle sert des joueurs qui n'arrivent qu'à M5, d'après la condition de révision de l'ADR. À reporter, sauf si le terminal du propriétaire en a besoin.
3. **Place du calcul du prix** (§5, alternative G) : le choix de `schema` est cohérent avec les imports. Mais le niveau 1 (§1) n'y prévoit aucun calcul de règle, et il fait foi. Une phrase dans une ADR suffirait. Préciser aussi où se calcule la taxe : `schema` ne peut pas importer `mul_div_ceil` de `core/arith.py`.
4. **Conversion des durées** (l. 354) : `duration_text` (`clients/texts.py`) convertit déjà les ticks en heures et minutes. Écrire qu'elle est déplacée dans `units.py`, pas réécrite.
5. **Couche `compat_j1.py`** (actions 3, 4 et 9) : `construire_tunables` (`tests/scenarios/steps/steps_noyau.py`) fait déjà ce travail pour l'amendement 1 de M1, et n'a jamais été retirée. L'étendre, puis retirer les deux à l'action 9.
6. **Deux fichiers `market.py`** (`schema` et `clients`) : des noms distincts éviteraient la confusion.

## Ce qui est bien tenu
- Les lignes 1 à 225 restent au niveau de l'architecture. Les détails de code sont dans le plan détaillé, à leur place.
- La file de vente de `sell_all` est réutilisée.
- Les alternatives sur la formule du prix sont tranchées avec des raisons claires.
