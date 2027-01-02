"""The grounding (spec M5 §18; package 34): the tide over the tiles and the charted
dangers, the strike and its consequences (the stop, the masts, the leak, the well), the
master's word by his own tide, and floating off on the flood. Truth 66 of spec M5 §19."""

from __future__ import annotations

import math
from dataclasses import replace
from datetime import datetime

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import ground as G
from freesail.world.geo import Position, bearing_and_distance

FRIGATE = "data/ships/frigate-36.yaml"
SCHOONER = "data/ships/topsail-schooner.yaml"
BRIG, CUTTER = "data/ships/brig.yaml", "data/ships/cutter.yaml"
REGION = "channel-west"
THE_MANACLES = Position(50.04666, -5.04419)
# fourteen miles east-south-east of the Manacles, in the forty-fathom water
APPROACH = Position(49.88, -4.78)
THE_HIGH = [
    {
        "name": "the old high over Biscay",
        "kind": "high",
        "radius_km": 900,
        "track": [
            {"at": "1805-06-11T12:00", "x_km": 300, "y_km": -500, "hpa": 1024},
            {"at": "1805-06-13T12:00", "x_km": 500, "y_km": -600, "hpa": 1022},
        ],
    }
]


def thick_world(
    ship: str, pos: Position, heading: float, start: datetime, from_deg=180.0, knots=15.0
):
    """A world in a mile of fog on a pinned wind (the sky pinned wants a system, as the
    gate's thick passage has one)."""
    sc = Scenario(
        start_time=start,
        wind_from_deg=from_deg,
        wind_speed_kn=knots,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=heading,
        position={"lat_deg": pos.lat_deg, "lon_deg": pos.lon_deg},
        region=REGION,
        sky={"sky": "thick", "weather": "fog", "visibility": "a mile"},
        weather=[
            {"at": "1805-06-12T00:00", "from_deg": from_deg, "knots": knots, "air_mass": "neutral"}
        ],
        systems=THE_HIGH,
    )
    return make_world(7, ship, sc)


def run_until_aground(world, hours: float):
    for _ in range(int(hours * 60)):
        world.run(60)
        if world.ship.extra.get("aground"):
            return True
    return False


def miles_to_the_manacles(world) -> float:
    return units.m_to_nm(bearing_and_distance(world.position, THE_MANACLES)[1])


# ---------------------------------------------------------------------------
# Truth 66
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def standing_on_by_account():
    """The schooner on the ebb of 12 June 1805 (high water about five in the morning),
    steering for the Manacles through fog by her account alone."""
    w = thick_world(SCHOONER, APPROACH, 300.0, datetime(1805, 6, 12, 5, 0))
    w.submit("set plain sail")
    w.submit("steer NW by W")
    aground = run_until_aground(w, 5.0)
    return w, aground


def test_truth_66_standing_on_by_account_grounds_the_schooner_on_the_ebb_at_the_logs_speed(
    standing_on_by_account,
):
    """Spec M5 §19, truth 66, first clause: "Standing on by account across the reckoning's
    ellipse toward the Manacles in thick weather grounds the schooner on the ebb at the
    speed the log gives"."""
    w, aground = standing_on_by_account
    assert aground
    strike = [e for e in w.log if e.kind == "ship.aground"]
    assert len(strike) == 1
    e = strike[0]
    assert e.severity.value == "urgent"
    assert not e.data["rising"] and "on the ebb" not in e.text and "the tide falling" in e.text
    assert miles_to_the_manacles(w) < 2.0  # the shore about the Manacles
    logs = [x for x in w.log if x.kind == "log.read"]
    assert logs and abs(e.data["speed_kn"] - float(logs[-1].data["knots"])) < 1.5
    assert "she struck at five knots" in e.text or "she struck at six knots" in e.text
    # the fog hid the land till it was close aboard: nothing seen beyond a mile and a half
    seen = [x for x in w.log if x.kind == "lookout.sighting" and x.tick > 0]
    close = 1.5 * units.NAUTICAL_MILE
    assert all(x.data.get("distance_m", x.data["estimate_m"]) < close for x in seen), seen
    # the consequences: her way over the ground checked (the stream runs past her), the
    # carpenter's report, the master's word
    assert w.ship.dyn.speed < 1.0 and w.ship.extra["aground"]
    assert [x for x in w.log if x.kind == "ship.leak"]
    master = [x for x in w.log if x.kind == "ground.master"]
    assert master and "by the epitome" in master[0].text and "flood" in master[0].text
    # held fast: the stream runs past her and she does not move
    pos = w.position
    w.run(600)
    assert bearing_and_distance(pos, w.position)[1] < 1.0
    assert w.readings.words("anchor").startswith("aground")


