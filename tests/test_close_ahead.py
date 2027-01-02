"""Carried fault 567: the land or a danger cried close ahead, a rules captain on passage acts for
the ship before his track.

OLD: on the lookout's "Land close ahead! She will be on it in three minutes" he shaped the same
course again for the same mark, by the same account that had brought her there, and stood on;
and an order to go about was refused her when she was not close-hauled, and nothing given in its
place. Twelve frigates of thirty-two bound in to Brest struck within five minutes of the cry. NEW:
where his course for the mark goes clear of what the lookout sees, it is what his track is laid
past, and he stands on; else he takes a bearing and a fix, shapes for the mark again if the line
to it is clear from where he finds her, and if it is not, stands her off till it is.
"""

from __future__ import annotations

import math
from dataclasses import replace
from datetime import datetime
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import captains as C
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.lookout import LAND_AHEAD_URGENT_MIN, SHORE_ID

CABLE = units.CABLE
FRIGATE = "data/ships/frigate-36.yaml"
# Brest's track in by the Goulet: the mark south of the Mingan, and the one before it
OFF_THE_MINGAN, BEFORE_IT = "48 20.27 N 4 35.76 W", "48 19.92 N 4 36.36 W"
# a mile short of the Mingan, the shore under Petit Minou two cables on her larboard hand
IN_THE_GOULET = Position(48.3332, -4.6175)


def _in_the_goulet(at: Position, head: float, out_nm: float, mark: str, hour: int = 10):
    """A frigate running in by her own captain, five knots, the wind west-south-west, at `at` at
    five minutes, bound for `mark` of the track, her account put `out_nm` miles to the
    south-south-west of her (or right). Returns her world at five minutes."""
    back = destination(at, head + 180.0, 0.4 * units.NAUTICAL_MILE)
    w = make_world(
        7,
        FRIGATE,
        Scenario(
            start_time=datetime(1805, 6, 14, hour, 0),
            wind_from_deg=250.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": back.lat_deg, "lon_deg": back.lon_deg},
            region="channel-west",
            ports=["brest"],
            ship_heading_deg=head,
            ship_speed_kn=5.0,
        ),
    )
    w.submit("set plain sail")
    w.submit(f"steer {head:.0f}")
    w.run(240)
    cap, port = w.captain, w.dealings.ports["brest"]
    cap.set_intent(f"bound for {port.name}")
    cap._enter("on passage")
    planner = C.Planner(w)
    cap.legs = [*planner._port_track(port, "from_sea"), *planner._port_track(port, "in")]
    cap.leg_i = next(i for i, leg in enumerate(cap.legs) if leg.words == mark)
    w.navigation.bring_up()
    account = destination(w.position, 200.0, out_nm * units.NAUTICAL_MILE)
    w.navigation.reckoning.set_position(account, w.clock.tick, sigma_nm=0.1)
    cap._shape_leg()
    return w, w.clock.tick


def _said(w, since: int, *kinds: str) -> list[tuple[int, str, str]]:
    return [(e.tick, e.kind, e.text) for e in w.log if e.tick >= since and e.kind in kinds]


def test_his_account_out_he_finds_where_she_is_and_does_not_strike():
    """Her account half a mile to the south-south-west of her, the course for the mark is a course
    for the shore. OLD: cried close ahead, she was given it again, and struck two minutes after."""
    w, since = _in_the_goulet(IN_THE_GOULET, 40.0, 0.5, OFF_THE_MINGAN)
    cap, struck_off = w.captain, []
    for _ in range(25):
        was, standing_off = cap.leg_i, "standing_off" in cap._business
        w.run(60)
        if standing_off and "standing_off" in cap._business and cap.leg_i != was:
            struck_off.append(w.clock.tick)
    cried = next(t for t, _, text in _said(w, since, "lookout.land_ahead") if "close" in text)
    orders = [(t, x) for t, _, x in _said(w, since, "order.accepted") if "By the captain" in x]
    at_the_cry = [text for t, text in orders if t == cried]
    assert "taking a bearing of the land (the land close ahead: to know where" in at_the_cry[0]
    assert "taking a fix" in at_the_cry[1]
    assert _said(w, since, "reckoning.fix")[0][0] == cried
    assert not _said(w, since, "ship.aground")
    # no mark struck off while she stood off the land, and her passage taken up after it
    assert not struck_off
    assert cap.leg_i > next(i for i, g in enumerate(cap.legs) if g.words == OFF_THE_MINGAN)
    assert "standing_off" not in cap._business


