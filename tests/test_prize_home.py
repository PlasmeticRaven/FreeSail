"""The prize that followed her captor ashore (carried fault 221): `data/scenarios/prize-home.yaml`
as shipped, and the rule that mends it. A ship in company steers by her leader's bearing and
distance and reads no land. So a prize is let go off the port she is sent to, a ship let go
from her set is told so, and her loss is told to the player as the loss of his prize."""

from __future__ import annotations

import itertools
import math
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.agents import Fake, Harness, SamplingPolicy, call, reply
from freesail.agents.remote import make_station
from freesail.core import replay
from freesail.ship.parts import SailState
from freesail.world import brains as B
from freesail.world import captains as C
from freesail.world import ports as PT
from freesail.world import prizes as P
from freesail.world import squadrons as Q
from freesail.world.crews import demote, mirror_far
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.ships import approach_plan, land_crossing

HOME = "data/scenarios/prize-home.yaml"
PRIZE = "Deux Frères"


def _hull(w, name: str = PRIZE):
    return next(h for h in w.hulls.values() if h.ship.name == name)


@pytest.fixture(scope="module")
def off_falmouth(tmp_path_factory):
    """The scenario begun ten miles off Falmouth, the prize in company, no trade about them:
    saved, for each test to read a world of its own."""
    sf = load_scenario(HOME)
    sf.scenario.position = {"lat_deg": 49.98, "lon_deg": -4.965}
    sf.scenario.ships[0]["position"] = {"lat_deg": 49.976, "lon_deg": -4.961}
    sf.scenario.business = "off"
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(121)  # possession is taken at two minutes
    return replay.write_checkpoint(w, tmp_path_factory.mktemp("prize") / "home.checkpoint")


def _read(path):
    _, w = replay.read_checkpoint(path)
    assert _hull(w).captain.state == "in company"
    return w, _hull(w), w.squadrons.commanded_by(w.players.id)


@pytest.mark.parametrize("seed", [7, 11, 42, 101, 31, 9001])
def test_truth_7_1105_the_prize_is_afloat_when_the_amazon_has_anchored_and_after(seed):
    """Carried fault 221: `prize-home` as shipped, no order given to the prize, played to
    20:00. She never takes the ground, and lies at an anchor of her own in Falmouth's outer
    road at the end; the player is told once that she parts company, and why. OLD (1fb32c39):
    cast away at every seed. OLDER OF THIS MEND (fefc7d5c): at 101 and 31 her order to anchor
    waited behind a cast of the lead, and she ran by the road on to the Black Rock and the mud;
    at 9001 she was let go in stays, and sailed off full and by."""
    sf = load_scenario(HOME)
    w = make_scenario_world(sf, seed=seed)
    assert w.seed == seed
    begin(w, sf)
    anchored = None
    while w.clock.tick < 10 * 3600:
        w.run(600)
        prize = _hull(w)
        assert not prize.ship.extra.get("aground"), w.clock.tick
        if anchored is None and w.players.at_anchor:
            anchored = w.clock.tick
    assert anchored is not None and anchored <= 9 * 3600  # and an hour and more sailed after
    kinds = [e.kind for e in prize.log]
    assert "ship.aground" not in kinds and "ship.brought_up" in kinds
    assert prize.at_anchor and prize.captain.state == "in port"
    road = w.dealings.ports["falmouth"].outer_road.position
    assert bearing_and_distance(prize.position, road)[1] < units.NAUTICAL_MILE
    told = [e.text for e in w.log if e.kind == "squadron.parted"]
    assert told == [f"{PRIZE} parts company, to make her own way into Falmouth."]


def test_truth_7_1106_a_ship_detached_lays_a_passage_of_her_own_from_where_she_is(off_falmouth):
    """Carried fault 221: `squadron "...": detach` told nobody aboard her. Her captain stayed
    in company, his book went on giving `keep your station`, and she followed the leader
    ashore. OLD: in company still, and no plan."""
    w, prize, sq = _read(off_falmouth)
    e = w.world_order(f'squadron "{sq.name}": detach {PRIZE}', "the test")
    assert e.data["result"] == "done", e.text
    assert prize.captain.state is None and "station" not in prize.ship.extra
    assert prize.vessel.prize["company"] == ""  # parted, in the prize's reading
    w.run(300)
    assert prize.captain.state in ("on passage", "beating")
    assert [leg.words for leg in prize.captain.legs][-1] == "Falmouth outer road"
    assert not any(b == "in company" for b in prize.standing.books_loaded())


def test_fault_221_what_the_player_is_told_of_a_prize_aground_and_of_her_loss(off_falmouth):
    """Aground she is neither out of her station nor in it again (OLD: "has regained her
    station", seventeen minutes after she struck), and it is said once that she has taken the
    ground. When she goes down she is named, under the key of a prize lost (OLD: "A merchant
    brig has gone down", as an enemy sunk); a ship of his company who is no prize likewise."""
    w, prize, sq = _read(off_falmouth)
    vid = str(prize.id)
    sq.stragglers[vid] = 0
    prize.ship.extra["aground"] = {"since": w.clock.tick}
    lines = [ln for ln in sq.minute(w) if ln[3].get("id") == vid]
    assert [(ln[1], ln[2]) for ln in lines] == [
        ("squadron.aground", f"The prize {PRIZE} has taken the ground.")
    ]
    assert not [ln for ln in sq.minute(w) if ln[3].get("id") == vid]
    del prize.ship.extra["aground"]
    said = {ln[1] for ln in sq.minute(w) if ln[3].get("id") == vid}
    assert "squadron.aground" not in said and f"aground {vid}" not in sq.made

    gone = "has gone down; her people are in the water and her boats."
    n = len(w.log)
    prize.water._founder(prize.water.state, w.clock.tick)
    lost = [e for e in w.log[n:] if "gone down" in e.text]
    assert [(e.kind, e.text) for e in lost] == [("prize.lost", f"The prize {PRIZE} {gone}")]
    sq.prizes.discard(vid)
    prize.vessel.prize = None
    n = len(w.log)
    prize.water._founder(prize.water.state, w.clock.tick)
    lost = [e for e in w.log[n:] if "gone down" in e.text]
    assert [(e.kind, e.text) for e in lost] == [("squadron.lost", f"{PRIZE} {gone}")]


def test_fault_221_only_a_prize_is_let_go_and_only_off_her_port_or_her_leader_gone_in(
    off_falmouth, monkeypatch
):
    """The rule by itself: a prize within two leagues of her own port's outer road by her
    account; or with the land nearer than the three miles her captain's book gives it; or
    anywhere, with her leader at an anchor or within a port. A consort who is no prize, a
    prize at far detail and one sailing alone are as they were."""
    w, prize, sq = _read(off_falmouth)
    vid, port = str(prize.id), w.dealings.ports["falmouth"]
    road = port.outer_road.position
    at = {"here": Position(road.lat_deg - 6.5 / 60.0, -4.90)}  # and four miles off the land
    captain = SimpleNamespace(state="in company", intent=SimpleNamespace(destination="falmouth"))
    crew = SimpleNamespace(
        captain=captain, navigation=SimpleNamespace(account_now=lambda: at["here"])
    )
    body = SimpleNamespace(crew=crew)
    assert sq._own_way_in(w, vid, body) == ""
    at["here"] = Position(road.lat_deg - 5.5 / 60.0, road.lon_deg)
    assert sq._own_way_in(w, vid, body) == "to make her own way into Falmouth"
    captain.state = "engaging"
    assert sq._own_way_in(w, vid, body) == ""
    captain.state = "in company"
    assert sq._own_way_in(w, vid, SimpleNamespace(crew=None)) == ""
    sq.prizes.discard(vid)
    assert sq._own_way_in(w, vid, body) == ""
    sq.prizes.add(vid)
    # bound for another port than the one off which she is: the land close, by her book's
    # figure (OLD, 7fbb8f06: led on, and cast away by the Mewstone at 23:17, the Amazon bound
    # for Plymouth and she for Falmouth)
    captain.intent.destination = "plymouth"
    close = "to make her own way into Plymouth"
    assert Q._sea_room_nm(w, at["here"]) < 3.0
    assert sq._own_way_in(w, vid, body) == close
    captain.doctrine = SimpleNamespace(threshold=lambda key, default=None: 1.0)
    assert sq._own_way_in(w, vid, body) == ""
    captain.doctrine = C.load_doctrine("prize-master")
    assert sq._own_way_in(w, vid, body) == close
    # her leader within a port that is not hers, and she well off the land
    at["here"] = Position(49.70, -5.40)
    assert sq._own_way_in(w, vid, body) == ""
    was, w.players.vessel.position = w.players.vessel.position, port.anchorage.position
    assert sq._own_way_in(w, vid, body) == "Amazon being gone in: she makes for Plymouth alone"
    # or at an anchor, wherever he lies
    w.players.vessel.position = was
    assert sq._own_way_in(w, vid, body) == ""
    with monkeypatch.context() as m:
        m.setattr(type(w.players), "at_anchor", True)
        assert sq._own_way_in(w, vid, body).startswith("Amazon being gone in")
    # the land as her lookout sees it counts, and not her account alone (a reader's scene of
    # carried fault 221: his account three miles out, she was let go a mile off Lowland Point)
    crew.readings = SimpleNamespace(value=lambda key: {"metres": 5400.0})
    assert sq._own_way_in(w, vid, body) == close
    land = Q._the_land(w, body, w.dealings.ports["plymouth"])[1]
    assert land == "The land is close: we see it three miles off, and we are bound for Plymouth."
    crew.readings = SimpleNamespace(value=lambda key: {"metres": 5700.0})
    assert sq._own_way_in(w, vid, body) == ""