def test_truth_66_the_same_passage_with_the_lead_going_hourly_does_not_ground():
    """Truth 66, second clause: the deep-sea lead hourly (the ship brought to for it, as
    the Channel Soundings are struck), the master hauling off at the forty-fathom line
    the pilots make the mark of the Lizard's and the Manacles' ground."""
    w = thick_world(SCHOONER, APPROACH, 300.0, datetime(1805, 6, 12, 5, 0))
    w.submit("set plain sail")
    w.submit("steer NW by W")
    for line in (
        'standing order "bring to for the lead": every hour then heave to',
        'standing order "the deep-sea lead": at hove to then heave the deep-sea lead',
        'standing order "fill away after the cast": at a sounding then fill away',
        'standing order "stand on": at filled away, if the depth exceeds 40 fathoms '
        "then steer NW by W",
        # forty fathoms and less (package 37f): heaving to takes her way off before
        # "Hove to" is said, the casts fall a few minutes later, and the third found
        # forty fathoms to the fathom, which "under 40" and "exceeds 40" both let pass
        'standing order "haul off": at filled away, if the depth is under 41 fathoms then steer SE',
    ):
        assert w.submit(line).kind != "order.refused", line
    aground = run_until_aground(w, 6.0)
    assert not aground
    casts = [e for e in w.log if e.kind == "sounding"]
    assert len(casts) >= 5 and all(e.data["deep"] for e in casts)
    assert any(e.data["fathoms"] < 40.0 for e in casts)  # the line found, and hauled off from
    assert miles_to_the_manacles(w) > 1.5


# ---------------------------------------------------------------------------
# The consequences, each
# ---------------------------------------------------------------------------


def test_a_rock_at_speed_shocks_the_masts_and_stoves_her_and_the_well_rises():
    """The strike on a charted rock at six knots: the topmasts shaken (a strain warning
    or a spar carried away), the carpenter's report of her stove, the well rising by the
    foot, and in time (package 73: the water the keeper's) bilged and filled where she lies."""
    # the frigate run on to the Manacles from the south-east on the flood at six knots
    start = datetime(1805, 6, 12, 12, 0)
    w = thick_world(FRIGATE, Position(50.025, -5.015), 315.0, start, from_deg=180.0, knots=22.0)
    w.submit("set plain sail")
    w.submit("steer NW")
    assert run_until_aground(w, 1.5)
    strike = [e for e in w.log if e.kind == "ship.aground"][0]
    assert "(rock)" in strike.data["where"] or strike.data["rock"]
    assert strike.data["speed_kn"] >= G.SHOCK_SPEED_KN  # the blow felt in the masts
    leak = [e for e in w.log if e.kind == "ship.leak"]
    assert leak and "stove on the rock" in leak[0].text
    rate = w.ship.extra["leak_m_per_h"]
    assert rate >= G.LEAK_ROCK_M_PER_H * (4.0 / G.LEAK_REFERENCE_KN) ** 2
    w.run(3600)
    rising = [e for e in w.log if e.kind == "well.rising"]
    assert rising and "in the well" in rising[0].text
    w.run(6 * 3600)
    bilged = [e for e in w.log if e.kind == "ship.foundered"]
    assert bilged and "bilged on the ground" in bilged[0].text