def _written_down(cap, *refused: str) -> list[str]:
    """The orders he gives from now, written down and not carried out, `refused` of them refused
    and a fix had when it is not among them."""
    given: list[str] = []

    def give(text: str, why: str = ""):
        given.append(text)
        kind = "reckoning.fix" if text == "take a fix" else "order.accepted"
        return SimpleNamespace(kind="order.rejected" if text in refused else kind, data={})

    cap.give = give
    return given


def _seen_ahead(w, name: str, bearing_deg: float, distance_m: float, minutes: float = 3.0) -> None:
    """What his lookout sees her standing into, and cries: a rock, or a straight shore across that
    bearing, and no other in sight but the land's marks."""
    f = next((f for f in w.chart.features.values() if f.name == name), None)

    def shore(pos, bearing, reach_m, tide_m):
        ahead = math.cos(units.wrap_pi(bearing - math.radians(bearing_deg)))
        off = distance_m / ahead if ahead > 0.0 else math.inf
        return off if off <= reach_m else None

    marks = [s for s in w.lookout.sightings if s.seen_as in ("land", "light", "mark")]
    w.lookout.sightings = marks + (
        [_rock_seen(f, bearing_deg, distance_m)] if f is not None else []
    )
    w.lookout._dry_ground_along = shore if f is None else (lambda *ray: None)
    w.lookout.ahead = {
        "id": f.id if f is not None else SHORE_ID,
        "name": name,
        "bearing_deg": bearing_deg % 360.0,
        "estimate_m": distance_m,
        "minutes": minutes,
    }
    w.lookout._ahead_notable = w.lookout._ahead_urgent = minutes < LAND_AHEAD_URGENT_MIN


def _rock_seen(rock, bearing_deg: float, distance_m: float):
    return SimpleNamespace(
        feature=rock, seen_as="danger", bearing_deg=bearing_deg, distance_m=distance_m
    )


def _a_minute(cap) -> bool:
    return cap._stands_off(C.Perception.read(cap.world), [])


@pytest.fixture(scope="module")
def running_in():
    return _in_the_goulet(IN_THE_GOULET, 40.0, 0.0, OFF_THE_MINGAN)[0]


@pytest.fixture
def scene(running_in):
    """Her captain as the scene left him, his business and the lookout's put back after."""
    cap, lookout = running_in.captain, running_in.lookout
    was = dict(cap._business), cap.leg_i, dict(vars(lookout)), list(cap.legs), cap.state
    yield cap
    cap._business, cap.leg_i = was[0], was[1]
    vars(lookout).clear()
    vars(lookout).update(was[2])
    cap.legs, cap.state = was[3], was[4]
    cap.__dict__.pop("give", None)
    running_in.navigation.__dict__.pop("account_now", None)
    running_in.readings._cache.clear()


def _course_to_the_mark(cap) -> float:
    here = cap.world.navigation.account_now()
    return bearing_and_distance(here, cap.legs[cap.leg_i].position)[0]


def test_he_stands_on_past_a_rock_that_his_course_goes_clear_of(scene):
    """The Mingan three cables off and two cables and a half to the right of his course."""
    given, course = _written_down(scene), _course_to_the_mark(scene)
    _seen_ahead(scene.world, "the Mingan", course + math.degrees(math.asin(2.5 / 4.0)), 3 * CABLE)
    assert not _a_minute(scene) and given == ["take a bearing of the land", "take a fix"]
    _seen_ahead(scene.world, "the Mingan", course + 5.0, 3 * CABLE)
    assert _a_minute(scene) and given[2].startswith("steer ")


def test_he_stands_on_to_a_mark_to_turn_at_before_the_land_when_he_knows_his_place(scene):
    """The land right ahead and the mark a cable and a half nearer: he is to turn there, and with
    a fix within five minutes he knows that he is. With no fix to be had he stands off."""
    course, mark = _course_to_the_mark(scene), scene.legs[scene.leg_i].position
    here = destination(mark, course + 180.0, 4 * CABLE)
    scene.world.navigation.account_now = lambda: here
    _seen_ahead(scene.world, "the land", course, 5.5 * CABLE)
    scene._business["fixed_tick"] = scene.world.clock.tick - C.FIXED_FOR_S
    given = _written_down(scene)
    assert not _a_minute(scene) and not given
    scene._business["fixed_tick"] -= 1
    assert not _a_minute(scene) and given == ["take a bearing of the land", "take a fix"]
    del scene._business["fixed_tick"]
    given = _written_down(scene, "take a fix")
    assert _a_minute(scene) and given[-1].startswith("steer ")


