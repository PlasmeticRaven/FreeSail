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

import math
import re
from datetime import datetime
from pathlib import Path

import pytest
from rig_fixtures import polacre_probe_doc, write_ship

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.evolutions import scripts
from freesail.orders import storm
from freesail.ship.parts import LineState, SailState
from freesail.world.ships import description_key

ROOT = Path(__file__).resolve().parents[1]
SHIP_FILES = sorted((ROOT / "data" / "ships").glob("*.yaml"))
REFUSED = "Order not carried out ('reduce sail'): Could not shorten sail: "
BEYOND = REFUSED + "nothing of its own is left to take in or reef, and she stands under "
NAMED = re.compile(r"; '([^']+)' (reefs it|takes it in)\.$")
SCUD = "; 'scud' runs her before the wind"
NOTHING_SET = REFUSED + "she has no sail set" + SCUD + "."


def _under_plain_sail(path: Path | str, seed: int = 7, gusts: float = 0.0, tack: str = "starboard"):
    """Her plain sail by the wind on the starboard tack, or the other, in 15 knots, forty minutes,
    trimmed; the wind steady, or in gusts (0.3 is a scenario's own)."""
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=gusts,
        variability=gusts,
        ship_heading_deg=292.5 if tack == "starboard" else 67.5,
        ship_speed_kn=5.0,
        start_time=datetime(1805, 6, 1, 10, 0, 0),
    )
    world = make_world(seed, str(path), scenario)
    for order in ("call all hands", "set plain sail", f"brace sharp up on the {tack} tack"):
        world.submit(order)
    world.run(1800)
    for i in range(600):
        if i % 120 == 0:
            world.submit("trim sails")
        world.tick()
    return world


def _blow(world, kn: float) -> None:
    world.wind.follow(world.wind.base_direction, units.knots_to_ms(kn))
    world.scenario.wind_speed_kn = kn
    world.run(60)


def _in_the_gale(path: Path | str, kn: float = 35.0):
    """Her gale's road to the refusal: the world and the refusal (or None, never refused in
    fourteen)."""
    world = _under_plain_sail(path)
    _blow(world, kn)
    for _ in range(14):
        result = world.submit("reduce sail")
        if result.kind == "order.rejected":
            return world, result.text
        world.run(300)
        _till_her_lateens_are_shifted(world)
    return world, None


def _till_her_lateens_are_shifted(world, most: int = 4500) -> None:
    """A ship of whole lateens shortens sail by shifting them for her small ones, one at a time and
    twenty minutes to each (package 90, A8): run on till none is being shifted, and the road goes on
    from what she stands under then."""
    runner = world.ship.extra["evolutions"]
    for _ in range(most):
        if not [
            i
            for i in runner.instances
            if i.evo.id == "shift_sail" and scripts.is_whole_lateen(world.ship.sails[i.subject_id])
        ]:
            return
        world.tick()
    raise AssertionError(f"her lateens not shifted in {most} s")


def _under_her_last_lateen(path: Path | str, kn: float = 35.0):
    """A ship of whole lateens in a gale with her main lateen and her mizen taken in by name, and
    what `reduce sail` answers at her last. Its own road there led so until it shifted her small
    ones first (package 90, A8)."""
    world = _under_plain_sail(path)
    _blow(world, kn)
    for order in ("take in the mainsail", "take in the mizen"):
        assert world.submit(order).kind == "order.accepted"
        world.run(300)
    return world, world.submit("reduce sail").text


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


def _named_serves(world, refusal: str, most: int = 900) -> str:
    """The order the refusal names, given next and carried out: the sail it names reefed once more
    or taken in. Returns the order."""
    (order, does) = NAMED.search(refusal).groups()
    sail = _sail_of(world, order)
    reefs = sail.reefs
    _carried_out(world, order, most)
    if does == "reefs it":
        parted = any(ln.state is LineState.PARTED for ln in world.ship.sheets_of(sail))
        assert sail.reefs == reefs + 1 and (sail.is_set or parted), (order, sail.reefs)
    else:
        assert not sail.is_set, order
    return order


TARTANE_REFUSED = (
    BEYOND + "the mainsail and the topsail close reefed; 'reef the mainsail' reefs it."
)


@pytest.mark.parametrize("name", ["tartane", "coastguard-tartane"])
def test_truth_7_741_7_742_each_tartane_is_told_what_stands_and_the_reef_that_serves(name):
    """Truths 7-741 (the tartane) and 7-742 (the coastguard tartane): in 35 knots her gale's
    reduction takes in her mizen, reefs her topsail and hauls down her jib, and the next `reduce
    sail` is refused. The refusal says she stands under her great lateen and her topsail close
    reefed, and names `reef the mainsail`; given next, it reefs her great lateen (measured, 342 to
    412 s). Given again at once, while that reef is in hand, the refusal does not name it again:
    the trader is told the next, `take in the topsail`, and the coastguard, whose hands have begun
    on it, that the work is in hand. Before: "Could not shorten sail: 'reef the topsails, one
    reef': The main topsail is already close reefed (1 reef in)." and nothing named of her two
    lateens. Her mizen stood till after the great lateen's reef, and was named to be reefed then,
    until it was seen to bring her up aback in gusts (the test of the tartanes' jib)."""
    world, refused = _in_the_gale(ROOT / "data" / "ships" / f"{name}.yaml")
    assert refused == TARTANE_REFUSED
    assert world.submit("reef the mainsail").kind != "order.rejected"
    again = world.submit("reduce sail")
    assert again.kind == "order.rejected" and "'reef the mainsail'" not in again.text, again.text
    assert again.text.endswith(("'take in the topsail' takes it in.", "the topsail is in hand.")), (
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
        BEYOND + "the mainsail close reefed and the topsail close reefed; 'take in the topsail' "
        "takes it in."
    ), after
    assert _named_serves(world, after) == "take in the topsail"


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
    if not [sl for sl in world.ship.sails.values() if sl.is_set]:
        # old: "there is nothing in this ship it applies to." (nudge 303)
        assert refused == NOTHING_SET, refused
        return
    assert refused.startswith(BEYOND) or " is the last sail she has set" in refused, refused
    if NAMED.search(refused):
        _named_serves(world, refused)


def test_a_description_is_read_alike_with_a_hyphen_or_a_space():
    """The lead's nudge 263: "polacre ship" was no description where her file has "polacre-ship";
    a hyphen and a space are read alike, in the words and in the tables (`description_key`)."""
    assert description_key("brig sloop") == description_key("brig-sloop") == "brig-sloop"
    assert description_key("a brig sloop") == "brig-sloop"
    assert description_key("the frigate") == "frigate"


POLACRE_REFUSED = (
    BEYOND + "the foresail, the mainsail, the main topsail close reefed and the mizen topsail; "
    "'reef the foresail' reefs it."
)


@pytest.mark.parametrize("name", ["polacre", "polacre-of-war"])
def test_truth_7_744_7_745_each_polacre_is_told_what_stands_once_her_mizen_lateen_is_in(name):
    """Truths 7-744 (the trader) and 7-745 (the polacre of war), her own two files: in 35 knots the
    gale's reduction hauls down her jib, reefs her main topsail close and takes in her mizen lateen
    (the lead's nudges 182 and 307), and the next `reduce sail` is refused. The refusal says she
    stands under her foresail, her mainsail, her main topsail close reefed and her mizen topsail,
    and names `reef the foresail`, then `reef the mainsail`, then her sails abaft it taken in, the
    least first, her foresail left last; given next, each serves, and she never goes astern. Old:
    her fore lateen came in first, and she lay 46 to 53 degrees off going astern one to two knots
    with nothing said, and in 30 knots `scud` left her so. On the polacre's stage, without the
    gale's lateen rule, the reader's fifth was refused with her 141 square metre fore lateen
    standing and nothing named (the lead's nudge 263)."""
    world, refused = _in_the_gale(ROOT / "data" / "ships" / f"{name}.yaml")
    assert refused == POLACRE_REFUSED, refused
    assert not world.ship.sails["mizzen.lateen"].is_set
    for order in (
        "reef the foresail",
        "reef the mainsail",
        "take in the mizen topsail",
        "take in the mainsail",
        "take in the main topsail",
    ):
        assert _named_serves(world, refused) == order
        world.run(300)
        assert world.ship.dyn.u > 0.0, order
        refused = world.submit("reduce sail").text
    assert " the fore lateen is the last sail she has set" in refused, refused
    assert SCUD + " under the fore lateen; 'take in the fore lateen' takes it in." in refused


# The words' hash read by its own independent reader (b9e0762d; the lead's nudges 285 to 287): the
# refusal counts canvas aloft that is not set, never names an order already in hand, keeps the sail
# a ship hove to lies by, and its lines asked for alone never refuse. Each case built as the
# reader's probe built it, on the brig, the cutter or the xebec's shape, by the order a player
# gives.

BRIG = ROOT / "data" / "ships" / "brig.yaml"
CUTTER = ROOT / "data" / "ships" / "cutter.yaml"
# What the trunk's `shorten sail` says of the brig under her topsails close reefed, her topgallants
# loosed, sheeted home or goose-winged: its list clews up both (the lead's nudge 287: pinned to what
# the trunk does today)
TOPGALLANTS_CLEWED_UP = (
    "Shorten sail: Hands to the fore topgallant clewlines and buntlines. Hands to the main "
    "topgallant clewlines and buntlines."
)


def _brig_by_the_wind(kn: float = 15.0):
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=kn,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    return make_world(7, str(BRIG), scenario)


@pytest.mark.parametrize("state", ["LOOSED", "SHEETED", "GOOSE_WINGED"])
def test_reader_1_canvas_aloft_not_set_is_work_left_for_shorten_sail(state):
    """The reader's finding 1, a must (the lead's nudge 287): a sail loosed, sheeted home or
    goose-winged is canvas aloft and work left, in `own_reduction_spent` and `beyond_the_list`
    alike (`storm.standing`). The brig under her topsails close reefed, her courses furled and her
    topgallants so: `shorten sail` clews both up, as the trunk does. On the words' hash it was
    refused, "nothing of its own is left to take in or reef, and she stands under the fore topsail
    close reefed and the main topsail close reefed; 'take in the fore topsail' takes it in.", her
    topgallants counted as nothing. A sheet parted in a blow leaves its sail loosed."""
    world = _brig_by_the_wind()
    ship = world.ship
    for sail in ship.sails.values():
        if sail.state is not SailState.UNBENT:
            sail.state = SailState.FURLED
    for sid in ("fore.topsail", "main.topsail"):
        ship.sails[sid].state = SailState.SET
        ship.sails[sid].reefs = ship.sails[sid].reef_bands
    for sid in ("fore.topgallant", "main.topgallant"):
        ship.sails[sid].state = getattr(SailState, state)
    result = world.submit("shorten sail")
    assert result.kind == "evolution.started", result.text
    assert result.text.startswith(TOPGALLANTS_CLEWED_UP), result.text


def test_reader_1_a_goose_winged_topsail_is_said_to_stand_and_its_order_is_carried_out():
    """The reader's finding 1, its second case: the brig's main topsail close reefed and goose-
    winged by the game's own order, and her spanker close reefed, all else furled. The refusal says
    the topsail stands, as it is (`storm.STATE_WORDS`), and names its taking in, which given next is
    carried out. On the words' hash she was told she stood "under the spanker close reefed alone,
    her last sail; 'take in the spanker' takes it in.", the topsail half drawing still."""
    world = _brig_by_the_wind(20.0)
    ship = world.ship
    for sail in ship.sails.values():
        if sail.state is not SailState.UNBENT:
            sail.state = SailState.FURLED
    ship.sails["main.topsail"].state = SailState.SET
    ship.sails["main.topsail"].reefs = 3
    assert world.submit("goose wing the main topsail").kind == "order.accepted"
    world.run(200)
    assert ship.sails["main.topsail"].state is SailState.GOOSE_WINGED
    ship.sails["main.spanker"].state = SailState.SET
    ship.sails["main.spanker"].reefs = 3
    refused = world.submit("shorten sail").text
    assert refused == (
        "Order not carried out ('shorten sail'): Could not shorten sail: nothing of its own is "
        "left to take in or reef, and she stands under the spanker close reefed and the main "
        "topsail close reefed and goose-winged; 'take in the main topsail' takes it in."
    ), refused
    _carried_out(world, "take in the main topsail")
    assert ship.sails["main.topsail"].state not in (SailState.SET, SailState.GOOSE_WINGED)


