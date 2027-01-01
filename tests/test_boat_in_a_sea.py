"""Boats and the sea they cannot live in (carried faults 222 and 584; the owner, 23 December 2026).

The rule that swamps a boat was in the game from package 82 and had never lost one: it asked the
boat's own hull for the sea, which the game's first ship alone keeps. Its tests called for her loss
by hand; here the sea does it.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from freesail.world import boats as B
from tests.test_tow import _with_a_consort

MIN = 60


def _sea(w, state):
    """The one sea at a state from now on, by whichever hull it is asked."""
    sea = w.__dict__["_own"].sea
    reading = type(sea).reading
    sea.reading = lambda: replace(reading(sea), state=state, words=f"a {state} sea")


def _said(hull, kind="boat.sea"):
    return [e.text for e in hull.log if e.kind == kind]


@pytest.mark.parametrize("ship_gone", [False, True], ids=["her ship there", "her ship gone"])
@pytest.mark.parametrize("state", ["heavy", "very heavy"])
def test_a_boat_caught_out_is_told_and_lost_ten_minutes_after(state, ship_gone):
    """A consort's launch of twenty-five feet: she lives in a heavy sea; in a very heavy one she is
    told, lives her ten minutes, and is lost with all in her, whether her ship is there or not."""
    from freesail.world.crews import release_done

    w, harpy = _with_a_consort(sea=True)
    captain = harpy.people.captain
    assert harpy.submit("go to the launch").kind == "person.aboard"
    boat = w.hulls[harpy.dealings.boat.hull]
    if ship_gone:
        harpy.vessel.done = True
        release_done(w)
        # one of her company in a boat is struck off with his ship until package 151's hash, which
        # keeps him on the registry (carried faults 516 and 584): kept here by hand
        w.registry.by_home[harpy.id] = [captain]
        assert harpy.id not in w.hulls and boat.id in w.hulls and not captain.dead
    _sea(w, state)
    w.run(MIN)
    told = _said(boat)
    if state == "heavy":
        w.run((B.LIVES_MIN + 1) * MIN)
        assert not told and boat.id in w.hulls and not captain.dead
        return
    assert len(told) == 1 and "more sea than she can live in (a very heavy sea)" in told[0]
    assert ("'Come alongside' has her hoisted in" in told[0]) == (not ship_gone), told
    assert ship_gone or "Run down to her" in _said(harpy)[0]
    w.run((B.LIVES_MIN - 1) * MIN)
    assert boat.id in w.hulls and not captain.dead and len(_said(boat)) == 1
    w.run(MIN)
    (lost,) = _said(boat, "boat.lost")
    assert "swamped in a very heavy sea; her people lost into the water" in lost
    assert captain.dead and boat.id not in w.hulls
    # by name in her ship's log, or where she has no ship in her own
    assert captain.name in (lost if ship_gone else _said(harpy, "boat.lost")[-1])


@pytest.mark.parametrize("how", ["hoisted in", "the sea goes down"])
def test_the_player_caught_out_is_saved_within_the_ten_minutes(how):
    w, _harpy = _with_a_consort(sea=True)
    ship = w.own
    assert w.submit("go to the boat").kind == "person.aboard"
    boat = w.own
    _sea(w, "heavy")  # a boat of fifteen feet
    w.run(MIN)
    assert len(_said(boat)) == len(_said(ship)) == 1
    w.run(4 * MIN)
    if how == "hoisted in":
        assert w.submit("come alongside").kind != "order.rejected"
        w.run(3 * MIN)
        assert w.own is ship
    else:
        _sea(w, "moderate")
        w.run(MIN)
        assert _said(boat)[-1].endswith("is out of the worst of it.")
    w.run(10 * MIN)
    assert not ship.people.captain.dead and not ship.dealings.boat.lost


def test_no_boat_is_put_into_a_sea_she_cannot_live_in_and_the_one_that_lives_is_named():
    """A brig-sloop's launch is of twenty-five feet and her jolly boat of sixteen."""
    w, harpy = _with_a_consort(sea=True)
    _sea(w, "heavy")
    told = harpy.submit("go to the jolly boat")
    assert told.kind == "order.rejected"
    assert (
        "Too much sea for the jolly boat (a heavy sea): she would be swamped, and the ship swims."
        in told.text
    )
    assert "The launch lives in it: 'go to the launch'." in told.text
    assert harpy.submit("go to the launch").kind == "person.aboard"
    w, harpy = _with_a_consort(sea=True)
    _sea(w, "very heavy")
    for hull, order in ((harpy, "go to the launch"), (w, "go to the boat")):
        told = hull.submit(order)
        assert told.kind == "order.rejected" and "Wait for it to go down." in told.text, told.text
    # nor sent to another ship; a consort reads the same sea as the player
    for hull, other in ((w, "Harpy"), (harpy, "Sherbourne")):
        mate = next(p.name for p in hull.people.people if p is not hull.people.captain)
        told = hull.submit(f"send the boat to the {other} with {mate}")
        assert told.kind == "order.rejected" and "Too much sea for" in told.text, told.text