@pytest.mark.parametrize(
    "name, between", [("falmouth", "Falmouth"), ("setubal", ""), ("brest", "")]
)
def test_fault_221_her_captor_is_gone_in_where_a_ship_is_in_port_and_not_hostile_to_it(
    off_falmouth, monkeypatch, name, between
):
    """A captor under way is off a port within two miles of its roads or its mooring, the
    game's own word for a ship in port, and not half-way between a road and an anchorage that
    lie ten miles apart; and never off a port hostile to her. She is gone in within the road,
    and outside it, where she may be only passing, she is close off the port. At an anchor she
    is gone in wherever she lies. OLD (590287e1): anywhere as near the anchorage as the outer
    road is, 8.1 miles at Brest and 10.7 at Setubal, and a prize was let go miles outside her;
    (96c23cc1) "gone in" at every one of these places."""
    w, _prize, sq = _read(off_falmouth)
    port = PT.load_port(f"data/ports/{name}.yaml", chart=w.chart)
    w.ports.ports.clear()
    w.ports.ports[port.id] = port
    vid, his = next(iter(sq.prizes)), w.players.vessel
    road, berth = port.outer_road.position, port.anchorage.position
    seaward, apart = bearing_and_distance(berth, road)
    where = "" if name == "brest" else f"is gone in to {port.name}"
    outside = "" if name == "brest" else f"is close off {port.name}"
    assert (w.ports.stance(port, "britain") == "hostile") == (name == "brest")

    def said(at, times=1.0):
        his.position = at
        return sq._leader_gone_in(w, vid, times)

    assert said(berth) == said(road) == where
    halfway = destination(berth, seaward, apart / 2.0)
    assert said(halfway) == (f"is gone in to {between}" if between else "")
    miles = units.NAUTICAL_MILE
    assert said(destination(road, seaward, 0.4 * miles)) == where
    assert said(destination(road, seaward, 0.6 * miles)) == outside
    assert said(destination(road, seaward, 1.9 * miles)) == outside
    assert said(destination(road, seaward, 2.1 * miles)) == ""
    # a prize that is held is told of it again only when her captor has stood half as far off again
    assert said(destination(road, seaward, 2.9 * miles), Q.WELL_OFF_TIMES) == outside
    assert said(destination(road, seaward, 3.1 * miles), Q.WELL_OFF_TIMES) == ""
    with monkeypatch.context() as m:
        m.setattr(type(w.players), "at_anchor", True)
        assert said(halfway) == said(Position(49.5, -6.5)) == "has come to an anchor"


def test_fault_221_the_ports_track_is_joined_where_she_is_and_ends_in_the_road_for_a_prize(
    off_falmouth,
):
    """Five miles off Falmouth she joins its track at the outer road (OLD: by a mark ten
    miles astern of her); outside the track the plan is as it was laid."""
    w, prize, _sq = _read(off_falmouth)
    planner = C.Planner(prize.world)
    intent = C.read_intent(prize.world, "bound for Falmouth")
    near, off = Position(50.04, -4.98), Position(49.70, -5.40)
    whole = planner.legs_for(intent, near, "")
    assert [leg.words for leg in whole][-4:-1] == [
        "49 52 N 5 06 W",
        "50 00 N 4 57 W",
        "Falmouth outer road",
    ]
    joined = planner.joining_the_track(near, whole)
    assert [leg.words for leg in joined] == ["Falmouth outer road", "Carrick Road"]
    assert planner.joining_the_track(off, planner.legs_for(intent, off, "")) == planner.legs_for(
        intent, off, ""
    )
    short = planner.no_farther_than_the_road(joined)
    assert [(leg.words, leg.reached_nm) for leg in short] == [("Falmouth outer road", 0.5)]
    assert Q.OWN_WAY_IN_NM == 6.0


# Under Penlee Point and Rame Head: miles and bearing from Plymouth's outer road, which lies behind
# them in Cawsand Bay.
UNDER_PENLEE = [
    (1.0, 150.0),
    (1.0, 180.0),
    (1.25, 150.0),
    (1.25, 165.0),
    (1.25, 180.0),
    (1.25, 195.0),
    (1.5, 150.0),
    (1.5, 180.0),
    (1.75, 180.0),
    (1.75, 195.0),
]


def test_fault_221_the_ports_track_is_not_joined_across_the_land(off_falmouth):
    """Under two miles from Plymouth's outer road and with Penlee Point between, she joins its
    track by the mark before the road, and no line of her plan is over the land; nor does she take
    the track whole, which is 23 to 26 miles from these places and 276 from one. OLD (96c23cc1):
    a line under two miles was asked nothing, and from each of them she was to make for Cawsand
    Bay straight."""
    w, prize, _sq = _read(off_falmouth)
    planner, intent = C.Planner(prize.world), C.read_intent(prize.world, "bound for Plymouth")
    road = w.ports.ports["plymouth"].outer_road.position

    def crosses(start, legs):
        return land_crossing(w, start, [("to", leg.position, leg.words) for leg in legs])

    def joined(miles, bearing):
        at = destination(road, bearing, miles * units.NAUTICAL_MILE)
        whole = planner.legs_for(intent, at, "")
        i = next(i for i, leg in enumerate(whole) if leg.kind == "road")
        return at, whole, i, planner.joining_the_track(at, whole)

    for place in UNDER_PENLEE:
        at, whole, i, legs = joined(*place)
        assert crosses(at, whole[i:]), place
        assert legs == whole[i - 1 :] and legs[0].words == "50 18.3 N 4 08.0 W", (place, legs)
        assert not crosses(at, legs), place
    # nearer in under the point, where no mark can be reached, the track is taken whole
    at, whole, _i, legs = joined(0.75, 150.0)
    assert legs == whole and not crosses(at, legs)
    # with nothing between, the road itself
    assert joined(1.25, 90.0)[3][0].kind == "road"
    # and where no land bars her from a mark, but the shore is within a mile of every line, nothing
    # is asked by the lesser berth: the track whole, as it was
    at, whole, _i, legs = joined(1.75, 210.0)
    assert legs == whole


def _let_go(off_falmouth):
    """The prize let go to make her own way in, her passage laid."""
    w, prize, sq = _read(off_falmouth)
    sq.leave(w, prize.id, "to make her own way into Falmouth")
    sq.made[f"sent in {prize.id}"] = int(w.clock.tick)
    w.run(300)
    assert prize.captain.legs[-1].kind == "road" and prize.captain.state == "on passage"
    return w, prize, sq


def test_fault_221_the_order_to_anchor_does_not_wait_for_the_lead(off_falmouth):
    """Her few hands at the lead, he puts the cast off and orders her to an anchor, and all
    hands are called to it at once. OLD: "'Come to anchor' will follow 'heave the lead', which
    the hands are still at", for five minutes and for seven, at seven knots."""
    w, prize, _sq = _let_go(off_falmouth)
    prize.submit("heave the lead")
    captain, n = prize.captain, len(prize.log)
    captain.leg_i = len(captain.legs) - 1
    with w.as_hull(prize):
        captain._leg_reached(captain.legs[-1], C.Perception.read(prize))
    w.run(5)
    said = [(e.kind, e.text) for e in prize.log[n:]]
    assert ("crew.all_hands", "All hands! (to come to anchor)") in said, said
    assert not [t for _k, t in said if "'Come to anchor' will follow" in t], said


def test_fault_221_a_league_from_the_road_she_is_brought_to_an_easy_sail(off_falmouth):
    """By the account, once: royals and topgallants, and with the wind free for the leg the
    courses and the staysails too; by the wind she keeps them, or she would not lie her
    course. A ship that is no prize let go is as she was."""
    w, prize, _sq = _let_go(off_falmouth)
    captain, given = prize.captain, []
    captain.give = lambda order, why="": given.append(order)
    plain = ("course", "topsail", "topgallant", "staysail")
    for name, sail in prize.ship.sails.items():
        if name == "jib" or name.endswith(plain) and "storm" not in name:
            sail.state = SailState.SET
    leg, p = captain.legs[-1], C.Perception.read(prize)
    here = prize.navigation.account_now()
    toward = bearing_and_distance(here, leg.position)[0]
    captain._ease_in(leg, C.EASY_SAIL_NM + 0.1, p)
    assert given == []
    p.wind_from_deg = (toward + 180.0) % 360.0
    free = captain._more_than_topsails(leg, p)
    p.wind_from_deg = (toward + 65.0) % 360.0
    by_the_wind = captain._more_than_topsails(leg, p)
    assert "courses" in free and "staysails" in free, free
    assert "courses" not in by_the_wind and set(by_the_wind) < set(free)
    captain._ease_in(leg, C.EASY_SAIL_NM, p)
    assert given == [f"take in the {words}" for words in by_the_wind]
    captain._ease_in(leg, C.EASY_SAIL_NM - 0.1, p)
    assert len(given) == len(by_the_wind)  # once
    captain._business = {"from_company": True}
    captain._ease_in(leg, 1.0, p)
    assert len(given) == len(by_the_wind)


