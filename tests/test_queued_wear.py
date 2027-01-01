"""Carried fault 571: a tack or a wear the helm orders for a course waits its turn while the hands
are at other work, and the ship comes round of herself meanwhile, or is brought round by the one
before it. Begun all the same, it took her round again onto the tack she had left: the frigate
weighed in Carrick Road with a fair wind was worn off her course and on to the mud. Where the helm
alone lays the course when the turn comes it is let go, and said; one ordered by its name is the
captain's, and is done. And the last course the captain gives is the one she is left steering: what
waits to go about for the course before it is belayed by it."""

from __future__ import annotations

import math
from datetime import datetime

import pytest

from freesail.api.session import ship_factory
from freesail.core import replay as replay_mod
from freesail.orders import navigation
from freesail.orders.navigation import course_laid_meanwhile
from freesail.ship.parts import HelmMode
from tests.test_ports import at_anchor_in, events, world_at

CARRICK_ROAD = {"lat_deg": 50.1631, "lon_deg": -5.0345}
BELAYED = "Belayed the wear for SE by S (146°), not begun: she is to steer {}."
NOT_WANTED = "The wear is not wanted: she lays SE by S (146°) by the helm."


def _heading(w) -> float:
    return math.degrees(w.ship.dyn.heading) % 360.0


def _goings_about(w) -> list:
    """Every tack and wear of hers, in hand or waiting its turn."""
    runner = w.ship.extra["evolutions"]
    return [i for i in runner.instances if i.evo.id in ("tack", "wear")]


def _belayed(w) -> list[str]:
    return [e.text for e in events(w, "work.belayed")]


def _steering(w) -> float:
    """The course the helm steers, by the compass."""
    assert w.ship.dyn.helm_mode is HelmMode.HEADING
    return round(math.degrees(w.ship.dyn.target_heading) % 360.0)


def _not_wanted(w) -> list[str]:
    return [e.text for e in events(w, "evolution.done_already") if "not wanted" in e.text]


def _weighed(*orders: str):
    """Carrick Road, a fair northerly: the frigate weighed, her hands still at the anchor, and the
    orders given a minute apart."""
    w = at_anchor_in(CARRICK_ROAD, heading=0.0, wind=0.0, start=datetime(1805, 6, 14, 10, 0))
    w.submit("get under way")
    while w.at_anchor:
        w.run(10)
    w.run(240)
    for order in orders:
        w.submit(order)
        w.run(60)
    return w


def _steered_twice(course: str = "steer SE by S"):
    """The course for the eastern channel given, and given again a minute after."""
    w = _weighed(course, course)
    assert [i.waiting for i in _goings_about(w)] == [True, True]
    return w


def _at_sea(heading: float, speed: float):
    """Clear of the land, the wind north, her plain sail set."""
    w = world_at({"lat_deg": 49.6, "lon_deg": -5.4}, heading=heading, wind=0.0, speed=speed)
    w.submit("set plain sail")
    w.run(600)
    return w


def test_a_course_steered_twice_wears_her_once_and_she_keeps_it():
    """Worn round for the course, she was worn off it again by the second order's wear, and was on
    the mud of the western shore fifteen minutes after the first."""
    w = _steered_twice()
    w.run(15 * 60)
    assert len(events(w, "ship.wore")) == 1 and not events(w, "ship.aground")
    assert _not_wanted(w) == [NOT_WANTED]
    assert _heading(w) == pytest.approx(146.0, abs=3.0) and not _goings_about(w)
    assert not w.ship.extra["crew"].all_hands_called  # and they are piped down, as after any work


def test_a_wear_ordered_by_its_name_is_never_let_go():
    """`wear ship` is the captain's word and carries no course: whatever she lays by the helm when
    its turn comes, she is worn."""
    w = _steered_twice()
    w.submit("wear ship")
    w.run(25 * 60)
    assert _not_wanted(w) == [NOT_WANTED]
    assert len(events(w, "ship.wore")) == 2


def test_near_the_wind_and_going_astern_the_wear_is_hers_still():
    """Weighed in the outer road with her head a few points off the wind, she lay on the tack of
    her course going astern at three knots, her sails aback: the helm could lay nothing, and with
    the wear let go she drove on to the shore. There it is begun."""
    w = _at_sea(146.0, 4.0)
    wear = {"course_deg": 146.25, "course_helm_order": True}
    for off, let_go in ((27.0, False), (50.0, False), (68.0, True), (140.0, True)):
        w.ship.dyn.heading, w.ship.dyn.u = math.radians(off), -1.5
        assert (course_laid_meanwhile(w.ship, wear) is not None) is let_go, off
    # but ordered to be boxed off she is filled by that, on the tack of her course
    w.ship.dyn.heading = math.radians(27.0)
    w.submit("box her off")
    said = "she lies on the tack for SE by S (146°), and is brought to it when she is boxed off"
    assert course_laid_meanwhile(w.ship, wear) == said
    # and brought to it then, and not before: boxed off, she was kept by the wind for good
    w.run(60)
    assert w.ship.extra["course_pending"]["course_deg"] == 146.25
    w.run(20 * 60)
    assert "course_pending" not in w.ship.extra and _steering(w) == 146
    assert _heading(w) == pytest.approx(146.0, abs=3.0)


