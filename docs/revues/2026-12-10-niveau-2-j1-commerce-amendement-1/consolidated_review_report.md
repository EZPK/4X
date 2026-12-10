# Revue EGM de l'amendement 1 de J1 : rapport consolidé

**Cible :** `docs/designs/niveau-2-j1-commerce.md`, document de travail du 2026-12-10, non commité (1 338 lignes ; partie fonctionnelle : lignes 1-735 ; plan détaillé : lignes 736-1338).
**Mode :** rapport consolidé, étapes 5 à 9 enchaînées sans correction entre les étapes. Les numéros de ligne renvoient tous à la même version du document.
**Liste de lecture des relecteurs :** `CLAUDE.md`, `docs/glossaire.md`, `docs/feuille-de-route.md`, `.github/chemins-proteges.txt`, plus les fichiers cités par le document.

## Verdict

**Non prêt.** L'étape 9 trouve 5 bloquants : avec le plan tel qu'il est écrit, la pull request du point 8 septies ne peut pas avoir des contrôles obligatoires verts. Les deux vues d'ensemble (étapes 5 et 8) concluent « à réviser » : l'amendement répond par une dizaine de mécaniques à quatre constats qui portent sur la présentation.

Avant toute correction de détail, une question de périmètre est à trancher par le propriétaire (action A0). Selon sa réponse, une quinzaine de constats disparaissent ou se réduisent.

## Statut des relecteurs

| Étape | Rapport | Relecteurs | Statut | Bilan après dédoublonnage |
| :-- | :-- | :-- | :-- | :-- |
| 5, vue d'ensemble | `zoom_out_report.md` | `egm-zoom-out` (deux instances) | terminé | 0 bloquant, 10 majeurs, 9 mineurs |
| 6, compréhension | `comprehension_report.md` | `egm-comprehension` | terminé | 0 bloquant, 8 majeurs, 5 mineurs |
| 7, critique | `critic_report.md` | `egm-design`, `egm-structural`, `egm-style` | terminé | 0 bloquant, 21 majeurs, 35 mineurs |
| 8, vue d'ensemble intermédiaire | `intermediate_zoom_out_report.md` | `egm-zoom-out` | terminé | 0 bloquant, 10 majeurs, 4 mineurs |
| 9, prêt à suivre | `implementation_readiness_report.md` | `egm-implementation-readiness`, `egm-codebase-details`, `egm-style` | terminé | 5 bloquants, 32 majeurs, 29 mineurs |

Aucun relecteur ne relève de terme interdit ni de nom propre inventé. Limites : à l'étape 5, une instance n'a regardé aucune maquette, l'autre deux sur cinq ; à l'étape 6, le contenu des ADR 0015 et 0017 n'a pas été lu.

Les synthétiseurs ont recontrôlé dans le dépôt les affirmations factuelles qui fondent les bloquants et plusieurs majeurs (code de `map_view.py`, `units.py`, `state.py`, `noyau.feature`, `test_canaris.py`, `.importlinter`, `ci.yml`, `test_partie_reference.py`) : elles sont exactes.

---

## A0. La question de périmètre (à trancher par le propriétaire)

- **Constat (étapes 5 et 8) :** les quatre constats de la partie d'essai du 2026-12-09 portent sur la présentation : prix mal présentés, stations dures à trouver, actions invisibles, marché au mauvais endroit. Ce qui y répond directement, ce sont les files d'ordres, l'écran de station, la barre des actions et le transporteur. Les autres mécaniques sont des souhaits du propriétaire, décidés le 2026-12-10, que les relecteurs ne contestent pas mais qu'aucun texte ne relie au critère de sortie :
  - le loyer et le « retrait seulement » ;
  - les modules à stock fini ;
  - l'amarrage dans le noyau ;
  - le monde de 60 systèmes et les 14 ressources ;
  - les frais, les trois durées et l'expiration copiés d'EVE.
- **Conséquences relevées :** la partie d'essai ne revient qu'après six pull requests, dont une très grosse (8 septies). Si elle échoue, on ne saura pas quelle pièce en est la cause. Le retard imposé à M4 n'est pas écrit.
- **Ce que retirer règle :** d'après l'étape 8, le loyer cause le carnet croisé par un ordre bloqué (ligne 404) ; les frais s'évitent avec un prix limite de 1 ; les modules causent trois constats de conservation ; l'amarrage cause le recouvrement des codes de refus. Retirer ces quatre mécaniques fait disparaître ou réduit Critique Major 2, 3, 6, 7, 8, 14 et 19, Compréhension 4 à 7 et 12, et plusieurs constats de l'étape 9 (M5, M6, M22, M24, M25, M31).
- **Options des relecteurs :**
  - (a) Découper en deux étapes, chacune avec sa partie d'essai : d'abord files d'ordres, écran de station, barre des actions et transporteur, sur le monde actuel ; ensuite ressources, monde agrandi, modules et hangar payant (amendement 2, ou début de J2).
  - (b) Garder un seul bloc, mais ajouter une partie d'essai avant le point 8 nonies, et écrire pour chaque mécanique le constat auquel elle répond, ainsi que l'effet sur M4.
  - (c) Garder un seul bloc tel quel. Les versions minimales du loyer et des frais décrites par l'étape 8 deviennent alors obligatoires : sans elles, le carnet se croise et les frais s'évitent.

