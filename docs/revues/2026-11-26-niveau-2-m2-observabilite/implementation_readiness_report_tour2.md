# Étape 9 : test de préparation à l'implémentation, relecture (tour 2)

**Cible :** `docs/designs/niveau-2-m2-observabilite.md`, lignes 693 à 926 (version du commit `701baec`) ; spécification en contexte.
**Relecteurs, sans contexte, en parallèle :** prêt à coder : 2 Blocker, 9 Major, 11 Nit ; exactitude par rapport au code : 3 Blocker, 12 Major, 8 Nit ; style : 0 Blocker, 8 Major, 14 Nit.

**Statut : resolved, sans nouvelle relecture** (limite d'une relecture atteinte) — le 2026-11-30, le propriétaire a choisi de retirer les scénarios du panneau (alternative AF) et de corriger puis conclure.

**Vérifications de l'agent de code :** le monde de la graine 1 a 2 stations, aux prix (10, 15) et (12, 12) ; bornes de l'indice 814 à 1 227 ‰, de la vitesse 200 ‰ (calculées le 2026-11-30) ; DuckDB 2.0.0 fournit `py.typed`.

## Constats et résolution

- **S9 et S10 réussissent dès le point 12 alors qu'ils sont en attente** (`tests/scenarios/conftest.py`, `xfail(strict=True)`) [PC-B1, EX-B1] — scénarios retirés (décision du propriétaire) ; huit scénarios S1 à S8.
- **`Serveur.evenements()` rendrait un tuple, appelé après la fermeture** [PC-B2, EX-B2] — `list(self.jeu.events())` ; `Game.events()` valable après `close()`.
- **mutmut ne copie ni `notebooks/` ni `outils/`** [EX-B3] — `also_copy` complété au point 3 ; tests longs marqués `lent`.
- **S5 et S6 pourraient réussir au point 8** [PC-M1, EX-M2] — leurs étapes passent par `fourx.tools.homepage`.
- **Mutation** [PC-M2, EX-M1] — fichiers ayant une base listés ; plancher de 80 % sur `schema/events.py` ; test de `on_tick`.
- **`panel jouer` sans durée** [PC-M3, EX-M5, ST-8] — option `--ticks`.
- **Imports inutilisés** [PC-M4, EX-M3] — `partie_reference.py` importe `play` ; `__main__.py` retire `npc_count` et `Tunables`.
- **`run_state` sans ordre de décision** [PC-M5] — ordre écrit au Technical Plan, point 3.
- **Unités systemd** [PC-M6, EX-M10] — directives exactes (`PATH`, `UV_PYTHON`, `UV_PYTHON_DOWNLOADS`, `ExecStartPre` conditionnel).
- **Niveau 1 qui dit « événements v1 » (§9, §11)** [PC-M7] — ADR 0009 rédigée au statut « proposée » (correction du niveau 1, §9 et §11, à l'acceptation) ; le plan d'approbation (point 2) la cite.
- **Signatures et formes non fixées** [PC-M8, EX-M8] — `BuildState`, `GithubState`, types d'`economy_status` et `progress_status`, `Ranges`, `page_values` et clés `data-cle`, paramètres des notebooks, `grandeurs()`, invariant 2 pour les compteurs ; test des notebooks clé par clé.
- **Journal en lecture seule** [PC-M9, EX-M7] — `run_info`, journal ouvert en `mode=ro&immutable=1`.
- **Tâche `panneau` incomplète** [EX-M4, PC-N3] — écrite sur le modèle de `mutation`.
- **Bornes de l'indice fausses pour la graine 1** [EX-M6, ST-16] — calculées sur les stations de l'état initial : 814 à 1 227 ‰.
- **Reprise des tests de `garde.py`** [EX-M9] — signature d'`analyser`, `retirer_bloc` paramétré, trois tests nommés.
- **Test de `panneau_local.py`** [EX-M11, PC-N7] — commandes injectables.
- **`"0/issued"`** [EX-M12, PC-N4] — `"1/issued"`.
- **Style** [ST-1 à ST-7] — renvoi « point 12 bis », condition de l'ADR, « partie générée », « base » défini, « de chaque côté », « marqueurs », « deux sections qui ont un statut ».
- **Nits** — appliqués pour la plupart (émission de 1 à `emission_max`, ordre de la protection, `versions.py --chemins`, assertion « money_supply » gardée, `github` en échec quand `error`, quatre appels) ; les autres restent ouverts pour l'implémentation.
