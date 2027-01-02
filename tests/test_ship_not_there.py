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
from freesail.agents.journal import person_journal
from freesail.agents.remote import make_station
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
    """A save from before the log's marks, and before it said which ship the player went into: no
    parting is known of but this one."""
    d = _without(in_the_launch, "another's", "go to the launch")
    assert [m["ship"] for m in d.pop("his_moves")] == ["the ship:launch"]
    for block in [d, *d["hulls"], *(d.get("hull_logs") or [])]:
        for key in ("log_marks", "log_ticks", "log_end"):
            block.pop(key, None)
    _w, report = _loaded(d, tmp_path)
    (said,) = [ln for ln in report.words if "was not there in the replay" in ln]
    assert said.startswith("Its replay parted from the game as it was played at "), report.words
    assert ", tick 60: the Amazon's launch was not there in the replay" in said
    assert said.endswith("From there the game is another from the same beginning.")


def test_truth_7_998_a_save_that_has_him_in_her_parts_where_he_went_into_her(
    in_the_launch, tmp_path
):
    """The save's record of his moves shows it sooner than anything done aboard her; and says of a
    boat that is not there nothing that is true only of a ship that is."""
    d = _without(in_the_launch, "another's", "go to the launch")
    w, report = _loaded(d, tmp_path)
    (said,) = [ln for ln in report.words if "you were aboard the Amazon's launch" in ln]
    assert "tick 30" in said and "who is not there in the replay" in said
    assert "given to the ship you are in instead" in said and "handed over where" not in said
    assert w.followed == "the ship"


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
    assert w.left_out is None and w.leavings_kept is None and w.ships_gone is None
    assert not {"left_out", "leavings_kept", "ships_gone"} & set(w.save())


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
            assert [g["name"] for g in w.ships_gone] == ["the Amazon's launch"]
            raise ValueError("a fault of the test's")

    monkeypatch.setattr(World, "_second", breaks)
    with pytest.raises(ValueError, match="a fault of the test's"):
        w.run(600)
    assert w.fault is not None and boat.id in w.hulls
    assert w.leavings_kept is None and w.ships_gone is None
    left = [x.identity for _hull, h in harnesses_of(w) for x in leavings_on(h)]
    assert left == ["one who left", "another"]
    assert not seating(w, "officer of the watch", "another").ok


def test_a_visitors_kept_leaving_names_each_ship_once():
    """Our officer gone down into the launch, who left for good there."""
    from freesail.core import left_out

    key = "officer of the watch, of the amazon, aboard the the amazon's launch"
    assert (
        left_out.station_and_ship(key, "the Amazon's launch", ["the Amazon's launch", "Amazon"])
        == "officer of the watch of the Amazon"
    )
    assert left_out.station_and_ship("captain", "the Amazon's launch", []) == (
        "captain of the Amazon's launch"
    )
    assert left_out.station_and_ship("captain", "", []) == "captain"


# ---------------------------------------------------------------------------
# A model whose ship is gone before it leaves (the guard's reader's must)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("final", [True, False], ids=["for good", "by its own word"])
@pytest.mark.parametrize("held", ["aboard still", "stood down aboard her"])
def test_truth_7_998_a_leaving_after_the_ship_is_gone_is_held_to(held, final, tmp_path):
    """By the game's own door: a model at the launch's watch, the launch hoisted in, and only
    then the model leaves. It is refused our own watch if it left for good, and asked first if it
    did not: in play, from the checkpoint, and by both replays."""
    from tests.test_agent_api import WEIGHTS, At, Game

    g = Game(tmp_path, world=hove_to_world())
    w = g.world
    w.run(30)
    w.submit("go to the launch")
    boat = w.own
    w.run(10)
    at = At(g, "officer of the watch")  # the player is in her, and she is the ship followed
    assert at.asked.status_code == 200, at.asked.text
    assert at.yes_and_the_drill()["phase"] == "station"
    h = boat.agents["officer of the watch"]
    at.reply("", ("stand_by", {"until": "eight bells"}))
    if held == "stood down aboard her":
        h.door_act("stand_down", "the watch is over", "the captain")
        assert h.agent.released
    w.submit("steer north-west")
    w.submit("give way")
    w.run(60)
    w.submit("come alongside")
    for _ in range(600):
        w.run(1)
        if boat.id not in w.hulls:
            break
    # (held aboard still, it is stood down by the world as she is hoisted in: carried fault 687,
    # the owner's word of 2 January 2027; before that it was left at its station in a hull out
    # of the game, and this line read `h.agent.released is (held != "aboard still")`)
    assert set(w.hulls) == {"the ship"} and h.agent.released
    w.run(5)
    said = at.reply("", ("opt_out", {"final": final, "reason": "Enough."}))
    assert "Enough" in json.dumps(said) or "own withdrawal" in json.dumps(said), said
    kept = [k["leaving"] for k in w.leavings_kept]
    assert (kept[-1]["identity"], kept[-1]["final"]) == (WEIGHTS, final)

    def held_to(game: Any) -> None:
        rule = seating(game, "officer of the watch", WEIGHTS)
        assert rule.ok is not final and rule.ask_again is not final
        assert "of the Amazon's launch" in rule.left_at

    held_to(w)
    asked = At(g, "officer of the watch")
    if final:
        assert asked.asked.status_code == 409, asked.asked.text
        assert "left this game for good" in asked.asked.text
        assert "officer of the watch" not in w.agents
    else:
        # not seated unasked, though its yes is on record: the question first, and why
        assert asked.asked.json()["phase"] == "consent"
        assert "left this game by its own word" in asked.asked.text
    path = replay.save_to_file(w, tmp_path / "game.json", checkpoint=True)
    got, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    held_to(got)
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        held_to(replay.replay(json.loads(json.dumps(w.save())), ship_factory, road=road))


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_what_is_done_after_the_ship_is_gone_is_not_called_a_parting(form, tmp_path):
    """The launch hoisted in, and her officer speaks and leaves after it: the replay had her as
    long as the game did, and is the game played. (Our own watch is held as well, so that another
    build's save is replayed by the acts.)"""
    w = hove_to_world()
    w.run(20)
    _seated(w, officer(EVERY, world=w), call("journal", note="Aboard."))
    w.run(10)
    w.submit("go to the launch")
    boat = w.own
    w.run(10)
    h = _seated(boat, officer(EVERY, world=boat), call("journal", note="In her."))
    w.submit("steer north-west")
    w.submit("give way")
    w.run(60)
    w.submit("come alongside")
    for _ in range(600):
        w.run(1)
        if boat.id not in w.hulls:
            break
    h.model_name = "another"
    w.run(5)
    # (stood down by the world as she was hoisted in, carried fault 687: its leaving is one
    # said at a station already released, as the desk makes it; before that it was `"leave"`,
    # of a station still held in the hull that was gone)
    assert h.agent.released
    h.door_act("left_after", "Enough.", "the opt_out tool", final=True)
    w.run(20)
    d = json.loads(json.dumps(w.save()))
    assert any(
        a.get("ship") and "state" in a and a["tick"] >= w.clock.tick - 20 for a in w.station_acts
    )
    if form == "another's":
        d["build"], d["builds"] = dict(ANOTHER), [dict(ANOTHER)]
    got, report = _loaded(d, tmp_path)
    assert report.road == (replay.BY_TRANSCRIPT if form == "this build's" else replay.BY_ACTS)
    assert got.log.digest() == w.log.digest()
    assert not any("parted" in ln or "not there" in ln for ln in report.words), report.words
    assert got.left_out is None and not seating(got, "captain", "another").ok


