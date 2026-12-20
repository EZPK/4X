# ADR 0018 — Un circuit allégé pour les changements d'interface, et une charte de l'interface

- **Numéro :** 0018
- **Titre :** Un circuit allégé pour les changements d'interface, et une charte de l'interface
- **Statut :** acceptée
- **Date :** 2026-12-20 ; acceptée le même jour par le propriétaire
- **Décideur :** le propriétaire
- **Contexte :**
  - Depuis l'[ADR 0017](0017-essai-de-chaque-fonctionnalite.md), un changement de ce que voit le joueur suit tout le circuit de [§10](../designs/architecture-niveau-1.md#10-les-garde-fous-sur-le-code-écrit-par-lia) :
    1. un prototype jetable et son essai ;
    2. un amendement du document de niveau 2, rédigé avec `/egm:egm-draft` ;
    3. une revue EGM complète ;
    4. l'approbation ;
    5. une pull request de scénarios ;
    6. une pull request de fonctionnalité, essayée avant la fusion.
  - L'interface de J1 a déjà demandé l'amendement 1 de J1 et ses neuf pull requests. La session de test du 2026-12-19 a ensuite relevé dix thèmes de lisibilité, qui demanderaient un nouvel amendement complet.
  - L'essai du prototype du monde plus riche, le 2026-12-20, a produit une dizaine de retours sur l'interface : la carte, l'icône du vaisseau, celle des stations, la jauge de la soute, les colonnes du hangar, le minuteur des ordres, le curseur de la recherche. Chacun a été corrigé puis essayé de nouveau en quelques minutes. Le même jour, le propriétaire juge que le circuit pèse trop pour l'interface, et qu'il faut l'alléger pour itérer plus vite.
  - Ce qui fixe l'interface est aujourd'hui dispersé :
    - l'[ADR 0006](0006-client-retro-8-bits.md) (le style rétro 8 bits), l'[ADR 0007](0007-liens-de-la-carte-en-braille.md) (les liens en Braille) et l'[ADR 0012](0012-courbes-en-braille-et-icones.md) (les courbes et les icônes d'unités) ;
    - le niveau 2 de M1, point 7 ter (la palette, la disposition, la carte) ;
    - le niveau 2 de J1, point 7 (la carte, les icônes, les cadres, les couleurs) ;
    - les maquettes validées de `docs/designs/maquettes/` ;
    - le scénario « La disposition de la carte… » de `ecrans.feature`, qui fixe la place réservée à chaque système.

    Rien ne réunit les icônes, les couleurs et les touches. Le même jour, le propriétaire trouve l'interface parfois trop verbeuse. Il demande qu'elle privilégie les icônes, que l'iconographie soit unifiée dans tout le jeu, et qu'un document de design général de l'application fixe le code couleur et les icônes.
  - Ce que protègent les garde-fous de §10 : les règles du jeu (le noyau, ses invariants de déterminisme, la conservation des biens), le circuit lui-même (la CI, les chemins protégés) et les secrets. Un changement qui ne touche que la présentation du client n'atteint aucun de ces points : le client n'appelle jamais `step`, et les contrats d'imports le vérifient. Le paquet `clients` contient pourtant aussi ce qui n'est pas de la présentation : l'hôte des PNJ (`clients/npc_host.py`), et la composition des ordres envoyés (`clients/market.py`).
- **Options :**
  - **(a) Statu quo :** chaque changement d'interface suit le circuit complet.
  - **(b) Un circuit allégé, et une charte de l'interface hors des chemins protégés :** le changement est codé et essayé directement sur sa branche de fonctionnalité, et la même pull request met la charte à jour. Pas d'amendement, pas de scénarios, pas de revue EGM. Le propriétaire valide par l'essai, puis par la fusion.
  - **(c) Le même circuit allégé, mais une charte protégée, dans `docs/designs/` :** chaque changement de la charte passe par une pull request protégée et sa revue EGM, en plus de la pull request de fonctionnalité. C'est plus sûr, mais on retrouve deux pull requests et une revue par changement.
  - **(d) Un circuit allégé, sans document :** le code et les captures font foi. C'est le plus rapide, mais rien n'unifie les icônes, les couleurs et les touches : c'est justement ce que le propriétaire demande.
