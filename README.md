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
- Options : `GRAINE=42` (graine du monde), `DEV=1` (mode développement : pause, accélération).
- `make` seul affiche l'aide.

### Les touches

| Touche | Action |
| :-- | :-- |
| `d` | déplacer le vaisseau (liste des destinations ; Entrée envoie, Échap annule). Un clic sur la carte marche aussi |
| `m` | miner le gisement du système |
| `1`, `2` | afficher la carte, ou le marché. `v` ouvre aussi le marché |
| `z` / `x` | zoomer, dézoomer la carte |
| `c` | recentrer la carte sur son vaisseau |
| flèches | déplacer la carte |
| Entrée | confirmer, ou acquitter une alerte |
| Échap | annuler |
| `h` | ouvrir ou fermer l'aide |
| `q` | quitter |

Au marché :

| Touche | Action |
| :-- | :-- |
| `/` | chercher un objet ; Entrée ou Échap ferme la recherche |
| `↑` `↓` | choisir l'objet |
| `←` `→` | changer la quantité de 100 |
| Début, Fin | quantité nulle, quantité la plus grande possible |
| Tab | passer de « vendre » à « acheter » |
| Entrée | envoyer les ordres |
| `g` | voir l'évolution des prix : `↑` `↓` station, `←` `→` période, `o` outils, Échap fermer |

Sur un clavier AZERTY, `&`, `é` et `:` remplacent `1`, `2` et `/`, sans Majuscule.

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