@pytest.fixture(scope="module")
def followed() -> dict[str, Any]:
    """The X followed by the player, who gives her two orders from the prompt, naming no ship;
    then an order to the frigate by her own handle."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    w.follow("X")
    assert w.submit("take in the jib").kind != "order.rejected"
    w.run(20)
    w.submit("set the jib")
    with w.as_hull(w.first_hull):
        w.submit("set the spanker")
    w.run(30)
    return json.loads(json.dumps(w.save()))


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_a_ship_the_player_followed_and_who_is_not_there(form, followed, tmp_path):
    """The load goes on, and says so. The orders the player gave her are hers and are not carried
    out aboard the frigate; the frigate's own are. And so again when it is saved and loaded, with
    what the player has ordered since."""
    d = _without(followed, form, BRIG)
    w, report = _loaded(d, tmp_path)
    assert w.clock.tick == d["end_tick"] and w.followed == "the ship"
    (said,) = [ln for ln in report.words if "was not there in the replay" in ln]
    assert "the X was not there in the replay" in said and ", 2 orders among it" in said
    assert said.endswith("You were following her, and are following the Amazon now."), said
    orders = [e.text for e in w.log if e.kind.startswith("order.")]
    assert any("spanker" in t for t in orders) and not any("jib" in t for t in orders), orders
    assert [e.get("order") for e in w.inputs] == [e.get("order") for e in d["inputs"]]
    w.submit("set the flying jib")
    w.run(10)
    for n in range(2):
        path = replay.save_to_file(w, tmp_path / f"again{n}.json", checkpoint=False)
        again, report = replay.load_report(path, ship_factory)
        assert again.log.digest() == w.log.digest(), report.words
        assert not any("not there" in ln or "parted" in ln for ln in report.words), report.words
        assert any("flying jib" in e.text for e in again.log)
        w = again


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_an_observers_view_goes_on_where_the_ship_followed_is_not_there(form, tmp_path):
    """A world with no ship of the player's: one followed, let go, and the view moved."""
    from tests.test_observer import observed_world

    w, _file = observed_world()
    w.world_order(BRIG)
    w.run(61)
    w.follow("X")
    w.submit("take in the jib")
    w.run(10)
    w.follow("nobody")
    w.look_at("49 40 N 5 20 W")
    w.run(10)
    got, report = _loaded(_without(json.loads(json.dumps(w.save())), form, BRIG), tmp_path)
    assert got.clock.tick == w.clock.tick and got.followed is None
    assert got.view_words == w.view_words
    assert any("the X was not there" in ln for ln in report.words), report.words
    assert not any("You were following her" in ln for ln in report.words)


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_a_ship_with_a_missing_ships_number_is_not_given_her_stations(form, tmp_path):
    """Two brigs made, and the replay has only the second: she has the first's number. Neither
    has the other's station, nor her orders, nor her leaving."""
    other = BRIG.replace('"X"', '"Y"').replace("5 29 W", "5 27 W")
    w = hove_to_world()
    w.world_order(BRIG)
    w.world_order(other)
    w.run(61)
    first, second = w.vessels.find("X").crew, w.vessels.find("Y")
    assert (first.id, second.id) == ("ship-1", "ship-2")
    _leaves(w, first, officer(EVERY, world=first), "one who left", final=True)
    with w.as_hull(first):
        w.submit("set the jib")
    w.run(20)
    d = _without(json.loads(json.dumps(w.save())), form, BRIG)
    w, report = _loaded(d, tmp_path)
    here = w.vessels.find("Y")
    assert here.id == "ship-1" and w.vessels.find("X") is None
    assert not (here.crew and here.crew.agents), "the X's officer aboard the Y"
    assert not (here.crew and any("jib" in e.text for e in here.crew.log))
    assert any("the X was not there in the replay" in ln for ln in report.words), report.words
    rule = seating(w, "captain", "one who left")
    assert not rule.ok and rule.left_at == "officer of the watch of the X"


