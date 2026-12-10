# Revue structurelle : approbation de l'amendement 1 de J1 (point 8 ter)

Revue EGM sans contexte, ciblée (rôle « structure »), du 2026-12-10. Le relecteur travaillait en lecture seule : l'agent de code a recopié son rapport ici, sans le modifier, puis a ajouté la section « Suite donnée ».

## Constats

### Bloquants

Aucun.

### Majeurs

- **M1 — Les lignes J2 et J3 n'ont pas de critère de sortie** (`architecture-niveau-1.md`, §11 ; ADR 0016, conséquences).
  - Elles disent « Fixé par le propriétaire à l'approbation du document de niveau 2 » : c'est la promesse d'un critère, pas un critère.
  - Elles contredisent :
    - le principe 9 du niveau 1 et sa vérification ;
    - le §11 (« chacun avec son critère de sortie dans ce tableau ») ;
    - l'ADR 0010, points 1 et 6 ;
    - l'ADR 0016, qui dit : « Chaque jalon garde […] son critère de sortie ».
  - Modèles déjà présents dans le niveau 1 :
    - M1 : « fourchettes fixées au niveau 2 » ;
    - J4 : « scénario nommé […] écrit au niveau 2 » ;
    - J1 : la validation explicite du propriétaire.
- **M2 — Du contenu a été ajouté à l'ADR 0016 au moment de son acceptation :** les critères de J2 et de J3 renvoyés à plus tard, et les identifiants de la corporation fixés à J4. Correction proposée : faire dater cette décision du propriétaire, ou retirer le renvoi en appliquant M1.
- **M3 — Le glossaire présente comme encore valables des identifiants que l'amendement supprime :**
  - les entrées concernées sont « vente », « achat » et « onglet Marché » ;
  - les identifiants sont `Sell`, `Sale`, `Buy`, `Purchase`, `Offer`, `market.offers` et `ClientModel.trade` ;
  - correction proposée : ajouter « disparaissent », sur le modèle de `STOCK_TOO_LOW`.

### Mineurs

- **m1 —** Trois corrections du glossaire sont absentes de la liste du point 8 ter : « séquestre », « corporation » et « rang dans une corporation ».
- **m2 —** La ligne « Section du niveau 1 modifiée » de l'ADR 0016 est incomplète : il manque le paragraphe « Les voies » et sa liste de dépendances.
- **m3 —** Deux entrées du glossaire ont un identifiant mal placé :
  - « écran de station » cite `clients/station_view.py`, qui n'est nommé qu'au point 8 septies ;
  - « marché de loin » met « onglet 2 » dans la colonne des identifiants, alors que ce n'en est pas un.
- **m4 —** « file » renvoie à `open_orders`, qui est la table de toutes les files de l'état, et non un côté d'un carnet.
- **m5 —** La destruction a deux libellés différents, dans le niveau 1, §4, et dans le glossaire.
- **m6 —** Le critère de J4 ne couvre pas la bourse.
- **m7 —** Les fichiers non suivis à la racine disent encore « proposée » : ils ne doivent pas entrer dans le commit.
- **m8 —** Les jalons GitHub sont une copie de la feuille de route : il faudra créer J2 à J4 et fermer M6, ce qui est une action du propriétaire.
- **m9 —** Dans le glossaire, la colonne « Lien » de « PNJ » et de « référence scriptée » ne cite pas J1.

**Verdict du relecteur :** la pull request n'est pas prête à fusionner en l'état. Aucun constat n'est bloquant, mais il faut d'abord corriger les trois majeurs.

## Suite donnée (2026-12-10)

- **Appliqués :** M3, m1, m2, m3, m4, m5 et m9.
- **M1 et M2, décidés par le propriétaire le 2026-12-10 :** pour J2 et J3, le scénario de sortie, écrit et nommé au niveau 2, passe, et le propriétaire valide le jalon par une partie. L'ADR 0016 date cette décision.
- **Non appliqué :** m6. J4 garde le critère de M6, comme le dit l'ADR 0016.
- **Hors du commit :**
  - m7 : les fichiers non suivis n'entrent pas dans le commit ;
  - m8 : les jalons GitHub, signalés dans la description de la pull request.
