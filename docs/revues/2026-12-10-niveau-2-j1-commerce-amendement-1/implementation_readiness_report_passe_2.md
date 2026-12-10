# Revue « Implementation Readiness » (étape 9), passe 2 : amendement 1 du niveau 2 de J1

*   **Cible :** `docs/designs/niveau-2-j1-commerce.md`, plan détaillé (lignes 658 à 1200), dossier de travail de la branche `amendement-1-j1`, non commité au moment de la revue. Passages revus : la préface « (amendement 1) » (lignes 664-671), « Interfaces (amendement 1) » (lignes 738-838), les paliers 3 bis, 3 ter et 3 quater (points 8 bis à 8 octies, lignes 1018-1181) et la partie « (amendement 1, précisé) » du point 9 (lignes 1193-1196). Le plan d'origine (points 1 à 8, livrés) sert de contexte.
*   **Question posée :** un ingénieur peut-il réaliser les points 8 bis à 8 octies à partir de ce seul texte, sans prendre de décision qui pèse ? Chaque fichier du changement est-il listé, avec sa raison ? Attention particulière : les tests protégés que le code casse, mais que les points 8 quater et 8 quinquies ne listent pas.
*   **Relecteurs :** `egm-implementation-readiness` (persona `agents/implementation_readiness.md`, standard `implementation-readiness-standard.md`), `egm-codebase-details` (persona `agents/codebase_details.md`, même standard), `egm-style` (persona `agents/style.md`). Une instance chacun, sans contexte.
*   **Liste de lecture :** `CLAUDE.md`, `docs/glossaire.md`, `docs/feuille-de-route.md`, `.github/chemins-proteges.txt`, puis les fichiers cités par la cible (ADR 0014 à 0016 notamment). `egm-style` a lu aussi `docs/termes-interdits.md` et `docs/noms-valides.md`. Les deux premiers relecteurs ont confronté le plan au code de `src/fourx/`, `tests/` et `.github/`.
*   **Date :** 2026-12-10. Fait suite à `implementation_readiness_report.md` (passe 1), sur le texte réduit de l'amendement.

## Statut des relecteurs

| Relecteur | Statut |
| --- | --- |
| `egm-implementation-readiness` | terminé |
| `egm-codebase-details` | terminé |
| `egm-style` | terminé |

**Bilans bruts des relecteurs :** `egm-implementation-readiness` : 4 bloquants, 6 majeurs, 7 mineurs ; `egm-codebase-details` : 2 bloquants, 10 majeurs, 10 mineurs ; `egm-style` : 0 bloquant, 14 majeurs, 19 mineurs.

**Bilan après dédoublonnage :** 4 bloquants, 20 majeurs, 16 mineurs.

**Verdict commun :** pas prêt. Les deux relecteurs de fond concluent de la même façon, chacun de son côté. Le texte a beaucoup gagné depuis la passe 1 : les points 8 bis et 8 ter (documents) sont exécutables tels qu'écrits. Les points 8 quater à 8 sexies ne le sont pas, pour trois raisons :
1. **Un fichier protégé mal modifié.** L'entrée du transporteur dans `.github/scripts/versions.py` fait échouer le contrôle obligatoire `panneau` sur toute pull request dès la fusion du point 8 quinquies (B1).
2. **L'adaptation prescrite des étapes protégées ne marche pas avec `Trade`.** `Trade` est public, anonyme, sans montant ni taxe, et une soute pleine en donne plusieurs. Les étapes qui identifient « la vente du propriétaire » ne peuvent pas passer par `est_vente` (B3, B4).
3. **Le transporteur ne peut pas jouer.** Il n'a pas d'argent et ne mine pas : il n'achète jamais, et S8 ne peut pas voir `CancelOrder` ni `Transfer` (B2).

Le relecteur de style ne relève aucun terme interdit et aucun nom propre inventé.

**Vérifications du synthétiseur.** Neuf affirmations des relecteurs ont été contrôlées dans le dépôt. Toutes sont exactes :
- `lire_versions` range les versions par nom de constante : `{nom: lire_version(...) for chemin, nom in VERSIONS}` (`.github/scripts/versions.py`, ligne 51). Un fichier absent donne un texte vide, donc `None` (lignes 41-46). `panneau.py` lève alors « constante de version introuvable côté … » (`.github/scripts/panneau.py`, lignes 97-100).
- Un portefeuille s'ouvre à 0 (`ouvrir`, `src/fourx/core/ledger.py`, ligne 70 ; `_creer_personnage`, `src/fourx/core/step.py`, ligne 265). Le Technical Plan, point 6 (lignes 398-403), ne donne au transporteur ni mise de départ ni minage.
- Les étapes protégées lisent `vente.payment` et `vente.tax` (`tests/scenarios/steps/steps_partie.py`, lignes 582, 595, 627, 629), filtrent sur `e.actor_id` (`steps_ecrans.py`, ligne 203 ; `steps_partie.py`, ligne 729), comptent les ventes (`steps_partie.py`, ligne 566 : `len(ventes) == 1` ; `steps_ecrans.py`, ligne 205 : `len(ventes) == 2`), et exigent qu'aucun `Sale` ne soit visible de l'autre acteur (`steps_partie.py`, ligne 610).
- `Fingerprints` n'a aucune valeur par défaut (`src/fourx/core/fingerprints.py`, lignes 16-24), et le test protégé `tests/rejeu/test_partie_reference.py` le construit avec ses huit champs nommés (lignes 30-40).
- `tests/observabilite/aide_page.py` (protégé) importe `Fabrique` de `tests/tools/test_metrics.py` et appelle `f.vente(..., prix=15)` (lignes 16 et 24-28). `Fabrique.vente` construit aujourd'hui un `Sale` (lignes 59-75).
- `Item` vit dans `src/fourx/schema/market.py` (ligne 20), pas dans `core/tunables.py`.
- `tests/core/test_determinisme_statique.py` parcourt déjà `src/fourx/core/` en entier par `rglob` (lignes 13 et 140).
- `tests/clients/test_frames.py` et `tests/clients/test_analysis.py` n'existent pas.
- `ClientModel.sell_all` construit des `Sell` (`src/fourx/clients/model.py`, lignes 132-141), et le client reconnaît ses ventes par `charge.ship_id` (lignes 243 et 251), que `Trade` n'a pas.

