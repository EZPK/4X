# Étape 7 : revue critique, tour 4

**Cible :** `docs/designs/niveau-2-m2-observabilite.md`, lignes 1 à 588 (FeatureRange, version du commit `80113bc`), et `docs/adr/0008-tools-importe-clients-et-policies.md`.
**Relecteurs, sans contexte, en parallèle (nouveaux agents) :**
- conception (`agents/design_critic.md`, standard `feature-spec-standard.md`) : 1 Blocker, 5 Major, 13 Nit ;
- structure (`agents/structural.md`, standard `feature-spec-standard.md`) : 0 Blocker, 4 Major, 9 Nit ;
- style (`agents/style.md`) : 0 Blocker, 5 Major, 15 Nit.

Les trois relecteurs ont rendu leur rapport. **Le tour n'est pas propre**, et **l'instabilité continue** : le Blocker porte de nouveau sur l'isolement de la construction quotidienne, corrigé au tour 3. Il reste un tour au plus (tour 5) ; deux tours propres consécutifs ne sont plus possibles.

---

## 🔴 Blocker

**B1. L'isolement fuit par le cache et les Python d'`uv`, montés en écriture.** [conception-B1]
- Le propriétaire se sert de `~/.cache/uv` et `~/.local/share/uv/python` dans ses sessions non isolées. Le code de `main` exécuté par le service peut y modifier une roue dépaquetée ou ajouter un `sitecustomize.py`, exécutés ensuite avec tous les droits du propriétaire. C'est le motif même du rejet de l'alternative U : deux modèles de menace contradictoires.
- Correction : cache et Python propres au service sous `~/.local/share/fourx/` (`UV_CACHE_DIR`, `UV_PYTHON_INSTALL_DIR`, `UV_PYTHON_DOWNLOADS=never`), `uv` et l'interpréteur de mise en lecture seule, et un contrôle d'écriture au démarrage ; ou bien déclarer qu'un code délibérément malveillant n'entre pas dans le modèle de menace, et revoir la raison du rejet de U.

## 🟡 Major

**M1. Le juge de la tâche `panneau` tourne dans la même tâche que le code de la branche, exécuté avant lui.** [conception-M1] Le code de la branche peut modifier `$GITHUB_ENV`, `$GITHUB_PATH`, le dossier personnel ou le cache du runner. Correction : deux tâches (`panneau-jouer` téléverse les seuls segments ; `panneau` juge sans exécuter la branche), ou réduire l'affirmation à une protection contre l'erreur.

**M2. Le déterminisme de la partie générée n'est vérifié par rien.** [conception-M2] `policies`, `clients` et `server` ne sont pas soumis aux invariants de déterminisme ; le contrôle `rejeu` rejoue un journal. Correction : `PYTHONHASHSEED` fixé dans la tâche et la construction ; un test qui joue deux fois une partie générée courte sous deux valeurs de `PYTHONHASHSEED` ; ligne de risque.

**M3. La fourchette de M1 de la masse monétaire porte sur sa croissance, pas sur sa valeur.** [conception-M3] Correction : l'écrire, et afficher la croissance ; ou définir une fourchette du niveau.

**M4. Un jeton expiré masque un rouge sous un orange.** [conception-M4] Asymétrie non justifiée avec « invariant non vérifiable = rouge » ; l'expiration du jeton n'est pas traitée. Correction : « contrôles après fusion non lisibles » au rouge, ou justification écrite ; date d'expiration notée, « jeton expiré » affiché, alerte avant l'échéance ; ligne de risque.

**M5. Les invariants de la partie générée de la branche sont calculés en CI mais ignorés.** [conception-M5] Correction : la tâche `panneau` échoue si `invariants.jsonl` de la branche n'est pas vide ou manque.

**M6. La partie générée n'a pas de section du Technical Plan ; l'ADR 0008 renvoie à des points qui ne la décrivent pas.** [structure-M1]

**M7. Le tableau des identifiants est incomplet.** [structure-M2] Deux identifiants nécessaires n'ont pas de nom (la fonction de `schema` qui donne les colonnes ; le fichier des données GitHub) : à nommer par le propriétaire (CLAUDE.md, « Code »). Manquent aussi les canaris, les unités, les cibles `make`, les dossiers, les notebooks.

**M8. Des décisions n'apparaissent ni au tableau du point 1 ni dans les alternatives.** [structure-M3] Verrou de partie, « non vérifiable = rouge », réussite de la tâche `panneau` quand la comparaison est impossible, budget « mesure + 50 % », lecture du statut par exécution.

**M9. Le budget de stockage ne porte pas sur l'objet que demande le niveau 1.** [structure-M4, conception-N8] Le niveau 1 demande un budget de volume d'événements par jour ; le point 11 budgète le dossier entier, journal compris, sans les parties jouées.

**M10 à M14. Style.** [style-M1 à M5] `mise` à présenter comme outil ; « unité » à définir (service et minuteur) ; « toujours signalée » trop absolu ; « exécutions sans résultat net » à définir à la première mention ; raison de la décision H (« pas constant ») à reformuler (non mesurable).

## 🟢 Nit

- **Conception :** forme par tick de l'invariant 3 à définir à partir d'une source indépendante de la soute ; code qui peut survivre dans `.git/` et `.venv` du clone dédié (`core.hooksPath=/dev/null`, `.venv` recréé) ; écrivain de secours si `uv sync` échoue ; course entre la création du dossier et le verrou (nom temporaire `.init`) ; « fin de partie » et nombre de fenêtres ; rôle de DuckDB (« pour les métriques ») ; notebooks hors des contrats d'imports ; retour arrière v0 sans outil ; régénération des segments illisibles ; décalage des unités installées ; `ranges.py` qui n'importe que les réglages ; lien symbolique `events` dans l'alternative B. [conception-N1 à N13]
- **Structure :** indentation de la vérification de l'objectif 10 ; quatre renvois hors convention ; introduction des alternatives (« conditions où elles échouent », étiquette de O) ; titre de l'alternative G ; diagramme des parties jouées ; section 10 du compte rendu de M1 ; heure de 06 h 00 au point 9 ; date de l'ADR 0008 ; forme des options de l'ADR. [structure-N1 à N9]
- **Style :** « et le prouve » ; un seul nom pour l'authentification de `gh` ; « dernier commit de `main` » ; « lancée automatiquement » ; « à la fin de M1 » au lieu d'« aujourd'hui » ; notation de la formule de l'indice ; maximum du Gini égal à 1 000 × (n − 1) ÷ n (800 ‰ pour 5 portefeuilles) ; ordre du raisonnement de l'indice ; phrase de la vitesse en quatre ; « push » ; « ordre de soumission des ordres » ; condition du vert complète ; « sautées par GitHub » ; commandes git et « monter » à gloser, hooks git ; « palier », « tests de propriétés ». [style-N1 à N15]