@pytest.mark.parametrize(
    "order", ["intent bound for Falmouth", "intent carry the prize to Falmouth", "order heave to"]
)
def test_fault_221_an_order_to_her_does_not_send_her_back_to_sea(off_falmouth, order):
    """Let go five miles off, and then given an order: her plan is laid again from where she
    is, to the road and no farther. OLD: the port's whole track, by marks ten miles behind her,
    and on to Carrick Road; at midnight she was four to sixteen miles off."""
    w, prize, _sq = _let_go(off_falmouth)
    e = w.world_order(f'ship "{PRIZE}": {order}', "the test")
    assert e.data["result"] == "done", e.text
    if order == "order heave to":
        prize.captain.take_up_again()
    assert prize.captain._business.get("from_company") == C.PRIZE
    prize.navigation.set_reckoning(Position(50.04, -4.98))
    with w.as_hull(prize):
        prize.captain._plan(C.Perception.read(prize))
    assert [leg.words for leg in prize.captain.legs] == ["Falmouth outer road"]


def test_fault_221_a_prize_let_go_who_strikes_is_spoken_of_and_not_before_she_is_seen(
    off_falmouth, monkeypatch
):
    """She is watched till she is at an anchor. OLD: nothing was said of her wreck, only that
    she was "at anchor; coming to anchor"; and a line that could not be seen as she struck was
    never said."""
    w, prize, sq = _let_go(off_falmouth)
    assert not sq.others()  # his one prize gone, he is a set of one, and still told

    def said():
        return [ln[2] for ln in w.squadrons.tick(w) if ln[1] == "squadron.aground"]

    prize.ship.extra["aground"] = {"since": w.clock.tick}
    from freesail.world import ships

    with monkeypatch.context() as blind:
        blind.setattr(ships, "_seen_from_her_deck", lambda world, line: False)
        assert said() == []
    assert said() == [f"The prize {PRIZE} has taken the ground."]
    assert said() == []
    del prize.ship.extra["aground"]
    prize.vessel.done = True
    assert said() == [] and f"sent in {prize.id}" not in sq.made


def test_fault_221_a_consort_aground_and_no_prize_is_lost_to_the_set_as_before(off_falmouth):
    """Aground nine miles off her leader, she is spoken of, and lost to his company in the
    same minute as any ship beyond the flags' reach. OLD (7fbb8f06): a member for ever, and
    his squadron's reading three cables out of her station."""
    w, prize, sq = _read(off_falmouth)
    vid = str(prize.id)
    sq.prizes.discard(vid)
    prize.vessel.prize = None
    prize.ship.extra["aground"] = {"since": w.clock.tick}
    here = w.players.vessel.position
    prize.vessel.position = Position(here.lat_deg - 9.0 / 60.0, here.lon_deg)
    lines = [ln[1] for ln in sq.minute(w) if ln[3].get("id") == vid]
    assert vid not in sq.members and "squadron.lost" in lines, lines


def _the_captor_stands_out(hour, wind_from):
    """The reader's scene: the two begun five miles off Falmouth's road at the hour, the wind
    fair for her; the prize let go at three minutes, and the Amazon sent out to sea."""
    sf = load_scenario(HOME)
    sc = sf.scenario
    road = Position(50.133, -5.035)
    at = destination(road, 165.0, 5 * units.NAUTICAL_MILE)
    sc.start_time = sc.start_time.replace(hour=hour, minute=0)
    sc.world_orders[0]["at"] = sc.start_time.replace(minute=2).isoformat()
    sc.wind_from_deg, sc.wind_speed_kn, sc.business = wind_from, 13.0, "off"
    sc.position = {"lat_deg": at.lat_deg, "lon_deg": at.lon_deg}
    sc.ships[0]["position"] = {"lat_deg": at.lat_deg - 0.004, "lon_deg": at.lon_deg + 0.004}
    w = make_scenario_world(sf)
    begin(w, sf)
    w.run(240)
    prize = _hull(w)
    assert prize.captain.let_go_for("falmouth") == C.PRIZE
    w.submit("steer 160")
    return w, prize


def _rides_in_the_road(w, prize, mark="outer_road"):
    road = getattr(w.dealings.ports["falmouth"], mark).position
    assert prize.vessel in w.vessels.vessels and not prize.vessel.done
    assert not prize.ship.extra.get("aground")
    off = bearing_and_distance(prize.vessel.position, road)[1]
    return off < 0.6 * units.NAUTICAL_MILE and prize.vessel.state == "in port"


@pytest.mark.parametrize("hour", [4, 22])
@pytest.mark.parametrize("wind_from", [200.0, 250.0])
def test_fault_221_let_go_while_her_captor_stands_out_to_sea_she_goes_in(hour, wind_from):
    """Put to far detail six miles from the Amazon and under two from the road, by day and by
    night, she stands on and lies at an anchor in it, the court's day set. OLD (76922d3c): her
    far plan was the port's whole track, and she stood out to sea again for its first mark, ten
    miles behind her; and any prize brought in asleep was gone from the sea in the minute she
    anchored, and the court's day with her."""
    w, prize = _the_captor_stands_out(hour, wind_from)
    while prize.awake and w.clock.tick < 2 * 3600:
        w.run(60)
    assert not prize.awake and prize.vessel.plan[-1] == ("anchor", "falmouth")
    assert [leg[2] for leg in prize.vessel.plan[:-1]] == ["Falmouth outer road"]
    w.run(3600)
    assert not prize.awake and _rides_in_the_road(w, prize)
    assert prize.vessel.prize["court_port"] == "falmouth"
    assert [j.port_id for j in prize.dealings.jobs if j.kind == "prize_court"] == ["falmouth"]


@pytest.mark.parametrize(("hour", "wind_from"), [(4, 200.0), (22, 250.0)])
def test_fault_221_put_to_far_detail_and_back_twice_she_goes_in_and_rides_there(hour, wind_from):
    """Asleep, awake, asleep again on her way in, and woken at the last where she lies: she goes
    in all the same, and rides at an anchor of her own. OLD (76922d3c): sent out to sea at each
    sleep; and woken in a road she had been put to an anchor in asleep, any ship had her
    topsails set and no anchor down."""
    w, prize = _the_captor_stands_out(hour, wind_from)
    w.run(26 * 60)
    prize.vessel.dealing_tick = -1  # her hail of the Amazon, which kept her awake half an hour
    for asleep in (True, False, True):  # by the range alone: every ship beyond it, or none
        w.scenario.crewed = {"range_nm": -2.0 if asleep else 50.0}
        w.run(8 * 60)
        assert prize.awake is not asleep
    w.run(2400)
    assert not prize.awake and _rides_in_the_road(w, prize)
    w.scenario.crewed = {"range_nm": 50.0}
    for _ in range(6):
        w.run(600)
        assert prize.awake and prize.at_anchor and _rides_in_the_road(w, prize)


def test_fault_221_asleep_she_is_sent_to_the_marks_her_captain_had_still_to_pass(off_falmouth):
    """Beating in, two miles and three quarters east of the road, no line in is clear by a mile
    of the land: the track joined by that rule alone began seven miles back. Bound since for
    another port, or a ship never let go, her far plan is the port's track as it always was.
    OLD (590287e1): his marks were hers in every plan laid while she slept."""
    w, prize, _sq = _let_go(off_falmouth)
    brain, road = prize.vessel.brain, w.dealings.ports["falmouth"].outer_road.position
    brain.intent = prize.captain.intent
    prize.vessel.position = destination(road, 103.0, 2.8 * units.NAUTICAL_MILE)
    whole = C.Planner(prize.world).legs_for(brain.intent, prize.vessel.position, "")
    prize.captain.legs = whole
    prize.captain.leg_i = [leg.kind for leg in whole].index("road")

    def marks(laid=lambda: brain.fold_back(prize.captain)):  # put to sleep
        laid()
        return [leg[2] for leg in prize.vessel.plan if leg[0] == "to"]

    assert marks() == ["Falmouth outer road"] and prize.vessel.plan[-1] == ("anchor", "falmouth")
    # that once: a plan laid again while she sleeps is laid from where she is then, and his
    # marks, which he still has when he is woken, are none of it
    assert marks(brain._plan)[0] == "50 00 N 4 57 W" and prize.captain.legs == whole
    prize.captain._business["from_company"] = True  # a consort let go: in to the anchorage
    assert marks() == ["Falmouth outer road", "Carrick Road"]
    del prize.captain._business["from_company"]
    assert marks()[0] != "Falmouth outer road" and marks()[-1] == "Carrick Road"
    prize.captain._business["from_company"] = C.PRIZE
    brain.set_intent("bound for Plymouth")
    assert marks(brain._plan)[-1] == "the anchorage in the Sound"  # and not at its outer road
    # asleep before he had laid his passage, there is no mark he was making for, but the rule
    brain.intent, prize.captain.legs, prize.captain.leg_i = prize.captain.intent, [], 0
    prize.vessel.position = destination(road, 165.0, 1.7 * units.NAUTICAL_MILE)
    assert marks() == ["Falmouth outer road"]
    # and the plan-maker they share sends any other ship shaped for the port on to its anchorage
    assert approach_plan(w, w.dealings.ports["falmouth"])[-2][2] == "Carrick Road"


