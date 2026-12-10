# Revue « Zoom Out » intermédiaire (étape 8) : amendement 1 du niveau 2 de J1

*   **Cible :** `/home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md`, document entier (lignes 1 à 1338), dossier de travail de la branche `amendement-1-j1`. La revue porte sur les passages marqués « (amendement 1) » ou « (amendement 1, précisé) ». Le document n'a pas changé depuis les étapes 5 à 7 (mode consolidé, aucune correction entre les étapes).
*   **Relecteur :** `egm-zoom-out`, sans contexte, persona `/home/ezpk/.claude/plugins/cache/egm/egm/0.1.0/agents/zoom_out.md`, standard `/home/ezpk/.claude/plugins/cache/egm/egm/0.1.0/resources/document_standards/zoom-out-standard.md`. Une seule instance.
*   **Question posée :** les ajouts et parades recommandés par la compréhension (étape 6) et par la revue critique (étape 7) alourdissent-ils l'amendement plus que son problème ne le justifie ? L'un d'eux change-t-il le verdict de l'étape 5 ?
*   **Liste de lecture :** `/home/ezpk/Projects/4X/CLAUDE.md`, `/home/ezpk/Projects/4X/docs/glossaire.md`, `/home/ezpk/Projects/4X/docs/feuille-de-route.md`, `/home/ezpk/Projects/4X/.github/chemins-proteges.txt`, puis la cible, les ADR 0014 et 0016, et les rapports des étapes 5 à 7 (`/home/ezpk/Projects/4X/docs/revues/2026-12-10-niveau-2-j1-commerce-amendement-1/zoom_out_report.md`, `comprehension_report.md`, `critic_report.md`). Le relecteur a lu les lignes 1 à 748 et 800 à 1338. Il a seulement survolé les lignes 749 à 799 et 960 à 1124, qui appartiennent au plan détaillé d'origine, hors amendement.
*   **Date :** 2026-12-10.

## Statut des relecteurs

| Relecteur | Statut |
| --- | --- |
| `egm-zoom-out` | terminé |

**Bilan :** 0 bloquant, 10 majeurs, 4 mineurs. Six des majeurs reprennent des constats de l'étape 5 (M2, M3, M4, M5, M7), dont le poids augmente. Les quatre autres sont nouveaux et portent sur la façon de répondre aux étapes 6 et 7.

**Verdict :** le verdict de l'étape 5 (« à réviser ») tient, et il se renforce. Une grande part des constats des étapes 6 et 7 vient des quatre mécaniques dont l'étape 5 proposait déjà le retrait ou la réduction : le loyer et le « retrait seulement » (M2), les modules (M3), l'amarrage dans le noyau (M4), les frais et les durées multiples (M7).
- **Ce qui disparaîtrait avec ces retraits :** Critique Major 2, 6 et 14, Nit 4, 5, 9, 10 et 16 ; Compréhension 4 et 7.
- **Ce qui se réduirait :** Critique Major 1, 3, 7, 8 et 19 ; Compréhension 5, 6, 12 et 13.

Plusieurs parades proposées aux étapes 6 et 7 répareraient une mécanique qui n'est pas nécessaire au critère de sortie : un nouveau calcul des frais, une vue publique ou une annulation automatique des ordres en retrait seulement, la revente des modules, un comportement de plus pour le transporteur, une partie S9 plus longue, une nouvelle marque d'amendement, une borne d'émission par objet. Pour chacune, le relecteur recommande un retrait, une substitution sans nouvelle branche, ou un report. Aucun constat ne devient bloquant pour des raisons de simplicité. Mais M2 (loyer) et M7 (frais) perdent leur repli « garder en simplifiant » de l'étape 5 : l'étape 7 montre que, tels qu'ils sont écrits, l'un casse un invariant du carnet et l'autre manque son propre but.

