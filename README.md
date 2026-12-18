# 4X

Jeu de gestion spatiale multijoueur, joué dans le terminal au style rétro 8 bits. Humains, joueurs IA et personnages scriptés y partagent le même monde et les mêmes règles.

> **État :** en développement. Une première version jouable existe, hors ligne et en solo : miner, transporter, vendre.

## Le jeu

### L'idée

On dirige des vaisseaux miniers dans un univers fait de systèmes reliés entre eux. On extrait du minerai, on le transporte et on le vend, puis, à terme, on s'organise en corporations qui se disputent les ressources, le marché et les routes.

- **Un rythme lent et stratégique.** Le temps est une ressource : un saut entre deux systèmes ou une cargaison à miner prend du temps réel, et le monde avance même quand on ne fait rien. On grandit avec plus de vaisseaux, pas avec des actions plus rapides.
- **Des joueurs IA à égalité.** Des réseaux de neurones, entraînés hors ligne sur une carte graphique, joueront à terme comme les humains. Ils reçoivent la même observation, envoient les mêmes ordres et subissent les mêmes refus. Dans le jeu, ils seront toujours signalés comme IA.
- **Une économie tenue en comptabilité.** Tout l'argent passe par un registre en partie double, en nombres entiers. Aujourd'hui, il est créé quand une station rachète du minerai, et détruit par la taxe sur la vente. La conservation de l'argent est vérifiée à chaque tick.
- **Un monde rejouable.** Toute la simulation tient dans une seule fonction déterministe, `step`. Une partie rejouée depuis son journal d'ordres redonne exactement le même état, tick après tick.
- **À terme, un monde persistant.** Un serveur qui tourne en continu, où les joueurs IA peuvent continuer de faire vivre une corporation pendant que les humains sont absents.

### Ce qui est jouable aujourd'hui (tranche 0)

Un petit monde hors ligne, généré à partir d'une graine :
- 8 à 12 systèmes reliés en graphe, et 4 à 6 gisements ;
- deux minerais ;
- 2 à 3 stations, dont les prix baissent quand on leur livre beaucoup et remontent à mesure qu'elles consomment ;
- d'autres mineurs, pilotés par des scripts.

On choisit un minerai, on envoie son vaisseau le miner, on le ramène à une station et on vend la cargaison. La vente est taxée. Le cadre « En cours » dit où en est le vaisseau.

Un vaisseau voit la carte entière, les gisements et les prix. En revanche, il ne voit les autres vaisseaux et le stock des gisements que dans son système et les systèmes voisins.

## Installation

### Prérequis

