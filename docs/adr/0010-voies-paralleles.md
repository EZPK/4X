# ADR 0010 — Quatre voies en parallèle plutôt qu'une suite unique de jalons

- **Numéro :** 0010
- **Titre :** Quatre voies en parallèle plutôt qu'une suite unique de jalons
- **Statut :** proposée
- **Date :** 2026-12-03
- **Décideur :** le propriétaire
- **Contexte :**
  - *Le cadre.* Le §11 du niveau 1 découpe le projet en une suite unique de jalons, M0 à M6, chacun avec son document de niveau 2 et son critère de sortie. `docs/feuille-de-route.md` n'a qu'un « Jalon en cours ». Les Non-Goals du niveau 1 excluent « le lore, les noms et l'univers ».
  - *Le constat du propriétaire (2026-12-03).* Après M1, les règles du jeu ne s'étoffent qu'à M6 (marché entre joueurs, corporations, pirates). M2, M3 et M5 sont de l'outillage ou de l'infrastructure, M4 est de l'entraînement : jusqu'à M6, le jeu reste la tranche 0. Le propriétaire veut avancer en parallèle sur l'infrastructure, les fonctionnalités du jeu, l'entraînement et l'univers.
  - *Ce qui en découle.* Un mineur entraîné sur la tranche 0 est à réentraîner quand les règles changent. Le transport n'a pas besoin d'un jeu plus riche pour avancer. Aucun jalon ne produit aujourd'hui les noms de `docs/noms-valides.md`.
  - *Les limites du circuit.* Une seule pull request de chaque type (scénarios, fonctionnalité, protégée) est ouverte à la fois (`CLAUDE.md`), et le propriétaire est le seul relecteur.
- **Options :**
  - **(a) Une suite unique, où des jalons de jeu alternent avec les autres (J1, M3, J2, M4…) :** la feuille de route reste simple, et le propriétaire relit un sujet à la fois ; mais chaque sujet attend la livraison du précédent.
  - **(b) Quatre voies, chacune avec sa suite de jalons et son jalon en cours :** un sujet bloqué n'arrête pas les autres ; mais certaines dépendances entre voies demeurent, les pull requests de même type passent toujours l'une après l'autre, et le propriétaire relit des sujets différents en même temps.
  - **(c) Une suite unique, où chaque jalon porte aussi un incrément de jeu :** aucune structure nouvelle ; mais chaque document de niveau 2 grossit, et sa revue mêle des sujets sans lien.
- **Décision :** proposée : l'option (b). Le propriétaire a donné son accord de principe en session le 2026-12-03 ; la décision ne vaut qu'au passage de cette ADR au statut « acceptée ».
  1. **Les voies et leurs jalons.** M3 à M6 gardent leur identifiant et leur critère de sortie. M0 à M2 n'ont pas de voie.

     | Voie | Jalons |
     | :-- | :-- |
     | infrastructure | M3 (transport WebSocket), puis M5 (serveur persistant, migrations, déploiement des joueurs IA) |
     | jeu | J1, J2… (chacun ajoute une tranche de jeu après la tranche 0), puis M6 (marché entre joueurs, corporations, pirates) |
     | entraînement | M4 (environnement d'entraînement, mineur entraîné, MLflow) |
     | univers | U1, U2… (chacun livre des documents : lieux, objets, factions, histoire) |

     Chaque jalon J ou U a, comme les autres, un document de niveau 2, une revue EGM et un critère de sortie.
  2. **Les pull requests ouvertes.** La règle ne change pas : une seule de chaque type à la fois, toutes voies confondues.
  3. **Les dépendances obligatoires.**
     - M5 vient après M4 : son critère de sortie, le CUJ 6 du niveau 1, déploie un joueur IA au verdict favorable.
     - M6 vient après M5 : son scénario réunit un humain et un joueur IA.
     - M4 fixe la `rules_version` sur laquelle il entraîne. Avant le déploiement de M5, le mineur est réentraîné et jugé de nouveau sur les règles à déployer, si elles ont changé entre-temps : le serveur refuse un joueur IA aux versions incompatibles.
  4. **L'univers.** L'agent de code propose ; un nom propre n'entre dans `docs/noms-valides.md` qu'après la validation du propriétaire.
  5. **Le départ.** J1 et U1 démarrent après la livraison de M2. M3 démarre une fois J1 et U1 démarrés, sans attendre leur livraison. M4 démarre après la livraison de J1, pour entraîner sur un jeu plus riche que la tranche 0.
  6. **Les premiers jalons.** J1 porte sur le commerce, U1 sur le cadre du monde et les noms. Leurs critères de sortie sont au §11 du niveau 1.
  7. **Avant M5.** À partir de M5, changer les règles demande une migration du monde en ligne (§7 du niveau 1). Le propriétaire fixe les jalons J à livrer avant M5 quand il approuve le niveau 2 de M5.

  Le propriétaire a tranché les points 5 (départ de M4), 6 et 7 en session le 2026-12-04.
- **Conséquences, dans la pull request qui accepte cette ADR :**
  - *niveau 1 :* les Non-Goals n'excluent plus l'univers ; le CUJ 3 (« les contrôles obligatoires du jalon en cours ») vise les contrôles de tous les jalons livrés ou en cours, toutes voies confondues ; au §10, le propriétaire désigne le ou les jalons en cours suivants, selon les voies et les dépendances du §11 ; le §11 gagne une colonne « Voie » et les lignes J1 et U1 ;
  - *`docs/feuille-de-route.md` :* une colonne « Voie », placée avant « Statut », et au plus un jalon en cours par voie ; les jalons GitHub J1 et U1 sont créés ;
  - *`CLAUDE.md` :* l'étape 3 de l'ordre de lecture désigne le jalon de la voie concernée par la tâche, et l'étape « Livraison » s'applique par voie ;
  - *`docs/glossaire.md` :* « voie » est défini, et « jalon » et « frise des jalons » ne disent plus « M0 à M6 » ;
  - *noms propres :* `CLAUDE.md`, sa copie au niveau 1 et `docs/noms-valides.md` laissent l'agent de code proposer des noms au propriétaire dans un jalon de la voie univers ;
  - *indicateur avancé :* il va de M1 au démarrage de M4, et non plus à M3 (niveau 1, glossaire) ;
  - *niveau 2 de M2 :* à la livraison de M2, les jalons en cours sont J1 et U1.
- **Conséquence pour la page d'accueil :** elle ne lit que les jalons `M…` et une seule ligne qui commence par « Jalon en cours : » (`src/fourx/tools/github_status.py`). Jusqu'à son adaptation, par une correction du niveau 2 de M2 puis une pull request de fonctionnalité, sa frise ne montre que les jalons M, sans mettre en avant ceux qui sont en cours dans les autres voies.
- **Condition de révision :** si le propriétaire constate que les voies actives dépassent ce qu'il peut relire, on réduit leur nombre, ou on revient à une suite unique.
- **Section du niveau 1 modifiée :** Non-Goals, CUJ 3, §2, §10, §11 et Risks & Mitigations, dans la pull request qui accepte cette ADR.
