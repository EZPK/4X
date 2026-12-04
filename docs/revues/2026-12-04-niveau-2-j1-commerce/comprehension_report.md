Revue de compréhension : `/home/ezpk/Projects/4X/docs/designs/niveau-2-j1-commerce.md` (lignes 1-225 et 226-406). J'ai lu le document et le glossaire en entier, les ADR 0011 et 0012 et les deux maquettes. J'ai consulté des extraits du niveau 1, du niveau 2 de M1 et de `tunables.toml`.

**Bilan : 0 Blocker, 6 Major, 10 Nit.** J'ai pu paraphraser chaque section.

## What this proposes

J1 rend les prix des stations variables. Chaque station garde un stock de chaque objet. Son prix descend en ligne droite de 150 % du prix de base (station vide) à 50 % (stock plein), puis remonte parce qu'elle consomme une part de son stock tous les 500 ticks.

Le joueur peut acheter ce qui a été livré à une station et le revendre ailleurs. Un écran Marché lui montre les stations par distance, sans désigner la meilleure, et une fenêtre d'analyse montre l'historique des prix. Une liste unique d'objets, dans les réglages, remplace les prix par minerai, pour préparer la fabrication (J2). Le codage attend que le propriétaire accepte la nouvelle règle de conservation des biens (ADR 0011).

## How the existing system works, per this document

Le monde ne connaît que deux minerais. Chaque station les achète à un prix fixe, et une vente crée de l'argent, moins une taxe de 10 %. On ne peut rien acheter, et un minerai vendu sort du décompte des biens.

La touche `v` vend toute la soute, et le cadre « Prochaine étape » dit au joueur où aller. Les PNJ suivent la politique `scripted_miner` et n'ont vendu qu'un seul minerai dans la partie générée.

## Findings

### Major

1. **Major : objectif 9 (l. 43-44), avec l. 168, 290 et 332. Les fourchettes annoncées sont absentes.**
   L'objectif dit que la masse monétaire, l'émission, la destruction et les prix restent « dans des fourchettes fixées par ce document ». Le document ne donne ni valeur ni formule complète. Il dit seulement que les fourchettes sont « recalculées », et que le prix le plus haut vaut le prix de base multiplié par `price_high_bp`. Un lecteur ne peut pas savoir ce que le contrôle obligatoire acceptera.

2. **Major : J2 à J4 (l. 54-56, 64, 176). Le lien avec M6 n'est pas expliqué.**
   Le §11 du niveau 1 place dans M6 le « marché entre joueurs, corporations et permissions, pirates scriptés ». Ce document place les échanges entre joueurs en J2, les pirates en J3 et les entreprises en J4. La ligne 64 dit que le découpage n'est pas encore dans le niveau 1, mais pas qu'il recouvre M6. Comme le niveau 1 « fait foi en cas d'écart » (l. 6), un nouveau lecteur conclut que ces non-objectifs sont faux.

3. **Major : « prix affiché » (l. 151, 302-308, 330, 336). Le terme n'est pas défini.**
   `market.py` doit donner le prix affiché, la recette et le coût, mais la formule ne donne que les deux derniers. Le prix affiché peut être la droite arrondie, la prochaine unité vendue `C(q+1) − C(q)` ou la prochaine unité achetée `C(q) − C(q−1)`. L'avant ou l'après taxe n'est pas précisé non plus. Les PNJ, l'écran et l'historique en dépendent.

4. **Major : objectif 6 et « la raison du prix » (l. 37, 78, 365). Le mécanisme n'existe que dans l'image.**
   Les textes « elle en a trop : prix bas » et « elle en manque : prix haut » n'apparaissent que sur la maquette. Aucun seuil ne dit quand passer de l'un à l'autre, ni ce qui s'affiche entre les deux.

5. **Major : fenêtre d'analyse (objectif 12, l. 49-50 ; l. 385-386). Une partie des fonctions n'est ni montrée ni expliquée.**
   - L'objectif demande des bougies, une moyenne mobile et l'écart entre stations. La maquette, dite validée, ne montre que les courbes et les volumes.
   - La touche `o` « outils » n'est pas expliquée. Je suppose qu'elle affiche ces fonctions.
   - La durée de la moyenne mobile n'est pas fixée.
   - L'écart entre stations manque dans la description de `chart.py`.

6. **Major : « Limite » (l. 128). La phrase a deux lectures.**
   « Avec cinq joueurs de plus, les réglages voisins donnent des prix nettement plus instables. » On ne sait pas ce que sont les réglages « voisins », ni si les réglages retenus tiennent avec cinq joueurs de plus. Or c'est ce qui décide s'il faut les revoir.

### Nit

7. **Nit : maquette du marché et tableau des réglages (l. 121, 155).** Les chiffres de la maquette correspondent à un stock plein de 12 000, pas de 16 000. Avec les prix de base actuels de `ore_b` (15 et 12), 12 000 redonne exactement 12 127 et 20 286. Un lecteur qui vérifie sa compréhension du prix sur l'image conclut qu'il s'est trompé. Une phrase suffit : « chiffres d'illustration, calculés avec un ancien réglage ».

8. **Nit : « environ 11 % » (l. 121).** Le point de départ manque. Une soute pleine retire 12,5 points du prix de base, soit 8 % du prix d'une station vide et 12,5 % d'un prix égal au prix de base.

9. **Nit : « Mesures » (l. 126).** « Entre le départ et l'arrivée » ne dit pas de quoi ; je suppose le trajet d'un vaisseau. « La station la mieux payée » semble vouloir dire « la station qui paie le mieux ». La simulation n'a ni lien ni emplacement.

10. **Nit : objectif 4 (l. 34).** « En place dans une station » se lit d'abord comme un adjectif, alors que c'est un verbe (« y place une quantité »). Le test met donc du stock dans une station, alors que les stations partent à 0 et ne revendent que ce qu'on leur a livré. Il faut dire que c'est une mise en place de test.

11. **Nit : objectif 8 (l. 41).** « Son numéro » : celui du vaisseau, du joueur ou de l'ordre ?

12. **Nit : renvois à M1 et M2 sans lien (l. 158, 168, 230, 323).** « Objectif 18 de M1 », « l'amendement 1 de M1 » et l'« examen » d'un ordre ne sont définis que dans le niveau 2 de M1, que l'en-tête ne lie pas. « L'action est dépensée » gagnerait à nommer le budget d'actions.

13. **Nit : consommation (l. 326).** « En fin de tick » sans « tous les `consumption_ticks` ticks » se lit comme une consommation à chaque tick.

14. **Nit : « points de base du prix de base » (l. 238).** Le mot « base » a deux sens dans la même expression. « En dix-millièmes du prix de base » serait clair.

15. **Nit : références vagues (l. 314, 316, 317, 343).** « Les réglages du tableau » et « les noms du tableau » ne disent pas lequel. « Cette liste » (l. 317) désigne les réglages publics, mais suit « la liste des objets ». La correction de la docstring de `plans_vides` n'a pas de raison donnée.

16. **Nit : plan de game design (l. 70).** Il est cité par le nom d'une branche, sans fichier ni lien.
