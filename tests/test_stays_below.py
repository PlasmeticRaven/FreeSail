"""Whoever goes below stays there till he comes up by his own word (carried fault 314; the owner,
24 December 2026: "we can standardize to the captain staying below until coming back up themselves
when going below for the writing, and the same for any person taken below or to their work: they
return to the deck by their own volition").

Aboard a small vessel the captain is the master, whose place the reckoning kept beside his own: a
book or a letter written, or noon come while he was below, and he read as on the quarterdeck while
every order of the deck was refused him from his cabin, and `go on deck` was refused because he was
there. Proven here: both roads into it, on the prompt; that a master nobody plays goes and comes as
he did; and that a save made with the two places apart opens with one, his room.
"""

from __future__ import annotations

import json
import random
from datetime import datetime

import pytest

from freesail.api.session import make_world, ship_factory
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.world import movement as M
from tests.test_knowledge import OFF_THE_LIZARD

SMALL = ("topsail-schooner", "tartane", "cutter")
BOOK = 'draft a book "the passage": We made the Lizard at noon.'
LETTER = "write a letter to Mr Hale: all is well"


def at_sea(ship: str, hour: int = 10, minute: int = 0):
    w = make_world(
        7,
        f"data/ships/{ship}.yaml",
        Scenario(
            start_time=datetime(1805, 6, 10, hour, minute),
            wind_from_deg=225.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=250.0,
            position=OFF_THE_LIZARD,
            chart="channel-west",
            glass=True,
        ),
    )
    w.run(60)
    return w


def her_master(w):
    assert w.people.captain.mirror is None  # which musters her people
    return next(p for p in w.people.people if p.mirror is not None)


def in_the_cabin(w) -> None:
    """Every reading has him in his cabin, an order of the deck is refused him from it, and he
    comes up by his own word and gives it."""
    captain = w.people.captain
    assert captain.where == captain.place == "cabin"
    assert "in the cabin" in M.where_am_i(w, captain)
    e = w.submit("set the jib")
    assert e.kind == "order.rejected" and "You are in the cabin; go on deck" in e.text, e.text
    assert w.submit("go on deck").kind == "captain.on_deck"
    assert captain.where == captain.place == "quarterdeck"
    assert "You are" not in w.submit("take in the jib").text


@pytest.mark.parametrize("words", [BOOK, LETTER], ids=["a book", "a letter"])
@pytest.mark.parametrize("ship", [*SMALL, "frigate-36"])
def test_the_captain_stays_in_his_cabin_when_his_writing_is_done(ship, words):
    w = at_sea(ship)
    assert (w.people.captain.mirror is None) is (ship == "frigate-36")
    assert w.submit(words).kind in ("book.drafted", "free.line")
    w.run(900)
    assert not w.people.captain.occupied
    lines = [e for e in w.log if e.tick > 60 and "done" in e.text and "writing" in e.text]
    assert [e.kind for e in lines] == ["person.free"] and "came on deck" not in lines[0].text
    in_the_cabin(w)


def test_his_writing_is_his_own_to_leave():
    """He comes up in the middle of it, and is at it no longer: as in a ship with a master."""
    w = at_sea("topsail-schooner")
    w.submit(BOOK)
    w.run(60)
    captain = w.people.captain
    assert captain.occupied and captain.task == "writing"
    assert w.submit("go on deck").kind == "captain.on_deck"
    assert not captain.occupied
    w.run(900)
    assert captain.where == "quarterdeck" and not [e for e in w.log if e.kind == "master.place"]


@pytest.mark.parametrize("ship", SMALL)
def test_noon_does_not_bring_a_captain_up_from_his_cabin(ship):
    w = at_sea(ship, 11, 30)
    assert w.submit("go below").kind == "captain.below"
    w.run(1200)
    captain = w.people.captain
    assert captain.task == "sight" and captain.where == captain.place == "cabin"
    w.run(3600)
    assert not captain.occupied
    assert any(e.kind == "nav.days_work" or "noon" in e.text.lower() for e in w.log)
    assert not [e for e in w.log if e.kind == "master.place"]
    in_the_cabin(w)