def test_with_no_fix_to_be_had_he_stands_off_till_the_lookout_has_nothing_ahead(scene):
    """He does not trust his account: the land is brought abaft her beam, and she is not given
    the course for her mark again until five looks together have shown nothing ahead of her."""
    given, course = _written_down(scene, "take a fix"), _course_to_the_mark(scene)
    scene._business.pop("fixed_tick", None)
    _seen_ahead(scene.world, "the land", course, 2 * CABLE)
    assert _a_minute(scene)
    steered = units.rad_to_deg(units.parse_course(given[-1].removeprefix("steer ")))
    assert abs(units.wrap_pi(math.radians(steered - course))) >= math.pi / 2.0 - 0.1
    # brought clear of it, the cry standing
    at, scene.world.lookout.ahead = scene.leg_i, None
    scene.world.lookout._dry_ground_along = lambda *ray: None
    assert _a_minute(scene) and not any("shape" in g for g in given)
    assert sum("steer" in g for g in given) == 1, "the one course is held, and not given again"
    scene.world.lookout._ahead_notable = False  # the fifth look
    assert _a_minute(scene) and given[-1] == f"shape a course for {OFF_THE_MINGAN}"
    assert scene.leg_i == at and not _a_minute(scene)


@pytest.mark.parametrize(
    "minutes, leads_off, by_the_helm", [(3.0, True, True), (3.0, False, False), (8.0, True, False)]
)
def test_with_the_land_close_ahead_she_is_stood_off_by_the_helm_alone_where_that_leads_her_off(
    scene, minutes, leads_off, by_the_helm, monkeypatch
):
    """Off the castle of Sao Juliao: the one clear course has the wind on her other side. OLD: he
    steered it, and the wear waited while the lead was hove; the land was three cables ahead, and
    she struck in half a minute. NEW: with the land so near he brings it abeam by the helm alone.
    He has her worn as before where that would lead her along the shore (two frigates of four were
    lost by it under Petit Minou), or with eight minutes in hand."""
    given, wind, head = _written_down(scene), 250.0, scene.world.heading_deg
    clear = 135.0

    def side(deg: float) -> bool:
        return units.wrap_pi(math.radians(wind - deg)) >= 0.0

    assert side(clear) is not side(head)
    monkeypatch.setattr(C.Captain, "_runs_clear", lambda self, p, deg: abs(deg - clear) < 1.0)
    monkeypatch.setattr(C.Captain, "_water_to", lambda self, to, here=None: leads_off)
    monkeypatch.setattr(C.Captain, "_serves", lambda self, p, leg: False)
    scene._business["fixed_tick"] = scene.world.clock.tick
    scene._business["standing_off"] = {"what": "the land ahead"}
    _seen_ahead(scene.world, "the land", head + 25.0, 3 * CABLE, minutes)
    assert _a_minute(scene)
    steered = units.rad_to_deg(units.parse_course(given[-1].removeprefix("steer ")))
    if by_the_helm:
        assert side(steered) is side(head)
        assert abs(units.wrap_pi(math.radians(steered - head - 25.0))) > math.radians(80.0)
    else:
        assert steered == pytest.approx(clear)


@pytest.mark.parametrize("clear", [True, False])
def test_refused_to_go_about_she_is_stood_off_by_the_helm(scene, clear, monkeypatch):
    """The land on her bow within a mile and a half and her mark at sea beyond it. OLD: `put her
    about` was refused to a ship running free, and she stood on, to be refused it again in ten
    minutes. NEW: he finds her place, and keeps the course for his mark where its line is clear
    by the chart; where it is not she is steered off, and held so till it is, or ten minutes."""
    words, at = "48 18 N 4 33.6 W", Position(48.30, -4.56)
    leg = scene.legs[scene.leg_i]
    scene.legs[scene.leg_i] = replace(leg, words=words, position=at, port="", reached_nm=2.0)
    monkeypatch.setattr(C.Captain, "_line_clear", lambda self, leg: clear)
    given = _written_down(scene, "put her about")
    scene._business.pop("fixed_tick", None)
    scene.world.lookout.ahead, scene.world.lookout._ahead_notable = None, False  # nothing cried
    p = C.Perception.read(scene.world)
    assert scene._danger_ahead_by_chart(p)
    assert given[:3] == ["put her about", "take a bearing of the land", "take a fix"]
    assert given[3].startswith("shape a course for" if clear else "steer ") and len(given) == 4
    assert ("standing_off" in scene._business) is not clear
    if not clear:
        assert _a_minute(scene) and len(given) == 4
        scene._business["standing_off"]["till"] = p.tick
        assert _a_minute(scene) and given[4].startswith("shape a course for")


