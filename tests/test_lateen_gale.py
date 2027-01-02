"""Package 90, the lead's nudge 180 (X6): `shorten sail` and `reduce sail` for a ship of whole
lateens with no reef.

A ship whose plain sail is whole lateens with no reef band (`storm.whole_lateens_unreefed`: the
xebec's three) has nothing on `shorten sail`'s list, no light sail, no reef and no course, and was
refused it ("there is nothing in this ship it applies to") while she lay over 40 degrees in 40
knots; `take in the mainsail` served (her report §15.3). The order now takes in her largest whole
lateen set by that order, at the next the next largest, and never her last
(`storm.lateen_reduction_lines`); nor the one she bears away under, her fore, while any sail abaft
it stands (the lead's nudge 307: left under her mizen alone she went astern for good, and `scud`
did not serve). Nothing new is built: the brails are `take in the mainsail`'s.
No committed ship is such a ship, and every committed ship's reduction is as before.

The same rule, stated once with the xebec's (the lead's nudge 182): a ship of more than one mast
forward of her mizen (`storm._of_more_than_one_mast`) whose gale's reduction has nothing left of its
own (`storm.own_reduction_spent`: no reef, no course, no light sail; and none of the plan's own
lines) takes in her largest whole lateen, then the next, never her last sail. The polacre in 35
knots was refused her fourth `reduce sail` with her main topsail close-reefed and her 141 square
metre fore lateen set. The tartane, of one mast forward of her mizen, is outside it, and no
committed ship is reached.

Taken aback in a blow, such a ship has no head yards to box her off by, and `box her off` is
refused; the refusal names the order that fills her, `wear ship` (the lead's nudge 181).

Each test enters by the door the behaviour is met at: a ship file loaded as the game loads it and
an order given as a player gives it. Her shape is the xebec probe of `tests/rig_fixtures.py` as the
xebec's own file has her (`xebec_shape_doc`): her three lateens alone, dipping, with no reef band,
her plain sail, and sixteen sweeps on her (`tests/test_sweeps.py`).
"""

from __future__ import annotations

import io
import json
import math
from datetime import datetime
from pathlib import Path

import pytest
from rig_fixtures import polacre_probe_doc, tartane_probe_doc, write_ship, xebec_probe_doc

from freesail import units
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.evolutions import scripts
from freesail.evolutions.scripts import SCUD_NAMED_KN, estimated_wind_from, has_whole_lateen
from freesail.orders import storm
from freesail.ship.loader import load_ship, ship_from_dict
from freesail.ship.parts import SailState

XEBEC_LATEENS = ("fore.lateen", "main.lateen", "mizzen.lateen")
# Her sweeps as the xebec's own file has them (sixteen, three men to each).
XEBEC_SWEEPS = {"number": 16, "men_each": 3, "thrust_n": 50, "power_w": 60, "tiring_h": 3.0}
# Her last sail kept, and the order that takes it in named; in a gale, `scud` before it (the lead's
# nudge 303).
LAST_SAIL = (
    "Order not carried out ('{order}'): Could not shorten sail: the fore lateen is the last sail "
    "she has set, and 'shorten sail' leaves it on her{scud}; 'take in the fore lateen' takes it "
    "in."
)
SCUD = "; 'scud' runs her before the wind under the fore lateen"


def xebec_shape_doc() -> dict:
    """`xebec_probe_doc()` as the xebec's own file has her: her sails her three whole lateens
    alone, each dipping and with no reef band, her plain sail; the head sails and staysails, with
    their lines, groups, names and spares, gone; and sixteen sweeps, three men to each, shipped on
    each of her fits."""
    doc = xebec_probe_doc()
    drop = {s["id"] for s in doc["sails"] if s.get("class") != "lateen"}

    def names_one(obj) -> bool:
        text = json.dumps(obj)
        return any(f'"{d}"' in text or f'"{d}.' in text for d in drop)

    doc["sails"] = [s for s in doc["sails"] if s["id"] not in drop]
    for s in doc["sails"]:
        s["dipping"] = True
        s["reef_bands"] = 0
    doc["lines"] = [ln for ln in doc["lines"] if not names_one(ln)]
    groups = {k: [x for x in v if x not in drop] for k, v in doc["groups"].items()}
    gone = drop | {k for k, v in groups.items() if not v}
    doc["groups"] = {k: v for k, v in groups.items() if v}
    doc["groups"]["plain sail"] = list(XEBEC_LATEENS)
    doc["aliases"] = {k: v for k, v in doc["aliases"].items() if v not in gone}
    stores = doc["crew"]["stores"]
    stores["sails"] = [s for s in stores["sails"] if s["kind"] not in drop]
    doc["sweeps"] = dict(XEBEC_SWEEPS)
    for fit in (doc["armament"].get("fits") or {}).values():
        fit["sweeps"] = XEBEC_SWEEPS["number"]
    return doc


def _scenario(kn: float) -> Scenario:
    return Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=kn,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=67.5,
        ship_speed_kn=5.0,
    )


def _settle(path, kn: float) -> bytes:
    """Her plain sail set and trimmed, ten minutes close-hauled on the starboard tack."""
    world = make_world(7, path, _scenario(kn))
    for order in ("call all hands", "set plain sail"):
        world.submit(order)
    for i in range(600):
        if i == 300:
            world.submit("trim sails")
        world.tick()
    return replay.checkpoint_bytes(world)


def _from(settled: bytes):
    world = replay._Unpickler(io.BytesIO(settled)).load()
    replay._rebind(world)
    return world


