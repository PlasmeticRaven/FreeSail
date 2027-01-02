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

from freesail import units
from freesail.api.session import ship_factory
from freesail.core import replay as replay_mod
from freesail.evolutions import scripts
from freesail.evolutions.scripts import CourseToSteer
from freesail.orders import navigation
from freesail.orders.navigation import course_laid_meanwhile
from freesail.orders.verbs import lying_to
from freesail.ship.parts import HelmMode
from tests.test_ports import FRIGATE, SCHOONER, THE_SOUND, at_anchor_in, events, world_at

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


def _weighed(*orders: str, wind: float = 22.5):
    """Carrick Road, a fair wind at NNE: the frigate weighed and cast on the starboard tack, her
    hands still at the anchor, and the orders given a minute apart, the first three minutes and a
    half after it is aweigh. OLD: the wind at N, `get under way`, which was always the starboard
    tack, and four minutes. Since carried fault 617 she is cast of herself on the tack with the more
    water before her, and since 613 she pays off and gathers way sooner, and in a wind at N has come
    round for SE by S by the helm before her hands are free for the wear that waited."""
    w = at_anchor_in(CARRICK_ROAD, heading=wind, wind=wind, start=datetime(1805, 6, 14, 10, 0))
    w.submit("get under way on the starboard tack")
    while w.at_anchor:
        w.run(10)
    w.run(210)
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


def test_the_wind_to_come_across_her_stern_the_wear_is_hers_still():
    """Weighed in Carrick Road and steered SSW, and then SE: when the wear's turn came she lay SSW,
    six points from it and on the other tack. Given the helm alone, her yards braced for the tack
    she had, she was taken aback and drove on to the mud."""
    w = _at_sea(210.0, 4.0)
    for course, head, let_go in (
        (135.0, 202.5, False),
        (168.75, 190.0, False),
        (135.0, 170.0, True),
        (180.0, 190.0, True),  # dead before the wind, on either tack
    ):
        w.ship.dyn.heading = math.radians(head)
        wear = {"course_deg": course, "course_helm_order": True}
        assert (course_laid_meanwhile(w.ship, wear) is not None) is let_go, (course, head)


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
        # (from SW it lies across her stern, and the second wear is wanted)
        (["steer SE by S", "steer SW", "steer SE by S"], 146, 1, ["SW (225°)"], []),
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


@pytest.mark.parametrize(
    ("order", "steers"),
    [
        ("shape a course for Ushant", 160),  # lost to W by N (the view's reader)
        ("bear away two points", 259),  # from W by N, the course she was last given
        ("steer two points to larboard", 259),
        ("steer ten points to larboard", 169),  # on the tack she is going to
        ("steer S", 180),  # dead before the wind, on neither tack
        ("keep her full and by", None),
        ("helm a-weather", None),
        ("heave to", None),
        ("lie a-try", None),
        ("scud", None),
        ("tack ship", None),
        ("wear ship", None),
        ("box her off", None),
        ("let go the anchor", None),
        ("come to an anchor", None),
    ],
)
def test_by_whatever_door_it_comes_a_later_order_has_her_and_not_the_held_course(order, steers):
    """Worn for SE by S, and W by N held for her till she has come round: every order that gives her
    another course or ends her sailing lets it go."""
    w = _at_sea(285.0, 4.0)
    w.run(600)
    for earlier, seconds in (("steer SE by S", 45), ("steer W by N", 30)):
        w.submit(earlier)
        w.run(seconds)
    assert w.ship.extra[navigation.COURSE_PENDING]["course_deg"] == pytest.approx(281.25)
    assert w.submit(order).kind != "order.rejected"
    held = w.ship.extra.get(navigation.COURSE_PENDING) or {}
    assert held.get("course_deg") != pytest.approx(281.25)
    w.run(1500)
    assert not [e for e in events(w, "helm.course_given") if "W by N (281°)" in e.text]
    assert steers is None or _steering(w) == pytest.approx(steers, abs=1.0)


def test_points_are_from_the_course_held_whatever_side_the_wind_has_come_to():
    """Her head through the wind's wake and the wear not done, she is on the new tack; away from
    W by N is to the southward still."""
    w = _at_sea(285.0, 4.0)
    w.run(600)
    w.submit("steer SE by S")
    w.run(45)
    w.submit("steer W by N")
    while w.ship.dyn.tack == "starboard":
        w.run(5)
    assert navigation.manoeuvre_in_hand(w.ship) is not None
    w.submit("bear away two points")
    assert w.ship.extra[navigation.COURSE_PENDING]["course_deg"] == pytest.approx(258.75)