@pytest.mark.parametrize(
    ("light_of_day", "asks"), [("night", True), ("twilight", True), ("day", False)]
)
def test_by_night_he_asks_his_chart_for_rocks_whatever_light_is_in_sight(scene, light_of_day, asks):
    """Carried fault 600. A rock eight cables right ahead of her by the chart at his account, and a
    lighthouse in sight, the shore not. By day the eye has the rocks; in the dark none is ever
    seen. OLD: a light in sight was land in sight, and his chart was asked for nothing ahead."""
    w, rock = scene.world, scene.world.chart.feature("la-parquette")
    head = C.Perception.read(w).heading_deg
    here = destination(rock.position, head + 180.0, 8 * CABLE)
    w.navigation.account_now = lambda: here
    light = next(f for f in w.chart.features.values() if f.kind == "light")
    seen = next(s for s in w.lookout.sightings if s.seen_as in ("land", "light", "mark"))
    w.lookout.sightings = [
        replace(seen, feature=light, seen_as="light", bearing_deg=(head + 90.0) % 360.0)
    ]
    leg = replace(scene.legs[scene.leg_i], words="48 10 N 4 30 W", position=Position(48.16, -4.5))
    scene.legs[scene.leg_i] = replace(leg, port="", reached_nm=2.0)
    w.readings._cache.clear()  # the look above is this tick's
    given = _written_down(scene)
    p = replace(C.Perception.read(w), daylight=light_of_day)
    assert p.land_in_sight and p.nearest_land_nm is None
    assert scene._danger_ahead_by_chart(p) is asks
    assert given == (["put her about"] if asks else [])


def test_beating_he_holds_his_board_till_the_land_is_close_and_then_goes_about(scene):
    """On a board his mark is not ahead of her, and the land that he stands in to is what he turns
    at. In the narrow water of a harbour's mouth, stood off it every minute from six minutes off,
    a coaster never made a board, and was ashore (known truth 7-621's Mr Bowen, out of Falmouth).
    Near enough, he goes about; and where that is refused her, she is steered off it."""
    scene.state, head = "beating", C.Perception.read(scene.world).heading_deg
    _seen_ahead(scene.world, "the land", head, 6 * CABLE, minutes=LAND_AHEAD_URGENT_MIN + 1.0)
    given = _written_down(scene)
    assert not _a_minute(scene) and not any("steer" in g or "about" in g for g in given)
    _seen_ahead(scene.world, "the land", head, 4 * CABLE)
    assert _a_minute(scene) and given[-1] == "put her about"
    assert "standing_off" not in scene._business
    given = _written_down(scene, "put her about")
    assert _a_minute(scene) and given[-2] == "put her about" and given[-1].startswith("steer ")


def test_the_lookouts_last_look_is_kept_whether_he_cries_it_or_not():
    """He cries an approach once; what lies ahead by his last look is there to be read after."""
    w, _ = _in_the_goulet(IN_THE_GOULET, 40.0, 0.5, OFF_THE_MINGAN)
    w.captain.aside = True
    seen = []
    for _ in range(3):
        w.run(60)
        seen.append(w.lookout.ahead)
    assert all(s is not None and s["id"] == SHORE_ID and s["minutes"] < 10 for s in seen)
    assert len(_said(w, 0, "lookout.land_ahead")) < 3 and w.lookout.land_ahead


