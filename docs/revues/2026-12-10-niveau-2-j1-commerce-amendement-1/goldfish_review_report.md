Status: resolved (2026-12-10 : corrections appliquées, B2 selon la décision du propriétaire, N16 refusé)

# Rapport de résolution : étape 9, passe 2

**Cible :** `docs/designs/niveau-2-j1-commerce.md` (plan détaillé, lignes 658 à 1200), et le Technical Plan quand une correction y touche. Source des constats : `implementation_readiness_report_passe_2.md`.

**Bilan :** 4 bloquants, 20 majeurs et 16 mineurs.
- **Correction proposée :** 39 constats.
- **Correction proposée, avec une décision de conception à valider (marquée ⚖) :** 4 constats, B1, B3, M8 et M9. Une autre solution est indiquée pour chacun. B2 est décidé par le propriétaire (dotation de développement des PNJ).
- **Contesté :** aucun.
- **À trancher par le propriétaire (escalade) :** aucun.
- **Refusé :** 1 mineur.

Le plafond de relecture de l'étape 9 est atteint : les corrections appliquées ne seront pas relues par des relecteurs sans contexte.

---

## Bloquants

### [B1] `egm-implementation-readiness`, `egm-codebase-details` : gravité haute
*   **Passage :** point 8 quinquies, `versions.py` et les tests des versions.
*   **Écart :** `lire_versions` range les versions par nom de constante. Une seconde `POLICY_VERSION` écrase la première, et un fichier absent fait échouer `panneau` sur toutes les pull requests.
*   ***Suggestion :*** CORRECTION PROPOSÉE ⚖
*   ***Justification :*** vérifié dans le dépôt (`versions.py`, ligne 51 ; `panneau.py`, lignes 95 à 101). Deux mesures suffisent, sans toucher à la logique des outils :
    *   le transporteur prend une constante de nom distinct ;
    *   on ne l'ajoute à `VERSIONS` qu'une fois `hauler.py` présent sur `main`.

    *Autre solution :* indexer les versions par chemin, avec une tolérance pour un fichier absent côté `main`. Elle demande de réécrire `panneau.py`, `garde.py` et leurs tests.
*   ***Modification proposée :***
    *   Interfaces, politiques : `hauler.py` déclare `POLICY_ID = "hauler"` et `HAULER_POLICY_VERSION = 1`. Le nom diffère de `POLICY_VERSION`, parce que `versions.py` range les versions par nom de constante.
    *   Point 8 quinquies : retirer les lignes `versions.py` et « `test_versions.py`, `test_panneau.py`, `test_panneau_local.py`, `test_garde.py` ».
    *   Nouveau point **8 nonies (amendement 1). Action : suivre la version du transporteur (pull request protégée)**, ouvert dès la fusion du point 8 sexies. Comme il est protégé, il peut être ouvert en même temps que les pull requests de fonctionnalité des points 8 septies et 8 octies. Il comprend :
        *   `.github/scripts/versions.py` : `VERSIONS` gagne `("src/fourx/policies/hauler.py", "HAULER_POLICY_VERSION")`, et les docstrings disent « cinq versions » ;
        *   `tests/outillage/test_versions.py`, `test_panneau.py`, `test_panneau_local.py`, `test_garde.py` : la cinquième version, sous son nom ;
        *   le glossaire, « lecteur des versions ».
    *   Point 9 : les mentions « 8 bis à 8 octies » deviennent « 8 bis à 8 nonies », en tête du document comme dans la préface.