def _after(world, n0: int) -> list[str]:
    """The lines of the order and its work since `n0`: what the sea does to her under what is
    left (her sails lifting) is the helm's to answer, not this."""
    kinds = ("order.accepted", "order.rejected", "evolution.started", "sail.taken_in")
    return [e.text for e in world.log.all()[n0:] if e.kind in kinds]


def _set(world) -> dict[str, bool]:
    return {sid: world.ship.sails[sid].is_set for sid in XEBEC_LATEENS}


@pytest.fixture(scope="module")
def shape_file(tmp_path_factory) -> Path:
    return write_ship(xebec_shape_doc(), tmp_path_factory.mktemp("xebec-shape"), "xebec-shape")


@pytest.fixture(scope="module", params=[30.0, 40.0], ids=["30kn", "40kn"])
def in_a_gale(request, shape_file) -> bytes:
    return _settle(shape_file, request.param)


# The committed files whose plain sail is whole lateens with no reef, so that their `shorten sail`
# reaches the new lines: the xebec's two, the shape the lines were written for (package 90, her
# builder, her files on the tree; old: none)
UNREEFED_LATEEN_FILES = {"merchant-xebec", "xebec"}


def test_the_committed_ships_of_whole_lateens_with_no_reef_are_the_xebecs():
    """The guard: of the committed files, those whose plain sail is whole lateens with no reef,
    whose `shorten sail` reaches the new lines, are the xebec's two (`UNREEFED_LATEEN_FILES`); no
    other committed ship's is, nor the tartane probe's (her topsail and her jib in her plain sail),
    nor the xebec probe as filed (her jibs in hers). Her shape is one. Renamed when her two files
    reached the tree, its body reading them by name (her builder; old:
    "test_no_committed_ship_is_a_ship_of_whole_lateens_with_no_reef", every file read as none,
    untrue with them on it)."""
    paths = sorted(Path("data/ships").glob("*.yaml"))
    assert len(paths) >= 22
    for path in paths:
        unreefed = bool(storm.whole_lateens_unreefed(load_ship(path)))
        assert unreefed == (path.stem in UNREEFED_LATEEN_FILES), path
    assert not storm.whole_lateens_unreefed(ship_from_dict(tartane_probe_doc(), "tartane"))
    assert not storm.whole_lateens_unreefed(ship_from_dict(xebec_probe_doc(), "xebec"))
    assert storm.whole_lateens_unreefed(ship_from_dict(xebec_shape_doc(), "xebec-shape"))


def _off_and_way(world) -> tuple[float, float]:
    """How far her head lies off the wind, degrees, and her way, knots."""
    rel = units.wrap_pi(world.ship.dyn.heading - world.wind.direction_from)
    return abs(units.rad_to_deg(rel)), units.ms_to_knots(world.ship.dyn.u)


def test_reduce_sail_takes_in_her_main_lateen_then_her_mizen_and_leaves_her_her_fore(in_a_gale):
    """The truth of X6's words, as the lead's nudge 307 corrects them: `reduce sail` takes in her
    main lateen by its brails; `shorten sail`, at the next, her mizen; and at the next, and at every
    one after, her fore is kept, the sail she bears away under, and the order refused in words that
    name the order that takes it in. She never goes astern, and `scud`, named from 34 knots, runs
    her. Old: her fore came in second and her mizen was left her, 65 to 98 degrees off and going
    astern a knot and more for as long as she was watched, `scud` leaving her so."""
    world = _from(in_a_gale)
    assert _set(world) == dict.fromkeys(XEBEC_LATEENS, True)

    n0 = len(world.log.all())
    assert world.submit("reduce sail").text == "Order: reduce sail."
    world.run(300)
    assert _after(world, n0) == [
        "Order: reduce sail.",
        "Hands to the mainsail brails.",
        "Took in the mainsail; brailed up to its yard.",
    ]
    assert world.ship.sails["main.lateen"].state is SailState.IN_THE_GEAR
    assert _set(world) == {"fore.lateen": True, "main.lateen": False, "mizzen.lateen": True}

    n0 = len(world.log.all())
    assert world.submit("shorten sail").text == "Order: shorten sail."
    world.run(300)
    assert _after(world, n0) == [
        "Order: shorten sail.",
        "Hands to the mizen brails.",
        "Took in the mizen; brailed up to its yard.",
    ]
    assert _set(world) == {"fore.lateen": True, "main.lateen": False, "mizzen.lateen": False}

    for order in ("shorten sail", "reduce sail", "take in sail", "snug her down"):
        result = world.submit(order)
        assert result.kind == "order.rejected"
        scud = SCUD if world.scenario.wind_speed_kn >= SCUD_NAMED_KN else ""
        assert result.text == LAST_SAIL.format(order=order, scud=scud)
        world.run(60)
        assert _set(world) == {"fore.lateen": True, "main.lateen": False, "mizzen.lateen": False}
        assert _off_and_way(world)[1] > 0.0
    assert world.submit("scud").kind == "order.accepted"
    world.run(900)
    off, way = _off_and_way(world)
    assert off > 150.0 and way > 0.0, (off, way)


