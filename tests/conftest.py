"""Configuration commune de tous les tests.

Document : docs/designs/niveau-2-m1-noyau.md, plan détaillé, point 7.

Chemin protégé. Le profil hypothesis « ci » rend les tests de propriétés reproductibles,
en CI comme sous mutmut, pour que le score de mutation de la base et celui de la tête
soient comparables.
"""

import json
import os
from pathlib import Path

import pytest
from hypothesis import settings

settings.register_profile("ci", derandomize=True, database=None, deadline=None)
settings.load_profile("ci")


def ranger_par_duree(items: list[pytest.Item], durees: Path) -> None:
    """Sous mutmut, met les tests rapides en premier, d'après les durées qu'il a enregistrées.

    mutmut ne le fait pas avec forkserver (voir setup.cfg), et l'ordre des tests y dépend de
    PYTHONHASHSEED. Hors de mutmut, le fichier n'existe pas et l'ordre ne change pas.
    """
    if not durees.is_file():
        return
    par_test = json.loads(durees.read_text(encoding="utf-8"))["duration_by_test"]
    items.sort(key=lambda item: (par_test.get(item.nodeid, 0.0), item.nodeid))


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Range les tests sous mutmut, et saute les tests « mesure », sauf si FOURX_MESURE=1."""
    ranger_par_duree(items, config.rootpath / "mutmut-stats.json")
    if os.environ.get("FOURX_MESURE") == "1":
        return
    saut = pytest.mark.skip(reason="indicateur avancé : lancer avec FOURX_MESURE=1")
    for item in items:
        if item.get_closest_marker("mesure") is not None:
            item.add_marker(saut)
