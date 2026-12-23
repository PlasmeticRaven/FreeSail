"""Truth 7-998, carried fault 252: a save whose replay has not a ship it needs. The owner's save
of a xebec, written by another build, had an officer gone down into her launch; its replay had
parted hours before, there was no launch in it, and the load ended with a bare line. The loader
goes on without her, and says so."""

from __future__ import annotations

import json
from typing import Any

import pytest

from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents.agent import officer
from freesail.agents.fake import Fake, call
from freesail.agents.harness import Seating, seating
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_crews import hove_to_world

ANOTHER = {"name": "another", "rules": "0000aaaa1111bbbb"}
BRIG = (
    'ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth, intent: '
    "bound for Falmouth"
)
FORMS = ("this build's", "another's")


def _seated(hull: Any, station: Any, *does: Any) -> Harness:
    """A station whose model does one thing a turn, over and over."""
    turn = {"n": 0}

    def act(last: Any, turns: Any) -> Reply:
        if "tool_results" in last:
            return Reply()
        turn["n"] += 1
        return Reply(calls=(does[(turn["n"] - 1) % len(does)],))

    h = Harness(hull, station, Fake([act], loop=True))
    h.model_name, h.door = "the fake", "runner"
    h.start()
    return h


EVERY = SamplingPolicy.in_lockstep(60, "urgent")


@pytest.fixture(scope="module")
def in_the_launch() -> dict[str, Any]:
    """A frigate's launch manned, an officer in her with a model of his own."""
    w = hove_to_world()
    w.run(30)
    assert w.submit("go to the launch").kind != "order.rejected"
    boat = w.own
    assert boat.id == "the ship:launch"
    w.run(30)
    _seated(boat, officer(EVERY, world=boat), call("journal", note="In the launch."))
    w.run(120)
    return json.loads(json.dumps(w.save()))


