"""Package 90, X-9 (carried fault 160; the lead's nudge 295): a lateen ship's orders for the wind go
by her own rig. The owner, of the xebec at play on 21 December: "full and by, and trim for close
hauled, only brings the xebec barely close hauled, if at all."

Each order eased the other. `trim for close hauled` trimmed a lateen's sheet for the wind she had
and not for the point it names; the point was six points for every rig; and `full and by` left her
sheets wherever they stood, where the watch braces a square rig's yards up for the helm. Now her
close-hauled point is read from her canvas (`scripts.close_hauled_by_her_canvas`), her sheets are
trimmed for it, and the watch hauls them in for a helm kept full and by. Off a broad reach, her
sheets eased for it, the owner's xebec was left at 95 to 125 degrees by the two orders and missed
stays from there.
The measures, old beside new, are in docs/dev/TuningNotes.md, "X-9". The xebec's own files are not
on this branch: her shape (`xebec_shape_doc`) stands for her where the rule is read, and the
committed tartanes and polacres are sailed."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from freesail.evolutions import scripts
from freesail.evolutions import trim as yard_trim
from freesail.orders import verbs
from freesail.ship.loader import load_ship, ship_from_dict
from freesail.ship.parts import SailState
from tests.test_known_truths import make, off_wind, run
from tests.test_lateen_gale import xebec_shape_doc

SHIP_FILES = sorted(Path("data/ships").glob("*.yaml"))

# The nine square-rigged files: yards on two masts or more and no whole lateen
SQUARE = (
    "bilander",
    "brig",
    "corvette-20",
    "frigate-36",
    "merchant-brig",
    "razee-44",
    "seventy-four",
    "sixty-four",
    "three-decker",
)
HAUL_IN = "helm.haul_in"


def _under_plain_sail(name: str, kn: float):
    """Her file steered six points off a steady wind on the starboard tack, plain sail set."""
    w = make(f"data/ships/{name}.yaml", 292.5, kn, 5.0, seed=7)
    for order in ("call all hands", "set plain sail"):
        w.submit(order)
    run(w, 1800)
    return w


def _lies(w, order: str, seconds: int) -> float:
    """The order given and `seconds` run: her angle off the true wind, degrees."""
    reply = w.submit(order)
    assert reply.kind in ("sail.trimmed", "helm.order"), reply.text
    run(w, seconds)
    return off_wind(w)


def _stays(w, start: int) -> list[str]:
    """How each tack since `start` ended, by its words: "Tacked", "Missed stays", or "Missed stays
    and wore round", which is an event of the same kind as "Tacked"."""
    return [
        e.text.split(";")[0].split(":")[0]
        for e in w.log
        if e.tick > start and e.kind in ("ship.tacked", "ship.missed_stays")
    ]


def _degrees(ship) -> float:
    return math.degrees(scripts.close_hauled_by_her_canvas(ship))


def test_x9_close_hauled_is_read_from_the_canvas_she_has_set():
    """Six points for every sail that is no whole lateen, five for whole lateens, by the area set:
    the xebec's shape lies at five under her three, and at six with none set; the tartane and the
    polacre between them under plain sail. Old: six points for every rig."""
    ship = ship_from_dict(xebec_shape_doc(), "xebec-shape")
    assert _degrees(ship) == pytest.approx(67.5)  # nothing set
    for sail in ship.sails.values():
        if scripts.is_whole_lateen(sail):
            sail.state = SailState.SET
    assert _degrees(ship) == pytest.approx(56.25)
    for name, want in (("tartane", 61.5), ("polacre", 62.4)):
        ship = load_ship(f"data/ships/{name}.yaml")
        for sid in ship.groups["plain sail"]:
            ship.sails[sid].state = SailState.SET
        assert _degrees(ship) == pytest.approx(want, abs=0.1), name


