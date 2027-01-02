"""`secure from action`, the owner's order of 2 January 2027 (V-g96; carried fault 680): "A ship
should be able to clear for action and have an order that also un-does all of the results of
clearing for action." There was none, and a ship once cleared was cleared for ever: the second time,
an hour or a month after, she was ready in the minute and a half of the drum."""

from __future__ import annotations

from datetime import datetime

import pytest

from freesail.api.session import make_world
from freesail.combat.guns import FireMode, battery_of
from freesail.core.world import Scenario
from freesail.evolutions.action_scripts import CLEARED_PARTS, parts_cleared
from freesail.world.boats import errands_boat

UNDONE = [
    "The guns are secured, and the hands from quarters.",
    "The launch hoisted in and griped on the booms.",
    "The decks dried down; the match tubs and the shot garlands struck below.",
    "The galley fire is lit.",
    "The bulkheads are up, and the cabin furniture in its place.",
]


def _frigate():
    """With little way on her, so that the clearing hoists her boat out."""
    w = make_world(
        7,
        "data/ships/frigate-36.yaml",
        Scenario(
            start_time=datetime(1805, 6, 12, 10, 0),
            wind_from_deg=270.0,
            wind_speed_kn=6.0,
            gustiness=0.0,
            variability=0.0,
            region="channel-west",
            position={"lat_deg": 49.5, "lon_deg": -5.5},
            ship_heading_deg=0.0,
            ship_speed_kn=1.0,
        ),
    )
    w.run(10)
    return w


def _given(w, order: str, run_s: int) -> list[tuple[int, str]]:
    """The order given and run on: (seconds after it, the line) of its work."""
    n, at = len(w.log), w.clock.tick
    told = w.submit(order)
    assert told.kind != "order.rejected", told.text
    w.run(run_s)
    kinds = ("evolution.step", "ship.cleared", "ship.secured_from_action")
    return [(e.tick - at, e.text) for e in list(w.log)[n:] if e.kind in kinds]


def _at_quarters(w) -> bool:
    return bool(w.ship.extra["quarters"].at_quarters)


@pytest.mark.parametrize("order", ["secure from action", "un-clear for action"])
def test_all_that_clearing_did_is_undone_and_to_clear_again_is_the_whole_work_again(order):
    w = _frigate()
    first = _given(w, "clear for action", 1000)
    for o in ("cast loose the guns", "engage a mark four cables on the starboard beam"):
        assert w.submit(o).kind != "order.rejected"
        w.run(90)
    assert parts_cleared(w.ship) == list(CLEARED_PARTS) and errands_boat(w.ship).towed
    lines = _given(w, order, 1400)
    assert [t for _, t in lines] == [
        *UNDONE,
        "Secured from action: the ship is as she was before.",
    ]
    battery = battery_of(w.ship)
    assert battery.target is None and battery.mode is FireMode.HOLD and not _at_quarters(w)
    assert not any(g.cast_loose or g.run_out for g in w.ship.guns.values())
    assert parts_cleared(w.ship) == [] and not errands_boat(w.ship).towed
    assert not {"cleared", "cleared_parts", "cleared_boat"} & set(w.ship.extra)
    assert w.submit("secure from action").kind == "order.rejected"
    again = _given(w, "clear for action", 1000)
    assert again[-1][0] == first[-1][0] > 900  # a quarter of an hour, and the drum


def test_until_it_is_given_she_is_cleared_still_as_she_was():
    """`secure the guns` is the way out of quarters, and the bulkheads stay down."""
    w = _frigate()
    _given(w, "clear for action", 1000)
    _given(w, "secure the guns", 200)
    assert parts_cleared(w.ship) == list(CLEARED_PARTS) and not _at_quarters(w)
    assert _given(w, "clear for action", 200)[-1][0] < 120  # the drum alone
    w.submit("pipe down")
    assert [t for _, t in _given(w, "secure from action", 1400)][0] == UNDONE[1]


