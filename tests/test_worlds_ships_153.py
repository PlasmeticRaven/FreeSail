"""Package 153, group G: the world's ships and what they say (carried faults 527 and 533, met in
the owner's two long games of December 2026)."""

from __future__ import annotations

import json

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.crew.muster import name_lists
from tests.test_knowledge import world_at


def _met(description: str, nation: str, intent: str = ""):
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5})
    w.submit("heave to")
    e = w.world_order(
        f'ship: a {description} "X" of {nation} at 49 30.3 N 5 30 W, bound for Falmouth', "t"
    )
    assert e.data["result"] == "done", e.text
    assert w.world_order(f'ship "X": intent {intent or "bound for Falmouth"}', "t").data["result"]
    w.run(61)
    return w, w.vessels.find("X")


@pytest.mark.parametrize(
    ("description", "nation", "names"),
    [
        ("corvette", "Britain", "english"),
        ("corvette", "France", "french"),
        ("corvette", "Spain", "spanish"),
        ("merchant brig", "Britain", "english"),
        ("merchant brig", "the United States", "american"),
        ("merchant brig", "Portugal", "american"),  # no list of its own: the file's names
    ],
)
def test_truth_7_1174_a_ship_put_on_the_sea_is_manned_by_her_nations_people(
    description, nation, names
):
    """Truth 7-1174: and not by those her type's file is written for."""
    _w, x = _met(description, nation)
    assert x.crew is not None
    # a named person goes by the last word of the surname drawn ("Le Goff", Captain Goff)
    surnames = tuple(f" {n.split()[-1]}" for n in name_lists()[names][1])
    hers = [p.name for p in x.crew.people.people]
    assert len(hers) > 3 and not [n for n in hers if not n.endswith(surnames)], hers


def test_her_nations_names_change_nothing_of_her_people_but_their_names(monkeypatch):
    """The names were drawn with the same dice as each one's skill, and a list of another length
    made her another crew: a pinned day of a captain's trial moved by it."""
    from freesail.api import session

    def hers(names: bool) -> list[tuple]:
        if not names:
            monkeypatch.setattr(session, "_crew_of_her_nation", lambda w: w.ship.spec.crew)
        _w, x = _met("corvette", "France")
        people = x.crew.ship.extra["crew"].sailors
        return [(s.name, s.id, s.rating, s.skill_aloft, s.skill_deck) for s in people]

    new, old = hers(True), hers(False)
    assert [x[1:] for x in new] == [x[1:] for x in old]
    assert sum(a[0] != b[0] for a, b in zip(new, old, strict=True)) > 0.9 * len(new)