def test_x9_no_ship_without_a_whole_lateen_has_another_point():
    """Every committed file with no whole lateen, all her sails set, is close-hauled where every
    other reading has her (`close_hauled_true_angle`), to the last figure."""
    read = 0
    for path in SHIP_FILES:
        ship = load_ship(path)
        if scripts.has_whole_lateen(ship):
            continue
        for sail in ship.sails.values():
            sail.state = SailState.SET
        assert scripts.close_hauled_by_her_canvas(ship) == scripts.close_hauled_true_angle(ship)
        read += 1
    assert read >= 20


def _off_a_broad_reach(name: str, kn: float):
    """Her file settled eleven points off a steady wind on the starboard tack, her sheets trimmed
    for it: the state the owner's xebec was in at each road to a missed stay."""
    w = make(f"data/ships/{name}.yaml", 236.25, kn, 5.0, seed=7)
    for order in ("call all hands", "set plain sail", "steer southwest by west"):
        w.submit(order)
    run(w, 1200)
    w.submit("trim sails")
    run(w, 300)
    assert off_wind(w) > 115.0
    assert all(math.degrees(s.sheet_angle) > 60.0 for s in scripts.whole_lateens_set(w.ship))
    return w


def _sheets_given(w) -> dict[str, float | None]:
    """Each sheet being trimmed, and the angle it was given."""
    return {
        i.subject_id: i.params["angle_deg"]
        for i in w.ship.extra["evolutions"].instances
        if i.evo.id.startswith("trim_") and i.evo.id.endswith("_sheet")
    }


def test_x9_trim_for_close_hauled_sheets_every_sail_for_the_point_with_a_whole_lateen_set():
    """Off a broad reach, `trim for close hauled` starts the tartane's jib and both her lateens for
    the point's wind. Old: every one for the wind at hand, no angle given. With her lateens alone
    given it, her jib left eased, she was driven up into the wind and lay at 35 degrees. The
    frigate's jibs and spanker are started as they were, with no angle."""
    w = _off_a_broad_reach("tartane", 15.0)
    assert w.submit("trim for close hauled").kind == "sail.trimmed"
    given = _sheets_given(w)
    assert set(given) == {"main.lateen", "mizzen.lateen", "jib"}
    wind = verbs.point_wind(w.ship, "close hauled", 1.0)
    for sid, angle in given.items():
        want = yard_trim.wanted_sheet_angle(w.ship.sails[sid].curve_class, wind)
        assert angle == pytest.approx(math.degrees(want), abs=0.01), sid
        assert angle < math.degrees(w.ship.sails[sid].sheet_angle) - 20.0, sid

    w = make("data/ships/frigate-36.yaml", 236.25, 15.0, 5.0, seed=7)
    for order in ("call all hands", "set plain sail", "steer southwest by west"):
        w.submit(order)
    run(w, 1200)
    w.submit("trim for close hauled")
    given = _sheets_given(w)
    assert given and set(given.values()) == {None}


@pytest.mark.parametrize("name", ["tartane", "coastguard-tartane"])
@pytest.mark.parametrize("road", [(), ("trim for close hauled",)], ids=["alone", "trimmed-first"])
def test_x9_full_and_by_off_a_broad_reach_brings_her_by_the_wind(name, road):
    """The owner's road: off a broad reach, `full and by`, with `trim for close hauled` before it or
    not, brings her within four degrees of her own close-hauled point in a quarter of an hour, with
    way on her, and she goes about from there. Old: 96 and 98 degrees off."""
    w = _off_a_broad_reach(name, 15.0)
    for order in road:
        assert w.submit(order).kind == "sail.trimmed"
        run(w, 60)
    assert _lies(w, "full and by", 900) == pytest.approx(61.5, abs=4.0)
    assert w.ship.dyn.speed > 1.5  # three knots
    start = w.clock.tick
    assert w.submit("tack ship and leave the lateens").kind == "order.accepted"
    run(w, 600)
    assert _stays(w, start) == ["Tacked"]