def test_he_does_not_turn_back_across_a_rock_he_has_stood_off_from(scene):
    """Brought south of the Mingan, it is no longer ahead of her: and the line to the mark north
    of it lies across it still. He holds on till that line is clear of the rock by the eye; and
    then does not go back for the mark, which bears abaft the beam, but on to the next."""
    w, given = scene.world, _written_down(scene)
    rock = next(f for f in w.chart.features.values() if f.name == "the Mingan")
    scene.leg_i += 1  # the mark north-east of the Mingan
    mark, beyond = scene.legs[scene.leg_i], scene.legs[scene.leg_i + 1]
    scene._business["standing_off"] = {"what": "x", "id": rock.id, "course_deg": 112.0}
    scene._business["fixed_tick"] = w.clock.tick
    w.lookout.ahead, w.lookout._ahead_notable = None, False
    w.lookout._dry_ground_along = lambda *ray: None
    w.lookout.sightings = [_rock_seen(rock, 64.0, 2.2 * CABLE)]
    w.navigation.account_now = lambda: destination(rock.position, 244.0, 2.2 * CABLE)
    assert _a_minute(scene) and scene.legs[scene.leg_i] is mark
    assert all(g.startswith("steer ") for g in given)
    w.lookout.sightings = [_rock_seen(rock, 318.0, 3.6 * CABLE)]
    w.navigation.account_now = lambda: destination(rock.position, 138.0, 3.6 * CABLE)
    assert _a_minute(scene) and given[-1] == f"shape a course for {beyond.words}"
    assert scene.legs[scene.leg_i] is beyond and "standing_off" not in scene._business


@pytest.mark.parametrize(("turns_after", "minutes"), [(30, 60), (12, 48)])
def test_a_chase_is_left_for_the_danger_that_she_is_led_on_to(turns_after, minutes):
    """A frigate keeping her station off the Lizard has a French brig in chase, and the brig goes
    close round the Lizard, in by the Stags (the play reader's scene). OLD: the cry was answered
    on passage alone: she held on after the brig, by now within gunshot, was cried "close ahead",
    and struck on the Stags four minutes after. NEW: whatever he is about, he finds where she is
    and steers her clear; and then goes on with it. In the second case the brig turns in sooner,
    and the chase, not yet an action, is taken up again when the way to her is clear."""
    w = make_world(
        7,
        FRIGATE,
        Scenario(
            start_time=datetime(1805, 6, 12, 10, 0),
            wind_from_deg=270.0,
            wind_speed_kn=14.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": 49.93, "lon_deg": -5.25},
            region="channel-west",
            ports=["falmouth", "plymouth"],
            crewed={"cap": 1, "range_nm": 40.0},
        ),
    )
    w.submit("heave to")
    station = "the station off the Lizard within 10 miles"
    for order in (
        'ship: a frigate "Medusa" of Britain at 49 59.2 N 5 16.2 W, patrolling off '
        f"the Lizard within 10 miles, intent: keep {station}",
        'ship: a merchant brig "Renard" of France at 49 57.2 N 5 13.9 W, bound for '
        "49 56.8 N 5 11.0 W",
    ):
        assert w.world_order(order, "the test").data["result"] == "done"
    medusa, renard = w.vessels.find("Medusa"), w.vessels.find("Renard")
    for _ in range(turns_after):
        w.run(60)
        if renard.position.lon_deg > -5.195:
            break
    w.world_order('ship "Renard": bound for 50 02.5 N 5 03.5 W', "the test")
    w.run(minutes * 60 - w.clock.tick)
    log = list(medusa.crew.log)
    cried = [e.tick for e in log if e.kind == "lookout.land_ahead" and "Stags" in e.text]
    assert cried and not [e for e in log if e.kind == "ship.aground"]
    given = [(e.tick, e.text) for e in log if e.kind == "order.accepted"]
    off = [(t, text) for t, text in given if "to stand off" in text]
    assert cried[0] <= off[0][0] <= cried[0] + 60
    state, resumed = ("engaging", "") if turns_after == 30 else ("chasing", "the way to her clear")
    assert f"By the captain, {state}: steering" in off[0][1]
    assert ("the chase left the while" in off[0][1]) is (state == "chasing")
    assert any(t > off[0][0] and "giving chase" in text and resumed in text for t, text in given)


