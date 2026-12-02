# language: fr
# M2 (docs/designs/niveau-2-m2-observabilite.md, plan détaillé, point 4 ; Technical Plan, points 3,
# 4, 5, 6, 8, 8 bis et 13 ; CUJ 5 du niveau 1). Les étapes n'appellent que les interfaces du Technical
# Plan, point 13. Les scénarios marqués @lent construisent la page d'accueil (notebooks exportés
# compris) : ils tournent avec les tests longs, dans la tâche rejeu, et hors de la mutation.

Fonctionnalité: Les segments d'événements, les métriques et la page d'accueil

  Scénario: Une partie fermée laisse un segment par type d'événement, et aucun fichier temporaire
    Étant donné une partie du serveur en mémoire sur les réglages de tunables.toml, graine 1, sans horloge
    Et un PNJ joué par l'hôte des PNJ avec la politique scripted_miner
    Quand le serveur joue 500 ticks
    Alors la partie du serveur est en cours, et son dossier ne contient aucun segment
    Quand on ferme la partie du serveur
    Alors le dossier events de la partie du serveur contient exactement un segment par type d'événement, pour les neuf types
    Et le dossier de la partie du serveur ne contient aucun fichier temporaire
    Et la partie du serveur est complète, et n'est plus verrouillée
    Et read_events rend, sur le dossier de la partie du serveur, les événements de Game.events, dans le même ordre

  Scénario: Une partie plantée ne laisse aucun segment visible, et ses segments se régénèrent depuis son journal
    Étant donné une partie plantée : 500 ticks sur les réglages de tunables.toml, graine 1, avec un PNJ, dans un processus arrêté sans fermer la partie
    Alors la partie plantée n'est pas verrouillée, son état est NO_SEGMENTS, et son dossier ne contient aucun segment
    Quand on lance la régénération des segments sur la partie plantée
    Alors la régénération finit avec le code 0
    Et la partie plantée est complète, et son dossier ne contient aucun fichier temporaire
    Et read_events rend, sur le dossier de la partie plantée, les événements du rejeu de son journal des ordres par replay_orders, dans le même ordre

  Scénario: La régénération refuse un journal d'une autre rules_version, et une partie verrouillée
    Étant donné une partie plantée : 200 ticks sur les réglages de test, graine 1, avec un PNJ, dans un processus arrêté sans fermer la partie
    Et une partie du serveur en mémoire sur les réglages de tunables.toml, graine 1, sans horloge
    Et un PNJ joué par l'hôte des PNJ avec la politique scripted_miner
    Quand le serveur joue 100 ticks
    Et on lance la régénération des segments sur la partie plantée
    Alors la régénération finit avec un code différent de 0
    Et l'état de la partie plantée est OTHER_RULES, et son dossier ne contient aucun segment
    Quand on lance la régénération des segments sur la partie du serveur, toujours en cours
    Alors la régénération finit avec un code différent de 0
    Et la partie du serveur est en cours, et son dossier ne contient aucun segment

  @lent
  Scénario: Chaque métrique de jeu ou d'économie de la page se recalcule à partir des seuls segments de la partie générée
    Étant donné une partie générée de 10000 ticks, jouée par play
    Et une copie de la partie générée de 10000 ticks parmi les parties jouées
    Et des données GitHub de test où tous les contrôles après fusion ont réussi
    Et un état de construction de test où toutes les étapes ont réussi
    Quand on construit la page avec la partie générée de 10000 ticks
    Et on construit une seconde page avec des copies des mêmes dossiers, qui ne contiennent que leur dossier events
    Alors page_values rend les mêmes métriques pour les deux pages, dans les sections économie et jeu et parties jouées, dont au moins une mesurable dans chacune
    Et l'index.html de chaque page affiche chacune de ces métriques dans l'attribut data-valeur d'un élément data-cle

  @lent
  Scénario: Le domaine économie et jeu passe au rouge quand la partie générée viole un invariant, quand elle est incomplète, ou quand la construction a échoué en la jouant
    Étant donné une partie générée de 10 ticks, jouée par play
    Et des données GitHub de test où tous les contrôles après fusion ont réussi
    Et un état de construction de test où toutes les étapes ont réussi
    Quand on construit la page avec une copie de la partie générée de 10 ticks dont invariants.jsonl contient une violation de l'invariant 2 au tick 7
    Alors le domaine économie et jeu est rouge, avec une cause qui contient « invariant » et « 7 »
    Quand on construit la page avec une copie de la partie générée de 10 ticks sans son segment sale
    Alors le domaine économie et jeu est rouge, avec une cause qui contient « partie générée incomplète »
    Quand l'état de construction de test indique que l'étape partie_generee a échoué
    Et on construit la page avec la partie générée de 10 ticks
    Alors le domaine économie et jeu est rouge, avec une cause qui contient « construction en échec »

  @lent
  Scénario: Le domaine économie et jeu passe à l'orange quand une métrique sort de sa fourchette
    Étant donné une partie générée de 10000 ticks, jouée par play
    Et une partie générée de 10 ticks, jouée par play
    Et des données GitHub de test où tous les contrôles après fusion ont réussi
    Et un état de construction de test où toutes les étapes ont réussi
    Quand on construit la page avec la partie générée de 10000 ticks
    Alors le domaine économie et jeu est vert
    Quand on construit la page avec la partie générée de 10 ticks
    Alors la partie générée de 10 ticks ne contient aucune vente : l'émission de vente de sa fenêtre est nulle, sous sa fourchette
    Et le domaine économie et jeu est orange, avec une cause

  Scénario: L'indice de prix est non mesurable tant qu'au moins un minerai n'a jamais été vendu
    Étant donné les réglages de tunables.toml
    Et une vente de 3 ore_b à 15 au tick 5, en événement construit à la main
    Quand on calcule les métriques des événements avec compute
    Alors l'indice de prix est non mesurable sur chaque fenêtre et sur la partie entière
    Quand on ajoute une vente de 2 ore_a à 10 au tick 10005, en événement construit à la main
    Et on ajoute une vente de 1 ore_b à 12 au tick 10006, en événement construit à la main
    Et on calcule les métriques des événements avec compute
    Alors l'indice de prix est non mesurable sur la fenêtre qui commence au tick 1
    Et l'indice de prix vaut 1000 sur la fenêtre qui commence au tick 10001 et sur la partie entière

  @lent
  Scénario: Le domaine avancement du projet passe au rouge quand un résultat net est un échec ou que l'état des contrôles après fusion est illisible, et à l'orange quand la fraîcheur des contrôles de nuit dépasse 48 h
    Étant donné une partie générée de 10 ticks, jouée par play
    Et des données GitHub de test où tous les contrôles après fusion ont réussi
    Et un état de construction de test où toutes les étapes ont réussi
    Quand on construit la page avec la partie générée de 10 ticks
    Alors le domaine avancement du projet est vert
    Quand les données GitHub de test deviennent : le résultat net de ci.yml est failure
    Et on construit la page avec la partie générée de 10 ticks
    Alors le domaine avancement du projet est rouge
    Quand les données GitHub de test deviennent : illisibles, de cause « réseau injoignable »
    Et on construit la page avec la partie générée de 10 ticks
    Alors le domaine avancement du projet est rouge, avec une cause qui contient « réseau injoignable »
    Quand les données GitHub de test deviennent : la dernière exécution de nuit, réussie, date de 49 h
    Et on construit la page avec la partie générée de 10 ticks
    Alors le domaine avancement du projet est orange
