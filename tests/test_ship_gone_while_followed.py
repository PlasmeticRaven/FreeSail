"""The game's first ship sinks in the road with the player's person ASHORE, and she goes though
she is the hull followed (package 151; piece (a) of the lead's ruling of 1 January 2027; player
B's second scene).

A man ashore is in no hull, so the drivers go on following the ship he landed from. She was
never given up: an hour after she went down `the ship` read her guns and "264 souls by the
muster", her bells were struck, and her launch came back from the quay and was hoisted in. Now
he has left her and she goes (`crews._left`); the shared parts of her second run on, for the
whole game runs in them (`World._second_of_a_ship_gone`), and nothing of her own.

Her end is the game's own (`Water._founder`) at a tick, in the game and in each replay of it.
HER BOAT AWAY COMES BACK FIRST: the launch that landed him pulls back to where she lay and
finds none (the ships session's rule, carried fault 641: "found no Amazon"), and she is given
up the minute after; `come aboard` from the quay is refused by the same rule.
"""

from __future__ import annotations

import pytest

from freesail.world.hulls import gone
from freesail.world.knowledge import players_person
from tests.test_boat_hull import CARRICK_ROAD, at_anchor_in
from tests.test_clock_fault import ROADS
from tests.test_ship_lost_in_the_replay import _founders, _loaded, _saved

SUNK, END = 2400, 6300
HERS = ("clock.bell", "boat.in", "boat.alongside", "watch.change", "ship.leak", "nav.log")


def _ashore_when_she_sinks(m):
    """At anchor in Carrick Road; `go ashore`; landed on the quay; she founders at `SUNK`."""
    _founders(m, at=SUNK)
    w = at_anchor_in(CARRICK_ROAD)
    assert w.submit("go ashore").kind != "order.rejected"
    him = players_person(w)
    for _ in range(40):
        w.run(60)
        if getattr(him, "ashore_at", None):
            break
    assert him.ashore_at == "quay" and w.clock.tick < SUNK
    w.run(END - w.clock.tick)
    return w


def _stands(w) -> dict:
    first, him = w.first_hull, players_person(w)
    back = [e.tick for e in first.log if e.kind == "boat.no_ship"]
    after = [e for e in first.log if back and e.tick > back[0] + 60]
    return {
        "gone": gone(first),
        "followed": str(w.followed) == str(first.id),
        "her boat found none": len(back),
        "hulls": sorted(w.hulls),
        "he is": (him.name, him.aboard, str(him.hull or ""), him.ashore_at) if him else None,
        "hers after": sorted({e.kind for e in after if e.kind in HERS}),
        "lines after": len(after),
        "tick": int(w.clock.tick),
    }


def test_she_goes_though_followed_and_nothing_of_her_own_is_done_after(monkeypatch):
    w = _ashore_when_she_sinks(monkeypatch)
    first, him = w.first_hull, players_person(w)
    assert _stands(w) == {
        "gone": True,
        "followed": True,
        "her boat found none": 1,
        "hulls": [str(first.id)],
        "he is": ("Captain Bowen", False, "", "quay"),
        "hers after": [],
        "lines after": 0,
        "tick": END,
    }
    assert first.ship.extra["foundered"] == SUNK
    assert w.submit("the ship").text == "The ship: The Amazon has gone down."
    (found,) = [e.text for e in first.log if e.kind == "boat.no_ship"]
    assert found == (
        "The launch found no Amazon: she has gone down. She pulled back, and lies at the quay "
        "at Falmouth."
    )
    aboard = w.submit("come aboard")
    assert aboard.kind == "order.rejected" and "The Amazon has gone down" in aboard.text
    people = w.submit("who is aboard").text
    assert people == "The people: Captain Bowen: ashore at Falmouth, on the quay."
    # the clock and the shore go on: he walks to the tavern, and is the player's person still
    moved = w.submit("go to the tavern")
    assert moved.kind == "person.moved", moved.text
    w.run(600)
    assert w.clock.tick == END + 600 and players_person(w) is him and him.ashore_at == "tavern"


@pytest.mark.parametrize("road", ROADS)
def test_the_roads_come_to_the_one_game_with_him_ashore(road, tmp_path, monkeypatch):
    w = _ashore_when_she_sinks(monkeypatch)
    want = _stands(w)
    assert want["gone"]
    log = [(e.tick, e.kind, e.text) for e in w.first_hull.log]
    copy, _report = _loaded(_saved(w), tmp_path, road)
    assert _stands(copy) == want
    assert [(e.tick, e.kind, e.text) for e in copy.first_hull.log] == log