def test_reader_2_an_order_in_hand_is_never_the_order_named():
    """The reader's finding 2 (the lead's nudge 287): an order already in hand is never the order
    named, on every road. The cutter under her mainsail alone with `take in the mainsail` given: the
    refusal says the work given on it is in hand. On the words' hash it named "'take in the
    mainsail' takes it in" again, the order in hand; so with a xebec's last lateen."""
    world = make_world(7, str(CUTTER), Scenario(wind_from_deg=0.0, wind_speed_kn=15.0))
    ship = world.ship
    for sail in ship.sails.values():
        if sail.state is not SailState.UNBENT:
            sail.state = SailState.FURLED
    ship.sails["main.sail"].state = SailState.SET
    assert world.submit("take in the mainsail").kind == "order.accepted"
    world.tick()
    refused = world.submit("shorten sail").text
    assert refused == (
        "Order not carried out ('shorten sail'): Could not shorten sail: nothing of its own is "
        "left to take in or reef, and she stands under the mainsail alone, her last sail; the work "
        "given on it is in hand."
    ), refused


def _xebec_shape_in(tmp_path, kn: float):
    from tests.test_lateen_gale import xebec_shape_doc

    path = write_ship(xebec_shape_doc(), tmp_path, "xebec-shape")
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=kn,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=67.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, str(path), scenario)
    for order in ("call all hands", "set plain sail"):
        world.submit(order)
    for i in range(600):
        if i == 300:
            world.submit("trim sails")
        world.tick()
    return world


def test_reader_2_reduce_sail_given_again_chooses_the_next_lateen(tmp_path):
    """The reader's finding 2: a repeated `reduce sail` chooses the next sail. The xebec's shape
    under her three lateens in 30 kn, `reduce sail` three times in three ticks: her main lateen,
    then her mizen, each brailed up; the third is refused, the work on those two in hand and her
    fore left her last sail (the lead's nudge 307; old, her fore came in second). On the words' hash
    each named her main lateen again ("'Take in the mainsail' will follow the same work, which the
    hands are still at") and the next was never chosen."""
    world = _xebec_shape_in(tmp_path, 30.0)
    n0 = len(world.log.all())
    assert world.submit("reduce sail").kind == "order.accepted"
    assert world.submit("reduce sail").kind == "order.accepted"
    world.run(3)
    refused = world.submit("reduce sail").text
    assert refused == (
        REFUSED + "nothing of its own is left to take in or reef, and she stands under the "
        "foresail, the mainsail and the mizen; the work given on the mainsail and the mizen is in "
        "hand, and leaves the foresail her last sail."
    ), refused
    started = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.started"]
    assert started == ["Hands to the mainsail brails.", "Hands to the mizen brails."], started


def test_reader_5_her_lines_asked_alone_never_refuse(tmp_path):
    """The reader's finding 5 (the lead's nudge 287): `shorten_sail_lines` and the plan asked with
    `refuse` false never raise. The xebec's shape under her mizen lateen alone: no lines, and the
    order itself refused in her last lateen's words, as before. On the words' hash both raised the
    last lateen's refusal."""
    from freesail.orders import storm

    world = _xebec_shape_in(tmp_path, 15.0)
    ship = world.ship
    for sid in ("fore.lateen", "main.lateen"):
        ship.sails[sid].state = SailState.FURLED
    assert storm.shorten_sail_lines(ship, 30.0) == []
    assert storm.shortening_plan(ship, 30.0, refuse=False) == ([], [])
    refused = world.submit("shorten sail").text
    assert refused.endswith(
        "the mizzen lateen is the last sail she has set, and 'shorten sail' leaves it on her; "
        "'take in the mizzen lateen' takes it in."
    ), refused


def _told_as_she_lies(world, text: str) -> bool:
    """Whether the refusal says she lies to, read against her head and her way as they are now and
    not against the heave-to's record (the lead's nudge 351): "lies to by" and "her head up" only
    with her head four to seven points off and hardly a knot and a half of way on her; "out of her
    lie" only where it is not so, with a tenth of slack."""
    ship = world.ship
    off, way = _off_and_way(world)
    drift = units.ms_to_knots(math.hypot(ship.dyn.u, ship.dyn.v))
    lies = "lies to by" in text or "her head up" in text
    assert lies != ("out of her lie" in text), text
    if lies:
        assert 42.0 <= off <= 82.0 and abs(way) <= 1.65, (off, way, text)
    else:
        banded = ship.extra["hove_to"].get("band")
        far, way = (65.0, drift) if banded else (81.0, abs(way))
        assert not (46.0 <= off <= far - 1.0 and way <= 1.45), (off, way, text)
    return lies


def _orders_that_serve(text: str) -> list[str]:
    """The orders an "out of her lie" refusal names, in turn."""
    return re.findall(r"'([^']+)'", text.partition(": out of her lie; ")[2])


def _given_they_serve(world, orders: list[str]) -> None:
    """The orders given one after the other, and after a quarter of an hour she stands on: more
    than a knot and a half ahead, five minutes together."""
    assert orders
    for order in orders:
        assert world.submit(order).kind == "order.accepted", order
    world.run(900)
    ways = []
    for _ in range(300):
        world.tick()
        ways.append(_off_and_way(world)[1])
    assert sum(ways) / len(ways) > 1.5, (orders, _off_and_way(world))


def test_reader_3_hove_to_the_sail_she_lies_by_is_kept_and_said():
    """The reader's finding 3 (the lead's nudge 287): hove to, the sail she lies by is kept, as the
    docstring says, and the refusal never names the order that would end her heave-to unsaid
    (`storm.lies_by`). The brig hove to and the wind come on to 20 knots: she lies to by her main
    topsail, aback, and says so. On the gale's road, then `heave to`, she falls off eight points
    and forereaches at three knots: she is told that, and `fill away`, given next, serves (the
    lead's nudge 351: "she lies to by the main topsail" was said there, and `take in the fore
    topsail`, which had her fall further off). On the words' hash it named "'take in the main
    topsail' takes it in", and given next it took her out of her heave-to."""
    world = _under_plain_sail(BRIG)
    assert world.submit("heave to").kind == "order.accepted"
    world.run(1200)
    _blow(world, 20.0)
    lying = []
    for _ in range(12):
        said = world.submit("reduce sail").text
        if "lies to by" in said:
            assert _told_as_she_lies(world, said) and "; she lies to by the main topsail" in said
            lying.append(said.rpartition("; ")[2])
            if NAMED.search(said) is None:
                break
            _carried_out(world, NAMED.search(said).group(1))
        world.run(400)
    assert lying[0] == "'take in the fore topsail' takes it in.", lying
    assert said.endswith(", which it leaves on her; she lies to by the main topsail."), said
    assert "hove_to" in world.ship.extra and world.ship.sails["main.topsail"].is_set
    world, _refused = _in_the_gale(BRIG)
    assert world.submit("heave to").kind == "order.accepted"
    world.run(900)
    assert "hove_to" in world.ship.extra
    first = world.submit("reduce sail").text
    assert not _told_as_she_lies(world, first), first
    assert "she has fallen off, her head eight points from the wind" in first, first
    assert _orders_that_serve(first) == ["fill away"], first
    _given_they_serve(world, ["fill away"])


@pytest.mark.parametrize(
    ("name", "kn", "seed", "gusts", "orders"),
    [
        ("lugger", 20.0, 7, 0.0, ["take in the mizen"]),
        ("lugger", 35.0, 1, 0.3, ["take in the mizen"]),
        ("cutter", 30.0, 1, 0.3, ["fill away"]),
        ("cutter", 40.0, 7, 0.0, ["take in the mainsail", "fill away"]),
        ("hermaphrodite-brig", 40.0, 1, 0.3, ["take in the mainsail", "fill away"]),
        ("coastguard-tartane", 35.0, 7, 0.0, ["fill away"]),
        ("tartane", 45.0, 2, 0.3, ["take in the mizen", "take in the mainsail"]),
        ("polacre", 35.0, 7, 0.0, ["fill away"]),
        ("polacre-of-war", 45.0, 7, 0.0, ["take in the mizen", "fill away"]),
        (
            "frigate-36",
            35.0,
            7,
            0.0,
            ["set the foresail", "reef the foresail", "fill away"],
        ),
    ],
    ids=lambda v: f"{v:g}" if isinstance(v, float) else None if isinstance(v, list) else str(v),
)
def test_hove_to_she_is_told_how_she_lies_from_her_head_and_her_way(name, kn, seed, gusts, orders):
    """The lead's nudge 351 (must 2 of the lateen words' follow-up): hove to in 15 knots and the
    gale comes on, `reduce sail` given every 400 seconds. Each refusal says she lies to only while
    she does (`_told_as_she_lies`); where she does not it says how she lies and names what serves,
    and given then it does. Before, it was said from the heave-to's record: the lugger, 86 degrees
    off and going four knots astern, "lies to by the jib, and the mizen holds her head up"."""
    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml", seed, gusts)
    assert world.submit("heave to").kind != "order.rejected"
    world.run(1200)
    _blow(world, kn)
    for _ in range(10):
        result = world.submit("reduce sail")
        if any(said in result.text for said in ("lies to by", "her head up", "out of her lie")):
            lies = _told_as_she_lies(world, result.text)
            if not lies and _orders_that_serve(result.text) == orders:
                break
        world.run(400)
    else:
        raise AssertionError((orders, result.text))
    _given_they_serve(world, orders)


def _hour_under(world, orders: list[str]) -> int:
    """The orders given one after the other, and for how many seconds of the hour that follows she
    has a knot and a half or more of headway."""
    for order in orders:
        assert world.submit(order).kind == "order.accepted", order
    served = 0
    for _ in range(3600):
        world.tick()
        served += _off_and_way(world)[1] >= 1.5
    return served


UNDER_HER_FORESAIL = ["set the foresail", "fill away"]
UNDER_IT_REEFED = ["set the foresail", "reef the foresail", "fill away"]


def _out_of_her_lie(
    name: str,
    how: str,
    kn: float,
    seed: int,
    gusts: float,
    lost: bool = False,
    jib_in: bool = False,
):
    """Hove to in 15 knots, or lying a-try from 30, and the gale come on, her jibs taken in by order
    before it with `jib_in`, her foresail blown out of its bolt-ropes with `lost`: `reduce sail`
    every 400 seconds, and the order each refusal names given, till she is told she is out of her
    lie. The world, and what she is told."""
    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml", seed, gusts)
    if how == "lie a-try":
        _blow(world, 30.0)
        world.submit("reduce sail")
        world.run(300)
    assert world.submit(how).kind != "order.rejected"
    world.run(1500 if how == "lie a-try" else 1200)
    if jib_in:
        for sail in [world.ship.sails[sid] for sid in world.ship.groups["jibs"]]:
            if sail.is_set:
                world.submit(f"take in the {sail.id.replace('_', ' ')}")
        world.run(300)
    _blow(world, kn)
    if lost:
        world.ship.sails["fore.course"].state = SailState.BLOWN_OUT
    for _ in range(10):
        said = world.submit("reduce sail").text
        if "out of her lie" in said:
            return world, said
        if named := NAMED.search(said):
            world.submit(named.group(1))
        world.run(400)
    raise AssertionError(said)