### Fichiers protégés : ce qui manque aux points 8 quater et 8 quinquies

| Fichier protégé | Ce qui casse | Constat |
| --- | --- | --- |
| `.github/scripts/versions.py`, `panneau.py`, `garde.py` | clé par nom de constante, version absente côté `main` | B1 |
| `tests/outillage/test_panneau.py`, `test_garde.py`, `test_versions.py` | à repenser, pas seulement « cinq au lieu de quatre » | B1 |
| `tests/scenarios/steps/steps_partie.py` (lignes 566, 582, 595, 627-629), `steps_ecrans.py` (lignes 203-209) | `Trade` sans `payment`, `tax`, `actor_id` ; plusieurs `Trade` par vente | B3 |
| `tests/scenarios/partie.feature` (ligne 24) et `steps_partie.py` (lignes 598-613) | « aucune mise à jour de l'autre acteur ne montre la vente du propriétaire » devient faux | B4 |
| `tests/scenarios/ecrans.feature` (lignes 50-66), `partie.feature` (lignes 20-22, 51-53, 75-77) | un seul tick après la vente, pas d'amarrage possible par le serveur | M1 |
| `tests/rejeu/test_partie_reference.py` | `Fingerprints(...)` sans les nouveaux champs | M2 |
| `tests/rejeu/partie_reference.py` | raison donnée fausse ; espions de `step._minage` et `step.keyed_draw` | M3 |
| `tests/economie/bornes.py`, `test_bornes.py` | `charge.payment`, fausse classe `Purchase`, unité de `price` | M4 |
| `.github/canaris/metrique-sans-version.json`, `vente-sans-taxe-ecrite.json` | ancres non rappelées | M6 |
| `tests/observabilite/aide_page.py`, `test_recalcul.py` | dépendent de `Fabrique.vente` et de valeurs fixées à la main | M10 |
| `tests/observabilite/test_bornes_m1.py`, `test_fourchettes.py` | borne d'émission plus garantie avec le transporteur | M11 |

---

## Constats classés (bloquants, puis majeurs, puis mineurs)

### B1. L'entrée du transporteur dans `VERSIONS` casse le contrôle `panneau` sur toutes les pull requests - Gravité : bloquant
* **Relecteurs :** `egm-implementation-readiness` (B1), `egm-codebase-details` (B1)
* **Passages :** point 8 quinquies, lignes 1069-1070
* **Écart :**
  - `lire_versions` (`.github/scripts/versions.py`, ligne 51) range les versions par nom de constante. Une seconde entrée `POLICY_VERSION` écrase celle de `scripted_miner` (vérifié).
  - `lire_les_versions` (`.github/scripts/panneau.py`, lignes 95-101) lève une erreur dès qu'une version vaut `None`, ce qu'un fichier absent produit (vérifié). Le job `panneau` lance le `panneau.py` de `main` sur les deux côtés (`.github/workflows/ci.yml`, lignes 189-210 ; `panneau_local.py`, lignes 119-147).
  - Conséquences, en trois temps :
    1. dès la fusion du point 8 quinquies, `hauler.py` n'existe d'aucun côté : `panneau`, contrôle obligatoire, échoue sur toute pull request ;
    2. sur la pull request du point 8 sexies, `hauler.py` manque encore côté `main` : elle ne peut pas passer ;
    3. plus tard, un changement de version de `scripted_miner` seul n'est plus vu.
  - `panneau.py` (`panneau()`, lignes 157-161) et `garde.py` (lignes 84-105) ne sont pas listés. `test_garde.py` (lignes 291-297) indexe aussi par nom de constante : il faut le repenser, pas seulement passer de quatre à cinq versions. Les docstrings « quatre versions » changent aussi.
* **Recommandation :** fixer l'une de ces solutions, puis lister `panneau.py`, `garde.py` et leurs tests au point 8 quinquies :
  - indexer les versions par chemin (ou par couple chemin et nom), et tolérer une version absente côté `main` pour un fichier créé ;
  - donner au transporteur une constante de nom distinct, avec la même tolérance ;
  - ou ajouter `hauler.py` à `VERSIONS` dans une pull request protégée qui suit le point 8 sexies.

### B2. Le transporteur n'a pas d'argent : il n'achète jamais, et S8 ne peut pas réussir - Gravité : bloquant
* **Relecteur :** `egm-implementation-readiness` (B2)
* **Passages :** Interfaces (amendement 1), politiques (lignes 820-827) ; S8 (ligne 1050) ; point 8 sexies, PNJ (lignes 1104-1109) ; Technical Plan, point 6 (lignes 398-403)
* **Écart :**
  - Les portefeuilles s'ouvrent à 0, et aucun réglage ne donne d'argent de départ (vérifié). Le transporteur ne mine pas.
  - Son premier `PlaceOrder` d'achat est donc refusé (`INSUFFICIENT_FUNDS`). Sans achat, il n'a rien à charger (`Transfer`), rien à revendre, et aucun ordre de vente en file à annuler (`CancelOrder`).
  - Seul le transporteur envoie `CancelOrder` et `Transfer`. S8 exige les deux.
* **Recommandation :** décider et écrire comment le transporteur obtient sa mise de départ. Par exemple, un réglage d'argent de départ avec un motif d'émission nouveau, et ses effets sur les bornes, les métriques et la conservation. Ou bien un transporteur qui mine d'abord. Lister les fichiers et les tests touchés.

