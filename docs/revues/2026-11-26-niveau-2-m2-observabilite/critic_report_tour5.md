# Étape 7 : revue critique, tour 5 (dernier tour permis)

**Cible :** `docs/designs/niveau-2-m2-observabilite.md`, lignes 1 à 637 (FeatureRange, version du commit `acb9856`), et `docs/adr/0008-tools-importe-clients-et-policies.md`.
**Relecteurs, sans contexte, en parallèle (nouveaux agents) :**
- conception (`agents/design_critic.md`, standard `feature-spec-standard.md`) : 1 Blocker, 3 Major, 12 Nit ;
- structure (`agents/structural.md`, standard `feature-spec-standard.md`) : 0 Blocker, 3 Major, 5 Nit ; le document est jugé conforme au gabarit et au standard ;
- style (`agents/style.md`) : 0 Blocker, 7 Major, 20 Nit.

Les trois relecteurs ont rendu leur rapport. **Le tour n'est pas propre.** Le plafond de cinq tours est atteint : l'étape 7 se termine sans convergence. Le Blocker de ce tour n'est **pas** une instabilité : il porte sur la règle de dépliage des colonnes, écrite au tour 2, et non sur une correction du tour 4. Le relecteur de conception juge le modèle de menace « erreurs » appliqué de façon cohérente et ne retient aucun constat qui suppose un code malveillant.

**Vérification de l'agent de code :** `CharacterCreated` (`src/fourx/schema/events.py`, lignes 21 à 24) a bien des champs `actor_id` et `actor_kind`, homonymes de ceux de l'enveloppe (lignes 102 et 103).

---

## 🔴 Blocker

**B1. Deux noms de colonnes en double dans la table `character_created`.** [conception-B1]
- La table d'un type aligne l'enveloppe puis la charge utile à plat ; `CharacterCreated` a ses propres `actor_id` et `actor_kind`. DuckDB refuse deux colonnes du même nom, ou en renomme une ; aucune règle ne fixe ces noms, et `CLAUDE.md` demande de s'arrêter quand un identifiant manque.
- Correction : une règle sans collision (préfixer tous les champs de la charge utile, par exemple `payload_`, ou seulement ceux qui portent le nom d'un champ de l'enveloppe), écrite au point 2 ; un test d'unicité des noms de colonnes de chaque table.

## 🟡 Major

**M1. Le rattrapage au démarrage produit souvent un faux rouge pour la journée.** [conception-M2] Au démarrage, le réseau n'est souvent pas encore là : état GitHub illisible (rouge), mise à jour du clone en échec (orange), sans nouvel essai avant le lendemain. Correction : nouvels essais avec délai croissant, ou rattrapage retardé, ou relance du service après un échec ; causes distinctes (« réseau injoignable », « jeton expiré ») ; commande de relance affichée ; ligne de risque.

**M2. La vérification de l'objectif 10 ne prouve pas que l'écriture est limitée.** [conception-M3] Un lancement vert ne prouve pas le refus ; systemd ignore une directive inconnue ; `ProtectHome=` dépend du noyau dans une unité utilisateur. Correction : une étape qui tente d'écrire un fichier témoin hors des dossiers permis et exige un refus, inscrite dans `construction.json` ; `systemd-analyze --user verify` sur les unités installées.

**M3. Deux causes de statut s'écartent de la règle fermée du niveau 1, §9.** [conception-M4, structure-M2 en partie] « Mise à jour du clone en échec » (orange) et « contrôle de la destruction en échec » (orange) ne sont pas des métriques hors fourchette. Correction : les exprimer comme métriques avec fourchette (« écart entre la destruction et les taxes », de 0 à 0 ; « âge du code de la construction », de 0 à 48 h), ou les afficher sans statut, ou passer par une ADR.

**M4. L'objectif 4 résume mal la règle des statuts.** [structure-M2, style-M1] Il finit par « vert sinon » sans les cas ajoutés au point 8 (construction en échec, clone, destruction). Correction : compléter, ou renvoyer explicitement au point 8.