def test_the_director_stops_the_leak_and_pumps_her_out_and_the_well_stays_dry():
    """The hotfix's two forms of the director's `aboard:` table, kept as his causes beside
    the carpenter and the pumps (package 73): on the rock the leak stopped holds the well
    but for the seams' trickle, the well pumped out empties it and the carpenter counts
    the feet afresh; each is doubted when there is nothing to stop or pump; a replay comes
    back to the same ship."""
    from freesail.api.session import ship_factory
    from freesail.core import replay
    from freesail.world import orders as WO

    start = datetime(1805, 6, 12, 12, 0)
    w = thick_world(FRIGATE, Position(50.025, -5.015), 315.0, start, from_deg=180.0, knots=22.0)
    # nothing to stop or pump before she strikes
    assert "no leak to stop" in WO.doubt(w, WO.parse("aboard: the leak stopped"))
    assert "dry already" in WO.doubt(w, WO.parse("aboard: the well pumped out"))
    w.submit("set plain sail")
    w.submit("steer NW")
    assert run_until_aground(w, 1.5)
    w.run(3600)
    hull = w.ship.hull
    assert hull.water_in_well_m > G.FOOT_M and w.ship.extra["leak_m_per_h"] > 0.0
    assert WO.doubt(w, WO.parse("aboard: the leak stopped")) is None
    e = w.world_order("aboard: the leak stopped", "the test")
    assert e.data["result"] == "done" and "the leak stopped" in e.text
    assert w.ship.extra["leak_m_per_h"] == 0.0
    said = [x for x in w.log if x.kind == "aboard.found"][-1]
    assert said.text.startswith("The carpenter reports the leak found and stopped")
    held = hull.water_in_well_m
    w.run(3600)
    # aground still, and gaining no more but the seams she works (package 73: a trickle)
    assert hull.water_in_well_m < held + 0.05
    assert "no leak to stop" in WO.doubt(w, WO.parse("aboard: the leak stopped"))
    e = w.world_order("aboard: the well pumped out [reason: the test]", "the test")
    assert e.data["result"] == "done" and "the well pumped dry" in e.text
    assert hull.water_in_well_m == 0.0 and w.water.state.feet_said == 0
    assert "dry already" in WO.doubt(w, WO.parse("aboard: the well pumped out"))
    back = replay.replay_world(w, ship_factory)
    assert back.ship.hull.water_in_well_m == 0.0
    assert back.ship.extra["leak_m_per_h"] == 0.0
    assert back.log.digest() == w.log.digest()


def test_the_blow_of_the_strike_shakes_the_topmasts_and_carries_them_away_at_speed():
    """`strain.shock_spars`: the strike at six knots is one strain of the rating on the
    topmasts and above (half on the lower masts), which wears them and warns; at nine
    knots (a strain of 2.25) they carry away by the strain stream's draw or for certain
    when spent. The ground hands the physics the ratio (speed / SHOCK_SPEED_KN) squared."""
    from freesail.physics import strain

    w = make_world(7, FRIGATE, Scenario(wind_speed_kn=10.0, gustiness=0.0, variability=0.0))
    ship = w.ship
    topmasts = [s for s in ship.spars.values() if s.cls == "topmast"]
    before = {s.id: s.condition for s in topmasts}
    strain.shock_spars(ship, (5.0 / G.SHOCK_SPEED_KN) ** 2)  # five knots: nothing felt
    assert all(s.condition == before[s.id] for s in topmasts)
    strain.shock_spars(ship, (7.0 / G.SHOCK_SPEED_KN) ** 2)  # seven: shaken and warned
    assert all(s.condition < before[s.id] for s in topmasts)
    w.run(1)
    assert [e for e in w.log if e.kind == "strain.warning"]
    strain.shock_spars(ship, (12.0 / G.SHOCK_SPEED_KN) ** 2)  # twelve: a strain of four
    w.run(1)
    assert any(s.wrecked for s in topmasts)
    assert [e for e in w.log if e.kind == "spar.carried_away"]