def test_a_master_nobody_plays_goes_below_to_his_work_and_comes_up_as_he_did():
    """The game is his own will: his line at the end of the day's work is what it was."""
    w = at_sea("frigate-36", 11, 30)
    master = her_master(w)
    assert master.where == "quarterdeck"
    w.run(1200)
    assert master.task == "sight" and master.where == "quarterdeck"
    w.run(900)
    assert master.task == "day's work" and master.where == "gunroom"
    w.run(3600)
    assert master.where == "quarterdeck" and not master.occupied
    said = [e.text for e in w.log if e.kind == "master.place"]
    assert said == [f"{master.name} came on deck, the day's work done."]


def test_a_master_sent_for_to_the_cabin_is_on_deck_for_the_noon():
    w = at_sea("frigate-36", 11, 0)
    master = her_master(w)
    w.submit("go below")
    w.submit("send for the master")
    w.run(300)
    assert master.where == "cabin"
    w.run(2400)
    assert master.task == "sight" and master.where == master.place == "quarterdeck"


@pytest.mark.parametrize("road", ["checkpoint", "replay"])
def test_a_save_with_his_two_places_apart_opens_with_one_his_room(road, tmp_path):
    """As the build before saved him: his writing done, the reckoning's place on deck and his room
    the cabin."""
    w = at_sea("topsail-schooner")
    w.submit(BOOK)
    w.run(900)
    captain = w.people.captain
    captain.mirror.place = "on deck"
    assert captain.place == "cabin"
    path = replay.save_to_file(w, tmp_path / "apart.json")
    if road == "replay":
        path.with_suffix(".checkpoint").unlink()
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == road
    assert "Mr Travers, below" in copy.submit("the master").text
    in_the_cabin(copy)


def _officer_asleep(gone_below: bool = False):
    """The frigate's officer, a model that turns in below once, off watch, as soon as it is let
    (after an hour awake: it is told that it is rested, and waits a glass), and rested again some
    minutes on. `gone_below`: he has gone to his berth first by his own order."""
    from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
    from freesail.agents.agent import officer

    slept = []

    def act(last, turns):
        said = str(last.get("tool_results", ""))
        if "asleep until called" in said or "Turned in" in said or slept:
            slept.append(1)
            return reply("", call("stand_by", until="a glass"))
        if "rested" in said:
            return reply("", call("stand_by", until="a glass"))
        return reply("", call("stand_by", until="asleep below until called"))

    w = at_sea("frigate-36", 16)
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    h = Harness(w, officer(policy, world=w), Fake([act], loop=True))
    h.model_name, h.door = "the fake", "runner"
    him = w.stations.holder(h.station.name)
    h.start()
    if gone_below:
        from freesail.agents import tools

        tools.call(w, h.station.name, "submit_order", {"text": "go below"})
        assert him.where == "gunroom"
    _until(w, lambda: him.needs.asleep == "below")
    slept.append(1)
    assert him.where == "gunroom"
    return w, h, him


def _until(w, done, hours: float = 8.0) -> None:
    for _ in range(int(hours * 60)):
        if done():
            return
        w.run(60)
    raise AssertionError(f"not in {hours} h")


def _woke(h) -> str:
    from freesail.agents.model import DATA

    said = [n for t in h.turns if t.role == DATA for n in t.content.get("notices") or ()]
    return next(n for n in said if n.startswith("You wake"))


def test_a_model_that_wakes_rested_is_in_its_berth_and_comes_up_by_its_own_word():
    """The owner's ruling on sleep, 24 December 2026: by his own volition. OLD: he was put back on
    the quarterdeck, where he turned in from."""
    from freesail.agents import tools

    w, h, him = _officer_asleep()
    _until(w, lambda: not him.needs.asleep)
    w.run(5)
    assert him.where == "gunroom"
    assert _woke(h).startswith("You wake, rested, in the gunroom. Say 'come on deck'")
    tools.call(w, h.station.name, "submit_order", {"text": "come on deck"})
    assert him.where == "quarterdeck"