def test_come_round_of_herself_she_is_given_the_course_by_the_helm(monkeypatch):
    """The helm steered her old course while the wear waited; she is given the new one as it is let
    go. Where the course lies across the wind from her still, nothing is let go: not a course shaped
    with the land close under her lee, for which the judgement would now have her claw off."""
    w = _at_sea(140.0, 4.0)
    dyn, wear = w.ship.dyn, {"course_deg": 146.25, "course_helm_order": True}
    dyn.helm_mode, dyn.target_heading = HelmMode.HEADING, math.radians(290.0)
    assert course_laid_meanwhile(w.ship, wear) == "she lays SE by S (146°) by the helm"
    assert math.degrees(dyn.target_heading) == pytest.approx(146.0, abs=0.5)
    w = _at_sea(285.0, 2.0)
    monkeypatch.setattr(navigation, "no_room_to_wear", lambda ship: "the land a mile to leeward")
    assert course_laid_meanwhile(w.ship, {"course_deg": 146.25}) is None


def test_a_course_given_while_she_is_wearing_is_the_one_she_keeps():
    """The wear in hand takes the later course, and the one waiting for the earlier is belayed."""
    w = _steered_twice()
    while _goings_about(w)[0].waiting:
        w.run(10)
    w.run(60)
    w.submit("steer SSE")
    w.run(13 * 60)
    assert len(events(w, "ship.wore")) == 1 and not _not_wanted(w)
    assert _belayed(w) == [BELAYED.format("SSE (158°)")]
    assert _steering(w) == 158


@pytest.mark.parametrize("first", ["steer SE by S", "steer ENE"])
def test_a_course_on_the_tack_she_is_leaving_is_given_her_when_she_has_come_round(first):
    """Being worn or put about for one course, she is given another on the tack she is leaving. It
    was given to a helm the manoeuvre held: that ended on its own course, and the later was lost."""
    w = _at_sea(285.0, 4.0)
    w.run(600)
    w.submit(first)
    w.run(45)
    said = w.submit("steer W by N").text
    assert "W by N (281°) lies on the tack she is leaving; she is being " in said
    assert "and it is given her when she has come round" in said
    w.run(20 * 60)
    given = [e.text for e in events(w, "helm.course_given")]
    assert len(given) == 1 and given[0].startswith("She has come round: W by N (281°) lies across")
    assert _steering(w) == 281 and _heading(w) == pytest.approx(281.0, abs=3.0)


def test_a_course_given_as_she_pays_off_to_the_one_before_is_the_one_she_ends_on():
    """Put about, and then given one course after another on the new tack. The second came while she
    was paying off to the first: she was told it was given her, and she ended on the first."""
    w = _at_sea(75.0, 4.0)
    w.run(600)
    w.submit("steer W by N")
    while _goings_about(w)[0].script.phase != "pay_off":
        w.run(1)
    said = w.submit("steer SW").text
    assert "SW (225°): she is going about, and the course is given her as she comes round" in said
    w.run(15 * 60)
    assert len(events(w, "ship.tacked")) == 1 and _steering(w) == 225
    assert _heading(w) == pytest.approx(225.0, abs=3.0)


def test_a_tack_that_misses_stays_leaves_her_the_later_course():
    """The course she was being put about for is held again when the tack misses (package 133); but
    not over one given since, on the tack she has fallen off on."""
    w = _at_sea(285.0, 4.0)
    w.run(600)
    w.submit("steer ENE")
    w.run(45)
    w.submit("steer W by N")
    w.ship.extra[navigation.HELD_FOR_SAIL_LAST] = True
    navigation.course_tack_missed(w.ship, {"course_deg": 67.5})
    assert w.ship.extra["course_pending"]["course_deg"] == 281.25


@pytest.mark.parametrize(
    ("orders", "steers", "wore", "belayed", "let_go"),
    [
        (["steer SE by S", "steer SSE"], 158, 1, ["SSE (158°)"], []),
        (["wear ship", "steer SE by S"], 146, 1, [], [NOT_WANTED]),
        (["steer SE by S", "steer SW", "steer SE by S"], 146, 0, ["SW (225°)"], [NOT_WANTED]),
        (["steer SE by S", "steer SW"], 225, 0, ["SW (225°)"], []),
    ],
)
def test_the_last_course_given_is_the_one_she_is_left_steering(
    orders, steers, wore, belayed, let_go
):
    """The reader's four: of two courses given behind the anchor work the first was steered and the
    log said the second; a wear by name left her steering the head it ended on, and the course given
    after it was said to be laid; and a course taken back was said to be laid still."""
    w = _weighed(*orders)
    w.run(12 * 60)
    assert not _goings_about(w)
    assert _steering(w) == steers and len(events(w, "ship.wore")) == wore
    assert _belayed(w) == [BELAYED.format(x) for x in belayed]
    assert _not_wanted(w) == let_go