def on_the_falmouth_bank():
    """The frigate on Falmouth bank off Pendennis, two fathoms and a half, taken slowly on
    the ebb of the forenoon from the east."""
    sc = Scenario(
        start_time=datetime(1805, 6, 12, 7, 0),
        wind_from_deg=90.0,
        wind_speed_kn=8.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=270.0,
        ship_speed_kn=2.0,
        position={"lat_deg": 50.152, "lon_deg": -5.030},
        region=REGION,
    )
    w = make_world(7, FRIGATE, sc)
    w.submit("set the fore topsail")
    assert run_until_aground(w, 1.0)
    return w


def afloat_after(w, hours: float):
    for _ in range(int(hours * 60)):
        w.run(60)
        if not w.ship.extra.get("aground"):
            return [e for e in w.log if e.kind == "ship.afloat"][-1]
    return None


def test_a_kedge_laid_out_aground_and_hove_taut_heaves_her_off_before_the_flood_alone():
    """The kedging off (2026-10-21): the kedge laid out aground by the boat to the deep
    water astern and hove taut. Hard on at low water it comes home and says so, and she
    lies as she was; as the flood makes, the grip of the ground lessens until the kedge's
    strain heaves her off, before the tide alone would float her (the same bank, the same
    seed, no kedge). Conservative: a kedge holds some four times its weight."""
    plain = on_the_falmouth_bank()
    plain.submit("take in the fore topsail")
    alone = afloat_after(plain, 12.0)
    assert alone is not None and "kedge" not in alone.text

    w = on_the_falmouth_bank()
    w.submit("take in the fore topsail")
    e = w.submit("lay out a kedge to the E")
    assert e.kind == "order.accepted", e.text
    for _ in range(90):
        w.run(60)
        if [x for x in w.log if x.kind == "ship.kedged"]:
            break
    assert [x for x in w.log if x.kind == "ship.kedged"]
    assert w.ship.extra.get("aground")
    e = w.submit("heave in the kedge to 20 fathoms")
    assert e.kind == "order.accepted", e.text
    w.run(1200)
    assert w.ship.extra.get("aground")  # hard on at low water: the kedge cannot do it
    home = [x for x in w.log if x.kind == "ground.kedge_home"]
    assert len(home) == 1 and "too hard on" in home[0].text
    assert home[0].data["pull_kn"] < home[0].data["grip_kn"]
    off = afloat_after(w, 12.0)
    assert off is not None and off.data.get("kedged")
    assert off.text.startswith("She is hove off by the kedge, and afloat again")
    assert off.tick < alone.tick  # sooner than the flood alone
    assert alone.tick - off.tick < 2 * 3600  # but not much: a kedge holds little


def test_soft_ground_on_the_ebb_holds_her_till_the_flood_floats_her():
    """A bank taken slowly on the ebb: no leak to speak of, held fast through low water,
    and off on the flood, the log saying so; the master's word by his epitome first."""
    # Falmouth bank off Pendennis, two fathoms and a half, on the ebb of the forenoon
    sc = Scenario(
        start_time=datetime(1805, 6, 12, 7, 0),
        wind_from_deg=90.0,
        wind_speed_kn=8.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=270.0,
        ship_speed_kn=2.0,
        position={"lat_deg": 50.152, "lon_deg": -5.030},
        region=REGION,
    )
    w = make_world(7, FRIGATE, sc)
    w.submit("set the fore topsail")
    assert run_until_aground(w, 1.0)
    strike = [e for e in w.log if e.kind == "ship.aground"][0]
    assert not strike.data["rock"] and not strike.data["rising"]
    assert w.ship.extra.get("leak_m_per_h", 0.0) < 0.05
    master = [e for e in w.log if e.kind == "ground.master"][0]
    assert "will not float before the flood" in master.text
    afloat_tick = None
    for _ in range(12 * 60):
        w.run(60)
        if not w.ship.extra.get("aground"):
            afloat_tick = w.clock.tick
            break
    assert afloat_tick is not None
    off = [e for e in w.log if e.kind == "ship.afloat"]
    assert off and off[0].text.startswith("She is off, and afloat again")
    assert w.tide_state.rising
    assert (afloat_tick - strike.tick) > 2 * 3600  # through the low water


