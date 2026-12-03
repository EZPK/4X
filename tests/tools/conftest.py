"""Fixtures partagées des tests des outils."""

import time
from collections.abc import Iterator

import pytest


@pytest.fixture
def fuseau_new_york(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Met le processus dans un autre fuseau que Paris, pour vérifier que les jours et les heures
    affichés sont ceux de Paris quel que soit le fuseau du système ; `time.tzset()` est rappelé au
    démontage, après que `monkeypatch` a rendu `TZ`, pour que le fuseau ne déborde pas."""
    monkeypatch.setenv("TZ", "America/New_York")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()