@pytest.mark.parametrize(
    ("name", "how", "kn", "seed", "gusts"),
    [
        ("corvette-20", "heave to", 30.0, 1, 0.3),
        ("corvette-20", "heave to", 30.0, 2, 0.3),
        ("frigate-36", "heave to", 30.0, 7, 0.0),
        ("sixty-four", "heave to", 30.0, 1, 0.3),
        ("corvette-20", "heave to", 35.0, 1, 0.3),
        ("corvette-20", "heave to", 35.0, 2, 0.3),
        ("frigate-36", "heave to", 40.0, 4, 0.3),
        ("frigate-36", "heave to", 40.0, 9, 0.3),
        ("corvette-20", "heave to", 45.0, 4, 0.3),
        ("corvette-20", "heave to", 45.0, 9, 0.3),
        ("corvette-20", "lie a-try", 30.0, 1, 0.3),
        ("frigate-36", "lie a-try", 30.0, 7, 0.0),
        ("corvette-20", "lie a-try", 40.0, 1, 0.3),
        ("sixty-four", "lie a-try", 40.0, 9, 0.3),
        ("corvette-20", "lie a-try", 45.0, 4, 0.3),
        ("frigate-36", "lie a-try", 45.0, 9, 0.3),
    ],
    ids=lambda v: f"{v:g}" if isinstance(v, float) else str(v),
)
def test_out_of_her_lie_a_ship_of_three_masts_is_filled_under_her_foresail(
    name, how, kn, seed, gusts
):
    """The lead's nudges 363 and 367, row by row at two seeds. A ship with yards on three masts,
    fallen out of her lie, is told of her foresail, reefed from 34 knots, and given what she is told
    she stands on: a knot and a half of headway or more for two thirds of the hour that follows,
    not at a quarter of an hour alone, and her foresail standing at its end. Lying a-try in 40
    knots or more, and hove to in more than 40, she is told too that it may split in the gusts, for
    in some states it did (nudge 402; before, lying a-try in more than 40 alone).

    Known, and not held here: hove to in 45 knots in gusts, seed 2, the frigate loses her foresail,
    whole or reefed, and has a knot and a half in 26 hundredths of the hour, where the old words
    (`take in the mizzen topsail`, `fill away`) gave her 57.

    Old: the corvette hove to in 30 knots was told `fill away` and went astern for 96 hundredths of
    that hour, once with her fore topmast staysail a second from being hauled down and once with no
    work in hand (what she wants is drive forward of her main mast, and her head sails alone were
    looked to); the frigate in 40 had a knot and a half in 17; and lying a-try each was told how
    she lay and nothing more."""
    world, said = _out_of_her_lie(name, how, kn, seed, gusts)
    assert not _told_as_she_lies(world, said)
    orders = UNDER_IT_REEFED if kn >= 34.0 else UNDER_HER_FORESAIL
    assert _orders_that_serve(said) == orders, said
    may_split = said.endswith("she stands on, but the foresail may split in the gusts.")
    assert may_split == (kn >= 40.0 if how == "lie a-try" else kn > 40.0), said
    assert may_split or said.endswith("'fill away' fills her, and she stands on."), said
    assert _hour_under(world, orders) > 2400
    foresail = world.ship.sails["fore.course"]
    assert foresail.is_set and foresail.reefs == (1 if orders == UNDER_IT_REEFED else 0)


@pytest.mark.parametrize(
    ("name", "kn", "seed", "gusts"),
    [
        ("brig", 28.0, 4, 0.3),
        ("merchant-brig", 28.0, 9, 0.3),
        ("merchant-brig", 35.0, 4, 0.3),
        ("merchant-brig", 40.0, 9, 0.3),
        ("brig", 45.0, 4, 0.3),
        ("bilander", 45.0, 9, 0.3),
        ("merchant-brig", 50.0, 9, 0.3),
    ],
)
def test_out_of_her_lie_a_ship_of_two_masts_lying_a_try_is_filled_under_her_foresail(
    name, kn, seed, gusts
):
    """The lead's nudges 372 and 374: a brig or a bilander, yards on two masts, fallen out of her
    lie a-try in 28 to 50 knots, is told of her foresail as a ship of three masts is, and stands on
    under it; no word of the gusts, for reefed it stood in all of them.

    Old: `fill away` alone. The brig and the merchant brig in 28 knots, four and a half knots ahead
    by themselves, had a knot and a half in 3 and 4 hundredths of the hour that followed it."""
    world, said = _out_of_her_lie(name, "lie a-try", kn, seed, gusts)
    orders = UNDER_IT_REEFED if kn >= 34.0 else UNDER_HER_FORESAIL
    assert _orders_that_serve(said) == orders, said
    assert said.endswith("'fill away' fills her, and she stands on."), said
    assert _hour_under(world, orders) > 3000
    assert world.ship.sails["fore.course"].is_set


@pytest.mark.parametrize(
    ("name", "kn", "seed"),
    [("corvette-20", 40.0, 4), ("frigate-36", 40.0, 9), ("sixty-four", 30.0, 9), ("brig", 28.0, 4)],
)
def test_lying_a_try_with_her_foresail_set_a_ship_is_told_to_fill_away(name, kn, seed):
    """The lead's nudge 375: with her foresail drawing, `fill away` serves a ship out of her lie
    a-try, and it is all there is left to name. She is asked again as the sail goes up and while it
    stands, and wherever she is out of her lie `fill away` alone is what she is told; given, she
    stands on. Old: how she lay and no more, for it is with no foresail set that it stops her."""
    world, said = _out_of_her_lie(name, "lie a-try", kn, seed, 0.3)
    for order in _orders_that_serve(said)[:-1]:
        assert world.submit(order).kind == "order.accepted", order
    for _ in range(12):
        world.run(60)
        said = world.submit("reduce sail").text
        if ": out of her lie" in said:
            break
    assert _orders_that_serve(said) == ["fill away"], said
    assert _hour_under(world, ["fill away"]) > 2400


@pytest.mark.parametrize("name", ["brig", "merchant-brig"])
def test_a_brig_going_ahead_a_try_with_her_foresail_lost_is_not_told_to_fill_away(name):
    """The lead's nudges 377 and 387: lying a-try, `fill away` is never the whole of a road for a
    ship with no square foresail set. Her foresail blown out, a brig going ahead is told how she
    lies and no more, and goes on ahead with no order; `fill away` stops her."""
    world, said = _out_of_her_lie(name, "lie a-try", 28.0, 4, 0.3, lost=True)
    assert _off_and_way(world)[1] >= 1.5
    assert said.endswith(": out of her lie."), said
    assert _hour_under(world, []) > 2400


def test_a_brig_with_no_way_on_her_a_try_with_her_foresail_lost_is_not_told_to_fill_away():
    """The same rule for one making half a knot, asked again as she comes up: she was told "'fill
    away' fills her, and she stands on", which gave her a knot and a half in 13 hundredths of the
    hour that followed, for 35 left as she lay."""
    from freesail.core.replay import trial_copy

    world, said = _out_of_her_lie("brig", "lie a-try", 35.0, 1, 0.3, lost=True)
    assert said.endswith(": out of her lie."), said
    world.run(400)
    said = world.submit("reduce sail").text
    assert -1.5 < _off_and_way(world)[1] < 1.5
    assert said.endswith(": out of her lie."), said
    assert _hour_under(trial_copy(world), ["fill away"]) < _hour_under(world, [])


@pytest.mark.parametrize(
    ("name", "how", "kn", "seed", "jib_in"),
    [
        ("cutter", "lie a-try", 28.0, 4, False),
        ("cutter", "lie a-try", 35.0, 9, False),
        ("topsail-schooner", "lie a-try", 28.0, 9, False),
        ("privateer-schooner", "lie a-try", 35.0, 4, False),
        ("hermaphrodite-brig", "lie a-try", 28.0, 4, False),
        ("hermaphrodite-brig", "lie a-try", 35.0, 9, False),
        ("cutter", "heave to", 28.0, 4, True),
        ("cutter", "heave to", 35.0, 9, True),
        ("topsail-schooner", "heave to", 34.0, 7, True),
    ],
)
def test_a_fore_and_after_with_no_jib_standing_is_told_of_her_mainsail_first(
    name, how, kn, seed, jib_in
):
    """The lead's nudge 372: it is her jib that bears a fore-and-after's head off, not her fore
    staysail. With no jib standing, in any wind, `take in the mainsail` comes before `fill away`:
    lying a-try, for that order takes in her jib, and hove to with it taken in by order. The
    hermaphrodite brig is one of them here.

    Old: under the storm line `fill away` alone, her staysail counted as a head sail standing: she
    lay in the wind's eye, going astern, for the whole of the hour that followed."""
    world, said = _out_of_her_lie(name, how, kn, seed, 0.0 if seed == 7 else 0.3, jib_in=jib_in)
    orders = ["take in the mainsail", "fill away"]
    assert _orders_that_serve(said) == orders, said
    assert _hour_under(world, orders) > 2700


@pytest.mark.parametrize(
    ("name", "kn", "seed"),
    [("corvette-20", 28.0, 4), ("frigate-36", 22.0, 7), ("razee-44", 28.0, 9)],
)
def test_hove_to_with_her_jib_in_a_ship_of_three_masts_is_filled_under_her_foresail(name, kn, seed):
    """The reader's rows of the lead's nudge 372: hove to with her jib taken in by order, from 22
    knots, she is told of her foresail as in a gale. Old: `fill away` alone, that left the corvette
    and the frigate astern for the whole of the hour, or behind her fore staysail."""
    world, said = _out_of_her_lie(
        name, "heave to", kn, seed, 0.3 if seed != 7 else 0.0, jib_in=True
    )
    assert _orders_that_serve(said) == UNDER_HER_FORESAIL, said
    assert _hour_under(world, UNDER_HER_FORESAIL) > 2100


@pytest.mark.parametrize(
    ("name", "kn", "seed"),
    [("polacre-of-war", 28.0, 4), ("polacre", 36.0, 4), ("polacre-of-war", 36.0, 6)],
)
def test_a_polacre_lying_a_try_is_filled_under_her_fore_lateen(name, kn, seed):
    """The lead's nudge 377: out of her lie a-try with her main staysail standing, a polacre is told
    of her fore lateen, "the foresail" as she calls it, before her mizen comes in, and stands on.
    Old: 'take in the mizen', 'take in the main staysail' and then 'fill away', and she had a knot
    and a half in 4 to 44 hundredths of the hour that followed, a knot or so of way and no more.
    """
    world, said = _out_of_her_lie(name, "lie a-try", kn, seed, 0.3)
    orders = ["set the foresail", "take in the mizen", "fill away"]
    assert _orders_that_serve(said) == orders, said
    assert said.endswith("'fill away' fills her, and she stands on."), said
    assert _hour_under(world, orders) > 3200
    assert world.ship.sails["fore.lateen"].is_set
    assert not world.ship.sails["mizzen.lateen"].is_set


@pytest.mark.parametrize(
    ("name", "kn", "seed"), [("polacre-of-war", 40.0, 2), ("polacre", 45.0, 4)]
)
def test_a_polacre_a_try_under_her_storm_staysail_is_filled_without_her_fore_lateen(name, kn, seed):
    """The lead's nudge 377, the other half: with her fore storm staysail standing she is served by
    what she was told before, her mizen in and `fill away`, and no lateen is named to her."""
    world, said = _out_of_her_lie(name, "lie a-try", kn, seed, 0.3)
    orders = ["take in the mizen", "fill away"]
    assert _orders_that_serve(said) == orders, said
    assert "foresail" not in said.rpartition("out of her lie")[2], said
    assert _hour_under(world, orders) > 2900