def test_an_answer_given_after_the_ship_is_gone_is_kept():
    """The question put again while the launch is out, and answered when she is in."""
    w, boat = _pulling_for_the_ship()
    rule = seating(w, "officer of the watch", "one who left")
    assert rule.ask_again
    for _ in range(600):
        w.run(1)
        if boat.id not in w.hulls:
            break
    rule.left_harness.door_act("asked", "one who left", "a no")
    after = seating(w, "officer of the watch", "one who left")
    assert not after.ask_again and after.left.asked == "a no"


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_a_ship_with_a_missing_ships_number_is_played_on(form, tmp_path):
    """The Y in the X's number, as above: a model leaves her watch for good and another takes
    it. Saved and loaded again, she is the ship she was, with her officer and what he did."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.world_order(BRIG.replace('"X"', '"Y"').replace("5 29 W", "5 27 W"))
    w.run(61)
    first = w.vessels.find("X").crew
    _leaves(w, first, officer(EVERY, world=first), "one who left", final=True)
    d = _without(json.loads(json.dumps(w.save())), form, BRIG)
    w, _report = _loaded(d, tmp_path)
    w.run(70)
    from freesail.world.crews import station_world

    her = station_world(w, "Y")[1]
    assert her.id == "ship-1"
    _leaves(w, her, officer(EVERY, world=her), "another who left", final=True)
    h = her.agents["officer of the watch"]
    h.reseat(
        Fake(
            [
                lambda last, turns: (
                    Reply()
                    if "tool_results" in last
                    else Reply(calls=(call("journal", note="Aboard the Y."),))
                )
            ],
            loop=True,
        ),
        identity="the fake",
        door="runner",
    )
    with w.as_hull(her):
        w.submit("take in the jib")
    w.run(130)
    assert not h.agent.released
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        saved = json.loads(json.dumps(w.save()))
        if road == replay.BY_ACTS or form == "another's":
            saved["build"], saved["builds"] = dict(ANOTHER), [dict(ANOTHER)]
        got, report = _loaded(saved, tmp_path, "again.json")
        assert report.road == (road if form == "this build's" else replay.BY_ACTS)
        assert not any("not there" in ln or "parted" in ln for ln in report.words), report.words
        assert {i: x.log.digest() for i, x in got.hulls.items()} == {
            i: x.log.digest() for i, x in w.hulls.items()
        }
        kept = got.hulls["ship-1"].agents["officer of the watch"]
        assert not kept.agent.released and kept.model_name == "the fake"
        assert any("Aboard the Y." in e.text for e in kept.journal.entries)
        for who, ship in (("one who left", "X"), ("another who left", "Y")):
            rule = seating(got, "captain", who)
            assert not rule.ok and rule.left_at.startswith("officer of the watch of ")
            assert rule.left_at.endswith(ship), rule.left_at


@pytest.mark.parametrize("ship", ["the launch", "the X"])
def test_truth_7_998_a_final_no_at_the_question_is_held_to_whoever_is_followed(ship, tmp_path):
    """Carried fault 281. A model leaves for good at the consent question while a ship is
    followed; she is hoisted in, or let go of. By the game's own door it is refused still, at the
    owner's ask-again too; in play, by the checkpoint and by both replays."""
    from tests.test_agent_api import WEIGHTS, At, Game

    g = Game(tmp_path, world=hove_to_world())
    w = g.world
    if ship == "the X":
        w.world_order(BRIG)
        w.run(61)
        w.follow("X")
    else:
        w.run(30)
        w.submit("go to the launch")
        w.run(10)
        w.submit("steer north-west")
        w.submit("give way")
        w.run(60)
    at = At(g, "officer of the watch")
    assert at.asked.json()["phase"] == "consent"
    at.reply("", ("opt_out", {"final": True, "reason": "Not this game."}))
    if ship == "the X":
        w.follow("the ship")
    else:
        w.submit("come alongside")
        for _ in range(600):
            w.run(1)
            if len(w.hulls) == 1:
                break
        assert set(w.hulls) == {"the ship"}
    assert w.followed == "the ship"
    for asking in ({}, {"ask_again": True}):
        r = At(g, "officer of the watch", **asking).asked
        assert r.status_code == 409 and "left for good at the consent question" in r.text, r.text
    path = replay.save_to_file(w, tmp_path / "game.json", checkpoint=True)
    got, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    games = [got]
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        games.append(replay.replay(json.loads(json.dumps(w.save())), ship_factory, road=road))
    for game in games:
        rule = seating(game, "captain", WEIGHTS)
        assert not rule.ok and "left for good at the consent question" in rule.why
        assert seating(game, "captain", "a stranger") == Seating(True)


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_a_final_no_is_not_left_out_with_a_missing_ship(form, tmp_path):
    """The X followed when the no was given at the question, and not there in the replay: her
    orders are left out, and the no is not. And so when that game is saved and loaded again."""
    from freesail.agents.harness import record_final_at_consent

    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    w.follow("X")
    w.submit("take in the jib")
    record_final_at_consent(w, "captain", "one who said no", "the opt_out tool", "Not this game.")
    w.run(10)
    got, report = _loaded(_without(json.loads(json.dumps(w.save())), form, BRIG), tmp_path)
    assert any("the X was not there in the replay" in ln for ln in report.words), report.words
    assert not any("jib" in e.text for e in got.log if e.kind.startswith("order."))
    for n in range(2):
        rule = seating(got, "officer of the watch", "one who said no")
        assert not rule.ok and "left for good at the consent question" in rule.why
        path = replay.save_to_file(got, tmp_path / f"again{n}.json", checkpoint=n == 1)
        got, _report = replay.load_report(path, ship_factory)
    assert not seating(got, "captain", "one who said no").ok