### B3. `Trade` est anonyme, sans montant et fractionné : l'adaptation prescrite des étapes protégées ne peut pas marcher - Gravité : bloquant
* **Relecteurs :** `egm-implementation-readiness` (B3), `egm-codebase-details` (B2)
* **Passages :** point 8 quater, lignes 1053-1058 ; Interfaces (amendement 1), événements (ligne 800)
* **Écart :**
  - **Montants.** `steps_partie.py` lit `vente.payment` et `vente.tax` (lignes 582-587, 595, 627, 629 ; vérifié). `Trade` n'a aucun de ces champs. `est_vente` ne rend qu'un booléen, et aucune aide de `compat_j1.py` ne recalcule paiement et taxe. Le plan ne cite pas ces lignes.
  - **Acteur.** `steps_ecrans.py` (ligne 203) filtre sur `e.actor_id == proprietaire`, et `steps_partie.py` (ligne 729) sur `e.actor_id == pnj` (vérifié). L'enveloppe de `Trade` est vide. Quand la vente s'exécute en entier, aucun événement privé ne nomme le vendeur : `OrderPlaced` n'est émis que si une part entre en file (ligne 801).
  - **Nombre.** Une soute pleine fait 2 000 unités (`cargo_capacity`), une offre de l'échelle 1 000. Une vente donne donc au moins deux `Trade`, même à prix fixes. `len(ventes) == 1` (`steps_partie.py`, ligne 566) et `len(ventes) == 2` (`steps_ecrans.py`, ligne 205) cassent. Le plan ne dit pas si `Trade` est émis par offre rencontrée, ou regroupé par ordre et par prix.
  - **Client.** `src/fourx/clients/model.py` (lignes 243-251) reconnaît ses ventes par `charge.ship_id`, que `Trade` n'a pas. Le point 8 sexies ne dit pas comment le client reconnaît ses exécutions.
* **Recommandation :**
  - fixer la granularité de `Trade` ;
  - fixer dans `compat_j1.py`, avec leur signature, une fonction qui rend la vente d'un acteur sur un tick (agrégée, paiement et taxe recalculés), et sa source (écritures `LedgerEntryRecorded` privées, variations de soute ou de hangar, ou un événement privé nouveau) ;
  - citer chaque ligne d'étape concernée ;
  - fixer comment le client reconnaît ses exécutions.

### B4. Le scénario protégé « aucune mise à jour de l'autre acteur ne montre la vente du propriétaire » devient faux par construction - Gravité : bloquant
* **Relecteurs :** `egm-implementation-readiness` (B4), `egm-codebase-details` (B2, point 3)
* **Passages :** point 8 quater, lignes 1058-1059 ; `tests/scenarios/partie.feature`, ligne 24 ; `steps_partie.py`, lignes 598-613
* **Écart :** `Trade` est public (ligne 800). Remplacer `isinstance(..., events.Sale)` par `est_vente` à la ligne 610 de `steps_partie.py` (vérifié), comme le plan le demande, fait échouer le scénario à coup sûr. Le plan ne donne pas son nouveau sens.
* **Recommandation :** réécrire au point 8 quater la phrase du scénario et son étape. Par exemple : « aucune mise à jour de l'autre acteur ne montre l'identité ni les écritures du propriétaire » ; `Trade` visible, sans `actor_id`, et aucun événement privé du propriétaire.

---

### M1. Les scénarios joués par le serveur ne peuvent pas employer `a_quai`, et `sell_all` n'a pas de contrat - Gravité : majeur
* **Relecteurs :** `egm-codebase-details` (M1), `egm-implementation-readiness` (B3), `egm-style` (M11)
* **Passages :** lignes 837, 1056, 1058, 1116
* **Écart :**
  - `a_quai(etat, vaisseau)` rend un état. `steps_partie.py` et `steps_ecrans.py` jouent une partie vivante (`Game`, `src/fourx/server/game.py`, lignes 98-187). Remplacer `jeu.state` contournerait `step` et le journal, ce que `CLAUDE.md` interdit, et le rejeu ne serait plus reproductible. Il faut envoyer `Dock`, puis attendre un tick.
  - Or `partie.feature` (lignes 20-22, 51-53, 75-77) ne joue qu'un tick après la vente.
  - `steps_ecrans.py` (ligne 97) appelle `ClientModel.sell_all()` (`ecrans.feature`, lignes 50-66, « le serveur joue 3 ticks »). `sell_all` construit des `Sell` (vérifié) et repose sur `trade`, que l'amendement retire. Son sort n'est pas dit : amarrage, prix limite, durée, source.
  - Le client minimal du point 8 sexies « reste jouable » (ligne 1116), mais rien n'y envoie `Undock` après `Dock` : tout départ est ensuite refusé (`SHIP_DOCKED`). L'achat n'y est pas traité.
  - Ce que fait `a_quai` dans un système sans station n'est pas dit.
* **Recommandation :** fixer comment ces étapes amarrent (aide de `compat_j1.py` qui envoie `Dock` par le serveur, tick de plus, texte des scénarios ajusté). Fixer le contrat de `sell_all`. Pour le client minimal, écrire la suite exacte (`Dock`, `PlaceOrder`, `Undock`) et le sort de l'achat.

### M2. Les composants d'empreinte nouveaux cassent un test protégé et l'outil de régénération - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M1), `egm-codebase-details` (M2, Nit 5), `egm-style` (N17)
* **Passages :** lignes 773, 1067, 1089
* **Écart :**
  - `Fingerprints` n'a aucune valeur par défaut, et `tests/rejeu/test_partie_reference.py` (protégé, lignes 30-40) le construit avec ses huit champs (vérifié). Ajouter `orders` et `hangars` le fait échouer. Ce fichier est listé au point 8 quinquies, mais pour une autre raison ; il doit rester valable avant et après le changement (préface, ligne 666).
  - L'outil de régénération (`tests/rejeu/partie_reference.py`, `rapport_de_differences`, `lire_reference`) décode le `reference.json` de `rules-2` avec le nouveau `Fingerprints`. Sans valeur par défaut, la régénération exigée au point 8 sexies échoue.
  - `tests/tools/test_divergence.py` (lignes 29-38) vérifie la liste exacte `COMPOSANTS`, mais n'est pas listé.
  - Le composant s'appelle `orders`, alors que le champ de l'état est `open_orders` (ligne 773), et `orders` est aussi le paramètre de `step`. La place des champs et la couverture de `next_order_id` ne sont pas dites.
* **Recommandation :** nommer les composants `open_orders` et `hangars`, à la fin de `Fingerprints`, avec une valeur par défaut (par exemple `""`). Dire si `next_order_id` est couvert. Ajouter `test_divergence.py` au point 8 sexies.