def test_a_polacre_a_try_with_no_staysail_up_is_not_told_that_a_road_is_sure_to_fill_her():
    """The lead's nudge 387: with neither her main nor her storm staysail standing, 'take in the
    mizen' and then 'fill away' gave the polacres a knot and a half in 3 to 30 hundredths of the
    hour that followed, in 14 states, and the line said that it "fills her, and she stands on"."""
    _world, said = _out_of_her_lie("polacre", "lie a-try", 36.0, 1, 0.3)
    road = "'take in the mizen' and then 'fill away' may fill her, but is not sure to."
    assert said.endswith(f": out of her lie; {road}"), said


@pytest.mark.parametrize(("name", "kn", "seed"), [("brig", 35.0, 4), ("brig", 35.0, 9)])
def test_hove_to_with_her_jib_in_a_brig_is_served_by_fill_away(name, kn, seed):
    """The reader's 36 states of 36, kept (the lead's nudges 372 and 374): hove to, `fill away`
    alone serves a brig, her jib in or standing."""
    world, said = _out_of_her_lie(name, "heave to", kn, seed, 0.3, jib_in=True)
    assert _orders_that_serve(said) == ["fill away"], said
    assert _hour_under(world, ["fill away"]) > 3200


@pytest.mark.parametrize(
    ("name", "seed", "how"),
    [
        ("frigate-36", 4, "heave to"),
        ("sixty-four", 9, "heave to"),
        ("frigate-36", 4, "lie a-try"),
        ("frigate-36", 9, "lie a-try"),
    ],
)
def test_with_her_foresail_lost_a_ship_of_three_masts_is_told_of_her_jib(name, seed, how):
    """The lead's nudges 363 and 366: the staysail is named only where it serves. In 30 knots, her
    foresail blown out, `fill away` alone, or behind her fore topmast staysail, left the frigate
    going astern for the most of an hour. Her jib set first she goes ahead, and the staysail set
    once the jib is helps to keep her going; set with it, it slowed the jib. Not held here: on other
    roads the frigate and the sixty-four had a knot and a half in 36 to 59 hundredths of the hour
    so, and in 20 or fewer left alone; she is told what serves her best, not that she stands on."""
    world, said = _out_of_her_lie(name, how, 30.0, seed, 0.3, lost=True)
    orders = _orders_that_serve(said)
    assert orders[:2] == ["set the jib", "fill away"], said
    if orders[2:]:
        assert orders[2:] == ["set the fore topmast staysail"], said
        assert said.endswith("', once the jib is set, helps to keep her going."), said
    for order in orders[:2]:
        assert world.submit(order).kind == "order.accepted", order
    waited = 0
    while world.ship.sails["jib"].state is not SailState.SET:
        world.run(5)
        waited += 5
        assert waited < 600
    assert _hour_under(world, orders[2:]) > 2400


@pytest.mark.parametrize(
    ("how", "kn"), [("heave to", 35.0), ("heave to", 42.0), ("lie a-try", 35.0)]
)
def test_with_her_foresail_lost_in_a_gale_she_is_told_that_nothing_is_sure_to_fill_her(how, kn):
    """The lead's nudge 366: above 30 knots, with her foresail lost, she is told how she lies and
    that nothing is sure to fill her, and not silence. Old: `set the fore topmast staysail` or
    `take in the mizzen topsail`, and `fill away`, that left the corvette in 35 knots in the wind's
    eye for the hour, though the frigate went ahead for half of it and more."""
    _world, said = _out_of_her_lie("frigate-36", how, kn, 1, 0.3, lost=True)
    assert _orders_that_serve(said) == [], said
    assert said.endswith(
        ": out of her lie; she has no sail forward that is sure to fill her till it moderates."
    ), said


def test_a_sail_coming_in_is_not_counted_on_where_an_order_is_named(tmp_path):
    """The cause under the corvette's case (the lead's nudge 363), wherever a line reads it
    (`scripts.left_standing`): a sail the hands are hauling down is set still, and is not counted
    on. The tartane hove to, two seconds after `take in the jib`: she lies to by her topsail (old:
    "by the jib and the topsail"). A ship of three lateens, her fore lateen coming in and nothing
    else forward: the two abaft are to come in before she runs, by the refusal of `heave to`, and in
    irons `wear ship` is not said to fill her (old: `scud` alone, and "'wear ship' fills her"). The
    polacre's mizen, being brailed up, does not hold her head up, and the tartane's jib is not left
    on her as it comes in (the reader's two, nudge 366)."""
    from freesail.evolutions import scripts
    from tests.test_lateen_gale import xebec_shape_doc

    world = _under_plain_sail(ROOT / "data" / "ships" / "tartane.yaml")
    assert world.submit("heave to").kind != "order.rejected"
    world.run(1200)
    _blow(world, 20.0)
    for _ in range(3):
        said = world.submit("reduce sail").text
        world.run(400)
    assert "; she lies to by the jib and the topsail, and " in said, said
    assert world.submit("take in the jib").kind != "order.rejected"
    world.run(2)
    assert world.ship.sails["jib"].is_set
    said = world.submit("reduce sail").text
    assert "; she lies to by the topsail, and the mainsail and the mizen hold her head" in said, (
        said
    )

    world = _under_plain_sail(write_ship(xebec_shape_doc(), tmp_path, "xebec-shape"))
    _blow(world, 28.0)
    ship = world.ship
    before = world.submit("heave to").text
    assert before.endswith("; 'scud' runs her before the wind instead."), before
    assert scripts.out_of_irons(ship) == ": 'wear ship' fills her"
    assert world.submit("take in the fore lateen").kind == "order.accepted"
    world.run(2)
    assert ship.sails["fore.lateen"].is_set
    both = "'take in the mizzen lateen' and 'take in the main lateen' let her pay off, then 'scud'"
    assert world.submit("heave to").text.endswith(f"; {both}.")
    assert scripts.out_of_irons(ship) == f"; {both}"

    world = _under_plain_sail(ROOT / "data" / "ships" / "polacre.yaml")
    world.submit("heave to")
    world.run(1200)
    _blow(world, 30.0)
    assert "and the mizen holds her head up" in world.submit("reduce sail").text
    assert world.submit("take in the mizen").kind == "order.accepted"
    world.run(2)
    assert world.ship.sails["mizzen.lateen"].is_set
    assert "the mizen holds" not in world.submit("reduce sail").text

    world = _under_plain_sail(ROOT / "data" / "ships" / "tartane.yaml", 4, 0.3)
    _blow(world, 40.0)
    ship = world.ship
    for _ in range(300):
        world.tick()
        if storm.loaded_jibs(ship)[1]:
            break
    assert [sl.id for sl in storm.loaded_jibs(ship)[1]] == ["jib"]
    assert world.submit("take in the jib").kind == "order.accepted"
    world.run(2)
    assert ship.sails["jib"].is_set
    assert [[sl.id for sl in jibs] for jibs in storm.loaded_jibs(ship)] == [["jib"], []]

    # the sail she lay by coming in, her head sails fill a brig and a smack yet: neither is told of
    # every sail that stands, as a tartane is with nothing forward ("let her pay off")
    for name, sail in (("brig", "main topsail"), ("smack", "fore staysail")):
        world, said = _out_of_her_lie(name, "heave to", 30.0, 7, 0.0)
        assert _orders_that_serve(said) == ["fill away"], said
        assert world.submit(f"take in the {sail}").kind == "order.accepted"
        world.run(2)
        said = world.submit("reduce sail").text
        assert said.endswith(": out of her lie; 'fill away' fills her, and she stands on."), said


# The words' hash sent back (the lead's nudge 303): over the storm line the plan counted on `set the
# storm staysails` wherever one was not set, so that where it could do nothing the refusal went back
# to the list's own words; and hove to, `reduce sail` took in the lateen she lay to by.


def _worked(world, most: int = 1500) -> None:
    """Runs her till no work is left on her sails."""
    runner = world.ship.extra["evolutions"]
    for s in range(most):
        world.tick()
        if s > 20 and not [i for i in runner.instances if i.subject_id in world.ship.sails]:
            return


def _led_to_the_end(world) -> str:
    """`reduce sail`, and at each refusal the order it names, till one names none: that refusal.
    Every refusal on the way says what she stands under, and its order is carried out; and at no
    step is she left with every sail she bears away under in and one abaft it standing (the lead's
    nudge 307), unless she lies to."""
    from freesail.evolutions.scripts import holding_her_up

    for _ in range(34):
        assert "hove_to" in world.ship.extra or not holding_her_up(world.ship)
        result = world.submit("reduce sail")
        if result.kind != "order.rejected":
            _worked(world)
            _till_her_lateens_are_shifted(world)
            continue
        said = result.text
        if [sl for sl in world.ship.sails.values() if sl.is_set]:
            assert said.startswith(BEYOND) or " is the last sail she has set" in said, said
        if not NAMED.search(said):
            return said
        _named_serves(world, said, 1800)
    raise AssertionError("the gale's words go in a circle")


@pytest.mark.parametrize("path", SHIP_FILES, ids=[p.stem for p in SHIP_FILES])
def test_on_every_file_over_the_storm_line_the_words_lead_her_to_the_end(path):
    """Every committed file by the wind in 45 knots, led by the game's own words till they name no
    more: none is refused in the list's words with canvas standing, no order named is refused, none
    goes in a circle. She is left under her storm canvas and the head sails her helm wants, or with
    nothing set, and then told of `scud`. Before (c8934de7), at 45 knots: the polacres refused at
    their close-reefed main topsail with four sails standing, the tartanes while their storm jib
    was being shifted and the hermaphrodite brig while hers was going up; and with nothing set each
    was told the list's words, or "there is nothing in this ship it applies to"."""
    world = _under_plain_sail(path)
    _blow(world, 45.0)
    end = _led_to_the_end(world)
    ship = world.ship
    left = {sl.id for sl in ship.sails.values() if storm.standing(sl)}
    assert not [sid for sid in left if not ship.sails[sid].is_set], left  # no sail left flogging
    assert left <= {*ship.groups.get("storm canvas", ()), *ship.groups.get("headsails", ())}, left
    if not left:
        assert end == NOTHING_SET, end
    else:
        assert ", which it leaves on her" in end, end


@pytest.mark.parametrize("name", ["polacre", "polacre-of-war"])
def test_must_1_a_polacre_running_in_45_knots_is_led_to_her_last_sail(name):
    """The lead's must 1, off the wind (by the wind: the test before this). Her fore storm staysail
    is shifted in for her fore staysail by the grammar's name for it, which her part's own name
    ("the storm staysail") hid from the shift: "There is no sail called the fore storm staysail
    to shift the fore staysail for." The words end with her under it alone, left on her."""
    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml")
    world.submit("steer south")
    world.run(900)
    world.submit("trim sails")
    world.run(300)
    _blow(world, 45.0)
    end = _led_to_the_end(world)
    assert end == BEYOND + "the storm staysail, which it leaves on her.", end
    assert [sl.id for sl in world.ship.sails.values() if sl.is_set] == ["fore.storm_staysail"]
    refused = [e.text for e in world.log if "There is no sail called" in e.text]
    assert not refused, refused


