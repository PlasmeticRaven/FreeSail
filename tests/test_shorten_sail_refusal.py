"""Package 90, the lead's nudges 263 and 264 (carried fault 137): `shorten sail` refused with canvas
still standing says what she stands under and names the order that serves.

When the gale's reduction has nothing of its own left to do (`storm.own_reduction_spent`, and no
line of its plan) and canvas still stands that its list does not reach, the refusal says what she
stands under, fore and aft with its reefs, and names one order (`storm.beyond_the_list`): a reef of
the largest sail with a band left, else the least sail taken in; never her storm staysails or her
head sails, which the list judges, nor a sail with work given on it already; only an order the
grammar takes for that sail alone. Before, the refusal listed the list's own lines and why each did
nothing: the lugger under her three lugs heeled forty-two degrees, the two schooners, the smack, the
cutter, the two tartanes, the frigate and the brig were refused naming nothing that stood
(docs/dev/TuningNotes.md, "the gale's refusal"). The gap was the trunk's, not the polacre's.

Each test enters by the door the behaviour is met at: a ship file loaded as the game loads it and
an order given as a player gives it, on the gale's road (seed 7, plain sail by the wind on the
starboard tack in 15 kn, half an hour and ten minutes trimmed, the wind raised to 35 kn, `reduce
sail` every five minutes till it is refused). The named order is given next and carried out, so
that no refusal names an order that is itself refused (the lead's nudge 264).
"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

import pytest
from rig_fixtures import polacre_probe_doc, write_ship

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world.ships import description_key

ROOT = Path(__file__).resolve().parents[1]
SHIP_FILES = sorted((ROOT / "data" / "ships").glob("*.yaml"))
REFUSED = "Order not carried out ('reduce sail'): Could not shorten sail: "
BEYOND = REFUSED + "nothing of its own is left to take in or reef, and she stands under "
NAMED = re.compile(r"; '([^']+)' (reefs it|takes it in)\.$")


def _in_the_gale(path: Path | str):
    """Her gale's road to the refusal: the world and the refusal (or None, never refused in
    fourteen)."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
        start_time=datetime(1805, 6, 1, 10, 0, 0),
    )
    world = make_world(7, str(path), scenario)
    for order in ("call all hands", "set plain sail", "brace sharp up on the starboard tack"):
        world.submit(order)
    world.run(1800)
    for i in range(600):
        if i % 120 == 0:
            world.submit("trim sails")
        world.tick()
    world.wind.follow(world.wind.base_direction, units.knots_to_ms(35.0))
    world.scenario.wind_speed_kn = 35.0
    world.run(60)
    for _ in range(14):
        result = world.submit("reduce sail")
        if result.kind == "order.rejected":
            return world, result.text
        world.run(300)
    return world, None


def _carried_out(world, order: str, most: int = 900) -> int:
    """Gives the order and runs her till no work is left on her sails: its seconds."""
    result = world.submit(order)
    assert result.kind != "order.rejected", result.text
    runner = world.ship.extra["evolutions"]
    for s in range(1, most + 1):
        world.tick()
        if not [i for i in runner.instances if i.subject_id in world.ship.sails]:
            return s
    raise AssertionError(f"'{order}' not done in {most} s")


def _sail_of(world, order: str):
    from freesail.orders.grammar import parse
    from freesail.orders.resolve import resolve
    from freesail.orders.vocabulary import load_vocabulary

    parsed = parse(world.ship, order, load_vocabulary())
    (sid,) = resolve(world.ship, parsed.object or "", parsed.side_word, parsed.verb).ids
    return world.ship.sails[sid]


def _named_serves(world, refusal: str) -> str:
    """The order the refusal names, given next and carried out: the sail it names reefed once more
    or taken in. Returns the order."""
    (order, does) = NAMED.search(refusal).groups()
    sail = _sail_of(world, order)
    reefs = sail.reefs
    _carried_out(world, order)
    if does == "reefs it":
        assert sail.reefs == reefs + 1 and sail.is_set, (order, sail.reefs)
    else:
        assert not sail.is_set, order
    return order


TARTANE_REFUSED = (
    BEYOND + "the mainsail, the topsail close reefed and the mizen; 'reef the mainsail' reefs it."
)


@pytest.mark.parametrize("name", ["tartane", "coastguard-tartane"])
def test_truth_7_741_7_742_each_tartane_is_told_what_stands_and_the_reef_that_serves(name):
    """Truths 7-741 (the tartane) and 7-742 (the coastguard tartane): in 35 knots her gale's
    reduction reefs her topsail and hauls down her jib, and the next `reduce sail` is refused. The
    refusal says she stands under her great lateen, her topsail close reefed and her mizen, and
    names `reef the mainsail`; given next, it reefs her great lateen (measured, 336 to 419 s, her
    heel 18.2 to 16.6 degrees). Given again at once, while that reef is in hand, the refusal does
    not name it again, but the next: `reef the mizen`. Before: "Could not shorten sail: 'reef the
    topsails, one reef': The main topsail is already close reefed (1 reef in)." and nothing named
    of her two lateens."""
    world, refused = _in_the_gale(ROOT / "data" / "ships" / f"{name}.yaml")
    assert refused == TARTANE_REFUSED
    assert world.submit("reef the mainsail").kind != "order.rejected"
    again = world.submit("reduce sail")
    assert again.kind == "order.rejected" and again.text.endswith("'reef the mizen' reefs it."), (
        again.text
    )
    runner = world.ship.extra["evolutions"]
    for _ in range(900):
        world.tick()
        if not [i for i in runner.instances if i.subject_id in world.ship.sails]:
            break
    assert world.ship.sails["main.lateen"].reefs == 1
    after = world.submit("reduce sail").text
    assert after == (
        BEYOND + "the mainsail close reefed, the topsail close reefed and the mizen; 'reef the "
        "mizen' reefs it."
    ), after
    assert _named_serves(world, after) == "reef the mizen"