def test_scud_reads_her_head_and_her_way_and_names_what_lets_her_pay_off(shape_file):
    """The lead's nudge 306 (carried fault 180): `scud`'s last line is read from how she lies. Her
    fore and main taken in by the player's own orders, she lies under her mizen alone in 35 knots
    and goes astern; `scud` does not put her before the wind, and says so, naming the orders that
    do; given next, they do. Old: "Scudding before it, the wind on the starboard quarter, ..." at
    `scud_timeout_s`, as she went astern."""
    world = _from(_settle(shape_file, 35.0))
    for order in ("take in the mainsail", "take in the foresail"):
        assert world.submit(order).kind == "order.accepted"
        world.run(300)
    off, way = _off_and_way(world)
    assert off < 100.0 and way < 0.0, (off, way)
    refused = world.submit("reduce sail").text
    assert "scud" not in refused, refused  # it would not serve her so
    n0 = len(world.log.all())
    assert world.submit("scud").kind == "order.accepted"
    world.run(700)
    assert not [e for e in world.log.all()[n0:] if e.kind == "ship.scudding"]
    (said,) = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.failed"]
    assert said.startswith("Could not bear up: she has not paid off, and lies "), said
    assert said.endswith(
        "° off the wind, going astern; 'take in the mizzen lateen' lets her pay off, then 'scud'."
    ), said
    n0 = len(world.log.all())
    for order, wait in (("take in the mizzen lateen", 300), ("scud", 900)):
        assert world.submit(order).kind == "order.accepted"
        world.run(wait)
    assert [e for e in world.log.all()[n0:] if e.kind == "ship.scudding"]
    off, way = _off_and_way(world)
    assert off > 150.0 and way > 0.0, (off, way)


def test_a_ship_with_no_head_yards_is_not_told_to_box_her_off(shape_file):
    """The lead's nudge 306: two minutes in irons or aback, kept full and by, a ship with no head
    yards is told what serves her. Under her mizen alone in 35 knots, the taking in of it. She is
    put in irons here: kept two points freer with her foremost lateen in (package 90, A8), she holds
    three knots under her mizen and does not come there of herself, as she did. Old:
    "Two minutes in irons, going astern, and she will not pay off: box her off!" and at once "Could
    not box her off: She has no head yards to brace abox. ..."."""
    world = _from(_settle(shape_file, 35.0))
    # from here on: on her course before it she lay astern, and was told what serves there (X-9)
    n0 = len(world.log.all())
    world.submit("keep her full and by")
    for order in ("take in the mainsail", "take in the foresail"):
        world.submit(order)
        world.run(300)
    assert units.ms_to_knots(world.ship.dyn.u) > 2.0
    world.ship.dyn.heading = units.wrap_2pi(world.wind.direction_from + units.deg_to_rad(10.0))
    world.ship.dyn.u = -units.knots_to_ms(1.5)
    for _ in range(1200):
        world.tick()
        said = [e.text for e in world.log.all()[n0:] if e.kind == "helm.box_off"]
        if said:
            break
    assert said and said[0].endswith(
        " and she has not paid off; 'take in the mizzen lateen' lets her pay off, then 'scud'."
    ), said
    assert not [e for e in world.log if "box her off" in e.text]


def test_reduce_sail_does_what_take_in_the_mainsail_does(in_a_gale):
    """Nothing new is built: from the same settle, `reduce sail` and `take in the mainsail` leave
    her the same five minutes on, her sails, her heel and her way."""
    worlds = {}
    for order in ("reduce sail", "take in the mainsail"):
        world = _from(in_a_gale)
        world.submit(order)
        world.run(300)
        worlds[order] = world
    a, b = worlds["reduce sail"], worlds["take in the mainsail"]
    assert {s: sl.state for s, sl in a.ship.sails.items()} == {
        s: sl.state for s, sl in b.ship.sails.items()
    }
    assert (a.ship.dyn.heel, a.ship.dyn.u, a.ship.dyn.heading) == (
        b.ship.dyn.heel,
        b.ship.dyn.u,
        b.ship.dyn.heading,
    )


def test_with_no_sail_set_shorten_sail_is_refused_saying_so(shape_file):
    """With nothing set there is nothing to shorten, and she is told so (the lead's nudge 303). Old:
    "there is nothing in this ship it applies to." """
    world = make_world(7, shape_file, _scenario(30.0))
    result = world.submit("shorten sail")
    assert result.kind == "order.rejected"
    assert result.text == (
        "Order not carried out ('shorten sail'): Could not shorten sail: she has no sail set."
    )


def test_taken_aback_box_her_off_is_refused_naming_the_wear_that_fills_her(shape_file):
    """Nudge 181: with no head yards, `box her off` is refused her taken aback, and the refusal
    names `wear ship`, which fills her: here, the wind shifted seven points through her bow in 30
    knots, she is full on a tack five minutes on at over three knots, with nothing aback in the
    five after. Before, "She has no head yards to brace abox." alone."""
    world = _from(_settle(shape_file, 30.0))
    wind = world.wind
    wind.follow(units.wrap_2pi(wind.base_direction + 7.0 * units.POINT), wind.base_speed)
    world.scenario.wind_from_deg = math.degrees(wind.base_direction)
    n0 = len(world.log.all())
    for _ in range(300):
        world.tick()
        if [e for e in world.log.all()[n0:] if e.kind == "ship.aback"]:
            break
    assert [e for e in world.log.all()[n0:] if e.kind == "ship.aback"]
    result = world.submit("box her off")
    assert result.kind == "order.rejected"
    assert result.text == (
        "Order not carried out ('box her off'): She has no head yards to brace abox. Taken aback, "
        "'wear ship' fills her."
    )
    assert world.submit("wear ship").kind == "order.accepted"
    world.run(300)
    m0 = len(world.log.all())
    world.run(300)
    rel = units.wrap_pi(estimated_wind_from(world.ship) - world.ship.dyn.heading)
    assert 40.0 <= abs(units.rad_to_deg(rel)) <= 110.0
    assert units.ms_to_knots(world.ship.dyn.u) >= 3.0
    assert not [e for e in world.log.all()[m0:] if e.kind == "ship.aback"]