def test_the_scenarios_own_ship_keeps_the_names_of_her_file(tmp_path):
    """Whatever her flag: a British schooner whose file is written for an American, and in a game
    replayed."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    assert world_at().people.captain.name == "Captain Bowen"
    w = make_scenario_world(sf := load_scenario("data/scenarios/trials/trial-trade-stranger.yaml"))
    begin(w, sf)
    w.run(5)
    spec = w.ship.spec.crew
    assert spec.names == "american" and w.vessel.nation == "britain" and w.parent is None
    surnames = tuple(f" {n}" for n in name_lists()["american"][1])
    hers = [s.name for s in w.ship.extra["crew"].sailors]
    assert not [n for n in hers if not n.endswith(surnames)], hers
    path = tmp_path / "hers.json"
    replay.save_to_file(w, path, checkpoint=False)
    data = json.loads(path.read_text(encoding="utf-8"))
    data.pop("nations_names_from")  # an older save
    again = replay.replay(data, ship_factory)
    assert [s.name for s in again.ship.extra["crew"].sailors] == hers


def test_truth_7_1175_a_trader_hailed_says_the_voyage_her_captain_is_on():
    """Truth 7-1175: by the ports of his intent, and not by the goal she was put on the sea with."""
    w, x = _met("merchant brig", "Britain", "trade 60 tons of wine from Brest to Plymouth")
    assert x.goal != "bound for Plymouth"
    assert "For Plymouth" in w.submit("hail her: where bound?").text
    said = w.submit("hail her: what ship is that?").text
    assert "from Brest for Plymouth" in said and "Falmouth" not in said


@pytest.mark.parametrize(
    "intent",
    ["cruise for prizes off the Lizard within 10 miles", "keep the station off the Lizard"],
)
def test_one_on_a_station_is_bound_for_no_port_of_that_name(intent):
    """The place of a station is no port: she said "For The lizard", and a privateer under false
    colours gave her cruising ground away."""
    w, x = _met("merchant brig", "Britain", intent)
    assert x.crew.captain.intent.destination == "lizard-point"
    for asked in ("where bound?", "what ship is that?"):
        said = w.submit(f"hail her: {asked}").text
        assert "For The" not in said and "for The" not in said, said


@pytest.mark.parametrize(
    ("nation", "date", "says"),
    [
        ("Britain", (1805, 6, 10), "On the King's service; that is my business."),
        ("France", (1805, 6, 10), "On the Emperor's service; that is my business."),
        ("France", (1803, 6, 10), "On the Republic's service; that is my business."),
        ("the United States", (1805, 6, 10), "On the United States' service; that is my business."),
    ],
)
def test_a_man_of_war_hailed_names_the_service_of_her_nation_at_the_date(nation, date, says):
    """Carried fault 557: a French corvette answered "On the King's service"."""
    from datetime import datetime

    from freesail.world.hail import _table, answer_by_table

    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5}, start=datetime(*date, 10, 0))
    e = w.world_order(
        f'ship: a corvette "X" of {nation} at 49 33 N 5 30 W, bound for Falmouth', "t"
    )
    assert e.data["result"] == "done", e.text
    x = w.vessels.find("X")
    assert answer_by_table(w, x, "where bound?") == says
    assert "King" not in answer_by_table(w, x, "what cargo?") or nation == "Britain"
    # every nation that has a navy's word has a service's
    assert set(_table()["navy"]) <= set(_table()["service"])


def _puts_to_sea(w, name: str) -> None:
    order = f'ship: a corvette "{name}" of Britain at 49 30.3 N 5 30 W, bound for Falmouth'
    assert w.world_order(order, "t").data["result"] == "done"
    w.world_order(f'ship "{name}": intent bound for Falmouth', "t")
    w.run(61)


def _play(w) -> None:
    w.submit("heave to")
    _puts_to_sea(w, "X")
    hers = w.vessels.find("X").crew.people.captain.name
    w.world_order(f"say as {hers}: Is it you, Mr Pearce?", "t")
    w.run(5)


def _captain_of_x(w) -> str:
    return w.vessels.find("X").crew.people.captain.name


def test_truth_7_1174_a_an_older_game_keeps_the_people_it_was_played_with():
    """Truth 7-1174 (a): a save from before the rule is replayed with the names of her type's file,
    which its log and its orders have; a ship put on the sea after it has her nation's."""
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5})
    w.nations_names_from = 10**9  # played under a build before
    _play(w)
    was = _captain_of_x(w)
    assert was.endswith(tuple(f" {n.split()[-1]}" for n in name_lists()["spanish"][1])), was
    data = json.loads(json.dumps(w.save()))
    assert data.pop("nations_names_from") is not None  # which that build did not write
    again = replay.replay(data, ship_factory)
    assert _captain_of_x(again) == was
    assert [e.text for e in again.log] == [e.text for e in w.log]
    # ...and the game that goes on from it, and its own save
    _puts_to_sea(again, "Y")
    third = replay.replay(json.loads(json.dumps(again.save())), ship_factory)
    for game in (again, third):
        y = game.vessels.find("Y").crew.people.captain.name
        assert y.endswith(tuple(f" {n.split()[-1]}" for n in name_lists()["english"][1])), y
        assert _captain_of_x(game) == was


def test_a_game_of_this_build_replays_with_its_own_names():
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5})
    _play(w)
    data = json.loads(json.dumps(w.save()))
    assert data["nations_names_from"] == 0
    again = replay.replay(data, ship_factory)
    assert _captain_of_x(again) == _captain_of_x(w)
    assert [e.text for e in again.log] == [e.text for e in w.log]


@pytest.mark.parametrize(
    ("kind", "nation"),
    [
        ("merchant brig", "Britain"),
        ("corvette", "Britain"),
        ("corvette", "France"),
        ("frigate", "France"),
        ("frigate", "Spain"),
    ],
)
def test_no_two_of_a_renamed_ships_named_people_have_one_surname(kind, nation):
    """A brig's master and her carpenter were both Mr Pope, so that `say as Mr Pope` was always the
    master, and her people taken off by the boat could not be told by their names."""
    _w, x = _met(kind, nation, "bound for Falmouth")
    names = [p.name.split()[-1] for p in x.crew.people.all]
    assert len(names) > 4 and len(set(names)) == len(names), names


def test_one_whose_surname_another_has_changes_names_with_a_hand():
    from freesail.world.people import no_two_of_a_name

    w, x = _met("merchant brig", "Britain", "bound for Falmouth")
    crew, spec = x.crew.ship.extra["crew"], x.crew.ship.spec.crew
    no_two_of_a_name(crew, spec)
    was = {s.id: s.name for s in crew.sailors}
    posts = list(crew.posts.values())
    posts[1].name = "Jas. " + posts[0].name.split()[-1]
    was[posts[1].id] = posts[1].name
    no_two_of_a_name(crew, spec)
    moved = [s for s in crew.sailors if was[s.id] != s.name]
    assert len(moved) == 2 and posts[1] in moved and posts[0] not in moved
    assert sorted(s.name for s in crew.sailors) == sorted(was.values())