def test_the_dangers_cover_and_uncover_with_the_tide():
    """A drying rock with a head above the datum is seen at low water and not at high;
    the grounding reads the tide over it (spec M5 §18); a rock with a height is seen at
    any tide."""
    chart = make_world(
        7, FRIGATE, Scenario(position={"lat_deg": 50.15, "lon_deg": -5.03}, region=REGION)
    ).chart
    features = chart.features.values()
    black_rock = next(f for f in features if f.id == "black-rock-falmouth")
    manacles = next(f for f in features if f.id == "the-manacles")
    rose = next(f for f in features if f.id == "rose-rock")
    assert black_rock.dries_m == 3.0 and black_rock.covered(4.0) and not black_rock.covered(2.0)
    assert manacles.head_above_datum_m() == 2.0 and not manacles.covered(5.0)  # a head always up
    assert rose.head_above_datum_m() == -4.0 and rose.covered(0.0)
    # fifteen feet of draught over the Rose: aground at the datum, afloat with a metre of tide
    length, draught = 40.0, units.feet_to_m(15.0)
    assert chart.danger_under(rose.position, 0.0, length, draught, 0.0) is not None
    assert chart.danger_under(rose.position, 0.0, length, draught, 1.0) is None


def test_the_kedge_let_go_lies_slack_and_comes_home_only_under_a_heave():
    """Package 68 (the cold review's CR2-01): the kedge was let go with the boat's
    horizontal run for its scope and the depth under the ship, the first depth refresh
    over-stretched the hawser, and "The kedge comes home" was said a minute after the
    let-go, before anyone hove. Now it is let go with the hawser's run to the depth where
    it lies, and lies there until it is hove; the line is said only under a heave."""
    from freesail.ship.parts import ground_tackle

    w = on_the_falmouth_bank()
    w.submit("take in the fore topsail")
    assert w.submit("lay out a kedge to the E").kind == "order.accepted"
    for _ in range(90):
        w.run(60)
        if [x for x in w.log if x.kind == "ship.kedged"]:
            break
    kedge = next(a for a in ground_tackle(w.ship).down() if a.kind != "bower")
    assert kedge.scope_m >= kedge.depth_m and not kedge.heaving
    where = (kedge.ground_x, kedge.ground_y)
    w.run(600)  # let go and lying: no heave, no line, not moved
    assert not [x for x in w.log if x.kind == "ground.kedge_home"]
    assert (kedge.ground_x, kedge.ground_y) == where
    assert w.submit("heave in the kedge to 20 fathoms").kind == "order.accepted"
    w.run(1200)
    home = [x for x in w.log if x.kind == "ground.kedge_home"]
    assert len(home) == 1 and "too hard on" in home[0].text


def test_a_ground_restored_from_before_the_kedging_ticks_aground_with_a_taut_cable():
    """The checkpoint crash of 2026-10-22 (the cold review's CR2-05 and D7-01): a `Ground`
    restored from a checkpoint written before the kedging's memory has neither of its
    attributes, and the live game's clock thread died at the first tick aground with a
    taut cable. Built here by `__new__` with only the attributes of the earlier build, it
    ticks aground with the kedge hove taut, as every attribute of a checkpointed class has
    a class default (the rule in the tuning notes, package 68)."""
    w = on_the_falmouth_bank()
    w.submit("take in the fore topsail")
    assert w.submit("lay out a kedge to the E").kind == "order.accepted"
    for _ in range(90):
        w.run(60)
        if [x for x in w.log if x.kind == "ship.kedged"]:
            break
    assert w.submit("heave in the kedge to 20 fathoms").kind == "order.accepted"
    w.run(300)
    old = G.Ground.__new__(G.Ground)
    for name in ("world", "grounded", "_dangers", "_dangers_tick"):
        setattr(old, name, getattr(w.ground, name))
    assert "_anchor_dist" not in vars(old) and "_came_home_said" not in vars(old)
    w.ground = old
    w.run(600)  # aground, the cable taut: no AttributeError, and the memory written
    assert w.ship.extra.get("aground") and isinstance(old._anchor_dist, dict)


