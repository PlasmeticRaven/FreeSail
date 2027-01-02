"""Each ship looks by the weather and the daylight of her own place, and is seen through the worse
of the two; the guns, the witnesses and the boats go by the one rule of sight (package 154: carried
faults 575, 554 and 619, and step 2b)."""

from __future__ import annotations

from dataclasses import replace

import pytest

from freesail import units
from freesail.combat import action, far_action
from freesail.world.brains import perceive_vessel
from freesail.world.geo import Position, bearing_and_distance, destination
from freesail.world.ships import vessel_from_spec
from freesail.world.sight import SHUT_IN, WHOLE
from tests.test_crews import world_at

NM = units.NAUTICAL_MILE
WEST, EAST = (49.97, -5.24), (49.97, -5.17)  # the Lizard between
OPEN = (49.955, -5.22)


def _put(w, name, pos, **more):
    w.vessels.serial += 1
    spec = {
        "description": "merchant brig",
        "name": name,
        "nation": "britain",
        "position": pos if isinstance(pos, Position) else Position(*pos),
        "goal": "bound for Falmouth",
        "intent": "bound for Falmouth",
    } | more
    return w.vessels.add(vessel_from_spec(w, spec, w.vessels.serial))


def _rain_east_of(w, km, rain="a mile"):
    """Rain and `rain`'s sight past so many km east of the start; clear short of it."""
    field = w.systems
    clear = replace(field.conditions_at(0.0, 0.0), weather="fine", visibility="the horizon")
    wet = replace(clear, weather="rain", visibility=rain)
    field.conditions_at = lambda x, y, when=None: wet if x > km else clear


def _ids(items):
    return {str(s["id"]) for s in items}


def test_a_far_captain_looks_by_the_sky_of_his_own_place_and_is_seen_through_it():
    """Five miles to the eastward a brig in rain and a mile's sight; we and a third ship in clear
    weather. He had us in sight through his rain, and we him."""
    w = world_at(49.5, -5.5, climatology=True)
    _rain_east_of(w, 6.0)
    wet = _put(w, "Wet", destination(w.position, 90.0, 5.0 * NM))
    near = _put(w, "Near", destination(wet.position, 90.0, 0.7 * NM))
    dry = _put(w, "Dry", destination(w.position, 270.0, 3.0 * NM))
    w.vessels.player_shadow(w)
    ours = str(w.own.id)
    assert w.air_of(wet)[0].weather == "rain" and w.air_of(dry)[0].weather == "fine"
    assert _ids(w.vessels.strangers_of(w, wet, set())) == {str(near.id)}
    assert _ids(w.vessels.strangers_of(w, dry, set())) == {ours}
    p = perceive_vessel(w, wet)
    assert (p.visibility, p.visibility_nm) == ("a mile", 1.0)
    # and our own lookout: the worse weather of the two places
    w.conditions = w.weather_of(w.own)
    sees = w.vessels.in_sight(w.position, 36.0, w.conditions.visibility_nm, "day", None)
    seen = {s.feature.modern for s in sees if s.seen_as == "sail"}
    assert dry.id in seen and not seen & {wet.id, near.id}


def test_it_is_day_or_night_where_she_is():
    """Nine hundred miles to the westward it is night an hour and a half after it is day here."""
    w = world_at(49.5, -5.5)
    far = _put(w, "Far", destination(w.position, 270.0, 900.0 * NM))
    here = _put(w, "Here", destination(w.position, 270.0, 2.0 * NM))
    at_day = []
    for _ in range(24 * 6):
        w.clock.tick += 600
        here_now, far_now = w.air_of(here)[1], w.air_of(far)[1]
        assert here_now == w.daylight
        at_day.append((here_now, far_now))
    parted = sum(a != b for a, b in at_day)
    assert 12 <= parted <= 30
    assert perceive_vessel(w, far).daylight == at_day[-1][1]


def test_what_is_asked_from_outside_the_games_second_is_not_kept():
    w = world_at(49.5, -5.5, climatology=True)
    far = _put(w, "Far", destination(w.position, 90.0, 5.0 * NM))
    assert w.air_of(far)[0].weather != "fog"
    w.game_scenario.sky = {"weather": "fog", "visibility": "a cable"}
    assert w.air_of(far)[0].weather == "fog"