def polacre_whole_doc() -> dict:
    """`polacre_probe_doc()` with her two lateens whole (dipping), as the polacre's own files have
    them: her fore lateen and her mizen, her square sail on her main mast between them."""
    doc = polacre_probe_doc()
    for s in doc["sails"]:
        if s.get("class") == "lateen" and not s.get("cut_at_mast"):
            s["dipping"] = True
    return doc


POLACRE_LATEENS = ("fore.lateen", "mizzen.lateen")


def _lateens_set(world) -> dict[str, bool]:
    return {sid: world.ship.sails[sid].is_set for sid in POLACRE_LATEENS}


@pytest.fixture(scope="module")
def polacre_close_reefed(tmp_path_factory) -> bytes:
    """The polacre probe, her lateens whole, settled under plain sail close-hauled in 35 knots and
    `reduce sail` given every four hundred seconds until her main topsail is close-reefed and her
    main course reefed: her lateens set through every one."""
    path = write_ship(polacre_whole_doc(), tmp_path_factory.mktemp("polacre-whole"), "polacre")
    world = _from(_settle(path, 35.0))
    topsail, course = world.ship.sails["main.topsail"], world.ship.sails["main.course"]
    assert topsail.reef_bands == 3 and course.reef_bands == 1
    for _ in range(6):
        if topsail.reefs >= topsail.reef_bands and course.reefs >= course.reef_bands:
            break
        assert world.submit("reduce sail").kind != "order.rejected"
        world.run(400)
        assert _lateens_set(world) == dict.fromkeys(POLACRE_LATEENS, True)
    assert topsail.reefs == 3 and course.reefs == 1
    assert storm.own_reduction_spent(world.ship)
    return replay.checkpoint_bytes(world)


# The committed files the rule of more than one mast reaches, by name: a ship's builder whose file
# it reaches adds her file here (the polacre's two, on the trunk since her merge at 74665df1).
# and the xebec's two, her fore and main lateens forward of her mizen (package 90, her builder;
# old: the polacre's two alone)
REACHED_BY_MORE_THAN_ONE_MAST = {"polacre", "polacre-of-war", "merchant-xebec", "xebec"}


def test_the_committed_files_the_rule_of_more_than_one_mast_reaches_are_the_ones_named():
    """The guard: of the committed ships with a whole lateen, those of more than one mast forward of
    her mizen are the ones named (`REACHED_BY_MORE_THAN_ONE_MAST`). The tartane and her coastguard
    sister have two (her main and her mizen), one by that count, and are outside it. The polacre
    probe, her lateens whole, is reached; and the xebec's two files, her fore and main lateens
    forward of her mizen (her builder; old: not on the tree). Renamed when the polacre's two files
    reached the trunk, its body reading them by name: its old name,
    "..._no_committed_ship_is_reached_by_the_rule_of_more_than_one_mast", was untrue with them on
    it."""
    paths = sorted(Path("data/ships").glob("*.yaml"))
    assert len(paths) >= 22
    lateen_ships, reached = [], set()
    for path in paths:
        ship = load_ship(path)
        if has_whole_lateen(ship):
            lateen_ships.append(path.stem)
            if storm._of_more_than_one_mast(ship):
                reached.add(path.stem)
    # the named files are on the trunk with their whole lateens, and are reached: before, the set
    # was read against the files' own lateens, so that it held if the polacres lost theirs (the
    # reader's minor finding on the words' hash)
    assert REACHED_BY_MORE_THAN_ONE_MAST <= set(lateen_ships), lateen_ships
    assert reached == REACHED_BY_MORE_THAN_ONE_MAST, reached
    assert {"tartane", "coastguard-tartane"} <= set(lateen_ships)
    assert not storm._of_more_than_one_mast(ship_from_dict(tartane_probe_doc(), "tartane"))
    assert storm._of_more_than_one_mast(ship_from_dict(polacre_whole_doc(), "polacre"))