@pytest.mark.parametrize("kn", [35.0, 45.0], ids=lambda k: f"{k:.0f}kn")
@pytest.mark.parametrize("name", ["polacre", "polacre-of-war"])
def test_must_2_a_polacre_hove_to_keeps_what_she_lies_by_and_is_told_it(name, kn):
    """The lead's must 2: hove to under her lying-to canvas, then a gale, and `reduce sail` till it
    names no more. She is hove to still, her fore and mizen lateens standing, and the words say what
    she lies to by and what holds her up, or how she lies where she does not. Before, it took in the
    fore lateen she lay to by and said nothing."""
    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml")
    assert world.submit("heave to").kind != "order.rejected"
    world.run(900)
    assert "hove_to" in world.ship.extra
    _blow(world, kn)
    end = _led_to_the_end(world)
    assert "hove_to" in world.ship.extra
    sails = world.ship.sails
    assert sails["fore.lateen"].is_set and sails["mizzen.lateen"].is_set
    lies_by = "the foresail, the main staysail and the main topsail"
    if kn > 40.0:  # her main staysail comes in over the storm line (package 57)
        lies_by = "the foresail and the main topsail"
    held = f", which it leaves on her; she lies to by {lies_by}, and the mizen holds her head up."
    # said while she does: two of the four forereach or sag at two knots by then (nudge 351)
    if _told_as_she_lies(world, end):
        assert end.endswith(held), end
    else:
        assert _orders_that_serve(end)[-1] == "fill away", end


@pytest.mark.parametrize("name", ["cutter", "hermaphrodite-brig"])
def test_a_fore_and_after_hove_to_is_not_led_out_of_it(name):
    """The same cause on today's ships: her mainsail holds her head to the wind, and her heave-to's
    record names only her backed topsail and her head sail. The cutter and the hermaphrodite brig
    hove to, then 35 knots: the refusal says how they lie and names no reef of the mainsail,
    which given two or three times had them fall off, "hove to no longer". They lie to still."""
    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml")
    assert world.submit("heave to").kind != "order.rejected"
    world.run(900)
    _blow(world, 35.0)
    end = _led_to_the_end(world)
    # the cutter forereaches at four knots, 47 degrees off, and is told that (nudge 351)
    assert _told_as_she_lies(world, end) == (name != "cutter"), end
    assert "mainsail'" not in end, end
    world.run(600)
    assert "hove_to" in world.ship.extra and world.ship.sails["main.sail"].is_set


@pytest.mark.parametrize("name", ["tartane", "coastguard-tartane"])
def test_a_tartane_told_to_heave_to_in_the_gale_lies_to_and_is_not_led_out_of_it(name):
    """The tartanes led by `reduce sail` till it is refused, her mizen the first in, then told to
    heave to: she lies to by her topsail aback, and with no mizen it is her great lateen that holds
    her head up. The refusal says so and names no reef of it, which ended her heave-to when it was
    named. Before her mizen came in first she never lay to there at all: 44 to 53 degrees off, going
    astern."""
    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml")
    _blow(world, 35.0)
    for _ in range(10):
        if world.submit("reduce sail").kind == "order.rejected":
            break
        world.run(400)
    assert world.submit("heave to").kind != "order.rejected"
    world.run(900)
    assert "hove_to" in world.ship.extra
    end = _led_to_the_end(world)
    assert end.endswith("; she lies to by the topsail, and the mainsail holds her head up."), end
    world.run(600)
    off, way = _off_and_way(world)
    assert "hove_to" in world.ship.extra and off < 80.0 and abs(way) < 2.0, (off, way)


def test_a_tartane_hove_to_keeps_her_great_lateen_with_her_mizen_set():
    """The coastguard tartane hove to in 15 knots, and the wind comes on to 30: she lies to by her
    jib and her topsail aback, and her great lateen, on the mast of the topsail, holds her head up
    with her mizen. The refusal says so and names no order for either. Old: "the mizen holds her
    head up; 'take in the mainsail' takes it in", and given it she fell off, hove to no longer,
    and lay 67 degrees off going astern."""
    world = _under_plain_sail(ROOT / "data" / "ships" / "coastguard-tartane.yaml")
    assert world.submit("heave to").kind != "order.rejected"
    world.run(900)
    _blow(world, 30.0)
    end = _led_to_the_end(world)
    assert end.endswith(
        ", which it leaves on her; she lies to by the jib and the topsail, and the mainsail and "
        "the mizen hold her head up."
    ), end
    world.run(900)
    assert "hove_to" in world.ship.extra and _off_and_way(world)[0] < 80.0


def test_coming_to_her_lateens_are_left_her():
    """The same, given before she lies to: the heave-to in hand waits for her main topsail's reefs,
    and `reduce sail` takes in nothing of what she is about to lie by, her loaded jib with it, and
    says so; and she is hove to at the end. Before, her mizen lateen was brailed up as she came to;
    and her jib taken in, so that she never lay to (the reader of nudge 303's mends, its third
    finding)."""
    world = _under_plain_sail(ROOT / "data" / "ships" / "polacre.yaml")
    _blow(world, 35.0)
    assert world.submit("heave to").kind != "order.rejected"
    world.run(5)
    assert "hove_to" not in world.ship.extra
    runner = world.ship.extra["evolutions"]
    for _ in range(6):
        world.submit("reduce sail")
        world.run(60)
        if "hove_to" in world.ship.extra:
            break
        at_work = {i.evo.id for i in runner.instances if i.subject_id.endswith((".lateen", "jib"))}
        assert not at_work & storm.TAKES_IT_OFF, at_work
    world.run(900)
    assert "hove_to" in world.ship.extra


def test_should_4_while_her_storm_jib_is_shifted_the_words_go_on():
    """The tartane in 45 knots, her storm jib being shifted in the jib's place: the next `reduce
    sail` says what stands and names the next order, where it was "'reef the topsails, one reef':
    The main topsail is already close reefed (1 reef in)." """
    world = _under_plain_sail(ROOT / "data" / "ships" / "tartane.yaml")
    _blow(world, 45.0)
    runner = world.ship.extra["evolutions"]
    for _ in range(10):
        result = world.submit("reduce sail")
        shifting = any(i.evo.id == "shift_sail" for i in runner.instances)
        if result.kind == "order.rejected":
            break
        world.run(120)
    assert shifting, result.text
    assert result.text.startswith(BEYOND), result.text
    assert NAMED.search(result.text).group(1) == "reef the mainsail", result.text


def test_a_topsail_going_up_is_reefed_before_a_lateen_comes_in():
    """The polacre in 20 knots, `reduce sail` given 400 s into `set plain sail`, her main topsail
    going up: its reef waits behind its setting, and her fore lateen is left her. Before, the same
    order gave the fore lateen in to the hands, before the topsail had a reef."""
    path = str(ROOT / "data" / "ships" / "polacre.yaml")
    wind = {"wind_from_deg": 0.0, "wind_speed_kn": 20.0, "gustiness": 0.0, "variability": 0.0}
    world = make_world(7, path, Scenario(ship_heading_deg=292.5, ship_speed_kn=5.0, **wind))
    world.submit("call all hands")
    world.submit("set plain sail")
    world.run(400)
    runner = world.ship.extra["evolutions"]
    at_work = {(i.evo.id, i.subject_id) for i in runner.instances}
    assert ("set_square", "main.topsail") in at_work and world.ship.sails["fore.lateen"].is_set
    assert world.submit("reduce sail").kind != "order.rejected"
    world.run(2)
    given = {(i.evo.id, i.subject_id) for i in runner.instances} - at_work
    assert given == {("reef_square", "main.topsail")}, given


def test_storm_canvas_that_cannot_be_set_is_said_and_the_next_order_named():
    """The cutter over the storm line, her storm jib blown out: `reduce sail` says so, and names the
    order that serves, last."""
    world = _under_plain_sail(CUTTER)
    _blow(world, 45.0)
    world.ship.sails["storm_jib"].state = SailState.BLOWN_OUT
    for _ in range(14):
        result = world.submit("reduce sail")
        if result.kind == "order.rejected":
            break
        _worked(world)
    assert result.text.startswith(BEYOND), result.text
    assert "be set: the storm jib is blown out" in result.text, result.text


def test_scud_is_named_in_a_gale_and_not_under_it_nor_before_the_wind():
    """`scud` is named where it serves (the lead's should 2): the tartane with nothing set in 35
    knots, and given next it runs her off; not in 15 knots, nor again as she runs. Her heave-to's
    refusal names it too, where it named nothing."""
    path = ROOT / "data" / "ships" / "tartane.yaml"
    world = _under_plain_sail(path)
    world.submit("take in all sail")
    _worked(world)
    assert not [sl for sl in world.ship.sails.values() if sl.is_set]
    calm = world.submit("reduce sail").text
    assert calm == REFUSED + "she has no sail set.", calm
    _blow(world, 35.0)
    world.run(240)  # she has yawed off as the wind freshened, and lies beam to it again
    assert world.submit("reduce sail").text == NOTHING_SET
    hove = world.submit("heave to").text
    assert hove == (
        "Order not carried out ('heave to'): No head sail is set to haul to windward, nor a "
        "topsail to lay aback; 'scud' runs her before the wind instead."
    ), hove
    assert world.submit("scud").kind == "order.accepted"
    world.run(600)
    off = abs(units.wrap_pi(world.ship.dyn.heading - world.wind.base_direction))
    assert off > 2.6, off  # 149 degrees and more
    assert world.submit("reduce sail").text == REFUSED + "she has no sail set."


def test_every_evolution_worked_on_a_sail_is_sorted_by_what_it_does_to_it():
    """`reduce sail` and the refusals of the gale's road read what the work in hand leaves her
    under, so each evolution of a sail is one of three: it takes the sail off her, only handles
    it, or changes it and leaves it. A new one is sorted here. Old: any work on a sail had it off
    her, a sheet's trim with the rest."""
    from freesail.evolutions import registry

    sorts = (storm.TAKES_IT_OFF, storm.ONLY_HANDLES_IT, storm.CHANGES_IT)
    of_a_sail = {
        path.stem
        for path in (ROOT / "data" / "evolutions").glob("*.yaml")
        if registry.get(path.stem) is not None
        and registry.get(path.stem).applies_to.get("class")
        not in (None, "ship", "part", "spar", "bowsprit", "studdingsail_boom")
    }
    listed = [evo for sort in sorts for evo in sort]
    assert len(listed) == len(set(listed))
    sails = {evo for evo in of_a_sail if evo in listed or "sail" in evo or "sheet" in evo}
    assert sails <= set(listed) and set(listed) <= of_a_sail


def test_reduce_sail_is_not_refused_while_a_sheet_is_trimmed(tmp_path):
    """The xebec's shape by the wind, her three sheets being trimmed: `reduce sail` is accepted and
    takes in her main lateen, her largest. Old: "nothing of its own is left to take in or reef ...
    the work given on the foresail, the mainsail and the mizen is in hand"."""
    from freesail.evolutions.scripts import is_whole_lateen
    from tests.test_known_truths import make, run
    from tests.test_lateen_gale import xebec_shape_doc

    path = write_ship(xebec_shape_doc(), tmp_path, "xebec-shape")
    w = make(str(path), 292.5, 15.0, 5.0, seed=7)
    w.submit("set plain sail")
    run(w, 900)
    runner = w.ship.extra["evolutions"]
    for sail in [sl for sl in w.ship.sails.values() if sl.is_set and is_whole_lateen(sl)]:
        params = {"sail": sail.id, "angle_deg": 40.0, "side": None}
        runner.start(w.ship, "trim_lateen_sheet", sail.id, params)
    assert w.submit("reduce sail").kind == "order.accepted"
    run(w, 1)
    given = {(i.evo.id, i.subject_id) for i in runner.instances}
    assert ("take_in_lateen", "main.lateen") in given, given


def test_a_sail_being_reefed_is_given_work_and_does_not_come_off():
    """A reef in hand: the sail is not named again, and is not counted off her. Old: it was."""
    world = _under_plain_sail(BRIG)
    world.submit("reef the main topsail, one reef")
    world.run(5)
    assert storm._in_hand(world.ship) == {"main.topsail"}
    assert storm.coming_off(world.ship) == set()
    world.submit("take in the fore topgallant")
    world.run(5)
    assert storm.coming_off(world.ship) == {"fore.topgallant"}