**M5. Un renvoi enfreint la convention du document.** [structure-M1] Ligne 355 : « mesurée au point 7 » désigne le Technical Plan, point 7, alors qu'il s'agit du plan détaillé, point 7. Correction : « plan détaillé, point 7 ».

**M6. L'origine des décisions est incomplète dans l'introduction des alternatives.** [structure-M3, style-M4] Manquent les invariants de G, `PYTHONHASHSEED` de I, la lecture par exécution et l'état illisible au rouge de J ; la raison du rejet de J ne dit pas qu'il s'agit d'une proposition de l'agent de code.

**M7. L'objectif 10 promet plus que le point 9 et oublie des dossiers.** [style-M2] Le cache et les Python d'`uv` sont aussi ouverts en écriture ; la protection ne vaut que pour le dossier personnel.

**M8. L'unité du budget de stockage change d'une ligne à l'autre.** [style-M3, structure-N7] Correction : « 52 Mo par partie générée, soit 52 Mo par jour » partout ; « si la dernière partie générée dépasse 52 Mo ».

**M9. « Relever d'une version » se lit dans deux sens.** [style-M5]

**M10. Du jargon reste sans explication.** [style-M6] `PYTHONHASHSEED`, « échappé », « réponse 401 », « workflow », « sans horloge », « contrat d'imports » (aussi dans l'ADR), « pyarrow », « assistant d'identifiants », « clone propre », « ensemble de chaînes ».

**M11. La fourchette de l'émission peut se lire « par vente ».** [style-M7] Correction : « l'émission d'une fenêtre dont le motif est la vente de minerai (`ORE_SALE`) ».

## 🟢 Nit

- **Conception :** le verrou n'écarte pas les lectures concurrentes (verrou partagé pour `read_events` et `connect`, ou phrase de l'alternative B corrigée) ; ordre des opérations à la création du dossier `.init` et nettoyage des `.init` abandonnés ; même base de comparaison pour la tâche `panneau` et le contrôle de garde (premier parent du commit de fusion) ; une seule fonction de lecture des constantes, partagée avec le contrôle de garde (qui accepte aussi `NOM: int = …`) ; points de systemd et d'installation (préfixe `-` des chemins, chemin du dépôt de travail, comparaison des unités installées avec le modèle complété, copie d'où lancer `make installer-accueil`, limites de l'écrivain de secours) ; échapper toute chaîne non constante, et texte brut dans le notebook ; jeton passé à la seule étape `github_status`, droits 600 ; partie d'une autre `event_schema_version` rangée « à régénérer » ; une fourchette change aussi avec les réglages (par `RULES_REVISION`) ; trois décisions sans alternative pesée ; nouvelle ligne exacte du §1 du niveau 1 dans l'ADR 0008 ; une exécution annulée peut masquer un échec (décider sur la dernière exécution au résultat net). [conception-N5 à N16]
- **Structure :** « §1, à modifier par l'ADR 0008 (proposée) » dans l'en-tête ; ligne du jeton et marques « (proposé) » au tableau des identifiants ; `versions` à présenter au point 7 ; ordre des lettres des alternatives. [structure-N4 à N8]
- **Style :** un seul terme pour le dépôt de travail ; « script de secours » plutôt qu'« écrivain » ; « règle de la destruction » ; « marque » plutôt que « range » ; paragraphe de la régénération en liste, sans tautologie ; invariant 3 et pronom de la ligne 257 ; « prend le verrou » ; « valeurs entières des versions, jamais un texte de la branche » ; « `construction.json` où toutes les étapes ont réussi » ; « possible si l'ADR 0008 est acceptée » ; canari `metrique-sans-version` et commande `versions` présentés au point 7 ; dates de trois décisions ; exemple de l'indice ; concordance des temps de H ; métaphores des alternatives ; règle des valeurs nulles dite une fois ; « ses versions de Python », « a accès en lecture » ; repère du plan ; « une pull request d'essai change le comportement des PNJ » ; « Son statut couvre », « avancement du projet », « paramètre d'analyse » ; paragraphe « Décision » de l'ADR en trois puces. [style-N1 à N20]