### [B2] `egm-implementation-readiness` : gravité haute
*   **Passage :** Technical Plan, points 1 et 6 ; S8 ; point 8 sexies.
*   **Écart :** le transporteur n'a pas d'argent au départ : il n'achète jamais.
*   ***Suggestion :*** CORRECTION PROPOSÉE (décidée par le propriétaire le 2026-12-10)
*   ***Justification :*** vérifié (`ouvrir`, `ledger.py`, ligne 70). Décision du propriétaire : « Actuellement on fournit le matos nécessaire au PNJ dans le cadre du test. Au fur et à mesure que le jeu sera finalisé, on réalisera la vraie boucle de gameplay où les PNJ devront commencer de 0 comme un joueur. » La dotation est donc un réglage de développement, comme le stock de départ des stations. Une soute pleine au prix le plus haut des stations (27 × 2 000), frais compris, coûte 54 540 : la dotation de 60 000 la couvre.
*   ***Modification proposée :***
    *   Technical Plan, point 1 : « **La dotation des PNJ (décidée le 2026-12-10).** Le réglage `npc_start_money` donne à chaque PNJ, à sa création, de l'argent émis par le compte d'émission (motif `STARTING_GRANT`). C'est un réglage de développement : il fournit aux PNJ ce que les essais demandent. Sa valeur est de 60 000, de quoi acheter une soute pleine au prix le plus haut des stations, frais compris. Quand la boucle de jeu sera finalisée, les PNJ commenceront à zéro, comme un joueur. Cette valeur appartient au jalon du monde en ligne. »
    *   Interfaces : le réglage `npc_start_money` (60000 ; 0 permis) ; le motif `STARTING_GRANT` ; dans `_creer_personnage`, l'écriture de dotation pour un acteur de type `NPC`, si la valeur est positive.
    *   Non-Goals, puce du stock de départ : « Le stock de départ et la dotation des PNJ du monde en ligne. »
    *   M11 : la borne de croissance de la masse monétaire de la fenêtre où les PNJ sont créés s'augmente de N × `npc_start_money`.
    *   M9 : ajouter le cas de la dotation dans la table des écritures.

### [B3] `egm-implementation-readiness`, `egm-codebase-details` : gravité haute
*   **Passage :** Interfaces, événements ; point 8 quater ; client.
*   **Écart :** `Trade` est anonyme, n'a ni montant ni taxe, et se fractionne. Les étapes protégées et le client ne peuvent pas retrouver « la vente de l'acteur ».
*   ***Suggestion :*** CORRECTION PROPOSÉE ⚖
*   ***Justification :*** vérifié (`steps_partie.py`, lignes 559 à 629 ; `steps_ecrans.py`, lignes 199 à 209 ; `model.py`, lignes 243 à 251).

    La correction ajoute un événement privé qui reprend les champs de `Sale` : `payment` et `tax`. Il est regroupé par ordre et par tick, et il porte l'acteur dans son enveloppe. Les étapes protégées n'ont alors qu'à remplacer `isinstance(e.payload, events.Sale)` par `compat_j1.est_vente(e.payload)`. Leurs lectures de `quantity`, `payment` et `tax`, leurs filtres sur `actor_id` et leurs comptes (une vente par soute et par tick) restent valables.

    Pour que `any(e.amount == vente.payment)` tienne, le règlement d'un ordre contre l'échelle d'une station se fait en une seule écriture de paiement et une seule écriture de taxe par tick.

    *Autre solution :* une fonction de `compat_j1.py` qui reconstruit la vente à partir des écritures du registre. Elle est plus fragile, et n'aide pas le client.
*   ***Modification proposée :***
    *   Interfaces, événements :
        *   ajouter `OrderFilled`, privé, d'étiquette `order_filled`. Ses champs : `ship_id`, `open_order_id` (`None` pour la part exécutée tout de suite), `station_id`, `item_id`, `side`, `quantity`, `payment` (ce que l'acheteur a payé), `tax` (la taxe payée par le vendeur, 0 côté acheteur) et `counterparty` (`Holder`). L'acteur de l'enveloppe est celui de l'ordre ;
        *   un `OrderFilled` est émis par ordre, par tick et par `Holder` de la contrepartie, et totalise les exécutions de ce groupe ;
        *   `Trade` reste public, et il est émis par exécution.
    *   État : `OpenOrder` gagne `ship_id` (privé).
    *   Argent, dans le Technical Plan, point 3 : « Les exécutions d'un ordre contre l'échelle d'une station, dans un même tick, sont réglées ensemble : une écriture de paiement et une écriture de taxe pour leur total, la taxe étant calculée sur ce total. »
    *   `compat_j1.py` : `est_vente(payload)` vaut vrai pour un `Sale`, ou pour un `OrderFilled` de côté `SELL`. `est_achat(payload)` vaut vrai pour un `Purchase`, ou pour un `OrderFilled` de côté `BUY`. Un `Trade` n'est ni l'un ni l'autre.
    *   Point 8 quater : écrire que les étapes protégées remplacent seulement le test de type, dans `vente_du_proprietaire`, `autre_ne_voit_pas` et `vente_du_pnj` (`steps_partie.py`), dans `deux_ventes` (`steps_ecrans.py`), et dans l'étape de `steps_observabilite.py` qui lit `Sale`.
    *   Client, point 8 sexies : `ClientModel` reconnaît ses exécutions par les `OrderFilled` et leur `ship_id`.