### M3. Point 8 quinquies : la raison donnée pour `tests/rejeu/` ne correspond pas au code, et des noms espionnés ne sont pas protégés - Gravité : majeur
* **Relecteurs :** `egm-codebase-details` (M5, M6), `egm-implementation-readiness` (M1), `egm-style` (M12)
* **Passages :** ligne 1067 ; point 8 sexies, ligne 1102
* **Écart :**
  - `partie_reference.py` ne crée aucun PNJ : `jouer` appelle `play` (`src/fourx/tools/generated_game.py`, lignes 36-52), que le point 8 sexies modifie déjà. « Créent les PNJ avec `decide_for` » est sans objet.
  - « Relèvent les tirages de motif `commerce` de l'échelle » : le code ne garde que `minage` (ligne 104), et l'échelle d'une station ne fait aucun tirage. Le but de ce changement n'est pas dit.
  - `partie_reference.py` (lignes 98-119) remplace `fourx.core.step.keyed_draw` et `fourx.core.step._minage` par des espions, et lit `t.deposits`. Le plan réécrit le tick sans garder ces noms.
* **Recommandation :** corriger la raison, ou retirer ces fichiers de la liste s'il n'y a rien à changer. Écrire que `step._minage`, l'import `step.keyed_draw` et `_Tick.deposits` restent.