@pytest.mark.parametrize(
    "name, kn, full_and_by, trimmed",
    [
        # old: 76.0 and 82.0; 82.6 and 79.4
        ("tartane", 12.0, 64.6, 66.2),
        ("coastguard-tartane", 20.0, 63.5, 65.4),
        # the polacre's helmsman has his mark in her topsail, and full and by is as it was (75.3);
        # her sheets are trimmed for her own point (old: 62.6 too)
        ("polacre", 12.0, 75.3, 62.6),
    ],
)
def test_x9_the_two_orders_no_longer_bear_her_away(name, kn, full_and_by, trimmed):
    """`full and by`, then `trim for close hauled`, in a steady wind, plain sail, seed 7: where each
    leaves her off the true wind, to the degree. The watch says it once when it hauls her sheets
    in, and never in the polacre."""
    w = _under_plain_sail(name, kn)
    run_from = w.clock.tick
    _lies(w, "trim sails", 300)
    assert _lies(w, "full and by", 900) == pytest.approx(full_and_by, abs=1.0)
    said = [e for e in w.log if e.kind == HAUL_IN and e.tick > run_from]
    assert len(said) == (0 if name == "polacre" else 1), [e.text for e in said]
    assert _lies(w, "trim for close hauled", 600) == pytest.approx(trimmed, abs=1.0)


def test_x9_she_is_hauled_in_again_as_she_gathers_way_after_a_tack():
    """Told `full and by` as she comes round with little way, the watch hauls her sheets for the
    way she has, and again as her trim for the point comes in, said once: nine hundred seconds on
    no sheet stands eased past its trim. Hauled once, the xebec lay at 83 degrees."""
    w = _under_plain_sail("coastguard-tartane", 12.0)
    _lies(w, "full and by", 900)
    start = w.clock.tick
    assert w.submit("tack ship").kind == "order.accepted"
    for _ in range(80):
        run(w, 30)
        if [e for e in w.log if e.tick > start and e.kind == "ship.tacked"]:
            break
    came_round = w.clock.tick
    assert _lies(w, "full and by", 900) < 70.0
    for sail, angle, wanted in verbs.sheets_for_the_helm(w.ship):
        assert angle <= wanted + scripts.HAUL_FOR_HELM_RAD, sail.id
    assert len([e for e in w.log if e.kind == HAUL_IN and e.tick >= came_round]) <= 1


def _hauled_in_hand(w) -> list:
    return [i for i in w.ship.extra["evolutions"].instances if i.params.get(scripts.FOR_THE_HELM)]


@pytest.mark.parametrize(
    "order", ["tack ship and leave the lateens", "take in the mainsail", "steer southwest by west"]
)
def test_x9_the_watchs_haul_gives_way_to_an_order(order):
    """The haul is the watch's own tending (carried fault 108's kind): an order given while the
    sheets are coming in begins at once, and a course given her ends it. Before it gave way, `tack
    ship` waited 44 seconds in the tartane and 150 in the xebec, in fifteen knots."""
    w = _under_plain_sail("tartane", 12.0)
    _lies(w, "trim sails", 300)
    w.submit("full and by")
    for _ in range(60):
        run(w, 1)
        if _hauled_in_hand(w):
            break
    run(w, 5)
    assert _hauled_in_hand(w)
    assert w.submit(order).kind in ("order.accepted", "helm.order")
    run(w, 3)
    assert not _hauled_in_hand(w)
    assert not [i for i in w.ship.extra["evolutions"].instances if i.waiting]


# ---------------------------------------------------------------------------
# Short of a sail, and under other hands (the independent reader's findings 1 to 3 and 6)
# ---------------------------------------------------------------------------


def _full_and_by(name: str, kn: float):
    """By the wind under plain sail, trimmed, and kept full and by ten minutes."""
    w = _under_plain_sail(name, kn)
    _lies(w, "trim sails", 300)
    _lies(w, "full and by", 600)
    return w