@pytest.mark.parametrize(
    ("later", "now", "steers"),
    [
        ("steer W by N", "she is to steer W by N (281°)", 281),
        ("bear away two points", "she is to steer W by S (262°)", 262),
        ("steady", "she is to steer W by N (285°)", 285),
        ("keep her full and by", "the helm has a later order", None),
        ("shape a course for ushant", "she is to steer SSE (160°)", 160),
    ],
)
def test_every_order_to_the_helm_is_the_later_order(later, now, steers):
    """By the compass, in points, a word to the wheel, by the wind, or a course shaped: whatever
    gives the helm its course last, the wear not begun for the one before is belayed."""
    w = _at_sea(285.0, 4.0)
    w.submit("heave the log")
    assert "will follow 'heave the log'" in w.submit("steer SE by S").text
    w.submit(later)
    w.run(1)
    assert _belayed(w) == [f"Belayed the wear for SE by S (146°), not begun: {now}."]
    w.run(15 * 60)
    if steers is None:
        assert w.ship.dyn.helm_mode is HelmMode.FULL_AND_BY and w.ship.dyn.tack == "starboard"
    else:
        assert _steering(w) == steers


def test_the_same_course_again_belays_nothing_and_nor_does_an_order_refused():
    """Given again with no way on her, the course is held for her, and the helm puts her by the
    wind of itself: that is no later order of the captain's, and the wear waits on. One refused is
    no order."""
    w = _at_sea(285.0, 4.0)
    w.submit("heave the log")
    w.submit("steer SE by S")
    w.ship.dyn.speed = 0.0
    assert "she has no way on her; she is kept full and by" in w.submit("steer SE by S").text
    assert "Two courses were given" in w.submit("steer SW 3").text
    w.run(1)
    assert len(_goings_about(w)) == 1 and not _belayed(w)


def test_a_going_about_is_in_hand_or_not_begun_and_never_neither():
    """What a later course belays is all that `manoeuvre_in_hand` does not hand it to."""
    w = _at_sea(285.0, 4.0)
    w.submit("steer SE by S")
    (wear,) = _goings_about(w)
    for phase, waiting in (("bear_away", False), ("ready", False), ("ready", True)):
        wear.script.phase, wear.waiting = phase, waiting
        begun = phase == "bear_away"
        assert (navigation.manoeuvre_in_hand(w.ship) is wear) == begun
        assert (wear in navigation.goings_about_waiting(w.ship)) != begun


def test_a_course_shaped_that_the_helm_lays_is_steered():
    """A course shaped goes by one door with a chase's and a station's (`give_judged_course`)."""
    w = _at_sea(285.0, 4.0)
    judged = navigation.judge_course(w.ship, math.radians(270.0), helm_order=False)
    assert judged.branch == "helm"
    navigation.give_judged_course(w.ship, judged, math.radians(270.0))
    assert _steering(w) == 270


def test_held_till_she_is_boxed_off_a_course_is_given_when_she_has_way():
    w = _at_sea(285.0, 4.0)
    w.ship.extra[navigation.COURSE_PENDING] = {
        "course_deg": 270.0,
        "helm_order": True,
        "crossing": navigation.TILL_BOXED_OFF,
        "waited_s": 0.0,
    }
    way, w.ship.dyn.u = w.ship.dyn.u, -0.5
    navigation.keep_course_pending(w.ship, 1.0)
    assert navigation.COURSE_PENDING in w.ship.extra
    w.ship.dyn.u = way
    navigation.keep_course_pending(w.ship, 1.0)
    assert navigation.COURSE_PENDING not in w.ship.extra and _steering(w) == 270


def test_by_the_wind_on_the_tack_it_was_for_she_is_not_put_about_again():
    """A course too near the wind is kept full and by for, on the tack that points nearer it: lying
    so already, there is nothing to go about for."""
    w = _steered_twice("steer NE")
    w.run(20 * 60)
    assert w.ship.dyn.tack == "larboard"
    assert _not_wanted(w) == ["The tack is not wanted: she lies by the wind on the larboard tack."]
    assert w.ship.dyn.helm_mode is HelmMode.FULL_AND_BY


def test_a_game_saved_with_a_wear_waiting_goes_on_the_same_by_checkpoint_and_by_replay(tmp_path):
    """Both wears wait their turn in the save, and each road opens it to the one day."""
    w = _steered_twice()
    path = tmp_path / "carrick.json"
    replay_mod.save_to_file(w, path)
    w.run(12 * 60)
    assert _not_wanted(w) == [NOT_WANTED]
    opened, how = replay_mod.load(path, ship_factory)
    assert how == "checkpoint" and [i.waiting for i in _goings_about(opened)] == [True, True]
    replayed = replay_mod.replay(replay_mod.load_file(path), ship_factory)
    for other in (opened, replayed):
        other.run(12 * 60)
        assert other.log.digest() == w.log.digest()