def test_cleared_again_in_the_middle_of_it_she_drops_it_and_clears_what_was_put_back():
    w = _frigate()
    _given(w, "clear for action", 1000)
    _given(w, "secure from action", 950)
    assert parts_cleared(w.ship) == ["bulkheads"]
    lines = _given(w, "clear for action", 720)
    assert lines[0] == (1, "Securing from action is left off; what was put back is cleared again.")
    assert lines[1][1] == "The galley fire is out." and lines[-1][0] < 700
    assert not [t for _, t in lines if "bulkheads" in t]
    assert parts_cleared(w.ship) == list(CLEARED_PARTS) and _at_quarters(w)


def test_told_off_in_the_middle_of_clearing_she_drops_it_and_puts_back_what_was_done():
    w = _frigate()
    _given(w, "clear for action", 450)
    assert parts_cleared(w.ship) == ["bulkheads", "galley"] and "cleared" not in w.ship.extra
    lines = _given(w, "stand down from action", 450)
    assert [t for _, t in lines] == [
        "Clearing for action is left off.",
        UNDONE[3],
        UNDONE[4],
        "Secured from action: the ship is as she was before.",
    ]
    assert parts_cleared(w.ship) == [] and "cleared_parts" not in w.ship.extra


def test_a_ship_never_cleared_is_told_so_and_one_at_quarters_alone_is_secured():
    w = _frigate()
    told = w.submit("secure from action")
    assert "she is not cleared for action, nor her hands at quarters" in told.text
    w.submit("beat to quarters")
    w.run(120)
    assert [t for _, t in _given(w, "secure from quarters", 300)] == [
        UNDONE[0],
        "Secured from action: the ship is as she was before.",
    ]


def test_her_boat_that_cannot_be_hoisted_in_is_left_astern_and_said():
    w = _frigate()
    _given(w, "clear for action", 1000)
    assert errands_boat(w.ship).towed
    w.submit("secure from action")
    w.run(1)
    from freesail.evolutions.action_scripts import SecureFromActionScript

    script = next(
        i.script
        for i in w.ship.extra["evolutions"].instances
        if isinstance(i.script, SecureFromActionScript)
    )
    w.ship.dyn.u = 3.5  # seven knots of way: more than a boat is hauled alongside with
    assert script.phase_s("boats") == 0.0
    script.end_phase("boats")
    w.run(1)
    assert errands_boat(w.ship).towed and "cleared_boat" not in w.ship.extra
    left = [e.text for e in w.log if "is left towing astern" in e.text]
    assert left and left[0].startswith("The launch is left towing astern: she has 6.8 knots"), left


@pytest.mark.parametrize("cleared", [False, True])
def test_a_captain_by_the_rules_puts_her_to_rights_after_his_action_if_she_was_cleared(cleared):
    """He beats to quarters for a fight and never clears her of himself; a signal may have
    ("Prepare for battle"), or the player. Then the action over, she is as she was before."""
    w = _frigate()
    _given(w, "clear for action" if cleared else "beat to quarters", 1000 if cleared else 120)
    given: list[str] = []
    w.captain.give = lambda order, **_: given.append(order)
    w.captain._on_enter("on passage", "engaging")
    assert given[:2] == ["cease firing", "secure from action" if cleared else "secure the guns"]


@pytest.mark.parametrize("road", ["checkpoint", "journal"])
def test_a_save_made_while_she_is_put_to_rights_opens_and_she_ends_as_she_would_have(
    road, tmp_path
):
    """The bulkheads still down: a checkpoint was refused for the work in hand, a kind it might not
    hold."""
    from freesail.api.session import ship_factory
    from freesail.core import replay

    w = _frigate()
    _given(w, "clear for action", 1000)
    _given(w, "secure from action", 950)
    path = tmp_path / "s.json"
    replay.save_to_file(w, path)
    if road == "journal":
        path = path.rename(tmp_path / "alone.json")  # its checkpoint is not beside it
    again, report = replay.load_report(path, ship_factory)
    assert report.how == ("checkpoint" if road == "checkpoint" else "replay"), report.words
    for world in (w, again):
        assert parts_cleared(world.ship) == ["bulkheads"]
        world.run(400)
        assert parts_cleared(world.ship) == []
    assert [e.text for e in again.log] == [e.text for e in w.log]