def test_from_a_ship_going_down_nobody_is_refused_the_boats():
    """The owner's rider: "a crew should still be given the opportunity to move into the boat ...
    when the ship goes down". The water has beaten the pumps: no sea refuses them, and what the
    sea does to them after is what it does to any."""
    from freesail.world.water import water_of

    w, _harpy = _with_a_consort(sea=True)
    ship = w.own
    _sea(w, "very heavy")
    assert w.submit("go to the boat").kind == "order.rejected"
    water_of(ship.ship).pumps_lost_tick = int(w.clock.tick)
    assert w.submit("go to the boat").kind == "person.aboard"
    w.run(2 * MIN)
    assert len(_said(w.own)) == 1


def test_in_a_ports_own_water_the_sea_outside_takes_no_boat():
    """The game has one sea, and Carrick Road would be as bad as the offing: a boat could not be
    sent ashore in a gale, where boats went in all weathers."""
    from tests.test_boat_hull import CARRICK_ROAD, CUTTER, at_anchor_in

    w = at_anchor_in(CARRICK_ROAD, ship=CUTTER, sea=True)
    _sea(w, "very heavy")
    assert w.submit("go to the boat").kind == "person.aboard"
    boat = w.own
    w.run(15 * MIN)
    assert boat.id in w.hulls and not _said(boat)


# -- lost with her, he is dead by the road every death takes (the play reader, 1 January 2027) -----


def _falmouth():
    """The frigate of Falmouth's lesson, hove to, her captain the player's."""
    from freesail.world.scenarios import begin, load_scenario, make_scenario_world

    sf = load_scenario("data/scenarios/lesson-falmouth.yaml")
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(600)
    w.submit("heave to")
    w.run(240)
    return w, w.own


def _seated(world):
    """Her captain's station held by a scripted stand-in."""
    from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
    from freesail.agents.agent import captain

    holder = Harness(
        world,
        captain(SamplingPolicy.in_lockstep(600, "notable", "urgent"), world=world),
        Fake([reply("", call("stand_by", until="a watch"))], when_done=reply("All well.")),
        save=lambda w, r: None,
    )
    holder.model_name, holder.door = "the fake captain", "mcp"
    holder.start()
    return holder


def _dead(how, seated):
    """A captain killed on deck, or swamped in the launch: (his ship, he, what held him)."""
    w, ship = _falmouth()
    captain, holder = ship.people.captain, None
    if seated:
        holder = _seated(w)
    if how == "on deck":
        ship.health._dies(
            ship.health.crew.by_id[captain.sailor_id], int(w.clock.tick), "of a splinter"
        )
    else:
        told = w.submit("go to the launch")
        assert told.kind == "person.aboard", told.text
        _sea(w, "very heavy")
        w.run((B.LIVES_MIN + 1) * MIN)
        assert ship.dealings.boat.lost == "swamped"
    w.run(MIN)
    return ship, captain, holder


@pytest.mark.parametrize("how", ["on deck", "in the launch"])
@pytest.mark.parametrize("seated", [False, True], ids=["the player's", "a seated station's"])
def test_a_captain_lost_with_the_boat_is_dead_as_one_killed_on_deck_is(how, seated):
    """The two deaths side by side. Swamped, he was dead in name only: nothing was said, the master
    had the ship and not the first lieutenant on whom the command had devolved, and a station held
    by a model was neither told nor released."""
    ship, captain, holder = _dead(how, seated)
    assert captain.dead
    said = [(e.kind, e.text) for e in ship.log]
    (killed,) = [t for k, t in said if k == "person.killed"]
    drowned = "Captain Bowen is drowned: the Amazon's launch swamped in a very heavy sea."
    assert killed == ("Captain Bowen is dead of a splinter." if how == "on deck" else drowned)
    passes = [t for k, t in said if k == "ship.command_passes"]
    assert passes == ["Mr Pearce, first lieutenant, takes the command."]
    assert ship.people.captain.role == "first lieutenant"
    sailor = ship.health.crew.by_id[captain.sailor_id]
    assert sailor.hurt == "killed" and not sailor.fit  # as the books have a man killed
    if seated:
        assert holder.agent.released
        # said where the station was held: the ship's log, or the boat's
        stopped = [e.text for e in holder.world.log if e.kind == "agent.stopped"]
        why = (
            "killed: of a splinter" if how == "on deck" else "drowned: the Amazon's launch swamped"
        )
        assert stopped and why in stopped[-1] and "the world" in stopped[-1], stopped


@pytest.mark.parametrize("boat_word", ["launch", "jolly boat"])
@pytest.mark.parametrize("cables", [3.9, 7.0])
def test_the_warning_promises_her_only_what_she_can_pull_in_the_time(boat_word, cables):
    """She was told 'come alongside' wherever she lay, and from five cables it did not save her."""
    w, ship = _falmouth()
    captain = ship.people.captain
    told = w.submit(f"go to the {boat_word}")
    assert told.kind == "person.aboard", told.text
    boat = w.hulls[ship.dealings.boat.hull]
    boat.ship.dyn.x -= cables * 185.2 - B._bearing_distance(boat, ship)[1]
    _sea(w, "very heavy")
    w.run(MIN)
    (warned,) = _said(boat)
    near = cables * 185.2 <= B.PULLS_HOME_M
    assert ("'Come alongside' has her hoisted in" in warned) == near, warned
    assert ("she must run down to you" in warned) == (not near), warned
    w.submit("come alongside")
    w.run(B.LIVES_MIN * MIN)
    assert (w.own is ship and not ship.dealings.boat.lost) == near
    assert captain.dead == (not near)
