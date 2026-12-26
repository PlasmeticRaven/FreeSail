"""The door follows its harness (package 82b, item 1; `docs/design/Design-DoorAndVisitor.md` §2).

A seat of the agent API's desk is keyed to its harness's identity (`Harness.ident`, carried in
the save), never to a station's name and a ship: a station whose person goes aboard another
ship keeps its door, its model and its identity through the move, a stationing again by its own
name, and a save and a load; two "captain" stations of two hulls through one door each are each
answered by their own harness, and a stand-down of one leaves the other.

Driven on the desk itself (`remote.Desk`, the routes' half), with the door's replies as the
script; the identities are made up and the consent records go to a temporary directory.
"""

from __future__ import annotations

import json
import threading

import pytest

from freesail.agents import consent
from freesail.agents.remote import Desk, DeskError, home_harness
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.movement import visitor_name
from freesail.world.seats import _voice_name
from tests.test_between_hulls import _brig_alongside, _run_until

WEIGHTS = "made-up-model-Q4, for the door that follows"


def _desk(tmp_path, world):
    records = tmp_path / "consent"
    consent.Record(
        WEIGHTS,
        "a test runtime",
        "2026-09-26",
        consent.YES,
        answer="Yes.",
        drill=consent.DRILL_PASSED,
    ).write(records)
    return Desk(threading.RLock(), lambda: world, records_dir=records, saves_dir=tmp_path / "s")


def _order(desk, ship, answer, text):
    """The door's reply at its open turn: one order of its station's."""
    body = {
        "calls": [{"name": "submit_order", "args": {"text": text}}],
        "key": answer["key"],
        "ship": ship,
    }
    return desk.reply("captain", body)


def _two_captains_one_moved(tmp_path):
    """The frigate's captain and the brig X's captain, each through a door of the same model;
    the brig's captain sends himself aboard the frigate in his own boat (his station's order,
    an input), and is there as a visitor."""
    w, b, hull = _brig_alongside()
    desk = _desk(tmp_path, w)
    own = desk.station("captain", {"model_name": WEIGHTS, "door": "api"})
    far = desk.station("captain", {"model_name": WEIGHTS, "door": "api", "ship": "X"})
    h_own, h_far = w.own.agents["captain"], hull.agents["captain"]
    assert h_own.ident != h_far.ident
    _run_until(w, lambda: h_far.open_sample is not None, 0.5)
    # "the frigate", as his own lookout has her: she is a stranger six cables off, and her name
    # is not had on his deck (carried fault 175: he said her name here before, and was obeyed
    # only because the door never asked a deck for the player's ship's name)
    _order(desk, "X", far, "send the boat to the frigate with the captain")
    captain = hull.people.captain
    _run_until(w, lambda: captain.hull == w.own.id, 1.5)
    assert h_far.visiting and h_far.world is w.own
    return w, b, hull, desk, own, far, h_own, h_far, captain


def test_the_moved_station_keeps_its_door_its_model_and_its_identity(tmp_path):
    w, b, hull, desk, own, far, h_own, h_far, captain = _two_captains_one_moved(tmp_path)
    ident = h_far.ident
    assert ident == f"{b.id}/captain"
    # the door's calls by its own address and key reach its harness where it is now
    seat = desk._seat("captain", far["key"], "X")
    assert seat.harness is h_far and seat.ident == ident and seat.hull is w.own
    assert desk.turns("captain", 0, 0, key=far["key"], ship="X")["model_name"] == WEIGHTS
    # the listing names him by his station, his ship and his host, with his identity
    rows = {d["ident"]: d for d in desk.stations() if "ident" in d}
    assert rows[ident]["station"] == f"captain, of the X, aboard the {w.ship.name}"
    assert rows[h_own.ident]["station"] == "captain"
    # a stationing again by its own name (a door restarted) attaches to the same harness,
    # and no fresh station is made on the brig
    again = desk.station("captain", {"model_name": WEIGHTS, "door": "api", "ship": "X"})
    assert again.get("attached") and desk._seat("captain", again["key"], "X").harness is h_far
    assert "captain" not in hull.agents and home_harness(hull, "captain") is h_far
    assert len([s for s in desk.seats.values() if s.harness is h_far]) == 1