def test_come_round_she_gathers_way_before_she_is_put_about_for_the_course_held():
    """`steer NW`, and NE two minutes after: worn for it in the second the tack was done, with no
    way on her, she was in irons and going astern three quarters of an hour on."""
    w = _at_sea(75.0, 4.0)
    w.run(600)
    w.submit("steer NW")
    w.run(120)
    w.submit("steer NE")
    while not events(w, "helm.course_given"):
        w.run(1)
    assert w.ship.dyn.u >= units.knots_to_ms(navigation.PENDING_STAY_KN)
    w.run(1500)
    assert not [e for e in w.log if "Could not" in e.text]
    assert w.ship.dyn.tack == "larboard" and w.ship.dyn.u > 1.5
    assert _heading(w) == pytest.approx(68.0, abs=8.0)


def test_a_tack_for_a_course_given_up_ends_by_the_wind_and_she_gathers_way_for_the_later():
    """Put about for W by N, and SE by S held: brought to W by N all the same she lay aback, and
    with no way on her the later course was never given."""
    w = _at_sea(75.0, 4.0)
    w.run(600)
    w.submit("steer W by N")
    w.run(45)
    w.submit("steer SE by S")
    w.run(1500)
    assert "full and by" in events(w, "ship.tacked")[0].text and not events(w, "ship.aback")
    assert len(events(w, "ship.wore")) == 1 and _steering(w) == 146


def test_a_course_the_helm_lays_waits_for_no_way_when_she_has_come_round():
    w = _at_sea(285.0, 4.0)
    w.ship.dyn.u = 0.0
    held = {"course_deg": 260.0, "helm_order": True, "crossing": navigation.TILL_ROUND}
    w.ship.extra[navigation.COURSE_PENDING] = held | {"waited_s": 0.0}
    w.run(1)
    assert _steering(w) == 260 and navigation.COURSE_PENDING not in w.ship.extra


@pytest.mark.parametrize("then", ["steer SE by S", "shape a course for Ushant"])
def test_a_course_given_while_a_wear_by_name_waits_is_hers_when_that_is_done(then):
    """The schooner put about for NE, `wear ship` ordered behind it, and a course: she came round
    to the course, and the wear took her off it for good."""
    w = world_at({"lat_deg": 49.6, "lon_deg": -5.4}, SCHOONER, heading=285.0, wind=0.0, speed=4.0)
    w.submit("set plain sail")
    w.run(1200)
    w.submit("steer NE")
    w.run(45)
    w.submit("wear ship")
    w.run(45)
    answer = w.submit(then)
    assert "given her again when she has gone about by the order that waits" in answer.text
    course = w.ship.extra[navigation.COURSE_PENDING]["course_deg"]
    w.run(1500)
    assert len(events(w, "ship.wore")) == 1
    assert _steering(w) == pytest.approx(course, abs=1.0)


def test_a_course_held_for_a_wear_by_name_is_given_once_when_that_is_done():
    """The wear waiting behind the anchor, W by the helm alone: held, and not given her again and
    again each second that the hands are at the anchor."""
    w = _weighed("wear ship", "steer W", wind=0.0)
    w.run(1200)
    assert len(events(w, "helm.course_given")) == 1 and len(events(w, "ship.wore")) == 1
    assert _steering(w) == 270


@pytest.mark.parametrize(
    "book", ['standing order "keep her full"', "captain's rule beating (the rule of the road)"]
)
def test_a_point_by_a_rule_is_no_course_of_the_captains(book):
    """The starter book's "keep her full" fires in every tack, the wind forward of 55 degrees, and
    the rules captain bears away two points to keep clear of a sail. Neither belays a wear of his,
    or lets go a course held for her, and she ends her tack by the wind and not a point off it."""
    w = _weighed("steer SE by S")
    w.submit("bear away one point", actor=book)
    assert len(_goings_about(w)) == 1 and not _belayed(w)
    ends = []
    for keeps_her_full in (False, True):
        w = _at_sea(285.0, 4.0)
        w.run(600)
        w.submit("tack ship")
        for _ in range(12):
            w.run(10)
            if keeps_her_full and navigation.manoeuvre_in_hand(w.ship) is not None:
                w.submit("bear away one point", actor=book)
        assert navigation.manoeuvre_in_hand(w.ship) is not None
        w.submit("steer W by N")
        w.submit("bear away one point", actor=book)
        assert w.ship.extra[navigation.COURSE_PENDING]["course_deg"] == pytest.approx(281.25)
        w.submit("tack ship")  # lets it go
        while not events(w, "ship.tacked"):
            w.run(5)
        ends.append(_heading(w))
    assert ends[1] == pytest.approx(ends[0], abs=1.0)


