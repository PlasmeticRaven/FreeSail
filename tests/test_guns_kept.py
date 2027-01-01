"""At quarters with `guns before sail`, sail work goes short because its hands are kept at the guns.
The log said "there are no more on deck", and of the 36-gun frigate's wear, which her 28 trimmers
cannot bring by the wind in the fifteen minutes it is given, only that she would not come to. It
says now where her hands are and the order that gives them to the sails, and that order does; the
rule itself, her bill and the fifteen minutes are as they were (the owner's V-g82; the ships
session, 1 January 2027)."""

from __future__ import annotations

from tests.test_known_truths import FRIGATE, _guns_ready, close_hauled_on_starboard

CURE = "'sail before guns' gives them to the sails."


def _worn(priority: str | None) -> list:
    """The frigate close hauled on the starboard tack, WNW and a little over, worn: cleared, or at
    quarters with her guns run out under the priority ordered. What was said from the order on."""
    w = close_hauled_on_starboard(FRIGATE, heading=287.5)
    if priority is not None:
        _guns_ready(w)
        w.run(40)
        w.submit("run out the guns")
        w.submit(priority)
        w.run(120)
    t0 = w.clock.tick
    assert w.submit("wear ship").kind == "order.accepted"
    w.run(1000)
    return [e for e in w.log if e.tick > t0]


def _of(said: list, kind: str) -> list[str]:
    return [e.text for e in said if e.kind == kind]


def test_a_wear_short_of_hands_kept_at_the_guns_says_where_they_are_and_what_frees_them():
    said = _worn("guns before sail")
    assert _of(said, "evolution.short_handed") == [
        f"Only 28 hands to wear ship; the rest are at the guns: {CURE}"
    ]
    failed = _of(said, "evolution.failed")
    assert len(failed) == 1 and failed[0].startswith("Could not wear: she came round but would not")
    assert failed[0].endswith(f"Her hands are at the guns: {CURE}")
    assert not _of(said, "ship.wore") and not _of(said, "quarters.robbed")


def test_with_sail_before_guns_or_cleared_she_wears_and_neither_is_said():
    for priority in ("sail before guns", None):
        said = _worn(priority)
        assert _of(said, "ship.wore") and not _of(said, "evolution.failed"), priority
        assert not [e.text for e in said if CURE in e.text], priority


def test_the_order_the_line_names_brings_her_round():
    """The failed wear, `sail before guns` as the line has it, and the wear ordered again: the guns
    lend the watch's hands and she comes by the wind, in less than the fifteen minutes."""
    w = close_hauled_on_starboard(FRIGATE, heading=287.5)
    _guns_ready(w)
    w.run(40)
    w.submit("run out the guns")
    w.submit("guns before sail")
    w.run(120)
    w.submit("wear ship")
    w.run(1000)
    assert [e for e in w.log if e.kind == "evolution.failed"]
    w.submit("sail before guns")
    t0 = w.clock.tick
    w.submit("brace sharp up")
    w.run(300)
    assert w.submit("wear ship").kind == "order.accepted"
    w.run(900)
    after = [e for e in w.log if e.tick > t0]
    assert _of(after, "quarters.robbed") and not _of(after, "evolution.failed")
    assert _of(after, "ship.wore"), [e.text for e in after][-12:]