def test_the_moved_station_keeps_its_identity_through_the_save_and_a_door_after_the_load(
    tmp_path,
):
    w, b, hull, desk, own, far, h_own, h_far, captain = _two_captains_one_moved(tmp_path)
    data = json.loads(json.dumps(w.save()))
    idents = sorted(a["ident"] for blk in data["hulls"] for a in blk.get("agents", [])) + sorted(
        a["ident"] for a in data["agents"]
    )
    assert set(idents) == {h_own.ident, h_far.ident}
    voice = visitor_name(w, captain, w.own, "captain")  # package 82b, item 2
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        moved = copy.agents.get(voice)
        assert moved is not None and moved.visiting and moved.ident == h_far.ident, road
        assert copy.agents["captain"].ident == h_own.ident, road
        # the door after the load stations by its own name and takes up its own harness,
        # visiting where its person is; nothing is made at the brig's captain's station
        d2 = _desk(tmp_path / road, copy)
        d2.station("captain", {"model_name": WEIGHTS, "door": "api", "ship": "X"})
        seat = d2.seat_at("captain", "X")
        assert seat is not None and seat.harness is moved, road
        assert "captain" not in copy.hulls[b.id].agents, road


def test_two_captains_through_one_door_each_answered_by_its_own_and_one_stood_down(tmp_path):
    w, b, hull, desk, own, far, h_own, h_far, captain = _two_captains_one_moved(tmp_path)
    assert desk._seat("captain", own["key"]).harness is h_own
    assert desk._seat("captain", far["key"], "X").harness is h_far
    # the stand-down by the visitor's name on the frigate stands down his harness alone
    w.submit(f"stand down the {_voice_name(captain)}")
    _run_until(w, lambda: h_far.agent.released, 0.25)
    assert h_far.agent.released and not h_own.agent.released
    assert desk.turns("captain", 0, 0, key=own["key"])["released"] is False
    assert desk.turns("captain", 0, 0, key=far["key"], ship="X")["released"] is True
    # and the other door's station is answered as before, its own turn its own
    rows = {d["ident"]: d for d in desk.stations() if "ident" in d}
    assert rows[h_own.ident]["state"] != "released" and rows[h_far.ident]["state"] == "released"


@pytest.mark.parametrize("held", [True, False], ids=["held", "let go"])
def test_a_prizes_captain_and_our_watch_are_each_had_by_the_door_that_asks(held, tmp_path):
    """The readers of the post, by the desk itself (nudges 521 and 538): our officer has the X as a
    prize. Let go, a model that asked for her captain's station was told that it was seated, and was
    at our watch. Held, no door could man our watch: the desk went by the address he had been asked
    at, and told the asker to stand down one whom the game had not got; and the same model, asking,
    was given his seat under a new key and his own door cut off."""
    from freesail.world import prizes

    w, _b, hull = _brig_alongside()
    desk = _desk(tmp_path, w)
    watch = "officer of the watch"

    def ask(name, model=WEIGHTS, ship="") -> dict:
        return desk.station(name, {"model_name": model, "door": "api", "ship": ship})

    first = ask(watch)
    h = w.own.agents[watch]
    prizes._put_master(w, w.stations.holder(watch), w.own, hull, {})
    assert hull.agents["captain"] is h and watch not in w.own.agents
    if not held:
        h.stand_down("the client has gone", by="its own word")
        hers = ask("captain", ship="X")
        assert hull.agents["captain"] is h and not h.agent.released
        assert desk._seat("captain", hers["key"], "X").harness is h
    # the desk's list names his post, and not the one he left
    assert "captain of X" in [d["station"] for d in desk.stations()]
    # our watch is asked for by the same model: it is given a seat of its own
    second = ask(watch)
    other = w.own.agents[watch]
    assert other is not h and hull.agents["captain"] is h and not h.agent.released
    assert desk._seat(watch, second["key"]).harness is other
    if held:
        # ...and the first door is answered still, by the key and the address it has
        assert desk._seat(watch, first["key"]).harness is h
        assert desk.turns(watch, 0, 0, key=first["key"])["released"] is False
        # his post is hers, and she who asks for it by its name has it
        hers = ask("captain", ship="X")
        assert hers["attached"] and desk._seat("captain", hers["key"], "X").harness is h
        assert desk.seat_at("captain", "X").harness is h
    # what the desk tells another to do is a thing that can be done, and does what it says
    ways = (watch, "", f"'stand down the {watch}'"), ("captain", "X", "by its holder's own word")
    for name, ship, way in ways:
        with pytest.raises(DeskError) as no:
            ask(name, "another-model", ship)
        assert no.value.status == 409 and way in str(no.value)
    assert w.submit(f"stand down the {watch}").kind != "order.rejected"
    w.run(5)
    assert other.agent.released and not h.agent.released
    assert desk._seat("captain", hers["key"], "X").harness is h


