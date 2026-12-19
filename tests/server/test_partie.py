"""Tests de la partie en mémoire : boucle des ticks avec et sans horloge
(docs/designs/niveau-2-m1-noyau.md, Technical Plan, point 6 ; plan détaillé, points 21 et 23)."""

import asyncio
import fcntl
import re
from collections.abc import Coroutine, Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import msgspec.json
import pytest

from fourx.__main__ import relayer
from fourx.clients.npc_host import NpcHost
from fourx.core import snapshot
from fourx.core.fingerprints import fingerprints
from fourx.core.observe import carnets
from fourx.core.state import State
from fourx.core.step import step
from fourx.core.tunables import Tunables
from fourx.policies.scripted_miner import POLICY_ID, decide
from fourx.schema.actors import ActorKind
from fourx.schema.events import CharacterCreated, event_columns
from fourx.schema.observation import BookView
from fourx.schema.orders import CreateCharacter, Mine, Move, Order, OrderCategory
from fourx.schema.protocol import NOMINAL_TICK_PERIOD_S, PROTOCOL_VERSION, SubmitOrders, TickUpdate
from fourx.server.game import RACINE_DEPOT, Game
from fourx.server.order_log import OrderLog
from fourx.server.tunables_loader import load_tunables
from fourx.tools.generated_game import creer_pnj
from fourx.tools.segments import locked, read_events


@pytest.fixture
def jeu(tmp_path: Path) -> Iterator[Game]:
    partie = Game(tmp_path, world_seed=3, tunables=load_tunables())
    yield partie
    partie.close()


class Enregistreur:
    def __init__(self) -> None:
        self.mises_a_jour: list[TickUpdate] = []

    def on_update(self, update: TickUpdate) -> SubmitOrders | None:
        self.mises_a_jour.append(update)
        return None


def journal(jeu: Game) -> OrderLog:
    return OrderLog(jeu.run_dir / "orders.sqlite")


def test_dossier_de_la_partie(jeu: Game, tmp_path: Path) -> None:
    assert jeu.run_dir.parent == tmp_path
    assert (jeu.world_seed, jeu.period_s) == (3, NOMINAL_TICK_PERIOD_S)
    assert re.fullmatch(r"\d{8}-\d{6}-\d{6}", jeu.run_dir.name)
    fichiers = {f.name for f in jeu.run_dir.iterdir()}
    assert {"snapshot.msgpack", "orders.sqlite", "run.lock", "events"} <= fichiers
    assert "events.jsonl" not in fichiers
    assert list((jeu.run_dir / "events").iterdir()) == []


def test_verrou_de_partie_tenu_jusqu_a_la_fermeture(tmp_path: Path) -> None:
    """docs/designs/niveau-2-m2-observabilite.md, Technical Plan, point 3."""
    partie = Game(tmp_path, world_seed=3, tunables=load_tunables())
    with (partie.run_dir / "run.lock").open() as autre:
        with pytest.raises(BlockingIOError):
            fcntl.flock(autre, fcntl.LOCK_SH | fcntl.LOCK_NB)
        assert locked(partie.run_dir)
        partie.close()
        fcntl.flock(autre, fcntl.LOCK_SH | fcntl.LOCK_NB)
        fcntl.flock(autre, fcntl.LOCK_UN)
    assert not locked(partie.run_dir)
    assert sorted(p.name for p in (partie.run_dir / "events").iterdir()) == sorted(
        f"{t.name}.parquet" for t in event_columns()
    )


def test_creation_des_personnages_au_tick_suivant(jeu: Game) -> None:
    assert jeu.create_character(ActorKind.HUMAN) == 1
    assert jeu.create_character(ActorKind.NPC) == 2
    avant = jeu.state.actors
    assert avant == ()
    jeu.advance(1)
    assert [(a.id, a.kind) for a in jeu.state.actors] == [(1, ActorKind.HUMAN), (2, ActorKind.NPC)]
    assert jeu.create_character(ActorKind.HUMAN) == 3
    (tick_1,) = journal(jeu).orders_by_tick()
    assert [(s.tick, s.sender_actor_id, s.order.category) for s in tick_1] == [
        (1, None, OrderCategory.ADMIN),
        (1, None, OrderCategory.ADMIN),
    ]
    assert [(s.order.actor_id, s.order.number) for s in tick_1] == [(1, 0), (2, 0)]
    assert [s.order.command for s in tick_1] == [
        CreateCharacter(actor_kind=ActorKind.HUMAN),
        CreateCharacter(actor_kind=ActorKind.NPC),
    ]


