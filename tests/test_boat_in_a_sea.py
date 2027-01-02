"""Boats and the sea they cannot live in (carried faults 222 and 584; the owner, 23 December 2026).

The rule that swamps a boat was in the game from package 82 and had never lost one: it asked the
boat's own hull for the sea, which the game's first ship alone keeps. Its tests called for her loss
by hand; here the sea does it.
"""

from __future__ import annotations

import io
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
    # the books: a man killed on deck is on them till he is buried; those lost with the boat,
    # the captain and the launch's eleven, are struck off at once, for there is nobody to bury
    crew = ship.health.crew
    on_books = [s for s in crew.sailors if s.hurt == "killed"]
    rows = on_books if how == "on deck" else crew.dead
    assert captain.sailor_id in [s.id for s in rows] and not any(s.fit for s in rows)
    assert (len(crew.sailors), len(crew.dead)) == ((264, 0) if how == "on deck" else (252, 12))
    lost = [t for k, t in said if k == "boat.crew_lost"]
    assert len(lost) == (how != "on deck") and all(t.count(",") == 11 for t in lost), lost
    ship.submit("bury the dead")
    buried = [e.text for e in ship.log if e.kind == "crew.buried"]
    assert bool(buried) == (how == "on deck"), buried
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


# -- every boat put on the water is asked the sea (the play reader's second must) -----


@pytest.fixture
def the_sea(monkeypatch):
    """The sea's state and words, changed by hand, where the scene keeps none of its own."""
    now = ["very heavy", "a very heavy sea"]
    monkeypatch.setattr(B, "the_sea", lambda world: tuple(now))
    return now


TOO_MUCH = "Too much sea for the launch (a very heavy sea): she would be swamped"


@pytest.mark.parametrize(
    "order",
    [
        "take possession of her",
        "send the boat to the X with Mr Ward",
        "go to the boat",
        "lay out the kedge",
    ],
)
def test_no_order_puts_a_boat_into_such_a_sea(the_sea, order):
    """A prize crew went aboard a ship nearly a mile off in a sea the boat was refused in."""
    from freesail.world.prizes import is_prize
    from tests.test_prizes import _struck_brig

    w, brig, _hull = _struck_brig()
    w.submit("belay the kedge")
    told = w.submit(order)
    if order == "lay out the kedge":  # asked as the hands come to it
        w.run(15 * MIN)
        (why,) = [e.text for e in w.log if e.kind == "evolution.failed" and "kedge" in e.text]
        assert "there is too much sea for the launch (a very heavy sea)" in why
        return
    assert told.kind == "order.rejected" and TOO_MUCH in told.text, told.text
    # which boats it takes: one away on an errand comes home through it (carried fault 620)
    errand = "one away on an errand already comes home" in told.text
    assert errand == (order != "go to the boat"), told.text
    assert not is_prize(brig)


def test_nothing_crosses_to_a_prize_in_such_a_sea_but_over_the_rail(the_sea):
    from freesail.world.prizes import is_prize, record_of
    from tests.test_prizes import _struck_brig

    w, brig, hull = _struck_brig()
    the_sea[:] = ["moderate", "a moderate sea"]
    assert w.submit("take possession of her").kind == "prize.taken"
    assert record_of(brig)["prisoners"]
    the_sea[:] = ["very heavy", "a very heavy sea"]
    for order in ("take the prisoners aboard", "burn the prize", "scuttle the prize"):
        told = w.submit(order)
        assert told.kind == "order.rejected" and TOO_MUCH in told.text, told.text
    assert is_prize(brig) and not brig.done
    # grappled, her people step over the rail and no boat is wanted
    w.ship.extra["grappled_to"] = str(brig.id)
    assert w.submit("take the prisoners aboard").kind == "prize.prisoners_aboard"