def test_the_harbour_begins_a_session_at_our_watch_while_its_first_has_a_prize(tmp_path):
    """...and what the harbour asks of the desk: the station is free to a launch, and a door that is
    stopped lets go its own seat and nobody else's."""
    from freesail.world import prizes

    w, _b, hull = _brig_alongside()
    desk = _desk(tmp_path, w)
    watch = "officer of the watch"
    first = desk.reserve_harbour_mcp(watch, "", WEIGHTS)
    with pytest.raises(DeskError):
        desk.reserve_harbour_mcp(watch, "", WEIGHTS)
    asked = {"model_name": WEIGHTS, "door": "mcp"}
    desk.station(watch, asked | {"harbour_mcp": first})
    h = w.own.agents[watch]
    prizes._put_master(w, w.stations.holder(watch), w.own, hull, {})
    second = desk.reserve_harbour_mcp(watch, "", WEIGHTS)
    desk.station(watch, asked | {"harbour_mcp": second})
    other = w.own.agents[watch]
    assert other is not h and hull.agents["captain"] is h
    assert desk.seat_of_door(watch) is None  # of two, neither is let go for the other
    desk.close_harbour_mcp(first)
    assert h.agent.released and not other.agent.released
    desk.close_harbour_mcp(second)
    assert other.agent.released