# The lead's nudges 306 and 307, and the independent reader of nudge 303's mends.


def _off_and_way(world) -> tuple[float, float]:
    """How far her head lies off the wind, degrees, and her way, knots."""
    rel = units.wrap_pi(world.ship.dyn.heading - world.wind.direction_from)
    return abs(units.rad_to_deg(rel)), units.ms_to_knots(world.ship.dyn.u)


def _least_way(world, quiet: int) -> float:
    """Runs her till no work has been in hand on her sails for `quiet` seconds: the least way she
    had in any second of it, knots."""
    runner, least, still = world.ship.extra["evolutions"], 99.0, 0
    while still < quiet:
        world.tick()
        busy = any(i.subject_id in world.ship.sails for i in runner.instances)
        still = 0 if busy else still + 1
        least = min(least, _off_and_way(world)[1])
    return least


@pytest.mark.parametrize("kn", [20.0, 30.0, 45.0], ids=lambda k: f"{k:.0f}kn")
@pytest.mark.parametrize("name", ["tartane", "polacre", "polacre-of-war", "xebec-shape"])
def test_a_lateen_ship_is_never_led_into_going_astern_and_each_order_named_serves(
    name, kn, tmp_path
):
    """The lead's nudges 306 and 307, on each kind of lateen ship: `reduce sail` and the orders its
    refusals name, given till nothing is left set, never leave her going astern, her way read each
    second through each step, and `scud`, where it is named, runs her before the wind from that very
    state. Old: the xebec left under her mizen
    lateen, 65 to 98 degrees off and going astern for good, and the polacres from 30 knots under
    their square sail and their mizen, 46 to 53 degrees off, one to two knots astern; "Scudding
    before it" was said of both going astern."""
    from freesail.core.replay import trial_copy
    from freesail.evolutions.scripts import holding_her_up
    from tests.test_lateen_gale import xebec_shape_doc

    path = ROOT / "data" / "ships" / f"{name}.yaml"
    if name == "xebec-shape":
        path = write_ship(xebec_shape_doc(), tmp_path, name)
    world = _under_plain_sail(path)
    _blow(world, kn)
    for _ in range(20):
        result = world.submit("reduce sail")
        if result.kind == "order.rejected":
            if "'scud'" in result.text:
                other = trial_copy(world)
                assert other.submit("scud").kind == "order.accepted"
                other.run(900)
                off, way = _off_and_way(other)
                assert off > 150.0 and way > 0.0, (off, way, result.text)
            if not NAMED.search(result.text):
                break
            _named_serves(world, result.text, 1800)
        assert _least_way(world, 300) > -0.25, (_off_and_way(world), result.text)
        assert not holding_her_up(world.ship)
    else:
        raise AssertionError("the gale's words go in a circle")


@pytest.mark.parametrize(
    ("name", "kn", "seed"),
    [
        ("polacre", 40.0, 14),
        ("polacre", 40.0, 5),
        ("polacre", 45.0, 11),
        ("polacre-of-war", 40.0, 4),
        ("polacre-of-war", 40.0, 5),
        ("polacre-of-war", 42.0, 14),
    ],
    ids=lambda v: v if isinstance(v, str) else f"{v:g}",
)
def test_in_a_gales_gusts_her_storm_staysail_does_not_free_her_fore_lateen(name, kn, seed):
    """Both polacres from 40 knots, in the scenario's own gusts, on more seeds than one: with her
    fore storm staysail set, her fore lateen is still the last to come in of all but it, and she
    never goes astern, her way read each second through each order, for five minutes after it and
    for half an hour after the last. Old: the staysail was counted a second sail to bear away under,
    so the fore lateen came in with her mizen or her course and topsails standing, and she went
    astern, up to 2.2 knots, for 204 seconds (the polacre of war, seed 4) and 281 (the polacre,
    seed 14). In a steady wind, seed 7, she never did (the test before this)."""
    from freesail.evolutions.scripts import bears_her_off

    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml", seed, 0.3)
    fore = world.ship.sails["fore.lateen"]
    _blow(world, kn)
    for _ in range(20):
        abaft = [
            sl.id
            for sl in world.ship.sails.values()
            if storm.standing(sl) and not bears_her_off(world.ship, sl)
        ]
        stood = storm.standing(fore)
        order = "reduce sail"
        result = world.submit(order)
        if result.kind == "order.rejected":
            named = NAMED.search(result.text)
            if named is None:
                break
            order = named.group(1)
            assert world.submit(order).kind != "order.rejected", result.text
        assert _least_way(world, 300) > -0.25, order
        assert fore.state is not SailState.BLOWN_OUT  # or the case shows nothing
        assert not stood or storm.standing(fore) or not abaft, (order, abaft)
    else:
        raise AssertionError("the gale's words go in a circle")
    assert not storm.standing(fore) and "the storm staysail, which it leaves on her" in result.text
    assert _least_way(world, 1800) > -0.25


@pytest.mark.parametrize(
    ("name", "kn", "seed", "tack"),
    [
        ("tartane", 35.0, 5, "starboard"),
        ("tartane", 40.0, 6, "larboard"),
        ("coastguard-tartane", 40.0, 6, "larboard"),
    ],
    ids=lambda v: v if isinstance(v, str) else f"{v:g}",
)
def test_a_tartanes_mizen_comes_in_before_her_jib_and_she_is_not_brought_up_aback(
    name, kn, seed, tack
):
    """The tartanes in the scenario's own gusts, led by `reduce sail` and the orders it names till
    nothing is left her but her storm jib or no sail: her mizen comes in before her jib does, or is
    shifted for her storm jib, and before her great lateen has a reef, and she never goes astern,
    her way read each second. Old: the jib came in first, with her mizen standing whole; the mizen
    brought her head up, she was taken aback, and lay going astern for 717, 676 and 860 seconds of
    these three roads. With no order given she never did."""
    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml", seed, 0.3, tack)
    _blow(world, kn)
    sails = world.ship.sails
    assert sails["jib"].is_set and sails["mizzen.lateen"].is_set
    for _ in range(20):
        result = world.submit("reduce sail")
        if result.kind == "order.rejected":
            named = NAMED.search(result.text)
            if named is None:
                break
            assert world.submit(named.group(1)).kind != "order.rejected", result.text
        assert _least_way(world, 300) > -0.25, (_off_and_way(world), result.text)
        whole = sails["jib"].is_set and not sails["main.lateen"].reefs
        assert whole or not storm.standing(sails["mizzen.lateen"]), result.text
    else:
        raise AssertionError("the gale's words go in a circle")
    assert not storm.standing(sails["main.lateen"])
    assert sails["main.lateen"].state is not SailState.BLOWN_OUT  # or the case shows nothing


def test_lying_a_try_her_fore_lateen_comes_in_and_her_mizen_holds_her_up():
    """The reader's first finding: lying a-try the polacre's lateens are left standing, and with
    both left on her she ran 126 degrees off at eight knots, "lying a-try". Her fore lateen, which
    bears her off, comes in, and her mizen, which holds her up, is kept and said so."""
    world = _under_plain_sail(ROOT / "data" / "ships" / "polacre.yaml")
    _blow(world, 36.0)
    for _ in range(3):
        world.submit("reduce sail")
        world.run(400)
    assert world.submit("lie a-try").kind != "order.rejected"
    world.run(1200)
    assert world.ship.extra["hove_to"]["how"] == "a-try"
    sails = world.ship.sails
    assert sails["fore.lateen"].is_set and sails["mizzen.lateen"].is_set
    assert world.submit("reduce sail").kind != "order.rejected"
    world.run(900)
    assert not sails["fore.lateen"].is_set and sails["mizzen.lateen"].is_set
    off, way = _off_and_way(world)
    assert off < 80.0 and abs(way) < 2.0, (off, way)
    end = _led_to_the_end(world)
    assert sails["mizzen.lateen"].is_set and "hove_to" in world.ship.extra
    assert "the main topsail, and the main staysail and the mizen hold her head up" in end, end


@pytest.mark.parametrize(
    "path, order, storm_id",
    [
        (BRIG, "bend the fore storm staysail", "fore.storm_staysail"),
        (CUTTER, "shift the jib for the storm jib", "storm_jib"),
    ],
    ids=["bent", "shifted"],
)
def test_a_storm_sail_being_bent_is_set_by_the_order_that_sets_them(path, order, storm_id):
    """The reader's second finding: the storm sail being bent by an order of its own, `set the storm
    staysails` is taken, and sets it as soon as it is bent. Old: refused, "The storm staysails are
    set already", and it was bent and left furled."""
    world = _under_plain_sail(path)
    world.submit("take in the jib")
    _worked(world)
    assert world.submit(order).kind == "order.accepted"
    world.run(5)
    for sail in storm.storm_staysails(world.ship):
        if sail.id != storm_id:
            sail.state = SailState.SET  # her others stand
    given = world.submit("set the storm staysails")
    assert given.kind != "order.rejected", given.text
    assert not world.ship.sails[storm_id].is_set
    for _ in range(4):
        _worked(world)
    assert world.ship.sails[storm_id].is_set


def test_a_sail_going_up_that_the_list_never_reaches_leaves_it_nothing_to_do():
    """The reader's fifth finding: the tartane in 30 knots, all her list reefs or takes in done, her
    mizen being set again: `reduce sail` says what stands and that the mizen's work is in hand. Old,
    the list's own words: "'reef the topsails, one reef': The main topsail is already close reefed
    (1 reef in)." """
    world = _under_plain_sail(ROOT / "data" / "ships" / "tartane.yaml")
    _blow(world, 30.0)
    assert world.submit("reduce sail").kind != "order.rejected"
    _worked(world)
    _carried_out(world, "take in the mizen")
    assert world.submit("set the mizen").kind != "order.rejected"
    world.run(2)
    said = world.submit("reduce sail").text
    assert said.startswith(BEYOND), said
    assert "; the work given on the mizen is in hand" in said, said


def test_scud_is_not_named_in_hand_nor_with_her_helm_shot_away():
    """The reader's sixth finding: `scud` in hand is not named again, nor is it named to a ship
    whose helm is shot away, which it is refused."""
    from freesail.evolutions.scripts import may_scud

    world = _under_plain_sail(ROOT / "data" / "ships" / "tartane.yaml")
    world.submit("take in all sail")
    _worked(world)
    _blow(world, 35.0)
    world.run(240)
    ship = world.ship
    assert may_scud(ship)
    ship.extra["helm_lost"] = "wheel"
    refused = world.submit("scud")
    assert refused.kind == "order.rejected" and not may_scud(ship), refused.text
    del ship.extra["helm_lost"]
    assert world.submit("scud").kind == "order.accepted"
    world.run(2)
    assert world.submit("reduce sail").text == REFUSED + "she has no sail set."


# The second reading of the same mends (package 90, the words' follow-up).


def _after_sail_first(name: str, *orders: str, kn: float):
    """Her plain sail, then sails taken in by the player's own orders, then the wind."""
    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml")
    for order in orders:
        assert world.submit(order).kind == "order.accepted"
        _worked(world)
    _blow(world, kn)
    return world


