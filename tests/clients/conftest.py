"""Les tests du client emploient les symboles simples : les icônes Nerd Font ne se lisent pas."""

import pytest

from fourx.clients.units import choisir_symboles


@pytest.fixture(autouse=True)
def symboles_simples() -> None:
    choisir_symboles(True)