@pytest.mark.slow
def test_a_prizes_captain_and_our_watch_have_each_a_book_and_every_act_by_every_road(tmp_path):
    """The journals' reader on 24eda90b (nudge 544). One seat has the prize and another our watch,
    which nobody is bound to: they wrote in one book, each read the other's notes, and a load by the
    transcripts split it otherwise. And the second's seating was in no act of a game so loaded,
    played on and saved again: another build would have refused that save."""
    from freesail.agents import tools
    from tests.test_prizes import _frigate

    w, watch = _frigate(7), "officer of the watch"
    w.submit("heave to")
    w.world_order('ship: a merchant brig "X" of France at 49 30 N 5 29 W, bound for Brest')
    w.world_order('ship "X": intent bound for Brest')
    w.run(61)
    w.world_order('ship "X": order heave to for a watch')
    w.run(120)
    w.world_order('ship "X": order strike the colours')
    w.run(5)
    w.world_order(f"person: Mr Ward comes aboard as {watch}")
    desk = _desk(tmp_path, w)
    desk.station(watch, {"model_name": WEIGHTS, "door": "api"})
    one = w.own.agents[watch]
    one.door_act("journal", "ONE's note, on our watch", "")
    assert w.submit("take possession of her").kind == "prize.taken"
    hull = w.vessels.find("X").crew
    assert hull.agents["captain"] is one
    desk.station(watch, {"model_name": WEIGHTS, "door": "api"})
    two = w.own.agents[watch]
    assert two is not one

    def write(g, n: int) -> None:
        there = next(h for h in g.hulls.values() if "captain" in h.agents)
        there.agents["captain"].door_act("journal", f"ONE's note {n}, in the prize", "")
        g.own.agents[watch].door_act("journal", f"TWO's note {n}, on our watch", "")
        g.run(30)

    def books(g) -> list[list[str]]:
        there = next(h for h in g.hulls.values() if "captain" in h.agents)
        seats = there.agents["captain"], g.own.agents[watch]
        assert seats[0].journal is not seats[1].journal
        assert "TWO" not in str(tools.call(there, "captain", "read_journal", {}))
        assert "ONE" not in str(tools.call(g.own, watch, "read_journal", {}))
        return [[e.text for e in s.journal.entries if "note" in e.text] for s in seats]

    write(w, 1)
    written = books(w)
    assert [len(b) for b in written] == [2, 1]
    path = tmp_path / "one.json"
    replay.save_to_file(w, path)
    data = json.loads(path.read_text(encoding="utf-8"))
    games = {"checkpoint": replay.load_report(path, ship_factory)[0]}
    for road in (replay.BY_ACTS, replay.BY_TRANSCRIPT):
        games[road] = replay.replay(data, ship_factory, road=road)
    for road, g in games.items():
        assert books(g) == written, road
        assert not g.__dict__.get("replay_partings"), road
        # played on and saved again: every act of both is in it, and another build opens it by them
        write(g, 2)
        again = json.loads(json.dumps(g.save()))
        assert all(r["acts"] for r in replay.agent_records(again)), road
        assert books(replay.replay(again, ship_factory, road=replay.BY_ACTS)) == books(g), road


def _the_x_our_prize(tmp_path):
    """The brig X, two cables off, struck and taken by the game's own orders, and a model seated by
    the desk at our watch sent into her as prize master: the world, her hull, the desk, him and his
    harness."""
    from tests.test_prizes import _frigate

    watch = "officer of the watch"
    w = _frigate(7)
    w.submit("set plain sail")
    w.submit("heave to")
    lat, lon = w.position.lat_deg + 0.2 / 60, abs(w.position.lon_deg)
    at = f"{int(lat)} {lat % 1 * 60:.2f} N {int(lon)} {lon % 1 * 60:.2f} W"
    w.world_order(f'ship: a merchant brig "X" of France at {at}, bound for Brest')
    w.world_order('ship "X": intent bound for Brest')
    w.run(61)
    w.world_order('ship "X": order heave to for a watch')
    w.run(120)
    w.world_order('ship "X": order strike the colours')
    w.run(5)
    w.world_order(f"person: Mr Ward comes aboard as {watch}")
    desk = _desk(tmp_path, w)
    desk.station(watch, {"model_name": WEIGHTS, "door": "api"})
    man, h = w.stations.holder(watch), w.own.agents[watch]
    assert man.name == "Mr Ward"
    w.run(10)
    assert w.submit("take possession of her").kind == "prize.taken"
    hull = w.vessels.find("X").crew
    assert hull.agents["captain"] is h and man.home == man.hull == str(hull.id)
    return w, hull, desk, man, h


def _by_every_road(w, tmp_path, whole: bool = True) -> list:
    """The game saved now, and opened by its checkpoint and by both roads of a replay. `whole`: with
    the log it had, which the transcripts have not where a seat went down with a ship that is gone
    (carried fault 249 (b))."""
    data = json.loads(json.dumps(w.save()))
    replay.write_checkpoint(w, tmp_path / "x.json")
    copies = [replay.read_checkpoint(tmp_path / "x.json")[1]]
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        copy = replay.replay(data, ship_factory, road=road)
        assert not copy.__dict__.get("replay_partings"), road
        for hid, there in w.hulls.items() if whole else ():
            assert copy.hulls[hid].log.digest() == there.log.digest(), (road, hid)
        copies.append(copy)
    return copies


