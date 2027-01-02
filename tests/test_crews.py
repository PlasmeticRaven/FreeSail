"""The crewed promotion (package 43; spec M6 §19, §20; truths 87 and 88): within the
range of the player's ship a far-detail vessel with a brain becomes a full part-and-crew
ship from her file, her captain's orders through the same channel, her lookout, her
account and her book; beyond it she is demoted with her state folded back; the cap with
the nearest first and a ship in dealings before a nearer one that is not; the
hysteresis; the pace with the cap full; a checkpoint with a crewed ship."""

from __future__ import annotations

import random
import time
from datetime import datetime

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core import replay as replay_mod
from freesail.core.world import Scenario
from freesail.world import crews as K
from freesail.world.geo import bearing_and_distance
from tests.test_brains import put, world_at


def nm_between(a, b) -> float:
    return bearing_and_distance(a, b)[1] / units.NAUTICAL_MILE


def hove_to_world():
    w = world_at(49.5, -5.5)
    w.submit("set plain sail")
    w.submit("heave to")
    return w


def test_a_vessel_with_a_brain_within_the_range_is_promoted_and_demoted_beyond_it():
    """Truth 87 in part: the brig three miles off is promoted at the first switch; her
    own World has her hull from her file, her company, her stations, her captain with
    the brain's intent and state and his book loaded, her account within half a mile of
    her truth; the far body mirrors her every tick, so the player's lookout hails one
    sail; nothing of the promotion is a line of the player's log; sailed beyond six miles
    she is demoted, her state folded back into the brain and her World dropped."""
    w = hove_to_world()
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    w.run(61)
    assert b.crew is not None and b.detail == "crewed" and w.vessels.crewed_ids == (b.id,)
    crew = b.crew
    assert isinstance(crew, K.Hull) and crew.shape == "full"  # a hull of the World (step 6)
    # package 75, SW-4 (Build-Ships.md §8.4): her own file (old: "brig.yaml", which matched
    # both the brig-sloop's file and hers)
    assert crew.ship.name and crew.ship.spec.source.endswith("/merchant-brig.yaml")
    assert crew.people.captain.name and crew.stations.aboard("captain")
    cap = crew.captain
    assert cap.intent is not None and cap.intent.words == "bound for Falmouth"
    assert cap.role == "merchant" and cap.state == "on passage" and cap.commands
    assert crew.standing.books_loaded() == ["on passage"]
    assert nm_between(crew.navigation.account_now(), crew.position) < 1.0
    # the ports the world's, hers to deal with (package 84, step 3): her own dealings
    assert crew.ports is w.ports and crew.dealings is not w.dealings
    assert crew.dealings.ports is w.ports.ports and crew.dealings.pilot is None
    assert crew.systems is None and crew.chart is w.chart
    # the body mirrored, and the player's lookout sees one sail, hailed once
    w.run(600)
    assert b.position == crew.position
    assert b.heading_deg == pytest.approx(units.rad_to_deg(crew.ship.heading) % 360.0, abs=0.01)
    hails = [e for e in w.log if e.kind == "lookout.sighting" and "brig" in e.text]
    assert len(hails) == 1
    assert not [e for e in w.log if e.kind.startswith("crew.")]
    assert [e for e in crew.log if e.kind == "crew.promoted"]
    # her captain's orders go through her own channel, under the rules actor, in her log
    assert any(str(e.actor).startswith("captain's rule") for e in crew.log)
    assert not any(str(e.actor).startswith("captain's rule") for e in w.log)
    # her lookout sees the player's ship as a sail and makes out her colours
    seen = [e for e in crew.log if e.kind in ("lookout.sighting", "lookout.made_out")]
    assert any("ship" in e.text.lower() for e in seen)
    # sailed away westward she is demoted beyond six miles, the state folded back
    w.world_order('ship "X": intent bound for 49 30 N 6 30 W')
    for _ in range(400):
        w.run(60)
        if b.crew.shape == "far":
            break
    d = nm_between(w.position, b.position)
    # since package 84, step 5, the demotion is a sleep: her World is kept in the far shape
    assert b.crew.shape == "far" and b not in K.crewed(w) and d >= K.CREWED_DEMOTE_NM - 0.2
    assert b.brain.state == "on passage" and b.plan and b.plan[0][0] == "to"
    assert w.vessels.crewed_ids == (b.id,)  # her World alive, asleep (step 5)
    assert not w.vessels.to_dict()[0]["crewed"]


def test_a_ship_crewed_where_the_trade_is_on_peoples_no_sea_of_her_own(monkeypatch):
    """The owner's squadron of 22 December 2026: with `business: on`, the World a crewed
    ship's hull is built under peopled the whole region again with traders, thrown away
    with it, and seven ships crewed at once held the game for eighty seconds. Her lookout
    hailed what he saw there besides: the Agamemnon's a cutter three leagues astern that
    was never on the sea. The trade is the one World's: a ship crewed starts none."""
    from freesail.world.business import Business

    started: list[object] = []
    was = Business.start
    monkeypatch.setattr(Business, "start", lambda self: (started.append(self), was(self))[1])
    w = world_at(49.5, -5.5, business="on")
    assert started == [w.business]  # the world's own, once, as it was made
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    w.run(61)
    assert b.detail == "crewed" and b.crew.shape == "full"
    assert started == [w.business]


def test_the_cap_holds_the_nearest_first_and_a_ship_in_dealings_before_a_nearer_one():
    w = hove_to_world()
    ships = []
    for i, (lat, lon) in enumerate(
        [
            ("49 31 N", "5 30 W"),
            ("49 32 N", "5 30 W"),
            ("49 33 N", "5 30 W"),
            ("49 33.5 N", "5 30 W"),
        ]
    ):
        ships.append(
            put(
                w,
                "merchant brig",
                "britain",
                f"{lat} {lon}",
                "bound for Falmouth",
                "bound for Falmouth",
                name=f"B{i}",
            )
        )
    w.run(61)
    crewed = [v.id for v in ships if v.crew is not None]
    assert len(crewed) == K.CREWED_CAP and crewed == [v.id for v in ships[:3]]
    assert ships[3].crew is None
    # the farthest within the range is in dealings with the player: she takes the place
    # of the farthest crewed ship that is not
    ships[3].dealing_tick = w.clock.tick
    w.run(60)
    assert ships[3].crew is not None and ships[2].crew.shape == "far"  # asleep (step 5)
    assert len(K.crewed(w)) == K.CREWED_CAP  # awake; `crewed_ids` counts the sleepers too
    # a hull at anchor or in port is awake like any other under the cap's order (package 84,
    # step 7; the owner's decision 6: before it a vessel at anchor was not promoted and a
    # crewed one that anchored was demoted): the crewed one that anchors stays awake, and the
    # sleeper at anchor within the range waits her turn at the full cap
    from freesail.world import brains as B

    B.resolve_state(ships[2], "at anchor", ships[2].brain)
    ships[2].brain.state = "at anchor"
    B.resolve_state(ships[0], "at anchor", ships[0].brain)
    ships[0].crew.captain._enter("at anchor")
    w.run(60)
    assert ships[0].crew.shape == "full" and ships[2].crew.shape == "far"
    assert [v.id for v in K.crewed(w)] == [ships[0].id, ships[1].id, ships[3].id]


def test_a_checkpoint_carries_a_crewed_ship_and_ticks_on_alike(tmp_path):
    w = hove_to_world()
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    w.run(300)
    assert b.crew is not None
    path = replay_mod.write_checkpoint(w, tmp_path / "crewed.ckpt")
    _, c = replay_mod.read_checkpoint(path)
    cb = c.vessels.get(b.id)
    assert cb.crew is not None and isinstance(cb.crew, K.Hull)
    assert cb.crew.chart is c.chart and cb.crew.world is c and cb.crew.parent is c.own
    c.run(300)
    w.run(300)
    assert c.log.digest() == w.log.digest()
    assert cb.crew.log.digest() == b.crew.log.digest()
    assert cb.position == b.position


def test_truth_87_the_brig_promoted_sails_near_the_track_her_polar_gave_her():
    """Truth 87: a brig promoted within the range sails the same track at full detail as
    her polar gave her at far detail, within the stated tolerance (a mile over an hour on
    a reach: the polar is her file's own physics balanced at each point, within half a
    knot of the ship sailed), and demotes to the same plan."""
    w = hove_to_world()
    far = put(
        w,
        "merchant brig",
        "britain",
        "49 10 N 5 30 W",
        "bound for 49 10 N 4 30 W",
        "bound for 49 10 N 4 30 W",
        name="Far",
    )
    near = put(
        w,
        "merchant brig",
        "britain",
        "49 33 N 5 30 W",
        "bound for 49 33 N 4 30 W",
        "bound for 49 33 N 4 30 W",
        name="Near",
    )
    plan_before = list(near.plan)
    w.run(3600 + 61)
    assert near.crew is not None and far.crew is None
    east_far = far.position.lon_deg - (-5.5)
    east_near = near.position.lon_deg - (-5.5)
    # both stood east on a westerly: the crewed brig's easting over the hour within a
    # mile of the far body's
    miles_far = east_far * 60.0 * 0.65
    miles_near = east_near * 60.0 * 0.65
    assert abs(miles_near - miles_far) <= 1.5, (miles_near, miles_far)
    K.demote(w, near)
    assert near.crew.shape == "far"  # asleep, not dropped (package 84, step 5)
    assert [leg[0] for leg in near.plan] == [leg[0] for leg in plan_before]