@pytest.mark.parametrize(
    ("wind", "first", "then", "steers", "tack"),
    [
        (0.0, "steer SE", "steer S", 180, None),
        (0.0, "steer ENE", "steer S", 180, None),
        (0.0, "wear ship", "steer S", 180, None),
        (0.0, "tack ship", "steer S", 180, None),
        (270.0, "steer NE", "steer E", 90, None),
        (0.0, "steer SE", "steer S by W", 191, "starboard"),  # a point off, to its own side
        (0.0, "steer SE", "steer S by E", 169, "larboard"),
    ],
)
def test_a_course_dead_before_the_wind_is_hers_on_either_tack(wind, first, then, steers, tack):
    """Given as she went round from the starboard tack to the larboard, the wind standing exactly
    astern of it, the course was "on the other tack now" and she was left full and by on ENE."""
    w = world_at({"lat_deg": 49.6, "lon_deg": -5.4}, heading=wind - 75.0, wind=wind, speed=5.0)
    w.submit("set plain sail")
    w.run(600)
    assert w.ship.dyn.tack == "starboard"
    w.submit(first)
    w.run(30)
    w.submit(then)
    w.run(2400)
    assert _steering(w) == steers and _heading(w) == pytest.approx(steers, abs=3.0)
    assert not [e for e in w.log if "on the other tack now" in e.text]
    assert tack is None or w.ship.dyn.tack == tack


def test_a_course_within_half_a_point_of_dead_astern_lies_on_either_tack_and_a_point_off_on_one():
    ship, wind_from = _at_sea(285.0, 4.0).ship, 0.0
    for course, tacks in ((180.0, (1, -1)), (184.0, (1, -1)), (191.25, (1,)), (168.75, (-1,))):
        steer = CourseToSteer({"course_deg": course})
        for sign in (1, -1):  # starboard, larboard
            heading, full_and_by = steer.heading(ship, wind_from, sign)
            hers = heading == pytest.approx(math.radians(course)) and not full_and_by
            assert hers is (sign in tacks) is not bool(steer.not_laid), (course, sign)


@pytest.mark.parametrize(
    ("order", "why"),
    [
        ("let go the best bower", "she is to come to her anchor"),
        ("heave to", "she is to be hove to"),
        ("lie a-try", "she is to lie a-try"),
        ("scud", "she is to run before it"),
    ],
)
def test_her_sailing_ended_she_is_not_put_about_for_a_course_that_waited(order, why):
    """A brig in a gale, a tack for a course shaped waiting its turn, was ordered to lie a-try: the
    tack's turn came first, the helm was given the course, refused it, and the game stopped."""
    w = _weighed("steer SE by S")
    assert [i.waiting for i in _goings_about(w)] == [True]
    w.submit(order)
    w.run(5)
    assert _belayed(w) == [f"Belayed the wear for SE by S (146°), not begun: {why}."]
    assert not _goings_about(w)