def test_no_shot_crosses_a_head(monkeypatch):
    """Carried fault 554: two far ships in action fired on each other by range alone."""
    w = world_at(49.5, -5.5)
    a = _put(w, "Ours", WEST, description="brig-sloop")
    b = _put(w, "Theirs", OPEN, description="brig-sloop", nation="france")
    fired = []
    monkeypatch.setattr(far_action, "_pairs", lambda root: [(a, b)])
    monkeypatch.setattr(far_action, "reach_m", lambda v: 1e9)
    monkeypatch.setattr(
        far_action.F, "round_once", lambda *args: fired.append(1) or (_ for _ in ()).throw(Done())
    )

    class Done(Exception):
        pass

    for at, shots in (((49.97, -5.17), 0), (OPEN, 1)):
        b.position = Position(*at)
        land = w.vessels.land_between(w, a.position, a.eye_m, b)
        assert land is (shots == 0)
        if shots:
            with pytest.raises(Done):
                far_action.minute(w)
        else:
            far_action.minute(w)
        assert len(fired) == shots


@pytest.fixture
def west_of_the_lizard():
    w = world_at(49.5, -5.5)
    w._position = Position(*WEST)
    w._geo_last = (w.ship_x, w.ship_y)
    return w


def test_the_guns_have_no_mark_behind_the_land_and_have_her_again(west_of_the_lizard):
    w = west_of_the_lizard
    brig = _put(w, "Nancy", OPEN)
    assert action.target_of(w, brig.id) is not None
    brig.position = Position(*EAST)
    assert action.target_of(w, brig.id) is None
    brig.position = Position(*OPEN)
    assert action.target_of(w, brig.id) is not None
    # and so asked from a hull that is not the first
    w.follow("Nancy")
    w.follow("the ship")
    ours = str(w.own.id)
    w.vessels.player_shadow(w)
    assert action.target_of(brig.crew, ours) is not None
    brig.position = brig.crew._position = Position(*EAST)
    assert action.target_of(brig.crew, ours) is None
    action._witnessed(brig.crew, 0)


def test_a_false_flag_is_witnessed_by_who_had_her_in_sight(west_of_the_lizard):
    w = west_of_the_lizard
    w.vessels.player_shadow(w)
    saw, behind = _put(w, "Saw", OPEN), _put(w, "Behind", EAST)
    action._witnessed(w, 0)
    firer = str(w.own.id)
    assert firer in saw.brain.pirates and firer not in behind.brain.pirates


def test_a_ship_that_strikes_behind_the_land_is_seen_to_have_when_she_opens(west_of_the_lizard):
    w = west_of_the_lizard
    brig = _put(w, "Nancy", EAST, nation="france")
    brig.struck = True
    battery = action.battery_of(w.ship)

    def said():
        return [e.text for e in w.log if e.kind == "action.enemy_struck"]

    action._watch_struck(w, battery, 0)
    assert not said()
    brig.position = Position(*OPEN)
    action._watch_struck(w, battery, 60)
    assert len(said()) == 1


def test_a_hidden_ship_is_not_found_by_her_name(west_of_the_lizard):
    """Carried fault 619: the hail and the boat gave the distance of a ship never seen, and the boat
    was pulled for her."""
    w = west_of_the_lizard
    brig = _put(w, "Nancy", EAST)
    for order in ("hail the Nancy", "send the boat to the Nancy"):
        said = w.submit(order).text
        assert "answers to" in said, said
        assert "cable" not in said and "mile" not in said
    # seen, and gone behind: as she was last had
    for at in (OPEN, EAST):
        brig.position = Position(*at)
        w.clock.tick += 60
        w.lookout.look(w)
    assert w.lookout.has_of(w, brig) == SHUT_IN
    for order in ("hail the Nancy", "where is the Nancy", "the bearing of the Nancy"):
        said = w.submit(order).text  # never of whom the name is: that would tell it
        assert "not in sight" in said or "answers to" in said, said
    w.lookout._sail_ident = {f"sail:{brig.id}": {"name": "Nancy", "how": "by hail", "tick": 0}}
    for order in ("hail the Nancy", "send the boat to the Nancy"):
        said = w.submit(order).text
        assert "is shut in behind the land, last seen bearing" in said, said
    at, bearing = w.lookout.last_place_of(brig.id)
    seen_at = Position(*OPEN)
    assert abs(bearing - bearing_and_distance(w.position, seen_at)[0]) < 1.0
    brig.position = seen_at
    assert w.lookout.has_of(w, brig) == WHOLE
    assert "beyond hail" in w.submit("hail the Nancy").text