**Vérifications du synthétiseur.** Cinq affirmations du relecteur ont été contrôlées dans le dépôt, et sont exactes :
- `NOT_AT_STATION` existe déjà dans le code : `/home/ezpk/Projects/4X/src/fourx/schema/results.py` (ligne 23), `/home/ezpk/Projects/4X/src/fourx/core/step.py` (ligne 228), `/home/ezpk/Projects/4X/src/fourx/clients/texts.py` (ligne 170). La cible le garde, avec le sens nouveau « pas amarré à une station » (ligne 916). Elle ajoute pourtant `NOT_DOCKED` à côté, ce qui fonde le recouvrement relevé au constat 4.
- La ligne 916 ajoute bien 16 codes de refus.
- La ligne 1169 dit bien que `construire_tunables` « fixe à 0 les frais et le loyer des réglages de test ».
- L'ADR 0014 (`/home/ezpk/Projects/4X/docs/adr/0014-chaque-mecanique-avec-son-pnj.md`, ligne 19) ne demande que ceci : « chaque ordre nouveau y est envoyé et accepté au moins une fois ». « Des deux côtés », « dans les deux sens » et « au moins un ordre y expire » sont des exigences propres à la cible (lignes 438 et 1164).
- `PlaceOrder` a déjà un champ `source` (`CARGO` ou `HANGAR`, ligne 891), et `WITHDRAW_ONLY` figure déjà dans les contrôles de `PlaceOrder` (ligne 1233).

---

## Constats classés (bloquants, puis majeurs, puis mineurs)

### 🟡 1. Le loyer et le « retrait seulement » cassent le carnet : les retirer est la seule correction légère - Gravité : majeur (M2 de l'étape 5, renforcé)
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 323, 358, 396-406 (point 5 bis), 840-842, 880, 911-914, 1159 (S5), 1220. Critique Major 1 (partie « retrait seulement »), Major 3 (partie loyer), Major 19 (ligne 400), Nit 5 et 10 ; Compréhension 2 (en partie) et 12 (`rent_per_volume_bp`, loyer compté ou non sur le volume des ordres de vente).
* **Écart :**
  - L'étape 7 établit que la règle de la ligne 404 laisse en tête de file des ordres d'achat qui ne s'exécutent jamais. Le carnet se croise, et la profondeur affichée devient fausse.
  - La parade qu'elle propose (retirer ces ordres de la vue publique, ou les annuler) ajoute une règle d'observation, ou une annulation sans geste du joueur. Cette annulation est justement ce que l'alternative Z écarte (lignes 690-694).
  - S'y ajoutent trois points à trancher et une ligne de la fourchette de destruction. Les trois points : l'unité de `rent_per_volume_bp`, le volume des ordres de vente compté ou non dans le loyer, et le choix entre portefeuille et séquestre à la ligne 400.
* **Raison et recommandation :**
  - À l'étape 5, l'argument était : « lourd, et sans effet aux valeurs choisies ». Il s'y ajoute ceci : la mécanique oblige à réécrire le rapprochement, la règle centrale de l'amendement, pour un problème que la partie d'essai n'a pas relevé.
  - Retenir l'alternative V (hangar gratuit), ou W.
  - Rejeter la parade du Critique Major 1 sur le retrait seulement : elle disparaît avec le loyer.
  - Si le propriétaire garde le loyer, la version minimale de l'étape 5 devient obligatoire : refuser les seuls ordres d'achat nouveaux (le contrôle `WITHDRAW_ONLY` de la ligne 1233 le fait déjà), et supprimer l'exception de la ligne 404 dans le rapprochement.