def test_ordre_d_une_connexion_entre_au_tick_suivant(jeu: Game) -> None:
    acteur = jeu.create_character(ActorKind.HUMAN)
    connexion = jeu.connect(acteur)
    assert jeu.connect(acteur) is connexion
    assert connexion.actor_id == acteur
    jeu.advance(1)
    vaisseau = jeu.state.ships[0]
    voisin = next(s for s in jeu.state.systems if s.id == vaisseau.system_id).neighbors[0]
    ordre = Order(
        actor_id=acteur,
        number=1,
        category=OrderCategory.PLAYER,
        policy_id=None,
        policy_version=None,
        command=Move(ship_id=vaisseau.id, target_system_id=voisin),
    )
    connexion.submit(SubmitOrders(protocol_version=PROTOCOL_VERSION, orders=(ordre,)))
    jeu.advance(1)
    tick_2 = journal(jeu).orders_by_tick()[1]
    assert [(s.tick, s.sender_actor_id, s.order) for s in tick_2] == [(2, acteur, ordre)]
    assert jeu.state.ships[0].route == (voisin,)
    # Une mise à jour par tick dans la file de la connexion, dans l'ordre des ticks.
    vues = [connexion.mises_a_jour.get_nowait().observation for _ in range(2)]
    assert [v.tick for v in vues] == [1, 2]
    assert all(v.actor_id == acteur and len(v.own_ships) == 1 for v in vues)
    assert connexion.mises_a_jour.empty()


def test_client_synchrone_attache_avant_la_creation(jeu: Game) -> None:
    acteur = jeu.create_character(ActorKind.HUMAN)
    client = Enregistreur()
    jeu.attach(acteur, client)
    jeu.advance(3)
    assert [m.observation.tick for m in client.mises_a_jour] == [1, 2, 3]
    assert all(m.protocol_version == PROTOCOL_VERSION for m in client.mises_a_jour)
    assert len(client.mises_a_jour[0].observation.own_ships) == 1


def test_les_ordres_renvoyes_par_un_client_entrent_au_tick_suivant(jeu: Game) -> None:
    pnj = jeu.create_character(ActorKind.NPC)
    jeu.attach(pnj, NpcHost(pnj, decide))
    jeu.advance(2)
    tick_1, tick_2 = journal(jeu).orders_by_tick()
    assert all(s.sender_actor_id is None for s in tick_1)
    assert tick_2
    assert all(
        (s.tick, s.sender_actor_id, s.order.policy_id, s.reception_refusal)
        == (2, pnj, POLICY_ID, None)
        for s in tick_2
    )


def test_journal_evenements_et_empreintes_a_chaque_tick(jeu: Game) -> None:
    pnj = jeu.create_character(ActorKind.NPC)
    jeu.attach(pnj, NpcHost(pnj, decide))
    jeu.advance(30)
    log = journal(jeu)
    assert len(log.orders_by_tick()) == 30
    empreintes = log.fingerprints_by_tick()
    assert [e.tick for e in empreintes] == list(range(1, 31))
    assert empreintes[-1] == fingerprints(jeu.state)
    evenements = jeu.events()
    assert isinstance(evenements[0].payload, CharacterCreated)
    assert [e.tick for e in evenements] == sorted(e.tick for e in evenements)
    assert [(e.tick, e.seq) for e in evenements] == sorted({(e.tick, e.seq) for e in evenements})