def test_truth_7_743_the_polacre_probe_under_her_fore_lateen_is_told_it_stands(tmp_path):
    """Truth 7-743: the polacre probe (`rig_fixtures.polacre_probe_doc`, a brig rigged as a
    polacre), her lateens not dipping, so that the gale's lateen reduction (nudge 182) does not
    reach them, as on the polacre's stage where the reader met it: in 35 knots her reefs taken,
    `reduce sail` is refused, and says that she stands under her fore lateen (the foresail), her
    mainsail and main topsail close reefed and her mizen, with her storm staysails, and names `take
    in the mizen`, no head sail of hers (the list's to judge, package 125, D); given next, it is
    carried out.
    Before, the refusal named nothing that stood: "Could not shorten sail: 'take in the
    topgallants': The main topgallant is already furled; 'reef the topsails, one reef': ..."."""
    path = write_ship(polacre_probe_doc(), tmp_path, "polacre")
    world, refused = _in_the_gale(path)
    assert refused == (
        BEYOND
        + "the fore storm staysail, the foresail, the main storm staysail, the mainsail close "
        "reefed, the main topsail close reefed and the mizen; 'take in the mizen' takes it in."
    ), refused
    assert _named_serves(world, refused) == "take in the mizen"
    assert world.ship.sails["fore.lateen"].is_set


@pytest.mark.parametrize("path", SHIP_FILES, ids=[p.stem for p in SHIP_FILES])
def test_on_every_file_the_refusal_says_what_stands_and_its_order_is_carried_out(path):
    """Every committed file on the gale's road (the polacre's two among them once they are on the
    trunk): where `reduce sail` is refused with canvas standing, the refusal says what she stands
    under; where it names an order, that order given next is taken and carried out, the sail
    reefed once more or taken in, and the refusal after it names no sail with work in hand."""
    world, refused = _in_the_gale(path)
    if refused is None:
        return  # her own reduction reaches her canvas through fourteen (the bilander)
    standing = [sl for sl in world.ship.sails.values() if sl.is_set]
    if not standing:
        assert refused == REFUSED + "there is nothing in this ship it applies to.", refused
        return
    assert refused.startswith(REFUSED), refused
    if not refused.startswith(BEYOND):
        # a whole lateen her last sail, named with its order (nudge 182), or a sail going up
        assert "'take in the" in refused or "already" in refused, refused
        return
    if NAMED.search(refused):
        _named_serves(world, refused)


def test_a_description_is_read_alike_with_a_hyphen_or_a_space():
    """The lead's nudge 263: "polacre ship" was no description where her file has "polacre-ship";
    a hyphen and a space are read alike, in the words and in the tables (`description_key`)."""
    assert description_key("brig sloop") == description_key("brig-sloop") == "brig-sloop"
    assert description_key("a brig sloop") == "brig-sloop"
    assert description_key("the frigate") == "frigate"


POLACRE_REFUSED = (
    BEYOND + "the mainsail, the main topsail close reefed and the mizen topsail; 'reef the "
    "mainsail' reefs it."
)


@pytest.mark.parametrize("name", ["polacre", "polacre-of-war"])
def test_truth_7_744_7_745_each_polacre_is_told_what_stands_once_her_lateens_are_in(name):
    """Truths 7-744 (the trader) and 7-745 (the polacre of war), her own two files: in 35 knots the
    gale's reduction reefs her main topsail close and takes in her fore lateen and then her mizen
    (nudge 182), and the ninth `reduce sail` is refused. The refusal says she stands under her
    mainsail, her main topsail close reefed and her mizen topsail, and names `reef the mainsail`;
    given next, it reefs her main course (measured, 348 and 350 s), and the refusal after it names
    `take in the mizen topsail`. On the polacre's stage, without the gale's lateen rule, the
    reader's fifth was refused with her 141 square metre fore lateen standing and nothing named
    (the lead's nudge 263)."""
    world, refused = _in_the_gale(ROOT / "data" / "ships" / f"{name}.yaml")
    assert refused == POLACRE_REFUSED, refused
    assert not world.ship.sails["fore.lateen"].is_set
    assert _named_serves(world, refused) == "reef the mainsail"
    world.run(120)
    after = world.submit("reduce sail").text
    assert after == (
        BEYOND + "the mainsail close reefed, the main topsail close reefed and the mizen topsail; "
        "'take in the mizen topsail' takes it in."
    ), after
    assert _named_serves(world, after) == "take in the mizen topsail"