def test_x9_short_of_a_sail_of_her_plain_sail_she_is_a_six_point_ship():
    """Her closer point is her whole suit's: the xebec's shape with any one of her three lateens
    in, and the tartane with her jib in or a small jib in its place, lie at six points. Under her
    suit of small lateens alone the xebec keeps her own."""
    ship = ship_from_dict(xebec_shape_doc(), "xebec-shape")
    lateens = [ship.sails[sid] for sid in ship.groups["plain sail"]]
    for sail in lateens:
        sail.state = SailState.SET
    assert _degrees(ship) == pytest.approx(56.25)
    for sail in lateens:
        sail.state = SailState.FURLED
        assert _degrees(ship) == pytest.approx(67.5), sail.id
        sail.state = SailState.SET

    ship = load_ship("data/ships/tartane.yaml")
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    assert _degrees(ship) < 63.0
    ship.sails["jib"].state = SailState.FURLED
    assert _degrees(ship) == pytest.approx(67.5)
    small = next(sl for sl in ship.sails.values() if sl.in_place_of == "jib")
    small.state = SailState.SET
    assert _degrees(ship) == pytest.approx(67.5)


@pytest.mark.parametrize("order", ["take in the jib", "shift the jib for the storm jib"])
def test_x9_her_jib_off_her_she_is_eased_and_keeps_her_way(order):
    """The tartane full and by in eighteen knots, her jib taken in, or shifted for the storm jib as
    `reef the jib` tells her: the watch eases the sheets it had hauled as soon as the sail is off
    her, and she stands on at about six points with her way. On the first of X-9's code she was
    taken aback within six minutes and lay at 31 to 44 degrees, going astern."""
    w = _full_and_by("tartane", 18.0)
    start = w.clock.tick
    assert w.submit(order).kind == "order.accepted"
    for _ in range(15):
        run(w, 60)
        assert w.ship.dyn.u > 1.5 and off_wind(w) > 60.0, (off_wind(w), w.ship.dyn.u)
    since = [e for e in w.log if e.tick > start]
    assert not [e for e in since if e.kind in ("ship.aback", "helm.box_off")]
    assert [e for e in since if e.text.endswith("for the helm, short of a sail.")]


def test_x9_a_sheet_eased_by_order_is_left_where_it_was_put():
    """Kept full and by, `ease the mizen sheet`: it stands eased for as long as she likes, and the
    watch keeps the others. `trim sails` hauls it in again, once, for the point she is kept at. On
    the first of X-9's code the watch had it back in on the next second, and said nothing."""
    w = _full_and_by("tartane", 12.0)
    mizen = w.ship.sails["mizzen.lateen"]
    hauled = yard_trim.read_sheet(w.ship, mizen).angle
    assert w.submit("ease the mizen sheet").kind == "line.eased"
    eased = yard_trim.read_sheet(w.ship, mizen).angle
    assert eased > hauled + math.radians(10.0)
    run(w, 900)
    assert yard_trim.read_sheet(w.ship, mizen).angle == pytest.approx(eased)
    memo = w.ship.extra["hull"].extra["hauled_for_helm"]
    assert memo["others"] == ["mizzen.lateen"]

    start = w.clock.tick
    assert w.submit("trim sails").kind == "sail.trimmed"
    run(w, 300)
    assert yard_trim.read_sheet(w.ship, mizen).angle == pytest.approx(hauled, abs=math.radians(2))
    assert memo["others"] == []
    manned = [e for e in w.log if e.tick > start and e.text == "Man the mizen sheet."]
    assert len(manned) == 1