def test_events_rend_les_evenements_pendant_et_apres_la_partie(tmp_path: Path) -> None:
    """docs/designs/niveau-2-m2-observabilite.md, plan détaillé, points 5 et 7 : les mêmes
    événements que les segments écrits à la fermeture."""
    partie = Game(tmp_path, world_seed=3, tunables=load_tunables())
    assert partie.events() == ()
    pnj = partie.create_character(ActorKind.NPC)
    partie.attach(pnj, NpcHost(pnj, decide))
    partie.advance(30)
    pendant = partie.events()
    assert isinstance(pendant, tuple)
    assert not list((partie.run_dir / "events").iterdir())
    assert isinstance(pendant[0].payload, CharacterCreated)
    assert [(e.tick, e.seq) for e in pendant] == sorted({(e.tick, e.seq) for e in pendant})
    partie.create_character(ActorKind.HUMAN)
    partie.advance(1)
    partie.close()
    apres = partie.events()
    assert len(apres) > len(pendant)
    assert apres[: len(pendant)] == pendant
    assert apres == read_events(partie.run_dir)


def test_cree_les_dossiers_parents(tmp_path: Path) -> None:
    partie = Game(tmp_path / "a" / "b", world_seed=3, tunables=load_tunables())
    partie.close()
    assert partie.run_dir.parent == tmp_path / "a" / "b"


class HorlogeFixe:
    """Remplace `datetime` dans fourx.server.game : une seule heure, demandée en UTC."""

    @staticmethod
    def now(tz: object) -> datetime:
        assert tz is UTC
        return datetime(2026, 11, 21, 8, 30, 5, 123456, tzinfo=UTC)