@pytest.fixture(scope="module")
def aboard_a_brig() -> dict[str, Any]:
    """A brig made by an order of the world's, her mate a model with the deck who gives her
    orders, and one given her from outside."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    brig = w.vessels.find("X").crew
    h = _seated(brig, officer(EVERY, world=brig), call("submit_order", text="set the jib"))
    with w.as_hull(brig):
        w.submit(f"{brig.stations.holder('officer of the watch').name}, you have the deck")
    assert h.agent.deck
    w.run(100)
    with w.as_hull(brig):
        w.submit("take in the jib")
    w.submit("take in the jib")  # and the frigate's own, after it
    w.run(100)
    return json.loads(json.dumps(w.save()))


def _without(data: dict[str, Any], form: str, words: str) -> dict[str, Any]:
    """The save with the order that made the ship taken out of it, so that no replay has her."""
    d = json.loads(json.dumps(data))
    n = len(d["inputs"])
    at = next(
        i for i, e in enumerate(d["inputs"]) if words in (e.get("order"), e.get("world_order"))
    )
    # another in its place: what came after counts the inputs before it
    d["inputs"][at] = {"tick": d["inputs"][at]["tick"], "actor": "captain", "order": "say nothing"}
    assert len(d["inputs"]) == n
    d["world_orders"] = [o for o in d.get("world_orders") or [] if o.get("order") != words]
    if form == "another's":
        d["build"], d["builds"] = dict(ANOTHER), [dict(ANOTHER)]
    return d


def _loaded(d: dict[str, Any], tmp_path: Any, name: str = "game.json", **k: Any) -> Any:
    path = tmp_path / name
    path.write_text(json.dumps(d))
    return replay.load_report(path, ship_factory, **k)


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_a_game_whose_boat_is_not_there_goes_on_without_her(
    form, in_the_launch, tmp_path
):
    d = _without(in_the_launch, form, "go to the launch")
    w, report = _loaded(d, tmp_path)
    assert report.road == (replay.BY_TRANSCRIPT if form == "this build's" else replay.BY_ACTS)
    assert w.clock.tick == d["end_tick"] and set(w.hulls) == {"the ship"}
    said = [ln for ln in report.words if "was not there in the replay" in ln]
    assert len(said) == 1, report.words
    assert (
        "tick 60, the Amazon's launch was not there in the replay, and what was done aboard her "
        "from then is left out. The officer of the watch's station aboard her is left empty; it "
        "may be taken up aboard the Amazon."
    ) in said[0]
    assert not any("the the" in ln or "crewed as a ship of her own" in ln for ln in report.words)
    # and so it may: the game sails on, and the station is taken aboard the ship
    h = _seated(w, officer(EVERY, world=w), call("journal", note="Aboard her again."))
    w.run(70)
    assert any("Aboard her again." in e.text for e in h.journal.entries)
    # saved again, it loads again as the same game
    path = replay.save_to_file(w, tmp_path / "again.json", checkpoint=False)
    again, _report = replay.load_report(path, ship_factory)
    assert again.log.digest() == w.log.digest()


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_a_ship_not_there_has_her_orders_passed_over_and_counted(
    form, aboard_a_brig, tmp_path
):
    d = _without(aboard_a_brig, form, BRIG)
    hers = [
        e
        for e in [*d["station_acts"], *d["inputs"]]
        if e.get("ship") and "order" in e and e["tick"] >= 61
    ]
    assert len(hers) >= 3 and any(e in d["inputs"] for e in hers)
    w, report = _loaded(d, tmp_path)
    assert "X" not in str(w.vessels.find("X"))
    (said,) = [ln for ln in report.words if "was not there in the replay" in ln]
    assert "the X was not there in the replay" in said and f", {len(hers)} orders among it" in said
    assert "The officer of the watch's station aboard her is left empty" in said
    # what was the frigate's own after them is hers still, and in its place
    assert [e.get("order") for e in w.inputs] == [e.get("order") for e in d["inputs"]]
    mine = [e for e in w.log if e.kind.startswith("order.") and "jib" in e.text]
    assert mine, [e.line() for e in w.log][-8:]


def test_truth_7_998_where_nothing_parted_before_her_it_parts_there(in_the_launch, tmp_path):
    """A save from before the log's marks: no parting is known of but this one."""
    d = _without(in_the_launch, "another's", "go to the launch")
    for block in [d, *d["hulls"], *(d.get("hull_logs") or [])]:
        for key in ("log_marks", "log_ticks", "log_end"):
            block.pop(key, None)
    _w, report = _loaded(d, tmp_path)
    (said,) = [ln for ln in report.words if "was not there in the replay" in ln]
    assert said.startswith("Its replay parted from the game as it was played at "), report.words
    assert ", tick 60: the Amazon's launch was not there in the replay" in said
    assert said.endswith("From there the game is another from the same beginning.")


def test_truth_7_998_a_load_to_a_tick_before_she_was_wanted_is_whole(in_the_launch, tmp_path):
    d = _without(in_the_launch, "another's", "go to the launch")
    w, report = _loaded(d, tmp_path, until_tick=45)
    assert w.clock.tick == 45 and set(w.hulls) == {"the ship"}


def test_a_station_asked_for_aboard_a_ship_not_on_the_sea_is_refused_as_before():
    """The doors' own refusal, which this leaves as it was."""
    from freesail.world.crews import station_world

    with pytest.raises(ValueError, match="No ship named 'Nobody' is on the sea"):
        station_world(hove_to_world(), "Nobody")


# ---------------------------------------------------------------------------
# What is kept of her: the leavings, and what was passed over
# ---------------------------------------------------------------------------


def _leaves(w: Any, hull: Any, station: Any, who: str, final: bool) -> None:
    """A model that takes a station and leaves it by its own word."""
    h = Harness(
        hull, station, Fake([lambda last, turns: Reply(calls=(call("journal", note="Here."),))])
    )
    h.model_name, h.door = who, "mcp"
    h.start()
    w.run(5)
    h.door_act("leave", "I would rather not.", "the opt_out tool", final=final)