def _fetched(w, man, h) -> None:
    assert w.submit("send the boat to the X for Mr Ward").kind != "order.rejected"
    _run_until(w, lambda: man.hull == str(w.own.id) and not w.dealings.boat.away, 1.5)
    assert h.world is w.own and not h.agent.released


@pytest.mark.slow
def test_a_prizes_rules_captain_is_told_that_a_model_has_his_station_by_every_road(tmp_path):
    """The lead's local reader on 312261d2 (nudge 621). Our officer went into the prize with the
    seat, and her rules' captain was not told that anybody held her: in play and by the transcripts
    her table answered a hail to her, and by the acts it did not."""
    from freesail.world.hail import model_holds_her

    w, hull, _d, _man, h = _the_x_our_prize(tmp_path)
    assert h.world is hull and h.station.name == "captain" and not h.agent.deck
    w.run(300)
    for game in [w, *_by_every_road(w, tmp_path)]:
        hers = game.hulls[hull.id]
        assert hers.captain.seated and hers.captain.stand_in and model_holds_her(hers)


@pytest.mark.slow
@pytest.mark.parametrize("since", ["nobody since", "another since"])
@pytest.mark.parametrize("road", [replay.BY_TRANSCRIPT, replay.BY_ACTS])
def test_a_prize_lost_in_a_replay_with_her_captain_leaves_no_station_of_ours_empty(
    road, since, tmp_path, monkeypatch
):
    """Package 138's reader on 312261d2. Our officer went into the prize with his seat, and the
    replay lost her: "The Amazon's officer of the watch's station is empty too, which was held to
    the save's end in the game as it was played". Nobody had held our watch from his going on: the
    post was the prize's, though the save seats him by the station he was first at. Nor was it said
    truly where another had our watch since (its builder on 312900f8): by the acts he is given the
    lost captain's number, and the save's number for him was held by nobody."""
    from freesail.core.world import World

    w, hull, desk, man, h = _the_x_our_prize(tmp_path)
    watch = "officer of the watch"
    taken = w.clock.tick
    w.run(120)
    if since == "another since":  # after the tick the replay loses her at
        desk.station(watch, {"model_name": WEIGHTS, "door": "api"})
        assert w.own.agents[watch] is not h
    w.run(180)
    data = json.loads(json.dumps(w.save()))
    whole = World._second

    def goes_down(self) -> None:
        whole(self)
        if self.is_followed and self.clock.tick == taken + 60 and (v := self.vessels.find("X")):
            v.done = True

    monkeypatch.setattr(World, "_second", goes_down)
    path = tmp_path / "lost.json"
    path.write_text(json.dumps(data))
    if road == replay.BY_ACTS:
        build = {"name": "another", "rules": "0" * 16}  # told by its rules (`same_build`)
        path.write_text(json.dumps(data | {"build": build, "builds": [build]}))
    got, report = replay.load_report(path, ship_factory, True)
    said = " ".join(report.words)
    assert ("by its stations' acts" in said) is (road == replay.BY_ACTS), said
    assert got.vessels.find("X") is None and "gone in the replay" in said, said
    assert "officer of the watch's station is empty" not in said, said
    his = got.own.agents.get(watch)
    assert (his is not None and not his.agent.released) is (since == "another since")