- **Décision :** l'option (b), choisie par le propriétaire le 2026-12-20.
  - **Ce qu'est un changement d'interface.** Il ne change que la façon dont le client montre l'observation et reçoit le clavier et la souris : la disposition, les cadres, les onglets, les couleurs, les icônes, les textes, les touches, la souris, l'aide.
    - Il ne touche que ces fichiers :
      - `src/fourx/clients/`, sauf `clients/npc_host.py` ;
      - `src/fourx/tools/essai.py` (les situations d'essai) ;
      - les tests de ces fichiers qui sont hors des chemins protégés : `tests/clients/` sauf `test_npc_host.py`, `tests/tools/test_essai.py`, `tests/test_point_d_entree.py` (pour les situations), `tests/aide_carte.py`, et `test_disposition_et_grille_de_la_carte` dans `tests/proprietes/test_proprietes.py` ;
      - `docs/interface/` : la charte et ses captures.
    - Il ne change ni le protocole, ni l'observation, ni les règles, ni les PNJ, ni les ordres que le client envoie pour une action : lesquels, et comment il les compose (par exemple le découpage d'une vente de cargaison mêlée, ou une valeur choisie sans que le joueur la voie). Dans `src/fourx/clients/`, ce qui compose les ordres (`ClientModel.send` et `ClientModel.sell_all` de `clients/model.py`, la construction des ordres de `clients/market.py`) ne change donc que par le circuit complet. Le joueur n'y gagne aucune action nouvelle, et aucune information que l'observation ne lui donne pas déjà. Par exemple, un onglet qui montre autrement ce que l'observation donne déjà est un changement d'interface ; un onglet qui permet des ordres nouveaux, comme la gestion d'une flotte, ne l'est pas.
    - Si le changement demande de modifier un autre fichier, ou fait échouer un scénario (des scénarios protégés vérifient des textes au caractère près, par exemple les refus traduits), ce n'est pas un changement d'interface. L'agent de code s'arrête et le signale au propriétaire, qui l'envoie au circuit complet de §10 (amendement, revue EGM, scénarios), ou à une pull request de scénarios. Si le propriétaire le décide, la branche devient le prototype local du circuit complet (`essai-<sujet>`, jamais poussée). En cas de doute, l'agent de code demande au propriétaire.
    - Un changement qui demande une information nouvelle dans l'observation, ou un ordre nouveau, suit le circuit complet. Sa partie interface suit la charte.
  - **Le circuit allégé.**
    1. À la demande du propriétaire, l'agent de code code le changement sur une branche de fonctionnalité, avec une situation d'essai, nouvelle ou existante. Il n'y a pas de prototype jetable : la branche est à la fois le prototype et le changement.
    2. Le propriétaire l'essaie avec `make essai`. Les retours se corrigent sur la même branche, jusqu'à ce qu'il soit satisfait. Un changement sans effet visible (la charte seule, un test) ne demande pas d'essai.
    3. La pull request de fonctionnalité contient le code, les tests et la mise à jour de la charte. Sa description commence par les retours de l'essai et les décisions prises, donne la commande `make essai NOM=<situation>`, puis la liste des fichiers modifiés, pour que le propriétaire vérifie qu'ils sont tous dans la liste ci-dessus. Elle n'est précédée ni d'un amendement, ni d'une pull request de scénarios. Elle ne touche aucun chemin protégé : elle ne reçoit donc pas de revue EGM.
    4. Les contrôles obligatoires ne changent pas : linter, typage, tests, scénarios, contrats d'imports, mutation sur les modules modifiés. Un nouveau module de dessin n'est pas exclu de la mutation, car `setup.cfg` est protégé, mais il n'a pas de score précédent à tenir. Seul le propriétaire fusionne.
  - **La charte de l'interface.** C'est un document vivant, hors des chemins protégés : `docs/interface/charte.md` (nom confirmé par le propriétaire le 2026-12-20). Elle fait foi pour la présentation, et contient :
    - **les principes :**
      - une icône plutôt qu'un mot, quand l'icône est dans la charte ;
      - des textes courts ;
      - rien ne se lit à la couleur seule ;
      - une touche a un seul sens dans tout le jeu ;
      - la zone active est toujours visible ;
      - le clavier suffit à tout faire, et la souris sert partout ;
    - **la palette :** les seize couleurs et le sens de chacune ;
    - **l'iconographie :** une seule table de toutes les icônes du jeu, avec leur symbole simple, leur sens et l'endroit où elles servent ;
    - **le lexique des touches :** chaque touche, son action, et les écrans où elle sert ;
    - **les écrans :** la liste des cadres de chaque écran, et une capture de référence de chacun, en SVG, dans `docs/interface/captures/`. Les captures sont produites par un test de `tests/clients/`, qui lance l'application Textual sur une partie préparée et enregistre l'écran (`save_screenshot`) : aucune commande nouvelle, ni dans le `Makefile` ni dans `fourx.__main__`. Elles arrivent avec la première pull request d'interface qui change un écran ;
    - **les situations d'essai** ajoutées par des changements d'interface. Le tableau du point 9 bis du niveau 2 de J1 garde les situations qu'il liste déjà.

    Une pull request d'interface modifie toujours la charte : la liste des fichiers de sa description le montre. Une pull request du circuit complet qui la modifie le dit en tête de sa description.
  - **La transition.** Tant que la charte n'est pas fusionnée, le point 7 ter du niveau 2 de M1 et le point 7 du niveau 2 de J1 font foi pour la présentation, et aucun autre changement d'interface ne passe avant la première pull request d'interface. La pull request qui accepte cette ADR est protégée : elle ne peut contenir ni la charte, hors des chemins protégés, ni un test. Viennent ensuite, dans cet ordre :
    1. **La première pull request d'interface.** Elle crée la charte à partir de ce qui existe : le point 7 ter du niveau 2 de M1, le point 7 du niveau 2 de J1, la planche des couleurs et des icônes (`docs/designs/maquettes/couleurs-j1a1.png`) et les icônes de `clients/units.py`. Elle ajoute aussi à `tests/clients/test_force_layout.py` un test qui reprend les contraintes du scénario « La disposition de la carte… » : les réglages de test avec 12 systèmes (`systems_min` = `systems_max` = 12, comme l'étape partagée de `steps_partie.py`), graine 1, les systèmes de l'observation, chaque système placé une fois, dans le carré, sans recouvrement des boîtes de `force_layout` (`LARGEUR_BOITE`, `HAUTEUR_BOITE`), et deux appels qui donnent la même disposition. Elle ne contient ni captures, ni aucun autre changement, et donc pas d'essai.
    2. **Une pull request de scénarios** retire ce scénario. Elle retire l'étape de la disposition et ses constantes, qui ne servent qu'à lui, et l'alternative « à 12 systèmes » de l'étape partagée de `steps_partie.py` si plus aucun scénario ne l'emploie. Elle garde les étapes partagées, et ne touche pas à la liste des scénarios en attente. Ensuite seulement, un changement d'interface peut changer la place réservée à chaque système sur la carte.

    Le monde plus riche garde le circuit complet : il change les règles, l'observation et les ordres. Son amendement, une pull request protégée, peut avancer pendant la première pull request d'interface. Sa pull request de scénarios vient après celle qui retire le scénario de la disposition, puisqu'une seule pull request de chaque type est ouverte à la fois.
  - **Les documents de niveau 2.** Ils gardent ce que le joueur peut faire et savoir. Une fois la charte fusionnée, leurs phrases sur la présentation (le point 7 ter de M1, le point 7 de J1) et les maquettes de `docs/designs/maquettes/` deviennent de l'historique et ne font plus foi. Le reste de ces points (le protocole, le déterminisme, les dépendances, ce que le joueur peut faire et savoir) reste en vigueur. La pull request qui accepte cette ADR y ajoute un renvoi, et un autre au plan détaillé de M1, là où il fixe le scénario de la disposition.
  - **Ce qui ne change pas :**
    - le circuit complet du noyau, des règles, de l'économie, des PNJ, des ordres et du protocole ;
    - l'essai avant la fusion de l'ADR 0017 ;
    - le critère de sortie de §11, et la partie de fin de jalon quand §11 en prévoit une ;
    - la liste « Ne jamais » et les règles « Code » de `CLAUDE.md`.