def test_truth_7_998_a_no_kept_on_the_game_is_kept_where_the_replay_has_the_ship(tmp_path):
    """The X let go by hand, so that a replay has her still. The question was put again, and
    answered no, after she was gone: her station in the replay has the leaving and not the answer,
    which is kept beside it, by whatever road the game is loaded and however often."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    vessel = w.vessels.find("X")
    _leave_her(w, vessel.crew)
    vessel.done = True
    w.run(61)
    assert set(w.hulls) == {"the ship"}
    seating(w, "captain", "one who left").left_harness.door_act("asked", "one who left", "a no")
    got = w
    for road in (replay.BY_ACTS, replay.BY_ACTS, replay.BY_TRANSCRIPT, replay.BY_ACTS):
        got = replay.replay(json.loads(json.dumps(got.save())), ship_factory, road=road)
        assert "ship-1" in got.hulls
        rule = seating(got, "captain", "one who left")
        assert not rule.ask_again and rule.left.asked == "a no", road


def _hoisted_in(w: Any, boat: Any) -> None:
    w.submit("steer north-west")
    w.submit("give way")
    w.run(60)
    w.submit("come alongside")
    for _ in range(600):
        w.run(1)
        if boat.id not in w.hulls:
            break
    assert set(w.hulls) == {"the ship"}


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_a_second_trip_not_there_is_said_and_kept(form, tmp_path):
    """The journals' reader's: the launch manned, hoisted in, and manned again with another
    officer; the replay has the first trip and not the second. It is said of her, and what the
    second did is in the next save, his replies and his journal with it."""
    w = hove_to_world()
    w.run(20)
    _seated(w, officer(EVERY, world=w), call("journal", note="Aboard."))
    w.submit("go to the launch")
    boat = w.own
    w.run(10)
    _seated(boat, officer(EVERY, world=boat), call("journal", note="The first trip."))
    _hoisted_in(w, boat)
    for _ in range(40):  # she is hove to again before a boat is hoisted out
        if w.submit("go to the launch").kind != "order.rejected":
            break
        w.run(30)
    boat = w.own
    assert boat.id == "the ship:launch"
    w.run(10)
    _seated(boat, officer(EVERY, world=boat), call("journal", note="The second trip."))
    w.run(130)
    d = json.loads(json.dumps(w.save()))
    at = max(i for i, e in enumerate(d["inputs"]) if e.get("order") == "go to the launch")
    d["inputs"][at] |= {"order": "say nothing"}
    if form == "another's":
        d["build"], d["builds"] = dict(ANOTHER), [dict(ANOTHER)]
    got, report = _loaded(d, tmp_path)
    assert report.road == (replay.BY_TRANSCRIPT if form == "this build's" else replay.BY_ACTS)
    (said,) = [ln for ln in report.words if "was not there in the replay" in ln]
    assert "The officer of the watch's station aboard her is left empty" in said
    (kept,) = got.save()["left_out"]
    assert "The second trip." in json.dumps(kept["agent_journals"])
    assert kept["agents"][0]["transcript"]


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_a_number_handed_on_twice_puts_no_ship_in_anothers_place(form, tmp_path):
    """The journals' reader's: X, Y and Z made. The first load has no X, and Y her number; it is
    played on aboard Y; and the next has no Y either, and Z has it. Nothing of Y's is put aboard
    Z, it is Y who is said not to be there, and both are kept."""
    w = hove_to_world()
    other = {n: BRIG.replace('"X"', f'"{n}"').replace("5 29 W", at) for n, at in OTHERS.items()}
    w.world_order(BRIG)
    for words in other.values():
        w.world_order(words)
    w.run(61)
    first = w.vessels.find("X").crew
    _leaves(w, first, officer(EVERY, world=first), "one who left", final=True)
    w, _report = _loaded(_without(json.loads(json.dumps(w.save())), form, BRIG), tmp_path)
    from freesail.world.crews import station_world

    her = station_world(w, "Y")[1]
    assert her.id == "ship-1"
    _seated(her, officer(EVERY, world=her), call("journal", note="Aboard the Y."))
    w.run(130)
    d = _without(json.loads(json.dumps(w.save())), form, other["Y"])
    got, report = _loaded(d, tmp_path, "again.json")
    third = got.vessels.find("Z")
    assert third.id == "ship-1" and got.vessels.find("Y") is None
    assert not (third.crew and third.crew.agents), "the Y's officer aboard the Z"
    assert not (third.crew and third.crew.__dict__.get("agent_journals"))
    (said,) = [ln for ln in report.words if "not there in the replay" in ln]
    assert "the Y was not there in the replay" in said and "the X" not in said, said
    assert [b["name"] for b in got.left_out if b["id"] == "ship-1"] == ["X", "Y"]
    assert "Aboard the Y." in json.dumps(got.left_out)


OTHERS = {"Y": "5 27 W", "Z": "5 25 W"}


@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize(
    ("to", "orders", "following"),
    [(100, "", False), (150, ", 1 order among it", True), (200, ", 1 order among it", False)]
    + [(None, ", 2 orders among it", True)],
)
def test_truth_7_998_what_is_said_is_of_the_game_handed_over(to, orders, following, form, tmp_path):
    """The journals' reader's: the X followed at 121, the Amazon at 181, and the X again at 241,
    an order to her each time. A load to a tick tells the player of what had come about by it."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(121)
    w.follow("X")
    w.submit("take in the jib")
    w.run(60)
    w.follow("the ship")
    w.run(60)
    w.follow("X")
    w.submit("set the jib")
    w.run(20)
    d = _without(json.loads(json.dumps(w.save())), form, BRIG)
    _w, report = _loaded(d, tmp_path, until_tick=to)
    said = [ln for ln in report.words if "was not there in the replay" in ln]
    if to == 100 and not said:
        return  # nothing of her had come about, and nothing need be said
    assert len(said) == 1 and ("You were following her" in said[0]) is following, said
    assert (orders in said[0]) if orders else ("among it" not in said[0]), said