# -- towed off by her boat (the owner's wish; carried fault 630) --------------------------


def on_the_bank_as_the_flood_makes(wind_kn: float, hour: int = 14):
    """The frigate lying on Falmouth bank, some seven inches short of her water at two o'clock,
    the flood making a foot and a half in the half hour; the wind on to the bank."""
    w = make_world(
        7,
        FRIGATE,
        Scenario(
            start_time=datetime(1805, 6, 12, hour, 0),
            wind_from_deg=90.0,
            wind_speed_kn=wind_kn,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=270.0,
            ship_speed_kn=0.0,
            position={"lat_deg": 50.152, "lon_deg": -5.045},
            region=REGION,
        ),
    )
    w.run(5)
    assert w.ground.aground
    return w


def _off_after(w, minutes: int = 40):
    """The line that says she is off, and the seconds from now to it."""
    began = w.clock.tick
    for _ in range(minutes):
        w.run(60)
        off = [e for e in w.log if e.kind == "ship.afloat"]
        if off:
            return off[0], off[0].tick - began
    return None, None


def test_in_an_air_her_boat_has_hold_of_her_as_she_lifts_and_takes_her_clear():
    """A launch pulls half a kilonewton, and sand holds the frigate by fifteen for a centimetre of
    water she lacks: no boat drags her off. But the ground bears nothing of her a foot of tide
    before she is afloat where she lies, and there the boat draws her into her water."""
    alone, without = _off_after(on_the_bank_as_the_flood_makes(1.5))
    assert alone.text == "She is off, and afloat again on the flood."
    w = on_the_bank_as_the_flood_makes(1.5)
    told = w.submit("tow her with the boat")
    assert "the best water about her" in told.text
    assert "to give way as she lifts: the tide is making." in told.text
    w.run(120)  # hard on: her people rest on their oars, fresh for when she lifts
    oars = next(h for h in w.hulls.values() if h.__dict__.get("boat_of")).ship.extra["oars"]
    assert w.ground.aground and oars.stroke == 0.0 and w.ship.extra["tow"]["force_n"] < 10.0
    off, with_her = _off_after(w)
    assert off.text == "She is towed off by her boat, and afloat again on the flood."
    assert with_her + 120 < without - 600
    assert [e for e in w.log if e.kind == "boat.gives_way"]
    w.run(900)  # and she is towed on, clear of it, where alone she would lie to the wind
    assert not w.ground.aground and w.ship.extra.get("tow")
    assert len([e for e in w.log if e.kind == "ship.aground"]) == 1


def test_against_a_wind_no_boat_stirs_her_and_the_order_says_so():
    """Eight knots on her bare masts is five times what her launch can pull."""
    _alone, without = _off_after(on_the_bank_as_the_flood_makes(8.0))
    w = on_the_bank_as_the_flood_makes(8.0)
    told = w.submit("tow her with the boat to the NE")
    assert "with this wind on her no boat can stir her" in told.text, told.text
    assert "'lay out the kedge' has more force" in told.text
    off, with_her = _off_after(w)
    assert off.text == "She is off, and afloat again on the flood."
    assert abs(with_her - without) <= 60


def test_on_the_ebb_she_is_not_towed_off_nor_towards_the_shoal():
    w = on_the_falmouth_bank()  # taken on the ebb of the forenoon
    w.submit("take in the fore topsail")
    harder = w.submit("tow her with the boat to the W")
    assert harder.kind == "order.rejected" and "pull her harder on" in harder.text
    told = w.submit("tow her with the boat")
    assert told.kind != "order.rejected", told.text
    assert "'lay out the kedge' has more force" in told.text
    w.run(3600)
    assert w.ground.aground and not [e for e in w.log if e.kind == "ship.afloat"]