def test_a_boat_pulls_for_a_ship_shut_in_where_she_was_last_seen(west_of_the_lizard):
    """Never for where she truly is, nor for one that nobody has had in sight."""
    w = west_of_the_lizard
    brig, never = _put(w, "Nancy", OPEN), _put(w, "Hope", EAST)
    w.submit("heave to")
    look = w.lookout
    w.clock.tick += 60
    look.look(w)
    brig.position = Position(*EAST)
    w.clock.tick += 60
    look.look(w)
    w.submit("go to the launch")
    assert "Nothing in sight answers to" in w.submit(f"pull for the {never.name}").text
    kind = look._sail_word(brig, look._sail_said[f"sail:{brig.id}"])
    assert "Nothing in sight answers to" in w.submit("pull for the Nancy").text
    said = w.submit(f"pull for {kind}").text
    assert said.startswith(f"Pull for {kind} where she was last seen, bearing SE: "), said
    w.run(5)
    mark = w.own.ship.extra["oars"].pulling_for
    assert bearing_and_distance(Position(*mark["last_seen"]), Position(*OPEN))[1] < 0.3 * NM
    assert not mark["in_sight"]


@pytest.mark.parametrize("rain, read", [(False, True), (True, False)], ids=["clear", "rain"])
def test_a_consort_by_her_plan_reads_a_night_signal_by_the_sky_where_she_is(rain, read):
    """Carried faults 575 and 589: two miles off by night, in clear weather, she reads it; in a
    mile's rain of her own she does not, though it is clear where the signal is made."""
    from freesail.world import signals as S
    from tests.test_signal_guns import _company_by_night

    w, consort = _company_by_night(2.0, lantern=False, heaves=False, near=False)
    w.world_order('ship "Harpy": under the orders of the ship')
    w.game_scenario.sky = None  # its pin is over every place
    _rain_east_of(w, 1.8 if rain else 100.0)
    at = consort.position
    w.submit("make the signal to heave to")
    for _ in range(10):
        consort.position = at
        w.run(60)
    assert S.signal_lights(S.player_locker(w), int(w.clock.tick))
    assert w.conditions.visibility_nm > 3.0
    seen = [x for x in S.vessel_locker(consort).log if x["kind"].startswith("signal.")]
    assert bool(seen) == read, seen


def test_a_ship_gone_while_she_is_shut_in_is_answered_of_as_before(west_of_the_lizard):
    """The view's reader: she was no more answered of as shut in, and so the deck could tell that
    something had become of her behind the head."""
    w = west_of_the_lizard
    brig = _put(w, "Nancy", OPEN)
    for at in (OPEN, EAST):
        brig.position = Position(*at)
        w.clock.tick += 60
        w.lookout.look(w)
    before = w.lookout.shut_in_words(w)
    assert "is shut in behind the land, last seen bearing" in before
    w.vessels.vessels.remove(brig)
    w.clock.tick += 60
    w.lookout.look(w)
    assert w.lookout.shut_in_words(w) == before


def test_guns_are_not_seen_run_out_on_a_deck_behind_the_land(west_of_the_lizard, monkeypatch):
    """The view's reader: seen with her guns in, and then only by her topsails, an enemy was told
    to run out her guns."""
    from freesail.world.lookout import Lookout
    from freesail.world.sight import TOPSAILS

    w = west_of_the_lizard
    brig = _put(w, "Nancy", OPEN)
    w.run(60)
    fid = f"sail:{brig.id}"
    w.lookout.__dict__.setdefault("_ready_said", {})[fid] = {"guns": False}
    monkeypatch.setattr(Lookout, "has_of", lambda *a, **k: TOPSAILS)
    w.run(60)
    assert w.lookout.sail_of(brig.id) is not None and fid not in w.lookout._ready_said


def test_a_position_is_never_changed_in_place():
    """`World.air_of` keeps a ship's sky by her position itself."""
    from dataclasses import FrozenInstanceError

    with pytest.raises(FrozenInstanceError):
        Position(*WEST).lat_deg = 50.0