def test_a_rules_captain_lies_by_a_struck_ship_till_the_sea_goes_down(the_sea):
    """He says so once, gives no order that is refused, and takes her when he can."""
    from freesail.world.captains import Captain
    from freesail.world.prizes import is_prize
    from tests.test_prizes import _struck_brig

    w, brig, _hull = _struck_brig()
    captain = w.own.captain = Captain(w, "cruise off Ushant")
    w.run(2 * MIN)
    assert captain.commands, captain.error
    captain.state, captain._stranger = "taking possession", brig.id
    n = len(w.log)
    w.run(30 * MIN)
    said = [(e.kind, e.text) for e in list(w.log)[n:]]
    (waits,) = [t for k, t in said if k == "captain.waits"]
    assert waits == (
        "Too much sea to send the launch to her (a very heavy sea); we lie by her till it goes "
        "down."
    )
    assert not [t for k, t in said if k == "order.rejected" and "possession" in t]
    assert captain.state == "taking possession" and not is_prize(brig)
    the_sea[:] = ["moderate", "a moderate sea"]
    for _ in range(90):  # she has not lain still for him, and he comes up with her again
        w.run(MIN)
        if is_prize(brig):
            break
    assert is_prize(brig)


def test_the_sea_is_read_in_the_boat_that_is_in_it():
    """It was "no sea is kept in this scenario", in the boat being swamped by it."""
    w, _harpy = _with_a_consort(sea=True)
    aboard = w.submit("the sea").text
    assert w.submit("go to the boat").kind == "person.aboard"
    assert w.submit("the sea").text == aboard and "no sea" not in aboard


@pytest.mark.parametrize("door", ["the page", "the console"])
def test_the_player_lost_with_the_boat_is_told_that_it_is_he(door):
    """The page's last word was "her people lost into the water": the line that named him, and who
    had the ship after him, were said in her log in the tick before the page looked at it."""
    from freesail.ui.console import Console
    from freesail.ui.server import Driver

    w, _ship = _falmouth()
    seen: list[str] = []
    out = io.StringIO()
    if door == "the page":
        at = Driver(w)
        at.add_listener(lambda m: seen.append(str((m.get("event") or {}).get("text", ""))))
        order, sail = at.submit, at._run_ticks
    else:
        at = Console(w, out=out)
        order, sail = at.handle_line, at._run
    order("go to the launch")
    _sea(w, "very heavy")
    while w.clock.tick < 840 + (B.LIVES_MIN + 2) * MIN:  # a batch stops at an urgent line
        sail(MIN)
    told = "\n".join(seen) or " ".join(out.getvalue().split())
    for words in (
        "her people lost into the water, Captain Bowen with them.",  # the boat's own line
        "Captain Bowen is drowned: the Amazon's launch swamped in a very heavy sea.",
        "Mr Pearce, first lieutenant, takes the command.",
    ):
        assert told.count(words) == 1, (words, told[-1500:])


def test_a_boat_of_a_ship_going_down_is_not_told_to_go_back_to_her():
    from freesail.world.water import water_of

    w, _harpy = _with_a_consort(sea=True)
    ship = w.own
    assert w.submit("go to the boat").kind == "person.aboard"
    boat = w.own
    water_of(ship.ship).pumps_lost_tick = int(w.clock.tick)
    _sea(w, "very heavy")
    w.run(MIN)
    (warned,), (on_deck,) = _said(boat), _said(ship)
    assert "hoisted in" not in warned and "Run down to her" not in on_deck
    assert "Another ship has her people aboard ('come alongside the <her name>')." in warned


def test_the_ten_minutes_are_begun_afresh_when_the_sea_gets_up_again():
    w, _harpy = _with_a_consort(sea=True)
    assert w.submit("go to the boat").kind == "person.aboard"
    boat = w.own
    for state, minutes in (("very heavy", 8), ("moderate", 2), ("very heavy", 9)):
        _sea(w, state)
        w.run(minutes * MIN)
        assert w.own is boat, (state, _said(boat))
    w.run(3 * MIN)
    assert w.own is not boat and len(_said(boat)) == 3


def test_the_boat_lost_is_named_and_not_the_one_asked_for():
    """The launch swamped, `go to the jolly boat` said that the jolly boat was lost. Moved, old
    beside new (carried fault 682): old, "The launch is lost: swamped on the ..., and one boat
    stands for all of hers here: nobody mans the jolly boat"; new, the launch is lost, and the jolly
    boat is hers and is manned."""
    w, ship = _falmouth()
    assert w.submit("go to the launch").kind == "person.aboard"
    _sea(w, "very heavy")
    w.run((B.LIVES_MIN + 1) * MIN)
    _sea(w, "moderate")
    told = w.submit("go to the launch")
    assert told.kind == "order.rejected" and "The launch is lost: swamped on the" in told.text
    assert w.submit("go to the jolly boat").kind == "person.aboard"


