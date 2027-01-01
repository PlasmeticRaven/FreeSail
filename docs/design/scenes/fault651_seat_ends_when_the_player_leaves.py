"""Carried fault 651, the scene as package 151 found it (1 January 2027). NOT a test of the
suite (it lies outside `tests/` on purpose and is collected by nothing): run it by hand,

    PYTHONPATH=. python -m pytest -p no:cacheprovider -q -s \
        docs/design/scenes/fault651_seat_ends_when_the_player_leaves.py

A director's seat held on the player's own ship by the order `seat:`, a scripted station seated
under it and admitted by the one rule (`seats.taken`). The captain goes down into her launch
and pulls off; nothing founders. AS FOUND: at the next minute the seat is gone from
`director_seats`, the director's log says "The seat ends: ... its station was released.", and
the station is not released: it is sampled on aboard the ship under no seat and no budget.
The asserts below say what should hold, and fail as the trunk stands.

By reading: `seats.holder_of_seat` looks for the holder of a seat on the player's own ship in
`world.agents`, and the seats' minute is kept for the hull followed (`World._second` ->
`crews.enforce_budgets(self)`); with the captain in her launch that hull is the launch.
"""

from __future__ import annotations

from freesail.agents.agent import officer
from freesail.world import orders as WO
from freesail.world import seats as S
from tests.test_boat_command import Bid
from tests.test_crews import hove_to_world
from tests.test_director import SEATED, granted, log_texts

KEY = "own/officer of the watch"


def test_a_seat_on_the_players_own_ship_is_kept_when_the_player_leaves_her(tmp_path):
    w = granted(hove_to_world(), tmp_path)
    e = w.world_order(f"seat: {SEATED} as officer for 500 samples")
    assert e.data["result"] == "done", e.text
    model = Bid(w, w.first_hull, officer)
    model.h.model_name = SEATED
    seat, again = S.taken(w, KEY, 0)
    assert seat is not None and not again
    w.run(80 - w.clock.tick)
    for words in ("go to the boat", "out oars", "give way", "steer north"):
        assert w.submit(words).kind != "order.rejected", words
    seen = []
    for _ in range(5):
        w.run(60)
        seen.append((w.clock.tick, list(WO.director_seats(w)), model.h.agent.samples))
    print(seen, [t for t in log_texts(w) if t.startswith("The seat")])
    assert not model.h.agent.released  # the station is held still, and sampled
    assert KEY in WO.director_seats(w), seen  # so its seat, and its budget, are kept
    assert not [t for t in log_texts(w) if t.startswith("The seat ends")]