LEFT_OFF = "Securing from action is left off."


def _loose(w) -> int:
    return sum(g.cast_loose for g in w.ship.guns.values())


@pytest.mark.parametrize("after_s", [60, 240])
def test_the_enemy_back_while_she_is_put_to_rights_she_fights(after_s):
    """The play reader's grave must on 891eb7bc5: the drum beaten again four minutes into it, the
    guns could not be cast loose till the bulkheads were up, a quarter of an hour on, and she struck
    with no round fired. What a captain by the rules orders as he engages (`Captain._engage_now`),
    in its order, before the hands are sent from the guns and after."""
    w = _frigate()
    _given(w, "clear for action", 1000)
    _given(w, "cast loose the guns", 90)
    _given(w, "load with round shot", 300)
    w.submit("secure from action")
    w.run(after_s)
    beat = w.submit("beat to quarters")
    assert beat.kind == "crew.quarters" and LEFT_OFF in beat.text and _at_quarters(w)
    left = parts_cleared(w.ship)
    if not _loose(w):
        assert w.submit("cast loose the guns").kind != "order.rejected"
        w.run(150)
    assert _loose(w) == 40
    assert w.submit("engage a mark four cables on the starboard beam").kind == "guns.engage"
    w.run(300)
    assert battery_of(w.ship).rounds_fired > 0
    assert _at_quarters(w) and _loose(w) == 40 and parts_cleared(w.ship) == left


@pytest.mark.parametrize(
    "order", ["cast loose the guns", "engage a mark four cables on the starboard beam"]
)
def test_her_guns_wanted_it_is_left_off_by_the_order_itself(order):
    w = _frigate()
    _given(w, "clear for action", 1000)
    w.submit("secure from action")
    w.run(300)
    w.submit("beat to quarters")
    w.submit("secure from action")
    w.run(5)
    told = w.submit(order)
    assert told.kind != "order.rejected", told.text
    w.run(2)
    runner = w.ship.extra["evolutions"]
    assert not [i for i in runner.instances if i.evo.id == "secure_from_action"]
    assert any(LEFT_OFF in e.text for e in list(w.log)[-12:])


@pytest.mark.parametrize("order", ["heave to", "wear ship", "let go the best bower"])
def test_she_is_worked_while_the_carpenter_puts_up_her_bulkheads(order):
    """The reader's other must: each waited ten minutes, to the end of it."""
    w = _frigate()
    w.submit("set the topsails")
    w.run(300)
    _given(w, "clear for action", 1000)
    w.submit("secure from action")
    w.run(200)
    n = len(w.log)
    assert w.submit(order).kind != "order.rejected"
    w.run(30)
    said = [e.text for e in list(w.log)[n:]]
    assert not [t for t in said if "will follow" in t and "secure from action" in t], said
    w.run(1300)
    assert parts_cleared(w.ship) == []  # and the work went on beside it, to its end


def test_ordered_twice_the_second_is_told_that_the_hands_are_at_it():
    w = _frigate()
    _given(w, "clear for action", 1000)
    w.submit("secure from action")
    w.run(60)
    assert "the hands are at it already" in w.submit("secure from action").text


def test_the_view_has_her_walls_down_and_up_when_her_log_says_so():
    """The door's reader on her rooms: the log had the bulkheads down some ten minutes before the
    view had them so; and once cleared they were never up again. The same second now."""
    from freesail.world.stands import bulkheads_down

    w = _frigate()
    for order, says, down in (
        ("clear for action", "The bulkheads are down", True),
        ("secure from action", "The bulkheads are up", False),
    ):
        assert bulkheads_down(w.ship) is not down
        began = w.clock.tick
        assert w.submit(order).kind != "order.rejected"
        while bulkheads_down(w.ship) is not down and w.clock.tick < began + 1500:
            w.run(1)
        said = [e.tick for e in w.log if e.tick >= began and e.text.startswith(says)]
        assert said == [w.clock.tick] or said == [w.clock.tick - 1], (order, said, w.clock.tick)
        w.run(1400)