@pytest.mark.parametrize("form", FORMS)
def test_truth_7_998_the_players_own_orders_from_a_missing_launch_are_not_said_left_out(
    form, tmp_path
):
    """The save does not say that he was in her (carried fault 279), and they go to the ship."""
    w = hove_to_world()
    w.run(30)
    w.submit("go to the launch")
    boat = w.own
    w.run(10)
    _seated(boat, officer(EVERY, world=boat), call("journal", note="In the launch."))
    w.submit("steer north-west")
    w.run(70)
    d = _without(json.loads(json.dumps(w.save())), form, "go to the launch")
    got, report = _loaded(d, tmp_path)
    (said,) = [ln for ln in report.words if "was not there in the replay" in ln]
    assert (
        "what was done aboard her from then is left out, but for any order you gave from her "
        "yourself, which was given to the Amazon instead. The officer of the watch's station"
    ) in said
    assert any("steer north-west" in e.text for e in got.log)


def test_orders_to_another_ship_followed_are_not_said_to_be_from_the_launch(tmp_path):
    """The journals' reader's Y1: the launch manned, the X followed and an order given her."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    w.submit("go to the launch")
    boat = w.own
    _seated(boat, officer(EVERY, world=boat), call("journal", note="In the launch."))
    w.follow("X")
    w.submit("take in the jib")
    w.run(70)
    d = _without(json.loads(json.dumps(w.save())), "this build's", "go to the launch")
    _w, report = _loaded(d, tmp_path)
    (said,) = [ln for ln in report.words if "was not there in the replay" in ln]
    assert "the Amazon's launch" in said and "any order you gave" not in said, said


def test_the_games_first_ship_is_herself_whatever_a_build_calls_her(tmp_path):
    """The journals' reader's: her name in the save another, and nothing of hers is left out."""
    w = hove_to_world()
    w.world_order(BRIG)
    w.run(61)
    w.follow("X")
    w.follow("the ship")
    w.submit("set the spanker")
    w.run(10)
    d = json.loads(json.dumps(w.save()))
    line = [e["line"] for e in d["inputs"] if "line" in e][-1]
    assert line["data"]["name"] == "Amazon"
    line["data"]["name"] = "Another Name"
    got, report = _loaded(d, tmp_path)
    assert not any("not there in the replay" in ln for ln in report.words), report.words
    assert any("spanker" in e.text for e in got.log if e.kind.startswith("order."))


def _made(w: Any, *names: str) -> list[str]:
    """Brigs made one after another, and the words that made them."""
    said = [BRIG.replace('"X"', f'"{n}"').replace("5 29 W", f"5 {29 - 2 * i} W") for i, n in names]
    for words in said:
        w.world_order(words)
    w.run(61)
    return said


def _done_with(w: Any, name: str) -> None:
    w.vessels.find(name).done = True
    w.run(61)
    assert w.vessels.find(name) is None or w.vessels.find(name).done


def _by_acts(d: dict[str, Any], written: bool = True) -> dict[str, Any]:
    """Another build's; and (not `written`) from before ships done with were written down."""
    d = d | {"build": dict(ANOTHER), "builds": [dict(ANOTHER)]}
    if not written:
        d.pop("ships_gone", None)
    return d


WRITTEN = pytest.mark.parametrize("written", [True, False], ids=["written down", "as before"])


def _held_aboard_others(w: Any) -> list[str]:
    return [
        f"{name} of the {hull.ship.name}"
        for hull in w.hulls.values()
        if hull is not w.first_hull
        for name, h in hull.agents.items()
        if not h.agent.released
    ]