@pytest.mark.parametrize("gone_below", [False, True])
def test_a_model_that_is_called_is_carried_up_by_the_call(gone_below):
    w, h, him = _officer_asleep(gone_below)
    w.submit("tell the officer the wind is backing")
    w.run(5)
    assert not him.needs.asleep and him.where == "quarterdeck"
    assert _woke(h) == "You wake, on the quarterdeck."


@pytest.mark.parametrize("called", [True, False])
def test_waking_replays_by_both_roads(called):
    import json

    w, h, him = _officer_asleep()
    if called:
        w.submit("tell the officer the wind is backing")
    _until(w, lambda: not him.needs.asleep)
    w.run(120)
    data = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        again = copy.stations.holder(h.station.name)
        assert again.where == him.where == ("quarterdeck" if called else "gunroom"), road
        assert copy.log.digest() == w.log.digest(), road


# ---------------------------------------------------------------------------
# The player asleep (the play's reader on 1aa389dc; the lead's nudge 508)
# ---------------------------------------------------------------------------


BEDS = pytest.mark.parametrize("bed", ["from the deck", "gone below first"])


def _player_asleep(
    ship: str = "topsail-schooner", hour: int = 23, before=lambda w: None, bed="from the deck"
):
    """A player listening at the prompt, as the page does, turned in below, by `sleep` on his
    quarterdeck or, as a man goes to bed, by `go below` and then `sleep` (the play's reader on
    87dfbf87: every test slept from the deck): (the world, him, what he is told)."""
    w = at_sea(ship, hour)
    before(w)
    told: list[str] = []
    w.needs.listeners.append(lambda e: told.append(e.text))
    me = w.people.captain
    w.needs.take_in_hand(me)
    w.needs.take_in_hand(me).awake_h = 9.0
    if bed != "from the deck":
        assert w.submit("go below").kind != "order.rejected" and me.where == "cabin"
    e = w.submit("sleep")
    assert e.kind == "needs.answer" and me.where == "cabin" and me.needs.asleep == "below", e.text
    return w, me, told


@BEDS
def test_an_urgent_line_wakes_the_player_and_carries_him_up(bed):
    """A player is woken by whatever wakes a model: he was told that an urgent line would wake him,
    and it did not; and the order he gave in the danger was refused from his cabin."""
    for line in (
        ("urgent", "land.close", "Breakers right ahead!", {}),
        ("notable", "agent.told", "The officer ...", {"station": "captain", "to_player": True}),
    ):
        w, me, told = _player_asleep(bed=bed)
        w.record("notable", "sail.sighted", "Sail ho!")
        assert me.needs.asleep  # the deck's own business
        w.record(line[0], line[1], line[2], data=line[3])
        assert not me.needs.asleep and me.where == "quarterdeck", line
        assert told[-1] == "You wake, on the quarterdeck."
        assert w.submit("put her about").kind != "order.rejected"


def _an_officer_has_the_deck(w) -> None:
    from freesail.agents import Fake, Harness, SamplingPolicy, reply
    from freesail.agents.agent import officer

    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    Harness(w, officer(policy, world=w), Fake([reply("")], loop=True)).start()
    w.submit("you have the deck")


@BEDS
@pytest.mark.parametrize(
    "call",
    [
        "call the captain: the land is close",
        "tell the captain the land is close",
        "send for the captain",
    ],
)
def test_an_officers_call_wakes_the_player_and_carries_him_up(call, bed):
    from freesail.agents import tools

    w, me, _told = _player_asleep("frigate-36", before=_an_officer_has_the_deck, bed=bed)
    said = str(tools.call(w, "officer of the watch", "submit_order", {"text": call}))
    assert not me.needs.asleep and me.where == "quarterdeck", said
    e = w.submit("put her about")
    assert "go on deck" not in e.text and "You are in the cabin" not in e.text, e.text