def test_fault_374_awake_and_asleep_a_prize_is_taken_past_a_road_too_deep_for_her(
    off_falmouth, monkeypatch
):
    """With Falmouth's outer road as if it were beyond her cable, both of her captains take her
    on to the anchorage, and each has her cable to judge it by (Gibraltar's is so;
    `tests/test_road_too_deep.py`)."""
    monkeypatch.setattr(C.Planner, "_ground_at", lambda self, mark, figures: figures is None)
    w, prize, sq = _read(off_falmouth)
    sq.leave(w, prize.id, "to make her own way into Falmouth")
    w.run(300)
    assert prize.captain.let_go_for("falmouth") == C.PRIZE
    assert prize.captain.legs[-1].kind == "anchorage"
    brain = prize.vessel.brain
    brain.intent = prize.captain.intent
    brain._plan()
    assert [x[2] for x in prize.vessel.plan if x[0] == "to"][-1] == "Carrick Road"


def test_fault_221_he_is_told_that_she_parts_company_when_his_deck_can_see_it(
    off_falmouth, monkeypatch
):
    """Let go by night, or in thick weather, she is out of his set at once and he is told of it
    when she is next made out. OLD (76922d3c): told in the minute, of a ship nobody could see."""
    from freesail.world import ships

    w, prize, sq = _read(off_falmouth)
    _brought_to_it(w, prize, "off her port")

    def said():
        return [ln[2] for ln in w.squadrons.tick(w) if ln[1] == "squadron.parted"]

    way = "to make her own way into Falmouth."
    with monkeypatch.context() as blind:
        blind.setattr(ships, "_seen_from_her_deck", lambda world, line: False)
        assert said() == [] and str(prize.id) not in sq.members
        w.run(60)  # and the World says no more of it than he does
        assert said() == []
        assert "squadron.parted" not in [e.kind for e in w.log]
    assert said() == [f"{PRIZE} has parted company, {way}"]
    assert said() == []
    # in plain sight, told as she goes; and nothing held back of a set he is not of
    w, prize, sq = _read(off_falmouth)
    _brought_to_it(w, prize, "off her port")
    assert said() == [f"{PRIZE} parts company, {way}"]
    with monkeypatch.context() as blind:
        blind.setattr(ships, "_seen_from_her_deck", lambda world, line: False)
        gone = f"parted {prize.id}: to make her own way into Falmouth"
        sq.made[gone], sq.members = 60, ["the Phoebe"]
        assert [ln[2] for ln in sq._seen_to_go(w)] == [f"{PRIZE} has parted company, {way}"]
        # of the set again before she was made out, there is nothing to tell
        sq.made[gone], sq.members = 60, [Q.PLAYER_ID, prize.id]
        assert sq._seen_to_go(w) == [] and gone not in sq.made


def test_fault_221_a_prize_let_go_and_joined_again_is_a_prize_of_the_set(off_falmouth):
    """`squadron "...": join` on a prize let go, or detached: brought to her port, the rule lets
    her go again. OLD (76922d3c): a member and no prize, and led on for good."""
    w, prize, sq = _let_go(off_falmouth)
    vid = str(prize.id)
    e = w.world_order(f'squadron "{sq.name}": join {PRIZE}', "the test")
    assert e.data["result"] == "done", e.text
    assert vid in sq.members and vid in sq.prizes
    w.run(120)
    assert prize.captain.state == "in company"
    # an older save has the marks of her passage on him yet; let go, he lays his own afresh
    prize.captain.legs = [C.Leg("an older save's", prize.position, "sea", 0.5)]
    _brought_to_it(w, prize, "off her port")
    w.run(60)
    assert vid not in sq.members and prize.captain.let_go_for("falmouth") == C.PRIZE
    assert "an older save's" not in [leg.words for leg in prize.captain.legs]


def _brought_in_asleep(w, prize, mark="outer_road"):
    """Put to far detail with a mile to go, she comes to her anchor in Falmouth's outer road, or
    the anchorage, and the court's day is set on her there: the port's jobs for it."""
    prize.captain.leg_i = max(0, len(prize.captain.legs) - 1)  # the sea mark passed
    w.scenario.crewed = {"range_nm": -2.0}  # every ship beyond it
    demote(w, prize.vessel)
    road = getattr(w.dealings.ports["falmouth"], mark).position
    prize.vessel.position = destination(road, 165.0, 1.0 * units.NAUTICAL_MILE)
    prize.vessel.plan = prize.vessel.plan[-2:]  # her last leg, and the anchor
    w.run(1200)
    return _the_courts_day(w, prize, mark)


def _the_courts_day(w, prize, mark="outer_road"):
    assert not prize.awake and _rides_in_the_road(w, prize, mark)
    jobs = [j for j in prize.dealings.jobs if j.kind == "prize_court"]
    assert len(jobs) == 1 and jobs[0].due_tick == prize.vessel.prize["court_due"]
    return jobs


def test_fault_372_the_court_sits_on_a_prize_who_came_in_asleep_and_she_is_struck_off(off_falmouth):
    """At far detail she lies at her anchor in the road till the court's day, though her passage
    is done; the court sits on her there, her captor is paid, and then she is gone from the sea
    as any ship come in to her port is. OLD (76922d3c): done with the sea in the minute she
    anchored; and awake or asleep, no court ever found her (carried fault 372)."""
    w, prize, _sq = _let_go(off_falmouth)
    vessel = prize.vessel
    jobs = _brought_in_asleep(w, prize)
    purse = w.purse.pounds
    jobs[0].due_tick = w.clock.tick + 90
    w.run(60)
    assert _rides_in_the_road(w, prize) and "court" not in vessel.prize
    w.run(300)
    assert vessel.prize["court"]["sentence"] == "condemned" and w.purse.pounds > purse
    paid = [e.text for e in w.log if e.kind == "prize.money"]
    assert len(paid) == 1 and f"paid at Falmouth for the {PRIZE}, condemned" in paid[0]
    assert vessel.done and vessel not in w.vessels.vessels


def test_fault_372_a_day_gone_by_with_no_sentence_is_set_again(off_falmouth):
    """A prize whose court's day is past, with no sentence on her and nothing left to pass one,
    as a save of 76922d3c may have her: the court sits seven days on, and her captor is paid.
    While the day is to come, or its job is in hand, it is not set twice. OLD (590287e1): no
    court ever sat on her, and nothing was said."""
    w, prize, _sq = _let_go(off_falmouth)
    rec, jobs = prize.vessel.prize, _brought_in_asleep(w, prize)
    prize.dealings.jobs.remove(jobs[0])
    w.run(120)
    assert not prize.dealings.jobs  # the day is to come yet
    rec["court_due"] = w.clock.tick
    w.run(120)
    jobs = _the_courts_day(w, prize)
    assert jobs[0].due_tick > w.clock.tick + 6 * 86400
    said = [e.text for e in prize.log if e.kind == "prize.court_sits"]
    assert len(said) == 2 and said[1].endswith("will sit on her in 7 days.")
    rec["court_due"] = w.clock.tick  # by her book it is past; the port has the job in hand
    w.run(120)
    assert [j for j in prize.dealings.jobs if j.kind == "prize_court"] == jobs
    purse = w.purse.pounds
    jobs[0].due_tick = rec["court_due"] = w.clock.tick + 90
    w.run(120)
    assert prize.vessel.prize["court"]["sentence"] == "condemned" and w.purse.pounds > purse
    assert len([e for e in prize.log if e.kind == "prize.court_sits"]) == 2


def test_fault_372_a_prize_of_war_asleep_lies_there_till_the_reserved_fourth_is_paid(off_falmouth):
    """The fourth the court keeps back with a later sentence is paid from her own minute. OLD
    (590287e1): she was gone from the sea five minutes after the first, and it was never paid."""
    w, prize, _sq = _let_go(off_falmouth)
    prize.vessel.prize["role_was"] = "privateer"
    jobs = _brought_in_asleep(w, prize)
    jobs[0].due_tick = w.clock.tick + 30
    w.run(900)
    account = prize.vessel.prize["court"]
    assert account["reserved"] > 0 and _rides_in_the_road(w, prize)
    purse = w.purse.pounds
    prize.vessel.prize["reserved_due"] = w.clock.tick
    w.run(60)
    assert w.purse.pounds == purse + account["reserved"]
    w.run(300)
    assert prize.vessel.done and prize.vessel not in w.vessels.vessels