@WRITTEN
def test_truth_7_998_an_officer_of_a_ship_gone_before_the_save_is_put_aboard_no_other(
    written, tmp_path
):
    """The readers': the X, with an officer, done with by the time of the save; and the replay
    has not made her, and the Y has her number. By the acts he was at the Y's watch."""
    w = hove_to_world()
    _seated(w, officer(EVERY, world=w), call("journal", note="At home."))
    first, _second = _made(w, *enumerate(("X", "Y")))
    x = w.vessels.find("X").crew
    _leaves(w, x, officer(EVERY, world=x), "one who left", final=True)
    x.agents["officer of the watch"].reseat(
        Fake([Reply()], loop=True), identity="the X's officer", door="runner"
    )
    w.run(70)
    _done_with(w, "X")
    saved = _without(json.loads(json.dumps(w.save())), "this build's", first)
    assert [(g["id"], g["name"]) for g in saved["ships_gone"]] == [("ship-1", "X")]
    by_transcripts, _report = _loaded(saved, tmp_path, "own.json")
    assert _held_aboard_others(by_transcripts) == []
    assert not seating(by_transcripts, "captain", "one who left").ok
    got, report = _loaded(_by_acts(saved, written), tmp_path)
    assert report.road == replay.BY_ACTS and got.vessels.find("Y").id == "ship-1"
    for n in range(3):
        assert _held_aboard_others(got) == []
        rule = seating(got, "captain", "one who left")
        assert not rule.ok
        assert rule.left_at == "officer of the watch of the X"
        assert not got.agents["officer of the watch"].agent.released  # our own is at his post
        said = [ln for ln in report.words if "was not there in the replay" in ln]
        assert len(said) == (1 if n == 0 else 0), report.words
        if n == 0:
            assert ("the X was" if written else "a ship of the save was") in said[0]
            assert "The officer of the watch's station aboard her is left empty" in said[0]
            assert [b.get("name") for b in got.left_out] == ["X" if written else None]
        got, report = _loaded(_by_acts(json.loads(json.dumps(got.save()))), tmp_path, f"{n}.json")


@WRITTEN
def test_truth_7_998_a_number_handed_on_twice_and_its_ship_gone_before_the_save(written, tmp_path):
    """X, Y and Z: the first load has no X and the Y her number; played on aboard the Y, who is
    done with; and the next has no Y, and the Z has it. The Z's name is another number's."""
    w = hove_to_world()
    _seated(w, officer(EVERY, world=w), call("journal", note="At home."))
    x, y, _z = _made(w, *enumerate(("X", "Y", "Z")))
    hull = w.vessels.find("X").crew
    _leaves(w, hull, officer(EVERY, world=hull), "one who left", final=True)
    w, _report = _loaded(_without(json.loads(json.dumps(w.save())), "this build's", x), tmp_path)
    from freesail.world.crews import station_world

    her = station_world(w, "Y")[1]
    assert her.id == "ship-1"
    _seated(her, officer(EVERY, world=her), call("journal", note="Aboard the Y."))
    w.run(70)
    _done_with(w, "Y")
    saved = _without(json.loads(json.dumps(w.save())), "this build's", y)
    by_transcripts, _report = _loaded(saved, tmp_path, "own.json")
    assert _held_aboard_others(by_transcripts) == []
    got, report = _loaded(_by_acts(saved, written), tmp_path, "again.json")
    assert got.vessels.find("Z").id == "ship-1"
    who = "the Y" if written else "a ship of the save"
    assert any(f"{who} was not there" in ln for ln in report.words), report.words
    for game in (by_transcripts, got):
        assert _held_aboard_others(game) == []
        rule = seating(game, "captain", "one who left")  # who left the X, and not the Y
        assert not rule.ok and rule.left_at == "officer of the watch of the X"


def _both_gone(left: bool = False) -> dict[str, Any]:
    """Another build's save, from before ships done with were written down: the X had an officer
    (who may have `left` the game for good before she went), and she and the Y are both done with.
    The replay makes no X, and the Y has her number."""
    w = hove_to_world()
    _seated(w, officer(EVERY, world=w), call("journal", note="At home."))
    first, _second = _made(w, *enumerate(("X", "Y")))
    x = w.vessels.find("X").crew
    his = _seated(x, officer(EVERY, world=x), call("journal", note="Aboard the X."))
    w.run(200)
    if left:
        his.door_act("leave", "Enough.", "the opt_out tool", final=True)
    _done_with(w, "X")
    _done_with(w, "Y")
    return _by_acts(_without(json.loads(json.dumps(w.save())), "another's", first), written=False)


@pytest.mark.parametrize("to", [None, 180], ids=["the end", "a tick before"])
def test_truth_7_998_where_no_name_tells_a_seat_is_left_empty_and_said(to, tmp_path):
    """The X and the Y both done with by the time of a save from before such ships were written
    down in it. The replay has the Y, by the X's
    number, and nothing in the save says she is another: but the save has no such ship at its
    end, and nobody was at her watch. Nobody is, and the player is told; and so ever after."""
    d = _both_gone()
    got, report = _loaded(d, tmp_path, until_tick=to)
    assert got.vessels.find("Y").id == "ship-1"
    (said,) = [ln for ln in report.words if "could not be placed" in ln]
    assert "the officer of the watch's station of a ship the save has no name for" in said
    assert "is left empty" in said
    for n in range(3):
        assert _held_aboard_others(got) == [], n
        assert not got.agents["officer of the watch"].agent.released
        assert "Aboard the X." not in json.dumps(got.save()["hulls"])
        (part,) = [b for b in got.save()["left_out"] if b["agents"]]  # his part is kept
        assert "Aboard the X." in json.dumps(part["agent_journals"]["officer of the watch"])
        got.run(5)
        got, report = _loaded(_by_acts(json.loads(json.dumps(got.save()))), tmp_path, f"{n}.json")
        assert not any("could not be placed" in ln for ln in report.words), report.words