def test_the_order_that_wakes_him_is_obeyed_and_he_is_below_still():
    """The lead's ruling: an order of the deck given by voice as he wakes is carried out, as it was;
    and he comes up by his own word, the owner's. The next from his cabin is refused."""
    w, me, told = _player_asleep()
    assert w.submit("set the jib").kind != "order.rejected"
    assert me.where == "cabin" and not me.needs.asleep
    assert told[-1] == "You wake, in the cabin. Say 'come on deck' when you will come up."
    e = w.submit("take in the jib")
    assert e.kind == "order.rejected" and "go on deck" in e.text
    assert w.submit("come on deck").kind == "captain.on_deck" and me.where == "quarterdeck"


def test_a_nights_sleep_is_the_same_by_every_road(tmp_path):
    """Asleep at eleven at night, woken by an order, and one refused from the cabin: the replay had
    him refused as rested, awake on the quarterdeck, and the jib set."""
    w, me, _told = _player_asleep()
    w.run(900)
    w.submit("heave the log")
    assert w.submit("set the jib").kind == "order.rejected" and me.where == "cabin"
    w.run(120)
    path = tmp_path / "night.json"
    replay.save_to_file(w, path)
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    data = json.loads(path.read_text(encoding="utf-8"))
    games = [copy]
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        games.append(replay.replay(data, ship_factory, road=road))
    for g in games:
        assert g.people.captain.where == "cabin" and not g.people.captain.needs.asleep
        assert g.log.digest() == w.log.digest()
        assert g.ship.sails["jib"].state == w.ship.sails["jib"].state


def test_a_game_saved_asleep_is_asleep_by_the_replay_and_wakes_rested_as_it_would():
    w, me, _told = _player_asleep()
    w.run(600)
    copy = replay.replay(json.loads(json.dumps(w.save())), ship_factory)
    assert copy.people.captain.needs.asleep == "below" and copy.people.captain.where == "cabin"
    for g in (w, copy):
        g.run(3 * 3600)
    assert copy.people.captain.needs.asleep == me.needs.asleep == ""
    assert copy.people.captain.where == me.where == "cabin"


def test_one_who_wrote_or_slept_is_told_where_he_is():
    w = at_sea("topsail-schooner")
    w.submit('write a letter to the port admiral: "All well."')
    w.run(400)
    (line,) = [e.text for e in w.log if e.kind == "person.free"]
    assert line.endswith("is done with the writing, in the cabin.")
    # ...and it reaches him there (the door's reader's should: its place was given as "below")
    from freesail.world import knowledge

    (e,) = [e for e in w.log if e.kind == "person.free"]
    assert knowledge.reaches(w, knowledge.senses_of(w, w.people.captain), e)
    told: list[str] = []
    w.needs.listeners.append(lambda e: told.append(e.text))
    w.needs.take_in_hand(w.people.captain).awake_h = 3.0
    w.submit("sleep")  # turned in from the cabin itself
    w.run(1800)
    assert told[-1].startswith("You wake, rested, in the cabin. Say 'come on deck'")


def test_a_captain_nobody_plays_any_more_comes_on_deck_by_himself():
    """A model that went below and stood down left her captain in his cabin for good; the game's own
    captains come up by themselves, at the change of the watch. The player's own stays."""
    from freesail.agents import Fake, Harness, SamplingPolicy, reply
    from freesail.agents.agent import captain as captain_station
    from freesail.world import movement as M
    from tests.test_between_hulls import _brig_alongside

    w, _b, hull = _brig_alongside()
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    h = Harness(hull, captain_station(policy, 3600, world=hull), Fake([reply("")], loop=True))
    h.start()
    him = hull.stations.holder("captain")
    him.where = "cabin"
    h.stand_down("enough", by="its own word")
    w.run(60)
    assert him.where == "cabin"  # not at once: another may take his station
    h.reseat(Fake([reply("")], loop=True), identity="another", door="runner")
    w.run(4 * 3600 + 60)
    assert him.where == "cabin"  # somebody's, who comes up by his own word
    h.stand_down("enough", by="its own word")
    w.run(4 * 3600 + 60)
    assert him.where == "quarterdeck"
    assert any(e.kind == "person.came" and him.name in e.text for e in hull.log)
    mine = w.people.captain
    mine.where = "cabin"
    M.comes_up_by_himself(w.own, mine)
    assert mine.pending is None


