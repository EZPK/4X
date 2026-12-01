#!/bin/sh
# Construction quotidienne, lancée par fourx-accueil.service dans le clone dédié
# (docs/designs/niveau-2-m2-observabilite.md, Technical Plan, point 9 ; plan détaillé, point 11).
#
# 1. vérifie que la racine du dépôt git vue depuis le clone est bien le clone : sinon, git
#    remonterait jusqu'au dépôt de travail et les commandes suivantes le viseraient ;
# 2. met le clone exactement sur le dernier commit de main, récupéré anonymement en HTTPS, sans
#    identifiant enregistré, en supprimant tout fichier ajouté, sauf l'environnement Python ;
# 3. lance `make accueil`.
# Sort en erreur si l'une des trois étapes échoue.
#
# Tout le script est dans un bloc : le shell le lit en entier avant d'exécuter la mise à jour,
# qui peut remplacer ce fichier.
{
	set -eu
	clone=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd -P)
	cd "$clone"
	racine=$(git rev-parse --show-toplevel)
	if [ "$racine" != "$clone" ]; then
		echo "racine git inattendue : $racine, au lieu du clone $clone" >&2
		exit 1
	fi
	git -c credential.helper= fetch --quiet https://github.com/EZPK/4X.git main
	git checkout --quiet --force --detach FETCH_HEAD
	git clean --quiet -fdx -e .venv
	make accueil
	exit 0
}