def test_once_her_reefs_are_gone_reduce_sail_takes_in_her_mizen_and_her_fore_lateen_last(
    polacre_close_reefed, monkeypatch
):
    """The truth of nudge 182's words: her main topsail close-reefed and her course reefed,
    `reduce sail` takes in her mizen by its brails; the next is refused as before, with her square
    sail left on her, and names her square sail in turn; and once that is in, `reduce sail` takes in
    her fore lateen (the foresail), with her jib and her fore topmast staysail left to bear away
    under. Old beside new: before, the first of them was refused in those same words with both
    lateens left set.

    The order of the two moved with the lead's nudge 307 ("whatever she carries forward is the last
    to come in"): it was her fore lateen first, as the larger, then her mizen. Her head sails do not
    free it, for with one of them set and canvas abaft she went astern in a gale's gusts
    (`test_shorten_sail_refusal`, the polacres from 40 knots)."""
    world = _from(polacre_close_reefed)
    n0 = len(world.log.all())
    assert world.submit("reduce sail").kind != "order.rejected"
    world.run(300)
    lines = _after(world, n0)
    assert "Hands to the mizen brails." in lines
    assert "Took in the mizen; brailed up to its yard." in lines
    assert _lateens_set(world) == {"fore.lateen": True, "mizzen.lateen": False}

    refused = world.submit("reduce sail")
    assert refused.kind == "order.rejected"
    assert refused.text.startswith("Order not carried out ('reduce sail'): Could not shorten sail:")
    assert world.ship.sails["main.topsail"].is_set and world.ship.sails["main.course"].is_set
    assert world.ship.sails["fore.topmast_staysail"].is_set
    off, way = _off_and_way(world)
    assert off < 90.0 and way > 3.0, (off, way)
    # each refusal says what she stands under and names the order that serves (the lead's nudge
    # 263, `storm.beyond_the_list`): here her mizen in, the old rule's with both lateens standing.
    # Before, the two were the same words, the list's lines alone, naming nothing that stood.
    beyond = "Could not shorten sail: nothing of its own is left to take in or reef, and she stands"
    assert beyond in refused.text and "the mizen" not in refused.text, refused.text
    assert refused.text.endswith("'take in the mainsail' takes it in."), refused.text
    assert world.submit("take in the mainsail").kind == "order.accepted"
    world.run(300)
    refused = world.submit("reduce sail")
    assert refused.text.endswith("'take in the main topsail' takes it in."), refused.text
    assert world.submit("take in the main topsail").kind == "order.accepted"
    world.run(300)
    assert _lateens_set(world) == {"fore.lateen": True, "mizzen.lateen": False}

    # no sail abaft it stands now, and it comes in: her head sails are left to bear away under
    n0 = len(world.log.all())
    assert world.submit("shorten sail").kind != "order.rejected"
    world.run(300)
    lines = _after(world, n0)
    assert "Hands to the foresail brails." in lines
    assert "Took in the foresail; brailed up to its yard." in lines
    assert _lateens_set(world) == {"fore.lateen": False, "mizzen.lateen": False}
    assert world.ship.sails["fore.topmast_staysail"].is_set

    old = _from(polacre_close_reefed)
    monkeypatch.setattr(storm, "_of_more_than_one_mast", lambda ship: False)
    before = old.submit("reduce sail")
    assert before.kind == "order.rejected"
    assert beyond in before.text and "the mizen" in before.text, before.text
    old.run(300)
    assert _lateens_set(old) == dict.fromkeys(POLACRE_LATEENS, True)


def test_the_tartanes_great_lateen_is_outside_it_and_her_mizen_comes_in_with_her_jib():
    """The tartane, of one mast forward of her mizen: in 35 knots her `reduce sail`s take in her
    mizen, reef her topsail and haul down her jib, and the next is refused with her great lateen
    left on her whole. Her mizen was left on her too till the lead's nudges 306 and 307 ("her
    mizen first, her main lateen last"): with it standing and her jib in, she was taken aback in
    gusts (`tests/test_shorten_sail_refusal.py`). The refusal says what she stands under and names
    `reef the mainsail` (nudge 263; truths 7-741 and 7-742), where it was "Could not shorten sail:
    'reef the topsails, one reef': The main topsail is already close reefed (1 reef in)." before."""
    world = _from(_settle(Path("data/ships/tartane.yaml"), 35.0))
    refused = None
    for _ in range(5):
        result = world.submit("reduce sail")
        if result.kind == "order.rejected":
            refused = result
            break
        world.run(400)
    assert refused is not None
    assert refused.text == (
        "Order not carried out ('reduce sail'): Could not shorten sail: nothing of its own is left "
        "to take in or reef, and she stands under the mainsail and the topsail close reefed; 'reef "
        "the mainsail' reefs it."
    )
    assert world.ship.sails["main.lateen"].is_set and not world.ship.sails["mizzen.lateen"].is_set


# The xebec's findings 2 to 4 (the lead's nudges 286 and 287), on her shape: no jib named at her
# weighing, which she has not; `heave to` and `set the storm staysails` refused naming what serves,
# each given next and carried out.

XEBEC_SMALL = {"fore": "small foresail", "main": "small mainsail", "mizzen": "small mizen"}


def xebec_storm_doc() -> dict:
    """`xebec_shape_doc()` with her small lateens as her own file has them: each of 0.6 of its large
    one's area, of No. 1 canvas, unbent in the large one's place (`in_place_of`), her storm canvas,
    with its lines and its name, and a spare of each in her sail room."""
    doc = xebec_shape_doc()
    spares = []
    for sail in list(doc["sails"]):
        mast = sail["id"].split(".")[0]
        small = dict(
            sail,
            id=f"{mast}.small_lateen",
            area_m2=round(0.6 * sail["area_m2"]),
            canvas_no=1,
            bent=False,
            in_place_of=sail["id"],
        )
        spares.append(small)
        doc["lines"] += [
            dict(ln, id=ln["id"].replace(sail["id"], small["id"]), of=small["id"])
            for ln in list(doc["lines"])
            if ln.get("of") == sail["id"]
        ]
        doc["aliases"][XEBEC_SMALL[mast]] = small["id"]
        doc["crew"]["stores"]["sails"].append(
            {"kind": small["id"], "canvas_no": 1, "condition": 100}
        )
    doc["sails"] += spares
    doc["groups"]["storm canvas"] = [s["id"] for s in spares]
    return doc