def test_x9_a_sheet_that_cannot_be_trimmed_is_tried_once():
    """The tartane's idle jib sheet shot away while the jib was still being set, and she is kept
    full and by with that sail's sheet eased: the watch hauls in the others and leaves it. On the
    first of X-9's code it tried it each second, 552 notable lines in ten minutes."""
    from freesail.ship.parts import LineState

    w = _off_a_broad_reach("tartane", 12.0)
    idle = [s for s in w.ship.sheets_of(w.ship.sails["jib"]) if s.state is not LineState.BELAYED]
    assert len(idle) == 1
    idle[0].state = LineState.PARTED
    start = w.clock.tick
    w.submit("full and by")
    run(w, 600)
    since = [e for e in w.log if e.tick > start]
    assert len([e for e in since if e.kind == HAUL_IN]) == 1
    assert len([e for e in since if "parted" in e.text]) <= 1, len(since)
    assert "jib" in w.ship.extra["hull"].extra["hauled_for_helm"]["others"]


# ---------------------------------------------------------------------------
# What work in hand does to the sail (§45 of the xebec's report)
# ---------------------------------------------------------------------------


def test_every_evolution_worked_on_a_sail_is_sorted_by_what_it_does_to_it():
    """`reduce sail` and the refusals of the gale's road read what the work in hand leaves her
    under, so each evolution of a sail is one of three: it takes the sail off her, only handles
    it, or changes it and leaves it. A new one is sorted here. Old: any work on a sail had it off
    her, a sheet's trim with the rest."""
    from freesail.evolutions import registry
    from freesail.orders import storm

    sorts = (storm.TAKES_IT_OFF, storm.ONLY_HANDLES_IT, storm.CHANGES_IT)
    of_a_sail = {
        path.stem
        for path in Path("data/evolutions").glob("*.yaml")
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
    from tests.test_lateen_gale import write_ship

    path = write_ship(xebec_shape_doc(), tmp_path, "xebec-shape")
    w = make(str(path), 292.5, 15.0, 5.0, seed=7)
    w.submit("set plain sail")
    run(w, 900)
    runner = w.ship.extra["evolutions"]
    for sail in scripts.whole_lateens_set(w.ship):
        params = {"sail": sail.id, "angle_deg": 40.0, "side": None}
        runner.start(w.ship, "trim_lateen_sheet", sail.id, params)
    assert w.submit("reduce sail").kind == "order.accepted"
    run(w, 1)
    given = {(i.evo.id, i.subject_id) for i in runner.instances}
    assert ("take_in_lateen", "main.lateen") in given, given


def test_a_sail_being_reefed_is_given_work_and_does_not_come_off():
    """A reef in hand: the sail is not named again, and is not counted off her. Old: it was."""
    from freesail.orders import storm

    w = _under_plain_sail("brig", 15.0)
    w.submit("reef the main topsail, one reef")
    run(w, 5)
    assert storm._in_hand(w.ship) == {"main.topsail"}
    assert storm._coming_off(w.ship) == set()
    w.submit("take in the fore topgallant")
    run(w, 5)
    assert storm._coming_off(w.ship) == {"fore.topgallant"}


# ---------------------------------------------------------------------------
# A tack ordered with the wind abaft the beam (the lead's nudge 298)
# ---------------------------------------------------------------------------
LUFF_UP = "she is brought by the wind to go about."


def _steered_off(name: str, off: float):
    """Her file settled `off` degrees off a steady fifteen knots on the starboard tack, under plain
    sail trimmed for it."""
    w = make(f"data/ships/{name}.yaml", 360.0 - off, 15.0, 5.0, seed=7)
    for order in ("call all hands", "set plain sail"):
        w.submit(order)
    run(w, 1500)
    w.submit("trim sails")
    run(w, 300)
    assert off_wind(w) == pytest.approx(off, abs=3.0)
    return w


@pytest.mark.parametrize("name, off", [("polacre", 124.0), ("polacre-of-war", 107.0)])
def test_298_with_the_wind_abaft_the_beam_she_is_brought_by_the_wind_and_tacks(name, off):
    """`tack ship` with the true wind abaft her beam, let through because her sheets are eased for
    it: she is luffed up first, and says so, is ready about with the wind no further aft than her
    beam, and comes round. Old: ready about at once, and stays missed from both."""
    w = _steered_off(name, off)
    start = w.clock.tick
    assert w.submit("tack ship").kind == "order.accepted"
    ready = None
    for _ in range(80):
        run(w, 10)
        since = [e for e in w.log if e.tick > start]
        if ready is None and any(e.text.startswith("Ready about") for e in since):
            ready = off_wind(w)
        if _stays(w, start):
            break
    assert [e for e in since if e.text.endswith(LUFF_UP)], [e.text for e in since]
    assert ready is not None and ready <= 90.0
    assert _stays(w, start) == ["Tacked"]


def test_298_the_lugger_is_luffed_up_by_her_dipping_lugs():
    """The lugger, a point abaft the beam: told she is luffed up, she is, for the sheets of her
    dipping lugs are drawn with the rest, and she is ready about with the wind before her beam in
    under a minute. On the first of X-9's code the line was said, she stood on 384 metres at 98
    degrees, and was put about there when two minutes were up."""
    w = make("data/ships/lugger.yaml", 264.0, 10.0, 5.0, seed=7)
    for order in ("call all hands", "set plain sail"):
        w.submit(order)
    run(w, 1500)
    w.submit("trim sails")
    run(w, 300)
    assert off_wind(w) > 92.0
    start = w.clock.tick
    assert w.submit("tack ship").kind == "order.accepted"
    ready = None
    for _ in range(12):
        run(w, 5)
        if any(e.tick > start and e.text.startswith("Ready about") for e in w.log):
            ready = off_wind(w)
            break
    assert ready is not None and ready <= 88.0
    run(w, 400)
    assert _stays(w, start) == ["Tacked"]


def test_298_with_the_wind_before_the_beam_she_is_put_about_at_once_as_before():
    """The tartane with the wind half a point before her beam: ready about at once, not luffed."""
    w = _steered_off("tartane", 84.4)
    start = w.clock.tick
    assert w.submit("tack ship").kind == "order.accepted"
    run(w, 5)
    since = [e.text for e in w.log if e.tick > start]
    assert not [t for t in since if t.endswith(LUFF_UP)]
    assert [t for t in since if t.startswith("Ready about")], since


@pytest.mark.parametrize("off", [107.0, 124.0])
def test_298_a_ship_refused_off_the_wind_is_refused_as_she_was(off):
    """The frigate, whose yards are read and pass no eased sheet for close-hauled: refused in the
    words the owner settled on 29 November (carried fault 36)."""
    reply = _steered_off("frigate-36", off).submit("tack ship")
    assert reply.kind == "order.rejected"
    assert reply.text.endswith(
        "She is not close-hauled; bring her by the wind before going about."
    ), reply.text


# Each square rig after `full and by` and after `trim for close hauled`, in 12 and in 20 knots, to
# the tenth, measured on c8934de7 before X-9. The brig's in 12 knots is a fault of its own, older
# than this hash: she has fallen into the wind under `trim sails` and lies there with no way
SQUARE_LIES = {
    "bilander": ((69.4, 69.3), (68.7, 68.7)),
    "brig": ((43.8, 40.4), (70.7, 71.3)),
    "corvette-20": ((68.3, 68.3), (67.1, 67.5)),
    "frigate-36": ((67.6, 67.6), (66.5, 67.1)),
    "merchant-brig": ((71.7, 72.3), (71.0, 71.1)),
    "razee-44": ((65.2, 65.1), (64.9, 64.9)),
    "seventy-four": ((64.7, 64.6), (64.4, 64.3)),
    "sixty-four": ((63.9, 63.8), (63.7, 63.6)),
    "three-decker": ((64.1, 64.0), (63.8, 63.8)),
}


def test_x9_the_square_rigged_files_are_the_ones_named():
    """`SQUARE` is every committed file with yards on two masts or more and no whole lateen, so a
    new square-rigged ship is named here with her two figures."""
    found = set()
    for path in SHIP_FILES:
        ship = load_ship(path)
        if len(scripts._masts_with_yards(ship)) >= 2 and not scripts.has_whole_lateen(ship):
            found.add(path.stem)
    assert found == set(SQUARE) == set(SQUARE_LIES)


@pytest.mark.parametrize("name", SQUARE)
def test_x9_a_square_rig_lies_where_she_did(name):
    """The lead's bound: every square-rigged ship's figures for the two orders the same, to the
    degree; held here to a quarter of one, and no lateen's line said in her."""
    for kn, (full_and_by, trimmed) in zip((12.0, 20.0), SQUARE_LIES[name], strict=True):
        w = _under_plain_sail(name, kn)
        _lies(w, "trim sails", 300)
        assert _lies(w, "full and by", 900) == pytest.approx(full_and_by, abs=0.25), kn
        assert _lies(w, "trim for close hauled", 600) == pytest.approx(trimmed, abs=0.25), kn
        assert not [e for e in w.log if e.kind == HAUL_IN]


# ---------------------------------------------------------------------------
# A sail with no reef bands is told how she shortens it (the lead's nudge 297)
# ---------------------------------------------------------------------------


def _reef(w, sid: str) -> str:
    """The reply to `reef the <sail>, one reef`, by her own name for it."""
    from freesail.evolutions.runner import part_name

    return w.submit(f"reef the {part_name(w.ship, sid)}, one reef").text


def test_297_the_xebecs_shape_is_told_the_small_lateen_that_shortens_her(tmp_path):
    """The owner's order at play, on the xebec's shape with her small lateens: refused naming the
    shift, which given next is carried out. Old: "The fore lateen has no reef bands; it is set whole
    or not at all." """
    from tests.test_lateen_gale import write_ship, xebec_storm_doc

    path = write_ship(xebec_storm_doc(), tmp_path, "xebec-storm")
    w = make(str(path), 292.5, 12.0, 5.0, seed=7)
    w.submit("set plain sail")
    run(w, 900)
    said = _reef(w, "fore.lateen")
    assert said.endswith(
        "The foresail has no reef bands; it is shortened by the small foresail, in the sail room: "
        "'shift the foresail for the small foresail' shifts it."
    ), said
    assert w.submit("shift the foresail for the small foresail").kind == "order.accepted"
    run(w, 1200)
    assert w.ship.sails["fore.lateen"].state is SailState.UNBENT
    assert w.ship.sails["fore.small_lateen"].state is not SailState.UNBENT


@pytest.mark.parametrize("path", SHIP_FILES, ids=lambda p: p.stem)
def test_297_on_every_file_a_sail_with_no_bands_names_a_shift_only_where_one_serves(path):
    """Every sail bent and without reef bands, on every committed file: a smaller sail filed in its
    place and lying in the sail room (`in_place_of`, read from the file) is named with its shift,
    and the shift is carried out; every other keeps its old words."""
    w = make(str(path), 292.5, 8.0, 0.0, seed=7)
    ship = w.ship
    bare = [s for s in ship.sails.values() if not s.reef_bands and s.state is not SailState.UNBENT]
    for sail in bare:
        said = _reef(w, sail.id)
        smaller = [
            s
            for s in ship.sails.values()
            if s.in_place_of == sail.id and s.state is SailState.UNBENT and s.area_m2 < sail.area_m2
        ]
        if not smaller:
            assert "shift the" not in said, said
            continue
        assert "has no reef bands; it is shortened by the " in said, said
        order = said.split("'")[-2]
        assert w.submit(order).kind == "order.accepted", order
        run(w, 1500)
        assert sail.state is SailState.UNBENT, said
        assert smaller[0].state is not SailState.UNBENT, said