@pytest.mark.parametrize("when", ["before the order", "as he pulls for her"])
def test_his_ship_gone_down_while_he_is_in_her_boat_is_told_by_her_name_and_hoists_no_boat(when):
    """In the launch as his own ship foundered he read "A frigate has gone down", an enemy's line;
    and `come alongside` hoisted the launch into her, where he had the command of her again and set
    her topsails."""
    w, ship = _falmouth()
    w.submit("go to the boat")
    boat = w.own
    assert boat is not ship
    w.run(MIN)
    late = when != "before the order"
    if late:
        assert w.submit("come alongside").kind != "order.rejected"
    ship.water.state.tons = 1.2 * ship.water.founder_t()
    w.run(2 * MIN)
    name = ship.ship.name.removeprefix("the ")
    assert _said(w, "ship.gone_down") == [
        f"The {name} has gone down; her people are in the water and her boats."
    ]
    assert not _said(w, "action.enemy_sunk")
    lying = f"The {name} has gone down; lying on the oars where she was."
    assert (lying in _said(w, "boat.mark")) == late
    told = w.submit("come alongside")
    assert told.kind == "order.rejected" and "there is no ship to come alongside of" in told.text
    w.run(10 * MIN)
    assert w.own is boat and ship.ship.extra["foundered"]


@pytest.mark.parametrize("ship", ["afloat", "going down"])
def test_alongside_a_friend_in_such_a_sea_her_people_go_aboard_with_him(ship):
    """The play reader's must on 2830b4666: told "Another ship has her people aboard", the captain
    went alongside the Harpy and aboard her, and his coxswain and oarsmen lay on their oars beside
    her till they were swamped, and were struck from the books."""
    w, harpy = _with_a_consort(sea=True)
    w.world_order('ship "Harpy": under the orders of the ship')
    own = w.own
    w.submit("go to the boat")
    boat, captain = w.own, own.people.captain
    assert boat is not own
    books = len(own.health.crew.sailors)
    _sea(w, "very heavy")
    if ship == "going down":
        own.water.state.tons = 1.2 * own.water.founder_t()
    w.run(MIN)
    assert ("Another ship has her people aboard" in _said(boat)[0]) == (ship == "going down")
    told = w.submit("come alongside the Harpy")
    assert told.kind != "order.rejected", told.text
    w.run((B.LIVES_MIN + 4) * MIN)
    assert w.own is harpy and not captain.dead and boat.id not in w.hulls
    (line,) = _said(harpy, "boat.lost")
    assert "cast adrift alongside the Harpy, in more sea than she can live in" in line
    assert line.endswith("Her coxswain and oarsmen are aboard the Harpy.")
    assert not _said(own, "boat.crew_lost") and len(own.health.crew.sailors) == books
    assert own.dealings.boat.lost == "cast adrift"


def test_the_directors_boat_is_asked_of_the_sea_as_every_boat_is():
    w, harpy = _with_a_consort(sea=True)
    w.world_order('person: make "Mr Veale", a gentleman, 30, of Falmouth; comes aboard')
    _sea(w, "very heavy")
    said = w.world_order('person: "Mr Veale" goes aboard the Harpy by the boat').text
    assert "very heavy sea" in said and not w.own.dealings.boat.away, said
    assert harpy.dealings is not None