@pytest.mark.pace
def test_truth_88_with_the_cap_full_the_pace_holds():
    """Truth 88: the frigate with the cap full (three crewed ships beside her) ticks at
    not less than `CREWED_FLOOR_TICKS_S` a second on the build machine, the sixty times
    the owner plays at (100 to 114 measured with the three under sail beside her;
    docs/dev/TuningNotes.md, package 43)."""
    w = hove_to_world()
    for i, lat in enumerate(("49 31 N", "49 32 N", "49 33 N")):
        put(
            w,
            "merchant brig",
            "britain",
            f"{lat} 5 30 W",
            "bound for Falmouth",
            "bound for Falmouth",
            name=f"B{i}",
        )
    w.run(1000)
    assert len(w.vessels.crewed_ids) == K.CREWED_CAP
    best = 0.0
    for _ in range(3):
        t0 = time.perf_counter()
        w.run(1000)
        best = max(best, 1000 / (time.perf_counter() - t0))
    assert best >= K.CREWED_FLOOR_TICKS_S, f"{best:.0f} ticks a second"


# -- a station on another ship, kept across the switch (spec M6 §20; truth 89) -------------


def test_truth_89_a_fake_captain_on_another_ship_keeps_her_through_the_doors_across_the_switch(
    tmp_path,
):
    """Through the agent API with `ship`: the fake captain seated on the brig (promoted,
    three miles off) with her brief naming her, her voyage and the shape; his order goes
    through her own channel and is in her log, not the player's; the player's lookout sees
    her as a sail. Sailed beyond the range she is demoted and the station keeps, in the far
    shape: the sample says so, a course shaped works the far body, an order of the deck is
    refused in words; brought near again the full surface returns beneath the same
    station, said in her log, with no reseat. A ship without a captain of her own, or not
    on the sea, is refused in words."""
    pytest.importorskip("fastapi")
    from own_page import DoorClient

    from freesail.agents import consent
    from freesail.ui.server import Driver, create_app

    w = hove_to_world()
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    put(w, "cutter", "britain", "49 32 N 5 32 W", "bound for Falmouth", name="Lark")
    w.run(61)
    assert b.crew is not None and b.crew.shape == "full"
    records = tmp_path / "consent"
    records.mkdir()
    weights = "made-up-crew-model-9b.Q4_K_M.gguf"
    consent.Record(
        weights, "a test runtime", "2026-10-16", consent.YES, answer="Yes.", drill="passed"
    ).write(records)
    driver = Driver(w, compression=60.0)
    app = create_app(driver, game="a test", consent_records=records, saves_dir=tmp_path / "saves")
    with DoorClient(app) as http:
        r = http.post(
            "/api/agents/captain", json={"model_name": weights, "door": "mcp", "ship": "Lark"}
        )
        assert r.status_code == 404 and "no captain of her own" in r.json()["detail"]
        r = http.post(
            "/api/agents/captain", json={"model_name": weights, "door": "mcp", "ship": "Z"}
        )
        assert r.status_code == 404 and "No ship named 'Z'" in r.json()["detail"]
        a = http.post(
            "/api/agents/captain", json={"model_name": weights, "door": "mcp", "ship": "X"}
        ).json()
        assert a["phase"] == "station" and a["station"] == "captain"
        key = a["key"]
        crew = b.crew
        h = crew.agents["captain"]
        assert "captain" not in w.agents and h.world is crew
        brief = h.brief.situation  # the voyage's words: data (package 117)
        assert "X at full detail" in brief or "at full detail" in brief
        assert crew.captain.seated and not crew.captain.commands
        # the station's first sample says the shape
        first = a["turns"][-1]["content"] if a.get("turns") else {}
        assert "full detail" in str(first) or any(
            "full detail" in str(t) for t in a.get("turns", [])
        )
        # his order goes through her own channel, into her log and not the player's
        http.post(
            "/api/agents/captain/reply",
            json={
                "text": "",
                "calls": [{"name": "submit_order", "args": {"text": "set the royals"}}],
                "key": key,
                "ship": "X",
            },
        )
        assert any(e.actor == "the captain" and "royals" in e.text for e in crew.log)
        assert not any(e.actor == "the captain" and "royals" in e.text for e in w.log)
        # the pace rule counts her station among the ship's; the page is served her station
        # and its row by her key, the deck not having had her name (the lead's nudge 287,
        # (a); was: "captain of X" in the pace's row, and a row with ship "X")
        from freesail.api import sail_keys

        her = sail_keys.key_of(w, b.id)
        state = http.get("/api/state").json()["driver"]
        assert state["pace"]["open"] and state["pace"]["open"][0]["station"] == f"captain of {her}"
        stations = http.get("/api/agents").json()["stations"]
        row = [d for d in stations if d.get("vessel") == her]
        assert len(row) == 1 and row[0]["ship"] == her and row[0]["shape"] == "full", stations
        assert row[0]["station"] == f"captain of {her}" and "X" not in str(row), row
        # a stand-by, so that the sample closes and the game runs on
        http.post(
            "/api/agents/captain/reply",
            json={
                "text": "",
                "calls": [{"name": "stand_by", "args": {"until": "eight bells"}}],
                "key": key,
                "ship": "X",
            },
        )
        # the player's lookout sees her as a sail
        assert any(e.kind == "lookout.sighting" and "brig" in e.text for e in w.log)
        # sailed beyond the range she is demoted; the station keeps, in the far shape
        w.world_order('ship "X": intent bound for 49 30 N 6 30 W')
        for _ in range(400):
            driver.tick(60)
            if crew.shape == "far":
                break
        assert crew.shape == "far" and b.crew is crew and crew.agents["captain"] is h
        assert any(e.kind == "crew.demoted" for e in crew.log)
        assert b.detail == "far" and b.plan and b.plan[0][0] == "to"  # asleep: the sea's word
        # the far body moves her by the plan each minute, mirrored into her World
        p0 = crew.position
        driver.tick(120)
        assert crew.position != p0 and crew.position == b.position
        # an order of the deck is refused in words, a course shaped works the far body;
        # the next sample says the shape
        r = http.post(
            "/api/agents/captain/reply",
            json={
                "text": "",
                "calls": [
                    {"name": "submit_order", "args": {"text": "take in the royals"}},
                    {"name": "submit_order", "args": {"text": "shape a course for Falmouth"}},
                    {"name": "stand_by", "args": {"until": "eight bells"}},
                ],
                "key": key,
                "ship": "X",
            },
        ).json()
        refused = [e for e in crew.log if e.kind == "order.rejected" and "royals" in e.text]
        assert refused and "far detail" in refused[-1].text
        # since package 84, step 4, a course for a port is by the tracks: its plan ends at
        # her anchor in the port
        assert b.plan[0][0] == "to" and b.plan[-1] == ("anchor", "falmouth")
        assert [e for e in crew.log if e.kind == "helm.set" and "Falmouth" in e.text]
        assert r
        told = False
        for _ in range(300):
            driver.tick(60)
            turns = http.get(
                "/api/agents/captain/turns", params={"since": 0, "key": key, "ship": "X"}
            ).json()["turns"]
            if any("far detail" in str(x) for x in turns):
                told = True
                break
        assert told
        # near again: the full surface returns beneath the same station, no reseat
        b.position = w.position.advanced(0.0, 3.0 * units.NAUTICAL_MILE)
        driver.tick(61)
        assert crew.shape == "full" and crew.agents["captain"] is h and b.crew is crew
        assert any("full detail again" in e.text for e in crew.log)
        # package 75, SW-4 (Build-Ships.md §8.4): her own file (old: "brig.yaml", either file)
        assert crew.ship.spec.source.endswith("/merchant-brig.yaml") and crew.captain.seated
        http.post(
            "/api/agents/captain/release",
            json={"reason": "the test is done", "key": key, "ship": "X"},
        )
        assert h.agent.released


def test_a_door_on_another_ship_reads_its_turns_again_after_a_book_is_shelved(tmp_path):
    """The playtest of 2026-10-26: the captain of a cutter beside the player's ship
    shelved a book over MCP; the shelve moved the stream's revision, the door read its
    turns again (`GameClient.reread`) without naming the ship, the game answered that it
    held no captain's station, and the bridge asked for the station again in place of the
    shelve's result. The read again names the ship as every other call does."""
    pytest.importorskip("fastapi")
    from own_page import DoorClient

    from freesail.agents import consent
    from freesail.agents.model import Reply, ToolCall
    from freesail.agents.remote import GameClient
    from freesail.ui.server import Driver, create_app

    w = hove_to_world()
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    w.run(61)
    assert b.crew is not None and b.crew.shape == "full"
    records = tmp_path / "consent"
    records.mkdir()
    weights = "made-up-crew-model-9b.Q4_K_M.gguf"
    consent.Record(
        weights, "a test runtime", "2026-10-16", consent.YES, answer="Yes.", drill="passed"
    ).write(records)
    driver = Driver(w, compression=60.0)
    app = create_app(driver, game="a test", consent_records=records, saves_dir=tmp_path / "saves")
    with DoorClient(app) as http:
        game = GameClient("http://localhost:8000", "captain", http=http, ship="X")
        a = game.station(weights, "mcp")
        assert a["phase"] == "station" and game.key
        game.reply(Reply(calls=(ToolCall("library", {"topic": "primer 3", "section": "reefing"}),)))
        assert not game.stale
        game.reply(Reply(calls=(ToolCall("shelve", {"book": "book 1"}),)))
        assert game.stale  # the shelve changed a turn the door had read
        turns = game.reread()  # named the player's ship's captain before the fix: a 404
        assert turns and not game.stale
        assert "captain" not in w.agents and b.crew.agents["captain"].agent.released is False
        game.release("the test is done")


