# language: fr
# J1 : le marché des stations (docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 3).
# Le prix d'un objet dépend du stock de la station : 150 % du prix de base quand elle n'en a pas,
# 50 % quand son stock est plein. La taxe de vente est de 10 %.
# Dans S1 à S4, un stock est plein à 500 unités ; dans la station 1, le prix de base de ore_a est
# 10 et celui de ore_b est 15.
# Une vente est payée unité par unité, et le prix baisse à chaque unité : vendre 100 ore_a à une
# station vide, au prix affiché de 15,00, rapporte 1400, moins 140 de taxe.

Fonctionnalité: Le marché des stations

  # S1
  Scénario: Une vente fait baisser le prix, puis la station consomme et le prix remonte
    Étant donné un marché de test, avec une station dans system_1
    Et la station consomme 20 % de ses stocks tous les 20 ticks
    Et actor_1 et son vaisseau ship_1 dans system_1, avec 100 unités de ore_a en cargaison
    Alors le prix affiché de ore_a dans la station 1 est 15,00
    Quand actor_1 ordonne à ship_1 de vendre 100 unités de ore_a
    Et 1 tick passe
    Alors la station 1 a 100 unités de ore_a en stock
    Et le prix affiché de ore_a dans la station 1 est 13,00
    Quand 19 ticks passent
    Alors la station 1 a 80 unités de ore_a en stock
    Et le prix affiché de ore_a dans la station 1 est 13,40

  # S2
  Scénario: Acheter puis revendre sur place fait perdre la taxe
    Étant donné un marché de test, avec une station dans system_1
    Et actor_1 et son vaisseau ship_1 dans system_1, avec 100 unités de ore_a en cargaison
    Quand actor_1 ordonne à ship_1 de vendre 100 unités de ore_a
    Et 1 tick passe
    Alors le portefeuille de actor_1 vaut 1260
    Quand actor_1 ordonne à ship_1 d'acheter 50 unités de ore_a
    Et 1 tick passe
    Alors le registre contient une écriture d'achat de 675 depuis le portefeuille de actor_1
    Et le portefeuille de actor_1 vaut 585
    Et la cargaison de ship_1 contient 50 unités de ore_a
    Quand actor_1 ordonne à ship_1 de vendre 50 unités de ore_a
    Et 1 tick passe
    Alors le registre contient une écriture de taxe de 68 depuis le portefeuille de actor_1
    Et le portefeuille de actor_1 vaut 1192

  # S3
  Scénario: Un achat plus grand que le stock de la station est refusé, et rien ne change
    Étant donné un marché de test, avec une station dans system_1
    Et la station 1 a au départ 60 unités de ore_a en stock
    Et actor_1 et son vaisseau ship_1 dans system_1, avec 100 unités de ore_b en cargaison
    Quand actor_1 ordonne à ship_1 de vendre 100 unités de ore_b
    Et 1 tick passe
    Alors le portefeuille de actor_1 vaut 1890
    Quand actor_1 ordonne à ship_1 d'acheter 61 unités de ore_a, avec le numéro 2
    Et 1 tick passe
    Alors l'ordre numéro 2 de actor_1 est refusé avec le code STOCK_TOO_LOW
    Et la station 1 a 60 unités de ore_a en stock
    Et le portefeuille de actor_1 vaut 1890
    Et la cargaison de ship_1 contient 0 unités de ore_a

  # S4 : la soute a 100 de volume ; 34 unités de volume 3 en demandent 102, 30 en demandent 90.
  Scénario: Un objet ajouté aux seuls réglages s'achète, se transporte et se revend
    Étant donné un marché de test, avec une station dans system_1
    Et une seconde station dans system_3
    Et un objet de plus dans les réglages : item_c, de volume 3, au prix de base 20 dans la station 1 et 30 dans la station 2
    Et la station 1 a au départ 40 unités de item_c en stock
    Et actor_1 et son vaisseau ship_1 dans system_1, avec 100 unités de ore_b en cargaison
    Quand actor_1 ordonne à ship_1 de vendre 100 unités de ore_b
    Et 1 tick passe
    Et actor_1 ordonne à ship_1 d'acheter 34 unités de item_c, avec le numéro 2
    Et 1 tick passe
    Alors l'ordre numéro 2 de actor_1 est refusé avec le code CARGO_FULL
    Quand actor_1 ordonne à ship_1 d'acheter 30 unités de item_c
    Et 1 tick passe
    Alors le portefeuille de actor_1 vaut 1020
    Et la station 1 a 10 unités de item_c en stock
    Quand actor_1 ordonne à ship_1 d'aller dans system_3
    Et 10 ticks passent
    Et actor_1 ordonne à ship_1 de vendre 30 unités de item_c
    Et 1 tick passe
    Alors la station 2 a 30 unités de item_c en stock
    Et le portefeuille de actor_1 vaut 2210

  # S5 : pour ce scénario, chaque station a un stock différent, et item_c est ajouté aux objets.
  Scénario: Le joueur cherche un objet et voit les stations de la plus proche à la plus lointaine
    Étant donné une partie du serveur en mémoire sur les réglages de tunables.toml, graine 1, sans horloge
    Et le propriétaire joué par le modèle client
    Quand le serveur joue 1 tick
    Alors la recherche « ORE_B » trouve ore_b
    Et la recherche « ore » trouve ore_a, ore_b
    Et la recherche « item » trouve item_c
    Et la recherche « » trouve ore_a, ore_b, item_c
    Et la recherche « zzz » ne trouve rien
    Et le marché de ore_b montre chaque station une fois, de la plus proche à la plus lointaine, avec son prix, son stock et la durée du trajet
    Quand le propriétaire envoie son vaisseau vers la station 2
    Et le serveur joue jusqu'à l'arrivée du vaisseau du propriétaire
    Alors le marché de ore_b montre chaque station une fois, de la plus proche à la plus lointaine, avec son prix, son stock et la durée du trajet

  # S6
  Scénario: Le joueur vend un minerai et garde l'autre
    Étant donné une partie du serveur en mémoire sur les réglages de test, graine 1, sans horloge
    Et le propriétaire joué par le modèle client
    Quand le serveur joue 1 tick
    Et le propriétaire envoie son vaisseau vers le gisement de ore_a le plus proche
    Et le serveur joue jusqu'à l'arrivée du vaisseau du propriétaire
    Et le propriétaire ordonne à son vaisseau de miner ore_a
    Et le serveur joue 2 ticks
    Et le propriétaire envoie son vaisseau vers le gisement de ore_b le plus proche
    Et le serveur joue jusqu'à l'arrivée du vaisseau du propriétaire
    Et le propriétaire ordonne à son vaisseau de miner ore_b
    Et le serveur joue jusqu'à ce que la cargaison du propriétaire soit pleine
    Et le propriétaire envoie son vaisseau vers la station qui paie le mieux ore_b
    Et le serveur joue jusqu'à l'arrivée du vaisseau du propriétaire
    Et le propriétaire vend tout son ore_b depuis le marché, et garde le reste
    Et le serveur joue 2 ticks
    Alors la soute du propriétaire ne contient plus de ore_b, et contient autant de ore_a qu'avant la vente

  # S7 : un jour fait 288 tranches de 5 minutes, soit 28800 ticks.
  Scénario: L'historique des prix garde un jour de prix et de livraisons
    Étant donné une partie du serveur en mémoire sur les réglages de tunables.toml, graine 1, sans horloge
    Et le propriétaire joué par le modèle client
    Quand le serveur joue 1 tick
    Et l'historique des prix reçoit 30000 ticks d'observations, où la station 1 reçoit 500 unités de ore_a au tick 1500
    Alors l'historique d'un jour de ore_a dans la station 1 a 288 tranches
    Et il commence au prix d'avant la livraison, finit au prix d'après, et ne sort pas de ces deux prix
    Et il compte 500 unités livrées