@pytest.mark.parametrize("what", ["off her port", "her captor in"])
def test_fault_221_let_go_asleep_in_company_she_goes_in_and_is_not_lost_from_the_sea(
    off_falmouth, what
):
    """The prize asleep at her station when the rule lets her go: her passage is laid in that
    minute, to the road and no farther, and she rides there. OLD (590287e1): she had no plan for
    a second, and a far ship with none is done with the sea; the player was told that she parted
    company to go in, and she was nowhere."""
    w, prize, sq = _read(off_falmouth)
    _asleep(w, prize.vessel)
    w.run(120)
    port, vessel = w.dealings.ports["falmouth"], prize.vessel
    assert vessel.brain.state == prize.captain.state == "in company"
    vessel.position = destination(port.outer_road.position, 165.0, 1.5 * units.NAUTICAL_MILE)
    captor = port.anchorage.position if what == "her captor in" else vessel.position
    w.players._position = destination(captor, 90.0, 400.0)
    w.run(120)
    assert not vessel.squadron and vessel in w.vessels.vessels and not vessel.done
    assert [leg[2] for leg in vessel.plan if leg[0] == "to"] == ["Falmouth outer road"]
    w.run(1800)
    assert not prize.awake and _rides_in_the_road(w, prize)


def _retaken(w, prize):
    """The prize, taken when she was bound for Falmouth, retaken by the player's ship, who is
    of her own nation again for it."""
    prize.vessel.prize["intent_was"] = "bound for Falmouth"
    prize.vessel.prize["nation_was"] = "britain"
    P.retake(w, prize.vessel, by="the Amazon coming up", how="retaken", captor=w.players.vessel)
    assert not P.is_prize(prize.vessel)


def test_fault_372_a_ship_retaken_who_comes_in_asleep_lies_there_for_her_salvage(off_falmouth):
    """OLD (590287e1): the salvage court's day was set, and she was gone from the sea within five
    minutes of it: her recaptor was never paid."""
    w, prize, _sq = _let_go(off_falmouth)
    _retaken(w, prize)
    jobs = _brought_in_asleep(w, prize, "anchorage")
    assert jobs[0].payload["salvage"]
    purse = w.purse.pounds
    jobs[0].due_tick = w.clock.tick + 30
    w.run(60)
    assert prize.vessel.prize["court"]["sentence"] == "salvage" and w.purse.pounds > purse
    w.run(300)
    assert prize.vessel.done and prize.vessel not in w.vessels.vessels


def test_fault_372_a_ship_retaken_where_no_court_sits_for_it_is_gone_in_as_before(
    off_falmouth, monkeypatch
):
    """A port shut to her recaptor's nation has no court for her salvage: nothing is waited for."""
    w, prize, _sq = _let_go(off_falmouth)
    _retaken(w, prize)
    monkeypatch.setattr(type(w.ports), "stance", lambda self, port, nation: "closed")
    with pytest.raises(AssertionError):
        _brought_in_asleep(w, prize, "anchorage")
    assert [e.kind for e in prize.log if e.kind.startswith("prize.")][-1] == "prize.no_court"
    assert prize.vessel.done and prize.vessel not in w.vessels.vessels


def test_fault_221_a_prize_let_go_and_retaken_is_a_prize_let_go_no_more(off_falmouth):
    """Awake and asleep her way is any ship's into the port, to its anchorage. OLD (590287e1):
    given back to her own people, she was still taken no farther than the outer road."""
    w, prize, _sq = _let_go(off_falmouth)
    assert prize.captain.let_go_for("falmouth") == C.PRIZE
    _retaken(w, prize)
    assert prize.captain.let_go_for("falmouth") is None
    prize.vessel.brain._plan()
    assert prize.vessel.plan[-2][2] == "Carrick Road"
    w.run(120)
    assert prize.captain.legs[-1].words == "Carrick Road"


def test_fault_221_let_go_in_stays_her_course_is_shaped_when_she_is_about(off_falmouth):
    """The course shaped with the tack in hand is lost when she is about, and she sailed off
    full and by (`prize-home` at seed 9001): it is shaped again, once, for a ship let go."""
    w, prize, _sq = _let_go(off_falmouth)
    captain, shaped = prize.captain, []
    captain._shape_leg = lambda why="": shaped.append(why)
    captain._leg_reached = lambda leg, p: None
    p = C.Perception.read(prize)
    for let_go in (C.PRIZE, None):
        captain._business = {"from_company": let_go} if let_go else {}
        shaped.clear()
        for manoeuvre in ("tacking", "tacking", "", ""):
            p.manoeuvre = manoeuvre
            with w.as_hull(prize):
                captain._passage(p, [], set())
        assert shaped.count("she is about") == (1 if let_go else 0), shaped


def _a_model_at_her_captains_station(prize):
    """A made-up model seated as the prize's captain, which stands by for the bell."""
    stand = reply("", call("stand_by", until="eight bells"))
    st = make_station(prize, "captain", SamplingPolicy.in_lockstep(600, "notable", "urgent"))
    h = Harness(prize, st, Fake([stand] * 60, when_done=stand), save=lambda w, r: None)
    h.model_name, h.door = "the fake captain", "runner"
    h.start()
    assert prize.captain.seated and prize.captain.held and not prize.captain.commands
    return h


ORDER = "What we do now is our captain's to order."
KEEP = "If we keep our station we go where Amazon goes."
ASIDE = (
    "Our captain stands aside: we keep no station on Amazon, and stand on as we were last ordered "
    "till he carries on."
)
TOLD = {
    "off her port": (
        "prize.land_close",
        "We are off Falmouth, where we are bound: by our reckoning its outer road is "
        f"five miles and a half off. {KEEP} {ORDER}",
    ),
    "the land close": (
        "prize.land_close",
        "The land is close: by our reckoning a mile off, and we are bound for "
        f"Plymouth. {KEEP} {ORDER}",
    ),
    "her captor in": (
        "prize.captor_in",
        f"Amazon is gone in to Falmouth, and we are bound for Falmouth. {ORDER}",
    ),
}


def _brought_to_it(w, prize, what):
    """One of the three things that let a prize go, and neither of the others."""
    port = w.dealings.ports["falmouth"]
    road = port.outer_road.position
    if what == "her captor in":
        w.players.vessel.position = port.anchorage.position
        return
    if what == "the land close":
        prize.captain.intent = C.read_intent(prize, "bound for Plymouth")
    prize.navigation.set_reckoning(Position(road.lat_deg - 5.5 / 60.0, road.lon_deg))


@pytest.mark.parametrize("what", list(TOLD))
def test_fault_221_a_prize_a_model_commands_is_told_once_and_not_let_go(off_falmouth, what):
    """Her captain's station held by a model, no rule parts her: she keeps her book and her
    station, the model is told once why a prize under these rules would go, and a stand-by is
    ended by it; the player hears of no way of her own. OLD (be8aa737): the book of `in
    company` struck and her station with it, no passage laid, nothing said to the model, and
    the player told she made her own way in."""
    w, prize, sq = _read(off_falmouth)
    h = _a_model_at_her_captains_station(prize)
    w.run(5)
    assert h.agent.stand_by is not None
    vid, n, seen = str(prize.id), len(prize.log), len(h.turns)
    assert not [ln for ln in sq.minute(w) if ln[3].get("id") == vid] and len(prize.log) == n
    _brought_to_it(w, prize, what)
    said = [ln for _ in range(3) for ln in sq.minute(w) if ln[1] == "squadron.parted"]
    assert said == []
    told = [(e.kind, e.text) for e in prize.log[n:] if e.kind.startswith("prize.")]
    assert told == [TOLD[what]]
    assert vid in sq.members and vid in sq.prizes and prize.captain.state == "in company"
    assert "in company" in prize.standing.books_loaded()
    assert prize.vessel.prize["company"] == sq.id
    w.run(3)
    assert TOLD[what][1] in str([t.content for t in h.turns[seen:]])  # his stand-by ended by it


def test_fault_221_the_players_hand_on_a_prize_is_told_the_same(off_falmouth):
    """The player's own order given aboard her, her captain stands aside: she is let go by no
    rule while he does, and her log says what would have let her go, and that she keeps no
    station (OLD, 76922d3c: "If we keep our station we go where Amazon goes", when his order had
    struck it). Her command given back, she is let go when he has judged, and the player told."""
    w, prize, sq = _read(off_falmouth)
    prize.submit("sound the well")
    assert prize.captain.aside and prize.captain.held and prize.captain.state is None
    n = len(prize.log)
    _brought_to_it(w, prize, "off her port")
    assert [ln for ln in sq.minute(w) if ln[1] == "squadron.parted"] == []
    kind, text = TOLD["off her port"]
    assert [(e.kind, e.text) for e in prize.log[n:]] == [
        (kind, text.replace(f"{KEEP} {ORDER}", ASIDE))
    ]
    prize.captain.carry_on()
    parted = []
    for _ in range(10):  # his first judgement, five minutes after
        w.run(60)
        parted = [e.text for e in w.log if e.kind == "squadron.parted"]
        if parted:
            break
    assert parted == [f"{PRIZE} parts company, to make her own way into Falmouth."]