def test_xebec_2_at_her_weighing_no_jib_is_named_and_she_is_got_under_way_under_her_lateens(
    tmp_path,
):
    """The xebec's finding 2, her weighing, and §38.7's first (the lead's nudge 290): a ship whose
    cast hoists nothing, having no jib, no topsail and no mainsail on a boom to cast by, nor a
    boat's lug, is cast by her helm, and once she has paid off her plain sail's whole lateens are
    hoisted on the lee side (`scripts._cast_lateens`): she is got under way under her own canvas,
    said so, and no jib is named.

    Before (b9e0762d): she was told to cast off the jib's gaskets, man its halliards, hoist it and
    draw it, and was said to be "under way ... under the jib" with no sail set; on her branch she
    went 0.69 kn astern and 600 s on nothing was said or set. On this hash's first commit
    (855c20a6), no jib named, "Under way ..., under bare poles" and still no sail set. Now, on her
    two files from Groix road, 600 s after she is under way: 0.76 kn and gathering way in 8 kn,
    4.85 in 12, 6.07 in 15, 8.04 in 20, nothing aback. Her shape here, whose lateens are drawn
    without their corners, is cast and set alike and is not asserted to sail off."""
    from tests.test_ports import GROIX_ROAD, at_anchor_in

    path = write_ship(xebec_shape_doc(), tmp_path, "xebec-shape")
    world = at_anchor_in(
        GROIX_ROAD,
        ship=str(path),
        chart="atlantic-east",
        wind_kn=12.0,
        start=datetime(1805, 6, 10, 14, 0),
    )
    n0 = len(world.log.all())
    assert world.submit("get under way").kind == "order.accepted"
    for _ in range(400):
        world.run(10)
        if [e for e in world.log.all()[n0:] if e.kind == "ship.under_way"]:
            break
    said = [e.text for e in world.log.all()[n0:] if e.kind.startswith(("evolution", "ship.under"))]
    assert not [t for t in said if "jib" in t], said
    lateens = "the foresail and the mainsail and the mizen"
    for line in (
        "Pawl the capstan; stopper the cable. Stations for making sail! Cast off the gaskets of "
        f"{lateens}; the halliards manned on deck.",
        "The cable is up and down.",
        "Helm a-lee for the stern-board.",
        f"She has paid off; right the helm, hoist away {lateens} to larboard.",
    ):
        assert line in said, (line, said)
    # the line itself, not the last said: the watch hauls her sheets in for the helm straight after
    # it (package 90, X-9), "Man the mainsail sheet."
    (under_way,) = [e.text for e in world.log.all()[n0:] if e.kind == "ship.under_way"]
    assert under_way.startswith(f"Under way on the starboard tack, under {lateens};"), under_way
    assert {sid for sid, sl in world.ship.sails.items() if sl.is_set} == set(XEBEC_LATEENS)


def test_xebec_3_heave_to_refused_names_scud_which_runs_her_before_the_wind(tmp_path):
    """The xebec's finding 3: `heave to` refused to a rig of whole lateens with no head sail and no
    braced yard names `scud`, which given next bears her up and runs her before the wind. Before:
    "She will not lie to under her lateens: there is no sail to bring her to.", refused ten times in
    her gale day with nothing named."""
    from tests.test_shorten_sail_refusal import _in_the_gale

    world, _refused = _in_the_gale(write_ship(xebec_shape_doc(), tmp_path, "xebec-shape"))
    reply = world.submit("heave to")
    assert reply.kind == "order.rejected"
    assert reply.text.endswith(scripts.LATEENS_WILL_NOT_LIE_TO)
    assert scripts.LATEENS_WILL_NOT_LIE_TO.endswith("; 'scud' runs her before the wind instead.")
    n0 = len(world.log.all())
    assert world.submit("scud").kind == "order.accepted"
    world.run(900)
    scudding = [e.text for e in world.log.all()[n0:] if e.kind == "ship.scudding"]
    assert scudding and scudding[0].startswith("Scudding before it"), scudding
    # her head and her way, not the line alone, which was said of her going astern (nudge 306)
    off, way = _off_and_way(world)
    assert off > 150.0 and way > 0.0, (off, way)


def test_xebec_4_storm_staysails_refused_names_her_sail_room_and_the_shift_that_serves(tmp_path):
    """The xebec's finding 4: `set the storm staysails` refused where she carries none says what her
    sail room holds in their stead, her small lateens fore and aft, and names the shift of the
    largest for its large one (`storm.no_storm_staysails`), which given next is carried out: the
    small mainsail bent and furled in the mainsail's place, and set at the next order; the refusal
    after it names the next. Before: "She carries no storm staysails in her sail room.", refused
    four times in her gale day with her small lateens lying unbent in it."""
    from tests.test_shorten_sail_refusal import _under_her_last_lateen

    world, _refused = _under_her_last_lateen(write_ship(xebec_storm_doc(), tmp_path, "xebec-storm"))
    ship = world.ship
    # "each to be bent", where 96ecd130 said "each bent" of spares in the sail room (the
    # follow-up's own reader, its finding 7)
    held = (
        "Order not carried out ('set the storm staysails'): She carries no storm staysails; her "
        "sail room holds the small foresail, the small mainsail and the small mizen, each to be "
        "bent in its large one's place"
    )
    refused = world.submit("set the storm staysails").text
    assert refused == f"{held}: 'shift the mainsail for the small mainsail' shifts it.", refused
    assert world.submit("shift the mainsail for the small mainsail").kind == "order.accepted"
    world.run(1200)
    assert ship.sails["main.small_lateen"].state is SailState.FURLED
    assert ship.sails["main.lateen"].state is SailState.UNBENT
    after = world.submit("set the storm staysails").text
    assert after == (
        "Order not carried out ('set the storm staysails'): She carries no storm staysails; her "
        "sail room holds the small foresail and the small mizen, each to be bent in its large "
        "one's place: 'shift the foresail for the small foresail' shifts it."
    ), after
    assert world.submit("set the small mainsail").kind == "order.accepted"


# The xebec's §38.7 (her builder's independent reader; the lead's nudge 290: "the engine's order
# words assume a square rig with head sails"), on her shape: each sentence said from the rig's own
# facts, and each order it names given next and carried out.