# ---------------------------------------------------------------------------
# The door's reader on 07af3106 (the lead's nudge 513)
# ---------------------------------------------------------------------------


@BEDS
@pytest.mark.parametrize("listening", [True, False], ids=["the page listens", "nobody listens"])
def test_the_officers_book_sends_for_the_player_and_his_first_order_is_obeyed(listening, bed):
    """M1, in the reader's words: "Mr Pearce sends for the captain: land close ahead!"; ten minutes
    on the captain was asleep still, and "wear ship" was refused him from his cabin."""
    from freesail.world import reports

    w, me, told = _player_asleep("frigate-36", bed=bed)
    if not listening:
        w.needs.listeners.clear()
    assert reports.send_for_the_captain(w, "land close ahead!", "land.close")
    assert "sends for the captain: land close ahead" in w.log.all()[-1].text
    assert not me.needs.asleep and me.where == "quarterdeck"
    e = w.submit("wear ship")
    assert "go on deck" not in e.text and "cabin" not in e.text, e.text


def test_a_model_that_woke_rested_is_not_woken_again_by_the_load(monkeypatch):
    """M2: by its stations' acts a game loaded had the waking still due, and the first look after
    the load ended whatever the station stood by for."""
    w, h, him = _officer_asleep()
    _until(w, lambda: not him.needs.asleep)
    w.run(90)
    assert h.agent.standing_by and h.agent.stand_by.words == "a glass"
    data = json.loads(json.dumps(w.save()))
    copy = replay.replay(data, ship_factory, road=replay.BY_ACTS)
    g = copy.agents[h.station.name]
    assert g._stand_by_due is None
    assert g.agent.standing_by and g.agent.stand_by.words == "a glass"
    before = len([e for e in copy.log if e.kind == "agent.resumed"])
    copy.run(60)
    assert len([e for e in copy.log if e.kind == "agent.resumed"]) == before
    assert g.agent.standing_by


def _of_a_build_before(data: dict) -> dict:
    """A save of a build from before the mark: what it did not write, taken out."""
    data = json.loads(json.dumps(data))
    assert data.pop("wakes_below_from") is not None
    for entry in data["inputs"]:
        entry.pop("slept", None)
    return data


def test_an_older_save_of_a_player_woken_by_his_order_replays_as_it_was_played():
    """M3: every waking carried him up in the older build, and the orders he gave then were carried
    out; replayed under this one's rule they were refused him from his cabin."""
    from freesail.world.needs import NeedsKeeper

    w = at_sea("topsail-schooner", 13)
    w.wakes_below_from = 10**9  # played under the rule before
    w.run(3900)  # awake an hour and more, so that he may turn in
    me = w.people.captain
    assert w.submit("sleep").kind == "needs.answer" and me.where == "cabin"
    w.record("urgent", "land.close", "Breakers right ahead!")
    assert me.needs.asleep, "the older build let a player sleep through it"
    w.run(300)
    assert w.submit("set the jib").kind != "order.rejected" and me.where == "quarterdeck"
    assert w.submit("take in the jib").kind != "order.rejected"
    w.run(300)
    data = _of_a_build_before(w.save())
    copy = replay.replay(data, ship_factory)
    him = copy.people.captain
    assert copy.wakes_below_from == data["end_tick"] + 1 and NeedsKeeper._before_314(copy.needs)
    assert him.where == "quarterdeck" and not him.needs.asleep
    assert [e.text for e in copy.log if e.kind == "order.rejected"] == []
    # ...and from there it goes on under this build's rule, and saves both
    copy.run(3900)
    assert copy.submit("sleep").kind == "needs.answer"
    copy.submit("set the jib")
    assert him.where == "cabin"
    again = replay.replay(json.loads(json.dumps(copy.save())), ship_factory)
    assert again.wakes_below_from == data["end_tick"] + 1
    assert again.people.captain.where == "cabin"