- Linux. C'est la seule plateforme essayée à ce jour.
- `git`, `make` et [uv](https://docs.astral.sh/uv/). uv télécharge Python 3.15 s'il manque.
- Un terminal :
  - en couleurs 24 bits (truecolor) ;
  - d'au moins 120 colonnes × 36 lignes ;
  - avec une police Nerd Font, pour les icônes (argent, distance, durée, volume, poids) et les liens de la carte. Par exemple : JetBrainsMono Nerd Font. Sans police Nerd Font, lancer le jeu avec `uv run python -m fourx --symboles-simples`.

### Jouer

```sh
git clone https://github.com/EZPK/4X.git
cd 4X
uv sync --locked
make jouer
```

- `make jouer` lance la dernière version stable : l'état de la branche `main` sur GitHub. Le jeu tourne depuis un dossier de travail à part (`.worktrees/stable`), remis à jour à chaque lancement ; la branche sur laquelle on travaille n'est jamais touchée.
- `make jouer-ici` lance la version du dossier courant.
- `make essai NOM=<situation>` lance le vrai jeu du dossier courant dans une situation préparée : par exemple soute pleine, ou à quai avec de l'argent. Un pilote joue d'abord le personnage jusqu'à la situation, sans horloge ; puis la partie continue au clavier, en mode développement, et un bandeau rappelle ce qu'il faut essayer. `make essai` seul liste les situations. Chaque fonctionnalité qui change ce que voit ou fait le joueur ajoute sa situation (`src/fourx/tools/essai.py`). Les parties d'essai vont dans `runs-essais/`. `SIMPLES=1` remplace les icônes par des symboles ordinaires.
- Options : `GRAINE=42` (graine du monde), `DEV=1` (mode développement : pause, accélération).
- `make` seul affiche l'aide.

### Les touches

La barre du bas montre toujours les touches utiles à l'écran courant ; une action qui vient de devenir possible y porte la puce « NOUVEAU ».

| Touche | Action |
| :-- | :-- |
| `1`, `2`, `3` | la carte, le marché vu de loin, la station où le vaisseau est à quai (à quai seulement) |
| `h` | ouvrir l'aide ; à quai, `?` |
| `q` | quitter le jeu (avec confirmation) ; à quai, quitter le quai et revenir à la carte |
| Échap | annuler |

Sur la carte :

| Touche | Action |
| :-- | :-- |
| Entrée | entrer à quai dans la station du système ; sinon, acquitter une alerte. Entrer à quai ouvre l'onglet 3 |
| `d` | déplacer le vaisseau (liste des destinations ; Entrée envoie, Échap annule). Un clic sur la carte marche aussi |
| `m` | miner le gisement du système |
| Tab | choisir la station suivante ; `d` ouvre alors la liste sur son système |
| `z` / `x`, `c`, flèches | zoomer et dézoomer, recentrer sur son vaisseau, déplacer la carte |

Au marché vu de loin (onglet 2), on consulte sans pouvoir passer d'ordre :

| Touche | Action |
| :-- | :-- |
| `↑` `↓` | choisir la station |
| `/` | chercher un objet ; `↑` `↓` choisissent l'objet ; Entrée ou Échap ferme la recherche |
| `d` | aller à la station choisie |
| `g` | voir l'évolution des prix : `↑` `↓` station, `←` `→` période, `o` outils, Échap fermer |

À quai (onglet 3), `m` et `h` ouvrent les services Marché, et Hangar et soute. Au service Marché :

| Touche | Action |
| :-- | :-- |
| `↑` `↓` | choisir l'objet, ou l'ordre quand « Tes ordres ici » est choisi |
| Tab | acheter, vendre, puis « Tes ordres ici » |
| `←` `→` | changer la quantité de 1 ; de 100 avec Majuscule |
| Page préc., Page suiv. | changer le prix limite de 0,10 |
| `o` | changer la durée de l'ordre |
| Entrée | placer l'ordre ; « Ce qui va se passer » dit avant ce qui s'exécutera tout de suite et ce qui ira en file |
| Échap | effacer l'ordre en préparation |
| `x` | annuler l'ordre choisi dans « Tes ordres ici » (les frais sont perdus) |
| `c` | charger dans la soute ce qu'un achat vient de livrer au hangar |
| `g` | voir l'évolution des prix |

Au service Hangar et soute :

| Touche | Action |
| :-- | :-- |
| `↑` `↓` | choisir l'objet |
| Tab | charger (du hangar vers la soute) ou décharger |
| `←` `→`, Fin | changer la quantité (de 100 avec Majuscule), tout |
| Entrée | transférer |

Sur un clavier AZERTY, `&`, `é`, `"` et `:` remplacent `1`, `2`, `3` et `/`, sans Majuscule.

En mode développement (`DEV=1`) :
- `p` met en pause ;
- `a` et `r` accélèrent ou ralentissent ;
- Espace avance jusqu'à la prochaine alerte.

## Développer

```sh
uv sync --locked
uv run pre-commit install
make tests
```

`gitleaks` 8.30.1 doit être dans le `PATH`, car le hook pre-commit refuse tout commit qui contient un secret. Voir `docs/designs/niveau-2-m0-garde-fous.md`, plan détaillé, point 4.

`make tests` lance les tests rapides. Trois groupes de tests plus longs se lancent à part :
- `uv run pytest -m rejeu` : le rejeu de la partie de référence sur 100 000 ticks ;
- `uv run pytest -m lent` : les fourchettes économiques et la disposition de la carte ;
- `uv run pytest -m proprietes` : les tests de propriétés.

### La page d'accueil de l'observabilité

Une page statique montre, chaque jour, la santé de l'économie, les parties jouées et l'avancement du projet (`docs/designs/niveau-2-m2-observabilite.md`, Technical Plan, points 8 et 9). Elle est construite chaque nuit à 03 h 00 par un service systemd de l'utilisateur, dans le dossier `observabilite/` du dépôt, exclu du dépôt par `.gitignore`. Le service tient son propre clone de `main`, récupéré anonymement, et ne peut écrire que dans ce dossier et dans le cache d'uv.

Installation, depuis la version stable :

```sh
make stable
cd .worktrees/stable
make installer-accueil
systemctl --user enable --now fourx-accueil.timer
```

- `make installer-accueil` copie les deux unités (`outils/systemd/`) dans `~/.config/systemd/user/`, avec les chemins de la machine, les vérifie, puis vérifie que le service ne peut écrire ni dans le dossier personnel ni à la racine du dépôt. **Relancer cette commande quand une pull request change les unités** : la pull request le dit dans son résumé.
- Premier lancement, sans attendre la nuit : `systemctl --user start fourx-accueil.service` (quelques minutes : la partie générée fait 100 000 ticks). Suivre son déroulement : `journalctl --user -u fourx-accueil.service -f`.
- Vérification : dans `observabilite/construction.json`, chaque étape (`partie_generee`, `conservation`, `github`, `page`) doit porter `"ok": true`.
- Ouvrir la page : `xdg-open observabilite/accueil/index.html`.
- Une partie jouée marquée « à régénérer » se régénère à la main, avec la commande affichée à côté d'elle sur la page : `uv run python -m fourx.tools.segments regenerer <dossier de la partie>`.

### Organisation du code

Le code vit dans le paquet `fourx`, découpé en paquets aux imports contrôlés en CI :

| Paquet | Rôle |
| :-- | :-- |
| `schema` | Types des ordres, des observations et des événements ; validation et encodage |
| `core` | État du monde, `step`, `observe`, registre comptable. Strictement déterministe : ni nombre flottant, ni hasard non contrôlé, ni horloge |
| `policies` | Tout ce qui décide des ordres à partir d'une observation : scripts, puis réseaux entraînés |
| `server` | Boucle des ticks, transport, persistance |
| `clients` | Client Textual, hôte des personnages scriptés |
| `training` | Environnement d'entraînement des joueurs IA |
| `tools` | Serveur de rejeu, outil de divergence, statistiques économiques |

### Documents et règles du dépôt

Le code est écrit par un agent de code (Claude Code), selon des documents de conception validés par le propriétaire, qui est le seul à fusionner.

- `CLAUDE.md` : les règles de travail et le circuit des pull requests.
- `docs/designs/architecture-niveau-1.md` : l'architecture commune et le découpage en jalons.
- `docs/designs/niveau-2-*.md` : le plan détaillé de chaque jalon.
- `docs/adr/` : les décisions d'architecture.
- `docs/glossaire.md` : le vocabulaire, en français et dans le code.
- `docs/feuille-de-route.md` : l'état officiel des jalons.

La CI bloque la fusion de toute pull request dont un contrôle est rouge, y compris pour l'administrateur. Elle vérifie notamment :
- le lint, le typage, les secrets et les termes interdits ;
- les contrats d'imports ;
- les invariants de déterminisme et de conservation de l'argent ;
- le rejeu de référence, et un score de mutation sur le noyau.

Chaque nuit, une suite de bugs volontaires (les « canaris ») vérifie que chacun de ces contrôles attrape bien ce qu'il doit attraper.

## Licence

Tous droits réservés. Aucune licence n'accorde de droit de réutilisation de ce code.