def test_a_jib_alone_forward_is_left_on_her_while_sail_abaft_stands():
    """The polacre in 32 knots, her lateens in by her player's own orders, so that her jib alone
    bears her off: `reduce sail` leaves it, says why, and sets her storm staysail before the hands
    take it in for that. Her way is read each second. Old: the second `reduce sail` hauled the jib
    down with her course and topsails standing, and she went astern, with nothing said."""
    world = _after_sail_first(
        "polacre", "take in the fore lateen", "take in the mizzen lateen", kn=32.0
    )
    jib, storm_staysail = world.ship.sails["jib"], world.ship.sails["fore.storm_staysail"]
    said = []
    for _ in range(4):
        said.append(world.submit("reduce sail").text)
        for _second in range(900):
            world.tick()
            assert jib.is_set or storm_staysail.is_set
            assert _off_and_way(world)[1] > 0.0, said
    left = "The jib is left on her: no other sail forward bears her head off."
    assert any(left in text for text in said), said
    assert storm_staysail.is_set and world.ship.sails["main.topsail"].is_set


def _one_sail_forward(name: str, kept: str, kn: float):
    """Her plain sail, every sail that bears her head off but `kept` taken in by her player's own
    orders, and `kept` set where it is no plain sail of hers; and then the wind."""
    from freesail.evolutions.scripts import bears_her_off

    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml")
    ship = world.ship
    if not ship.sails[kept].is_set:
        order = f"set the {storm._name(ship, ship.sails[kept])}"
        assert world.submit(order).kind == "order.accepted"
        _worked(world)
    for sail in [sl for sl in ship.sails.values() if sl.is_set and bears_her_off(ship, sl)]:
        if sail.id != kept:
            assert world.submit(f"take in the {storm._name(ship, sail)}").kind == "order.accepted"
    _worked(world)
    _blow(world, kn)
    return world


def test_her_last_jib_stays_beside_the_storm_staysail_till_what_stands_abaft_is_in():
    """The hermaphrodite brig in 42 knots, her jib alone forward by her player's own orders: it is
    left on her with the fore storm staysail up beside it, she keeps her way, and `reduce sail`
    takes it in when her mainsail is in. Old: it came in as the storm staysail was set, or before,
    and she went astern for 597 to 658 seconds."""
    world = _one_sail_forward("hermaphrodite-brig", "jib", 42.0)
    ship = world.ship
    jib, main = ship.sails["jib"], ship.sails["main.sail"]
    beside = 0
    for _ in range(12):
        said = world.submit("reduce sail").text
        for order in re.findall(r"'([^']+)' (?:takes it in|reefs it)", said)[-1:]:
            assert world.submit(order).kind == "order.accepted", said
        for _second in range(600):
            world.tick()
            beside += jib.is_set and ship.sails["fore.storm_staysail"].is_set
            assert jib.is_set or not main.is_set
            assert _off_and_way(world)[1] > -0.25 or not main.is_set
        if not jib.is_set:
            break
    assert beside > 600 and not jib.is_set, beside
    assert jib.state is not SailState.BLOWN_OUT


@pytest.mark.parametrize(
    ("name", "last", "kn"),
    [("brig", "fore.topmast_staysail", 45.0), ("polacre", "fore.staysail", 41.0)],
    ids=["brig", "polacre"],
)
def test_her_last_staysail_forward_gives_place_to_the_storm_staysail(name, last, kn):
    """The brig in 45 knots, her fore topmast staysail alone forward, and the polacre in 41, her
    fore staysail, which her storm staysail is bent in place of: the storm staysail is set where
    that sail stood, and she ends under her storm staysails alone. The rule for her last jib was
    first built for these too: the brig's stood at 1.4 of its rating beside the storm staysail till
    it split, and the polacre's split with nothing bent in its place."""
    world = _one_sail_forward(name, last, kn)
    ship = world.ship
    for _ in range(12):
        event = world.submit("reduce sail")
        orders = re.findall(r"'([^']+)' (?:takes it in|reefs it)", event.text)[-1:]
        for order in orders:
            assert world.submit(order).kind == "order.accepted", event.text
        if event.kind == "order.rejected" and not orders and "in hand" not in event.text:
            break
        world.run(600)
    said = [e.text for e in world.log.all()]
    called = storm._name(ship, ship.sails[last])
    assert not any("split" in text and called in text.lower() for text in said)
    assert not any(f"{called} is left on her" in text for text in said)
    standing = {sl.id for sl in ship.sails.values() if storm.standing(sl)}
    assert standing == {sl.id for sl in storm.storm_staysails(ship)}


def test_a_last_jib_already_drum_tight_is_not_said_to_come_in_before_it_goes():
    """The frigate in 41 knots, her jib alone forward and its strain said dire before `reduce sail`
    is given: the hands go to it at the next dire line, ten minutes on, and it split after 209
    seconds, said to be taken in before it goes. It is said to be one that may split."""
    world = _one_sail_forward("frigate-36", "jib", 41.0)
    assert storm._strain_lines(world.ship, "jib")["dire"] is not None
    said = world.submit("reduce sail").text
    assert (
        "The jib is left on her: no other sail forward bears her head off. It is carried at "
        in (said)
    )
    assert "its limit, and may split before the hands have it in." in said
    assert "before it goes" not in said


def test_the_storm_canvas_goes_up_as_ever_while_she_comes_to():
    """The polacre in 42 knots, her jib alone forward, `heave to` and `set the storm staysails` one
    after the other: coming to she is not to bear away, so the jib is taken in for the storm
    staysail as on any ship, and that is bent. As the rule for her last jib was first built, "The
    jib is left on her while she comes to." was said each second, 486 times."""
    world = _one_sail_forward("polacre", "jib", 42.0)
    before = len(world.log.all())
    for order in ("heave to", "set the storm staysails"):
        assert world.submit(order).kind == "order.accepted"
    world.run(900)
    said = [e.text for e in world.log.all()[before:]]
    assert not any("left on her" in text for text in said)
    taken = "The jib taken in before the fore storm staysail is up"
    assert sum(text.startswith(taken) for text in said) == 1
    (staysail,) = storm.storm_staysails(world.ship)
    assert staysail.is_set or storm._coming_bent(world.ship, staysail)


def test_over_the_storm_line_her_last_sail_forward_waits_for_what_stands_abaft():
    """The cutter in 45 knots, her foresail in by her player's own order: `reduce sail` does not
    shift her jib for her storm jib till her mainsail and her topsail are in, or coming in. It names
    what takes them in, and shifts the jib then; her way is read each second. Old: the jib was
    shifted at once, and she lay aback under her topsail and mainsail for 1,300 seconds."""
    world = _after_sail_first("cutter", "take in the foresail", kn=45.0)
    main, topsail, storm_jib = (world.ship.sails[s] for s in ("main.sail", "topsail", "storm_jib"))
    astern = 0
    for _ in range(12):
        said = world.submit("reduce sail").text
        for order in re.findall(r"'([^']+)' (?:takes it in|reefs it)", said)[-1:]:
            assert world.submit(order).kind == "order.accepted", said
        for _second in range(600):
            world.tick()
            astern += _off_and_way(world)[1] < -0.25 and (main.is_set or topsail.is_set)
            if storm_jib.state is not SailState.UNBENT:
                off = storm.coming_off(world.ship)
                assert all(not sl.is_set or sl.id in off for sl in (main, topsail))
        if storm_jib.is_set:
            break
    assert storm_jib.is_set and astern == 0, astern


@pytest.mark.parametrize(
    ("name", "kn", "seed", "gusts", "tack"),
    [
        ("polacre", 40.0, 7, 0.0, "starboard"),
        ("polacre", 38.0, 12, 0.3, "larboard"),
        ("polacre-of-war", 45.0, 8, 0.3, "starboard"),
    ],
    ids=["polacre-40", "polacre-38-gusts", "polacre-of-war-45-gusts"],
)
def test_a_last_jib_at_its_limit_is_taken_in_with_the_orders_that_serve(
    name, kn, seed, gusts, tack
):
    """Her fore lateen in by her player's own order and her jib alone forward, the gale comes on:
    `reduce sail` leaves the jib on her, over the storm line too, till it is at its limit, and the
    line that takes it in names what lets her pay off without it. Those orders, given then, run her
    before the wind. Old: from 40 knots it came in at once, "before the fore storm staysail is up",
    which was half an hour, and under 40 the line named nothing; she went astern for 880 to 1,864
    seconds."""
    from freesail.evolutions.scripts import bears_her_off

    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml", seed, gusts, tack)
    ship = world.ship
    for sail in [sl for sl in ship.sails.values() if sl.is_set]:
        if sail.id != "jib" and bears_her_off(ship, sail):
            assert world.submit(f"take in the {storm._name(ship, sail)}").kind == "order.accepted"
    world.run(400)
    _blow(world, kn)
    n0, told = len(world.log.all()), []
    for second in range(2400):
        if second % 600 == 0:
            world.submit("reduce sail")
        world.tick()
        told = [e.text for e in world.log.all()[n0:] if e.kind == "sail.kept_jib"]
        if told:
            break
        assert ship.sails["jib"].is_set
    assert not [e for e in world.log.all()[n0:] if e.kind == "sail.storm_canvas"]
    line, _, orders = told[0].partition(" she will gripe without it; ")
    assert line == "Taking in the jib before it goes:", told
    named = re.findall(r"'([^']+)'", orders)
    assert named[0] == "take in the mizzen lateen" and named[-1] == "scud", told
    for order in named:
        assert world.submit(order).kind == "order.accepted", order
    world.run(1500)
    off, way = _off_and_way(world)
    assert off > 150.0 and way > 3.0, (off, way)


@pytest.mark.parametrize(("name", "seed"), [("polacre", 5), ("polacre-of-war", 3)])
def test_a_last_jib_that_splits_first_is_told_with_the_orders_that_serve(name, seed):
    """The same in 45 knots and gusts, where the jib splits before the hands have it in: the orders
    that serve are said then, once, and given then run her before the wind. Old: they hung on the
    hands taking it in, and nothing was said; the polacre went astern for 1,148 seconds (the first
    should of the reader of the lateen words' follow-up)."""
    from freesail.evolutions.scripts import bears_her_off

    world = _under_plain_sail(ROOT / "data" / "ships" / f"{name}.yaml", seed, 0.3)
    ship = world.ship
    for sail in [sl for sl in ship.sails.values() if sl.is_set]:
        if sail.id != "jib" and bears_her_off(ship, sail):
            assert world.submit(f"take in the {storm._name(ship, sail)}").kind == "order.accepted"
    world.run(400)
    _blow(world, 45.0)
    n0 = len(world.log.all())
    assert world.submit("reduce sail").kind != "order.rejected"
    for _ in range(400):
        world.tick()
        if ship.sails["jib"].state is SailState.BLOWN_OUT:
            break
    world.run(2)
    (told,) = [e.text for e in world.log.all()[n0:] if e.kind == "sail.kept_jib"]
    line, _, orders = told.partition(" she will gripe without it; ")
    assert line == "The jib has split:", told
    named = re.findall(r"'([^']+)'", orders)
    assert named[0] == "take in the mizzen lateen" and named[-1] == "scud", told
    for order in named:
        assert world.submit(order).kind == "order.accepted", order
    world.run(1800)
    off, way = _off_and_way(world)
    assert off > 150.0 and way > 3.0, (off, way)
    assert sum(e.kind == "sail.kept_jib" for e in world.log.all()[n0:]) == 1