@pytest.mark.parametrize("road", [replay.BY_TRANSCRIPT, replay.BY_ACTS])
def test_an_older_save_of_a_player_who_slept_from_his_cabin_replays_as_it_was_played(road):
    """The play's reader on 7b73af9c: `go below`, `sleep`, three minutes, and `set the jib`, which
    the older build refused from the cabin. Replayed under this one it was obeyed, as an order given
    from his cot, and the ship was another."""
    w = at_sea("topsail-schooner", 13)
    w.wakes_below_from = 10**9  # played under the rule before
    w.run(3900)
    assert w.submit("go below").kind != "order.rejected"
    assert w.submit("sleep").kind == "needs.answer"
    w.run(180)
    refused = w.submit("set the jib")
    assert refused.kind == "order.rejected" and "You are in the cabin" in refused.text
    w.run(300)
    data = _of_a_build_before(w.save())
    copy = replay.replay(data, ship_factory, road=road)
    assert copy.ship.sails["jib"].state == w.ship.sails["jib"].state
    assert copy.log.digest() == w.log.digest()
    assert not copy.people.captain.needs.asleep and copy.people.captain.where == "cabin"


@pytest.mark.slow
def test_an_older_save_of_a_captain_left_below_brings_nobody_on_deck():
    """The door's reader on 896f9194: a consort's captain, a model's, had gone below and was stood
    down, and in the older build nothing brought him up for it. Replayed under this one the log had
    "came on deck" at the change of the watch, which the game never had."""
    from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
    from freesail.agents.agent import captain as captain_station
    from tests.test_between_hulls import _brig_alongside

    w, _b, hull = _brig_alongside()
    w.wakes_below_from = 10**9  # played under the rule before
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    model = Fake([reply("", call("submit_order", text="go below")), reply("")], loop=False)
    h = Harness(hull, captain_station(policy, 3600, world=hull), model)
    h.start()
    him = hull.stations.holder("captain")
    _until(w, lambda: him.where == "cabin")
    h.door_act("stand_down", "enough", "its own word")
    assert him.pending is None
    w.run(4 * 3600 + 120)
    # (he is her master too, and comes up when his day's work is done, as he did then)
    unasked = f"{him.name} came on deck."
    assert unasked not in [e.text for e in hull.log]
    data = _of_a_build_before(w.save())
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        there = replay.replay(data, ship_factory, road=road).hulls[hull.id]
        assert unasked not in [e.text for e in there.log], road
        assert there.stations.holder("captain").where == him.where, road
        assert there.log.digest() == hull.log.digest(), road


@BEDS
def test_an_urgent_line_wakes_a_person_at_the_officers_seat_and_carries_him_up(bed):
    """The player seated at the officer's station and asleep below is roused as at the prompt: the
    door's reader took it out, and no test told."""
    from freesail.agents.seat import seat_player

    w = at_sea("frigate-36", 23)
    seat = seat_player(w, "officer", door="browser")
    him = w.stations.holder(seat.station.name)
    w.needs.take_in_hand(him).awake_h = 9.0
    if bed != "from the deck":
        assert seat.route("go below").kind != "order.rejected"
    assert seat.route("sleep").kind == "needs.answer" and him.needs.asleep == "below"
    assert him.where == "gunroom"
    w.record("urgent", "land.close", "Breakers right ahead!")
    assert not him.needs.asleep and him.where == "quarterdeck"


def _called(w) -> None:
    w.record("urgent", "land.close", "Breakers right ahead!")
    w.run(5)