@pytest.mark.parametrize(
    ("wind", "after", "orders", "by"),
    [
        (22.5, 240, ["shape a course for Ushant"], "a wear"),
        (45.0, 240, ["shape a course for Ushant"], "a wear"),  # (on the Black Rock by the ebb)
        (67.5, 240, ["shape a course for Ushant"], "a wear"),  # (the same)
        (0.0, 240, ["shape a course for Plymouth"], "the helm"),
        (22.5, 210, ["steer SE by S", "shape a course for Ushant"], "a wear"),
        (22.5, 210, ["steer S by E", "shape a course for Ushant"], "a wear"),
    ],
)
def test_a_course_shaped_as_she_weighs_leaves_her_one_she_can_stand_out_on(wind, after, orders, by):
    """The owner's road out of Falmouth (carried fault 650): got under way, and some minutes after
    the anchor is aweigh a course shaped. With a shore under her lee she was not worn for it, and
    was kept by the wind "to claw off", straight on to the western shore in ten to seventeen
    minutes; and a wear for SE by S that waited was belayed by the course refused her.

    OLD: the winds at N, NNE and NE, four minutes after, on the trunk's cast (`_weighed`). With
    carried fault 613 she pays off sooner and runs on farther while her hands are at the anchor:
    given SSE in the two winds more easterly, the ebb set her across the Black Rock. And in a wind
    at N the helm lays the course she is given, where she was worn for it."""
    w = at_anchor_in(CARRICK_ROAD, heading=wind, wind=wind, start=datetime(1805, 6, 14, 10, 0))
    w.submit("get under way on the starboard tack")
    while w.at_anchor:
        w.run(10)
    w.run(after)
    for order in orders:
        answer = w.submit(order)
        w.run(30)
    assert "she would be on the shoal in" in answer.text
    assert "she is given S" in answer.text  # SE to SSE
    how = {"a wear": " by the chart: S", "the helm": " by the chart. Helm ordered: steer S"}[by]
    assert how in answer.text
    # and how much water she was looked at to have on it (the officer's reader's should)
    had = ("the nearest to it with 2 miles of water for her", "a mile of it,", "2 miles of it,")
    assert any(f"{words} by the chart" in answer.text for words in had)
    # the wear for the course before it gives way to the one she is given, and not to the one asked
    assert all("she is to steer SE" in said for said in _belayed(w))
    w.run(1800)
    rock = w.chart.feature("black-rock-falmouth").position
    assert not events(w, "ship.aground") and len(events(w, "ship.wore")) == (by == "a wear")
    assert w.position.lat_deg < rock.lat_deg < 50.15 and w.position.lon_deg > rock.lon_deg


@pytest.mark.parametrize(
    ("ship", "after", "told"),
    [
        (FRIGATE, 140, "the course itself, with 2 miles of water for her by the chart"),
        ("data/ships/merchant-brig.yaml", 270, "she is put about by the head for it"),
    ],
)
def test_out_of_plymouth_sound_she_is_not_left_by_a_course_shaped_without_one(ship, after, told):
    """The same in the Sound, the wind NNE: ashore at nine minutes and a half, and at eight, where
    the wear for S that waited had taken her out. OLD: four minutes after aweigh, and both given the
    course itself by a wear; joined with carried fault 599 the brig, who has three knots by the time
    the helm no longer lays it, is put about for it by the head."""
    w = at_anchor_in(
        THE_SOUND, ship=ship, heading=0.0, wind=22.5, start=datetime(1805, 6, 14, 10, 0)
    )
    w.submit("get under way on the starboard tack")  # (by its name since 617: `_weighed`)
    while w.at_anchor:
        w.run(10)
    w.run(after)  # (240 before 613: `_weighed`)
    w.submit("steer S")
    w.run(40)
    answer = w.submit("shape a course for Ushant")
    assert told in answer.text
    w.run(2700)
    assert not events(w, "ship.aground") and w.ship.dyn.u > 1.0


def test_with_a_shoal_before_her_she_is_worn_at_once_and_not_when_her_sail_is_set():
    """Off Lowland Point, the wind WSW, her plain sail going up. Told of the shoal and given a
    course clear of it, she was kept by the wind towards it all the same till her sail should be
    set, and was ashore in six minutes, as on the trunk (the officer's reader's game)."""
    w = world_at(
        {"lat_deg": 50.0281, "lon_deg": -5.0759},
        heading=247.5 + 68.0,
        speed=4.0,
        wind=247.5,
        wind_kn=10.0,
    )
    w.submit("set plain sail")
    w.run(240)
    answer = w.submit("shape a course for Ushant")
    assert "she would be on the shoal in a cable, and she is given S" in answer.text
    assert "her sail is still making" not in answer.text and "is worn round for it" in answer.text
    w.run(3600)
    assert not events(w, "ship.aground") and len(events(w, "ship.wore")) == 1


def test_to_moor_under_way_is_refused_and_belays_nothing():
    """`moor` wants an anchor down. Refused when its turn came, it had belayed her wear at once, and
    she was ashore in Carrick Road at thirteen minutes."""
    w = _weighed("steer SE by S", "moor")
    w.run(1200)
    assert not _belayed(w) and _steering(w) == 146 and not events(w, "ship.aground")