### M4. L'interface de `compat_j1.py` n'est pas fixée - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M2), `egm-codebase-details` (M4)
* **Passages :** lignes 1053-1057, 1065
* **Écart :**
  - `ordre_de_vente(ship_id, item_id, quantity)` ne reçoit pas les réglages, et ne peut donc pas connaître « la plus courte durée » : 100 avec les réglages de test, 28 800 avec `tunables.toml`. Sans elle, l'ordre est refusé (`UNKNOWN_DURATION`).
  - `ordre_d_achat` n'a pas de signature, alors qu'il lui faut le stock et les réglages.
  - `evenement_de_vente(item_id, quantity, price, tax)` : on ne sait pas quel `Trade` elle rend. Les appelants protégés passent un prix en unités (`tests/economie/test_bornes.py`, ligne 51 ; `steps_observabilite.py`, ligne 380), `Trade` le veut en centièmes. Le sort de `tax`, les `buyer_kind` et `seller_kind`, et l'enveloppe ne sont pas fixés (`steps_observabilite.py`, lignes 369-381, construit une enveloppe privée avec `actor_id=1`).
  - `est_achat` (« l'acheteur est un acteur ») ne convient pas à `tests/economie/bornes.py` (lignes 109-131) : seule une exécution contre une station détruit de l'argent. `bornes.py` additionne `charge.payment` (lignes 112-115), et `test_bornes.py` (lignes 140-150) emploie une classe locale `Purchase(payment)`, reconnue par son seul nom. Il faut une fonction `montant(payload)`.
  - Seules les valeurs de test des frais et de la durée sont données. Pour `ladder_steps`, `ladder_block`, `max_open_orders` et `hauler_count`, il n'y a ni valeur de test ni valeur par défaut dans `Tunables`.
* **Recommandation :** donner chaque signature, chaque valeur rendue et chaque unité. Définir « achat à une station » pour les bornes. Ajouter `montant(payload)`.

### M5. Les frais de test « à 0 » contredisent le minimum de 1 - Gravité : majeur
* **Relecteurs :** `egm-style` (M1), `egm-implementation-readiness` (M2), `egm-codebase-details` (M8)
* **Passages :** lignes 764, 1057
* **Écart :** `order_fee` est « arrondi au-dessus, au moins 1 » (ligne 764). Avec `order_fee_bp` = 0, il vaut donc 1 dès qu'une part entre en file. La ligne 1057 promet pourtant des frais nuls, « pour que les montants des scénarios de J1 ne changent pas ».
* **Recommandation :** écrire, ligne 764 : « au moins 1 si `fee_bp` est positif, 0 si `fee_bp` vaut 0 ». Ligne 1057 : « `order_fee_bp` à 0 (frais nuls) ».

### M6. Des ancres de canaris protégés ne sont pas rappelées - Gravité : majeur
* **Relecteurs :** `egm-codebase-details` (M5), `egm-implementation-readiness` (M5)
* **Passages :** point 8 sexies, lignes 1102, 1106
* **Écart :**
  - `.github/canaris/metrique-sans-version.json` injecte `return (), mettre_a_jour(observation, seen_empty)` au début de `decide`, dans `scripted_miner.py`. La version 4 doit donc garder `decide(observation, seen_empty)` et `mettre_a_jour` au niveau du module. `steps_observabilite.py` (ligne 105, protégé) appelle `NpcHost(ident, scripted_miner.decide)`. Le plan ne le dit pas. `test_canaris.py` (lignes 174-179) ne vérifie que l'application de l'ancre : une erreur de nom ne se verrait qu'à la suite de nuit.
  - `.github/canaris/vente-sans-taxe-ecrite.json` emploie la variable locale `taxe` et le rang 1 de `SALE_TAX`, et attend le message « compteur de destruction et écritures du tick différents » (`src/fourx/tools/invariants.py`, ligne 31), alors que `invariants.py` est modifié. Le point 5 fixait la variable `taxe` (ligne 916) ; le point 8 sexies ne garde que l'appel `t.passer`.
* **Recommandation :** lister ces ancres au point 8 sexies, comme celles de `_solde` et de `t.passer` : `decide(observation, seen_empty)`, `mettre_a_jour`, la variable `taxe`, et le message de `invariants.py`.

### M7. La politique du transporteur n'est ni complète ni typée - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M5), `egm-codebase-details` (M7), `egm-style` (N13)
* **Passages :** lignes 827, 1107-1108 ; Technical Plan, point 6
* **Écart :**
  - **Règle.** Il manque : la « quantité voulue », le « prix visé », la façon de vendre tout de suite à au moins 95 % puis de mettre le reste en file (deux ordres sur deux ticks ?), la conduite sans écart rentable, les égalités, et le sens de « station accessible ».
  - **Signature.** `NpcHost`, qui « ne change pas », exige `Politique = Callable[[Observation, frozenset[int]], tuple[tuple[Order, ...], frozenset[int]]]` (`src/fourx/clients/npc_host.py`, lignes 16-26). Le transporteur « ne garde aucune mémoire », mais son `decide` doit quand même prendre et rendre l'ensemble. Ni la signature de `hauler.decide` ni le type rendu par `decide_for` (dictionnaire ? tuple ?) ne sont fixés. L'ADR 0014 renvoie ce choix au premier niveau 2 qui en a besoin.
  - `policies/geometry.distances` est réutilisable et n'est pas cité.
* **Recommandation :** écrire la règle du transporteur pas à pas, comme celle du mineur version 3 (lignes 924-928). Fixer `hauler.decide(observation, seen_empty) -> (ordres, seen_empty)` et le type rendu par `decide_for`.

### M8. Refus : moment des contrôles, définition de `NOT_AT_STATION` et cas limites - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M3), `egm-style` (M2, N11)
* **Passages :** lignes 785-794 ; Technical Plan, point 3
* **Écart :**
  - Le plan ne dit pas si les contrôles des ordres nouveaux se font dans `_examiner`, avant les phases (comme `_refus_d_etat` à J1), ou à la phase 3. `TOO_MANY_ORDERS`, « si une part doit entrer en file », demande pourtant un rapprochement. Le moment de l'écriture de l'`OrderResult`, et un éventuel second contrôle comme pour `Buy` à J1, ne sont pas dits.
  - « `NOT_AT_STATION` veut désormais dire : pas amarré à la station que l'ordre demande » : `PlaceOrder`, `Transfer` et `Undock` ne portent aucune station.
  - `Transfer` en chargement : le point 5 bis du Technical Plan parle d'un chargement partiel « dans la limite de la place en soute », les interfaces d'un refus `CARGO_FULL`.
  - On ne sait pas si un ordre s'exécute contre un ordre du même acteur, ni si un vendeur peut être refusé faute d'argent pour les frais (`INSUFFICIENT_FUNDS` n'est cité que pour un achat).
* **Recommandation :** écrire une phrase sur le moment des contrôles et du résultat. Réécrire `NOT_AT_STATION` : « amarré à aucune station (`Undock`, `PlaceOrder`, `Transfer`), ou pas à la station de l'ordre en file (`CancelOrder`) ». Trancher le chargement partiel, l'exécution contre soi-même et les frais d'une vente.

### M9. Les écritures du registre d'une exécution ne sont pas déterminées - Gravité : majeur
* **Relecteurs :** `egm-style` (M3), `egm-implementation-readiness` (M3)
* **Passages :** ligne 806
* **Écart :** « Une exécution entre deux acteurs écrit `ESCROW_PAYMENT` ou `ITEM_PURCHASE` côté acheteur » : le critère du choix n'est pas donné. `ITEM_PURCHASE` va du portefeuille à la destruction à J1 ; ici il irait au portefeuille du vendeur, sans que ce soit dit. On ne sait pas non plus sous quel acteur le paiement reçu par le vendeur est émis, donc qui le voit.
* **Recommandation :** un tableau « cas d'exécution → écritures (débit, crédit, motif, acteur de l'enveloppe) » : ordre entrant ou en file, station ou acteur en face, des deux côtés. Par exemple : `ESCROW_PAYMENT` si l'ordre de l'acheteur attendait en file, `ITEM_PURCHASE` s'il est entrant ; puis `SALE_TAX` côté vendeur, s'il est un acteur.

### M10. Métriques sur les `Trade`, et `Fabrique.vente` dont dépend un test protégé - Gravité : majeur
* **Relecteurs :** `egm-codebase-details` (M3), `egm-implementation-readiness` (M6, N7)
* **Passages :** point 8 sexies, lignes 1114, 1127
* **Écart :**
  - `tests/observabilite/aide_page.py` (protégé) appelle `Fabrique.vente(tick, portefeuille, minerai=, quantite=, prix=)` de `tests/tools/test_metrics.py` (vérifié), et `tests/observabilite/test_recalcul.py` (protégé, lignes 56-65) attend des valeurs fixées à la main (`destruction_tax_gap = 5`, `price_index = 1000 × (10 + 12) ÷ (10 + 15)`). Le point 5 le disait (ligne 948) ; le point 8 sexies ne le redit pas.
  - `src/fourx/tools/metrics.py` (lignes 109-114) lit `Sale.tax`, `Sale.payment` et `Purchase.payment`. Le plan ne fixe pas la taxe attendue par exécution, les achats aux stations, la source des frais (`OrderPlaced.fee` ?), ni les exécutions qui entrent dans l'indice de prix.
  - `metrics.py` (lignes 109-145) compte comme sortie tout débit d'un compte de la masse monétaire : les mouvements portefeuille → séquestre gonfleraient la vitesse de circulation, et les comptes de séquestre entreraient dans le Gini et l'argent inactif.
* **Recommandation :** imposer la signature de `Fabrique.vente` et ce qu'elle produit (un `Trade` où un acteur vend à une station, `price = prix × 100`, avec ses écritures). Définir chaque métrique et la source de chaque terme. Dire si les comptes de séquestre sont comptés.

### M11. La borne d'émission des tests protégés ne tient plus avec le transporteur - Gravité : majeur
* **Relecteurs :** `egm-codebase-details` (M10), `egm-implementation-readiness` (M6)
* **Passages :** ligne 1065
* **Écart :** `tests/economie/bornes.py` (lignes 5-9, 67-89) borne l'émission par N × b′ × Q × p_max, avec un cycle minimal qui comprend le minage, « sans dépendre de la politique du PNJ ». Le transporteur revend sans miner, en cycles plus courts. En dépendent `test_fourchettes.py`, `regenerer` (qui refuse d'écrire hors des bornes) et `tests/observabilite/test_bornes_m1.py`, qui exige l'égalité avec `metric_ranges`. Le plan ne s'appuie que sur la mesure.
* **Recommandation :** dire si la borne change (et la donner), ou justifier qu'elle tient.

### M12. Des interfaces sont élidées alors que les tests écrits avant le code s'en servent - Gravité : majeur
* **Relecteurs :** `egm-implementation-readiness` (M4), `egm-style` (M9), `egm-codebase-details` (Nit 10)
* **Passages :** lignes 740, 835-837, 1095-1100
* **Écart :**
  - Client : `ClientModel.place(...)` et `transfer(...)` n'ont pas de paramètres. `market.books_for` et `market.draft_order` n'ont ni type rendu ni noms de champs, alors que S6 s'appuiera sur `books_for`. Le sort de `Offer`, `offers`, `proceeds`, `reason`, `station_here` et `Draft` (`src/fourx/clients/market.py`) n'est pas dit.
  - `core/market/` : le type de `incoming` dans `match(state, incoming)`, la structure d'une exécution que `_commerce` consomme, les paramètres de `transfer(...)`, `dock(...)` et `undock(...)`, et le type rendu par `fee` ne sont pas donnés. L'objectif 20 demande ces contrats. `fee(part_en_file, tunables)` est en outre un identifiant français, et son lien avec `order_fee` n'est pas dit.