def test_38_7_heave_to_and_lie_a_try_with_nothing_set_name_scud(tmp_path):
    """`heave to` and `lie a-try` to a rig of whole lateens with no head sail and no braced yard
    aboard (`scripts.lateens_alone`), read from what she carries, so with her lateens furled as
    with them set: refused in the lateens' words, naming `scud`. Before, with nothing set (after
    `get under way` left her so): "No head sail is set to haul to windward, nor a topsail to lay
    aback." and "She has no topsail to lie a-try under.", naming sails she never has and no
    order."""
    from freesail.ship.parts import SailState

    path = write_ship(xebec_shape_doc(), tmp_path, "xebec-shape")
    world = make_world(7, str(path), _scenario(15))
    for sid in XEBEC_LATEENS:
        world.ship.sails[sid].state = SailState.FURLED
    heave = world.submit("heave to")
    assert heave.kind == "order.rejected" and heave.text.endswith(scripts.LATEENS_WILL_NOT_LIE_TO)
    a_try = world.submit("lie a-try")
    assert a_try.kind == "order.rejected"
    assert a_try.text.endswith(scripts.LATEENS_WILL_NOT_LIE_A_TRY), a_try.text
    assert world.submit("scud").kind == "order.accepted"


def test_38_7_her_storm_canvas_is_called_by_its_name_and_its_set_names_the_shift(tmp_path):
    """Her storm canvas (`xebec_storm_doc`): "the small lateens" is understood, and "the lateens"
    (a file group's sails alike but for their masts, called by that name's plural:
    `resolve._plural_of_alike`); `set` of a small lateen, unbent with its large one bent in its
    place, says so and names the shift that serves (`verbs._bent_in_its_place`). Given them all,
    `set` shifts them one at a time and sets them (package 90, A8; refused until then, "None of them
    is bent: her sail room holds ..."). Before: "There is no such part as the small lateens in this
    ship", the same of "the lateens", and "... is unbent; there is no sail on the yard. Bend one
    first" three times in one line, where `bend` is refused."""
    path = write_ship(xebec_storm_doc(), tmp_path, "xebec-storm")
    world = make_world(7, str(path), _scenario(15))
    for order in ("set plain sail",):
        world.submit(order)
    world.run(900)
    one = world.submit("set the small mainsail").text
    # both sails by her own names, as the order names them; 96ecd130 said "The main small lateen
    # is unbent, in the sail room, with the main lateen bent in its place; ..." (the follow-up's
    # own reader, its finding 7)
    assert one == (
        "Order not carried out ('set the small mainsail'): The small mainsail is unbent, in the "
        "sail room, with the mainsail bent in its place; 'shift the mainsail for the small "
        "mainsail' shifts it."
    ), one
    assert world.submit("take in the lateens").kind == "order.accepted"
    for order in ("set the storm canvas", "set the small lateens"):
        world = make_world(7, str(path), _scenario(15))
        world.submit("set plain sail")
        world.run(900)
        assert world.submit(order).kind == "order.accepted"
        world.run(4200)
        up = {sid for sid, sl in world.ship.sails.items() if sl.is_set}
        assert up == {"fore.small_lateen", "main.small_lateen", "mizzen.small_lateen"}, order


@pytest.mark.parametrize("which", ["foresail", "mainsail"])
def test_38_7_a_lateen_is_shifted_in_its_own_words(tmp_path, which):
    """A whole lateen shifted (`ShiftScript`): brailed up, its yard lowered on deck, unbent and the
    new one bent there and set, in those words, never "Aloft topmen; lay out, furl and unbend",
    "Clewed up" or "Swayed aloft". Her foremost shifted by the wind, her mizen is brailed up with
    it and set again after, and the first line says so (package 90, A8). Old: it named 'bear away
    two points', to keep her full while it is shifted; in 25 knots and over she went astern for
    twelve to twenty minutes whether it was given or not. Her mainsail shifted, a lateen set before
    it, no such line: she holds her course."""
    from tests.test_polacre import _settled

    world = _settled(str(write_ship(xebec_storm_doc(), tmp_path, "xebec-storm")), 15.0)
    n0 = len(world.log.all())
    assert world.submit(f"shift the {which} for the small {which}").kind == "order.accepted"
    keep = " Brail up the mizen with it, or her head comes up." if which == "foresail" else ""
    world.run(1500)
    said = [e.text for e in world.log.all()[n0:] if e.kind.startswith(("evolution", "sail."))]
    first = f"Stand by to shift the {which}! Brail it up and lower the yard on deck; unbend there."
    assert said[0] == first + keep, said[0]
    assert f"Brailed up the {which} to shift it." in said
    assert f"Lowered the yard on deck and unbent the {which}." in said
    assert f"Set the small {which} in the {which}'s place." in said
    again = ["Brailed up the mizen." in said, "Set the mizen again." in said]
    assert again == [which == "foresail"] * 2, said
    assert not [t for t in said if "Aloft topmen" in t or "Clewed up" in t or "Swayed aloft" in t]
    assert not [e for e in world.log.all()[n0:] if e.kind == "ship.aback"]