def test_his_ship_sunk_in_the_road_while_he_is_ashore_takes_no_boat_in():
    """Player B's second scene (nudge 1031): her launch, come back from landing him, was "alongside
    from the shore and hoisted in" to a ship under the sea."""
    from tests.test_ground import FRIGATE
    from tests.test_ports import CARRICK_ROAD, at_anchor_in

    w = at_anchor_in(CARRICK_ROAD, ship=FRIGATE)
    w.submit("go ashore")
    w.run(40 * MIN)
    him, well = w.people.captain, w.own.water
    assert him.where == "shore" and w.own.dealings.boat.away
    well.state.tons = 1.2 * well.founder_t()
    w.run(MIN)
    refused = w.submit("return aboard")
    assert refused.kind == "order.rejected" and "has gone down: there is no ship" in refused.text
    w.run(60 * MIN)
    (line,) = _said(w, "boat.no_ship")
    assert line.startswith(
        "The launch found no Amazon: she has gone down. She pulled back, and lies"
    )
    assert line.endswith("at the quay at Falmouth.")
    assert not [e for e in w.log if "hoisted in" in e.text and e.tick > refused.tick]
    assert him.where == "shore" and not him.aboard and w.own.dealings.boat.lost


@pytest.mark.parametrize("who", ["the boat empty", "her lieutenant in the boat"])
def test_her_boat_back_from_another_ship_finds_her_gone_and_goes_back_to_that_ship(who):
    w, harpy = _with_a_consort(sea=True)
    w.world_order('ship "Harpy": under the orders of the ship')
    own, mate = w.own, w.world_order('person: make "Mr Veale", a gentleman, 30; comes aboard')
    assert mate.kind != "order.rejected", mate.text
    veale = next(p for p in w.people.people if p.name == "Mr Veale")
    w.submit("send the boat to the Harpy with Mr Veale")
    w.run(12 * MIN)
    assert veale.hull == str(harpy.id)
    if who != "the boat empty":
        own.dealings.boat.people = [veale.id]
        own.dealings.boat.people_of = (str(own.id),)
        veale.hull, veale.where, veale.aboard = None, "boat", False
    own.water.state.tons = 1.2 * own.water.founder_t()
    w.run(40 * MIN)
    (line,) = _said(own, "boat.no_ship")
    assert line.endswith("She pulled back, and lies alongside the Harpy.")
    assert veale.hull == str(harpy.id) and not _said(own, "boat.alongside")


def _a_visitor_in_the_harpy():
    """Our ship and the Harpy in company, our captain a visitor aboard the Harpy."""
    w, harpy = _with_a_consort(sea=True)
    ours = w.own
    w.world_order('ship "Harpy": under the orders of the ship')
    w.submit("send the boat to the Harpy with me")
    for _ in range(25):
        w.run(MIN)
        if w.people.captain.hull == str(harpy.id):
            break
    assert w.people.captain.hull == str(harpy.id), w.people.captain.hull
    return w, harpy, ours


@pytest.mark.parametrize("when", ["before the order", "as the boat pulls"])
def test_no_boat_takes_him_home_to_a_ship_under_the_sea(when):
    """The play reader's second must on 712c8c940: a visitor in the Harpy as his own ship went down
    was put aboard her under the sea by her own boat, and his orders were taken there."""
    w, harpy, ours = _a_visitor_in_the_harpy()
    well = ours.water
    if when == "before the order":
        well.state.tons = 1.2 * well.founder_t()
        w.run(2 * MIN)
        said = w.submit("come aboard")
        assert said.kind == "order.rejected"
        assert "your own ship, has gone down: there is no ship to go back to." in said.text
    else:
        assert w.submit("come aboard").kind != "order.rejected"
        w.run(MIN)
        well.state.tons = 1.2 * well.founder_t()
    w.run(40 * MIN)
    him = w.people.captain
    assert him.hull != str(ours.id) and him.hull == str(harpy.id), (him.hull, him.where)


def test_no_boat_is_sent_to_a_ship_that_has_gone_down_with_anybody():
    w, harpy = _with_a_consort(sea=True)
    w.world_order('ship "Harpy": under the orders of the ship')
    w.world_order('person: make "Mr Veale", a gentleman, 30; comes aboard')
    w.submit("send the boat to the Harpy with Mr Veale")
    w.run(MIN)
    harpy.water.state.tons = 1.2 * harpy.water.founder_t()
    w.run(40 * MIN)
    veale = next(p for p in w.people.people if p.name == "Mr Veale")
    assert veale.hull == str(w.own.id) and veale.aboard, (veale.hull, veale.where)
    again = w.submit("send the boat to the Harpy with Mr Veale")
    assert again.kind == "order.rejected", again.text