def test_a_line_serves_him_with_water_for_a_cable_to_either_hand_of_it(scene, monkeypatch):
    """A shoal a cable beside the line to his mark. OLD: the water was asked on the line and
    nowhere else; off the Faro point his line had thirteen fathoms by the chart, and the ship, a
    third of a cable beside it, one."""
    w, leg = scene.world, scene.legs[scene.leg_i]
    here = w.navigation.account_now()
    line, dist_m = bearing_and_distance(here, leg.position)

    def least(a, b):
        deg, far_m = bearing_and_distance(a, shoal)
        return (1.0 if abs(far_m * math.sin(math.radians(deg - line))) < 50.0 else 30.0, a)

    monkeypatch.setattr(w.chart, "least_depth_along", least)
    monkeypatch.setattr(w.chart, "line_passes", lambda *line: [])
    for off_m, serves in ((1.0 * CABLE, False), (2.0 * CABLE, True)):
        shoal = destination(destination(here, line, dist_m / 2.0), line + 90.0, off_m)
        assert scene._line_on_serves(None, leg), "the line itself has the water"
        assert scene._line_on_serves(None, leg, C.BERTH_FOR_HIS_ACCOUNT_M) is serves
        monkeypatch.setattr(C.Planner, "clear", lambda self, *line: True)
        scene.legs = [leg]
        scene.leg_i = 0
        assert scene._line_clear(leg) is serves


def test_at_the_cry_he_finds_where_she_is_though_he_had_a_fix_a_few_minutes_since(scene):
    """OLD: fixing every five minutes in pilot water he took none at the cry, and stood on by the
    account of four minutes before, when the land was not ahead of her."""
    w, given = scene.world, _written_down(scene)
    scene._business["fixed_tick"] = w.clock.tick - 240
    _seen_ahead(w, "the land", _course_to_the_mark(scene), 4 * CABLE)
    cry = SimpleNamespace(kind="lookout.land_ahead", tick=w.clock.tick, data={})
    p = C.Perception.read(w)
    scene._stands_off(p, [])
    assert "take a fix" not in given
    scene._business.pop("standing_off", None)
    scene._stands_off(p, [cry])
    assert given.count("take a fix") == 1
    scene._stands_off(p, [cry])
    assert given.count("take a fix") == 1, "and not twice in the one minute"


def test_he_goes_back_to_his_track_only_where_it_has_the_room_he_stands_off_with(scene):
    """Stood off, his place known, the way to the mark open to the eye and crossing nothing by the
    chart, but the shore under Petit Minou less than a quarter of a mile off it, and the cry of it
    standing.
    OLD: he shaped for the mark, was cried the land close ahead, and stood off again, by turns
    (off Dartmouth, off the Faro point and off Palermo till she struck)."""
    w, given = scene.world, _written_down(scene)
    scene._business["standing_off"] = {"what": "the land close ahead", "course_deg": 90.0}
    scene._business["fixed_tick"] = w.clock.tick
    w.lookout.ahead, w.lookout._ahead_notable = None, True
    w.lookout._dry_ground_along = lambda *ray: None
    p, leg = C.Perception.read(w), scene.legs[scene.leg_i]
    w.navigation.account_now = lambda: destination(IN_THE_GOULET, 160.0, 1.0 * CABLE)
    assert scene._serves(p, leg)
    assert _a_minute(scene) and not any("shape" in g for g in given)
    w.navigation.account_now = lambda: destination(IN_THE_GOULET, 160.0, 3.0 * CABLE)
    assert _a_minute(scene) and given[-1].startswith("shape a course for")


def test_stood_off_a_mark_that_she_is_come_up_with_he_goes_on_to_the_next(scene):
    """OLD: in under Messina she was put about for a mark "no distance" off her, and the shore a
    cable beyond it, for the mark was not yet abeam."""
    w, given = scene.world, _written_down(scene)
    mark, beyond = scene.legs[scene.leg_i], scene.legs[scene.leg_i + 1]
    on = bearing_and_distance(mark.position, beyond.position)[0]
    w.navigation.account_now = lambda: destination(mark.position, on + 180.0, 3.0 * CABLE)
    scene._business["standing_off"] = {"what": "x", "course_deg": 90.0, "till": 0}
    scene._business["fixed_tick"] = w.clock.tick
    w.lookout.ahead, w.lookout._ahead_notable = None, False
    w.lookout._dry_ground_along = lambda *ray: None
    assert _a_minute(scene) and given[-1] == f"shape a course for {beyond.words}"
    assert scene.legs[scene.leg_i] is beyond


@pytest.mark.parametrize("told", [True, False])
def test_told_how_she_is_to_be_filled_he_does_it_though_a_sail_draws_by_turns(scene, told):
    """She lies aback with no way, a square sail drawing by a breath now and then, and the helm
    says that to box her off would fill her. OLD: he counted his three minutes only from a minute
    when none drew at all, and a frigate off Dartmouth went astern for forty minutes, on to the
    Blackstone."""
    given, b = _written_down(scene), scene._business
    b["had_way"] = True
    p = replace(C.Perception.read(scene.world), headway=False, square_none_drawing=False)
    assert p.manoeuvre == "none" and not p.anchor_down
    scene._aback_with_no_way(p, {"helm.box_off"} if told else set())
    assert not given
    for k in (3, 6):
        scene._aback_with_no_way(replace(p, tick=p.tick + k * 60), set())
    assert given[-1:] == (["box her off"] if told else [])