- **Conséquences :**
  - §10 gagne un paragraphe « Changement d'interface », qui définit le changement et son circuit. Une pull request d'interface est une pull request de fonctionnalité : la règle « une seule pull request de chaque type ouverte à la fois » s'applique. La pull request de scénarios peut aussi retirer un scénario. La liste des chemins protégés ne change pas.
  - `CLAUDE.md` gagne les mêmes règles, et le glossaire gagne « changement d'interface » et « charte de l'interface ».
  - L'[ADR 0017](0017-essai-de-chaque-fonctionnalite.md) est complétée par celle-ci pour les changements d'interface.
  - L'amendement de lisibilité de J1, prévu après le monde plus riche, passe par ce circuit pour tout ce qui ne demande ni information ni ordre nouveaux.
  - Risques :
    - **Une règle du jeu entre par un changement présenté comme un changement d'interface.** La liste des fichiers autorisés limite ce risque, et la description de la pull request la donne au propriétaire. Aucun outil ne la vérifie encore : le contrôle de garde ne signale que les chemins protégés, et les contrats d'imports laissent `clients` importer `schema` et `policies`. Une pull request protégée ultérieure, sur `.github/`, fera poser par le contrôle de garde une étiquette « interface seule » quand une pull request ne touche que les fichiers autorisés. Une fois ce contrôle en place, une pull request d'interface sans cette étiquette suit le circuit complet.
    - **L'interface dérive sans relecture.** Les garde-fous sont l'essai du propriétaire avant chaque fusion, la charte et les tests du client.
  - Coût : écrire la charte une fois, puis la tenir à jour dans chaque pull request d'interface.
- **Condition de révision :**
  - un changement fusionné par le circuit allégé casse une règle ou un invariant ;
  - ou la charte ne décrit plus le jeu : ses captures ne correspondent plus à ce qu'on voit ;
  - ou le propriétaire constate que des décisions d'interface se perdent.
- **Section du niveau 1 modifiée :** §10 (la pull request de scénarios, qui peut retirer un scénario ; un paragraphe « Changement d'interface » après « Trois types de pull request » ; un renvoi dans le circuit des documents de niveau 2) ; dans le plan de M0, le texte de `CLAUDE.md`, que `CLAUDE.md` reprend. Modifiées dans la pull request qui accepte cette ADR.
