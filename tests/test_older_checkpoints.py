"""Carried fault 226: a checkpoint another build wrote was trusted, and what its classes had
gained since was missing on it: the kept saves of before ships carried guns loaded, and the page
could be told nothing of them. What a ship lacks is given her."""

from __future__ import annotations

from pathlib import Path

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.ship.parts import Gun
from tests.own_page import PageClient
from tests.test_station_saves import _game

SAVES = Path(__file__).resolve().parent / "fixtures" / "saves"
KEPT = sorted(p.stem for p in SAVES.glob("*.checkpoint"))
BEFORE_GUNS = {
    "m5c-b-harpy-tick602100",
    "m5c-c-37d-officer-tick5400",
    "m5c-cutter-tick34091",
}


def _answers(world):
    """The page's two questions, asked of the game's own page."""
    from freesail.ui.server import Driver, create_app

    client = PageClient(create_app(Driver(world)))
    return client.get("/api/ship"), client.get("/api/state")


def test_the_kept_saves_are_all_here():
    assert len(KEPT) == 10 and BEFORE_GUNS < set(KEPT)


@pytest.mark.parametrize("name", KEPT)
def test_every_kept_save_answers_the_page_and_sails_a_minute(name):
    path = SAVES / f"{name}.checkpoint"
    if path.with_suffix(".json").exists():
        world, report = replay.load_report(path.with_suffix(".json"), ship_factory)
        assert report.how == "checkpoint", report.words
        said = [w for w in report.words if "begun before ships carried guns" in w]
    else:
        header, world = replay.read_checkpoint(path)
        # and of her boats, every one of which has a hull of her own since 1 January 2027: not
        # counted here, for not every kept ship's had none (`test_boat_files.py` holds them); nor
        # are her sweeps, which not every ship carries (`test_sweeps.py`)
        since = ("could be taken as a vessel", "own sweeps could be got out")
        said = [w for w in header["given"] if not any(s in w for s in since)]
    assert len(said) == (name in BEFORE_GUNS)
    if said:
        assert said[0].endswith(f"carried guns: the {world.ship.name} carries none.")
    at = world.clock.tick
    for _ in range(2):
        ship, state = _answers(world)
        assert (ship.status_code, state.status_code) == (200, 200), (ship.text, state.text)
        assert ship.json()["name"] == world.ship.name
        assert name not in BEFORE_GUNS or ship.json()["guns"] == []
        world.run(60)
    assert world.clock.tick == at + 120


@pytest.mark.parametrize("name", sorted(BEFORE_GUNS))
def test_a_ship_given_no_guns_can_do_nothing_with_them(name):
    """She is given the empty set, as an unarmed ship made today has it: she has no gun and no
    part of one, and every order at the guns is refused her in words."""
    world = replay.load_report(SAVES / f"{name}.json", ship_factory)[0]
    ship = world.ship
    assert ship.guns == {} and not any(isinstance(p, Gun) for p in ship.parts.values())
    for order in ("run out the guns", "load the guns", "cast loose the guns", "fire"):
        said = world.submit(order)
        assert said.kind == "order.rejected", (order, said.text)
    world.run(60)
    assert ship.guns == {}


@pytest.mark.parametrize("name", sorted(BEFORE_GUNS))
def test_an_older_game_goes_on_with_a_second_ship_crewed_in_it(name, tmp_path):
    """The lead's reader's: the nations of these games were kept before their ways in action were
    written down, and the first captain who asked for his nation's stopped the game. Each has
    what the table says of her today, and no other thing of hers is touched. And followed, the
    brig: her own hull had no captain of the rules, and was asked for him each minute."""
    from freesail.world.crews import station_world
    from freesail.world.nations import load_nations

    world, report = replay.load_report(SAVES / f"{name}.json", ship_factory)
    assert sum("the nations' ways in action" in t for t in report.words) == 1
    today = load_nations().nations
    assert world.nations.nations
    for nation in world.nations.nations.values():
        for what in ("habits", "signals_root", "signals_system", "marines", "naval"):
            assert getattr(nation, what) == getattr(today[nation.id], what), (nation.id, what)
            assert getattr(nation, what) is not getattr(today[nation.id], what) or isinstance(
                getattr(nation, what), str
            )
    at = world.position
    lat, lon = abs(at.lat_deg) - 0.02, abs(at.lon_deg) + 0.02
    place = (
        f"{int(lat)} {lat % 1 * 60:.1f} {'N' if at.lat_deg > 0 else 'S'} "
        f"{int(lon)} {lon % 1 * 60:.1f} {'W' if at.lon_deg < 0 else 'E'}"
    )
    for order in (
        f'ship: a merchant brig "X" of Britain at {place}, bound for Falmouth',
        'ship "X": intent bound for Falmouth',
    ):
        assert world.world_order(order).data["result"] == "done"
    vessel, _hull = station_world(world, "X")
    own = world.own
    assert own.captain.intent is None and not own.captain.commands  # he gives no judgements
    assert world.world_order("follow the X").data["result"] == "done"
    tick = world.clock.tick
    world.run(3600)
    assert world.clock.tick == tick + 3600 and vessel.crew is not None and world.own is not own
    for answer in _answers(world):
        assert answer.status_code == 200, answer.text
    # and saved by this build and taken up again, there is nothing more to give
    path = replay.save_to_file(world, tmp_path / "again.json")
    back, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint" and not any("begun before" in t for t in report.words)
    back.run(120)


def test_a_second_ships_scenario_is_given_what_it_lacks_too():
    """The lead's reader's: a crewed hull's scenario is an object of its own."""
    from freesail.core.gained import give_what_is_missing

    world, _h = _game("the brig")
    hulls = list(world.hulls.values())
    assert len(hulls) > 1
    for hull in hulls:
        vars(hull.scenario).pop("director", None)
    assert give_what_is_missing(world) == []
    assert all("director" in vars(hull.scenario) for hull in hulls)