@pytest.mark.slow
def test_a_prizes_captain_fetched_aboard_us_is_hers_there_and_back_and_not_our_watch(tmp_path):
    """The lead's must of nudge 556, by the game's own orders and the desk. Our officer has the X as
    her captain, and is fetched aboard us by our boat: he stood as "the officer of the watch, of the
    X", our watch was held by him, and sent back he was her officer, with nobody her captain. A
    STATION IS ITS SHIP'S POST: he is her captain, on a visit, and her captain when he is back; and
    so in a game saved while he is aboard us."""
    watch = "officer of the watch"
    w, hull, desk, man, h = _the_x_our_prize(tmp_path)
    _fetched(w, man, h)
    his = f"captain, of the X, aboard the {w.ship.name}"
    assert h.station.name == his.lower()
    rows = {d["ident"]: d["station"] for d in desk.stations() if "ident" in d}
    assert rows[h.ident] == his
    # her captain's station is his, and nobody is seated over him; our watch is nobody's
    assert home_harness(hull, "captain") is h and home_harness(w.own, watch) is None
    with pytest.raises(DeskError):
        desk.station("captain", {"model_name": "another-model", "door": "api", "ship": "X"})
    copies = _by_every_road(w, tmp_path)
    desk.station(watch, {"model_name": WEIGHTS, "door": "api"})
    other = w.own.agents[watch]
    assert other is not h and home_harness(hull, "captain") is h

    for world in (w, *copies):
        there = world.hulls[hull.id]
        ward = there.stations.holder("captain")
        assert ward.name == "Mr Ward" and ward.hull == str(world.own.id)
        assert world.submit("send the boat to the X with Mr Ward").kind != "order.rejected"
        _run_until(world, lambda g=world, m=ward: m.hull == hull.id, 1.5)  # noqa: B023
        seat = there.agents["captain"]
        assert seat.ident == h.ident and not seat.agent.released
        assert "yours to command" in seat.station.brief and seat.station.name == "captain"
        assert [n for n in world.own.agents] == ([watch] if world is w else [])


@pytest.mark.slow
def test_a_prize_burnt_while_her_captain_is_aboard_us_leaves_him_ours_and_without_a_post(tmp_path):
    """The lead's must of nudge 559, by the reader's three orders. Her captain was of a ship that
    was gone: "no people are kept: the ship is not in a world", a visitor's brief, and our watch
    kept by him from every door. When a prize ends, by any end, her master is ours again wherever
    he is, and his seat with him; it is told that it has no post, and our watch is nobody's."""
    from freesail.agents import tools

    watch = "officer of the watch"
    w, hull, desk, man, h = _the_x_our_prize(tmp_path)
    _fetched(w, man, h)
    assert w.submit("burn the prize").kind == "prize.burnt"
    w.run(90)
    assert str(hull.id) not in w.hulls and man.home == str(w.own.id) and not man.confined_to
    assert h.world is w.own and not h.agent.released and not h.agent.has_deck
    assert "without a post in her" in h.station.brief
    assert all("X" not in d["station"] for d in desk.stations())
    seats = [(n, a.ident, a.station.brief) for n, a in w.own.agents.items()]
    for copy in _by_every_road(w, tmp_path):
        assert [(n, a.ident, a.station.brief) for n, a in copy.own.agents.items()] == seats
        assert home_harness(copy.own, watch) is None

    def ask(text) -> str:
        return str(tools.call(w, h.station.name, "submit_order", {"text": text}))

    assert f"aboard the {w.ship.name}, on the" in ask("where am i")
    assert "visitor" not in ask("where am i")
    assert "You are aboard already" in ask("come aboard")
    # he is spoken of by his name, and the leave he is told of is had by the words he is told
    assert ask("how am i").startswith("You: Mr Ward, on the") and "the mr ward" not in ask(
        "how am i"
    )
    said = ask("take in the jib")
    assert "'tell Mr Ward to take in the jib'" in said, said
    assert w.submit("tell Mr Ward to take in the jib").kind != "order.rejected"
    assert ask("take in the jib").startswith("By ")
    assert home_harness(w.own, watch) is None
    desk.station(watch, {"model_name": WEIGHTS, "door": "api"})
    assert w.own.agents[watch] is not h and not h.agent.released