@pytest.mark.parametrize("where, held", [("shore", ""), ("hold", "hold")])
def test_one_asleep_ashore_or_a_prisoner_is_woken_by_a_call_and_left_there(where, held):
    """The two that the lead's nudge 569 leaves: there is no deck of theirs to take them to."""
    w = at_sea("frigate-36", 20)
    me = w.people.captain
    w.needs.listen(lambda _e: None)
    me.where, me.confined_to = where, held
    w.needs.take_in_hand(me).awake_h = 18.0
    assert w.submit("sleep").kind == "needs.answer" and me.where == where
    w.run(30)
    _called(w)
    assert not me.needs.asleep and me.where == where


def test_one_in_the_surgeons_hands_is_woken_by_a_call_and_left_there():
    """The lead's ruling (nudge 576): nobody is carried from where he must be. A captain gravely
    hurt, asleep below with the surgeon, was carried up with his wound undressed, and collapsed of
    it. He wakes where he lies, is dressed there, and dressed he is carried up as any other."""
    w = at_sea("frigate-36", 20)
    me = w.people.captain
    w.needs.listen(lambda _e: None)
    hand = w.ship.extra["crew"].by_id[me.sailor_id]
    w.health.hit(hand, False, random.Random(1), w.clock.tick, how="a fall from the gangway")
    hand.wound = "grave"
    w.run(30)
    assert w.submit("go below to the surgeon").kind != "order.rejected" and me.where == "cockpit"
    w.needs.take_in_hand(me).awake_h = 18.0
    assert w.submit("sleep").kind == "needs.answer" and me.where == "cockpit"
    w.run(30)
    _called(w)
    assert not me.needs.asleep and me.where == "cockpit"
    assert not hand.dressed
    for _ in range(120):
        w.run(60)
        if hand.dressed:
            break
    assert hand.dressed and me.where == "cockpit" and not getattr(me, "dead", False)
    w.needs.take_in_hand(me).awake_h = 18.0
    assert w.submit("sleep").kind == "needs.answer"
    _called(w)
    assert not me.needs.asleep and me.where == "quarterdeck"


@pytest.mark.parametrize("road", [replay.BY_TRANSCRIPT, replay.BY_ACTS])
def test_an_older_save_of_a_model_that_woke_rested_replays_as_it_was_played(road, monkeypatch):
    """M3 for a model: it woke rested on the quarterdeck, and gave its orders from there."""
    from freesail.core.world import World

    monkeypatch.setattr(World, "wakes_below_from", 10**9)
    w, h, him = _officer_asleep()
    _until(w, lambda: not him.needs.asleep)
    w.run(120)
    assert him.where == "quarterdeck"
    data = _of_a_build_before(w.save())
    monkeypatch.undo()
    for block in data["agents"] + data["station_acts"]:
        _without(block, "called_up")
    copy = replay.replay(data, ship_factory, road=road)
    assert copy.stations.holder(h.station.name).where == "quarterdeck"
    assert copy.log.digest() == w.log.digest()


def _without(d, word: str) -> None:
    for k in [k for k in d if str(k).endswith(word)] if isinstance(d, dict) else ():
        d.pop(k)
    for v in d.values() if isinstance(d, dict) else d if isinstance(d, list) else ():
        _without(v, word)


def test_an_older_save_opened_by_its_checkpoint_keeps_the_mark_for_what_was_played(
    tmp_path, monkeypatch
):
    from freesail.core.world import World

    w = at_sea("topsail-schooner", 13)
    w.run(120)
    path = tmp_path / "older.json"
    # written by the older build, the save and the checkpoint that knows it by what it holds
    saved = World.save
    with monkeypatch.context() as m:
        m.setattr(World, "save", lambda self: _of_a_build_before(saved(self)))
        replay.save_to_file(w, path)
    assert "wakes_below_from" not in json.loads(path.read_text(encoding="utf-8"))
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint", report.words
    assert copy.wakes_below_from == w.clock.tick + 1 == copy.save()["wakes_below_from"]