def _under_her_own_captain(
    port: str, hour: int, at: str, player, seconds: int, wind_from: float = 45.0, **charts
):
    """A frigate bound for `port` from `at` under her own captain, the wind north-east or as
    given, fifteen knots, the player's ship lying to beside her (the play reader's setting),
    sailed so long. Returns her and her log."""
    w = make_world(
        7,
        FRIGATE,
        Scenario(
            start_time=datetime(1805, 6, 14, hour, 0),
            wind_from_deg=wind_from,
            wind_speed_kn=15.0,
            gustiness=0.0,
            variability=0.0,
            position={"lat_deg": player[0], "lon_deg": player[1]},
            crewed={"cap": 4, "range_nm": 40.0},
            **charts,
        ),
    )
    w.submit("set plain sail")
    w.submit("heave to")
    w.world_order(
        f'ship: a frigate "Sirene" of Britain at {at}, bound for {port}, intent: bound for {port}',
        "the test",
    )
    w.run(seconds)
    sirene = w.vessels.find("Sirene")
    return sirene, list(sirene.crew.log)


def test_at_dartmouth_he_finds_where_she_is_on_the_first_cry_and_comes_to_her_anchor():
    """At five in the morning she runs in for Dartmouth with her account seven cables out. The
    trunk anchored her; with carried faults 569 and 500 she took no bearing on the cry of land
    ahead, and struck ten minutes after, the Blackstone cried close ahead in between. NEW: on the
    first cry he takes a bearing and a fix, and shapes his course from where she is."""
    sirene, log = _under_her_own_captain(
        "Dartmouth",
        5,
        "50 14.4 N 3 25.2 W",
        (50.18, -3.36),
        4800,
        region="channel-west",
        ports=["dartmouth", "plymouth"],
    )
    assert not [e for e in log if e.kind == "ship.aground"]
    cried = next(e for e in log if e.kind == "lookout.land_ahead")
    assert "close" not in cried.text
    then = [e.kind for e in log if e.tick == cried.tick and e.kind in ("reckoning.fix", "helm.set")]
    assert then == ["reckoning.fix", "helm.set"]
    assert sirene.crew.at_anchor


def test_at_messinas_road_she_is_let_go_before_the_land_beyond_it():
    """Messina's last mark and the road where he waits for the tide lie a cable apart, in water
    too deep for her cable till the land is five cables off, and the stream sets three knots and a
    half upon it. OLD: at the road he was ordered to an anchor and refused it for the depth, every
    minute, and was 'at anchor' and 'on passage' by turns; with carried fault 500 she made for the
    mark, past the road, and struck. NEW: come within a mile of the road and into water that her
    cable will reach, the land cried close ahead, her head is brought off it by the helm alone
    (a wear would have to be done with first) and she is let go.

    Her start and the wind were moved with carried fault 570. From the first, a third of a mile to
    the south-west with the wind north-east, he now lets go in thirty-two fathoms and a half a
    third of a cable off the beach, and her own cable lays her on it: carried fault 374. From this
    one the code before 570 put her ashore."""
    sirene, log = _under_her_own_captain(
        "Messina",
        13,
        "38 20.10 N 15 43.44 E",
        (38.38, 15.70),
        7500,
        wind_from=0.0,
        chart="atlantic-east",
        ports=["messina", "naples"],
    )
    assert not [e for e in log if e.kind == "ship.aground"]
    refused = [e.data.get("order") for e in log if e.kind == "order.rejected"]
    assert "come to an anchor" not in refused
    assert sirene.crew.at_anchor
    (ordered,) = [e for e in log if "coming to an anchor" in e.text and "captain" in e.text]
    at_once = [e.text for e in log if e.tick == ordered.tick and e.kind == "order.accepted"]
    assert any("the land close ahead: her head off it" in text for text in at_once)
    assert len([e for e in log if e.kind == "captain.state"]) == 3  # on passage, at anchor, in port
    let_go = next(e.tick for e in log if e.kind == "ship.anchored")
    assert let_go - ordered.tick < 300