@pytest.mark.parametrize("left", [False, True], ids=["held", "had left for good"])
def test_truth_7_998_the_next_at_an_emptied_seat_is_not_given_the_last_ones_journal(left, tmp_path):
    """The journals' reader's must: the X's officer's notes stood still under the name of the man
    at the Y's watch, and the next model seated there was given them as its station's own. Nor is
    the journal of one who had left before she went aboard the Y, nor his leaving the Y's."""
    from freesail.world.crews import station_world

    WATCH = "officer of the watch"
    got, report = _loaded(_both_gone(left=left), tmp_path)
    assert any("left empty" in ln for ln in report.words), report.words
    y = station_world(got, "Y")[1]
    assert y.id == "ship-1" and WATCH not in y.agents
    assert "Aboard the X." not in json.dumps(got.save()["hulls"])
    if left:
        rule = seating(got, "captain", "the fake")
        assert not rule.ok and "Y" not in str(rule.left_at)
    h = _seated(y, officer(EVERY, world=y), call("journal", note="Aboard the Y."))
    assert "Aboard the X." not in json.dumps(h.journal.save())
    got.run(130)
    notes = [e.text for e in h.journal.entries if e.kind == "note"]
    assert notes and set(notes) == {"Aboard the Y."}

    path = replay.save_to_file(got, tmp_path / "next.json")
    saved = json.loads(path.read_text())
    by_checkpoint, _report = replay.load_report(path, ship_factory)
    by_transcripts, _report = _loaded(saved, tmp_path, "own.json")
    by_acts, acts = _loaded(_by_acts(saved), tmp_path, "acts.json")
    assert acts.road == replay.BY_ACTS
    for game in (got, by_checkpoint, by_transcripts, by_acts):
        d = game.save()
        (hers,) = [b for b in d["hulls"] if b["id"] == "ship-1"]
        assert [e["text"] for e in hers["agent_journals"][WATCH] if e["kind"] == "note"] == notes
        (part,) = [b for b in d["left_out"] if b["agents"]]
        assert "Aboard the X." in json.dumps(part["agent_journals"][WATCH])


def test_an_emptied_seats_man_begins_anew_and_nobody_elses_journal_is_touched():
    """What is done with the journals at an emptied seat, of itself (the games it is done in are the
    slow tier's): the next model there begins with an empty one, and another officer's stands."""
    from freesail.core import left_out

    w = hove_to_world()
    gone, other = (
        _seated(w, make_station(w, name, EVERY), call("journal", note=f"The {name}'s."))
        for name in ("officer of the watch", "second officer")
    )
    w.run(61)
    assert len(gone.journal) and len(other.journal)
    gone._release("the save has not her ship")
    del w.agents[gone.station.name]
    left_out._begun_anew(w, w.agent_journals.pop(gone.station.name), gone.journal)
    again = _seated(w, make_station(w, gone.station.name, EVERY), call("journal", note="New."))
    assert "The officer" not in json.dumps(again.journal.save())
    assert again.journal is not gone.journal and again.journal.person is gone.journal.person
    assert person_journal(w, w.stations.holder("second officer")) is other.journal


def test_a_second_man_of_the_name_at_an_emptied_seat_keeps_his_journal():
    """Two ships' companies are named from one list, and the second of a name has his journal by
    way of the first's (`journal._book`): the first's emptied, the second's is found still."""
    from freesail.core import left_out

    w = hove_to_world()
    _made(w, *enumerate(("X", "Y")))
    held = []
    for name in ("X", "Y"):
        hull = w.vessels.find(name).crew
        h = _seated(hull, officer(EVERY, world=hull), call("journal", note=f"Aboard the {name}."))
        held.append(h)
    men = [h.world.stations.holder("officer of the watch") for h in held]
    names = [k for k, j in w.person_journals.items() if any(j is h.journal for h in held)]
    books = [w.person_journals.pop(k) for k in names]
    men[1].name = men[0].name
    w.person_journals |= dict(zip((men[0].name, f"{men[0].name}#2"), books, strict=True))
    w.run(61)
    d = json.loads(json.dumps(w.save()))
    d["hulls"] = [b for b in d["hulls"] if b["id"] != held[0].world.id]
    (emptied,) = left_out._not_to_be_held(w, d, int(w.clock.tick))
    assert emptied[0] == held[0].world.id
    assert person_journal(w, men[1]) is books[1] and len(books[1])
    assert len(person_journal(w, men[0])) == 0


def _x_goes_and_the_log_parts(followed: bool = False) -> dict[str, Any]:
    """Another build's save: the X's watch held from 61, and she goes after 300; an early order in
    it is another's, so that the log of its replay parts."""
    w = hove_to_world()
    _seated(w, officer(EVERY, world=w), call("journal", note="At home."))
    _made(w, (0, "X"))
    if followed:
        w.follow("X")
        w.follow("the ship")
    w.submit("say all well")
    x = w.vessels.find("X").crew
    _seated(x, officer(EVERY, world=x), call("journal", note="Aboard the X."))
    w.run(239)
    x.vessel.done = True
    w.run(61)
    d = _by_acts(json.loads(json.dumps(w.save())))
    assert [(g["name"], g["gone"] >= 300) for g in d["ships_gone"]] == [("X", True)]
    early = next(e for e in d["inputs"] if e.get("order") == "say all well")
    early["order"] = "say another thing"
    return d