def _lying_on(lat, lon_w, hour, wind_from=0.0, knots=0.0, ship=FRIGATE, heading=270.0):
    """The play reader's banks off Falmouth on 12 June 1805 (its must on a51a9d7ca)."""
    w = make_world(
        7,
        ship,
        Scenario(
            start_time=datetime(1805, 6, 12, hour, 0),
            wind_from_deg=wind_from,
            wind_speed_kn=knots,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=heading,
            ship_speed_kn=0.0,
            position={"lat_deg": lat, "lon_deg": -lon_w},
            region=REGION,
        ),
    )
    w.run(3)
    assert w.ground.aground
    return w


NO_BETTER = "her people find no better water that the boat can draw her into"


@pytest.mark.parametrize(
    "where, how",
    [
        ((50.15084, 5.01516, 14, 90.0, 3.0), "sooner"),
        ((50.15241, 5.01489, 11, 270.0, 3.0, BRIG), "sooner"),
        ((50.15637, 5.05827, 11, 90.0, 3.0), "as soon"),
        ((50.15217, 5.05272, 14, 0.0, 0.0, CUTTER), "refused"),
    ],
)
def test_she_is_never_the_later_off_for_her_boat(where, how):
    """Her people looked ten metres off and no farther, and the boat drew her up a bank as fast as
    the tide made on it: a cutter that floated by herself in 84 minutes lay there five hours and was
    left by the ebb. She is drawn to no less water than where she lay, by the datum and but for two
    inches, and where there is no better about her the order is refused."""
    _off, alone = _off_after(_lying_on(*where), minutes=150)
    w = _lying_on(*where)
    began = w.clock.tick
    told = w.submit("tow her with the boat")
    assert (told.kind == "order.rejected" and NO_BETTER in told.text) == (how == "refused")
    lay, least = w.ground._by_the_chart(w.position), []
    for _ in range(alone // 15 + 5):
        w.run(15)
        if not w.ground.aground:
            break
        least.append(w.ground._by_the_chart(w.position))
    assert min(least) >= lay - G.LIP_M - 1e-9
    assert not w.ground.aground and w.clock.tick - began <= alone + 60
    assert (w.clock.tick - began < alone - 600) == (how == "sooner"), (w.clock.tick - began, alone)


def test_on_a_level_bank_she_is_not_refused_for_the_last_figure_of_a_sum():
    """The play reader's second must: at 46 of 50 places where a cutter was refused there was better
    water within a cable, and the sum of the tide she wanted fell short by less than a hair. On the
    ebb the refusal says that the tide is not making, and not that there is no better water."""
    w = _lying_on(50.361413, 4.167123, 3, 90.0, 0.0, CUTTER)
    told = w.submit("tow her with the boat")
    assert told.kind == "boat.towing" and "the best water about her" in told.text, told.text
    w = _lying_on(50.361413, 4.167123, 9, 90.0, 0.0, CUTTER)
    assert not w.tide_state.rising
    told = w.submit("tow her with the boat")
    assert told.kind == "order.rejected" and "the tide is not making" in told.text, told.text
    assert NO_BETTER not in told.text


def test_on_the_ebb_the_refusal_says_what_was_found_and_not_that_there_is_no_water():
    """The play reader on 0e22967ce: twenty metres from a cutter aground on the ebb there were four
    metres more than she draws, and she was told that no water about her would float her. Nor is
    the boat said to have nothing to draw her into by a bearing named."""
    w = _lying_on(50.15409, 5.04701, 20, ship=CUTTER)
    assert not w.tide_state.rising
    ground, draught = w.ground, float(w.ship.hull.spec.draught_m)
    a = math.radians(67.5)
    off = w.position.advanced(20.0 * math.sin(a), 20.0 * math.cos(a))
    assert ground._by_the_chart(off) + w.tide_height_m > draught + 3.0
    for order in ("tow her with the boat", "tow her with the boat to the ENE"):
        told = w.submit(order)
        assert told.kind == "order.rejected", told.text
        assert "the boat cannot draw her over the ground she lies on" in told.text
        assert "no water" not in told.text and "no better water" not in told.text


def test_she_is_not_drawn_off_to_be_set_on_again_and_it_is_said_once():
    """On the flood that sets on the bank she took the ground nineteen times for the four she would
    have taken it alone, her boat holding her by it."""
    where = (50.14697, 5.04306, 13, 180.0, 3.0)
    strikes = []
    for order in ("", "tow her with the boat"):
        w = _lying_on(*where)
        if order:
            assert "the stream sets on her the other way" in w.submit(order).text
        w.run(135 * 60)
        strikes.append(len([e for e in w.log if e.kind == "ship.aground"]))
        assert not w.ground.aground
    assert strikes[1] <= strikes[0], strikes
    (said,) = [e.text for e in w.log if e.kind == "boat.no_farther"]
    assert said == (
        "The boat lies on her oars and does not draw her: the stream sets against her. She is to "
        "float by herself as the tide makes, if no better shows."
    )


def test_the_stream_is_taken_off_the_boats_pull_and_a_jolly_boat_draws_her_the_slower():
    """The chart's reader's shoulds: a knot on her side is fifty launches' pull; and a boat's way
    with her is as the square root of her pull."""
    w = _lying_on(50.15084, 5.01516, 14)
    ground, ship = w.ground, w.ship
    ship.extra["water"], ship.dyn.u, ship.dyn.v = (0.0, 0.0), 0.0, 0.0
    still = ground._less_what_sets(0.5, 0.0), ground._less_what_sets(0.5, math.pi)
    assert min(still) > 0.4  # but for what air there is
    # she heads west, and a stream to the south is on her side, past her as the ground holds her
    ship.extra["water"], ship.dyn.v = (0.0, -0.5), 0.5
    assert ground._less_what_sets(0.5, 0.0) == 0.0 and ground.sets_against(0.5, 0.0) == "the stream"
    assert ground._less_what_sets(0.5, math.pi) == pytest.approx(
        still[1], abs=0.01
    )  # none that helps
    ship.extra["water"], ship.dyn.v = (0.0, 0.0), 0.0
    way, _clear = ground.to_deep_water(0.5)
    w.tide_state = replace(w.tide_state, height_m=w.tide_state.height_m + 2.0)  # and she lifts
    went = []
    for pull in (0.5, 0.125):
        x, y = float(ship.dyn.x), float(ship.dyn.y)
        ground._drawn_along(pull, way)
        went.append(math.hypot(ship.dyn.x - x, ship.dyn.y - y))
    assert went == [pytest.approx(0.25), pytest.approx(0.125)]


def test_the_line_is_led_from_her_stern_who_ran_on_going_ahead():
    """From the stem her head was swung round to a way abaft her beam as she floated, and her stern
    went on the bank again within the minute, three times."""
    w = _lying_on(50.14679, 5.04261, 12, 270.0, 3.0, BRIG, heading=0.0)
    told = w.submit("tow her with the boat to the SSW")
    assert "she points to the SSW" in told.text and "the line from the stern" in told.text, (
        told.text
    )
    w.run(85 * 60)
    (off,) = [e for e in w.log if e.kind == "ship.afloat"]
    assert off.data.get("towed") and not w.ground.aground
    assert not [e for e in w.log if e.kind == "ship.aground" and e.tick > off.tick]


def test_with_her_kedge_laid_out_aground_she_is_not_at_anchor_and_the_boat_takes_the_line():
    w = on_the_falmouth_bank()
    w.submit("lay out a kedge to the E")
    for _ in range(90):
        w.run(60)
        if getattr(w, "at_anchor", False) and not w.dealings.boat.away:
            break
    assert w.at_anchor and w.ground.aground and not w.dealings.boat.away
    told = w.submit("tow her with the boat")
    assert told.kind == "boat.towing", told.text
    w.run(300)
    assert w.ground.aground and w.ship.extra.get("tow")
