# language: fr
# J1, amendement 1 : un marché à files d'ordres (docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 8 quater).
# Ces scénarios remplacent S1 à S7 de J1.
#
# Le marché à files de test : chaque station présente une échelle de 3 offres de 10 unités de chaque côté, tirée
# de son stock. Le prix d'une unité baisse en ligne droite de 150 % du prix de base (stock nul) à 50 % (stock de 500).
# Un prix s'écrit en unités d'argent, avec deux décimales. La taxe de vente est de 10 %, arrondie vers le haut.
# Les frais de mise en file sont nuls, sauf dans S4. Une durée de 100 ticks est permise.
#
# Dans la station 1, le prix de base de ore_a est 10. Avec 245 ore_a en stock, ses offres d'achat sont à 10,00, 9,80
# et 9,60, et ses offres de vente à 10,20, 10,40 et 10,60. Avec 255 en stock, sa première offre de vente est à 10,00.

Fonctionnalité: Le marché à files d'ordres

  # S1 : actor_3 vend 20 ore_a au prix limite 0,01. Il rencontre d'abord l'ordre à 10,10 de actor_2 (meilleur prix),
  # puis, à 10,00, l'offre de la station, qui passe avant les ordres des acteurs. Chaque exécution se fait au prix
  # de l'offre déjà présente. Au règlement du tick, la station, qui a maintenant 255 ore_a, présente son échelle :
  # sa première offre de vente, à 10,00, rencontre le plus ancien des deux ordres d'achat à ce prix, celui de actor_1.
  # Que ce rapprochement se fasse au prix de l'ordre en file est vérifié par les tests du marché (point 8 sexies).
  Scénario: La file d'achat sert le meilleur prix, puis l'échelle de la station, puis l'ordre le plus ancien
    Étant donné un marché à files de test, avec une station dans system_1
    Et la station 1 a au départ 245 unités de ore_a en stock
    Et actor_1 et son vaisseau ship_1, à quai dans la station de system_1, avec 1000 dans son portefeuille
    Et actor_2 et son vaisseau ship_2, à quai dans la station de system_1, avec 1000 dans son portefeuille
    Et actor_3 et son vaisseau ship_3, à quai dans la station de system_1, avec 20 unités de ore_a en cargaison
    Quand actor_1 place avec ship_1 un ordre d'achat de 10 ore_a à 10,00 pour 100 ticks
    Et 1 tick passe
    Et actor_2 place avec ship_2 un ordre d'achat de 10 ore_a à 10,00 pour 100 ticks
    Et 1 tick passe
    Et actor_2 place avec ship_2 un ordre d'achat de 10 ore_a à 10,10 pour 100 ticks
    Et 1 tick passe
    Alors le portefeuille de actor_2 vaut 799
    Quand actor_3 place avec ship_3 un ordre de vente de 20 ore_a à 0,01 pour 100 ticks
    Et 1 tick passe
    Alors au dernier tick, actor_3 a vendu 10 unités de ore_a auprès d'un acteur pour 101
    Et au dernier tick, actor_3 a vendu 10 unités de ore_a auprès de la station pour 100
    Et le portefeuille de actor_3 vaut 180
    Et au dernier tick, actor_1 a acheté 10 unités de ore_a auprès de la station pour 100
    Et le hangar de actor_1 dans la station 1 contient 10 unités de ore_a
    Et le hangar de actor_2 dans la station 1 contient 10 unités de ore_a
    Et actor_2 a en file un ordre d'achat de 10 ore_a à 10,00
    Et le portefeuille de actor_1 vaut 900
    Et le portefeuille de actor_2 vaut 799

  # S2 : après l'achat, la station a 235 ore_a ; sa première offre d'achat est à 10,20, le prix payé. Seule la
  # taxe est perdue.
  Scénario: Acheter à une station puis lui revendre aussitôt fait perdre de l'argent
    Étant donné un marché à files de test, avec une station dans system_1
    Et la station 1 a au départ 245 unités de ore_a en stock
    Et actor_1 et son vaisseau ship_1, à quai dans la station de system_1, avec 1000 dans son portefeuille
    Quand actor_1 place avec ship_1 un ordre d'achat de 10 ore_a à 10,20 pour 100 ticks
    Et 1 tick passe
    Alors au dernier tick, actor_1 a acheté 10 unités de ore_a auprès de la station pour 102
    Et le hangar de actor_1 dans la station 1 contient 10 unités de ore_a
    Et la station 1 a 235 unités de ore_a en stock
    Et actor_1 n'a aucun ordre en file
    Et le portefeuille de actor_1 vaut 898
    Quand actor_1 place avec ship_1 un ordre de vente de 10 ore_a à 0,01 pour 100 ticks, depuis le hangar
    Et 1 tick passe
    Alors au dernier tick, actor_1 a vendu 10 unités de ore_a auprès de la station pour 102
    Et le registre contient une écriture de taxe de 11 depuis le portefeuille de actor_1
    Et le hangar de actor_1 dans la station 1 contient 0 unités de ore_a
    Et le portefeuille de actor_1 vaut 989

  # S3 : l'ordre d'achat de actor_1, à 10,10, passe devant la première offre d'achat de la station, à 10,00.
  # Un saut dure 5 ticks.
  Scénario: Un achat exécuté arrive au hangar de la station de l'ordre, même si l'acheteur est parti
    Étant donné un marché à files de test, avec une station dans system_1
    Et la station 1 a au départ 245 unités de ore_a en stock
    Et actor_1 et son vaisseau ship_1, à quai dans la station de system_1, avec 1000 dans son portefeuille
    Et actor_2 et son vaisseau ship_2, à quai dans la station de system_1, avec 10 unités de ore_a en cargaison
    Quand actor_1 place avec ship_1 un ordre d'achat de 10 ore_a à 10,10 pour 100 ticks
    Et 1 tick passe
    Alors actor_1 a en file un ordre d'achat de 10 ore_a à 10,10
    Et le portefeuille de actor_1 vaut 899
    Quand actor_1 ordonne à ship_1 de se désamarrer
    Et 1 tick passe
    Et actor_1 ordonne à ship_1 d'aller dans system_2
    Et 5 ticks passent
    Alors ship_1 est dans system_2
    Quand actor_2 place avec ship_2 un ordre de vente de 10 ore_a à 0,01 pour 100 ticks
    Et 1 tick passe
    Alors au dernier tick, actor_1 a acheté 10 unités de ore_a auprès d'un acteur pour 101
    Et le hangar de actor_1 dans la station 1 contient 10 unités de ore_a
    Et la cargaison de ship_1 contient 0 unités de ore_a
    Et le portefeuille de actor_1 vaut 899
    Et le portefeuille de actor_2 vaut 90
    Quand actor_1 ordonne à ship_1 d'aller dans system_1
    Et 5 ticks passent
    Et actor_1 ordonne à ship_1 de s'amarrer à la station 1
    Et 1 tick passe
    Et actor_1 ordonne à ship_1 de charger 10 unités de ore_a
    Et 1 tick passe
    Alors la cargaison de ship_1 contient 10 unités de ore_a
    Et le hangar de actor_1 dans la station 1 contient 0 unités de ore_a

  # S4 : les frais sont de 1 % de la valeur de la part qui entre en file, arrondis vers le haut : 10 ore_a à 10,05 valent
  # 100,50, d'où des frais de 2 et un séquestre de 101. L'ordre de vente à 20,00 entre en file au tick 4 ; il expire au
  # règlement du tick 104.
  Scénario: Annuler rend le séquestre et pas les frais, un ordre exécuté tout de suite n'en paie pas, un ordre de vente expiré rend ses objets au hangar
    Étant donné un marché à files de test, avec une station dans system_1
    Et des frais de mise en file de 1 %
    Et la station 1 a au départ 245 unités de ore_a en stock
    Et actor_1 et son vaisseau ship_1, à quai dans la station de system_1, avec 1000 dans son portefeuille, avec 20 unités de ore_a en cargaison
    Quand actor_1 place avec ship_1 un ordre d'achat de 10 ore_a à 10,05 pour 100 ticks, avec le numéro 1
    Et 1 tick passe
    Alors le registre contient une écriture de frais de 2 depuis le portefeuille de actor_1
    Et le portefeuille de actor_1 vaut 897
    Quand actor_1 annule avec ship_1 son ordre numéro 1
    Et 1 tick passe
    Alors actor_1 n'a aucun ordre en file
    Et le portefeuille de actor_1 vaut 998
    Quand actor_1 place avec ship_1 un ordre de vente de 10 ore_a à 0,01 pour 100 ticks
    Et 1 tick passe
    Alors au dernier tick, actor_1 a vendu 10 unités de ore_a auprès de la station pour 100
    Et aucune écriture de frais n'est passée au dernier tick
    Et le portefeuille de actor_1 vaut 1088
    Quand actor_1 place avec ship_1 un ordre de vente de 10 ore_a à 20,00 pour 100 ticks
    Et 1 tick passe
    Alors le registre contient une écriture de frais de 2 depuis le portefeuille de actor_1
    Et actor_1 a en file un ordre de vente de 10 ore_a à 20,00
    Et la cargaison de ship_1 contient 0 unités de ore_a
    Quand 99 ticks passent
    Alors actor_1 a en file un ordre de vente de 10 ore_a à 20,00
    Quand 1 tick passe
    Alors actor_1 n'a aucun ordre en file
    Et le hangar de actor_1 dans la station 1 contient 10 unités de ore_a
    Et le portefeuille de actor_1 vaut 1086

  # S5
  Scénario: À quai, on ne part ni ne mine ; hors quai, on ne place pas d'ordre et on ne transfère pas
    Étant donné un marché à files de test, avec une station dans system_1
    Et actor_1 et son vaisseau ship_1, à quai dans la station de system_1, avec 10 unités de ore_a en cargaison
    Quand actor_1 ordonne à ship_1 d'aller dans system_2, avec le numéro 1
    Et 1 tick passe
    Et actor_1 ordonne à ship_1 de miner ore_a, avec le numéro 2
    Et 1 tick passe
    Alors l'ordre numéro 1 de actor_1 est refusé avec le code SHIP_DOCKED
    Et l'ordre numéro 2 de actor_1 est refusé avec le code SHIP_DOCKED
    Et ship_1 est dans system_1
    Quand actor_1 ordonne à ship_1 de se désamarrer, avec le numéro 3
    Et 1 tick passe
    Et actor_1 place avec ship_1 un ordre de vente de 10 ore_a à 0,01 pour 100 ticks, avec le numéro 4
    Et 1 tick passe
    Et actor_1 ordonne à ship_1 de charger 10 unités de ore_a, avec le numéro 5
    Et 1 tick passe
    Et actor_1 ordonne à ship_1 d'aller dans system_2, avec le numéro 6
    Et 1 tick passe
    Alors l'ordre numéro 3 de actor_1 est accepté
    Et l'ordre numéro 4 de actor_1 est refusé avec le code NOT_AT_STATION
    Et l'ordre numéro 5 de actor_1 est refusé avec le code NOT_AT_STATION
    Et l'ordre numéro 6 de actor_1 est accepté
    Et ship_1 est en route
    Et la cargaison de ship_1 contient 10 unités de ore_a

  # S6
  Scénario: Consulté de loin, le marché d'un objet montre les stations de la plus proche à la plus lointaine
    Étant donné une partie du serveur en mémoire sur les réglages de tunables.toml, graine 1, sans horloge
    Et le propriétaire joué par le modèle client
    Quand le serveur joue 1 tick
    Alors le marché de loin de ore_b montre chaque station une fois, de la plus proche à la plus lointaine, avec ses meilleures offres et la durée du trajet
    Quand le propriétaire envoie son vaisseau vers la station 2
    Et le serveur joue jusqu'à l'arrivée du vaisseau du propriétaire
    Alors le marché de loin de ore_b montre chaque station une fois, de la plus proche à la plus lointaine, avec ses meilleures offres et la durée du trajet

  # S7 : un jour fait 288 tranches de 5 minutes, soit 28800 ticks. Les observations sont construites à la main.
  Scénario: L'historique d'un objet dans une station se construit à partir des exécutions
    Étant donné une partie du serveur en mémoire sur les réglages de tunables.toml, graine 1, sans horloge
    Et le propriétaire joué par le modèle client
    Quand le serveur joue 1 tick
    Et l'historique des prix reçoit 30000 ticks d'observations, avec, dans la station 1, une exécution de 200 ore_a à 12,00 au tick 5000 et une de 300 ore_a à 10,00 au tick 20000
    Alors l'historique d'un jour de ore_a dans la station 1 a 288 tranches
    Et seules deux tranches comptent des échanges : 200 unités à 12,00, puis 300 unités à 10,00

  # S8 (ADR 0014) : l'expiration n'est pas exigée ; S4 la vérifie.
  @lent
  Scénario: Les PNJ jouent chaque ordre nouveau du marché
    Étant donné une partie générée de 30000 ticks sur les réglages de tunables.toml, graine 1, jouée par play
    Alors les événements des PNJ montrent au moins un amarrage, un désamarrage, un ordre de marché exécuté ou mis en file, une annulation et un transfert

  # S9 : item_c a un stock de départ de 40 dans chaque station. Les offres de vente de la station 1 sont à 28,60,
  # 29,00 et 29,40 ; les offres d'achat de la station 2, à 42,30, 41,70 et 41,10. Les exécutions d'un ordre contre une
  # même station sont réglées ensemble : la taxe porte sur leur total. La soute a 100 de volume.
  Scénario: Un objet ajouté aux seuls réglages a un carnet dans chaque station, s'achète, se charge et se revend ailleurs
    Étant donné un marché à files de test, avec une station dans system_1
    Et une seconde station dans system_3
    Et un objet de plus dans les réglages : item_c, de volume 3, au prix de base 20 dans la station 1 et 30 dans la station 2, avec un stock de départ de 40
    Et actor_1 et son vaisseau ship_1, à quai dans la station de system_1, avec 1000 dans son portefeuille
    Alors l'observation de actor_1 montre un carnet de item_c dans chaque station, avec des offres d'achat et de vente
    Quand actor_1 place avec ship_1 un ordre d'achat de 30 item_c à 29,40 pour 100 ticks
    Et 1 tick passe
    Alors au dernier tick, actor_1 a acheté 30 unités de item_c auprès de la station pour 870
    Et le hangar de actor_1 dans la station 1 contient 30 unités de item_c
    Quand actor_1 ordonne à ship_1 de charger 30 unités de item_c
    Et 1 tick passe
    Et actor_1 ordonne à ship_1 de se désamarrer
    Et 1 tick passe
    Et actor_1 ordonne à ship_1 d'aller dans system_3
    Et 10 ticks passent
    Et actor_1 ordonne à ship_1 de s'amarrer à la station 2
    Et 1 tick passe
    Et actor_1 place avec ship_1 un ordre de vente de 30 item_c à 0,01 pour 100 ticks
    Et 1 tick passe
    Alors au dernier tick, actor_1 a vendu 30 unités de item_c auprès de la station pour 1251
    Et le registre contient une écriture de taxe de 126 depuis le portefeuille de actor_1
    Et le portefeuille de actor_1 vaut 1255
    Et la cargaison de ship_1 contient 0 unités de item_c