def test_fault_221_parted_by_an_order_with_the_players_hand_on_her_her_log_says_so(off_falmouth):
    """Her captain standing aside at the player's order, or held by an order over his head, and
    she is detached: her log says it, and when he has her again he takes her in from where she
    is. OLD (76922d3c): no word of it aboard, and the port's whole track, ten miles astern."""
    w, prize, sq = _read(off_falmouth)
    captain = prize.captain
    prize.submit("sound the well")
    n = len(prize.log)
    e = w.world_order(f'squadron "{sq.name}": detach {PRIZE}', "the test")
    assert e.data["result"] == "done", e.text
    assert [(e.kind, e.text) for e in prize.log[n:] if e.kind.startswith("prize.")] == [
        ("prize.parted", "We are of the company no more: detached by order.")
    ]
    captain.carry_on()
    prize.navigation.set_reckoning(Position(50.04, -4.98))
    with w.as_hull(prize):
        captain._plan(C.Perception.read(prize))
    assert [leg.words for leg in captain.legs] == ["Falmouth outer road"]

    w, prize, sq = _read(off_falmouth)
    assert (
        w.world_order(f'ship "{PRIZE}": order heave to for a watch', "x").data["result"] == "done"
    )
    assert prize.captain.state is None and not prize.captain.held
    n = len(prize.log)
    sq.leave(w, prize.id, "detached by order")
    assert "We are of the company no more: detached by order." in [e.text for e in prize.log[n:]]
    assert prize.captain.let_go_for("falmouth") == C.PRIZE


def test_fault_221_the_players_hand_taken_off_her_she_has_her_station_again(off_falmouth):
    """What the player is told of it: a small order aboard her strikes her station, and she
    stands on as she was when the Amazon hauls her wind; `captain: carry on` gives it back,
    while she is of his company, and she follows."""
    w, prize, sq = _read(off_falmouth)
    w.run(300)

    def kept():
        return prize.ship.extra["station"].get("last")

    prize.submit("sound the well")
    stood, last = math.degrees(prize.ship.heading) % 360.0, kept()
    w.submit("steer 160")
    w.run(1500)
    assert abs((math.degrees(prize.ship.heading) - stood + 180.0) % 360.0 - 180.0) < 5.0
    assert kept() == last
    prize.captain.carry_on()
    w.run(600)
    assert prize.captain.state == "in company" and str(prize.id) in sq.members
    assert kept() > last + 1500
    assert 90.0 < math.degrees(prize.ship.heading) % 360.0 < 220.0


def test_fault_221_a_model_whose_door_is_silent_is_told_that_she_was_let_go(off_falmouth):
    """No reply from the model at her captain's station: her captain's judgements stand in, she
    is held no more, and the rule lets her go; her log says so, for the model to read when it
    looks again. OLD (76922d3c): it was shown that he was "on passage", and not why."""
    w, prize, sq = _read(off_falmouth)
    h = _a_model_at_her_captains_station(prize)
    h.agent.deck = False
    h._sync_captain()
    assert prize.captain.seated and prize.captain.stand_in and not prize.captain.held
    n = len(prize.log)
    _brought_to_it(w, prize, "off her port")
    sq.minute(w)
    assert str(prize.id) not in sq.members and prize.captain.state is None
    assert [(e.kind, e.text) for e in prize.log[n:] if e.kind.startswith("prize.")] == [
        ("prize.parted", "We are of the company no more: to make our own way into Falmouth.")
    ]


def test_fault_221_told_again_when_she_has_stood_well_off_and_comes_back(off_falmouth):
    """Of the land, and of her captor gone in: told once, not again for a mile or two more or
    less, and again when she has stood off to half as far again and comes back to it. OLD
    (76922d3c): once in her whole life in the set."""
    w, prize, sq = _read(off_falmouth)
    prize.submit("sound the well")
    port = w.dealings.ports["falmouth"]
    road, his = port.outer_road.position, w.players.vessel

    def told(miles_off):
        prize.navigation.set_reckoning(destination(road, 150.0, miles_off * units.NAUTICAL_MILE))
        n = len(prize.log)
        sq.minute(w)
        return [e.kind for e in prize.log[n:] if e.kind.startswith("prize.")]

    assert told(7.0) == [] and told(4.5) == ["prize.land_close"]
    assert told(4.5) == [] and told(7.0) == [] and told(4.5) == []
    assert told(12.0) == [] and told(4.5) == ["prize.land_close"]

    was, out = his.position, bearing_and_distance(port.anchorage.position, road)[1]
    his.position = port.anchorage.position
    assert told(4.5) == ["prize.captor_in"] and told(4.5) == []
    his.position = destination(port.anchorage.position, 160.0, 1.2 * out)
    assert told(4.5) == []
    his.position = port.anchorage.position
    assert told(4.5) == []
    his.position = was
    assert told(4.5) == []
    his.position = port.anchorage.position
    assert told(4.5) == ["prize.captor_in"]
    # and afresh when she is held a second time, her own captain having had her between
    his.position = was
    prize.captain.carry_on()
    prize.navigation.set_reckoning(destination(road, 150.0, 7.0 * units.NAUTICAL_MILE))
    assert not prize.captain.held and sq.minute(w) is not None
    prize.captain.aside = True
    assert told(4.5) == ["prize.land_close"]


def test_fault_221_a_captor_who_only_passes_a_port_is_not_said_to_be_gone_in(off_falmouth):
    """The Amazon under way 1.8 miles outside Falmouth's road: aboard a prize whose station a
    model holds it is said that she is close off Falmouth, once; that she is gone in, once,
    when she is; and neither again as she comes out past the road. When she has stood well off,
    or the prize is held afresh, it is said again. The player is told the same of a prize let
    go. OLD (96c23cc1): "Amazon is gone in to Falmouth" of a ship who stood by it
    and on out to sea, and "Amazon being gone in" to her own captain."""
    w, prize, sq = _read(off_falmouth)
    port, his, vid = w.dealings.ports["falmouth"], w.players.vessel, str(prize.id)
    body = Q._body(w, vid)
    outside = destination(port.outer_road.position, 160.0, 1.8 * units.NAUTICAL_MILE)
    prize.captain.intent = C.read_intent(prize, "bound for Plymouth")
    prize.navigation.set_reckoning(Position(49.70, -5.40))
    his.position = outside
    assert sq._own_way_in(w, vid, body) == (
        "Amazon being close off Falmouth: she makes for Plymouth alone"
    )
    his.position = port.outer_road.position
    assert sq._own_way_in(w, vid, body) == "Amazon being gone in: she makes for Plymouth alone"

    h, was = _a_model_at_her_captains_station(prize), Position(49.70, -5.40)

    def told(at):
        his.position, n = at, len(prize.log)
        sq.minute(w)
        return [e.text for e in prize.log[n:] if e.kind == "prize.captor_in"]

    bound = f", and we are bound for Plymouth. {ORDER}"
    assert told(outside) == [f"Amazon is close off Falmouth{bound}"]
    assert told(outside) == []
    assert told(port.outer_road.position) == [f"Amazon is gone in to Falmouth{bound}"]
    assert told(port.outer_road.position) == told(outside) == []
    assert told(was) == [] and told(outside) == [f"Amazon is close off Falmouth{bound}"]
    his.position = was
    h.leave("the test is done", how="the test", final=True)
    assert not prize.captain.held and sq.minute(w) is not None and vid in sq.members
    prize.captain.aside = True
    assert len(told(outside)) == 1


def test_fault_221_parted_by_an_order_while_a_model_commands_her_he_is_told(off_falmouth):
    """`squadron "...": detach` with a model at her captain's station: nothing of hers is struck
    and he is told. His station given up, her own captain lays her passage in. OLD (be8aa737):
    her book struck, and no word of it aboard."""
    w, prize, sq = _read(off_falmouth)
    h = _a_model_at_her_captains_station(prize)
    n = len(prize.log)
    e = w.world_order(f'squadron "{sq.name}": detach {PRIZE}', "the test")
    assert e.data["result"] == "done", e.text
    assert [(e.kind, e.text) for e in prize.log[n:] if e.kind.startswith("prize.")] == [
        (
            "prize.parted",
            "We are of the company no more: detached by order. The order to keep our station "
            "stands till our captain ends it.",
        )
    ]
    assert "in company" in prize.standing.books_loaded()
    h.leave("the test is done", how="the test", final=True)
    assert not prize.captain.held
    w.run(300)
    assert prize.captain.state in ("on passage", "beating")
    assert prize.captain.legs and "in company" not in prize.standing.books_loaded()