---

## Actions consolidées

### 🔴 Bloquants (étape 9)

| N° | Action | Sources |
| :-- | :-- | :-- |
| B1 | Étendre `compat_j1.py`, ou lister les étapes protégées à réécrire, pour que les étapes construisent l'état et les réglages avec les champs nouveaux (`Station`, `Actor`, `Ship` et `State` n'ont aucune valeur par défaut) et ne lisent plus `Sale`. | Étape 9 B1 |
| B2 | Ajouter aux points 8 quater et 8 quinquies les fichiers protégés qui vont casser : `tests/rejeu/test_partie_reference.py`, `tests/scenarios/rejeu.feature`, `observabilite.feature`, `tests/outillage/test_workflows.py`, `test_panneau.py`, `test_panneau_local.py`, `test_versions.py`, `test_garde.py`, `.github/scripts/versions.py`. Dire comment `ore_1` se lit pendant la pull request de scénarios, alors que le code a encore `ore_a` et `ore_b`. | Étape 9 B2 et synthèse des fichiers |
| B3 | Traiter le scénario protégé de `noyau.feature` qui attend 90 unités en 9 ticks (ligne 28) : `mining_period` plafonne le débit à 1 unité par tick. Changer le scénario au point 8 quater, ou garder un débit par tick supérieur à 1 (un réglage `mining_rate` par objet plutôt qu'une période). | Étape 9 B3, M10 |
| B4 | Traiter le scénario « deux ventes du même vaisseau dans un tick, seule la première est examinée » (`SUPERSEDED`, lignes 77-84) : la nouvelle règle borne les ordres du marché par le seul budget d'actions. Choisir la règle, puis réécrire le scénario au point 8 quater ou garder `SUPERSEDED` pour `PlaceOrder`. | Étape 9 B4, M1 |
| B5 | Avancer le canari `vente-sans-taxe-ecrite.json` : `tests/outillage/test_canaris.py` (lignes 174-179) vérifie les ancres à chaque pull request, donc supprimer `_commerce` au point 8 septies fait échouer `tests-outillage`, un contrôle obligatoire. Le canari doit être réancré dans la même pull request que le code, ou rendu tolérant avant. | Étape 9 B5 ; corrige ce que dit le point 8 octies |

### 🟡 Majeurs, à corriger quel que soit le périmètre

| N° | Action | Sources |
| :-- | :-- | :-- |
| C1 | **Fourchettes obligatoires.** La ligne « destruction égale aux taxes et aux achats » (ligne 490) et le contrôle `destruction_tax_gap` (fourchette 0 à 0) échouent au premier frais ou loyer payé. Redéfinir la destruction avec tous ses motifs. La borne d'émission doit intégrer le coefficient de station ; elle est très large avec le plasma à 400 (borne par objet : à reporter, selon l'étape 8). | Critique M3, N35 ; Compréhension 2 ; Étape 8 n°8 ; Étape 9 M15 |
| C2 | **Une seule mesure pour l'objectif 9.** « File vide », « sans vente » et « pleine » sont trois mesures distinctes. En choisir une, la définir (sur quelle durée, quelles files), dire si la limite de J1 sur les stocks pleins reste un contrôle, et aligner `test_prix.py` et la mesure avant fusion. | Étape 5 M10 ; Compréhension 2 ; Critique M4 ; Étape 9 M15 |
| C3 | **Renvois des objectifs vers les scénarios.** Objectif 5 → S7, objectif 7 → S3 ou S6, objectif 12 → S8 ; dire comment l'objectif 4 est vérifié (aucun nouveau scénario ne reprend l'ancien S4) et mettre à jour le CUJ C ; ranger S10 après S9. | Étape 5 M9 ; Compréhension 1 ; Critique M5 |
| C4 | **Carnet croisé.** Quand le stock d'une station change (consommation, exécution), ses blocs peuvent croiser un ordre d'acteur déjà en file sans qu'aucun rapprochement ne se déclenche. Faire passer la marche des stations dans le rapprochement à chaque tick. | Critique M1 ; Étape 8 n°6 ; Étape 9 M8 |
| C5 | **Objet qu'une station n'échange pas.** Ajouter un refus (par exemple `ITEM_NOT_TRADED_HERE`) et dire ce que montrent `books_for` et l'objectif 9. Dire où se revend un module démonté (nulle part avant J2, si c'est le choix). | Compréhension 5 ; Étape 8 n°9 |
| C6 | **Visibilité.** Les carnets publics, avec le type d'acteur par niveau, et l'enveloppe de l'événement public `Trade` révèlent où un humain est présent et qui possède l'ordre, contre l'ADR 0005. Écrire la conséquence assumée, ou rendre ces champs privés (`Holder` : à trancher par le propriétaire, selon l'étape 8). | Critique M9 ; Étape 8 n°7 ; Étape 9 M9 |
| C7 | **Règles du noyau à fixer.** Le moment des contrôles et la clé de l'ordre unique ; l'ordre des refus de `Dock`, `Undock`, `Transfer`, `FitModule`, `CancelOrder` ; l'identifiant d'ordre, le rang de départage et l'entité unique du tirage `rapprochement` ; la libération du séquestre et les écritures du registre ; les signatures des fonctions de `core/market/` ; les bornes de temps de l'expiration. | Compréhension 6 et 10 ; Étape 9 M1, M2, M3, M6, M13, M22 |
| C8 | **Empreintes et segments.** Ajouter `src/fourx/core/fingerprints.py` (tables `orders` et `hangars`), une colonne de segment pour tout champ nouveau des événements, et le système de référence des événements de proximité (`Docked`, `Undocked`, `ModuleFitted`) dans `observe`. | Étape 9 M4, M24, M25 |
| C9 | **Calculs de `schema/market.py`.** Partir des fonctions existantes, donner la formule des blocs en centièmes, le bloc partiel, et dire si les modules ont un coefficient (marche ou bloc unique). | Compréhension 9 et 12 ; Critique N3, N4 ; Étape 9 M7 |
| C10 | **PNJ exécutables.** Écrire les politiques au niveau d'un algorithme. Donner au transporteur une place pour sa mémoire dans l'hôte. `npc_host.py` ne peut pas appeler `world.npc_roles`, car `.importlinter` (lignes 48-56) interdit à `clients` d'importer `core` : déplacer le rôle (dans l'observation, ou dans `tools`/`server`). Suivre la version de `hauler` par un contrôle. Le transporteur doit envoyer un `Transfer` de la soute vers le hangar si le test de l'ADR 0014 l'exige. | Critique M7 ; Étape 9 M11, M12, M20 |
| C11 | **Test de l'ADR 0014.** Ramener le test à ce que l'ADR demande (« envoyé et accepté au moins une fois »), ou justifier les exigences ajoutées (« des deux côtés », « dans les deux sens », une expiration). L'expiration est presque impossible en 30 000 ticks avec une durée minimale de 28 800 : prévoir une durée courte dans les réglages de test. | Compréhension 13 ; Critique M8 ; Étape 8 n°5 |
| C12 | **Fichiers manquants au plan.** `src/fourx/server/game.py` (`create_character`), `src/fourx/clients/analysis.py`, `textual_app.py` au point 8 septies ; `tests/test_point_d_entree.py`, `tests/mesure/test_indicateur_avance.py`, `tests/clients/test_force_layout.py`, `tests/clients/test_analysis.py` (n'existe pas : à créer) ; `docs/designs/niveau-2-m2-observabilite.md` (objectif « `panneau` sous 5 minutes ») au point 8 ter. | Étape 9 M16, M23, synthèse des fichiers |
| C13 | **`panneau`.** Décrire le découpage d'après le code actuel, ou retenir la solution plus simple que proposent les étapes 5 et 8 : relever `timeout-minutes` après une mesure dans la CI. Dans les deux cas, dire que l'objectif « sous 5 minutes » du niveau 2 de M2 est dépassé. | Étape 5 M5 ; Étape 8 n°10 ; Étape 9 M14 |
| C14 | **Feuille de route et ADR 0017.** La feuille de route n'a pas de ligne J2 à modifier : ajouter J2 à J4 et dire le sort de M6 au point 8 ter. Le point 9 du Technical Plan dit « à rédiger » pour des ADR proposées. | Critique M12 ; Étape 9 M18 ; Étape 5 N1 |
| C15 | **Glossaire.** Compléter la liste du point 8 ter : vente, achat, onglet Marché, historique des prix, réglages publics, motif, destruction, référence scriptée, calcul du prix, gisement. | Compréhension 8 ; Étape 9 M19 |
| C16 | **Passages d'origine contredits sans marque.** L'alternative A est désormais adoptée ; les risques « les PNJ n'achètent jamais » et « acheter, attendre, revendre » sont dépassés ; le sort de la « raison du prix » et le prix affiché d'un objet jamais échangé ne sont pas dits ; le zoom et le déplacement de la carte existent déjà (`zoom`, `pan`, `center_on` dans `map_view.py`), et les touches `z` / `x` deviendraient `+` / `-` sans le dire. | Étape 5 M6, M8 ; Compréhension 8 ; Critique M13, N7 |
| C17 | **Cohérence du texte.** Le PNJ « marchand » est le `hauler` (le dire, un seul nom) ; le CUJ E achète avant de s'amarrer ; l'écran de station est un troisième onglet, il ne « remplace » pas la carte ; le point 5 précisé contredit l'ADR 0016 sur la place de la marche ; « créé avec le monde » doit couvrir les modules créés avec un personnage, sans compter deux fois le stock de départ. | Compréhension 3, 7 ; Critique M6, M10, M11, M14, M15 ; Étape 5 N8 |
| C18 | **Vocabulaire.** « Ordre » a trois sens, dont un fixé par le glossaire ; définir « rencontrer » ; « marche » se confond avec « marché » ; « compte de dépôt » doit être « séquestre » ; « production » est ambigu ; `rent_per_volume_bp` détourne le suffixe `_bp` ; collisions `order_id` et `State.orders`. Selon l'étape 8, ne corriger que les endroits ambigus. | Critique M16 à M19, M21, N10 ; Étape 9 M26, M28, M30 ; Étape 8 n°12 |
| C19 | **Convention d'amendement.** Des paragraphes de l'amendement sont sans marque ; des objectifs « précisés » sont réécrits ; « J1 » désigne parfois le plan d'origine ; les types de pull request des points 8 octies et 9 sont mal nommés. Garder les marques existantes, sans en créer de nouvelle. | Critique M20 ; Étape 9 M29, M32 ; Étape 8 n°11 |
| C20 | **Réglages et écran.** Compléter les valeurs des réglages, la liste des réglages retirés et leurs contrôles ; fermer les choix d'interface du point 8 nonies ; un seul registre d'icônes (étendre `units.py`, où vivent déjà `ICONES` et `SYMBOLES_SIMPLES`, au lieu de créer `icons.py`). | Étape 9 M17, M21 ; Étape 5 N4 |

### 🟡 Majeurs qui dépendent de A0

| N° | Action si la mécanique est gardée | Sources |
| :-- | :-- | :-- |
| D1 | **Loyer et retrait seulement :** décrire une version minimale qui ne bloque pas un ordre d'achat dans le carnet (ligne 404), et un PNJ qui joue le cas (ADR 0014). Dire si les objets bloqués dans un ordre de vente comptent dans le volume. | Étape 5 M2 ; Étape 8 n°1 ; Compréhension 12 |
| D2 | **Frais :** fixer l'unité (centièmes ou unités : facteur 100 selon la lecture), le plancher, et le cas d'un ordre exécuté en entier tout de suite. Avec la valeur de l'ordre au prix limite, un vendeur à limite 1 ne paie presque rien. | Étape 5 M7 ; Compréhension 4 ; Critique M2 ; Étape 8 n°2 ; Étape 9 M5 |
| D3 | **Modules :** 27 modules au total, sans reconstitution ; le mineur v4 peut épuiser le stock avant J2. Le dire comme conséquence assumée. | Étape 5 M3 ; Critique N9 ; Étape 8 n°3 |
| D4 | **Amarrage :** supprimer des codes de refus plutôt qu'écrire des règles d'emploi (`NOT_DOCKED` et `NOT_AT_STATION` se recouvrent ; `UNKNOWN_STATION`, `STATION_NOT_HERE`, `NOT_AT_ORDER_STATION` aussi). | Étape 5 M4 ; Compréhension 6 ; Étape 8 n°4 ; Étape 9 M31 |

### 🟢 Mineurs

Une soixantaine de mineurs, surtout de style, dans `critic_report.md` (N1 à N35) et `implementation_readiness_report.md` (section « Mineurs »). S'y ajoutent les mineurs N2, N3 et N5 à N9 de l'étape 5 (exception au stock de départ décrite deux fois, `layout.SCREENS`, `Holder`, découpage de `core/market/`, raisons de rejet réduites à la décision du propriétaire) et 13 et 14 de l'étape 8. Ils se corrigent dans la même passe que C17 à C19.

---

## Matrice de traçabilité

| Constat brut | Action |
| :-- | :-- |
| Étape 5 M1 | A0 |
| Étape 5 M2, M3, M4, M7 | A0, D1, D3, D4, D2 |
| Étape 5 M5 | C13 |
| Étape 5 M6, M8 | C16 |
| Étape 5 M9 | C3 |
| Étape 5 M10 | C2 |
| Étape 5 N1 | C14 |
| Étape 5 N4 | C20 |
| Étape 5 N8 | C17 |
| Étape 5 N2, N3, N5, N6, N7, N9 | Mineurs |
| Compréhension 1 | C3 |
| Compréhension 2 | C1, C2 |
| Compréhension 3, 7 | C17 |
| Compréhension 4 | D2 |
| Compréhension 5 | C5 |
| Compréhension 6 | C7, D4 |
| Compréhension 8 | C15, C16 |
| Compréhension 9 | C9 |
| Compréhension 10 | C7 |
| Compréhension 11 | C14 |
| Compréhension 12 | C9, D1, mineurs |
| Compréhension 13 | C11 |
| Critique M1 | C4 |
| Critique M2 | D2 |
| Critique M3, N35 | C1 |
| Critique M4 | C2 |
| Critique M5 | C3 |
| Critique M6, M10, M11, M14, M15 | C17 |
| Critique M7 | C10 |
| Critique M8 | C11 |
| Critique M9 | C6 |
| Critique M12 | C14 |
| Critique M13, N7 | C16 |
| Critique M16 à M19, M21, N10 | C18 |
| Critique M20 | C19 |
| Critique N3, N4 | C9 |
| Critique N9 | D3 |
| Autres mineurs de la critique | Mineurs |
| Étape 8 n°1 à 4 | A0, D1 à D4 |
| Étape 8 n°5 | C11 |
| Étape 8 n°6 | C4 |
| Étape 8 n°7 | C6 |
| Étape 8 n°8 | C1 |
| Étape 8 n°9 | C5 |
| Étape 8 n°10 | C13 |
| Étape 8 n°11 | C19 |
| Étape 8 n°12 | C18 |
| Étape 8 n°13, 14 | Mineurs |
| Étape 9 B1 à B5 | B1 à B5 |
| Étape 9 M1 | B4, C7 |
| Étape 9 M2, M3, M6, M13, M22 | C7 |
| Étape 9 M4, M24, M25 | C8 |
| Étape 9 M5 | D2 |
| Étape 9 M7 | C9 |
| Étape 9 M8 | C4 |
| Étape 9 M9 | C6 |
| Étape 9 M10 | B3 |
| Étape 9 M11, M12, M20 | C10 |
| Étape 9 M14 | C13 |
| Étape 9 M15 | C1, C2 |
| Étape 9 M16, M23 | C12 |
| Étape 9 M17, M21 | C20 |
| Étape 9 M18 | C14 |
| Étape 9 M19 | C15 |
| Étape 9 M26, M28, M30 | C18 |
| Étape 9 M27 | C7 (visibilité des champs de `OpenOrder` et tri de `State`) |
| Étape 9 M29, M32 | C19 |
| Étape 9 M31 | D4 |
| Mineurs de l'étape 9 | Mineurs |

## Ordre de traitement proposé

1. Le propriétaire tranche A0, puis, si besoin, les points que les relecteurs lui renvoient : `Holder` et la conséquence assumée sur la visibilité (C6), la règle de l'ordre unique (B4), le débit de minage (B3).
2. L'agent de code corrige le document : bloquants B1 à B5, puis C1 à C20, puis D1 à D4 selon A0, puis les mineurs.
3. Nouvelle passe de l'étape 9 sur le plan corrigé (une seule relecture permise par étape), puis approbation par le propriétaire.

## Suite de la revue (2026-12-10)

- **Décisions du propriétaire après ce rapport :** A0 = (a), découper ; amarrage gardé ; frais, trois durées et expiration gardés, avec les règles corrigées. L'amendement 1 a été réécrit au périmètre réduit.
- **Seconde passe de l'étape 9** (la seule permise) sur le texte réduit : `implementation_readiness_report_passe_2.md`. Verdict : pas prêt (4 bloquants, 20 majeurs, 16 mineurs).
- **Résolution :** `goldfish_review_report.md`.
  - Toutes les corrections proposées ont été appliquées. B2 suit la décision du propriétaire : une dotation de développement des PNJ, `npc_start_money`. N16 a été refusé.
  - Le plafond de relecture étant atteint, ces corrections n'ont pas été relues par des relecteurs sans contexte.
