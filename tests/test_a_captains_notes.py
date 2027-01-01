"""What a seated captain met on a passage of the owner's, Christmas Eve 1805 by the game (carried
faults 384 and 386): a refusal says what is so, and names the order that serves."""

from __future__ import annotations

import pytest

from freesail.api.session import make_world


def _said(w, line: str) -> str:
    return str(w.submit(line).text)


@pytest.mark.parametrize(
    "ship, sail",
    [
        ("cutter", "mainsail"),
        ("frigate-36", "fore topsail"),
        ("lugger", "foresail"),
        ("tartane", "mainsail"),
    ],
)
def test_a_reef_asked_of_a_furled_sail_names_the_order_that_sets_it_reefed(ship, sail):
    """`reef the mainsail`, furled, was refused with "it must be set to be reefed" and no more,
    where `set the mainsail, one reef` serves. The order it names is taken."""
    w = make_world(7, f"data/ships/{ship}.yaml")
    w.run(60)
    said = _said(w, f"reef the {sail}")
    assert "is furled; it must be set to be reefed: 'set the" in said, said
    order = said.split("'set the", 1)[1].split("'", 1)[0]
    e = w.submit(f"set the{order}")
    assert e.kind != "order.rejected", e.text
    w.run(1800)
    found = [s for s in w.ship.sails.values() if s.is_set and s.reefs == 1]
    assert len(found) == 1


def test_a_word_to_one_who_has_no_station_is_refused_in_words_that_are_so():
    """`say to Mr <name>` of a man on the same deck was answered "'say' is said to an agent's
    station, and names one: ask the watcher how the sails are drawing"."""
    w = make_world(7, "data/ships/cutter.yaml")
    w.run(60)
    for line in ("say to the boatswain good morning", "say to the boatswain, good morning"):
        said = _said(w, line)
        assert "The boatswain has no station here" in said and "'say <words>' alone" in said, said
        assert "watcher" not in said
    said = _said(w, "say to Mr Smith good morning")
    assert "Nobody aboard is known by the words 'mr smith good morning'" in said, said
    boatswain = w.people.find("boatswain")
    said = _said(w, f"say to {boatswain.name} good morning")
    assert f"{boatswain.name} has no station here" in said, said
    # one who has a station is spoken to by it, by his name and by his calling, as he was
    for line in ("say to the mate good morning", "say to the lookout good morning"):
        assert w.submit(line).kind != "order.rejected", line


def test_a_visitor_who_has_no_station_is_not_said_to_be_nobody_aboard():
    """The owner's `say to Mr Murray Welcome aboard...`, of a visitor on the quarterdeck. The
    refusal was that he had no station here; since package 153 (fault 323) the word reaches him."""
    from freesail.world import movement
    from tests.test_between_hulls import _brig_alongside

    w, _boat, brig = _brig_alongside()
    mate = next(p for p in brig.people.people if p.role != "captain" and p.surname)
    movement.put_aboard(w, mate, w.own, "quarterdeck")
    said = _said(w, f"say to Mr {mate.surname} welcome aboard")
    assert "Nobody aboard" not in said and "no station here" not in said, said
    assert f"to {mate.name}" in said and said.endswith("welcome aboard"), said
