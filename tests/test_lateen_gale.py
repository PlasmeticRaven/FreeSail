"""Package 90, the lead's nudge 180 (X6): `shorten sail` and `reduce sail` for a ship of whole
lateens with no reef.

A ship whose plain sail is whole lateens with no reef band (`storm.whole_lateens_unreefed`: the
xebec's three) has nothing on `shorten sail`'s list, no light sail, no reef and no course, and was
refused it ("there is nothing in this ship it applies to") while she lay over 40 degrees in 40
knots; `take in the mainsail` served (her report §15.3). The order now takes in her largest whole
lateen set by that order, at the next the next largest, and never her last
(`storm.lateen_reduction_lines`). Nothing new is built: the brails are `take in the mainsail`'s.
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
from pathlib import Path

import pytest
from rig_fixtures import polacre_probe_doc, tartane_probe_doc, write_ship, xebec_probe_doc

from freesail import units
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario
from freesail.evolutions.scripts import estimated_wind_from, has_whole_lateen
from freesail.orders import storm
from freesail.ship.loader import load_ship, ship_from_dict
from freesail.ship.parts import SailState

XEBEC_LATEENS = ("fore.lateen", "main.lateen", "mizzen.lateen")
# Her sweeps as the xebec's own file has them (sixteen, three men to each).
XEBEC_SWEEPS = {"number": 16, "men_each": 3, "thrust_n": 50, "power_w": 60, "tiring_h": 3.0}
# Her last sail kept, and the order that takes it in named.
LAST_SAIL = (
    "Order not carried out ('{order}'): Could not shorten sail: the mizzen lateen is the last sail "
    "she has set, and 'shorten sail' leaves it on her; 'take in the mizzen lateen' takes it in."
)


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
    left (her sails lifting, or aback under her mizen alone) is the helm's to answer, not this."""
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


def test_reduce_sail_takes_in_her_main_lateen_then_her_fore_and_never_her_last(in_a_gale):
    """The truth of X6's words: `reduce sail` takes in her main lateen by its brails; `shorten
    sail`, at the next, her fore; and at the next, and at every one after, her mizen is kept and
    the order refused in words that name the order that takes it in."""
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
        "Hands to the foresail brails.",
        "Took in the foresail; brailed up to its yard.",
    ]
    assert _set(world) == {"fore.lateen": False, "main.lateen": False, "mizzen.lateen": True}

    for order in ("shorten sail", "reduce sail", "take in sail", "snug her down"):
        result = world.submit(order)
        assert result.kind == "order.rejected"
        assert result.text == LAST_SAIL.format(order=order)
        world.run(60)
        assert _set(world) == {"fore.lateen": False, "main.lateen": False, "mizzen.lateen": True}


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


def test_with_no_sail_set_shorten_sail_is_refused_as_before(shape_file):
    """With nothing set there is nothing to shorten, and the words are the trunk's."""
    world = make_world(7, shape_file, _scenario(30.0))
    result = world.submit("shorten sail")
    assert result.kind == "order.rejected"
    assert result.text == (
        "Order not carried out ('shorten sail'): Could not shorten sail: there is nothing in this "
        "ship it applies to."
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
    assert reached == REACHED_BY_MORE_THAN_ONE_MAST & set(lateen_ships), reached
    assert {"tartane", "coastguard-tartane"} <= set(lateen_ships)
    assert not storm._of_more_than_one_mast(ship_from_dict(tartane_probe_doc(), "tartane"))
    assert storm._of_more_than_one_mast(ship_from_dict(polacre_whole_doc(), "polacre"))


def test_once_her_reefs_are_gone_reduce_sail_takes_in_her_fore_lateen_then_her_mizen(
    polacre_close_reefed, monkeypatch
):
    """The truth of nudge 182's words: her main topsail close-reefed and her course reefed,
    `reduce sail` takes in her largest whole lateen, her fore lateen (the foresail), by its brails;
    at the next, her mizen; and at the next the order is refused as before, with her square sail
    left on her. Old beside new: before, the first of them was refused in those same words with
    both lateens left set."""
    world = _from(polacre_close_reefed)
    n0 = len(world.log.all())
    assert world.submit("reduce sail").kind != "order.rejected"
    world.run(300)
    lines = _after(world, n0)
    assert "Hands to the foresail brails." in lines
    assert "Took in the foresail; brailed up to its yard." in lines
    assert _lateens_set(world) == {"fore.lateen": False, "mizzen.lateen": True}

    n0 = len(world.log.all())
    assert world.submit("shorten sail").kind != "order.rejected"
    world.run(300)
    lines = _after(world, n0)
    assert "Hands to the mizen brails." in lines
    assert "Took in the mizen; brailed up to its yard." in lines
    assert _lateens_set(world) == {"fore.lateen": False, "mizzen.lateen": False}

    refused = world.submit("reduce sail")
    assert refused.kind == "order.rejected"
    assert refused.text.startswith("Order not carried out ('reduce sail'): Could not shorten sail:")
    assert world.ship.sails["main.topsail"].is_set and world.ship.sails["main.course"].is_set

    # each refusal says what she stands under and names the order that serves (the lead's nudge
    # 263, `storm.beyond_the_list`): here her lateens in, the old rule's with them standing.
    # Before, the two were the same words, the list's lines alone, naming nothing that stood.
    beyond = "Could not shorten sail: nothing of its own is left to take in or reef, and she stands"
    assert beyond in refused.text and "the foresail" not in refused.text, refused.text
    old = _from(polacre_close_reefed)
    monkeypatch.setattr(storm, "_of_more_than_one_mast", lambda ship: False)
    before = old.submit("reduce sail")
    assert before.kind == "order.rejected"
    assert beyond in before.text and "the foresail" in before.text, before.text
    old.run(300)
    assert _lateens_set(old) == dict.fromkeys(POLACRE_LATEENS, True)


def test_the_tartane_is_outside_it_and_her_reduction_is_as_before():
    """The tartane, of one mast forward of her mizen: in 35 knots her `reduce sail`s reef her
    topsail and haul down her jib, and the next is refused, as before, with her two lateens left
    on her. The refusal's words moved (the lead's nudge 263; truths 7-741 and 7-742,
    `tests/test_shorten_sail_refusal.py`): it says what she stands under and names `reef the
    mainsail`, where it was "Could not shorten sail: 'reef the topsails, one reef': The main
    topsail is already close reefed (1 reef in)." before."""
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
        "to take in or reef, and she stands under the mainsail, the topsail close reefed and the "
        "mizen; 'reef the mainsail' reefs it."
    )
    assert world.ship.sails["main.lateen"].is_set and world.ship.sails["mizzen.lateen"].is_set