def test_38_7_the_gales_road_offers_her_storm_canvas_at_her_last_lateen(tmp_path):
    """Her main and mizen lateens taken in by name (the gale's own road led so before A8), the
    refusal at her last offers the storm canvas she carries, and the shift it names is carried out
    next (`storm._storm_canvas_offered`); it ends with her last lateen's own order, as before.
    Before, the road led her to bare poles and never offered her small lateens."""
    from freesail.ship.parts import SailState
    from tests.test_shorten_sail_refusal import _under_her_last_lateen

    world, refused = _under_her_last_lateen(write_ship(xebec_storm_doc(), tmp_path, "xebec-storm"))
    assert refused == (
        "Order not carried out ('reduce sail'): Could not shorten sail: the fore lateen is the "
        "last sail she has set, and 'shorten sail' leaves it on her; her sail room holds the small "
        "foresail, the small mainsail and the small mizen, each to be bent in its large one's "
        "place: 'shift the mainsail for the small mainsail' shifts it; 'scud' runs her before the "
        "wind under the fore lateen; 'take in the fore lateen' takes it in."
    ), refused
    assert world.submit("shift the mainsail for the small mainsail").kind == "order.accepted"
    world.run(1200)
    assert world.ship.sails["main.small_lateen"].state is SailState.FURLED
    assert world.submit("set the small mainsail").kind == "order.accepted"


# The follow-up's own independent reader (its read of 96ecd130), each finding pinned by the order a
# player gives.


@pytest.mark.parametrize(
    "path, orders",
    [
        ("data/ships/tartane.yaml", ("unbend the mainsail", "bend the mainsail")),
        ("data/ships/polacre.yaml", ("unbend the foresail", "bend the foresail")),
    ],
)
def test_reader_2_1_a_whole_lateen_is_unbent_and_bent_again(path, orders):
    """Its finding 1: the shift's first line (`ShiftScript.words`) was put on the sail work all
    three scripts share, so that `unbend` and `bend` of any whole lateen raised `AttributeError`
    (the tartane's mainsail, the polacre's foresail, every xebec's lateen). On the shift alone,
    they are carried out as on b9e0762d."""
    from freesail.ship.parts import SailState

    world = make_world(7, path, _scenario(10))
    sid = {"mainsail": "main.lateen", "foresail": "fore.lateen"}[orders[0].split()[-1]]
    for order, state in zip(orders, (SailState.UNBENT, SailState.FURLED), strict=True):
        assert world.submit(order).kind == "order.accepted"
        world.run(900)
        assert world.ship.sails[sid].state is state, order


def test_reader_2_2_a_shift_in_hand_is_never_named_again(tmp_path):
    """Its finding 2: the storm canvas's refusals never name a shift with work given on either sail
    (`storm.shift_that_serves` reads `_in_hand`). On her gale's road, the shift of her mainsail
    for the small one given and in hand, `set the storm staysails` names the next. Before, it named
    the same shift again, which given again failed: "Could not shift the mainsail: The mainsail is
    unbent; there is nothing to shift."."""
    from tests.test_shorten_sail_refusal import _under_her_last_lateen

    world, _refused = _under_her_last_lateen(write_ship(xebec_storm_doc(), tmp_path, "xebec-storm"))
    assert world.submit("shift the mainsail for the small mainsail").kind == "order.accepted"
    world.run(20)
    for order in ("set the storm staysails", "set the small mainsail"):
        said = world.submit(order).text
        assert "shift the mainsail for the small mainsail" not in said, (order, said)
    named = world.submit("set the storm staysails").text
    assert named.endswith("'shift the foresail for the small foresail' shifts it."), named
    # the whole of it set by one order, refused till A8: the two others follow, and the one in hand,
    # which was to be left furled as her mainsail was, is set when it is bent
    n0 = len(world.log.all())
    assert world.submit("set the storm canvas").kind != "order.rejected"
    world.run(1)
    said = " ".join(e.text for e in world.log.all()[n0:])
    assert "Not done" not in said and "The small mainsail will be set when it is bent." in said, (
        said
    )
    world.run(1200)
    assert world.ship.sails["main.small_lateen"].is_set and world.ship.sails["fore.lateen"].is_set
    world.run(3600)
    assert all(
        world.ship.sails[f"{mast}.small_lateen"].is_set for mast in ("fore", "main", "mizzen")
    )


def test_reader_2_3_the_luggers_named_shift_is_carried_out():
    """Its finding 3: the lugger's taille-vent, named "taille-vent", is found by the shift where the
    grammar hands it on as "taille vent" (`scripts._sail_named`, hyphens read as spaces), so that
    the shift `set the taille-vent`'s refusal names is carried out. Before, given, it was refused:
    "There is no sail called the taille vent to shift the mainsail for."."""
    from freesail.ship.parts import SailState

    world = make_world(7, "data/ships/lugger.yaml", _scenario(15))
    for order in ("call all hands", "set plain sail"):
        world.submit(order)
    world.run(600)
    refused = world.submit("set the taille-vent").text
    assert refused.endswith("'shift the mainsail for the taille-vent' shifts it."), refused
    assert world.submit("shift the mainsail for the taille-vent").kind == "order.accepted"
    world.run(1500)
    assert world.ship.sails["taille_vent"].state is not SailState.UNBENT


def test_reader_2_5_keep_her_away_is_said_of_a_rig_of_lateens_alone():
    """Its finding 5: the shift's line that names `bear away two points` is said only of a rig of
    whole lateens alone, measured so (`scripts.lateens_alone`). The polacre's foresail shifted by
    the wind, her main course and topsails before her mizen, is told nothing of it. Before: "With
    the foresail off she has no sail before her mizen", untrue of her."""
    from tests.test_polacre import _settled

    world = _settled("data/ships/polacre.yaml", 15.0)
    n0 = len(world.log.all())
    assert world.submit("shift the foresail for a new one").kind == "order.accepted"
    world.run(2)
    first = [e.text for e in world.log.all()[n0:] if e.kind == "evolution.started"]
    assert first and "bear away" not in first[0], first