@pytest.mark.slow
def test_a_prize_retaken_while_her_captain_is_aboard_us_makes_him_no_prisoner(tmp_path):
    """...and the same line for the retaking: he was confined "a prisoner" in our own cabin."""
    from freesail.world import prizes

    w, hull, _desk_, man, h = _the_x_our_prize(tmp_path)
    _fetched(w, man, h)
    prize = w.vessels.find("X")
    prizes.retake(w, prize, by="her own people", how="retaken")
    assert not man.confined_to and man.home == str(w.own.id) and man.hull == str(w.own.id)
    assert not h.agent.released and "without a post in her" in h.station.brief
    assert hull.stations.holder("captain") is not man


@pytest.mark.slow
def test_a_book_is_its_writers_when_the_prize_master_is_home_and_when_he_has_our_watch_again(
    tmp_path,
):
    """The journals' reader on de02c661 (nudge 557). Our officer has a prize, and TWO has our watch,
    bound to nobody. The prize is burnt: her master is home, and is bound to our watch again, which
    TWO holds still. TWO's `read_journal` gave the master's notes and none of TWO's own; loaded by
    the acts TWO wrote in his book; and let go and taken again, each wrote in the other's. A seat
    reads and writes its own, whoever is bound to the station's name."""
    from freesail.agents import tools

    watch = "officer of the watch"
    w, hull, desk, man, h = _the_x_our_prize(tmp_path)

    def writes(harness, who, n) -> None:
        for k in range(n):
            harness.door_act("journal", f"{who} note {k}", "")
            w.run(30)

    def reads(harness) -> list[int]:
        got = tools.read_journal(harness.world, harness.station.name, count=200)
        texts = [e["text"] for e in got["entries"]]
        return [sum(t.startswith(who) for t in texts) for who in ("ONE", "TWO")]

    def book(world, station=watch) -> list[int]:
        entries = world.own.agent_journals[station].entries
        return [sum(e.text.startswith(who) for e in entries) for who in ("ONE", "TWO")]

    writes(h, "ONE", 3)
    desk.station(watch, {"model_name": WEIGHTS, "door": "api"})
    two = w.own.agents[watch]
    writes(two, "TWO", 2)
    assert w.submit("burn the prize").kind == "prize.burnt" and h.agent.released
    w.run(30)
    assert w.stations.holder(watch) is man and w.own.agents[watch] is two
    writes(two, "TWO", 2)
    # what is shown of the station, or kept for it, points its name at no other book
    w.submit(f"show the journal of the {watch}")
    assert reads(two) == [0, 4] and book(w) == [0, 4]
    for copy in _by_every_road(w, tmp_path, whole=False):
        assert reads(copy.own.agents[watch]) == [0, 4]

    # TWO lets go, and he who is bound to it, and has a book of his own, takes the watch again
    two.door_act("stand_down", "to rest", "its own word")
    w.run(5)
    # a word told while nobody has it is kept for whoever takes it, and he has it before him
    said = w.submit("tell the officer: mind the glass").text
    assert "the words are kept in its journal for whoever takes it" in said, said
    desk.station(watch, {"model_name": WEIGHTS, "door": "api"})
    one = w.own.agents[watch]
    assert any("mind the glass" in e.text for e in one.journal.entries)
    given = json.dumps([t.content for t in one.turns], default=str)
    assert "mind the glass" in given
    writes(one, "ONE", 2)
    assert reads(one) == book(w) == [5, 0]
    path = tmp_path / "again.json"
    replay.save_to_file(w, path)
    copy, report = replay.load_report(path, ship_factory)
    assert report.how == "checkpoint" and reads(copy.own.agents[watch]) == [5, 0]
    by_acts = replay.replay(replay.load_file(path), ship_factory, road=replay.BY_ACTS)
    assert reads(by_acts.own.agents[watch]) == [5, 0]
    # the transcripts have not the seat that went down with the prize (carried fault 249 (b)), nor
    # the book it began: a game opened by them says that the station's notes differ
    replay.checkpoint_path(path).unlink()
    copy, report = replay.load_report(path, ship_factory)
    assert report.road == replay.BY_TRANSCRIPT
    assert f"{watch}'s notes differ" in " ".join(report.words), report.words