def _a_merchant_let_go(off_falmouth, lading="Plymouth", port="Falmouth"):
    """A merchant brig in no one's charge, joined to the player's company off Falmouth and
    detached by order, making for her port: (the world, the set, her, her captain)."""
    w, _prize, sq = _read(off_falmouth)
    at = destination(w.players.position, 120.0, 900.0)
    lat, lon = (f"{int(abs(x))} {abs(x) % 1 * 60:.2f}" for x in (at.lat_deg, at.lon_deg))
    _ordered(w, f'ship: a merchant brig "Nancy" of britain at {lat} N {lon} W, bound for {port}')
    _ordered(w, f'ship "Nancy": intent trade 60 tons of wine from {lading} to {port}')
    _ordered(w, f'squadron "{sq.name}": join Nancy')
    w.run(180)
    _ordered(w, f'squadron "{sq.name}": detach Nancy')
    w.run(300)
    brig = w.vessels.find("Nancy")
    captain = brig.crew.captain
    assert captain.let_go_for(port.lower()) and captain.legs and captain.state == "on passage"
    return w, sq, brig, captain


def _ordered(w, order):
    e = w.world_order(order, "the test")
    assert e.data["result"] == "done", e.text


def _asleep(w, brig):
    w.scenario.crewed = {"range_nm": -2.0}  # every ship beyond it
    demote(w, brig)
    assert not brig.crew.awake


def _a_merchant_let_go_and_asleep(off_falmouth, lading):
    w, _sq, brig, captain = _a_merchant_let_go(off_falmouth, lading)
    _asleep(w, brig)
    return w, brig, captain


def _left_to_herself(w, brig, hours, seen):
    """The sea's minutes for her alone (`ships.Vessels.tick`), the rest of the sea at a stand:
    her brain judges, her body moves, and nothing is ordered. `seen` is called every minute,
    and ends it."""
    for _ in range(int(hours * 60)):
        w.clock.tick += 60
        brig.brain.tick()
        brig.tick(w, 60.0)
        mirror_far(brig.crew)
        if seen():
            return
    raise AssertionError(f"{hours} hours, and not there: {brig.brain.intent.words}")


@pytest.mark.parametrize("lading, hours", [("Plymouth", 100), ("Brest", 300)])
def test_fault_221_a_merchant_let_go_and_asleep_trades_out_and_home_by_the_tracks(
    off_falmouth, lading, hours
):
    """Left to herself asleep she goes in to Falmouth by the marks her captain had laid, sells,
    trades out to her port of lading and is bound for Falmouth again: each plan since is what any
    trader from there is given, no line of it across the land but in a port's own water, and she
    comes in. OLD (a45bec40 to 590287e1): home again by "Falmouth outer road, Carrick Road", the
    last two marks of the voyage before the last: 36 miles across the land from Plymouth, 110
    from Brest."""
    w, brig, captain = _a_merchant_let_go_and_asleep(off_falmouth, lading)
    brain, planner, voyages = brig.brain, C.Planner(w), []

    def marks():
        return [leg[1:3] for leg in brig.plan if leg[0] == "to"]

    assert [m[1] for m in marks()] == [leg.words for leg in captain.legs[captain.leg_i :]]

    def seen():
        if not voyages or voyages[-1][0] is not brain.intent:
            voyages.append((brain.intent, captain.let_go_for(brain.intent.destination)))
            if len(voyages) > 1:  # sold, bought, and under way
                any_traders = planner.legs_for(
                    brain.intent, brig.position, brain._departing, brain._berth_figures()
                )
                assert [m[1] for m in marks()] == [
                    leg[2] for leg in B._plan_of_legs(any_traders) if leg[0] == "to"
                ]
                at = [m[0] for m in marks()]
                assert bearing_and_distance(brig.position, at[0])[1] < 12 * units.NAUTICAL_MILE
                assert all(planner.clear(a, b, 0.0, 0.0) for a, b in itertools.pairwise(at[:-1]))
        return len(voyages) == 3 and brain.state == "in port" and brig.plan[0][0] == "anchor"

    _left_to_herself(w, brig, hours, seen)
    assert [v[0].destination for v in voyages] == ["falmouth", lading.lower(), "falmouth"]
    assert [v[1] for v in voyages] == [True, None, None]
    berth = w.ports.ports["falmouth"].anchorage.position
    assert bearing_and_distance(brig.position, berth)[1] < units.NAUTICAL_MILE


def test_fault_221_what_she_takes_up_asleep_is_told_to_her_captain(off_falmouth):
    """The marks he had laid, the port he weighed from and the word that he was let go are of
    the voyage he was on: on another they are put by, and he lays his own when he is woken; the
    port named again, by an order to her, he is still let go to make his way into it. Of a set
    again, he is in company, and let go of it he is let go afresh. OLD (590287e1): kept all of
    it, and woken bound for Plymouth he stood back for Falmouth's outer road."""
    w, brig, captain = _a_merchant_let_go_and_asleep(off_falmouth, "Plymouth")
    brain, sq = brig.brain, w.squadrons.commanded_by(w.players.id)
    captain._departing = "plymouth"
    brain.set_intent("bound for Falmouth")
    assert captain.intent is brain.intent and captain.legs == []
    assert captain.let_go_for("falmouth")
    w.world_order(f'squadron "{sq.name}": join Nancy', "the test")
    brain.state = None  # judged afresh, as when she weighs or has done with a chase
    w.run(60)
    assert brain.state == captain.state == "in company"
    assert not captain.let_go_for("falmouth")
    sq.leave(w, str(brig.id), "the test")
    assert captain.let_go_for("falmouth") and captain.state is None
    brain.set_intent("trade 60 tons of tin from Falmouth to Plymouth")
    brain._plan()
    assert captain.intent is brain.intent and captain._departing == ""
    assert not captain.let_go_for("plymouth")
    brain.set_intent("trade 60 tons of wine from Plymouth to Falmouth")
    assert not captain.let_go_for("falmouth")
    brain.set_intent("trade 60 tons of tin from Falmouth to Plymouth")
    brain._plan()
    w.scenario.crewed = {"range_nm": 200.0}
    w.run(180)
    assert brig.crew.awake and captain.legs[-1].words == "the anchorage in the Sound"
    assert "Falmouth outer road" not in [leg.words for leg in captain.legs]


def _carried_west(w, brig):
    """The set's four hours to the westward, and hers with it, at a stroke: from off Falmouth to
    off Mounts Bay, with the Lizard between."""
    for hull in (w.players, brig.crew):
        hull._position = destination(hull.position, 250.0, 22 * units.NAUTICAL_MILE)
    brig.position = brig.crew.position
    w.run(120)


def _her_way_in_from_mounts_bay(w, brig, captain):
    """Her far plan laid where she is now: Falmouth's track from its first mark, as any ship's
    from there, clear of the land; and he has no mark left of the passage he laid before."""
    assert not brig.squadron and captain.legs == [] and captain.let_go_for("falmouth")
    brig.brain._plan()
    _laid_from_mounts_bay(w, brig, brig.plan)


def _laid_from_mounts_bay(w, brig, plan):
    """This plan of hers, asleep off Mounts Bay, is the way in round the Lizard."""
    assert not brig.crew.awake and brig.position.lon_deg < -5.4
    at = [leg[1:3] for leg in plan if leg[0] == "to"]
    assert [m[1] for m in at][:2] == ["49 52 N 5 06 W", "50 00 N 4 57 W"]
    assert at[-1][1] == "Carrick Road"
    planner, way = C.Planner(w), [brig.position, *(m[0] for m in at[:-1])]
    assert all(planner.clear(a, b, 0.0, 0.0) for a, b in itertools.pairwise(way))


@pytest.mark.parametrize("judged_afresh", [False, True])
def test_fault_221_joined_again_asleep_and_let_go_far_off_she_does_not_make_for_her_old_marks(
    off_falmouth, judged_afresh
):
    """Asleep on her way into Falmouth she is of a set again, is carried round the Lizard and is
    detached there, asleep still: whether she had kept the name of her passage or had come into
    company. OLD (590287e1): his state was not `in company`, so nothing of his was struck, and
    from Mounts Bay she made for Falmouth's outer road across the land."""
    w, sq, brig, captain = _a_merchant_let_go(off_falmouth)
    _asleep(w, brig)
    _ordered(w, f'squadron "{sq.name}": join Nancy')
    if judged_afresh:
        brig.brain.state = None  # as when she weighs, or has done with a chase
    _carried_west(w, brig)
    assert (brig.brain.state == "in company") is judged_afresh
    assert (captain.state == "in company" and captain.legs == []) is judged_afresh
    _ordered(w, f'squadron "{sq.name}": detach Nancy')
    _her_way_in_from_mounts_bay(w, brig, captain)