@pytest.mark.parametrize("to", [150, 200, 260])
def test_truth_7_998_a_seat_that_was_rightly_held_at_that_tick_is_not_emptied(to, tmp_path):
    """The journals' reader's: the game loaded to a tick at which the X was there, and the log has
    parted before it."""
    got, report = _loaded(_x_goes_and_the_log_parts(), tmp_path, until_tick=to)
    assert any("parted" in ln for ln in report.words), report.words
    assert _held_aboard_others(got) == ["officer of the watch of the X"]
    assert not any("left empty" in ln for ln in report.words), report.words
    (hers,) = [b for b in got.save()["hulls"] if b["id"] == "ship-1"]
    assert "Aboard the X." in json.dumps(hers["agent_journals"])


@pytest.mark.parametrize("followed", [True, False], ids=["followed once", "never followed"])
def test_truth_7_998_a_right_seat_is_kept_by_an_older_save_that_knows_her_name(followed, tmp_path):
    """The guard's reader's: a save from before ships done with were written down. It has the X's
    name where the player once followed her, and what her officer did after the tick loaded to:
    he keeps his watch. Where it has no name for her his seat is left empty, and his part kept."""
    d = _x_goes_and_the_log_parts(followed=followed)
    del d["ships_gone"]
    got, report = _loaded(d, tmp_path, until_tick=200)
    assert any("parted" in ln for ln in report.words), report.words
    emptied = [ln for ln in report.words if "left empty" in ln]
    if followed:
        assert _held_aboard_others(got) == ["officer of the watch of the X"] and not emptied
        (part,) = [b for b in got.save()["hulls"] if b["id"] == "ship-1"]
    else:
        assert _held_aboard_others(got) == [] and "the save has no name for" in emptied[0]
        (part,) = [b for b in got.save()["left_out"] if b["id"] == "ship-1"]
    assert "Aboard the X." in json.dumps(part["agent_journals"])


@pytest.mark.parametrize(
    ("before", "written"),
    [(1, True), (0, True), (0, False)],
    ids=["the tick before", "the tick itself", "the tick itself, an older save"],
)
def test_a_seat_is_held_to_the_tick_before_she_went_and_not_at_it(before, written, tmp_path):
    """The edge of "gone later than": at the tick she went she was gone, in play; and in an older
    save that knows her name nothing is done aboard her after it."""
    d = _x_goes_and_the_log_parts(followed=not written)
    (gone,) = [g["gone"] for g in d["ships_gone"]]
    if not written:
        del d["ships_gone"]
    got, report = _loaded(d, tmp_path, until_tick=gone - before)
    held = ["officer of the watch of the X"] if before else []
    assert _held_aboard_others(got) == held
    assert any("left empty" in ln for ln in report.words) is not bool(before), report.words


def test_truth_7_998_a_seat_left_empty_is_said_by_her_name_where_the_save_has_it(tmp_path):
    """The X done with by hand, so that the replay keeps her at sea to the end."""
    w = hove_to_world()
    _seated(w, officer(EVERY, world=w), call("journal", note="At home."))
    _made(w, (0, "X"))
    x = w.vessels.find("X").crew
    _seated(x, officer(EVERY, world=x), call("journal", note="Aboard the X."))
    w.run(70)
    _done_with(w, "X")
    got, report = _loaded(_by_acts(json.loads(json.dumps(w.save()))), tmp_path)
    (said,) = [ln for ln in report.words if "left empty" in ln]
    assert said.endswith(
        "the officer of the watch's station of the X is left empty: she was gone by the time of "
        "the save."
    )
    assert _held_aboard_others(got) == []


@WRITTEN
@pytest.mark.parametrize("later", [False, True], ids=["both there", "the other made later"])
def test_two_ships_of_one_name_and_the_one_with_an_officer_gone(later, written, tmp_path):
    """What telling by the name costs. Two brigs named the X, the first with an officer who
    speaks, and done with. With both on the sea when he is seated he is known to be hers. With
    the second made after it she is taken for another, wrongly, where the save has not her name:
    his part is left out and said. With her name in the save she is known."""
    w = hove_to_world()
    _seated(w, officer(EVERY, world=w), call("journal", note="At home."))
    _made(w, (0, "X"), *([] if later else [(1, "X")]))
    x = w.hulls["ship-1"]
    _seated(x, officer(EVERY, world=x), call("submit_order", text="say all well"))
    w.run(130)
    x.vessel.done = True
    w.run(61)
    if later:
        _made(w, (1, "X"))
    assert "ship-1" not in w.hulls and w.hulls["ship-2"].ship.name == "X"
    got, report = _loaded(_by_acts(json.loads(json.dumps(w.save())), written), tmp_path)
    said = [ln for ln in report.words if "was not there in the replay" in ln]
    spoke = [e for e in got.hulls["ship-1"].log if "all well" in e.text]
    assert _held_aboard_others(got) == []
    if later and not written:
        assert len(said) == 1 and "a ship of the save was not there" in said[0] and not spoke
    else:
        assert not said and spoke


def test_two_leavings_in_one_second_are_kept_apart_by_which_was_for_good():
    from freesail.agents.agent import OPTED_OUT, Leaving
    from freesail.core import left_out

    first = Leaving("one", OPTED_OUT, 50, "", final=False)
    assert left_out._key(first) != left_out._key(Leaving("one", OPTED_OUT, 50, "", final=True))