def test_dossier_de_partie_horodate_en_utc(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("fourx.server.game.datetime", HorlogeFixe)
    partie = Game(tmp_path, world_seed=3, tunables=load_tunables())
    partie.close()
    assert partie.run_dir == tmp_path / "20261121-083005-123456"


def test_un_dossier_de_partie_existant_n_est_pas_reutilise(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr("fourx.server.game.datetime", HorlogeFixe)
    (tmp_path / "20261121-083005-123456").mkdir()
    with pytest.raises(FileExistsError):
        Game(tmp_path, world_seed=3, tunables=load_tunables())


def test_boucle_avec_horloge(tmp_path: Path) -> None:
    async def jouer() -> list[int]:
        partie = Game(tmp_path, world_seed=3, tunables=load_tunables(), period_s=0.001)
        acteur = partie.create_character(ActorKind.HUMAN)
        connexion = partie.connect(acteur)
        horloge = asyncio.create_task(partie.run())
        try:
            return [(await connexion.next_update()).observation.tick for _ in range(3)]
        finally:
            horloge.cancel()
            with pytest.raises(asyncio.CancelledError):
                await horloge
            partie.close()

    assert asyncio.run(jouer()) == [1, 2, 3]


def test_premier_tick_immediat(tmp_path: Path) -> None:
    """Le mode avec horloge joue un tick dès son lancement, sans attendre la période."""

    async def jouer() -> int:
        partie = Game(tmp_path, world_seed=3, tunables=load_tunables(), period_s=60.0)
        acteur = partie.create_character(ActorKind.HUMAN)
        connexion = partie.connect(acteur)
        horloge = asyncio.create_task(partie.run())
        try:
            mise_a_jour = await asyncio.wait_for(connexion.next_update(), timeout=5)
            return int(mise_a_jour.observation.tick)
        finally:
            horloge.cancel()
            with pytest.raises(asyncio.CancelledError):
                await horloge
            partie.close()

    assert asyncio.run(jouer()) == 1


# --- Vitesse de l'univers (amendement 1 ; Technical Plan, point 6)


def lignes_de_vitesse(dossier: Path) -> list[dict[str, object]]:
    return [
        msgspec.json.decode(ligne)
        for ligne in (dossier / "speed.jsonl").read_text(encoding="utf-8").splitlines()
    ]


def test_speed_jsonl_en_tete_periode_initiale_et_changements(jeu: Game) -> None:
    assert lignes_de_vitesse(jeu.run_dir) == [
        {"speed_log_schema_version": 1},
        {"tick": 0, "period_s": NOMINAL_TICK_PERIOD_S},
    ]
    jeu.advance(2)
    jeu.set_period(0.3)
    jeu.advance(1)
    jeu.set_period(None)
    assert jeu.period_s is None
    assert lignes_de_vitesse(jeu.run_dir)[2:] == [
        {"tick": 2, "period_s": 0.3},
        {"tick": 3, "period_s": None},
    ]


async def avec_horloge(partie: Game, test: Coroutine[None, None, None]) -> None:
    """Lance l'horloge, attend la coroutine de test, puis arrête l'horloge et ferme la partie."""
    horloge = asyncio.create_task(partie.run())
    try:
        await test
    finally:
        horloge.cancel()
        with pytest.raises(asyncio.CancelledError):
            await horloge
        partie.close()


def test_pause_puis_reprise(tmp_path: Path) -> None:
    releves: list[int] = []

    async def jouer() -> None:
        partie = Game(tmp_path, world_seed=3, tunables=load_tunables(), period_s=0.001)
        connexion = partie.connect(partie.create_character(ActorKind.HUMAN))

        async def test() -> None:
            while (await connexion.next_update()).observation.tick < 3:
                pass
            partie.set_period(None)
            await asyncio.sleep(0.05)
            releves.append(partie.state.tick)
            await asyncio.sleep(0.1)
            releves.append(partie.state.tick)
            partie.set_period(0.001)
            while partie.state.tick < releves[-1] + 3:
                await asyncio.sleep(0.005)
            releves.append(partie.state.tick)

        await avec_horloge(partie, test())

    asyncio.run(jouer())
    en_pause, toujours, repris = releves
    assert en_pause == toujours
    assert repris >= toujours + 3


def test_une_periode_plus_courte_reveille_l_horloge(tmp_path: Path) -> None:
    """À 60 s par tick, le passage à 1 ms joue le tick suivant sans attendre la minute."""
    ticks: list[int] = []

    async def jouer() -> None:
        partie = Game(tmp_path, world_seed=3, tunables=load_tunables(), period_s=60.0)
        connexion = partie.connect(partie.create_character(ActorKind.HUMAN))

        async def test() -> None:
            await asyncio.wait_for(connexion.next_update(), timeout=5)
            partie.set_period(0.001)
            mise_a_jour = await asyncio.wait_for(connexion.next_update(), timeout=5)
            ticks.append(mise_a_jour.observation.tick)

        await avec_horloge(partie, test())

    asyncio.run(jouer())
    assert ticks == [2]


def test_une_periode_plus_longue_attend_le_reste(tmp_path: Path) -> None:
    """Juste après un tick, passer à 60 s ne joue aucun tick tout de suite."""
    releves: list[int] = []

    async def jouer() -> None:
        partie = Game(tmp_path, world_seed=3, tunables=load_tunables(), period_s=0.001)
        connexion = partie.connect(partie.create_character(ActorKind.HUMAN))

        async def test() -> None:
            await connexion.next_update()
            partie.set_period(60.0)
            releves.append(partie.state.tick)
            await asyncio.sleep(0.1)
            releves.append(partie.state.tick)

        await avec_horloge(partie, test())

    asyncio.run(jouer())
    avant, apres = releves
    assert apres == avant


def test_rejeu_exact_d_une_partie_jouee_en_accelere(tmp_path: Path) -> None:
    """Une partie avec PNJ jouée à plusieurs vitesses, avec une pause : les ordres du journal,
    rejoués par step depuis l'instantané initial, redonnent les empreintes du journal
    (l'outil de rejeu n'existe qu'au volet C)."""
    reglages = load_tunables()
    dossiers: list[Path] = []

    async def jouer() -> None:
        partie = Game(tmp_path, world_seed=3, tunables=reglages, period_s=0.002)
        dossiers.append(partie.run_dir)
        humain = partie.create_character(ActorKind.HUMAN)
        pnj = creer_pnj(partie, 3, reglages)
        relais = [asyncio.create_task(relayer(partie.connect(i), NpcHost(i, decide))) for i in pnj]
        temoin = partie.connect(humain)

        async def test() -> None:
            for periode in (0.0002, None, 0.002, 0.0002):
                partie.set_period(periode)
                if periode is None:
                    await asyncio.sleep(0.02)
                    continue
                cible = partie.state.tick + 40
                while (await temoin.next_update()).observation.tick < cible:
                    pass

        try:
            await avec_horloge(partie, test())
        finally:
            for tache in relais:
                tache.cancel()

    asyncio.run(jouer())
    dossier = dossiers[0]
    initial = snapshot.decode((dossier / "snapshot.msgpack").read_bytes())
    log = OrderLog(dossier / "orders.sqlite")
    ordres, empreintes = log.orders_by_tick(), log.fingerprints_by_tick()
    log.close()
    assert len(ordres) >= 120
    assert any(s.order.policy_id == POLICY_ID for du_tick in ordres for s in du_tick)
    etat = initial.state
    rejouees = []
    for du_tick in ordres:
        etat, _ = step(etat, du_tick, 3, reglages)
        rejouees.append(fingerprints(etat))
    assert tuple(rejouees) == empreintes
    assert [ligne["period_s"] for ligne in lignes_de_vitesse(dossier)[1:]] == [
        0.002,
        0.0002,
        None,
        0.002,
        0.0002,
    ]


def test_commit_et_indicateur_du_depot_lus_dans_le_depot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lus: list[Path] = []

    def faux_commit(dossier: Path) -> tuple[str, bool]:
        lus.append(dossier)
        return "abc123", True

    monkeypatch.setattr("fourx.server.game.lire_commit", faux_commit)
    partie = Game(tmp_path, world_seed=3, tunables=load_tunables())
    partie.close()
    assert lus == [RACINE_DEPOT]
    log = OrderLog(partie.run_dir / "orders.sqlite")
    meta = log.meta()
    log.close()
    assert (meta["commit"], meta["worktree_dirty"]) == ("abc123", "1")
    instantane = snapshot.decode((partie.run_dir / "snapshot.msgpack").read_bytes())
    assert (instantane.commit, instantane.worktree_dirty) == ("abc123", True)


def test_la_partie_joue_step_avec_sa_graine(tmp_path: Path) -> None:
    """Graine 1 : les personnages 2 et 4 partent de S2, dans system_4, où est un gisement de
    ore_b. Ils le minent ensemble alors qu'il ne reste que 15 unités : le départage tire au sort
    avec la graine, et le rejeu par step avec cette graine redonne les empreintes du journal."""
    reglages = msgspec.structs.replace(load_tunables(), deposit_stock=15, mining_rate=10)
    partie = Game(tmp_path, world_seed=1, tunables=reglages)
    acteurs = [partie.create_character(ActorKind.HUMAN) for _ in range(4)]
    partie.advance(1)
    vaisseaux = {v.owner_id: v for v in partie.state.ships}
    assert vaisseaux[2].system_id == vaisseaux[4].system_id == 4
    for acteur in (2, 4):
        ordre = Order(
            actor_id=acteur,
            number=1,
            category=OrderCategory.PLAYER,
            policy_id=None,
            policy_version=None,
            command=Mine(ship_id=vaisseaux[acteur].id, ore_id=2),
        )
        partie.connect(acteur).submit(
            SubmitOrders(protocol_version=PROTOCOL_VERSION, orders=(ordre,))
        )
    partie.advance(2)
    partie.close()
    assert acteurs == [1, 2, 3, 4]
    assert sum(sum(v.cargo) for v in partie.state.ships) == 15
    initial = snapshot.decode((partie.run_dir / "snapshot.msgpack").read_bytes())
    log = OrderLog(partie.run_dir / "orders.sqlite")
    ordres, empreintes = log.orders_by_tick(), log.fingerprints_by_tick()
    log.close()
    etat = initial.state
    rejouees = []
    for du_tick in ordres:
        etat, _ = step(etat, du_tick, 1, reglages)
        rejouees.append(fingerprints(etat))
    assert tuple(rejouees) == empreintes


def test_on_tick_appele_une_fois_par_tick_avec_avant_apres_et_evenements(tmp_path: Path) -> None:
    """docs/designs/niveau-2-m2-observabilite.md, Technical Plan, point 5 ; plan détaillé,
    point 9."""
    appels: list[tuple[Any, Any, Any]] = []
    partie = Game(
        tmp_path,
        world_seed=3,
        tunables=load_tunables(),
        on_tick=lambda avant, apres, evenements: appels.append((avant, apres, evenements)),
    )
    initial = partie.state
    partie.create_character(ActorKind.HUMAN)
    partie.advance(3)
    partie.close()
    assert [apres.tick for _, apres, _ in appels] == [1, 2, 3]
    assert appels[0][0] is initial
    assert all(appels[i][1] is appels[i + 1][0] for i in range(2))
    assert appels[-1][1] is partie.state
    assert tuple(e for _, _, evenements in appels for e in evenements) == partie.events()
    assert isinstance(appels[0][2][0].payload, CharacterCreated)


def test_sans_rappel_aucun_appel(tmp_path: Path) -> None:
    partie = Game(tmp_path, world_seed=3, tunables=load_tunables())
    assert partie.on_tick is None
    partie.advance(2)
    partie.close()
    assert partie.state.tick == 2


def test_les_carnets_sont_calcules_une_fois_par_tick_pour_tous_les_acteurs(
    jeu: Game, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Le serveur calcule les carnets une seule fois par tick et les passe à `observe`, qui ne les
    recalcule pas, ni pour une connexion ni pour un client synchrone."""
    connecte = jeu.create_character(ActorKind.HUMAN)
    connexion = jeu.connect(connecte)
    synchrone = jeu.create_character(ActorKind.HUMAN)
    client = Enregistreur()
    jeu.attach(synchrone, client)

    def recalcul(*_: object) -> None:
        raise AssertionError("observe recalcule les carnets")

    appels: list[int] = []

    def compte(state: State, tunables: Tunables) -> tuple[BookView, ...]:
        appels.append(state.tick)
        return carnets(state, tunables)

    monkeypatch.setattr("fourx.core.observe.carnets", recalcul)
    monkeypatch.setattr("fourx.server.game.carnets", compte)
    jeu.advance(2)
    assert len(appels) == 2
    assert connexion.mises_a_jour.qsize() == 2
    assert len(client.mises_a_jour) == 2


class Insistant:
    """Client synchrone qui rend un ordre à chaque mise à jour."""

    def __init__(self, actor_id: int) -> None:
        self.actor_id = actor_id
        self.mises_a_jour = 0

    def on_update(self, update: TickUpdate) -> SubmitOrders | None:
        self.mises_a_jour += 1
        ordre = Order(
            actor_id=self.actor_id,
            number=self.mises_a_jour,
            category=OrderCategory.PLAYER,
            policy_id=None,
            policy_version=None,
            command=Move(ship_id=1, target_system_id=2),
        )
        return SubmitOrders(protocol_version=PROTOCOL_VERSION, orders=(ordre,))


def test_detach_jette_l_ordre_en_attente_et_les_mises_a_jour(jeu: Game) -> None:
    """docs/designs/niveau-2-j1-commerce.md, plan détaillé, point 9 bis : l'ordre rendu par un
    client détaché n'entre pas, et le client ne reçoit plus de mise à jour."""
    acteur = jeu.create_character(ActorKind.HUMAN)
    client = Insistant(acteur)
    jeu.attach(acteur, client)
    jeu.advance(1)
    jeu.detach(acteur)
    jeu.advance(2)
    assert client.mises_a_jour == 1
    assert jeu.clients == []
    du_client = [
        s for ordres in journal(jeu).orders_by_tick() for s in ordres if s.sender_actor_id == acteur
    ]
    assert du_client == []