* **Recommandation :** donner les signatures complètes et les types rendus. Par exemple `place(side, item_id, quantity, limit_price, duration_ticks, source)` et `transfer(item_id, quantity, direction)`, mêmes champs que `PlaceOrder` et `Transfer` sans `ship_id` ; `fee(queued_quantity, limit_price, tunables)`, qui appelle `order_fee`.

### M13. `Item.start_stock` est placé dans le mauvais fichier - Gravité : majeur
* **Relecteur :** `egm-codebase-details` (M9)
* **Passages :** lignes 742-746, 1083-1084
* **Écart :** `Item` vit dans `src/fourx/schema/market.py` (ligne 20 ; vérifié), pas dans `core/tunables.py`. Le point 8 sexies met `Item.start_stock` sous `tunables.py`, et la ligne de `market.py` ne le cite pas. `Item` est aussi dans `PublicTunablesView.items` : le stock de départ devient public, sans que ce soit dit.
* **Recommandation :** corriger le fichier, et dire si l'exposition est voulue.

### M14. S1 brouille l'ordre des priorités - Gravité : majeur
* **Relecteur :** `egm-style` (M4)
* **Passages :** ligne 1043 ; Technical Plan, point 3 (ligne 336)
* **Écart :** « l'ordre d'achat le plus haut passe en tête, puis le plus ancien ; à prix égal, l'échelle de la station passe avant » place « le plus ancien » avant l'échelle. Le Technical Plan dit : prix, puis échelle, puis ancienneté, puis rang de départage.
* **Recommandation :** « S1 : dans une file d'achat, la priorité va au prix le plus haut ; à prix égal, l'échelle de la station passe avant les ordres des acteurs, puis le plus ancien ordre ; un ordre de vente qui rencontre la file s'exécute au prix des offres déjà présentes ».

### M15. La mesure avant la fusion renvoie au mauvais point et n'a pas de seuil de durée - Gravité : majeur
* **Relecteur :** `egm-style` (M5)
* **Passages :** ligne 1073
* **Écart :** « les fourchettes du point 8 » : dans le plan détaillé, le point 8 est la fenêtre d'analyse ; les fourchettes sont au Technical Plan, point 8. « Si une valeur ne tient pas » n'a pas de sens pour la durée d'une partie, qui n'a pas de limite écrite (le risque de la ligne 491 parle de 10 minutes pour `panneau`).
* **Recommandation :** écrire « les fourchettes du Technical Plan, point 8 », et donner le seuil de durée (par exemple la limite de 10 minutes du contrôle `panneau`).

### M16. Le point 9 précisé contredit la phrase d'origine sur le retrait de `compat_j1.py` - Gravité : majeur
* **Relecteur :** `egm-style` (M6)
* **Passages :** lignes 1191, 1196
* **Écart :** la ligne 1191 dit « premières pull requests de tests de J2 : la protégée d'abord, puis celle de scénarios » ; la ligne 1196, « de l'amendement suivant ou de J2 ». Le « ou » ne dit pas lequel l'emporte, ni si l'ordre « protégée d'abord » tient.
* **Recommandation :** « Remplace la phrase précédente : `compat_j1.py` est retiré par les premières pull requests de tests du prochain amendement de J1, ou de J2 s'il vient avant : la protégée d'abord, puis celle de scénarios. »

### M17. Termes en collision : « registre », `volume` - Gravité : majeur
* **Relecteur :** `egm-style` (M7, M8)
* **Passages :** lignes 838, 1035, 1036, 1174
* **Écart :**
  - « Registre » est au glossaire le registre comptable (`Ledger`). Le plan dit « registre des cadres » (ligne 1035) et « le registre » (ligne 1174), qui peut aussi désigner la table des icônes. Le Technical Plan et `layout.SCREENS` disent « liste des cadres ».
  - `volume` désigne la place en soute (`Item.volume`, `used_volume`, icône « volume »). `Slice.volume` serait une quantité échangée, et l'écran risque d'y mettre l'icône de volume.
* **Recommandation :** « liste des cadres (`layout.SCREENS`) » ; à la ligne 1174, « la table des icônes (`THINGS`) ». Renommer `Slice.volume` en `traded` (quantité échangée), et l'ajouter au glossaire.

### M18. Les touches `h` et `q` changent de sens à quai sans dire sur quels onglets - Gravité : majeur
* **Relecteur :** `egm-style` (M10)
* **Passages :** lignes 1161, 1163, 1164
* **Écart :** à quai, le joueur peut revenir à la carte par `1` (« partout »). On ne sait pas si `h` y ouvre l'aide ou si `?` la remplace, ni si `q` y quitte le jeu ou désamarre.
* **Recommandation :** écrire la règle. Par exemple : « À quai, sur tous les onglets, l'aide est sur `?` et `q` désamarre ; `h` et `q` ne gardent leur sens de la carte que hors quai. »

### M19. Des valeurs persistantes ou testées ne sont pas fixées : tri de `holders`, étiquettes, énumérations - Gravité : majeur
* **Relecteurs :** `egm-style` (M13), `egm-implementation-readiness` (N4)
* **Passages :** lignes 781-783, 800, 812
* **Écart :** `holders` est « trié » sans clé de tri. Les étiquettes msgspec (`tag`) des ordres et événements nouveaux, qui donnent les noms des tables de segments et entrent dans le format persistant, ne sont pas fixées. Les valeurs de `Side`, `Source`, `Direction` et `Holder` non plus.
* **Recommandation :** « triés dans l'ordre de déclaration de `Holder` (`STATION`, `HUMAN`, `AI_PLAYER`, `NPC`), sans doublon ». Fixer les étiquettes et les valeurs des énumérations.