@pytest.fixture(scope="module")
def left_the_launch() -> dict[str, Any]:
    """The launch again: one model has left her station by its own word, and one for good."""
    w = hove_to_world()
    w.run(30)
    w.submit("go to the launch")
    boat = w.own
    w.run(10)
    _leaves(w, boat, officer(EVERY, world=boat), "one who left", final=False)
    boat.agents["officer of the watch"].reseat(
        Fake([Reply()], loop=True), identity="another", door="mcp"
    )
    w.run(5)
    boat.agents["officer of the watch"].door_act("leave", "Enough.", "the opt_out tool", final=True)
    w.run(20)
    for who, ok in (("one who left", True), ("another", False)):
        assert seating(w, "officer of the watch", who).ok is ok
    return json.loads(json.dumps(w.save()))


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_a_leaving_is_never_lost_with_the_ship_it_was_aboard(
    form, left_the_launch, tmp_path
):
    """The lead's reader's: whoever left for good is not seated again, and whoever left by its
    own word is asked first, though the station it left is aboard a ship the replay has not."""
    w, _report = _loaded(_without(left_the_launch, form, "go to the launch"), tmp_path)

    def held_to(game: Any, asked: str = "") -> None:
        barred = seating(game, "officer of the watch", "another")
        assert not barred.ok and "left this game for good" in barred.why and "Enough." in barred.why
        again = seating(game, "officer of the watch", "one who left")
        assert again.ok and again.ask_again is (not asked) and again.left.asked == asked
        assert "of the Amazon's launch" in again.left_at
        assert seating(game, "officer of the watch", "a stranger") == Seating(True)

    held_to(w)
    # by a save and its replay, and by its checkpoint
    for n, how in enumerate(("replay", "checkpoint", "replay")):
        path = replay.save_to_file(w, tmp_path / f"{n}.json", checkpoint=how == "checkpoint")
        w, report = replay.load_report(path, ship_factory)
        assert report.how == how, report.words
        held_to(w)
    # the answer to the question put again is kept beside the leaving, and through a load
    seating(w, "officer of the watch", "one who left").left_harness.door_act(
        "asked", "one who left", "a no"
    )
    held_to(w, "a no")
    path = replay.save_to_file(w, tmp_path / "asked.json", checkpoint=False)
    again, report = replay.load_report(path, ship_factory)
    held_to(again, "a no")
    assert again.log.digest() == w.log.digest(), report.words


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_what_was_passed_over_is_in_the_next_save(form, aboard_a_brig, tmp_path):
    """Nothing the save held is dropped by the load: her orders and her stations' acts are in
    the record where they were, and her stations' replies and journals beside it. The next load
    leaves them out again, and says nothing: the game it is held to never had her."""
    d = _without(aboard_a_brig, form, BRIG)
    hers = [a for a in d["station_acts"] if a.get("ship")]
    block = next(b for b in d["hulls"] if b["id"] == "ship-1")
    w, _report = _loaded(d, tmp_path)
    w.run(30)
    for n in range(2):
        path = replay.save_to_file(w, tmp_path / f"again{n}.json", checkpoint=False)
        saved = replay.load_file(path)
        assert [a for a in saved["station_acts"] if a.get("ship")] == hers
        assert [e for e in saved["inputs"] if e.get("ship")] == [
            e for e in d["inputs"] if e.get("ship")
        ]
        (kept,) = saved["left_out"]
        assert (
            kept["agents"] == block["agents"] and kept["agent_journals"] == block["agent_journals"]
        )
        assert not any(b["id"] == "ship-1" for b in saved["hulls"])
        again, report = replay.load_report(path, ship_factory)
        assert again.log.digest() == w.log.digest(), report.words
        assert not any("not there" in ln or "parted" in ln for ln in report.words), report.words
        w = again


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_a_boat_manned_after_the_load_is_not_passed_over(form, in_the_launch, tmp_path):
    """The launch manned at once in the game played on: she has the id of the one left out, and
    is her own ship, with her officer and what he does."""
    w, _report = _loaded(_without(in_the_launch, form, "go to the launch"), tmp_path)
    assert w.submit("go to the launch").kind != "order.rejected"
    boat = w.own
    assert boat.id == "the ship:launch"
    h = _seated(boat, officer(EVERY, world=boat), call("journal", note="In her in truth."))
    w.run(130)
    assert not h.agent.released
    path = replay.save_to_file(w, tmp_path / "again.json", checkpoint=False)
    again, report = replay.load_report(path, ship_factory)
    assert {i: x.log.digest() for i, x in again.hulls.items()} == {
        i: x.log.digest() for i, x in w.hulls.items()
    }, report.words
    notes = [
        e.text
        for e in again.hulls["the ship:launch"].agents["officer of the watch"].journal.entries
    ]
    assert any("In her in truth." in t for t in notes)
    assert not any("parted" in ln or "differ" in ln for ln in report.words), report.words