### 🟡 2. Les frais de mise en file : la correction demandée coûte plus que le retrait - Gravité : majeur (M7 de l'étape 5, renforcé)
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 351, 353, 654-658 (alternative T), 837-838, 869, 906, 914, 1167, 1218. Critique Major 2, Major 3 (partie frais) ; Compréhension 4.
* **Écart :**
  - L'étape 7 montre qu'un prix limite bas permet d'éviter les frais, puisque le côté achat d'une station n'a pas de fond (ligne 301). `compat_j1.ordre_de_vente` fait exactement cela (ligne 1167).
  - L'étape 6 montre que l'unité (centième ou unité d'argent) et l'assiette des frais sont ambiguës.
  - La parade proposée (frais sur la seule partie qui entre en file, ou sur l'exécuté plus le reste) ajoute une règle de calcul. Elle touche aussi `draft_order`, S2, et les CUJ A et B.
* **Raison et recommandation :**
  - Le motif de l'alternative T, « freiner les changements de prix incessants » (ligne 657), n'a pas d'objet avec un joueur, 4 transporteurs et un budget d'actions. Et les frais, tels qu'ils sont écrits, n'atteignent même pas ce but.
  - Retenir l'alternative T : aucun frais, et une seule durée. Cela retire `order_fee`, `ORDER_FEE`, `OrderPlaced.fee`, `fees.py`, `order_fee_bp`, la touche `o`, `UNKNOWN_DURATION`, tout le constat 4 de la compréhension, et une ligne de la fourchette de destruction.
  - Si le propriétaire garde les frais, n'accepter que la variante la plus courte du Critique Major 2 : frais sur la seule partie qui entre en file, au moment où elle y entre, en unités d'argent, au moins 1. Rejeter la variante « exécuté plus reste ».

### 🟡 3. Les modules causent trois constats de conservation et de parcours, et la parade proposée (revente) agrandit la mécanique - Gravité : majeur (M3 de l'étape 5, renforcé)
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 90, 139, 213, 290, 305, 370, 411-412, 827, 858, 866, 897, 1237. Critique Major 6 et 14, Nit 4 et 9 ; Compréhension 5 (revente d'un ancien module), 7, et 12 (coefficient des modules).
* **Écart :**
  - Les termes « stock de départ », « créé avec le monde » et « monté sur les vaisseaux » se recouvrent. Le module donné par `CreateCharacter` n'entre dans aucun d'eux.
  - Dans le CUJ E, l'achat vient avant l'amarrage, ce qui est impossible.
  - La « marche » des modules se réduit à un seul bloc (ligne 866), et le coefficient d'un module n'est pas défini.
  - Le Critique Nit 9 propose de faire revendre l'ancien module, ou de limiter les changements. Revendre suppose un côté achat des stations pour les modules, ou un acheteur parmi les acteurs, dont l'alternative AA a montré qu'il n'existe pas. On ajouterait une mécanique pour sauver une mécanique dont le stock s'épuise par construction.
* **Raison et recommandation :**
  - Chaque correction ajoute du texte de conservation, ou un comportement de PNJ, autour d'un stock fini que J2 doit de toute façon remplacer (ligne 533).
  - Reporter les modules à J2, comme le proposait l'étape 5. Cela retire les deux termes de conservation, `CreateCharacter.module_id`, `module_ask`, `module_stations`, le CUJ E, S6, `FitModule`, trois refus et le service Équipement.
  - Garder l'alternative O (gisements à part et `mining_period`), déjà conservée au point 5 quater.
  - Si les modules restent : rejeter la revente et la limitation des changements, et se contenter de mesurer l'épuisement. Ne pas ajouter de troisième terme de conservation : fondre « stock de départ » et « créé avec le monde » en un seul terme, « créé hors extraction ». Il compterait les stocks des stations à la génération, plus le module de chaque vaisseau créé, à partir de l'ordre de création.

### 🟡 4. L'amarrage : le flou des refus se règle en supprimant des codes, pas en écrivant des règles d'emploi - Gravité : majeur (M4 de l'étape 5, renforcé)
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 327-333, 358, 916, 1162, 1226, 1233. Compréhension 6 et 12 (phase de l'amarrage) ; Critique Major 14 (ordre du CUJ E) et Nit 16.
* **Écart :**
  - L'amendement ajoute 16 codes de refus (ligne 916). Selon l'étape 6, `NOT_DOCKED`, `NOT_AT_STATION` (redéfini à la ligne 916 en « pas amarré à une station »), `STATION_NOT_HERE` et `NOT_AT_ORDER_STATION` se recouvrent, sans règle d'emploi. Et l'ordre des contrôles n'est fixé que pour `PlaceOrder`.
  - Écrire une règle d'emploi par code, et un ordre des contrôles pour cinq ordres, c'est ajouter encore du texte pour une mécanique que J1 ne produit pas (une station au plus par système, ligne 332).
* **Raison et recommandation :**
  - Retenir l'alternative AF (a), comme le proposait l'étape 5. `Dock`, `Undock`, `ALREADY_DOCKED`, `NOT_DOCKED`, `SHIP_DOCKED` et `STATION_NOT_HERE` disparaissent, et la question de la phase avec eux.
  - Si l'amarrage reste, retirer au lieu d'ajouter. Supprimer `NOT_DOCKED` et `NOT_AT_ORDER_STATION`, et n'employer que `NOT_AT_STATION`, qui existe déjà. L'ordre des contrôles de chaque autre ordre tient alors en une ligne.
  - La fuite de présence relevée par le Critique Major 9 ne disparaît pas avec AF (a) : voir le constat 7.

### 🟡 5. Le test de la cible exige plus que l'ADR 0014, et ce supplément pousse à ajouter du comportement et du temps de CI - Gravité : majeur (nouveau)
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 436, 438, 1164 (S9), 1169 ; ADR 0014, ligne 19. Critique Major 7 et 8 ; Compréhension 13.
* **Écart :**
  - L'ADR 0014 demande que chaque ordre nouveau soit envoyé et accepté au moins une fois. La cible exige en plus « `Transfer` dans les deux sens », « `PlaceOrder` des deux côtés » et « au moins un ordre y expire » (vérifié par le synthétiseur).
  - Pour satisfaire ce supplément, l'étape 7 propose deux ajouts. Le premier donne au transporteur une logique de plus : « garder une partie au hangar quand le carnet est trop mince » (Major 7). Le second allonge S9 au-delà de 28 800 ticks, sur un monde de 60 systèmes (Major 8), alors que la durée des parties pose déjà problème (M5 de l'étape 5).
* **Raison et recommandation :** répondre par une substitution et un réglage de test, sans rien ajouter.
  - (a) Le transporteur vend toujours depuis son hangar : à l'arrivée, `Transfer` vers le hangar, puis `PlaceOrder` avec la source `HANGAR` (champ déjà prévu, ligne 891). Il n'a plus qu'un chemin de vente au lieu de deux, et le mineur reste seul à vendre depuis la soute. Les deux sens de `Transfer` et les deux sources sont alors joués sans nouvelle branche.
  - (b) `compat_j1.construire_tunables` fixe déjà à 0 les frais et le loyer des réglages de test (ligne 1169). Y fixer aussi une durée d'ordre courte : S9 peut alors raccourcir, au lieu de s'allonger.
  - Rejeter l'allongement de S9 et la logique du « carnet trop mince ». À défaut, ramener le test à la lettre de l'ADR 0014.

### 🟡 6. Carnet croisé par la consommation : la réponse la plus simple réutilise le rapprochement - Gravité : majeur (nouveau)
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 301, 342-347, 1217, 1226-1231. Critique Major 1 (hors « retrait seulement »).
* **Écart :** le constat de l'étape 7 est fondé, loyer ou pas. La marche de la station se recalcule quand son stock change (consommation, livraisons). Un ordre d'acteur déjà en file peut alors se retrouver croisé avec elle. Les trois options de l'étape 7 :
  - (b), arrêter la marche au prix du meilleur ordre opposé, lie le calcul de `schema` (ADR 0016) à l'état des files de `core` ;
  - (c), accepter le croisement, laisse un carnet trompeur, à l'inverse du but de l'amendement, et ajoute un invariant de test ;
  - (a), rapprocher après chaque changement de stock, ajoute un déclencheur si on la prend au pied de la lettre.
* **Raison et recommandation :** retenir (a) sous sa forme la plus courte. Au début du rapprochement de chaque tick (ligne 342), la marche recalculée de chaque station est traitée comme un ordre nouveau, par la même fonction de `matching.py`. Cela ajoute une phrase et aucun mécanisme. Un croisement dû à la consommation (au règlement, ligne 1231) dure alors au plus un tick. Rejeter (b) et (c).

### 🟡 7. Fuite de présence par les carnets : l'assumer par écrit, et la réduire en rendant des champs privés - Gravité : majeur (nouveau)
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 382, 388, 390, 500, 881, 905, 923. Critique Major 9.
* **Écart :** la fuite existe avec ou sans amarrage, dès qu'un ordre exige d'être sur place. Parmi les parades de l'étape 7, « montrer un ordre nouveau après un délai » ajouterait une règle de temps à l'observation.
* **Raison et recommandation :**
  - Ajouter une phrase de « conséquence assumée », sur le modèle de la ligne 382 (texte d'origine), avec l'accord du propriétaire.
  - Rendre privés les champs publics de `OpenOrder` que l'observation agrégée par niveaux (alternative AE) n'expose jamais : `id`, `arrival_tick`, `rank` (ligne 881). C'est une correction par retrait.
  - Rejeter le délai d'affichage.
  - Réduire `Holder` à « station ou acteur » serait aussi un retrait, et réglerait le N6 de l'étape 5. Mais cela va contre l'objectif 6 amendé (ligne 104), voulu par le propriétaire : à lui de choisir.

### 🟡 8. Fourchettes obligatoires : les corriger, mais sans borne par objet - Gravité : majeur (nouveau)
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 372, 489-491, 1179. Critique Major 3 et Nit 35 ; Compréhension 2 (partie destruction).
* **Écart :**
  - Corriger la ligne « destruction » est indispensable, quel que soit le périmètre retenu. Avec les retraits des constats 1 et 2, elle se réduit d'elle-même à « taxes + achats aux stations (paiements depuis le séquestre) ».
  - L'étape 7 ouvre aussi la question d'une borne d'émission par objet : avec le plasma (prix de base 400), la borne commune devient vingt fois trop large.
* **Raison et recommandation :**
  - Accepter la nouvelle définition de la destruction et de `destruction_tax_gap`.
  - Remonter dans le point 8 la mention « coefficient maximal compris », qui n'est aujourd'hui qu'à la ligne 1179.
  - Rejeter ou reporter la borne par objet. Écrire en une phrase que la borne commune perd en finesse, et que ce choix sera revu si le panneau ne détecte plus rien d'utile.

### 🟡 9. Ordre sur un objet qu'une station n'échange pas : trancher par un refus, presque gratuit - Gravité : majeur (nouveau)
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 294, 412, 699, 878, 916, 946, 1233. Compréhension 5.
* **Écart :**
  - La question est réelle, et des tests protégés en dépendent.
  - Autoriser ces ordres ferait grossir l'observation : jusqu'à 17 objets par station au lieu de 8 ou 9. Il faudrait aussi redéfinir la « file de station » de l'objectif 9 et le contenu de `books_for`. Tout cela pour un usage dont l'alternative AA a montré qu'il n'existe pas.
* **Raison et recommandation :**
  - Refuser `PlaceOrder` sur un objet absent de `Station.trades`, un champ déjà prévu (ligne 878). Cela coûte un code de refus, mais l'observation reste bornée et l'objectif 9 reste défini.
  - Une fois les modules retirés (constat 3), la question de la revente d'un module disparaît.

### 🟡 10. La mesure dans la tâche de CI conforte la solution la plus simple pour `panneau` - Gravité : majeur (M5 de l'étape 5, légèrement renforcé)
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 394, 502, 528, 1182, 1187. Critique Nit 8.
* **Écart :** l'étape 7 rappelle que les 7,4 minutes ont été mesurées sur le portable, avant le marché à files. Aucune mesure ne justifie donc encore le découpage de `panneau` en trois tâches, avec artefacts et `if: always()`, dans un chemin protégé.
* **Raison et recommandation :**
  - Mesurer d'abord dans la tâche de CI, après le point 8 septies.
  - Ne découper `panneau` que si relever `timeout-minutes`, ou raccourcir la partie de comparaison, ne suffit pas.
  - Dire ce que devient l'objectif « sous 5 minutes » de M2.

### 🟢 11. Marques d'amendement : ne pas en ajouter de nouvelle - Gravité : mineur
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 12-14, 86, 94, 112, 116, 126. Critique Major 20.
* **Écart :** l'étape 7 propose une nouvelle marque, « (amendement N, remplacé) ». La convention suffit déjà : « précisé » vaut « sauf ce que l'amendement remplace explicitement » (ligne 14), et l'objectif 8 en donne la forme : « (amendement 1, précisé : remplace le texte d'origine) » (ligne 112).
* **Raison et recommandation :** appliquer cette forme aux objectifs 1, 3, 9 et 12. Accepter les retraits proposés : la marque en gras qui répète le titre, et les variantes « (précisé) » seules ou datées. Rejeter la nouvelle marque.

### 🟢 12. Vocabulaire : ne corriger que les endroits ambigus - Gravité : mineur
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 51, 150, 344, 438 ; lignes 131, 286, 360. Critique Major 16 à 19.
* **Écart et recommandation :**
  - Major 16 (« ordre ») : définir « ordre de marché » une fois, ligne 51, et ne corriger que les lignes 150, 344 et 438, sans réécrire chaque occurrence du mot.
  - Major 17 (« rencontrer ») : une phrase de définition, à accepter.
  - Major 18 (remplacer « marche » par « échelle ») : un renommage gratuit, qui supprime une confusion et s'aligne sur `ladder_*`. À accepter.
  - Major 19 (« séquestre » et « portefeuille ») : à accepter.
  - Aucun de ces points ne change le poids de l'amendement.

### 🟢 13. « Raison du prix » et écran de station : régler par retrait - Gravité : mineur
* **Relecteur :** `egm-zoom-out`
* **Passages :** lignes 143, 446, 449, 462, 468. Critique Major 15 ; Compréhension 8.
* **Écart et recommandation :**
  - Déclarer la « raison du prix » (ligne 449) retirée : la lecture des files la remplace (objectif 6, ligne 104). La garder obligerait à définir une « habitude » de la station, sur un prix qui est devenu « dernière exécution ».
  - Pour le prix affiché d'un couple jamais échangé : employer le meilleur bloc de la station, déjà calculé, sans règle nouvelle.
  - Aligner l'objectif 20 sur les onglets de la ligne 468.

### 🟢 14. Les corrections rédactionnelles ne changent pas le poids, et la liste du glossaire mesure la taille de l'amendement - Gravité : mineur
* **Relecteur :** `egm-zoom-out`
* **Passages :** ligne 1148. Critique Major 4, 5, 10 à 13 et 21, Nit 1 à 3, 6, 7, 11 à 15 et 17 à 34 ; Compréhension 1 à 3 et 8 à 11.
* **Écart :** ces constats rejoignent M8, M9, M10, N1, N2 et N8 de l'étape 5, sans en changer le poids. Ce sont des corrections de renvois, de numéros de scénarios, de statuts d'ADR, de vocabulaire et de doublons, peu coûteuses, à accepter telles quelles.
* **Raison et recommandation :**
  - La liste du glossaire du point 8 ter compte déjà une vingtaine d'entrées nouvelles, et l'étape 6 en ajoute une douzaine à corriger. C'est une mesure directe de la surface de l'amendement. Avec les retraits des constats 1 à 4 et 11, au moins huit entrées tombent : amarrage, retrait seulement, loyer, frais de mise en file, durée d'un ordre, module, sorte d'objet, registre des cadres.
  - Pour l'objectif 4 (M9 de l'étape 5), le remède le moins cher est de rétablir l'ancien S4 avec une ressource d'une sorte existante, plutôt que de réécrire l'objectif. Sans modules, une sorte n'impose plus de code propre.

---

## Tri des recommandations des étapes 6 et 7

| Recommandation | Décision |
| :-- | :-- |
| **À accepter telles quelles** | |
| Redéfinir la destruction (Critique Major 3, en partie) | accepter |
| Une seule mesure pour l'objectif 9 (Critique Major 4, Compréhension 2) | accepter |
| Renvois vers les bons scénarios (Critique Major 5, Compréhension 1) | accepter |
| Corrections rédactionnelles (Critique Major 10 à 13, 15, 17 à 19 et 21, et les Nits ; Compréhension 3 et 8 à 11) | accepter |
| **À réduire** | |
| Carnet croisé (Critique Major 1) | option (a), en réutilisant le rapprochement (constat 6) |
| « Ordre de marché » (Critique Major 16) | une définition, et trois endroits seulement |
| Refus de l'amarrage (Compréhension 6) | supprimer des codes plutôt qu'écrire des règles d'emploi (constat 4) |
| Fuite de présence (Critique Major 9) | phrase assumée, et champs rendus privés (constat 7) |
| Marques d'amendement (Critique Major 20) | forme existante, sans nouvelle marque (constat 11) |
| **À reporter** | |
| Borne d'émission par objet (Critique Major 3) | reporter (constat 8) |
| Découpage de `panneau` (M5 de l'étape 5) | attendre une mesure dans la CI (constat 10) |
| **À rejeter** | |
| Vue publique ou annulation automatique des ordres en retrait seulement (Critique Major 1) | rejeter (constat 1) |
| Nouveau calcul des frais, en deux variantes (Critique Major 2) | rejeter, et retirer les frais (constat 2) |
| Revente des modules, ou limitation des changements (Critique Nit 9) | rejeter (constat 3) |
| Logique « carnet trop mince » du transporteur (Critique Major 7) | rejeter, et la remplacer par le constat 5 |
| Allongement de S9 (Critique Major 8) | rejeter, et fixer une durée d'ordre courte en test (constat 5) |
| Délai d'affichage des ordres (Critique Major 9) | rejeter (constat 7) |
| Nouvelle marque d'amendement (Critique Major 20) | rejeter (constat 11) |
| **Réglées par les retraits des constats 1 à 4** | |
| Critique Major 2, 6 et 14, Nit 4, 5, 9, 10 et 16 ; Compréhension 4, 7, et 12 en grande partie | disparaissent |
| Critique Major 3, 7, 8 et 19 ; Compréhension 5, 6 et 13 | se réduisent |

---

## À retenir pour le propriétaire

- **Le verdict de l'étape 5 se renforce.** Selon le relecteur, la plupart des problèmes nouveaux trouvés par la compréhension et la revue critique viennent du loyer, des modules, de l'amarrage et des frais. Les réparer un par un alourdirait encore l'amendement. Les retirer règle d'un coup une quinzaine de constats.
- **Deux replis tombent.** Garder le loyer ou les frais « en simplifiant » ne suffit plus. Tel qu'il est écrit, le loyer casse le carnet, et les frais s'évitent avec un prix limite bas. Si le propriétaire les garde, les versions minimales des constats 1 et 2 deviennent obligatoires.
- **À corriger quel que soit le périmètre :** la ligne « destruction » des fourchettes (constat 8), le carnet croisé par la consommation (constat 6), la règle pour un objet hors `Station.trades` (constat 9), la fuite de présence (constat 7), et les corrections rédactionnelles des étapes 6 et 7.
- **À trancher par le propriétaire :** réduire ou non `Holder` (constat 7), et accepter ou non la conséquence assumée sur la présence.