def test_a_checkpoint_with_him_ashore_reads_back_the_same_and_plays_on(tmp_path, monkeypatch):
    from freesail.api.session import ship_factory
    from freesail.core import replay

    w = _ashore_when_she_sinks(monkeypatch)
    want = _stands(w)
    path = replay.save_to_file(w, tmp_path / "ashore.json")
    again, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    assert _stands(again) == want
    for game in (w, again):
        game.run(1800)
    assert _stands(again) == _stands(w) and again.clock.tick == END + 1800


def test_a_seated_director_goes_on_with_her_gone_and_followed_and_hears_her_bells(
    tmp_path, monkeypatch
):
    """The director's station is kept in her (carried fault 607): sampled by the clock before
    and after her end, its acts counted, and the half hours said in her log while it is there
    to hear them, as where another hull is followed. By both roads the same director's log."""
    from freesail.agents import Harness, SamplingPolicy
    from freesail.agents import director as D
    from freesail.agents.agent import DIRECTOR, SESSION_DIRECTOR, STATION_FACTORIES
    from freesail.agents.fake import director_above_the_game
    from tests.test_director import log_texts

    _founders(monkeypatch, at=SUNK)
    w = at_anchor_in(CARRICK_ROAD)
    D.set_brief(w, "quiet-passage", source="the test")
    prices = [f"port falmouth: price of tin {n}" for n in (121, 125, 130, 135)]
    st = STATION_FACTORIES[DIRECTOR](SamplingPolicy.in_lockstep(900), world=w)
    h = Harness(
        w,
        st,
        director_above_the_game(prices),
        session_kind=SESSION_DIRECTOR,
        save=lambda w, why: None,
    )
    h.model_name, h.door = "the fake director", "runner"
    h.start()
    assert w.submit("go ashore").kind != "order.rejected"
    w.run(END - w.clock.tick)
    first = w.first_hull
    assert gone(first) and str(w.followed) == str(first.id)
    d = _saved(w)
    made = [int(a["tick"]) for a in d["station_acts"] if "world_order" in a]
    assert len(made) == 4 and min(made) < SUNK < max(made), made
    assert D.budget_of(w).acts == 4 and not h.agent.released
    bells = [e.tick for e in first.log if e.kind == "clock.bell" and e.tick > SUNK + 60]
    assert len(bells) == 2, bells  # the two half hours between her end and the scene's
    for road in ROADS:
        copy, _report = _loaded(d, tmp_path, road)
        assert log_texts(copy) == log_texts(w), road
        assert gone(copy.first_hull) and D.budget_of(copy).acts == 4, road


# -- carried fault 690 (player B on d79acd3c0): her own work is done with from the second she
# founders, while she is kept still (he aboard her, or her boat not yet back) --------------------

HER_WORK = ("clock.bell", "crew.", "watch.", "nav.", "routine.", "report.")


def _her_work_since(hull, tick: int) -> list[tuple[int, str, str]]:
    return [
        (e.tick, e.kind, e.text) for e in hull.log if e.tick > tick and e.kind.startswith(HER_WORK)
    ]


def test_690_no_bell_is_struck_between_her_sinking_and_her_launch_coming_back(monkeypatch):
    """He is ashore, her launch pulling back to her: half an hour under the sea she struck her
    bell. Nothing of her own work is in her log after the second she founders; her launch's
    errand goes on, and finds no ship."""
    w = _ashore_when_she_sinks(monkeypatch)
    first = w.first_hull
    (back,) = [e.tick for e in first.log if e.kind == "boat.no_ship"]
    assert back - SUNK > 1500  # a bell's half hour and more lay between
    assert _her_work_since(first, SUNK) == []
    assert [e.kind for e in first.log if SUNK < e.tick <= back and e.kind.startswith("boat.")] == [
        "boat.no_ship",
        "boat.in",
    ]