@pytest.mark.parametrize(("off", "way"), [(100, 3.0), (125, 4.0), (150, -1.0)])
def test_scud_that_ends_short_of_her_quarter_or_going_astern_has_not_borne_up(off, way):
    """`scud`'s last line at its time's end with the wind abaft the beam and forward of her quarter,
    or on her quarter and she going astern: she has not borne up, and is told how she lies. No
    other truth ended there (the second should of the reader of the lateen words' follow-up: planted
    to say she scudded from 90 degrees, sternway or not, it failed nothing)."""
    scenario = Scenario(
        wind_speed_kn=35.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, str(BRIG), scenario)
    assert world.submit("set the fore topsail").kind == "order.accepted"
    world.run(200)
    n0 = len(world.log.all())
    assert world.submit("scud").kind == "order.accepted"
    world.run(10)
    (scud,) = [i.script for i in world.ship.extra["evolutions"].instances if i.evo.verb == "scud"]
    dyn = world.ship.dyn
    scud.t = 599.5
    dyn.heading = units.wrap_2pi(world.wind.direction_from - math.radians(off))
    dyn.u = units.knots_to_ms(way)
    world.tick()
    said = [e.text for e in world.log.all()[n0:] if e.kind in ("evolution.failed", "ship.scudding")]
    going = ", going astern" if way < 0.0 else ""
    lies = f"Could not bear up: she has not paid off, and lies {off}° off the wind{going}"
    assert len(said) == 1 and said[0].startswith(lies), said


@pytest.mark.parametrize(
    ("order", "kn"),
    [("heave to", 36.0), ("heave to", 40.0), ("heave to", 45.0), ("lie a-try", 36.0)],
    ids=lambda v: v if isinstance(v, str) else f"{v:.0f}",
)
def test_the_refused_heave_to_names_what_puts_her_before_the_wind(order, kn):
    """The tartane under her main lateen and her mizen, `heave to` refused as the gale comes on:
    what it names, given next, has her before the wind. Old: "'scud' runs her before the wind
    instead", and given with a knot or two of way on her it ended with her 65 to 70 degrees off and
    going astern, naming nothing. `lie a-try` was refused with "'heave to' is her way of lying to",
    which was refused in its turn."""
    world = _after_sail_first("tartane", "take in the jib", "take in the topsail", kn=kn)
    refused = world.submit(order)
    assert refused.kind == "order.rejected"
    tail = refused.text.partition("; ")[2]
    orders = re.findall(r"'([^']+)'", tail)
    assert orders[-1] == "scud", refused.text
    for given in orders:
        assert world.submit(given).kind == "order.accepted", given
        world.run(300 if given != "scud" else 700)
    off, way = _off_and_way(world)
    assert off > 150.0 and way > 3.0, (off, way, refused.text)


def test_scud_that_fails_names_every_sail_that_holds_her_up_and_then_it_serves():
    """The topsail schooner in 30 knots, her jib, her fore staysail and her fore topsail in: her
    foresail stands forward and her mainsail keeps her from bearing up. The line names the mainsail,
    and with it in `scud` runs her. Old: she was told how she lay and nothing more, one sail forward
    being enough to hide what stood abaft."""
    world = _after_sail_first(
        "topsail-schooner", "take in the jib", "take in the fore staysail", kn=30.0
    )
    world.submit("take in the fore topsail")
    world.run(400)
    n0 = len(world.log.all())
    assert world.submit("scud").kind == "order.accepted"
    world.run(700)
    (failed,) = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.failed"]
    named = re.findall(r"'([^']+)'", failed)
    assert named[-1] == "scud" and "take in the main sail" in named[:-1], failed
    for order in named:
        assert world.submit(order).kind == "order.accepted", order
        world.run(300 if order != "scud" else 700)
    off, way = _off_and_way(world)
    assert off > 150.0 and way > 3.0, (off, way)


def test_the_lugger_in_irons_under_her_after_lugs_is_told_what_serves():
    """The lugger, her jib and her fore lug in, comes up in irons: the line names the sails that
    hold her up, and with them in `scud` runs her. Old: "'wear ship' fills her", and it did not."""
    world = _after_sail_first("lugger", "take in the jib", "take in the fore lug", kn=16.0)
    world.submit("keep her full and by")
    n0 = len(world.log.all())
    for _ in range(1200):
        world.tick()
        told = [e.text for e in world.log.all()[n0:] if e.kind == "helm.box_off"]
        if told:
            break
    named = re.findall(r"'([^']+)'", told[0])
    assert named[-1] == "scud" and len(named) > 1, told
    for order in named:
        assert world.submit(order).kind == "order.accepted", order
        world.run(300 if order != "scud" else 700)
    off, way = _off_and_way(world)
    assert off > 150.0 and way > 1.0, (off, way)


def test_a_boat_in_irons_under_her_one_lug_is_told_to_wear_and_it_fills_her():
    """The launch's cutter under her lug in 10 knots, luffed into the wind: no sail stands abaft the
    lug and she has no head yards, so the line names `wear ship`, and it fills her."""
    scenario = Scenario(wind_from_deg=0.0, wind_speed_kn=10.0, ship_heading_deg=292.5)
    world = make_world(7, ROOT / "data" / "ships" / "boat-cutter-28.yaml", scenario)
    world.submit("set the lug")
    world.run(400)
    world.submit("steer north")
    world.run(400)
    world.submit("keep her full and by")
    n0, told = len(world.log.all()), []
    while not told and world.clock.tick < 1800:
        world.tick()
        told = [e.text for e in world.log.all()[n0:] if e.kind == "helm.box_off"]
    assert told[0].endswith("and she has not paid off: 'wear ship' fills her."), told
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(900)
    assert "ship.wore" in {e.kind for e in world.log.all()[n0:]}
    off, way = _off_and_way(world)
    assert off > 50.0 and way > 1.0, (off, way)


@pytest.mark.parametrize(
    ("name", "kn", "taken", "order"),
    [
        ("tartane", 22.0, ("the topsail", "the jib", "the mainsail"), "heave to"),
        ("polacre", 22.0, ("the jib", "the fore lateen"), "wear ship"),
        ("polacre-of-war", 36.0, ("the jib", "the fore lateen"), "wear ship"),
    ],
    ids=["tartane", "polacre", "polacre-of-war"],
)
def test_a_lateen_ship_going_astern_is_told_what_serves(name, kn, taken, order):
    """From 20 knots, under after sail alone and going astern, a lateen ship's refused `heave to`
    and her wear given up name what serves, under a gale as in one (the lead's nudge 306). Old: "No
    head sail is set to haul to windward, nor a topsail to lay aback." and "Could not wear: she
    would not come round.", naming nothing."""
    world = _after_sail_first(name, *(f"take in {sail}" for sail in taken), kn=kn)
    world.run(300)
    assert _off_and_way(world)[1] < 0.0
    n0 = len(world.log.all())
    text = world.submit(order).text
    for _ in range(1200 if order == "wear ship" else 0):
        world.tick()
        failed = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.failed"]
        if failed:
            text = failed[-1]
            break
    named = re.findall(r"'([^']+)'", text.partition("; ")[2])
    assert named and named[-1] == "scud", text
    for given in named:
        assert world.submit(given).kind == "order.accepted", given
        _worked(world)
    world.run(700)
    assert _off_and_way(world)[0] > 150.0, text


@pytest.mark.parametrize("order", ["heave to", "lie a-try", "box her off"])
def test_the_xebec_under_after_sail_refused_is_told_what_lets_her_scud(order, tmp_path):
    """The xebec's shape in 36 knots, her fore lateen in: refused `heave to`, `lie a-try` or `box
    her off`, she is told her mizen and her main are to come in and then `scud`, and they serve.
    Old: "'scud' runs her before the wind instead", which left her 39 degrees off, going astern, and
    "'wear ship' fills her", which it does not always under after sail alone. With her fore lateen
    standing `scud` alone is named, or `wear ship`, as before."""
    from tests.test_lateen_gale import xebec_shape_doc

    world = _under_plain_sail(write_ship(xebec_shape_doc(), tmp_path, "xebec-shape"))
    _blow(world, 36.0)
    before = "Taken aback, 'wear ship' fills her."
    if order != "box her off":
        before = "; 'scud' runs her before the wind instead."
    assert world.submit(order).text.endswith(before)
    world.submit("take in the fore lateen")
    _worked(world)
    refused = world.submit(order).text
    named = re.findall(r"'([^']+)'", refused.partition("): ")[2])
    assert [n.lower() for n in named] == [
        "take in the mizzen lateen",
        "take in the main lateen",
        "scud",
    ], refused
    for given in named:
        assert world.submit(given).kind == "order.accepted", given
        world.run(300 if given != "scud" else 700)
    assert _off_and_way(world)[0] > 150.0
    # before the wind she has paid off, and is told of no order to
    assert world.submit("box her off").text.endswith("): She has no head yards to brace abox.")


@pytest.mark.parametrize(
    ("work", "named"),
    [
        (("trim sails",), ["take in the mizzen lateen", "take in the main lateen", "scud"]),
        (("take in the mizzen lateen",), ["take in the main lateen", "scud"]),
        (("take in the mizzen lateen", "take in the main lateen"), ["scud"]),
    ],
    ids=["a trim", "the mizen coming in", "both coming in"],
)
def test_what_lets_her_scud_is_named_with_work_in_hand_on_her_after_sail(work, named, tmp_path):
    """The same, two seconds after an order on the sails abaft: a trim takes nothing off her, and a
    sail coming in already is not named again. The orders named serve, given at once. Old: any work
    on one of them brought the old words back, "'scud' runs her before the wind instead" and "'wear
    ship' fills her", and given it she lay 33 to 45 degrees off, going astern."""
    from tests.test_lateen_gale import xebec_shape_doc

    world = _under_plain_sail(write_ship(xebec_shape_doc(), tmp_path, "xebec-shape"))
    world.submit("take in the fore lateen")
    _worked(world)
    _blow(world, 36.0)
    for order in work:
        assert world.submit(order).kind != "order.rejected"
    world.run(2)
    for asked in ("heave to", "lie a-try"):
        refused = world.submit(asked).text
        assert re.findall(r"'([^']+)'", refused.partition("): ")[2]) == named, refused
    if len(named) == 1:
        assert refused.endswith("once the mizzen lateen and the main lateen are in."), refused
    for order in named:
        assert world.submit(order).kind == "order.accepted", order
    world.run(1500)
    assert _off_and_way(world)[0] > 150.0


def test_a_wear_given_up_names_no_order_that_wants_head_yards(tmp_path):
    """The xebec's shape in 25 knots, her fore lateen in, cannot be worn: what the line names is
    taken from her and serves. Old: nothing was named, or "'Box her off' pays her head off and fills
    her", which was refused: "She has no head yards to brace abox."."""
    from tests.test_lateen_gale import xebec_shape_doc

    world = _under_plain_sail(write_ship(xebec_shape_doc(), tmp_path, "xebec-shape"))
    _blow(world, 25.0)
    world.submit("take in the fore lateen")
    _worked(world)
    n0 = len(world.log.all())
    world.submit("wear ship")
    for _ in range(1800):
        world.tick()
        failed = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.failed"]
        if failed:
            break
    named = re.findall(r"'([^']+)'", failed[0])
    assert named == ["Take in the mizzen lateen", "take in the main lateen", "scud"], failed
    for order in named:
        assert world.submit(order).kind == "order.accepted", order
        world.run(300 if order != "scud" else 700)
    assert _off_and_way(world)[0] > 150.0


def test_storm_staysails_still_coming_are_not_said_to_be_set():
    """`set the storm staysails` again five seconds after: the work is said to be in hand. Old:
    "The storm staysails are set already.", with neither of them bent."""
    world = _under_plain_sail(ROOT / "data" / "ships" / "frigate-36.yaml")
    _blow(world, 45.0)
    assert world.submit("set the storm staysails").kind != "order.rejected"
    world.run(5)
    assert world.submit("set the storm staysails").text == (
        "Order not carried out ('set the storm staysails'): The work given on the fore storm "
        "staysail and the mizzen storm staysail is in hand, and sets them."
    )
    # belayed, it is not in hand, and is taken again. Old: refused in those words for good
    assert world.submit("belay that").kind != "order.rejected"
    world.run(5)
    assert world.submit("set the storm staysails").kind != "order.rejected"
    _worked(world)
    assert all(sl.is_set for sl in storm.storm_staysails(world.ship))
