"""The prize that followed her captor ashore (carried fault 221): `data/scenarios/prize-home.yaml`
as shipped, and the rule that mends it. A ship in company steers by her leader's bearing and
distance and reads no land. So a prize is let go off the port she is sent to, a ship let go
from her set is told so, and her loss is told to the player as the loss of his prize."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from freesail import units
from freesail.core import replay
from freesail.world import captains as C
from freesail.world import squadrons as Q
from freesail.world.geo import Position, bearing_and_distance
from freesail.world.scenarios import begin, load_scenario, make_scenario_world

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


@pytest.mark.parametrize("seed", [7, 11, 42])
def test_truth_7_1105_the_prize_is_afloat_when_the_amazon_has_anchored_and_after(seed):
    """Carried fault 221: `prize-home` as shipped, no order given to the prize, played to
    20:00. She never takes the ground, and lies at an anchor of her own in Falmouth's outer
    road at the end; the player is told once that she parts company, and why. OLD (1fb32c39):
    cast away at every seed, at 18:54, 19:24 and 17:16."""
    sf = load_scenario(HOME)
    sf.scenario.seed = seed
    w = make_scenario_world(sf)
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


def test_fault_221_only_a_prize_is_let_go_and_only_off_her_port_or_her_leader_gone_in(off_falmouth):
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
    close = "the land being close: she makes for Plymouth alone"
    assert Q._sea_room_nm(w, at["here"]) < 3.0
    assert sq._own_way_in(w, vid, body) == close
    captain.doctrine = SimpleNamespace(threshold=lambda key, default=None: 1.0)
    assert sq._own_way_in(w, vid, body) == ""
    captain.doctrine = C.load_doctrine("prize-master")
    assert sq._own_way_in(w, vid, body) == close
    # her leader within a port that is not hers, and she well off the land
    at["here"] = Position(49.70, -5.40)
    assert sq._own_way_in(w, vid, body) == ""
    w.players.vessel.position = port.anchorage.position
    assert sq._own_way_in(w, vid, body) == "Amazon being gone in: she makes for Plymouth alone"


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