def test_690_with_him_aboard_her_still_she_does_none_of_her_work(monkeypatch):
    """She founders under him and he stays aboard her an hour: she is kept (who is saved is not
    built), and struck her bells, called "Idlers up." and read "264 souls by the muster".
    Nothing of her work is in her log after the second she founders; `the ship` says she has
    gone down; and he takes to her launch as before, and then she goes."""
    from tests.test_crews import hove_to_world

    _founders(monkeypatch, at=200)
    w = hove_to_world()
    first, him = w.first_hull, players_person(w)
    w.run(3900 - w.clock.tick)
    assert first.ship.extra["foundered"] == 200 and not gone(first)
    assert str(him.hull) == str(first.id)
    assert _her_work_since(first, 200) == []
    assert w.submit("the ship").text == "The ship: The Amazon has gone down."
    assert w.submit("go to the boat").kind == "person.aboard"
    for words in ("out oars", "give way"):
        assert w.submit(words).kind != "order.rejected", words
    w.run(180)
    assert gone(first) and players_person(w) is him and str(him.hull) == str(w.own.id)


# -- the play reader on 0a8b98898, a must: a model waiting for a bell in a ship who has sunk and
# is kept was never woken: her bell is not struck, and the wait is ended by the bell's line. ----


def _seat_in_a_ship_sunk_and_kept(monkeypatch, station, until):
    """The player aboard her; she founders at 14:03:20 and is kept; a stand-in at `station`
    stands by `until` at every turn it is given (or only answers, where `until` is None)."""
    from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
    from tests.test_crews import hove_to_world

    _founders(monkeypatch, at=200)
    w = hove_to_world()
    turns: list[int] = []

    def act(last, _turns):
        if "tool_results" in last:
            return reply("")
        turns.append(int(w.clock.tick))
        assert len(turns) < 60, turns
        if until is None:  # (a note each turn: a station that never acts is paused in an hour)
            return reply("", call("journal", note=f"Note {len(turns)}."))
        return reply("", call("stand_by", until=until))

    policy = SamplingPolicy.in_lockstep(600, "urgent")
    h = Harness(w, station(policy, world=w), Fake([act], loop=True), save=lambda _w, _y: None)
    h.model_name, h.door = "the fake", "runner"
    h.start()
    w.run(11400)  # to 17:10: eight bells at 16:00 (tick 7200), two bells at 17:00 (tick 10800)
    assert w.first_hull.ship.extra["foundered"] == 200 and not gone(w.first_hull)
    assert not [e for e in w.log if e.kind == "clock.bell" and e.tick > 200]  # none is struck
    return h, turns


@pytest.mark.parametrize("seat", ["officer", "captain"])
@pytest.mark.parametrize("until, woken_at", [("eight bells", 7200), ("two bells", 10800)])
def test_690_a_seat_in_a_ship_sunk_and_kept_is_woken_at_its_bell(
    seat, until, woken_at, monkeypatch
):
    """Woken at the bell it waits for, as aboard a ship afloat, with no bell written in her log:
    the clock's half hour is given to the stand-by as a boat's is (carried fault 657's rule)."""
    from freesail.agents import agent as A

    h, turns = _seat_in_a_ship_sunk_and_kept(monkeypatch, getattr(A, seat), until)
    assert woken_at in turns, turns
    assert not h.agent.released


@pytest.mark.parametrize("seat", ["officer", "captain"])
def test_690_a_seat_in_a_ship_sunk_and_kept_is_sampled_at_its_own_times(seat, monkeypatch):
    """And at its own samples, every ten minutes here, to the end."""
    from freesail.agents import agent as A

    _h, turns = _seat_in_a_ship_sunk_and_kept(monkeypatch, getattr(A, seat), None)
    assert [t for t in turns if t > 201] == list(range(600, 11401, 600)), turns


@pytest.mark.parametrize("sunk", [False, True], ids=["afloat", "gone down"])
def test_690_a_ship_gone_down_does_not_swing_to_the_tide(sunk):
    """Player B on 0a8b98898, a should of this fault's own rule: an hour after she sank her log
    had "The cable slack at the turn; she swings to the ebb. Riding by the best bower". At
    anchor in Carrick Road through a turn of the tide: afloat she swings once and says so; gone
    down, nothing is said."""
    from freesail.world.water import WaterState

    w = at_anchor_in(CARRICK_ROAD)
    first = w.first_hull
    if sunk:
        with w.as_hull(first):
            first.water._founder(WaterState(), w.clock.tick)  # (her end by the test's hand)
    w.run(25200 - w.clock.tick)  # seven hours: the ebb makes at 22500
    swung = [e.text for e in first.log if e.kind == "ship.swung"]
    if sunk:
        assert swung == []
    else:
        assert len(swung) == 1 and "she swings to the ebb" in swung[0], swung
