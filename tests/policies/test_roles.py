"""Le rôle de chaque PNJ (docs/designs/niveau-2-j1-commerce.md, Technical Plan, point 6,
amendement 1) : les `hauler_count` PNJ de plus grands identifiants sont transporteurs."""

from fourx.policies import hauler, scripted_miner
from fourx.policies.roles import decide_for


def test_les_plus_grands_identifiants_sont_transporteurs() -> None:
    roles = decide_for((7, 3, 5, 9), 2)
    assert list(roles) == [3, 5, 7, 9]
    assert [roles[i] for i in (3, 5)] == [scripted_miner.decide] * 2
    assert [roles[i] for i in (7, 9)] == [hauler.decide] * 2


def test_sans_transporteur_tous_mineurs() -> None:
    assert set(decide_for((1, 2), 0).values()) == {scripted_miner.decide}


def test_autant_de_transporteurs_que_de_pnj() -> None:
    assert set(decide_for((1, 2), 2).values()) == {hauler.decide}