def test_truth_7_998_a_leaving_is_kept_whatever_else_the_replay_lost(left_the_launch, tmp_path):
    """Her ship there, and the station not: the leavings are still the record's."""
    d = json.loads(json.dumps(left_the_launch))
    for block in d["hulls"]:
        block["agents"] = []
    w, report = _loaded(d, tmp_path)
    assert report.road == replay.BY_TRANSCRIPT and not any(h.agents for h in w.hulls.values())
    assert not seating(w, "officer of the watch", "another").ok
    assert seating(w, "officer of the watch", "one who left").ask_again


def test_a_game_that_lost_nothing_keeps_nothing_beside_it(left_the_launch, tmp_path):
    w, _report = _loaded(left_the_launch, tmp_path)
    assert w.left_out is None and w.leavings_kept is None
    assert not {"left_out", "leavings_kept"} & set(w.save())


# ---------------------------------------------------------------------------
# What is said of her and to whom, and a ship let go of in play (the reader's findings)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_only_the_first_ships_own_boat_has_her_station_offered_aboard(
    form, aboard_a_brig, tmp_path
):
    """The X's officer's station is hers; the frigate's, of the same name, is another. (The
    launch's is offered aboard the frigate, as above.)"""
    _w, report = _loaded(_without(aboard_a_brig, form, BRIG), tmp_path)
    (said,) = [ln for ln in report.words if "was not there in the replay" in ln]
    assert said.endswith("The officer of the watch's station aboard her is left empty.")
    assert "taken up" not in said
    # nor with the player gone down into the launch, whose own watch nobody has
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    brig = w.vessels.find("X").crew
    _seated(brig, officer(EVERY, world=brig), call("journal", note="Aboard the X."))
    w.submit("go to the launch")
    w.run(70)
    assert w.own.id == "the ship:launch"
    d = _without(json.loads(json.dumps(w.save())), form, BRIG)
    w, report = _loaded(d, tmp_path)
    assert w.own.id == "the ship:launch"
    (said,) = [ln for ln in report.words if "was not there in the replay" in ln]
    assert said.endswith("The officer of the watch's station aboard her is left empty."), said


@pytest.fixture(scope="module")
def left_the_brig() -> dict[str, Any]:
    """The X's watch left by one model by its own word and by another for good."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    _leave_her(w, w.vessels.find("X").crew)
    return json.loads(json.dumps(w.save()))


def _leave_her(w: Any, hull: Any) -> None:
    _leaves(w, hull, officer(EVERY, world=hull), "one who left", final=False)
    h = hull.agents["officer of the watch"]
    h.reseat(Fake([Reply()], loop=True), identity="another", door="mcp")
    w.run(5)
    h.door_act("leave", "Enough.", "the opt_out tool", final=True)
    w.run(5)


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_no_station_reads_of_another_ships_leaving_by_the_question_put_again(
    form, left_the_brig, tmp_path
):
    """The X is not there, and whoever left her watch is asked again. The answer is in the
    record; our officer's log and samples have nothing of the X, her station or her models."""
    w, _report = _loaded(_without(left_the_brig, form, BRIG), tmp_path)
    given: list[str] = []

    def reads(last: Any, turns: Any) -> Reply:
        given.append(json.dumps(last, default=str))
        return (
            Reply()
            if "tool_results" in last
            else Reply(calls=(call("read_log", since_tick=0, count=200),))
        )

    h = Harness(w, officer(EVERY, world=w), Fake([reads], loop=True))
    h.model_name, h.door = "the fake", "runner"
    h.start()
    w.run(5)
    again = seating(w, "officer of the watch", "one who left")
    assert again.ask_again and again.left_at == "officer of the watch of the X"
    again.left_harness.door_act("asked", "one who left", "a yes")
    w.run(130)
    lines = [e for e in w.log if "one who left" in e.text]
    assert [e.kind for e in lines] == ["agent.asked_again_kept"]
    seen = " ".join(given)
    assert len(given) > 2 and "since_tick" in seen  # its samples, and what `read_log` gave it
    for word in ("one who left", "of the X", "put again", "asked_again"):
        assert word not in seen, word
    # nor by the tool as it stands now, asked for everything
    from freesail.agents.tools import read_log

    book = json.dumps(read_log(w, "officer of the watch", since_tick=0, count=1000), default=str)
    assert "lines" in book and "put again" not in book and "one who left" not in book
    # and it loads again as the same game, the answer kept
    path = replay.save_to_file(w, tmp_path / "again.json", checkpoint=False)
    got, report = replay.load_report(path, ship_factory)
    assert got.log.digest() == w.log.digest(), report.words
    assert seating(got, "officer of the watch", "one who left").left.asked == "a yes"