def test_a_course_refused_for_want_of_room_to_wear_belays_nothing(monkeypatch):
    """Clear water by the wind, and a shore under her lee: she claws off on the tack she has, and
    the wear for the course before it, which waits, is hers still. OLD: the frigate as she is.
    Joined with carried fault 599 the course is refused only a ship like to miss stays, and she
    is made one here; any other has it held for her (the next test)."""
    w = _weighed("steer SE by S")
    monkeypatch.setattr(navigation, "no_room_to_wear", lambda ship: "the land a mile under her lee")
    monkeypatch.setattr(navigation, "_water_for_her", lambda ship, by_the_wind, course: None)
    monkeypatch.setattr(scripts, "like_to_miss_stays", lambda ship: True)
    answer = w.submit("shape a course for Plymouth")  # (Ushant till 613: the helm lays it now)
    assert "there is no room to wear with the land a mile under her lee" in answer.text
    w.run(1)
    assert len(_goings_about(w)) == 1 and not _belayed(w)
    w.run(1200)
    assert _steering(w) == 146


def test_a_course_held_for_want_of_room_to_wear_is_hers_and_the_wear_before_it_is_belayed(
    monkeypatch,
):
    """The same, and a tack would serve her: the course is held for her till she has the way to
    stay (carried fault 599), so it is the last she was given, and the wear for the one before it
    is not hers any longer (571)."""
    w = _weighed("steer SE by S")
    monkeypatch.setattr(navigation, "no_room_to_wear", lambda ship: "the land a mile under her lee")
    monkeypatch.setattr(navigation, "_water_for_her", lambda ship, by_the_wind, course: None)
    shaped = w.submit("shape a course for Plymouth")
    assert "until she has, then put about" in shaped.text
    w.run(1)
    assert not _goings_about(w) and len(_belayed(w)) == 1
    assert w.ship.extra[navigation.COURSE_PENDING]["course_deg"] < 90.0  # ENE, and not SE by S
    while w.clock.tick < 3600 and not events(w, "ship.tacked"):
        w.run(10)  # (no farther: this harbour has not the water the scene says)
    assert events(w, "ship.tacked") and navigation.COURSE_PENDING not in w.ship.extra
    # too near the wind to be laid: by the wind on the tack that points nearer it
    assert w.ship.dyn.tack == "larboard" and w.ship.dyn.helm_mode is HelmMode.FULL_AND_BY


def test_lying_to_she_is_given_no_course_by_a_wear_whose_turn_has_come():
    """The same brig, by the second lock: should such a wear's turn come while she lies to, the
    helm is given nothing, which would be refused it and stop the game."""
    w = _at_sea(285.0, 4.0)
    assert course_laid_meanwhile(w.ship, {"course_deg": 285.0}) is not None
    w.submit("heave to")
    w.run(600)
    assert lying_to(w.ship)
    assert course_laid_meanwhile(w.ship, {"course_deg": _heading(w)}) is None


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
    held = {"course_deg": 200.0, "helm_order": True, "crossing": navigation.TILL_ROUND}
    w.ship.extra[navigation.COURSE_PENDING] = held | {"waited_s": 0.0}
    navigation.give_judged_course(w.ship, judged, math.radians(270.0))
    assert _steering(w) == 270 and navigation.COURSE_PENDING not in w.ship.extra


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


@pytest.mark.parametrize("wait", [0, 90])
def test_a_course_given_while_she_is_to_be_boxed_off_is_hers_when_that_is_done(wait):
    """A schooner aback, `box her off`, and S: the boxing off ended her by the wind for good."""
    w = _at_sea(75.0, 4.0)
    w.ship.dyn.heading, w.ship.dyn.u, w.ship.dyn.r = math.radians(20.0), -0.5, 0.0
    w.submit("box her off")
    w.run(wait)
    assert navigation.goings_about_waiting(w.ship) == []
    assert "given her again when she is boxed off" in w.submit("steer S by E").text
    w.submit("bear away a point")  # from S by E, to S
    w.run(1800)
    assert events(w, "ship.boxed_off") and _steering(w) == 180


def test_by_the_wind_on_the_tack_it_was_for_she_is_not_put_about_again():
    """A course too near the wind is kept full and by for, on the tack that points nearer it: lying
    so already, there is nothing to go about for."""
    w = _steered_twice("steer NE")
    w.run(20 * 60)
    assert w.ship.dyn.tack == "larboard"
    # ("The tack" till 613: with a knot and a half of way, and not two, she is to be worn for it)
    assert _not_wanted(w) == ["The wear is not wanted: she lies by the wind on the larboard tack."]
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