### [B4] `egm-implementation-readiness`, `egm-codebase-details` : gravité haute
*   **Passage :** `partie.feature`, ligne 24 ; `autre_ne_voit_pas`.
*   **Écart :** avec un `Trade` public, le scénario « aucune mise à jour de l'autre acteur ne montre la vente du propriétaire » devient faux.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Justification :*** avec la correction de B3, `est_vente` ne reconnaît pas `Trade`. L'étape reste vraie et garde son sens : l'autre acteur voit une exécution anonyme, mais ni l'`OrderFilled` du propriétaire, ni ses écritures, ni aucun événement privé.
*   ***Modification proposée :*** point 8 quater, ajouter : « `autre_ne_voit_pas` : le test de type devient `compat_j1.est_vente(e.payload) or isinstance(e.payload, events.LedgerEntryRecorded)`. Le `Trade` public n'est pas une vente du propriétaire : le texte du scénario ne change pas. »

---

## Majeurs

### [M1] `egm-codebase-details`, `egm-implementation-readiness`, `egm-style` : gravité moyenne
*   **Écart :** les étapes jouées par le serveur ne peuvent pas employer `a_quai`, qui modifie un état. Le contrat de `sell_all` n'est pas écrit, et le client minimal ne se désamarre pas.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Justification :*** dans une partie vivante, il faut envoyer `Dock` par le serveur. Les étapes peuvent jouer elles-mêmes un tick. `sell_all` met déjà ses ordres en file, un par tick. Dans le scénario des écrans, `Dock` suivi de deux ventes tient dans les 3 ticks prévus.
*   ***Modification proposée :***
    *   `compat_j1.py` :
        *   `a_quai(etat, vaisseau)` sert aux seuls états construits à la main ; dans un système sans station, il rend l'état inchangé ;
        *   nouvelle fonction `amarrer(serveur, acteur)` : si le code déclare `Dock` et que le vaisseau n'est pas amarré, elle envoie `Dock` vers la station de son système, puis joue 1 tick ;
        *   l'étape « le propriétaire ordonne à son vaisseau de vendre toute sa cargaison » appelle `amarrer` avant d'envoyer la vente.
    *   `ClientModel.sell_all()`, point 8 sexies :
        *   si le vaisseau n'est pas amarré, il met d'abord `Dock` en file ;
        *   puis un `PlaceOrder` de vente par objet, le plus gros d'abord, un par tick ;
        *   chaque ordre prend pour prix limite le plus bas niveau d'achat du carnet observé qu'il faut atteindre pour tout vendre, la plus courte durée et la source `CARGO`.
    *   `ClientModel.move` et `mine`, quand le vaisseau est amarré : ils mettent d'abord `Undock` en file.
    *   L'achat du client minimal place un `PlaceOrder` d'achat. Ce qui est livré reste au hangar jusqu'au point 8 septies.

### [M2] `egm-implementation-readiness`, `egm-codebase-details`, `egm-style` : gravité moyenne
*   **Écart :** les composants d'empreinte nouveaux, sans valeur par défaut, cassent `test_partie_reference.py` et la régénération. `test_divergence.py` n'est pas listé.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :***
    *   `Fingerprints` gagne, à la fin, `open_orders: str = ""` et `hangars: str = ""`. `next_order_id` est couvert par le composant `open_orders` : l'empreinte porte sur le couple (table, prochain identifiant).
    *   Point 8 quinquies, raison donnée pour `test_partie_reference.py` : « reste valable, grâce aux valeurs par défaut ; aucune modification n'est demandée pour `Fingerprints` ».
    *   Point 8 sexies : ajouter `tests/tools/test_divergence.py` (Modify) pour la liste `COMPOSANTS`.

