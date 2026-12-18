# Commandes courantes du projet 4X. `make` seul affiche l'aide.
#
# « Version stable » : le dernier état de la branche main sur GitHub. Rien n'y entre sans
# contrôles CI verts et sans la fusion du propriétaire. Elle est jouée depuis un dossier de
# travail à part (.worktrees/stable, à la racine du dépôt), remis à jour à chaque lancement :
# la branche sur laquelle on travaille n'est jamais touchée.
#
# Options : GRAINE=42 (graine du monde), DEV=1 (mode développement : pause, accélération).
# Exemple : make jouer GRAINE=1 DEV=1

GRAINE ?=
DEV ?=
OPTIONS := $(if $(GRAINE),--graine $(GRAINE)) $(if $(DEV),--dev)
NOM ?=
SIMPLES ?=

RACINE := $(shell dirname "$$(git rev-parse --path-format=absolute --git-common-dir)")
STABLE := $(RACINE)/.worktrees/stable

.DEFAULT_GOAL := aide
.PHONY: aide jouer stable jouer-ici essai tests accueil installer-accueil

aide:
	@echo "make jouer      lance la dernière version stable du jeu (main sur GitHub)"
	@echo "make jouer-ici  lance la version du dossier courant (la branche en cours)"
	@echo "make stable     met seulement à jour la version stable, sans la lancer"
	@echo "make essai NOM=depart  lance la situation d'essai NOM (dossier courant) ;"
	@echo "                sans NOM, liste les situations ; SIMPLES=1 sans police Nerd Font"
	@echo "make tests      lance les tests rapides"
	@echo "make installer-accueil  installe la construction quotidienne de la page d'accueil"
	@echo "                (à lancer depuis la version stable, .worktrees/stable)"
	@echo "make accueil    construit la page d'accueil (lancée par le service, dans son clone)"
	@echo ""
	@echo "Options : GRAINE=42 (graine du monde), DEV=1 (mode développement)."
	@echo "Le terminal doit faire au moins 120 colonnes × 36 lignes."

stable:
	@git fetch --quiet origin main
	@if [ -d "$(STABLE)" ]; then \
		git -C "$(STABLE)" checkout --quiet --detach origin/main; \
	else \
		git worktree add --quiet --detach "$(STABLE)" origin/main; \
	fi
	@echo "Version stable : $$(git -C "$(STABLE)" log -1 --format='%h, %cs : %s')"

jouer: stable
	cd "$(STABLE)" && uv run --locked python -m fourx $(OPTIONS)

jouer-ici:
	uv run --locked python -m fourx $(OPTIONS)

# Le vrai jeu, dans une situation préparée (docs/designs/niveau-2-j1-commerce.md, plan détaillé,
# point 9 bis ; ADR 0017). Les parties vont dans runs-essais/.
essai:
	uv run --locked python -m fourx --essai $(NOM) $(if $(SIMPLES),--symboles-simples)

tests:
	uv run --locked pytest -q -m "not rejeu and not lent and not mesure"

# Construction quotidienne de la page d'accueil (docs/designs/niveau-2-m2-observabilite.md,
# Technical Plan, point 9 ; plan détaillé, point 11). `accueil` est lancée par le service, dans
# le clone dédié, avec FOURX_DIR et FOURX_PARTIES écrits dans le service.
accueil:
	uv sync --locked
	uv run --locked python -m fourx.tools.construction --fourx "$$FOURX_DIR" --parties "$$FOURX_PARTIES"

# Installe les unités systemd, par copie, dans UNITES_SYSTEMD. Lancée par le propriétaire depuis
# la version stable ; à relancer quand une pull request change les unités. Elle ne lance ni
# n'active rien : voir le README (`systemctl --user enable --now fourx-accueil.timer`).
UNITES_SYSTEMD ?= $(HOME)/.config/systemd/user
OBSERVABILITE := $(RACINE)/observabilite

installer-accueil:
	@set -eu; \
	mkdir -p "$(OBSERVABILITE)" "$(HOME)/.cache/uv" "$(HOME)/.local/share/uv/python"; \
	parties="$(RACINE)/.worktrees/stable/runs"; \
	uv_dir=$$(realpath -s "$$(dirname "$$(command -v uv)")"); \
	python=$$(readlink -f "$$(uv python find)"); \
	for chemin in "$(OBSERVABILITE)" "$$parties" "$$uv_dir" "$$python" "$(HOME)"; do \
		case "$$chemin" in *" "*|*%*) \
			echo "chemin refusé (espace ou %, que les unités n'entourent pas de guillemets) : $$chemin" >&2; \
			exit 1;; \
		esac; \
	done; \
	mkdir -p "$(UNITES_SYSTEMD)"; \
	for unite in fourx-accueil.service fourx-accueil.timer; do \
		sed -e "s|@FOURX_DIR@|$(OBSERVABILITE)|g" -e "s|@FOURX_PARTIES@|$$parties|g" \
			-e "s|@UV_DIR@|$$uv_dir|g" -e "s|@PYTHON@|$$python|g" \
			"outils/systemd/$$unite" > "$(UNITES_SYSTEMD)/$$unite"; \
	done; \
	systemd-analyze --user verify "$(UNITES_SYSTEMD)/fourx-accueil.service" \
		"$(UNITES_SYSTEMD)/fourx-accueil.timer"; \
	installe="$(UNITES_SYSTEMD)/fourx-accueil.service"; \
	protection=$$(grep '^ProtectHome=' "$$installe"); \
	ecriture=$$(grep '^ReadWritePaths=' "$$installe" | sed "s|%h|$(HOME)|g"); \
	permis="$(OBSERVABILITE)/.fourx-temoin-accueil"; \
	if ! systemd-run --user --wait --quiet --collect -p "$$protection" -p "$$ecriture" \
		/bin/sh -c "touch '$$permis'"; then \
		echo "écriture refusée dans le dossier permis : systemd-run ne peut pas vérifier les limites" >&2; \
		exit 1; \
	fi; \
	rm -f "$$permis"; \
	for temoin in "$(HOME)/.fourx-temoin-accueil" "$(RACINE)/.fourx-temoin-accueil"; do \
		if systemd-run --user --wait --quiet --collect -p "$$protection" -p "$$ecriture" \
			/bin/sh -c "touch '$$temoin'" 2>/dev/null; then \
			rm -f "$$temoin"; \
			echo "écriture non refusée hors des dossiers permis : $$temoin" >&2; \
			exit 1; \
		fi; \
	done; \
	systemctl --user daemon-reload; \
	echo "Unités installées dans $(UNITES_SYSTEMD) ; écriture limitée vérifiée."