def test_a_free_intent_is_taken_for_a_ship_on_the_sea_with_the_warning(tmp_path):
    """The owner's lead, 2026-10-26: `ship "X": intent <words>` takes words no form reads
    as a free intent, so that a model seated as her captain is told its goal; the order's
    line says the rules-based captain will not follow it, and why he cannot. He lays no
    plan for it. The forms he knows are taken as before, and `read_intent` itself refuses
    the free words in the same words as before. A captain seated on her is told the free
    intent is his goal, and that the rules-based captain will not follow it."""
    pytest.importorskip("fastapi")
    from own_page import DoorClient

    from freesail.agents import consent
    from freesail.ui.server import Driver, create_app
    from freesail.world.captains import FREE, FREE_WARNING, read_intent

    goal = "find the smuggler's lugger said to be running brandy into Cawsand"
    w = hove_to_world()
    b = put(w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth")
    assert b.brain is None
    with pytest.raises(ValueError, match="is no intent a captain knows"):
        read_intent(w, goal)
    e = w.world_order(f'ship "X": intent {goal}')
    said = getattr(e, "text", str(e))
    assert f"given an intent: {goal}" in said and FREE_WARNING in said
    assert "is no intent a captain knows" in said  # why he cannot sail by it
    assert b.brain.intent.kind == FREE and b.brain.intent.words == goal
    assert b.intent_words == goal
    # no legs: she lies to where she is, and is not taken off the sea as a voyage done
    w.run(61)
    assert not b.done and b.plan and b.plan[0][0] == "lie_to"
    assert b.crew is not None and b.crew.shape == "full"
    cap = b.crew.captain
    assert cap.intent.kind == FREE and not cap.error and not cap.legs
    # a form he knows is taken as before, with no warning, and his plan laid again
    e = w.world_order('ship "X": intent bound for Falmouth')
    said = getattr(e, "text", str(e))
    assert said.endswith("changed: bound for Falmouth.") and FREE_WARNING not in said
    assert b.brain.intent.kind == "passage" and cap.intent.kind == "passage"
    # a free intent again, and a model seated as her captain is told it
    w.world_order(f'ship "X": intent {goal}')
    assert cap.intent.kind == FREE
    records = tmp_path / "consent"
    records.mkdir()
    weights = "made-up-crew-model-9b.Q4_K_M.gguf"
    consent.Record(
        weights, "a test runtime", "2026-10-16", consent.YES, answer="Yes.", drill="passed"
    ).write(records)
    driver = Driver(w, compression=60.0)
    app = create_app(driver, game="a test", consent_records=records, saves_dir=tmp_path / "saves")
    with DoorClient(app) as http:
        a = http.post(
            "/api/agents/captain", json={"model_name": weights, "door": "mcp", "ship": "X"}
        ).json()
        assert a["phase"] == "station"
        brief = b.crew.agents["captain"].brief.situation  # the voyage: data (package 117)
        assert f"The intent the scenario gives the ship: {goal}. It is a free intent" in brief
        assert "the rules-based captain will not follow it" in brief
        http.post(
            "/api/agents/captain/release",
            json={"reason": "the test is done", "key": a["key"], "ship": "X"},
        )


def test_under_a_free_intent_the_crewed_captain_lies_her_to_once_and_keeps_her_service():
    """Package 86's fold-in (the review of the owner's local work, section 3): the crewed
    captain short-circuits a free intent as the far body does, where he had tried to plan it
    every judgement and said a plan of no legs each time: on his passage he heaves her to
    once, says nothing more in twenty minutes, and lays no legs. And she keeps her service's
    role and doctrine: a cutter patrolling (a cruiser) given a free intent stays a cruiser,
    far and crewed, where she had fallen to the merchant's doctrine."""
    from freesail.world.captains import FREE

    w = hove_to_world()
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    w.run(61)
    crew = b.crew
    assert crew is not None and crew.captain.state == "on passage"
    w.world_order('ship "X": intent wait here for the Amazon\'s boat')
    n = len(list(crew.log))
    w.run(20 * 60)
    said = list(crew.log)[n:]
    assert not [e for e in said if e.kind == "captain.plan"], "a plan said under a free intent"
    heave = [e for e in said if e.kind == "order.accepted" and "free intent" in e.text]
    assert len(heave) == 1 and "heaving to" in heave[0].text
    assert crew.readings.value("manoeuvre_in_hand") == "hove to"
    assert crew.captain.intent.kind == FREE and not crew.captain.legs
    raven = put(
        w,
        "cutter",
        "britain",
        "49 31 N 5 31 W",
        "patrolling off the Lizard within 5 miles",
        "patrol off the Lizard within 5 miles",
        name="Raven",
    )
    w.run(61)
    assert raven.brain.role == "cruiser"
    assert raven.crew is not None and raven.crew.captain.role == "cruiser"
    cap = raven.crew.captain
    w.world_order('ship "Raven": intent wait here for the Amazon\'s boat')
    assert raven.brain.intent.kind == FREE and raven.brain.role == "cruiser"
    assert raven.brain.doctrine is not None and raven.brain.doctrine.role == "cruiser"
    assert cap.intent.kind == FREE and cap.role == "cruiser" and cap.doctrine.role == "cruiser"
    # a form he knows given after it is read for its own role, as before
    w.world_order('ship "Raven": intent bound for Falmouth')
    assert raven.brain.role == "merchant"


def test_the_crewed_budget_is_a_setting_of_the_scenario_or_the_flags():
    """The lead, 2026-10-17: the cap and the range are the build machine's constants
    unless the scenario or the drivers' flags say otherwise (`crews.settings`); a cap of one
    promotes one of two ships within the range, and the flags win over the scenario."""
    w = hove_to_world()
    assert K.settings(w) == (K.CREWED_CAP, K.CREWED_NM, K.CREWED_DEMOTE_NM)
    w.crewed_settings = K.crewed_settings_of({"cap": 1, "range_nm": 5}, "the flags")
    assert K.settings(w) == (1, 5.0, 7.0)
    ships = [
        put(
            w,
            "merchant brig",
            "britain",
            f"{lat} 5 30 W",
            "bound for Falmouth",
            "bound for Falmouth",
            name=f"C{i}",
        )
        for i, lat in enumerate(("49 31 N", "49 32 N"))
    ]
    w.run(61)
    assert [v.crew is not None for v in ships] == [True, False]
    import pytest

    with pytest.raises(ValueError):
        K.crewed_settings_of({"cap": -1})
    with pytest.raises(ValueError):
        K.crewed_settings_of({"range_nm": 0})
    with pytest.raises(ValueError):
        K.crewed_settings_of("three")


def test_a_station_is_kept_on_the_players_ship_by_her_name_or_on_a_sail_by_her_kind():
    """The playtest of 2026-10-27: the tender's model ordered 'keep station two cables
    astern of the Amazon' and '... of the frigate', and both were refused ("No ship named
    ... is on the sea"); only 'the ship' was taken. The player's ship is kept station on by
    her own name and by her kind, and another sail by her kind, the nearest; the ship's own
    kind with no other of it near, and a name nobody bears, are refused as before."""
    w = hove_to_world()
    raven = put(
        w,
        "cutter",
        "britain",
        "49 30.2 N 5 30 W",
        "in company with the ship",
        "patrol off the Lizard within 5 miles",
        name="Raven",
    )
    put(w, "merchant brig", "britain", "49 31 N 5 31 W", "bound for Falmouth", name="Nancy")
    w.run(61)
    crew = raven.crew
    assert crew is not None and crew.shape == "full" and w.ship.name == "Amazon"
    w.run(60)  # her lookout's first sweep (a kind is taken among the sails in sight: 86)

    def flag(words: str) -> str | None:
        crew.ship.extra.pop("station", None)
        e = crew.submit(f"keep station two cables astern of {words}")
        if e.kind == "order.rejected":
            assert "is on the sea to keep station on" in e.text, e.text
            return None
        return (crew.ship.extra.get("station") or {}).get("flag")

    for words in ("the Amazon", "Amazon", "the frigate", "the ship"):
        assert flag(words) == "the ship", words
    nancy = w.vessels.find("Nancy")
    assert flag("the brig") == nancy.id and flag("the Nancy") == nancy.id
    assert flag("the cutter") is None and flag("the Victory") is None


def test_a_station_by_kind_is_kept_only_on_a_sail_in_sight_and_brig_is_no_brig_sloop():
    """Package 86's fold-in (the review of the owner's local work, section 3): the kind is
    matched only among the sails her lookout has in sight, where it had searched the whole
    sea by truth (a frigate nobody aboard could know of was taken); and 'brig' takes a
    merchant brig, not a brig-sloop, which 'sloop' and 'brig-sloop' take. A lugger
    thirty-five miles off is refused by her kind, out of sight, and by her name as a
    name that is no ship's (package 154; she had been taken by it, and steered for)."""
    w = hove_to_world()
    raven = put(
        w,
        "cutter",
        "britain",
        "49 30.2 N 5 30 W",
        "in company with the ship",
        "patrol off the Lizard within 5 miles",
        name="Raven",
    )
    harpy = put(w, "brig-sloop", "britain", "49 31 N 5 31 W", "bound for Falmouth", name="Harpy")
    belle = put(w, "lugger", "france", "48 55 N 5 30 W", "bound for Brest", name="Belle")
    w.run(121)
    crew = raven.crew
    assert crew is not None and crew.shape == "full"
    seen = {str(s.feature.modern) for s in crew.lookout.sightings if s.seen_as == "sail"}
    assert harpy.id in seen and belle.id not in seen

    def flag(words: str) -> str | None:
        crew.ship.extra.pop("station", None)
        e = crew.submit(f"keep station two cables astern of {words}")
        if e.kind == "order.rejected":
            assert "no sail of that kind is in sight" in e.text, e.text
            return None
        return (crew.ship.extra.get("station") or {}).get("flag")

    assert flag("the brig") is None  # a brig-sloop is no 'brig' of the order's words
    assert flag("the sloop") == harpy.id and flag("the brig-sloop") == harpy.id
    assert flag("the lugger") is None  # beyond her horizon: nobody aboard knows of her
    assert flag("the Belle") is None  # nor of her name, which no one here has learnt (package 154)


# ---------------------------------------------------------------------------
# Package 84, step 4: the coarse acts on a sleeping hull, the far course by the tracks
# ---------------------------------------------------------------------------


def _held_far_cutter(w, position, name="Raven"):
    """A King's cutter at far detail with a station held at her captain's (the seat's
    flag, as a fake through the doors sets it), lying at `position` with a free intent."""
    v = put(w, "cutter", "britain", position, "bound for Falmouth", name=name)
    w.world_order(f'ship "{name}": intent wait here for the frigate\'s orders')
    vessel, crew = K.station_world(w, name)
    assert crew.shape == "far" and vessel is v
    crew.captain.seated = True
    return v, crew


def test_the_far_shape_works_the_coarse_acts_on_her_dealings_and_the_one_registry():
    """Package 84, step 4 (the design's §2.5): a station on a sleeping hull works the acts
    that want no physics through her own grammar. Brought to an anchor in Carrick Road
    (the far body's anchor leg) she lies in Falmouth by her dealings; the boat sent ashore
    for the prices is a job of the port with the boat's time (hoisted out, the pull at the
    boat's pace, the business ashore, the pull back, hoisted in), two jobs under her hull's
    id, the price list aboard when the second runs; `go ashore` lands her captain at the
    quay by the same boat, who goes to the counting house and is heard there by spot, and
    `come aboard` fetches him by the boat again; an order of the deck is refused in words
    that name the coarse forms."""
    w = hove_to_world()
    falmouth = w.ports.find("Falmouth")
    v, crew = _held_far_cutter(w, falmouth.anchorage.position)
    e = crew.submit("come to an anchor", actor="the captain")
    assert e.kind == "ship.anchored" and v.plan[0][0] == "anchor"
    assert crew.dealings.coarse and crew.dealings.anchored
    assert crew.dealings.in_port() is not None and crew.dealings.in_port().id == "falmouth"
    # the deck's detail wants her awake; the refusal names what she can do
    e = crew.submit("take in the royals", actor="the captain")
    assert e.kind == "order.rejected" and "far detail" in e.text
    assert "go ashore" in e.text and "send the boat" in e.text
    # the boat for the prices: two jobs at the boat's times, nothing until they run
    n = len(list(crew.log))
    crew.submit("send the boat ashore for the prices", actor="the captain")
    away = [x for x in list(crew.log)[n:] if x.kind == "boat.away"]
    assert len(away) == 1 and "her hull sleeps" in away[0].text and "minutes" in away[0].text
    jobs = [j for j in crew.dealings.jobs if j.kind == "boat"]
    assert len(jobs) == 2 and all(j.hull == v.id for j in jobs)
    assert jobs[0].payload["stage"] == "ashore" and jobs[1].payload["stage"] == "back"
    assert crew.dealings.boat.away and "falmouth" not in crew.dealings.price_lists
    assert [x.kind for x in list(crew.log)[n:] if x.kind.startswith("boat.")] == ["boat.away"]
    w.run(jobs[0].due_tick - w.clock.tick + 1)
    assert [x.kind for x in list(crew.log)[n:] if x.kind.startswith("boat.")] == [
        "boat.away",
        "boat.ashore",
    ]
    w.run(jobs[1].due_tick - w.clock.tick + 1)
    kinds = [x.kind for x in list(crew.log)[n:]]
    assert kinds.count("boat.alongside") == 1 and "market.prices" in kinds
    assert "falmouth" in crew.dealings.price_lists and not crew.dealings.boat.away
    # the world's ports carry no boat of hers: the jobs were hers alone
    assert not [j for j in w.dealings.jobs if j.kind == "boat"]
    # her captain ashore by the boat, to the counting house, heard there, and fetched back
    n = len(list(crew.log))
    crew.submit("go ashore", actor="the captain")
    assert crew.dealings.boat.away and crew.dealings.boat.errand == "landing"
    assert crew.submit("come aboard", actor="the captain").kind == "order.rejected"
    w.run(3 * 3600)
    landed = [x for x in list(crew.log)[n:] if x.kind == "person.ashore"]
    assert len(landed) == 1 and not crew.dealings.boat.away
    captain = next(p for p in crew.people.people if p.station == "captain")
    assert captain.name in landed[0].text and captain.hull is None
    assert captain.port == "falmouth" and captain.where == "shore"
    assert captain.home == v.id and not captain.aboard
    n = len(list(crew.log))
    crew.submit("go to the counting house", actor="the captain")
    crew.submit("say good day to you all", actor="the captain")
    said = {x.kind: x.text for x in list(crew.log)[n:]}
    assert "counting house" in said["person.moved"]
    assert "ashore at Falmouth, at the counting house" in said["agent.spoke"]
    n = len(list(crew.log))
    crew.submit("come aboard", actor="the captain")
    assert crew.dealings.boat.away and crew.dealings.boat.errand == "fetch"
    w.run(3 * 3600)
    assert [x.kind for x in list(crew.log)[n:] if x.kind == "person.came"]
    assert captain.hull == v.id and captain.aboard and not crew.dealings.boat.away


def test_the_far_course_for_a_port_is_laid_by_the_tracks_and_ends_at_her_anchor():
    """Package 84, step 4: `shape a course for <port>` on a sleeping hull is the planner's
    passage for it (the far brain's own way), out of the port she lies in by its track to
    sea, by the common tracks where the straight line is not clear of the shore, in by the
    port's track from the sea to its anchorage, where the plan's last leg is the anchor;
    the line names the marks. The port she weighs from is no mark to anchor at. A place of
    the chart is one leg as before."""
    w = hove_to_world()
    falmouth = w.ports.find("Falmouth")
    v, crew = _held_far_cutter(w, falmouth.anchorage.position)
    crew.submit("come to an anchor", actor="the captain")
    crew.submit("weigh", actor="the captain")
    e = crew.submit("shape a course for Plymouth", actor="the captain")
    assert e.kind == "helm.set" and "by the tracks" in e.text and e.data["port"] == "plymouth"
    assert v.plan[-1] == ("anchor", "plymouth")
    assert not any(leg[0] == "anchor" for leg in v.plan[:-1])
    names = [leg[2] for leg in v.plan if len(leg) > 2]
    assert "Carrick Road" not in names and names[-1] == "the anchorage in the Sound"
    assert names[0] == falmouth.tracks["to_sea"][0] or len(names) > 3
    assert "the anchorage in the Sound" in e.text
    e = crew.submit("shape a course for the Lizard", actor="the captain")
    assert e.kind == "helm.set" and v.plan == [("to", v.plan[0][1], "the Lizard")]


def test_fault_135_a_far_course_for_the_port_she_lies_in_comes_to_an_anchor_where_she_lies():
    """Fault 135, the far order (the lead's ruling of 18 December, 22:34 UTC): a ship at far
    detail lying in Carrick Road, where the Fly lies, ordered `shape a course for Falmouth`
    is arrived there (`Planner.arrived`, by her figures from her ship file) and is laid the
    anchorage alone, not the port's track from the sea whole. OLD (the trunk and f93bb29d):
    `port_course` handed the planner no figures, and she was laid out past Pendennis Point to
    49 52 N 5 06 W and back by the outer road."""
    w = hove_to_world()
    falmouth = w.ports.find("Falmouth")
    v, crew = _held_far_cutter(w, "50 09.9 N 5 02.3 W")
    e = crew.submit("shape a course for Falmouth", actor="the captain")
    assert e.kind == "helm.set" and "by the tracks" in e.text and e.data["port"] == "falmouth"
    assert v.plan[-1] == ("anchor", "falmouth"), v.plan
    names = [leg[2] for leg in v.plan if len(leg) > 2]
    assert names == ["Carrick Road"], v.plan
    # no leg farther from the anchorage than she lies
    here = bearing_and_distance(v.position, falmouth.anchorage.position)[1]
    assert all(
        bearing_and_distance(leg[1], falmouth.anchorage.position)[1] <= here
        for leg in v.plan
        if leg[0] == "to"
    ), v.plan


def test_a_held_stations_far_body_lies_to_at_the_plans_end_and_is_not_taken_off_the_sea():
    """Package 84, step 4: a far body whose captain's station is held is that station's to
    end, not the sea's: at the plan's last mark she lies to, said once in her log
    (`plan.ended`, notable), where a vessel of her own was done and gone; with the station
    released she is taken off the sea at her plan's end as before."""
    w = hove_to_world()
    v, crew = _held_far_cutter(w, "49 40 N 5 40 W")
    mark = v.position.advanced(0.0, 2.0 * units.CABLE)
    v.plan = [("to", mark, "a mark")]
    n = len(list(crew.log))
    w.run(900)
    assert not v.done and v.plan == [("lie_to", float("inf"))]
    ended = [x for x in list(crew.log)[n:] if x.kind == "plan.ended"]
    assert len(ended) == 1 and "a mark" in ended[0].text and ended[0].data["mark"] == "a mark"
    assert v.station_held()
    crew.captain.seated = False
    assert not v.station_held()
    v.plan = [("to", v.position.advanced(0.0, 2.0 * units.CABLE), "a mark")]
    w.run(900)
    assert v.done


def test_the_seat_on_another_ship_honours_the_scenarios_crewed_budget():
    """Package 84, step 4 (found on the way): `station_world` read the build machine's
    constants and promoted a ship within the range under a scenario whose cap was nought;
    it reads the budget the scenario or the flags set, as the switch does."""
    w = hove_to_world()
    w.crewed_settings = {"cap": 0}
    b = put(
        w, "merchant brig", "britain", "49 32 N 5 31 W", "bound for Falmouth", "bound for Falmouth"
    )
    assert nm_between(w.position, b.position) < K.CREWED_NM
    _, crew = K.station_world(w, "X")
    assert crew.shape == "far" and b.detail == "far"  # asleep: near by distance (step 6)


def test_a_word_said_as_a_person_ashore_reaches_another_ships_captain_landed_there():
    """Package 84, step 4 (the design's §2.12, steps 5 and 6): the director's `say as` for a
    person ashore is heard by whoever of any hull is at his place of his port, the player's
    ship a day's sail off (package 66 refused it beyond a boat's reach of the player's ship),
    and a free line in his mouth is his own act by the rule of reach: the packet he keeps
    given to the cutter's captain at the counting house, in that captain's keeping (the
    keeper told from the player's own master of the same id by his home hull), and aboard
    the cutter with him when her boat fetches him; nobody at his place is still refused in
    words."""
    from freesail.world import things as TH

    w = hove_to_world()
    falmouth = w.ports.find("Falmouth")
    assert nm_between(w.position, falmouth.anchorage.position) > 30
    v, crew = _held_far_cutter(w, falmouth.anchorage.position)
    crew.submit("come to an anchor", actor="the captain")
    w.world_order('person: make "Mr Gill", a merchant, ashore at Falmouth, at the counting house')
    w.world_order("aboard: a sealed packet, in the keeping of Mr Gill")
    e = w.world_order('say as Mr Gill: "A fine morning."')
    assert e.data["result"] == "refused" and "nobody can hear Mr Gill" in e.text
    crew.submit("go ashore", actor="the captain")
    w.run(3 * 3600)
    crew.submit("go to the counting house", actor="the captain")
    skipper = next(p for p in crew.people.people if p.station == "captain")
    assert skipper.ashore_at == "counting_house" and skipper.port == "falmouth"
    e = w.world_order('say as Mr Gill: "A fine morning, Captain."')
    assert e.data["result"] == "done" and skipper.name in e.text
    packet = next(t for t in w.registry.things if "packet" in t.name)
    e = w.world_order(f"say as Mr Gill: give the packet to {skipper.name}")
    assert e.data["result"] == "done"
    line = [x for x in w.log if x.kind == "free.line"][-1]
    assert line.data["spoken_as"] and line.data["moved"] and line.data["to"] == skipper.name
    assert "gave the packet" in line.text and f"in {skipper.name}'s keeping" in line.text
    assert packet.keeper == skipper.id == "master" and packet.keeper_home == v.id
    assert TH.keeper_of(w, packet) is skipper and TH.kept_by(w, skipper) == [packet]
    assert TH.kept_by(w, w.people.find("master")) == []  # the player's master, the same id
    crew.submit("come aboard", actor="the captain")
    w.run(3 * 3600)
    assert skipper.aboard and skipper.hull == v.id
    assert TH.place_of(w, packet)[3] == v.id and "keeping" in TH.where_words(w, packet)


# ---------------------------------------------------------------------------
# Package 84, step 5: the ship persists, sleep and wake in place of drop and remake
# ---------------------------------------------------------------------------


def _asleep(w, b) -> None:
    """Sail her beyond the range by an intent away from the ship until she sleeps."""
    w.world_order(f'ship "{b.name}": intent bound for 49 30 N 6 30 W')
    for _ in range(400):
        w.run(60)
        if b.crew is not None and b.crew.shape == "far":
            return
    raise AssertionError("not demoted")


def test_a_ship_demoted_sleeps_with_her_damage_and_wakes_the_same_ship(tmp_path):
    """Package 84, step 5 (the design's §2.6): the demotion is a sleep, not a drop. A brig
    promoted beside the frigate, holed below the water with a gun dismounted and three men
    wounded, sails beyond the range: her World is kept in the far shape with the physics
    off, her company stays in the one registry, the far body's record has her damage
    summed (`Vessel.damage`: the wounded, the gun, the hole), and her line says she is
    asleep; the far body moves her and the kept ship mirrors it. Brought near again she
    wakes without being remade: the same ship object, the hole, the gun and the wounded as
    she left them, her line saying she is at full detail again. A checkpoint written while
    she sleeps carries her World and wakes it alike. A vessel gone from the sea gives up
    her World and her people."""
    from freesail.combat import hits as H

    w = hove_to_world()
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    w.run(61)
    crew = b.crew
    assert crew is not None and crew.shape == "full"
    ship = crew.ship
    hers = [p for p in w.registry.persons() if p.home == b.id]
    # package 75, SW-4 (Build-Ships.md §8.4): the merchant brig's own people, six (the master,
    # the mate and the second mate, the boatswain, the carpenter, a boy), where she sailed the
    # brig-sloop's file and mustered its eleven, a commander and a sergeant of marines among
    # them (old: `>= 8`)
    assert len(hers) >= 6
    muster = ship.extra["crew"]
    for s in muster.sailors[:3]:
        s.hurt = "wounded"
    H.damage_of(ship).holes.append({"side": "larboard", "below": True, "x_m": 3.0})
    gun = next(iter(ship.guns.values()))
    gun.dismounted = True
    _asleep(w, b)
    assert b.crew is crew and crew.shape == "far" and b.detail == "far"  # near by distance
    assert b.id in w.vessels.crewed_ids and b not in K.crewed(w)
    assert [p for p in w.registry.persons() if p.home == b.id] == hers
    assert b.damage["wounded"] == 3 and b.damage["killed"] == 0
    assert b.damage["dismounted"] == 1 and b.damage["holes"] == 1 and b.damage["holes_below"] == 1
    said = [e for e in crew.log if e.kind == "crew.demoted"]
    assert said and "asleep" in said[-1].text and said[-1].data["asleep"]
    assert said[-1].severity.value == "routine"  # no station to tell
    p0 = crew.position
    w.run(600)
    assert crew.position != p0 and crew.position == b.position
    assert crew.ship is ship and not any(e.kind == "crew.promoted" for e in list(crew.log)[-20:])
    # a checkpoint written while she sleeps carries her World, asleep, and wakes it alike
    path = replay_mod.write_checkpoint(w, tmp_path / "asleep.ckpt")
    _, c = replay_mod.read_checkpoint(path)
    cb = c.vessels.get(b.id)
    assert cb.crew is not None and cb.crew.shape == "far" and cb.damage == b.damage
    # near again: awake, the same ship, her damage as she left it
    for world, vessel in ((w, b), (c, cb)):
        vessel.position = world.position.advanced(0.0, 3.0 * units.NAUTICAL_MILE)
        world.run(61)
        assert vessel.crew.shape == "full"
    assert crew.ship is ship
    assert sum(1 for s in muster.sailors if s.hurt == "wounded") == 3
    assert len(H.damage_of(crew.ship).holes) == 1 and gun.dismounted
    woke = [e for e in crew.log if e.kind == "crew.promoted"]
    assert len(woke) == 2 and "at full detail again" in woke[-1].text
    assert cb.crew.ship.extra["crew"] is not muster
    assert sum(1 for s in cb.crew.ship.extra["crew"].sailors if s.hurt == "wounded") == 3
    # gone from the sea, she gives up her World and her people
    b.done = True
    w.run(60)
    assert b.crew is None and not [p for p in w.registry.persons() if p.home == b.id]
    assert b.id not in w.vessels.crewed_ids


def test_a_ship_woken_keeps_her_streams_and_her_sail_follows_the_plans_word():
    """Package 84, step 5: woken, a ship's `Rng` is the one she had (her streams continue,
    where the remake began them again: the design's §3.3 names what may move by it), and
    her sail is set as the far body's word only where the plan changed it while she slept
    (reefed for weather asleep, she wakes under reefed topsails)."""
    w = hove_to_world()
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    w.run(61)
    crew = b.crew
    rng = crew.rng
    drawn = crew.rng.stream("muster").random()
    _asleep(w, b)
    b.sail_state = "under reefed topsails"
    b.position = w.position.advanced(0.0, 3.0 * units.NAUTICAL_MILE)
    K.promote(w, b)  # as the switch does at its minute
    assert crew.shape == "full" and crew.rng is rng
    assert crew.rng.stream("muster").random() != drawn
    assert K._sail_state_of(crew) == "under reefed topsails"  # before her captain's judgement
    w.run(61)
    assert crew.shape == "full"


def _near_again(w, b) -> None:
    """Brought three miles from the ship and woken by the switch at its next minute."""
    b.position = w.position.advanced(0.0, 3.0 * units.NAUTICAL_MILE)
    w.run(61)
    assert b.crew.shape == "full"


def test_fault_282_a_ship_woken_again_believes_herself_where_she_is():
    """Carried fault 282: her account is set to the truth at every waking, and stays there.
    Her log-board from before she slept was left in hand, and in her first second awake the
    whole of her sleep was run on at her last logged speed: after an hour asleep she woke
    6.0 miles out the second time and 6.3 the third, where her first waking was exact. Now
    she wakes within a quarter of a mile, and ten minutes on is within half a mile."""
    w = hove_to_world()
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    w.run(61)
    crew = b.crew

    def out() -> float:
        return nm_between(crew.navigation.account_now(), crew.position)

    assert out() < 0.05  # her first waking, as it was
    for _ in range(2):
        w.run(600)
        _asleep(w, b)
        assert crew.navigation._n > 0  # a board in hand
        w.run(3600)
        assert crew.shape == "far"
        _near_again(w, b)
        assert out() < 0.25
        w.run(600)
        assert out() < 0.5


def test_fault_282_a_waking_draws_one_figure_from_her_own_reckoning_and_from_no_other_ships():
    """Carried fault 282: laying her board down draws the steering's error, one figure, from
    the waking ship's own "reckoning" stream. No stream of the player's ship is drawn from,
    nor of another crewed ship beside her, nor any other of her own."""
    w = hove_to_world()
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    put(w, "brig-sloop", "britain", "49 31 N 5 27 W", "bound for Falmouth", "bound for Falmouth")
    w.run(661)
    crew = b.crew
    assert len(w.hulls) == 3 and crew.shape == "full"
    K.demote(w, b)
    b.position = w.position.advanced(0.0, 9.0 * units.NAUTICAL_MILE)  # beyond the range
    w.run(1200)
    assert crew.shape == "far"

    def drawn() -> dict[tuple[str, str], object]:
        streams = {}
        for hid, hull in w.hulls.items():
            for name in hull.rng.stream_names():
                streams[hid, name] = hull.rng.stream(name).getstate()
        return streams

    before = drawn()
    assert len({hid for hid, _ in before}) == 3
    expected = random.Random()
    expected.setstate(before[b.id, "reckoning"])
    expected.gauss(0.0, 1.0)
    K.promote(w, b)
    after = drawn()
    assert {key for key in after if after[key] != before.get(key)} == {(b.id, "reckoning")}
    assert after[b.id, "reckoning"] == expected.getstate()
    # and her sleep of twenty minutes is not run on (it was, two miles, in the next second)
    w.run(1)
    assert nm_between(crew.navigation.account_now(), crew.position) < 0.25


def test_fault_282_a_ship_who_sleeps_at_her_noon_wakes_where_she_is():
    """Carried fault 282, the board empty at her sleep: her noon is worked on the first
    second of a minute, and the ships are put to sleep on that same second. Nothing is on
    her board then for the waking to lay down, and the time asleep was owed all the same:
    two hours asleep, she was 13.0 miles out a minute after she woke, with her board laid
    down first and no more. Her next board is begun at her waking, and with it all that is
    worked from its beginning: the board in hand on the slate, its hours, and the tide the
    master allows for them."""
    w = make_world(
        7,
        "data/ships/frigate-36.yaml",
        Scenario(
            start_time=datetime(1805, 6, 12, 12, 29),
            wind_from_deg=270.0,
            wind_speed_kn=14.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": 49.5, "lon_deg": -5.5},
            region="channel-west",
            nation="britain",
        ),
    )
    w.submit("set plain sail")
    w.submit("heave to")
    b = put(
        w, "merchant brig", "britain", "49 33 N 5 30 W", "bound for Falmouth", "bound for Falmouth"
    )
    w.run(61)
    crew, nav = b.crew, b.crew.navigation
    while not [e for e in crew.log if e.kind == "reckoning.noon"]:
        w.run(1)
        assert w.clock.tick < 1200
    assert w.clock.ship_time.second == 0 and nav._n == 0  # her board worked this second
    K.demote(w, b)
    b.position = w.position.advanced(0.0, 9.0 * units.NAUTICAL_MILE)  # beyond the range
    w.run(7200)
    assert crew.shape == "far" and nav._n == 0
    _near_again(w, b)
    woke = [e for e in crew.log if e.kind == "crew.promoted"][-1].tick
    w.run(60)
    assert nm_between(nav.account_now(), crew.position) < 0.25
    w.run(1140)  # past a quarter of an hour, when the tide of it is summed
    assert nm_between(nav.account_now(), crew.position) < 0.5
    first = next(x for x in [*nav.reckoning.slate, nav._in_hand()] if x["kind"] == "board")
    assert first["from"] == woke
    boards = [x for x in [*nav.reckoning.slate, nav._in_hand()] if x["kind"] == "board"]
    awake_h = (w.clock.tick - woke) / 3600.0
    assert sum(x["hours"] + x["hove_to_h"] for x in boards) <= awake_h + 0.01
    for i in (0, 1):  # no stream of the book's is over four knots here
        assert abs(sum(x["tide"][i] for x in boards)) <= 4.0 * awake_h


# -- step 7: the cap's order with a stationed hull; a hull at anchor awake ------------------


def test_the_cap_holds_a_stationed_hull_before_a_nearer_one_and_always_when_the_scenario_says():
    """The design's 2.6 (the owner's decision 3): the cap's order is a ship in dealings, then
    a hull with a stationed person, then the nearest; a stationed hull within the range takes
    the place of the farthest crewed ship of a lower rank when the cap is full, and under
    `crewed: {stationed: always}` she is awake whatever her distance."""
    w = hove_to_world()
    ships = [
        put(
            w,
            "merchant brig",
            "britain",
            f"{lat} 5 30 W",
            "bound for Falmouth",
            "bound for Falmouth",
            name=f"B{i}",
        )
        for i, lat in enumerate(["49 31 N", "49 32 N", "49 33 N", "49 33.5 N"])
    ]
    w.run(61)
    assert [v.id for v in K.crewed(w)] == [v.id for v in ships[:3]] and ships[3].crew is None
    # a station seated on the farthest within the range: her hull is made asleep (the cap is
    # full) and takes the farthest idle ship's place at the next switch
    _, crew = K.station_world(w, "B3")
    assert crew.shape == "far" and ships[3].crew is crew

    from unittest.mock import MagicMock

    seated = MagicMock(name="a seat's harness")  # a person stationed on her, told nothing
    seated.agent.released = False
    crew.agents["captain"] = seated
    w.run(60)
    assert [v.id for v in K.crewed(w)] == [ships[0].id, ships[1].id, ships[3].id]
    assert ships[2].crew.shape == "far"
    # the ship fifteen miles off: beyond the range every hull sleeps but the stationed one
    # under `stationed: always`; by the cap alone she sleeps as any
    from freesail.world.geo import parse_position

    w._position = parse_position("49 48 N 5 30 W")
    w.crewed_settings = {"stationed": "always"}
    assert K.stationed_always(w)
    w.run(60)
    assert [v.id for v in K.crewed(w)] == [ships[3].id] and ships[0].crew.shape == "far"
    w.crewed_settings = {}
    w.run(60)
    assert not K.crewed(w) and ships[3].crew.shape == "far"  # by the range alone again


def test_a_station_may_be_seated_on_a_ship_at_anchor_and_she_is_awake_under_the_cap():
    """The owner's decision 6 (package 84, step 7): a hull at anchor or in port may be awake;
    `station_world` no longer refuses her for her state."""
    from freesail.world import brains as B

    w = hove_to_world()
    b = put(
        w,
        "merchant brig",
        "britain",
        "49 33 N 5 30 W",
        "bound for Falmouth",
        "bound for Falmouth",
        name="Anchored",
    )
    B.resolve_state(b, "at anchor", b.brain)
    b.brain.state = "at anchor"
    _, crew = K.station_world(w, "Anchored")
    assert crew is b.crew and crew.shape == "full" and b.detail == "crewed"
    w.run(120)
    assert b.crew.shape == "full"  # not demoted for her anchor


# -- step 10: the drivers follow a hull --------------------------------------------------------


def _frigate_and_the_brig_x_on_the_sea():
    """The frigate hove to with the brig X put on the sea by world orders and promoted
    beside her, as the replay and the world-orders tests make her."""
    w = hove_to_world()
    w.record_driver("routine", "driver.book", "The book of standing orders begins empty.")
    e = w.world_order(
        'ship: a merchant brig "X" of Britain at 49 33 N 5 30 W, bound for Falmouth', "t"
    )
    assert e.data["result"] == "done", e.text
    assert w.world_order('ship "X": intent bound for Falmouth', "t").data["result"] == "done"
    w.run(61)
    b = w.vessels.find("X")
    assert b.crew is not None and b.crew.shape == "full"
    return w, b, b.crew


def test_the_drivers_follow_a_hull_and_the_players_ship_sails_on_as_another():
    """Package 84, step 10 (82's §11): `follow "X"` moves the drivers' centre to her hull:
    the World's names read her by default (her position, her ship, her log, her readings),
    `is_followed` is hers and the shared tick runs for her; the player's ship ticks on as
    another hull, her vessel on the sea mirrored from her own hull and not from the
    followed; `follow "the ship"` brings the drivers back; the line is the driver's and a
    replay gives it again."""
    from freesail.api import queries

    w, b, hull = _frigate_and_the_brig_x_on_the_sea()
    players = w.players
    assert w.followed == "the ship" and w.own is players and w.is_followed
    assert w.followed_words == w.ship.name
    e = w.follow("X")
    assert e.kind == "driver.follow" and e.actor == "driver" and "Following the X" in e.text
    assert w.followed == b.id and w.own is hull and w.is_followed and hull.is_followed is not False
    assert w.ship is hull.ship and w.position == hull.position and w.log is hull.log
    assert w.players is players and w.vessels is players.vessels  # the sea stays hers
    assert w.followed_words == "X"
    snap = queries.snapshot(w)
    assert snap["ship"]["name"] == hull.ship.name == "X"  # the browser draws her
    before = players.position
    w.run(120)
    own = w.vessels.own
    assert own.crew is players and own.position == players.position != before
    assert own.position != hull.position and own.name == players.ship.name
    assert players.clock is w.clock and len(players.log) > 0
    e = w.follow("the ship")
    assert w.followed == "the ship" and w.own is players and e.kind == "driver.follow"
    with pytest.raises(ValueError, match="No ship named"):
        w.follow("Nobody")


def test_a_follow_is_journaled_as_the_drivers_line_and_replays():
    import json

    from freesail.api.session import ship_factory
    from freesail.core import replay

    w, b, hull = _frigate_and_the_brig_x_on_the_sea()
    w.follow("X")
    w.run(300)
    w.submit("set the royals")  # an order to the followed hull: hers
    assert any(e.text == "Order: set the royals." for e in hull.log)
    assert not any(e.text == "Order: set the royals." for e in w.players.log)
    w.run(300)
    data = json.loads(json.dumps(w.save()))
    assert any(e.get("line", {}).get("kind") == "driver.follow" for e in data["inputs"])
    copy = replay.replay(data, ship_factory)
    assert copy.followed == b.id and copy.log.digest() == w.log.digest()
    assert copy.players.log.digest() == w.players.log.digest()


def test_the_pace_rules_open_samples_name_every_hulls_station_once():
    from unittest.mock import MagicMock

    from freesail.agents.harness import all_agents

    w, b, hull = _frigate_and_the_brig_x_on_the_sea()
    w.agents["captain"] = MagicMock(name="the player's captain")
    hull.agents["captain"] = MagicMock(name="her captain")
    names = [name for name, _h, _w in all_agents(w)]
    assert names == ["captain", "captain of X"]
    w.follow("X")
    names = [name for name, _h, _w in all_agents(w)]
    assert sorted(names) == ["captain", f"captain of {w.players.ship.name}"]


def test_a_held_stations_own_course_ends_with_the_plans_last_mark_said_as_before():
    """Package 118, item 4, kept to the director's course (the reader of 2026-11-19): a
    station holding a far hull steers her by the far shape's own road, and at the end of her
    course she lies to with the plan's last mark said to the station (`plan.ended`), as
    before; the director's course's own ending does not take that line from her."""
    w = hove_to_world()
    v, crew = _held_far_cutter(w, "49 40 N 5 40 W")
    e = crew.submit("steer north", actor="the captain")
    assert e.kind == "helm.set", e.text
    n = len(list(crew.log))
    w.run(12 * 3600)
    assert v.plan[:1] == [("lie_to", float("inf"))] and not v.done and v.station_held()
    ended = [x.text for x in list(crew.log)[n:] if x.kind == "plan.ended"]
    assert len(ended) == 1 and ended[0].startswith("The plan's last mark reached"), ended


@pytest.mark.parametrize("how", ["paused", "lent"])
@pytest.mark.parametrize(
    "intent", ["trade 40 tons of tin from Falmouth to Brest", "bound for Brest"]
)
def test_a_far_ship_whose_captain_is_paused_is_not_traded_sailed_or_put_out(intent, how):
    """The door's reader on e8264afb (nudge 594). A merchant asleep far off at Brest, a model at her
    captain's station and paused, or its deck lent: her log said that the one standing in neither
    trades nor sails her from port, and some hours on her tin was sold, brandy bought and she was
    under way; bound for Brest alone, she was put out of the world as gone in. Far off she is worked
    by another road than near, and the stand-in is held there too. Woken, she is as she was left."""
    from freesail.agents import Fake, Harness, SamplingPolicy, reply, tools
    from freesail.agents.agent import captain as captain_station

    w = hove_to_world()
    brest = w.ports.ports["brest"]
    at = brest.anchorage.position
    v = put(w, "merchant brig", "britain", at, "bound for Brest", intent, name="Nancy")
    vessel, crew = K.station_world(w, "Nancy")
    assert crew.shape == "far" and vessel is v
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    h = Harness(crew, captain_station(policy, 10**6, world=crew), Fake([reply("")], loop=True))
    h.start()
    if how == "paused":
        h.pause("a test")
    else:
        tools.call(crew, "captain", "hand_over", {"note": "to sleep"})
    assert crew.captain.stand_in and not v.station_held() and v.captain_seated()
    sold = dict(brest.market.net_sold)

    def as_she_was():
        assert v in w.vessels.vessels and not v.done and not v.brain.intent.done
        assert dict(brest.market.net_sold) == sold
        assert K.bearing_and_distance(at, v.position)[1] < 1852.0

    w.run(180)
    assert v.brain.state == "in port"
    v.brain._state_entered = -(10**6)  # her business done, and her wait out
    w.run(1800)
    as_she_was()
    v.plan = []  # and a course run out under him is not the end of her
    w.run(120)
    as_she_was()
    K.promote(w, v)
    assert crew.shape == "full" and crew.agents["captain"] is h
    w.run(120)
    as_she_was()


@pytest.mark.slow
def test_awake_too_the_one_standing_in_ends_no_voyage_of_a_paused_captain():
    """Package 134's builder on fcac3956 (nudge 620). Awake at her berth, he who stood in had her
    anchored there and marked the voyage as ended, within five minutes, which asleep he does not.
    It is the captain's to end: she lies at her anchor two hours with it open, and when he has let
    go her own captain ends it."""
    from freesail.agents import Fake, Harness, SamplingPolicy, reply
    from freesail.agents.agent import captain as captain_station

    w = hove_to_world()
    at = w.ports.ports["brest"].anchorage.position
    v = put(w, "merchant brig", "britain", at, "bound for Brest", "bound for Brest", name="Nancy")
    _, crew = K.station_world(w, "Nancy")
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    h = Harness(crew, captain_station(policy, 10**6, world=crew), Fake([reply("")], loop=True))
    h.start()
    h.pause("a test")
    w.run(600)
    for _ in range(120):
        K.promote(w, v)  # kept awake, far as she is
        w.run(60)
        assert not v.brain.intent.done and crew.captain.stand_in
    assert crew.at_anchor and crew.captain.state == "in port"
    assert K.bearing_and_distance(at, crew.position)[1] < 1852.0
    h.stand_down("enough", by="its own word")
    for _ in range(3):
        K.promote(w, v)
        w.run(60)
    assert crew.captain.intent.done and not v.done


@pytest.mark.parametrize("how", ["paused", "lent"])
def test_a_far_ship_that_reaches_her_last_mark_under_a_paused_captain_lies_to_there(how):
    """The door's reader on c60ee3da (nudge 607): a course runs out by its last mark being reached,
    and there too she was put out of the world where the holder of her captain's station had not
    the deck. The test beside this one only empties her plan."""
    from freesail.agents import Fake, Harness, SamplingPolicy, reply, tools
    from freesail.agents.agent import captain as captain_station

    w = hove_to_world()
    v = put(w, "merchant brig", "britain", "49 10 N 6 20 W", "bound for Falmouth", name="Nancy")
    w.world_order('ship "Nancy": intent wait here')
    _, crew = K.station_world(w, "Nancy")
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    h = Harness(crew, captain_station(policy, 10**6, world=crew), Fake([reply("")], loop=True))
    h.start()
    mark = v.position.advanced(180.0, 0.3 * 1852.0)  # to leeward of her, a few minutes off
    v.plan = [("to", mark, "the mark")]
    if how == "paused":
        h.pause("a test")
    else:
        tools.call(crew, "captain", "hand_over", {"note": "to sleep"})
    assert crew.shape == "far" and not v.station_held()
    for _ in range(30):
        w.run(60)
        if v.done or v.plan[:1] != [("to", mark, "the mark")]:
            break
    assert not v.done and v in w.vessels.vessels
    assert v.plan[:1] == [("lie_to", float("inf"))]
    assert K.bearing_and_distance(v.position, mark)[1] < 0.2 * 1852.0
    w.run(60)
    assert [e.text for e in crew.log if e.kind == "plan.ended"][
        -1:
    ] != []  # for him, when he is back


def _drawn_and_held(station="captain"):
    """A ship the business drew, asleep far from us, a model at `station` in her: (the world, her
    body, her World, the harness)."""
    from freesail.agents import Fake, Harness, SamplingPolicy, reply
    from freesail.agents.agent import captain as captain_station
    from freesail.agents.agent import officer as officer_station

    w = world_at(49.5, -5.5, business="on")
    live = {v.id: v for v in w.vessels.vessels}
    ours = [live[d.id] for d in w.business.drawn if d.id in live]
    v = next(v for v in ours if v.brain is not None and v.brain.intent.kind == "trade")
    _, crew = K.station_world(w, v.name)
    make = captain_station if station == "captain" else officer_station
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    h = Harness(crew, make(policy, 10**6, world=crew), Fake([reply("")], loop=True))
    h.start()
    return w, v, crew, h


@pytest.mark.parametrize("how", ["steer west", "heave to", "paused", "an officer"])
def test_a_ship_with_a_station_held_in_her_is_not_put_out_at_the_regions_edge(how):
    """Carried fault 399 (nudge 599). A model captain steered his brig, which the business had
    drawn, over the region's edge: fourteen minutes on she was out of the world, with nothing said
    to him, and his station stood as held in a ship that was not there. For the player's own ship
    there is no edge. She sails on, or lies there; when he lets go she is the business's again."""
    from freesail.world.business import Position

    w, v, crew, h = _drawn_and_held("officer" if how == "an officer" else "captain")
    south, _north, west, _east = w.business.bounds
    v.position = Position(49.2, west - 0.06)
    assert not w.business.inside(v.position, 1.0)
    if how in ("steer west", "heave to"):
        assert crew.submit(how, actor="the captain").kind in ("helm.set", "ship.hove_to")
    else:
        v.plan = [("to", Position(49.2, west - 2.0), "a course W")]
    if how == "paused":
        h.pause("a test")
    drawn = next(d for d in w.business.drawn if d.id == v.id)
    w.run(1200)
    assert not v.done and v in w.vessels.vessels and v.id in w.hulls and not drawn.ended
    v.plan = []  # her course run out, out there
    w.run(180)
    assert not v.done and v in w.vessels.vessels and not drawn.ended
    h.stand_down("enough", by="its own word")
    v.plan = [("to", Position(49.2, west - 2.0), "a course W")]
    w.run(180)
    assert v.done and drawn.ended == "left at the edge" and v.id not in w.hulls


def _with_an_officer(w, where, goal, intent):
    """A merchant asleep far off at `where`, a model officer in her under the rules' captain."""
    from freesail.agents import Fake, Harness, SamplingPolicy, reply
    from freesail.agents.agent import officer as officer_station

    v = put(w, "merchant brig", "britain", where, goal, intent, name="Nancy")
    _, crew = K.station_world(w, "Nancy")
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    h = Harness(crew, officer_station(policy, 10**6, world=crew), Fake([reply("")], loop=True))
    h.start()
    return v, crew, h


@pytest.mark.parametrize("intent", ["bound for Brest", "trade tin"])
def test_a_voyage_done_under_an_officer_puts_no_ship_out_till_he_lets_go(intent):
    """The business's other road (nudge 599): a passage ended in her port, or a trader with no
    cargo home, was gone from the sea with a model officer stationed in her. Kept for him, the
    trader sold her cargo again every minute (the play's reader on 1d6a3639): it is sold once."""
    w = hove_to_world()
    brest = w.ports.ports["brest"]
    trade = intent == "trade tin"
    words = "trade 40 tons of tin from Falmouth to Brest" if trade else intent
    v, crew, h = _with_an_officer(w, brest.anchorage.position, "bound for Brest", words)
    for other in [k for k in w.ports.ports if k != "brest"]:
        del w.ports.ports[other]  # no market but this, and no cargo home
    w.run(180)
    v.brain._state_entered = -(10**6)  # her business done, and her wait out
    w.run(1200)
    assert v.brain.intent.done and not v.done and v in w.vessels.vessels
    assert brest.market.net_sold.get("tin", 0.0) == (40.0 if trade else 0.0)
    K.promote(w, v)  # woken and asleep again
    w.run(300)
    assert not v.done and brest.market.net_sold.get("tin", 0.0) == (40.0 if trade else 0.0)
    h.stand_down("enough", by="its own word")
    w.run(180)
    assert v.done and v not in w.vessels.vessels


@pytest.mark.parametrize("then", ["let go", "a new intent"])
def test_a_course_ended_at_sea_under_an_officer_is_the_end_of_her_when_he_lets_go(then):
    """The same reader's should: inside the region she lay to for ever, the officer gone. With
    another voyage given her in the meantime she makes it."""
    w = hove_to_world()
    v, crew, h = _with_an_officer(w, "49 10 N 6 20 W", "bound for Falmouth", "bound for Falmouth")
    w.run(60)
    v.plan = [("to", v.position.advanced(180.0, 0.2 * 1852.0), "the mark")]
    w.run(1200)
    assert not v.done and v.plan == [("lie_to", float("inf"))] and v.voyage_over()
    if then == "a new intent":
        w.world_order('ship "Nancy": intent bound for Plymouth')
        w.run(60)
        assert not v.voyage_over() and v.plan[0][0] == "to"
    h.stand_down("enough", by="its own word")
    w.run(180)
    assert v.done is (then == "let go")


@pytest.mark.parametrize("ended", ["in port", "at sea"])
def test_a_course_given_her_after_her_voyage_is_another_voyage(ended):
    """The play's reader on 4fb3889f (nudge 611). Her passage over, she was kept at Brest for the
    officer in her; a captain took his station and shaped a course for Falmouth; the officer let
    go, and then the captain, and within two minutes she was gone from the world under way. She
    sails on. Come to an anchor there, she has gone in, as any ship whose business is over."""
    from freesail.agents import Fake, Harness, SamplingPolicy, reply
    from freesail.agents.agent import captain as captain_station

    w = hove_to_world()
    brest, falmouth = (w.ports.ports[k].anchorage.position for k in ("brest", "falmouth"))
    where, bound = (brest, "Brest") if ended == "in port" else ("49 10 N 6 20 W", "Falmouth")
    v, crew, officer = _with_an_officer(w, where, f"bound for {bound}", f"bound for {bound}")
    w.run(180)
    if ended == "in port":
        v.brain._state_entered = -(10**6)
    else:
        v.plan = [("to", v.position.advanced(180.0, 0.2 * 1852.0), "the mark")]
    w.run(900)
    assert v.voyage_over() and not v.done
    policy = SamplingPolicy.in_lockstep(600, "notable", "urgent")
    station = captain_station(policy, 10**6, world=crew)
    captain = Harness(crew, station, Fake([reply("")], loop=True))
    captain.start()
    assert crew.submit("shape a course for Falmouth", actor="the captain").kind == "helm.set"
    w.run(120)
    officer.stand_down("enough", by="its own word")
    w.run(600)
    captain.stand_down("enough", by="its own word")
    w.run(1800)
    assert not v.done and v in w.vessels.vessels and v.plan[0][0] == "to", v.plan[:1]
    v.position, v.plan = falmouth, [("anchor", "falmouth")]
    v.brain.state = "in port"
    w.run(180)
    assert v.done


def test_an_old_ship_at_her_anchor_with_a_station_held_in_her_rides_at_it():
    """A hull with no far brain and no plan rides at the anchor she lies at (package 60), though a
    man of hers is held, or her captain is paused: she was hove to there by carried fault 381."""
    from types import SimpleNamespace as NS

    w = hove_to_world()
    v = put(w, "merchant brig", "britain", "49 10 N 6 20 W", "bound for Falmouth")
    v.brain, v.plan = None, []
    held = NS(agent=NS(released=False))
    v.crew = NS(captain=NS(seated=True, stand_in=True), agents={"captain": held}, at_anchor=True)
    v.tick(w, 60.0)
    assert v.plan == [("anchor", "")] and not v.done


@pytest.mark.parametrize("where", ["her voyage's end", "the edge"])
@pytest.mark.parametrize(
    "who",
    [
        "seated as our officer",
        "our captain, who looks at his own ship",
        "our master, who comes home",
        "our master, who dies in her",
    ],
)
def test_a_ship_the_player_or_a_man_of_his_is_in_is_not_put_out_with_him(who, where):
    """The boats' reader on 1d6a3639 (nudge 610). The player, our officer of the watch, was sent
    over with the boat; she sailed home, and at her voyage's end she was put out of the world with
    him in her, and his seat gone. A model on the same visit was kept. He may be in her with no seat
    as well, while the page follows his own ship and she sleeps far off. Nor with a man of ours
    who holds no station (carried fault 408); and she goes when he has left her, or is dead."""
    from freesail.agents.seat import seat_player
    from freesail.world.business import Position

    w = world_at(49.5, -5.5, business="on")
    w.submit("heave to")
    live = {v.id: v for v in w.vessels.vessels}
    v = next(
        v
        for v in (live[d.id] for d in w.business.drawn if d.id in live)
        if v.brain is not None and v.brain.intent.kind == "trade"
    )
    v.position = w.position.advanced(0.0, 1000.0)
    # drawn lying in port, and put to sea with her place: she would be met at her anchor else
    v.brain.state, v.plan, v.saved_plan = "on passage", [("lie_to", float("inf"))], None
    w.run(61)
    assert v.crew is not None and v.crew.shape == "full"
    assert w.world_order(f'ship "{v.name}": order heave to for a watch').data["result"] == "done"
    seated = who == "seated as our officer"
    if seated:
        him = w.stations.holder(seat_player(w, "officer", door="browser").station.name)
    else:
        him = w.people.find("the master") if "master" in who else w.people.captain
    assert w.submit(f"send the boat to the {v.name} with {him.name}").kind == "order.accepted"
    for _ in range(120):
        w.run(30)
        if str(him.hull) == v.id and not w.dealings.boat.away:
            break
    assert str(him.hull) == v.id
    if not seated:
        w.follow("the ship")
    K.demote(w, v)
    v.brain.over_head = None  # the director's word to heave to is done with
    west = w.business.bounds[2]
    if where == "the edge":
        v.position = Position(49.2, west - 0.06)
        v.plan = [("to", Position(49.2, west - 2.0), "a course W")]
    else:
        v.position = w.ports.ports["brest"].anchorage.position
        w.world_order(f'ship "{v.name}": intent bound for Brest')
        v.brain.state, v.plan = "in port", [("anchor", "brest")]
    w.run(600)
    assert v.crew.shape == "far" and w.followed != v.id
    assert not v.done and v in w.vessels.vessels and w.hulls[v.id].people is not None
    assert str(him.hull) == v.id
    if where == "her voyage's end":
        assert v.brain.intent.done
    if "master" in who:
        if who == "our master, who comes home":
            him.hull = w.players.id
        else:  # the play's reader on c92bbc9d: a dead man of ours kept her for ever
            him.dead = True
        w.run(120)
        assert v.done and v not in w.vessels.vessels