### [M3] `egm-codebase-details`, `egm-implementation-readiness`, `egm-style` : gravité moyenne
*   **Écart :** la raison donnée pour `tests/rejeu/partie_reference.py` est fausse, et des noms que ce fichier espionne ne sont pas protégés.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :***
    *   Point 8 quinquies : retirer `partie_reference.py`, qui joue la partie par `play`, déjà modifié au point 8 sexies.
    *   Point 8 sexies, tick : « `_minage`, l'import `keyed_draw` dans `step.py` et le champ `_Tick.deposits` gardent leurs noms : `tests/rejeu/partie_reference.py`, protégé, les remplace par des espions. »

### [M4] `egm-implementation-readiness`, `egm-codebase-details` : gravité moyenne
*   **Écart :** l'interface de `compat_j1.py` n'est pas fixée.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :*** au point 8 quater, une table des fonctions de `compat_j1.py` :
    *   `ordre_de_vente(ship_id, item_id, quantity, tunables)` : un `Sell` avec les noms de J1, sinon un `PlaceOrder` de vente au prix limite 1, de durée `min(tunables.order_durations)`, de source `CARGO` ;
    *   `ordre_d_achat(ship_id, item_id, quantity, tunables, stock, base)` : un `Buy` avec les noms de J1, sinon un `PlaceOrder` d'achat au prix de l'offre la plus chère de l'échelle de vente de la station, pour cet objet ;
    *   `evenement_de_vente(item_id, quantity, price, tax)` : `price` est donné en unités, comme aujourd'hui. Avec les noms de J1, elle rend un `Sale`. Sinon, elle rend un `OrderFilled` de côté `SELL`, avec `counterparty = STATION` et `payment = quantity × price` ;
    *   `est_vente`, `est_achat` : comme en B3 ;
    *   `achat_a_une_station(payload)` : vrai pour un `Purchase`, ou pour un `OrderFilled` de côté `BUY` dont `counterparty` vaut `STATION` ;
    *   `montant(payload)` : le champ `payment`.

    `bornes.py` emploie `est_vente`, `achat_a_une_station` et `montant`. `test_bornes.py` remplace sa classe locale `Purchase` par `evenement_d_achat`, construit comme `evenement_de_vente`. `construire_tunables` donne aussi les valeurs de test de `ladder_steps` (5), `ladder_block` (1000), `max_open_orders` (50) et `hauler_count` (0 : les scénarios de J1 n'ont pas de transporteur).

### [M5] `egm-style`, `egm-implementation-readiness`, `egm-codebase-details` : gravité moyenne
*   **Écart :** les frais de test à 0 contredisent le minimum de 1.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :*** dans les calculs partagés, `order_fee` : « … au moins 1 si `fee_bp` est positif ; 0 si `fee_bp` vaut 0 ». Même précision au Technical Plan, point 3. Au point 8 quater : « `order_fee_bp` = 0 (frais nuls) ».

### [M6] `egm-codebase-details`, `egm-implementation-readiness` : gravité moyenne
*   **Écart :** des ancres de canaris protégés ne sont pas rappelées.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :*** au point 8 sexies, une puce « Ancres des canaris protégés, qui restent » :
    *   `_solde(state.ledger, actor_id)` dans `observe` ;
    *   dans `_commerce`, la variable locale `taxe` et l'appel `t.passer` qui nomme `Reason.SALE_TAX` ;
    *   dans `scripted_miner.py`, `decide(observation, seen_empty)` et la fonction `mettre_a_jour`, au niveau du module ;
    *   le message « compteur de destruction et écritures du tick différents » dans `tools/invariants.py`.

### [M7] `egm-implementation-readiness`, `egm-codebase-details`, `egm-style` : gravité moyenne
*   **Écart :** la règle du transporteur n'est ni complète ni typée.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :*** la règle du Technical Plan, point 6, est remplacée par des pas numérotés. Le transporteur réutilise `policies/geometry.distances` :
    1. son argent vient de la dotation des PNJ (B2), puis de ses ventes ;
    2. pour chaque objet et chaque couple de stations (A, B) dont il connaît les carnets, il calcule la quantité q, au plus une soute. Le gain vaut ce que les offres d'achat de B paient pour q, taxe déduite, moins ce que coûtent les q unités les moins chères de A. Il divise ce gain par le trajet (vaisseau → A → B, en ticks). À égalité, il choisit le plus petit couple (objet, A, B) ;
    3. si aucun gain n'est positif, ou si son portefeuille ne couvre pas l'achat et les frais, il n'envoie aucun ordre ce tick-là ;
    4. à A : `Dock`, puis `PlaceOrder` d'achat de q au prix de la q-ième unité la moins chère, pour un jour ; puis `Transfer` de chargement au tick suivant, et `Undock` ;
    5. à B : `Dock` ; s'il y a un de ses ordres de vente en file, `CancelOrder` ; s'il y a des objets dans son hangar, `Transfer` de chargement ; puis un seul `PlaceOrder` de vente de toute la soute, au prix visé, c'est-à-dire le meilleur prix d'achat de B au moment du choix, pour un jour. La part qui rencontre les offres d'achat s'exécute, le reste attend ; puis `Undock`.

    Un ordre par tick, comme tout vaisseau. La règle « au moins 95 % » est retirée, car un seul ordre fait les deux.

    Signature : `hauler.decide(observation, seen_empty) -> tuple[tuple[Order, ...], frozenset[int]]`, le même type `Politique` que `NpcHost`. Le transporteur rend `seen_empty` inchangé. `roles.decide_for(npc_ids, hauler_count) -> dict[int, Politique]`.

### [M8] `egm-implementation-readiness`, `egm-style` : gravité moyenne
*   **Écart :** le moment des contrôles, le sens de `NOT_AT_STATION` et plusieurs cas limites ne sont pas fixés.
*   ***Suggestion :*** CORRECTION PROPOSÉE ⚖
*   ***Justification :*** à J1, `_examiner` contrôle l'état au début du tick (`_refus_d_etat`), et l'achat est recontrôlé quand il passe (`_refus_d_achat`). La correction reprend ce schéma. Les choix des cas limites sont les plus simples.

    *Autre solution :* autoriser le chargement partiel et l'exécution contre soi-même.
*   ***Modification proposée :***
    *   « Les contrôles du tableau se font dans `_examiner`, sur l'état du début du tick, comme à J1. Ceux qui dépendent de l'argent, de la marchandise et du carnet (`INSUFFICIENT_FUNDS`, `QUANTITY_EXCEEDS_CARGO`, `QUANTITY_EXCEEDS_HANGAR`, `TOO_MANY_ORDERS`) sont refaits au moment où l'ordre passe, à la phase des échanges, sur l'état de ce moment, comme l'achat à J1. Le résultat de l'ordre est écrit à ce moment-là. »
    *   « `TOO_MANY_ORDERS` : le rapprochement est d'abord calculé sans rien modifier. Si un reste doit entrer en file alors que l'acteur a déjà le maximum d'ordres, l'ordre entier est refusé, sans aucune exécution. »
    *   « `INSUFFICIENT_FUNDS` vaut aussi pour une vente, si le portefeuille ne couvre pas les frais de la part qui entre en file. »
    *   « `NOT_AT_STATION` : amarré à aucune station (`Undock`, `PlaceOrder`, `Transfer`), ou pas amarré à la station de l'ordre en file (`CancelOrder`). »
    *   « Un ordre ne rencontre jamais un ordre du même acteur : il passe à l'offre suivante. »
    *   « `Transfer` ne fait jamais de chargement partiel : sans place pour toute la quantité, il est refusé (`CARGO_FULL`). » Le Technical Plan, point 5 bis, est corrigé dans ce sens.

### [M9] `egm-style`, `egm-implementation-readiness` : gravité moyenne
*   **Écart :** les écritures du registre d'une exécution ne sont pas déterminées.
*   ***Suggestion :*** CORRECTION PROPOSÉE ⚖
*   ***Justification :*** la correction proposée garde trois motifs de destruction seulement : la taxe, l'achat à une station et les frais. Les bornes et `destruction_tax_gap` restent ainsi lisibles. Payer depuis le séquestre passe toujours par une libération vers le portefeuille, suivie d'un paiement ordinaire.

    *Autre solution :* un paiement direct depuis le séquestre (`ESCROW_PAYMENT`), qui demande un motif de destruction de plus.
*   ***Modification proposée :***
    *   Motifs ajoutés, après les trois de J1, dans cet ordre : `ORDER_ESCROW` (portefeuille → séquestre), `ESCROW_RELEASE` (séquestre → portefeuille), `TRADE_PAYMENT` (portefeuille de l'acheteur → portefeuille du vendeur), `ORDER_FEE` (portefeuille → destruction) et `STARTING_GRANT` (émission → portefeuille, dotation d'un PNJ). `ESCROW_PAYMENT` disparaît.
    *   Table des écritures d'une exécution, chacune dans l'enveloppe de l'acteur du compte débité :

      | Cas | Écritures |
      | :-- | :-- |
      | ordre d'achat d'un acteur, entrant, contre une station | `ITEM_PURCHASE` : portefeuille → destruction |
      | ordre d'achat d'un acteur en file, exécuté par une station | `ESCROW_RELEASE` du montant payé, puis `ITEM_PURCHASE` |
      | ordre de vente d'un acteur, entrant ou en file, contre une station | `ITEM_SALE` : émission → portefeuille, puis `SALE_TAX` : portefeuille → destruction |
      | achat entrant contre la vente en file d'un acteur | `TRADE_PAYMENT`, puis `SALE_TAX` côté vendeur |
      | vente entrante contre l'achat en file d'un acteur | `ESCROW_RELEASE` côté acheteur, puis `TRADE_PAYMENT`, puis `SALE_TAX` côté vendeur |
      | part d'un ordre qui entre en file | `ORDER_FEE` ; pour un achat, aussi `ORDER_ESCROW` |
      | annulation ou expiration d'un achat | `ESCROW_RELEASE` du reste |
      | création d'un PNJ, si `npc_start_money` est positif | `STARTING_GRANT` : émission → portefeuille |

### [M10] `egm-codebase-details`, `egm-implementation-readiness` : gravité moyenne
*   **Écart :** les métriques sur les `Trade` ne sont pas définies, et `Fabrique.vente`, dont dépend un test protégé, n'a pas de contrat.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :***
    *   Point 8 sexies, `tests/tools/test_metrics.py` (Modify) : `Fabrique.vente(tick, portefeuille, minerai=, quantite=, prix=)` garde sa signature. Elle produit un `OrderFilled` de vente à une station (`payment = quantite × prix`, `tax` selon le taux), le `Trade` correspondant (`price = prix × 100`), et les écritures `ITEM_SALE` et `SALE_TAX`. Les valeurs fixées par `test_recalcul.py` (protégé) ne changent pas.
    *   `metrics.py` :
        *   les ventes et les taxes viennent des `OrderFilled` de côté `SELL`, et les achats aux stations des `OrderFilled` de côté `BUY` contre une station ;
        *   les frais viennent des écritures `ORDER_FEE` ;
        *   l'indice de prix lit le prix du dernier `Trade` de chaque (station, objet) ;
        *   les écritures `ORDER_ESCROW` et `ESCROW_RELEASE` ne comptent pas comme sorties pour la vitesse de circulation ;
        *   les comptes de séquestre restent dans la masse monétaire, mais n'entrent ni dans l'inégalité ni dans l'argent inactif.

### [M11] `egm-codebase-details`, `egm-implementation-readiness` : gravité moyenne
*   **Écart :** la borne d'émission ne tient plus avec le transporteur, qui revend sans miner.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :***
    *   Point 8 quinquies, `bornes.py` : soit H = `getattr(tunables, "hauler_count", 0)`, et s_min la plus petite distance en sauts entre deux stations. Le cycle le plus court d'un transporteur vaut C_h = 2 × s_min × J. On pose b′_h = ⌈W ÷ C_h⌉ + 1. La borne d'émission devient (N − H) × b′ × Q × p_max + H × max(b′, b′_h) × Q × p_max. Avec H = 0, c'est la borne actuelle. La croissance de la masse monétaire de la fenêtre où les PNJ sont créés est bornée par la borne d'émission plus N × `npc_start_money` (0 si le réglage n'existe pas).
    *   Point 8 sexies : `tools/ranges.py`, `emission_max`, applique la même formule, pour que `test_bornes_m1.py` reste égal.
    *   Point 8 quinquies : ajouter `tests/observabilite/test_bornes_m1.py` et `test_fourchettes.py` à vérifier. Ils restent valables si les deux formules restent égales ; sinon, ils passent dans la même liste.

### [M12] `egm-implementation-readiness`, `egm-style`, `egm-codebase-details` : gravité moyenne
*   **Écart :** des interfaces sont élidées.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :***
    *   **Client :**
        *   `ClientModel.place(side, item_id, quantity, limit_price, duration_ticks, source)` et `ClientModel.transfer(item_id, quantity, direction)`, avec les champs de `PlaceOrder` et `Transfer`, sans `ship_id` ;
        *   `books_for` rend un tuple de `StationBook` : `station_id`, `best_bid`, `bid_quantity`, `best_ask`, `ask_quantity`, `last_price` et `travel_ticks`, chacun `None` si absent ;
        *   `draft_order` rend un `Draft` : `filled_now`, `average_price`, `queued`, `fee`, `amount` et `wallet_after` ;
        *   `Offer`, `offers` et `proceeds` sont retirés ; `reason` et `station_here` restent.
    *   **`core/market/` :**
        *   `match(state, incoming: Incoming) -> tuple[tuple[Fill, ...], int]`. `Incoming` porte l'acteur ou la station, le côté, l'objet, la station, la quantité et le prix limite. `Fill` porte la contrepartie (identifiant d'ordre ou station), la quantité et le prix. L'entier rendu est le reste ;
        *   `fee(queued_quantity, limit_price, tunables) -> int` appelle `order_fee` ;
        *   `transfer(state, ship, item_id, quantity, direction) -> State` ;
        *   `dock(state, ship, station_id) -> State` et `undock(state, ship) -> State`.

### [M13] `egm-codebase-details` : gravité moyenne
*   **Écart :** `Item` vit dans `schema/market.py`, pas dans `core/tunables.py`.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :*** au point 8 sexies, `Item.start_stock` est ajouté dans `schema/market.py`. Interfaces : « `start_stock` est public, avec la liste des objets (`PublicTunablesView.items`) : c'est voulu, puisque le stock de départ se voit dans les carnets. »

### [M14] `egm-style` : gravité moyenne
*   **Écart :** S1 place « le plus ancien » avant l'échelle de la station.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :*** S1 suit l'ordre du Technical Plan : prix, puis échelle de la station, puis ordre le plus ancien, puis rang de départage. Texte retenu, celui de la recommandation du rapport.

### [M15] `egm-style` : gravité moyenne
*   **Écart :** la mesure avant la fusion renvoie au mauvais point, et n'a pas de seuil de durée.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :*** « les fourchettes du Technical Plan, point 8 ». « La partie générée de la CI doit tenir sous la limite de 10 minutes du contrôle `panneau`. »

### [M16] `egm-style` : gravité moyenne
*   **Écart :** le point 9 précisé contredit la phrase d'origine sur le retrait de `compat_j1.py`.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :*** la phrase recommandée par le rapport : « Remplace la phrase précédente : … du prochain amendement de J1, ou de J2 s'il vient avant : la protégée d'abord, puis celle de scénarios. »

### [M17] `egm-style` : gravité moyenne
*   **Écart :** « registre » et `volume` entrent en collision avec des termes déjà fixés.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :***
    *   « registre des cadres » devient « liste des cadres (`layout.SCREENS`) », et « le registre » devient « la table des icônes (`THINGS`) » ;
    *   `Slice.delivered` devient `traded` (quantité échangée), pas `volume` ;
    *   le glossaire gagne « quantité échangée ».

### [M18] `egm-style` : gravité moyenne
*   **Écart :** à quai, les touches `h` et `q` changent de sens sans que les onglets concernés soient dits.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :*** « À quai, sur tous les onglets, l'aide est sur `?` et `q` désamarre. Hors quai, `h` et `q` gardent leur sens. »

### [M19] `egm-style`, `egm-implementation-readiness` : gravité moyenne
*   **Écart :** le tri de `holders`, les étiquettes et les valeurs des énumérations ne sont pas fixés.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :***
    *   `holders` est trié dans l'ordre de déclaration de `Holder`, sans doublon.
    *   Les étiquettes suivent la forme existante (`tag="sale"`) : `dock`, `undock`, `place_order`, `cancel_order`, `transfer` ; `trade`, `order_filled`, `order_placed`, `order_cancelled`, `order_expired`, `transferred`, `docked`, `undocked`.
    *   Les valeurs des énumérations suivent la forme d'`ActorKind` :
        *   `Side` : `BUY = "buy"`, `SELL = "sell"` ;
        *   `Source` : `CARGO = "cargo"`, `HANGAR = "hangar"` ;
        *   `Direction` : `LOAD = "load"`, `UNLOAD = "unload"` ;
        *   `Holder` : `STATION = "station"`, `HUMAN = "human"`, `AI_PLAYER = "ai_player"`, `NPC = "npc"`.

### [M20] `egm-style`, `egm-implementation-readiness` : gravité moyenne
*   **Écart :** S8 ne fixe ni la graine ni les réglages.
*   ***Suggestion :*** CORRECTION PROPOSÉE
*   ***Modification proposée :*** le texte recommandé par le rapport : graine 1, `tunables.toml`, 30 000 ticks. Il est vérifié à la mesure avant la fusion.

---

## Mineurs

Pour chacun, la correction est celle que recommande le rapport.

*   **[N1] Correction proposée :** retirer la ligne de `test_determinisme_statique.py`, qui couvre déjà `core/` par `rglob`.
*   **[N2] Correction proposée :** retirer la ligne de `test_scenarios.py`.
*   **[N3] Correction proposée :** les colonnes de segment se déduisent des types msgspec. `segments.py` et `events_writer.py` ne changent que pour les versions ; les champs nouveaux sont des entiers, des énumérations ou `None`.
*   **[N4] Correction proposée :** `test_frames.py` passe en Create.
*   **[N5] Correction proposée :** les trois exclusions de mutation, dans `setup.cfg` comme dans `test_mutation.py`, dans l'ordre `hangar_view.py`, `station_view.py`, `system_view.py`, à la suite de `market_view.py`.
*   **[N6] Correction proposée :** lister les phrases à changer. Aucune ne change dans `rejeu.feature` ni dans `observabilite.feature`. `partie.feature` et `ecrans.feature` gardent leur texte, grâce à `amarrer` et à `sell_all` (M1).
*   **[N7] Correction proposée :** le passage aux `Trade` et le renommage `traded` se font au point 8 octies seulement. Au point 8 sexies, `price_history.py` ne change que pour compiler.
*   **[N8] Correction proposée :** `THINGS` est un dictionnaire, à côté d'`ICONES` et de `SYMBOLES_SIMPLES` : clé, puis (glyphe, symbole simple). `TOUCHES_ONGLETS` gagne `3` et sa touche AZERTY `"`.
*   **[N9] Correction proposée :** la préface est resserrée comme le recommande le rapport.
*   **[N10] Correction proposée :** les valeurs du tableau sont écrites comme dans `tunables.toml`. « Inférieur à 1 » remplace « nul ». k va de 0 à `steps` − 1. Une seule forme d'arrondi : « arrondi vers le bas » et « arrondi vers le haut », comme le texte d'origine.
*   **[N11] Correction proposée :** les formulations des refus et de l'enveloppe sont corrigées, et la cellule de `PlaceOrder` est découpée en étapes numérotées.
*   **[N12] Correction proposée :** « ligne » au lieu de « rang » dans `SCREENS` ; meilleure offre d'achat (la plus haute) et meilleure offre de vente (la plus basse) ; « types d'éléments de la carte ».
*   **[N13] Correction proposée :** point 8 ter, « distincte de celle du point 8 bis ». La phrase sur M6 est complétée. Le glossaire emploie « PNJ transporteur (`hauler`) », avec un renvoi à « métier », et gagne « prix limite », « rang de départage » et « marché de loin ».
*   **[N14] Correction proposée :** les formulations du point 8 sexies sont corrigées, dont « s'importe et passe `mypy` ».
*   **[N15] Correction proposée :** les numéros de ligne d'autres fichiers sont remplacés par des noms de fonctions d'étapes. Le système est noté « U+25C6 ». Les touches deviennent « Page préc., Page suiv. ». « Service Hangar et soute ». Le pas de `←` `→` est de 1, et de 100 avec Majuscule ; un ordre se choisit dans « Tes ordres ici » avec `↑` `↓` quand ce cadre a le focus (Tab).
*   **[N16] Refusé :** la phrase du point 9 précisé reprend la forme de l'objectif 10, où le critère de sortie est écrit comme ce que le propriétaire doit dire. La phrase d'origine est d'ailleurs gardée juste au-dessus. Ce mineur peut être appliqué si tu le souhaites.