def _pulling_for_the_ship() -> tuple[Any, Any]:
    """The launch, whose watch two have left, on her way back to be hoisted in."""
    w = hove_to_world()
    w.run(30)
    w.submit("go to the launch")
    boat = w.own
    w.run(10)
    _leave_her(w, boat)
    w.submit("steer north-west")
    w.submit("give way")
    w.run(60)
    w.submit("come alongside")
    return w, boat


def test_truth_7_998_a_leaving_is_not_lost_in_play_with_a_ship_done_with(tmp_path):
    """The launch pulled for the ship and hoisted in, after one left her for good: the bar holds
    from then, and through a load by the checkpoint and by both replays."""
    w, boat = _pulling_for_the_ship()
    assert boat.id in w.hulls and w.leavings_kept is None
    for _ in range(600):
        w.run(1)
        if boat.id not in w.hulls:
            break
    assert set(w.hulls) == {"the ship"}

    def held_to(game: Any) -> None:
        barred = seating(game, "officer of the watch", "another")
        assert not barred.ok, "seated again"
        assert "at the officer of the watch of the Amazon's launch's station" in barred.why
        assert seating(game, "officer of the watch", "one who left").ask_again
        assert seating(game, "officer of the watch", "a stranger") == Seating(True)
        assert [k["leaving"]["identity"] for k in game.leavings_kept] == ["one who left", "another"]

    held_to(w)
    path = replay.save_to_file(w, tmp_path / "game.json", checkpoint=True)
    got, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint"
    held_to(got)
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        held_to(replay.replay(json.loads(json.dumps(w.save())), ship_factory, road=road))


def test_truth_7_998_a_ship_put_back_by_the_guard_has_her_leavings_once(monkeypatch):
    """The second that lets her go breaks: she is there again, and what she left with her."""
    from freesail.agents.harness import harnesses_of, leavings_on
    from freesail.core.world import World

    w, boat = _pulling_for_the_ship()
    whole = World._second

    def breaks(self: Any) -> None:
        whole(self)
        if boat.id not in w.hulls:
            assert len(w.leavings_kept) == 2
            raise ValueError("a fault of the test's")

    monkeypatch.setattr(World, "_second", breaks)
    with pytest.raises(ValueError, match="a fault of the test's"):
        w.run(600)
    assert w.fault is not None and boat.id in w.hulls
    assert w.leavings_kept is None
    left = [x.identity for _hull, h in harnesses_of(w) for x in leavings_on(h)]
    assert left == ["one who left", "another"]
    assert not seating(w, "officer of the watch", "another").ok


def test_a_visitors_kept_leaving_names_each_ship_once():
    """Our officer gone down into the launch, who left for good there."""
    from freesail.core import left_out

    key = "officer of the watch, of the amazon, aboard the the amazon's launch"
    assert (
        left_out._station_said(key, "the Amazon's launch", ["the Amazon's launch", "Amazon"])
        == "officer of the watch of the Amazon"
    )
    assert left_out._station_said("captain", "the Amazon's launch", []) == (
        "captain of the Amazon's launch"
    )
    assert left_out._station_said("captain", "", []) == "captain"