@pytest.mark.parametrize("in_company_first", [False, True])
def test_fault_221_let_go_far_off_with_an_order_over_his_head_he_does_not_keep_his_old_marks(
    off_falmouth, in_company_first
):
    """The same awake: of a set again, an order over his head before he has judged it or after,
    carried off, detached, and put to sleep. OLD (590287e1): no state of his to strike, so the
    marks he had laid off Falmouth stood, and were her far plan from Mounts Bay."""
    w, sq, brig, captain = _a_merchant_let_go(off_falmouth)
    his = list(captain.legs)
    _ordered(w, f'squadron "{sq.name}": join Nancy')
    captain.leave_company("the test")  # awake and on her own passage: the marks he steers by
    assert his and captain.legs == his
    if in_company_first:
        w.run(120)
        assert captain.state == "in company" and captain.legs == []
    _ordered(w, 'ship "Nancy": order make sail')
    assert captain.state is None and captain.over_head_until is not None
    _carried_west(w, brig)
    _ordered(w, f'squadron "{sq.name}": detach Nancy')
    _asleep(w, brig)
    _her_way_in_from_mounts_bay(w, brig, captain)


@pytest.mark.parametrize("road", ["detached", "dissolved", "released"])
def test_fault_395_a_trader_asleep_in_company_parts_and_her_captain_takes_her_in(
    off_falmouth, road
):
    """A merchantman with a whole company falls asleep at her station and is let go there: her
    captain sleeps through it, and his voyage is laid from where she is as she parts. OLD
    (590287e1): gone from the sea a second after, and her people with her."""
    w, sq, brig, _captain = _a_merchant_let_go(off_falmouth)
    _ordered(w, f'squadron "{sq.name}": join Nancy')
    w.run(180)
    _asleep(w, brig)
    w.run(120)
    assert brig.plan == [("station", sq.id)] and not brig.crew.awake
    if road == "detached":
        _ordered(w, f'squadron "{sq.name}": detach Nancy')
    elif road == "dissolved":
        _ordered(w, f'squadron "{sq.name}": dissolve')
    else:
        _ordered(w, 'ship "Nancy": under the orders of nobody')
    w.run(1200)
    assert brig in w.vessels.vessels and not brig.done and not brig.crew.awake
    assert w.squadrons.of(brig.id) is None and brig.brain.state == "on passage"
    marks = [leg[2] for leg in brig.plan if leg[0] == "to"]
    assert marks and marks[-1] == "Carrick Road" and brig.speed_kn > 1.0


def _told_to_steer_west(w, _sq, brig):
    _ordered(w, 'ship "Nancy": order steer west')
    assert brig.crew.captain.over_head_until is not None


def _the_players_hand(_w, _sq, brig):
    brig.crew.submit("steer west")
    assert brig.crew.captain.aside


def _her_command_given_up(_w, _sq, brig):
    brig.crew.captain.give_up("Mr. Bush")
    assert brig.crew.captain.aside


def _a_model_has_her(_w, _sq, brig):
    _a_model_at_her_captains_station(brig.crew)
    assert brig.crew.captain.state == "on passage"


def _of_a_set_again_and_let_go(w, sq, brig):
    _ordered(w, f'squadron "{sq.name}": join Nancy')
    w.run(120)
    _ordered(w, f'squadron "{sq.name}": detach Nancy')


def _in_the_state(state):
    def put(_w, _sq, brig):
        brig.crew.captain.state = state

    return put


OUT_OF_HIS_MARKS = {
    "an order over his head": (_told_to_steer_west, None),
    "the player's hand on her": (_the_players_hand, None),
    "her command given up": (_her_command_given_up, None),
    "a model at his station": (_a_model_has_her, "on passage"),
    "let go and not yet judged": (_of_a_set_again_and_let_go, None),
    **{
        state: (_in_the_state(state), state)
        for state in (
            "in distress",
            "keeping station",
            "investigating a stranger",
            "chasing",
            "evading",
            "engaging",
            "taking possession",
            "struck",
            "hove to for weather",
            "running for shelter",
            "at anchor",
            "in port",
        )
    },
}


@pytest.mark.parametrize("how", list(OUT_OF_HIS_MARKS))
def test_fault_221_put_to_sleep_when_he_is_not_steering_by_his_marks_she_is_not_given_them(
    off_falmouth, how
):
    """Let go, awake, his marks into Falmouth laid; then she goes another way than by them, his
    own state or another's hand upon her, and is asleep off Mounts Bay, the Lizard between. Her
    far plan, or the one she lays when she has done with it, is from where she is. OLD
    (96c23cc1): whoever had her, his marks were her far plan, across the land; and with a model
    at his station his state was "on passage" the while."""
    w, sq, brig, captain = _a_merchant_let_go(off_falmouth)
    put, state = OUT_OF_HIS_MARKS[how]
    put(w, sq, brig)
    for hull in (w.players, brig.crew):
        hull._position = destination(hull.position, 250.0, 22 * units.NAUTICAL_MILE)
    brig.position = brig.crew.position
    assert captain.state == state and captain.marks_he_steers_by() == ()
    assert captain.let_go_for("falmouth")
    _asleep(w, brig)
    if brig.brain.state != "on passage":
        brig.brain._enter("on passage")
    held = brig.brain.over_head
    _laid_from_mounts_bay(w, brig, held["plan"] if held else brig.plan)


GIVEN = {"on passage": True, "beating": True} | dict.fromkeys(
    (
        "an order over his head",
        "the player's hand on her",
        "her command given up",
        "a model at his station",
        "in distress",
        "keeping station",
    ),
    False,
)


@pytest.mark.parametrize("how", list(GIVEN))
def test_fault_221_put_to_sleep_steering_by_his_marks_and_not_else_she_is_given_them(
    off_falmouth, how
):
    """At the outer road, past it by his own plan, with one mark left and no land before it.
    Steering by it he is not sent back to the road; where another has her, or she works a
    ground or lies aground, a plan is laid at once as well, but from where she is."""
    w, sq, brig, captain = _a_merchant_let_go(off_falmouth)
    captain.leg_i = len(captain.legs) - 1
    brig.crew._position = brig.position = captain.legs[-2].position
    if GIVEN[how]:
        captain.state = how
        assert [leg.words for leg in captain.marks_he_steers_by()] == ["Carrick Road"]
    else:
        OUT_OF_HIS_MARKS[how][0](w, sq, brig)
    _asleep(w, brig)
    held = brig.brain.over_head
    marks = [leg[2] for leg in (held["plan"] if held else brig.plan) if leg[0] == "to"]
    assert marks == (["Carrick Road"] if GIVEN[how] else ["Falmouth outer road", "Carrick Road"])


def test_fault_221_steering_by_his_marks_again_with_a_cape_between_she_is_not_given_them(
    off_falmouth,
):
    """A chase has taken her round the Lizard, and he is on passage again, his old marks before
    him as they were: awake his officers see the land; asleep the chart is asked."""
    w, _sq, brig, captain = _a_merchant_let_go(off_falmouth)
    captain._enter("chasing")
    _carried_west(w, brig)
    captain._enter("on passage")
    assert [leg.words for leg in captain.marks_he_steers_by()][-1] == "Carrick Road"
    _asleep(w, brig)
    _laid_from_mounts_bay(w, brig, brig.plan)


@pytest.mark.parametrize("miles, bearing", [(1.0, 150.0), (1.25, 180.0)])
def test_fault_221_asleep_behind_penlee_point_she_comes_in_round_it(off_falmouth, miles, bearing):
    """A trader let go for Plymouth and put to sleep under Penlee Point, on no marks of her
    captain's, comes in to her berth, and no minute of her way is ashore. OLD (96c23cc1): over
    the point to Cawsand Bay."""
    w, sq, brig, _captain = _a_merchant_let_go(off_falmouth, "Falmouth", "Plymouth")
    _told_to_steer_west(w, sq, brig)
    port = w.ports.ports["plymouth"]
    at = destination(port.outer_road.position, bearing, miles * units.NAUTICAL_MILE)
    brig.crew._position = brig.position = at
    _asleep(w, brig)

    def seen():
        depth = w.chart.depth_at(brig.position)
        berthed = bearing_and_distance(brig.position, port.anchorage.position)[1]
        if berthed < 0.5 * units.NAUTICAL_MILE:
            return brig.brain.state == "in port"
        assert depth is None or depth > 0, (brig.position, brig.brain.over_head)
        return False

    _left_to_herself(w, brig, 24, seen)


def test_fault_221_ordered_to_the_westward_she_comes_in_round_the_lizard(off_falmouth):
    """The same sailed: a trader let go, ordered to steer west over his head, asleep off Mounts
    Bay, and left to herself. She comes in to her berth, and no minute of her way is ashore. OLD
    (96c23cc1): across the Lizard."""
    w, sq, brig, _captain = _a_merchant_let_go(off_falmouth)
    _told_to_steer_west(w, sq, brig)
    _carried_west(w, brig)
    _asleep(w, brig)
    berth = w.ports.ports["falmouth"].anchorage.position

    def seen():
        if bearing_and_distance(brig.position, berth)[1] < 2 * units.NAUTICAL_MILE:
            return brig.brain.state == "in port"
        depth = w.chart.depth_at(brig.position)
        assert depth is None or depth > 0, (brig.position, brig.brain.over_head)
        return False

    _left_to_herself(w, brig, 48, seen)