### M20. S8 ne fixe ni la graine ni les réglages - Gravité : majeur
* **Relecteurs :** `egm-style` (M14), `egm-implementation-readiness` (N6)
* **Passages :** ligne 1050
* **Écart :** « au moins une fois » sur « un monde généré » peut passer sur une graine et échouer sur une autre. Les réglages (`tunables.toml` ou de test) ne sont pas dits. Voir aussi B2.
* **Recommandation :** « S8 (ADR 0014) : sur le monde de la graine 1, avec `tunables.toml`, une partie de 30 000 ticks jouée par les seuls PNJ contient au moins un ordre accepté de chaque sorte : `Dock`, `Undock`, `PlaceOrder`, `CancelOrder` et `Transfer`. » Vérifier cette graine à la mesure avant la fusion.

---

### N1. Changement protégé inutile de `test_determinisme_statique.py` - Gravité : mineur
* **Relecteurs :** `egm-implementation-readiness` (N2), `egm-codebase-details` (Nit 1)
* **Passages :** ligne 1068
* **Écart :** le test parcourt déjà `src/fourx/core/` par `rglob` (vérifié) : `core/market/` est déjà couvert.
* **Recommandation :** retirer la ligne, ou dire ce qui change vraiment.

### N2. `test_scenarios.py` modifié sans objet - Gravité : mineur
* **Relecteurs :** `egm-codebase-details` (Nit 2), `egm-implementation-readiness` (N6)
* **Passages :** ligne 1060
* **Écart :** il importe déjà `steps_marche`, et le point 8 quater ne crée aucun module d'étapes.
* **Recommandation :** retirer la ligne.

### N3. Colonnes de segment : la ligne 1090 est inexacte - Gravité : mineur
* **Relecteur :** `egm-codebase-details` (Nit 3)
* **Passages :** ligne 1090
* **Écart :** les colonnes se déduisent des types msgspec (`event_columns`, `src/fourx/schema/events.py`, ligne 201). `segments.py` et `events_writer.py` n'ont pas de colonne à ajouter, si tous les champs nouveaux sont des entiers ou des énumérations.
* **Recommandation :** remplacer par « les versions » seulement, et dire que les champs nouveaux sont des entiers ou des énumérations.

### N4. `tests/clients/test_frames.py` n'existe pas - Gravité : mineur
* **Relecteurs :** `egm-implementation-readiness` (N1), `egm-codebase-details` (Nit 4)
* **Passages :** ligne 1174
* **Recommandation :** « Create » au lieu de « Modify » (vérifié).

### N5. Ordre des exclusions de mutation - Gravité : mineur
* **Relecteurs :** `egm-implementation-readiness` (N3), `egm-codebase-details` (Nit 8)
* **Passages :** ligne 1071
* **Écart :** `tests/outillage/test_mutation.py` (lignes 26-32) exige la même liste que `setup.cfg`, dans le même ordre.
* **Recommandation :** fixer l'ordre des trois ajouts.

### N6. Scénarios à reformuler : liste conditionnelle - Gravité : mineur
* **Relecteurs :** `egm-codebase-details` (Nit 6), `egm-implementation-readiness` (N6), `egm-style` (N19)
* **Passages :** ligne 1059
* **Écart :** « si le texte d'un scénario nomme une vente directe » laisse le choix ; « vente directe » n'est pas défini, et `rejeu.feature` ne contient aucun texte de vente.
* **Recommandation :** lister les phrases à changer, fichier par fichier.

### N7. S7 doit rester en attente au point 8 sexies - Gravité : mineur
* **Relecteurs :** `egm-implementation-readiness` (N5), `egm-codebase-details` (Nit 9)
* **Passages :** lignes 1116, 1179
* **Écart :** le point 8 sexies modifie `price_history.py`. S'il y renomme `delivered` ou se nourrit des `Trade`, S7, encore en attente, passerait. `src/fourx/clients/chart.py` (ligne 138) lit `delivered`, et n'est pas au point 8 sexies.
* **Recommandation :** écrire que le renommage et le passage aux `Trade` ont lieu au point 8 octies seulement.

### N8. Écran : forme de `THINGS`, touche AZERTY de l'onglet 3 - Gravité : mineur
* **Relecteur :** `egm-codebase-details` (Nit 7)
* **Passages :** lignes 834, 1135, 1160
* **Écart :** `units.py` a déjà `ICONES`, `SYMBOLES_SIMPLES` et `choisir_symboles` ; la forme de `THINGS` n'est pas fixée. `TOUCHES_ONGLETS` (`textual_app.py`, ligne 71) double `1` et `2` par leurs touches AZERTY ; rien n'est prévu pour `3`.
* **Recommandation :** dire si `THINGS` étend les registres existants, et ajouter la touche AZERTY de l'onglet 3.

### N9. Préface de l'amendement - Gravité : mineur
* **Relecteur :** `egm-style` (N1 à N5)
* **Passages :** lignes 664-671
* **Écart et recommandation :**
  - les deux dernières phrases de la ligne 664 répètent la ligne 660 : les supprimer ;
  - deux paragraphes portent l'intitulé « **Difficulté principale :** » : écrire « **Difficulté principale de l'amendement :** » ;
  - « des tests protégés … vendent sans être amarrés » : « font vendre des vaisseaux qui ne sont pas amarrés » ;
  - « les constructions qui touchent au commerce » : « les réglages, ordres et événements de commerce que ces tests construisent » ;
  - « essaie toute la suite » : « fait passer toute la suite de tests sur une branche locale qui contient le code du point 8 sexies ».

### N10. Tableau des réglages et calculs partagés - Gravité : mineur
* **Relecteur :** `egm-style` (N6 à N9)
* **Passages :** lignes 746-764
* **Écart et recommandation :**
  - « nul » laisse un doute sur les valeurs négatives : « inférieur à 1 », ou le type `Positif` de `core/tunables.py` ;
  - « 1 000 », « (28 800, …) » ne se recopient pas dans `tunables.toml`, et le tableau de J1 écrit « 15000 » : « 1000 », « (28800, 86400, 201600) » ;
  - « valeur par défaut 0 » répète la colonne ; « nombre maximal d'ordres en file par acteur » ; « compté parmi les PNJ (`npc_min` à `npc_max`, ADR 0004) » ;
  - « Offre k (k = 0, 1…) » : « k = 0 à `steps` − 1 ; les offres de quantité nulle sont omises » ; préciser que `quantity` d'`order_fee` est la quantité qui entre en file ;
  - « arrondi au-dessous » face à « arrondi vers le bas » (lignes 704, 708) : une seule forme.

