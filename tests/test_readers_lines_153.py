"""Package 153: the small lines its readers left beside their passes (VERDICT-83 and the play
reader's of the second bundle): a captain paused when the orders changed, a word to the master of
another sail, a voyage told under false colours, and a Dutch ship after June 1806."""

from __future__ import annotations

from datetime import datetime

import pytest

from freesail.orders import signals
from freesail.world import hail
from tests.test_knowledge import world_at
from tests.test_small_things_153 import _crewed, _her_captain_seated, _ordered
from tests.test_who_hears_153 import _ships


def test_a_captain_paused_when_the_orders_changed_has_them_when_resumed():
    w, b = _crewed()
    h = _her_captain_seated(b.crew)
    w.run(61)
    h.pause("the owner's word")
    said = _ordered(w, 'ship "X": intent the hour has come, bear up at once')
    assert "it is put to" not in said  # nobody has it yet
    w.run(30)
    assert h.agent.word == "Your orders are changed: the hour has come, bear up at once."
    h.resume()
    w.run(5)
    assert not h.agent.word


@pytest.mark.parametrize("who", ("master", "captain", "commander"))
def test_a_word_to_the_master_of_another_sail_is_a_hail(who):
    w, _x = _ships()
    ours = len(w.log)
    said = w.submit(f"say to the {who} of the brig: where bound?")
    assert said.kind.startswith("hail") or "For " in said.text, (said.kind, said.text)
    assert not [e for e in w.log[ours:] if "the master" in e.text and "Order" not in e.text]


@pytest.mark.parametrize(
    "line",
    [
        "say to the master: the brig has tacked",
        "say to the master of the ship: well done",
        "say to the master of arms: well done",
    ],
)
def test_a_word_to_one_of_our_own_is_none(line):
    w, _x = _ships()
    m = signals._SAY_TO.match(line)
    assert signals.hail_parts(w.ship, m) is None


@pytest.mark.parametrize(
    ("goal", "shown", "says"),
    [
        ("bound for Brest", "britain", "bound for Plymouth"),
        ("trading Falmouth to Brest", "britain", "bound for Plymouth"),
        ("bound for Brest", "france", "bound for Brest"),
        ("bound for Lisbon", "britain", "bound for Lisbon"),
        ("cruising off the Lizard", "britain", "cruising off the Lizard"),
    ],
)
def test_a_liar_is_bound_for_no_port_of_an_enemy_of_the_colours_shown(goal, shown, says):
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5})
    ports = ["Falmouth", "Plymouth", "Guernsey"]
    assert hail._no_enemys_port(w, goal, shown, ports, "Falmouth") == says


@pytest.mark.parametrize(
    ("date", "says"),
    [((1806, 6, 4), "The Batavian Republic's"), ((1806, 6, 10), "The King of Holland's")],
)
def test_a_dutch_man_of_war_is_her_kings_from_june_1806(date, says):
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5}, start=datetime(*date, 10, 0))
    e = w.world_order(
        'ship: a corvette "X" of the Batavian Republic at 49 33 N 5 30 W, bound for Falmouth', "t"
    )
    assert e.data["result"] == "done", e.text
    assert hail.answer_by_table(w, w.vessels.find("X"), "what ship is that?").startswith(says)


def test_her_answer_to_a_hail_under_false_colours_is_by_that_rule():
    """A French trader for Brest, as she answers under British colours and under her own."""
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5})
    e = w.world_order('ship: a merchant brig "X" of France at 49 33 N 5 30 W, bound for Brest', "t")
    assert e.data["result"] == "done", e.text
    x = w.vessels.find("X")
    lie = hail._fills(w, x, "privateer", "britain", True, None)
    true = hail._fills(w, x, "merchant", "france", False, None)
    assert "Brest" not in lie["voyage"] + lie["voyage_short"] and lie["voyage_short"]
    assert true["voyage_short"] == "For Brest"
