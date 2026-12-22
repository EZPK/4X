"""Les captures de référence des écrans (docs/interface/charte.md, section 5, « Les captures »).

Chaque écran, sur une partie fabriquée, donne le SVG de `docs/interface/captures/`. Après un
changement voulu, les régénérer : `FOURX_CAPTURES=1 uv run pytest tests/clients/test_captures.py`.
"""

import os
from pathlib import Path

import msgspec
import pytest
from textual.pilot import Pilot

from fourx.clients.textual_app import FourxApp
from fourx.schema.orders import Side
from tests.clients.test_market import marche
from tests.clients.test_market_view import ordre
from tests.clients.test_textual_app import ConnexionFactice, jouer

RACINE = Path(__file__).resolve().parents[2]
CAPTURES = RACINE / "docs" / "interface" / "captures"
TOUCHES = {
    "carte": ("1",),
    "marche": ("2",),
    "station-marche": ("enter", "shift+right"),
    "station-hangar": ("s", "end"),
}

ESSAIS, ATTENTE_S = 40, 0.05


@pytest.mark.skipif(
    RACINE.name == "mutants",
    reason="la copie du dépôt où mutmut lance les tests ne contient pas docs/",
)
@pytest.mark.parametrize("ecran", list(TOUCHES))
def test_la_capture_de_reference_est_a_jour(ecran: str) -> None:
    fichier = CAPTURES / f"{ecran}.svg"
    regenerer = os.environ.get("FOURX_CAPTURES") == "1"
    images: list[str] = []

    async def scenario(app: FourxApp, pilot: Pilot[None], _: ConnexionFactice) -> None:
        await pilot.press(*TOUCHES[ecran])
        assert app.ecran() == ecran
        # La carte se peint en retard (0,1 s entre deux dessins, puis la peinture de Textual) :
        # attendre que l'écran soit celui de la référence, dans une limite de temps.
        reference = None if regenerer else fichier.read_text(encoding="utf-8")
        for _essai in range(ESSAIS):
            await pilot.pause(ATTENTE_S)
            images.append(app.export_screenshot(title=ecran) + "\n")
            if images[-1] == reference:
                return

    obs = msgspec.structs.replace(
        marche(amarre=1, hangar=(0, 40), cargo=(25, 0), solde=100_000),
        own_orders=(ordre(4, 1, 1, Side.BUY, 1406), ordre(6, 1, 2, Side.SELL, 1600)),
    )
    jouer(obs, scenario)
    if regenerer:
        CAPTURES.mkdir(parents=True, exist_ok=True)
        fichier.write_text(images[-1], encoding="utf-8")
    assert fichier.read_text(encoding="utf-8") == images[-1]