### N11. Refus et enveloppe : formulations - Gravité : mineur
* **Relecteur :** `egm-style` (N10 à N12)
* **Passages :** lignes 785, 792, 800-801
* **Écart et recommandation :**
  - « pour chaque ordre, dans cet ordre » et « passent d'abord » : « s'appliquent d'abord. Puis, selon le type d'ordre, dans la séquence du tableau » ;
  - la cellule de `PlaceOrder` est trop longue : la découper en étapes numérotées ;
  - « `causation_id` vides » : « à `None` » ; « émis seulement si une part entre en file » n'est pas une donnée d'enveloppe : le sortir de cette colonne.

### N12. Interfaces du client : termes flous - Gravité : mineur
* **Relecteur :** `egm-style` (N14 à N16)
* **Passages :** lignes 833-838, 1135, 1179
* **Écart et recommandation :**
  - « rang » dans `layout.SCREENS` se confond avec `rank` : « ligne » ;
  - « meilleur achat, meilleure vente » sans point de vue : « meilleure offre d'achat (la plus haute), meilleure offre de vente (la plus basse) » ; « si personne d'autre n'échangeait » ;
  - « sortes de choses » : « types d'éléments de la carte » ;
  - « se nourrit des `Trade` » : dire si `record(observation)` reste et lit les `Trade` de l'observation.

### N13. Points 8 ter et glossaire - Gravité : mineur
* **Relecteur :** `egm-style` (N17)
* **Passages :** lignes 1029, 1032, 1035
* **Écart et recommandation :**
  - « dans une pull request protégée à part » : « distincte de celle du point 8 bis » ;
  - ligne 1032, verbe manquant et « le sort de M6 » vague : « ajoute les lignes J2, J3, J4 ; retire ou garde la ligne M6 selon la décision du propriétaire » ;
  - « transporteur (`hauler`) » se heurte à l'entrée « métier » du glossaire, où transporteur est un métier entraîné : « PNJ transporteur (`hauler`) », avec un renvoi à « métier » ;
  - ajouter au glossaire « prix limite », « rang de départage » et « marché de loin ».

### N14. Point 8 sexies : formulations - Gravité : mineur
* **Relecteur :** `egm-style` (N18)
* **Passages :** lignes 1087-1128
* **Écart et recommandation :**
  - « les noms des interfaces » : « de la partie « Interfaces (amendement 1) » » ;
  - « ses ordres, ses hangars » sans antécédent : « les ordres et les hangars de l'acteur » ;
  - « Il ne modifie rien » : « Elle ne modifie pas l'état » ; dire qu'au règlement le reste de l'échelle d'une station n'entre pas en file ;
  - « les ordres arrivés à leur tick d'expiration » se confond avec `arrival_tick` : « dont le tick d'expiration vaut `tick` » ;
  - « compile » : « s'importe et passe `mypy` » ;
  - lignes 1123-1124 sans raison après « (Modify) » ;
  - « (Create : il n'existe pas) » : « (Create : annoncé au point 8, il n'a pas été créé) ».

### N15. Point 8 quater et 8 septies : dernières précisions - Gravité : mineur
* **Relecteur :** `egm-style` (N19)
* **Passages :** lignes 1054-1066, 1139-1174
* **Écart et recommandation :**
  - les numéros de ligne d'autres fichiers (ligne 1058) changeront au premier commit : citer les fonctions d'étapes ;
  - « le vendeur, ou l'acheteur » : une phrase pour `est_vente`, une pour `est_achat` ;
  - « au prix limite le plus haut de l'échelle » : « au prix de l'offre la plus chère de l'échelle de vente de la station, pour cet objet » ;
  - « dont la station est d'un côté » : « dont la station est l'acheteur ou le vendeur » ;
  - la colonne « Icône Nerd Font » contient « ◆ » : écrire « U+25C6 » ;
  - « couleur selon l'état » se confond avec `State` : renvoyer au Technical Plan, point 7 ;
  - « PgUp PgDn » : « Page préc., Page suiv. » ;
  - « service Hangar » : « service Hangar et soute » ; donner le pas de quantité de `←` `→`, et la façon de choisir un ordre dans « Tes ordres ici » ;
  - « un test ajoute un cadre par la seule liste des cadres » : « un test vérifie qu'ajouter un cadre ne demande de modifier que `SCREENS` ».

### N16. Point 9 précisé : formulation qui présuppose la réussite - Gravité : mineur
* **Relecteur :** `egm-style` (N19)
* **Passages :** ligne 1195
* **Écart :** « Il dit savoir où vendre… » présuppose le résultat ; la phrase d'origine (ligne 1187) est neutre.
* **Recommandation :** « Il dit s'il sait où vendre et pourquoi, et s'il sait passer un ordre de marché, le suivre et l'annuler (objectif 10). »

---

## Vérifié sans défaut par les relecteurs

- Les points 8 bis et 8 ter (documents) sont exécutables tels qu'écrits.
- Les numéros de ligne cités au point 8 quater (`steps_ecrans.py`, ligne 203 ; `steps_observabilite.py`, ligne 759 ; `steps_partie.py`, lignes 564, 610, 729) sont exacts.
- L'ancre `_solde(state.ledger, actor_id)` du canari du portefeuille est préservée (ligne 1088). L'appel `t.passer` avec `Reason.SALE_TAX` est préservé, et les motifs nouveaux viennent après les trois de J1 (rang 1 de `SALE_TAX` inchangé).
- Les étapes protégées construisent `Ledger` avec `len(Reason)` (`steps_noyau.py`, ligne 151) : elles restent valables quand des motifs s'ajoutent. Les états qu'elles construisent restent valables grâce aux valeurs par défaut des champs nouveaux.
- Le contrat d'imports est respecté (`clients` n'importe pas `core`, `decide_for` dans `policies`).
- `tests/conftest.py` et les fichiers de `tests/observabilite/` autres que ceux cités en M10 et M11 ne dépendent d'aucun nom retiré.
- `tests/economie/test_prix.py` est listé avec une raison qui convient.
