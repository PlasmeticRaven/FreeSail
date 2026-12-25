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
The measures, old beside new, are in docs/dev/TuningNotes.md, "X-9". Her shape (`xebec_shape_doc`)
stands for her where the rule alone is read; her two committed files are sailed, with the tartanes
and the polacres."""

from __future__ import annotations

import math
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from freesail import units
from freesail.api.session import make_world
from freesail.core.replay import trial_copy
from freesail.core.world import Scenario
from freesail.evolutions import scripts
from freesail.evolutions import trim as yard_trim
from freesail.evolutions.runner import Runner
from freesail.evolutions.scripts import READING_TACK_KN
from freesail.orders import verbs
from freesail.orders.errors import OrderError
from freesail.orders.navigation import put_about_choice
from freesail.ship.loader import load_ship, ship_from_dict
from freesail.ship.parts import HelmMode, LineState, SailState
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
    committed = (("xebec", 56.25), ("merchant-xebec", 56.25), ("tartane", 61.5), ("polacre", 62.4))
    for name, want in committed:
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


@pytest.mark.parametrize(
    "name, point",
    [
        ("tartane", 61.5),
        ("coastguard-tartane", 61.5),
        ("xebec", 56.25),
        ("merchant-xebec", 56.25),
    ],
)
@pytest.mark.parametrize("road", [(), ("trim for close hauled",)], ids=["alone", "trimmed-first"])
def test_x9_full_and_by_off_a_broad_reach_brings_her_by_the_wind(name, point, road):
    """The owner's road: off a broad reach, `full and by`, with `trim for close hauled` before it or
    not, brings her within four degrees of her own close-hauled point in a quarter of an hour, with
    way on her, and she goes about from there. Old: the tartanes 96 and 98 degrees off."""
    w = _off_a_broad_reach(name, 15.0)
    for order in road:
        assert w.submit(order).kind == "sail.trimmed"
        run(w, 60)
    assert _lies(w, "full and by", 900) == pytest.approx(point, abs=4.0)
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
        # old: 73.8 and 84.6; 64.1 and 74.9
        ("xebec", 12.0, 58.5, 61.0),
        ("merchant-xebec", 20.0, 59.0, 60.7),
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


@pytest.mark.slow
@pytest.mark.parametrize("name", ["xebec", "merchant-xebec"])
def test_x9_the_wind_risen_she_is_reduced_with_her_sheets_still_being_trimmed(name):
    """The wind come on from 15 knots to 35 and her sheets in hand: `reduce sail` is taken, and her
    main lateen, her largest, is the sail to come in, as soon as the hands are off its sheet."""
    w = _under_plain_sail(name, 15.0)
    _lies(w, "trim sails", 300)
    w.wind.follow(0.0, units.knots_to_ms(35.0))
    run(w, 120)
    assert w.submit("trim sails").kind == "sail.trimmed"
    run(w, 2)
    in_hand = w.ship.extra["evolutions"].instances
    assert "trim_lateen_sheet" in {i.evo.id for i in in_hand}
    assert w.submit("reduce sail").kind == "order.accepted"
    run(w, 5)
    in_hand = w.ship.extra["evolutions"].instances
    assert [i.subject_id for i in in_hand if i.evo.id == "take_in_lateen"] == ["main.lateen"]
    run(w, 900)
    assert w.ship.sails["main.lateen"].state in (SailState.IN_THE_GEAR, SailState.FURLED)
    assert w.ship.dyn.u > 0.0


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
    ship` waited 44 seconds in the tartane and 150 in the xebec, in fifteen knots. Behind a sail
    being taken in the watch goes on with the other sheets, as hands come free for them."""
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
    others = {"mizzen.lateen", "jib"} if order.startswith("take in") else set()
    assert {i.subject_id for i in _hauled_in_hand(w)} <= others
    given = [i for i in w.ship.extra["evolutions"].instances if i not in _hauled_in_hand(w)]
    assert not [i for i in given if i.waiting]
    assert not others or [i.subject_id for i in given] == ["main.lateen"]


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

    ship = load_ship("data/ships/xebec.yaml")
    suit = [sl for sl in ship.sails.values() if sl.in_place_of in ship.groups["plain sail"]]
    assert len(suit) == 3
    for sl in ship.sails.values():
        sl.state = SailState.SET if sl in suit else SailState.FURLED
    assert _degrees(ship) == pytest.approx(56.25)
    suit[0].state = SailState.FURLED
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


def test_x9_short_of_a_sail_a_sheet_hauled_flat_by_order_is_left_so():
    """The other way about: her jib in, the watch keeps her sheets eased for the helm, and `haul aft
    the mizen sheet` is let stand, though she luffs by it. It was let out again on the next second,
    with a routine line and no word that the order was undone."""
    w = _full_and_by("tartane", 15.0)
    assert w.submit("take in the jib").kind == "order.accepted"
    run(w, 900)
    mizen = w.ship.sails["mizzen.lateen"]
    eased = yard_trim.read_sheet(w.ship, mizen).angle
    assert w.submit("haul aft the mizen sheet").kind != "order.rejected"
    flat = yard_trim.read_sheet(w.ship, mizen).angle
    assert flat < eased - math.radians(10.0)
    run(w, 60)
    assert yard_trim.read_sheet(w.ship, mizen).angle == pytest.approx(flat)
    memo = w.ship.extra["hull"].extra["hauled_for_helm"]
    assert memo["others"] == ["mizzen.lateen"]
    assert w.submit("trim sails").kind == "sail.trimmed"
    run(w, 300)
    assert yard_trim.read_sheet(w.ship, mizen).angle > flat + math.radians(10.0)
    assert memo["others"] == []


@pytest.mark.slow
@pytest.mark.parametrize("name, kn", [("tartane", 30.0), ("coastguard-tartane", 25.0)])
def test_x9_kept_full_and_by_a_tartane_is_hove_to_and_fills_again(name, kn):
    """Her sheets hauled in by the watch for a nearer wind than she lies to in, `heave to` failed
    here: "Could not heave to: she would not lie to on the starboard tack". They are eased to the
    trim of a wind six points on the bow as she is laid to, and she lies there forereaching, and
    `fill away` fills her from it."""
    w = _full_and_by(name, kn)
    n0 = len(w.log.all())
    assert w.submit("heave to").kind == "order.accepted"
    run(w, 900)
    said = [(e.kind, e.text) for e in w.log.all()[n0:]]
    assert "ship.hove_to" in [kind for kind, _ in said], said
    assert not [text for kind, text in said if kind == "evolution.failed"]
    assert "Trimmed the mainsail and the mizen sheets to lie to." in [text for _, text in said]
    assert 5 * 11.25 < off_wind(w) < 7 * 11.25
    assert 0.0 < units.ms_to_knots(w.ship.dyn.u) < 1.5
    assert w.submit("fill away").kind == "order.accepted"
    run(w, 600)
    assert units.ms_to_knots(w.ship.dyn.u) > 3.0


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
# A tack refused for want of way (the lead's nudge 405)
# ---------------------------------------------------------------------------
NO_WAY_TO_STAY = "She has not way enough on her to stay: "
WEAR_ROUND = "; 'wear ship' brings her round."
SET_FIRST = "; 'wear ship' brings her round once the {} is set and she has way on her."
JIB_FIRST = SET_FIRST.format("jib")
FORE_FIRST = SET_FIRST.format("fore lateen")
MIZEN_IN = "; 'take in the mizzen lateen' lets her pay off, then 'scud'."
BOTH_IN = (
    "; 'take in the mizzen lateen' and 'take in the main lateen' let her pay off, then 'scud'."
)


@pytest.mark.parametrize(
    "name, kn", [("tartane", 6.0), ("coastguard-tartane", 6.0), ("xebec", 5.0), ("polacre", 5.0)]
)
def test_x9_refused_a_tack_for_want_of_way_she_is_told_the_wear_and_it_brings_her_round(name, kn):
    """By the wind in light airs a ship of whole lateens may never have the two knots a tack asks
    for (the tartanes in 7 and 8 knots of wind: under two). The refusal names `wear ship`, and given
    there it is taken and brings her round: worn, by the wind on the other tack, with way on. Old:
    the refusal named no order."""
    w = _under_plain_sail(name, kn)
    w.submit("trim sails")  # the tartanes are left without way as they make sail
    run(w, 600)
    for order in ("trim for close hauled", "full and by"):
        w.submit(order)
    run(w, 600)
    old = w.ship.dyn.tack
    refused = w.submit("tack ship")
    assert refused.kind == "order.rejected"
    assert NO_WAY_TO_STAY in refused.text and refused.text.endswith(WEAR_ROUND), refused.text
    start = w.clock.tick
    assert w.submit("wear ship").kind == "order.accepted"
    run(w, 1500)
    assert [e for e in w.log if e.tick > start and e.kind == "ship.wore"]
    assert w.ship.dyn.tack != old and off_wind(w) < 85.0
    assert units.ms_to_knots(w.ship.dyn.u) > 0.5


def test_x9_the_wear_is_named_only_where_it_would_be_taken_and_to_a_ship_of_lateens():
    """The wear asks for half a knot of way itself: with less, neither serves, and the refusal of
    the tack names no order. Nor does it to one going astern, where the wear is taken and failed the
    merchant xebec 4 times of 4, nor to a square rig, whose words are the trunk's."""
    for name, kn, named in (
        ("tartane", 1.0, True),
        ("tartane", 0.4, False),
        ("merchant-xebec", -0.9, False),
        ("frigate-36", 1.0, False),
    ):
        ship = load_ship(f"data/ships/{name}.yaml")
        runner = Runner(ship)
        ship.dyn.u, ship.dyn.speed = units.knots_to_ms(kn), units.knots_to_ms(abs(kn))
        with pytest.raises(OrderError, match=NO_WAY_TO_STAY) as refused:
            runner.start(ship, "tack", "ship")
        assert (WEAR_ROUND.rstrip(".") in str(refused.value)) == named, refused.value


# ---------------------------------------------------------------------------
# What that refusal names serves her when the hands are done (carried fault 362)
# ---------------------------------------------------------------------------
def _short_of_way(name: str, kn: float, taken_in: str, coming_in: str, wait: int, irons=False):
    """Her file by the wind under plain sail in 15 knots; so much wind comes on; the sails of
    `taken_in` are got in, and `coming_in` is `wait` seconds in hand. `irons`: her head is thrown
    into the wind before that last order and her way is off her, as a hard shift leaves her."""
    w = _under_plain_sail(name, 15.0)
    w.submit("brace sharp up on the starboard tack")
    for _ in range(5):
        w.submit("trim sails")
        run(w, 120)
    w.wind.follow(w.wind.base_direction, units.knots_to_ms(kn))
    w.scenario.wind_speed_kn = kn
    run(w, 120 if irons else 900)
    for sail in filter(None, taken_in.split(", ")):
        assert w.submit(f"take in the {sail}").kind == "order.accepted"
        run(w, 400)
    if irons:
        dyn = w.ship.dyn
        dyn.heading = w.wind.direction_from + 0.05
        dyn.u = dyn.v = dyn.r = 0.0
        run(w, 30)
    if coming_in:
        assert w.submit(f"take in the {coming_in}").kind == "order.accepted"
    run(w, wait)
    return w


def _told_for_want_of_way(w) -> str:
    """The end of the tack's refusal, behind her speed: what it names."""
    refused = trial_copy(w, raising=True).submit("tack ship")
    assert refused.kind == "order.rejected" and NO_WAY_TO_STAY in refused.text, refused.text
    return refused.text.partition(" kn through the water")[2]


def _hands_done(w) -> None:
    for _ in range(1200):
        if not any(i.subject_id in w.ship.sails for i in w.ship.extra["evolutions"].instances):
            return
        run(w, 1)
    raise AssertionError("the hands are not done in twenty minutes")


def _done_as_told(w, told: str) -> None:
    """Her captain does what the refusal names and nothing else, and waits where it says to. Told to
    wear, she comes round, and TEN MINUTES AFTER has way on her; told to scud, she runs before the
    wind."""
    orders = re.findall(r"'([^']+)'", told)
    assert orders, f"the refusal names nothing: {told!r}"
    if once := re.search(r" once the (.+?) is set", told):
        _hands_done(w)
        assert w.submit(f"set the {once[1]}").kind == "order.accepted"
        _hands_done(w)
        for _ in range(900 if "she has way on her" in told else 0):
            if units.ms_to_knots(w.ship.dyn.u) >= 0.6:
                break
            run(w, 1)
    start = w.clock.tick
    for order in orders:
        reply = w.submit(order)
        assert "reject" not in reply.kind, reply.text
    if orders[-1] == "wear ship":
        for _ in range(1500):
            if any(e.tick > start and e.kind == "ship.wore" for e in w.log):
                break
            run(w, 1)
        else:
            raise AssertionError("she has not worn in twenty-five minutes")
        run(w, 600)
    else:
        run(w, 1500)
        assert off_wind(w) > 135.0, told
    lies = f"{off_wind(w):.0f} degrees off, {units.ms_to_knots(w.ship.dyn.u):+.1f} kn; told{told}"
    assert units.ms_to_knots(w.ship.dyn.u) > 0.5, lies


@pytest.mark.parametrize(
    "name, kn, taken_in, coming_in, wait",
    [
        # her foremost mast's lateen is coming in, and a sail stands abaft it
        ("xebec", 7.0, "mainsail", "foresail", 3),
        ("merchant-xebec", 7.0, "mainsail", "foresail", 20),
        ("polacre", 7.0, "mainsail, main topsail, mizen topsail, jib", "foresail", 20),
        ("polacre-of-war", 5.0, "jib", "foresail", 3),
        ("tartane", 7.0, "jib", "mainsail", 3),
        ("coastguard-tartane", 5.0, "jib, topsail", "mainsail", 20),
        # a tartane's great lateen stands, with no head sail before it
        ("tartane", 7.0, "jib, topsail, mizen", "", 60),
        ("coastguard-tartane", 7.0, "topsail", "jib", 20),
    ],
)
def test_362_refused_a_tack_for_want_of_way_what_she_is_told_serves_her_when_the_hands_are_done(
    name, kn, taken_in, coming_in, wait
):
    """The words go by what will stand when the hands have in what they are taking in. Old: `wear
    ship` named in every one. She wore, or came round, and lay under what was left with sternway."""
    w = _short_of_way(name, kn, taken_in, coming_in, wait)
    _done_as_told(w, _told_for_want_of_way(w))


@pytest.mark.slow
@pytest.mark.parametrize(
    "name, kn, taken_in, coming_in, wait",
    [
        ("merchant-xebec", 20.0, "mainsail", "foresail", 60),
        ("xebec", 25.0, "", "foresail", 60),
        ("merchant-xebec", 35.0, "mizen", "foresail", 20),
        ("xebec", 45.0, "mainsail", "foresail", 3),
        ("polacre", 35.0, "jib", "foresail", 20),
        ("polacre-of-war", 45.0, "mainsail", "foresail", 3),
        ("polacre-of-war", 25.0, "foresail", "mainsail", 60),
        ("tartane", 45.0, "jib, topsail", "mainsail", 20),
        ("coastguard-tartane", 25.0, "topsail", "jib", 60),
    ],
)
def test_362_and_in_a_breeze_and_a_gale_her_head_thrown_into_the_wind(
    name, kn, taken_in, coming_in, wait
):
    """The same with her way off her in 20 to 45 knots, as the play's reader found it."""
    w = _short_of_way(name, kn, taken_in, coming_in, wait, irons=True)
    _done_as_told(w, _told_for_want_of_way(w))


@pytest.mark.slow
def test_362_and_done_as_she_was_told_when_the_foresail_is_in():
    """In 45 knots under all three lateens, her way off her. Old: the wear given when the foresail
    was in failed outright, "she would not come round, nor pay off"."""
    w = _short_of_way("xebec", 45.0, "", "", 0)
    w.ship.dyn.u = w.ship.dyn.v = w.ship.dyn.r = 0.0
    w.submit("take in the foresail")
    run(w, 3)
    told = _told_for_want_of_way(w)
    _hands_done(w)
    _done_as_told(w, told)


@pytest.mark.parametrize(
    "name, kn, standing, told",
    [
        ("xebec", 25.0, "fore.lateen main.lateen mizzen.lateen", WEAR_ROUND),
        ("xebec", 25.0, "main.lateen mizzen.lateen", BOTH_IN),
        ("xebec", 25.0, "mizzen.lateen", MIZEN_IN),
        ("xebec", 25.0, "", WEAR_ROUND),
        ("xebec", 10.0, "main.lateen mizzen.lateen", FORE_FIRST),
        ("polacre", 10.0, "mizzen.lateen main.topsail", FORE_FIRST),
        ("polacre", 25.0, "fore.lateen mizzen.lateen", WEAR_ROUND),
        ("polacre", 25.0, "jib mizzen.lateen", MIZEN_IN),
        ("polacre", 10.0, "jib mizzen.lateen", WEAR_ROUND),
        ("polacre", 25.0, "jib", WEAR_ROUND),
        ("tartane", 25.0, "main.lateen jib mizzen.lateen", WEAR_ROUND),
        ("tartane", 25.0, "main.lateen mizzen.lateen", JIB_FIRST),
        ("tartane", 25.0, "main.lateen", JIB_FIRST),
        ("tartane", 25.0, "main.lateen main.topsail", JIB_FIRST),
        ("tartane", 25.0, "main.topsail mizzen.lateen", MIZEN_IN),
        ("tartane", 10.0, "mizzen.lateen", JIB_FIRST),
        ("tartane", 10.0, "", JIB_FIRST),
    ],
)
def test_362_what_is_named_goes_by_what_stands_forward_and_abaft(name, kn, standing, told):
    ship = load_ship(f"data/ships/{name}.yaml")
    ship.dyn.u = ship.dyn.speed = units.knots_to_ms(1.0)
    ship.extra["true_wind_kn"] = kn
    for sid in standing.split():
        ship.sails[sid].state = SailState.SET
    with pytest.raises(OrderError, match=NO_WAY_TO_STAY) as refused:
        Runner(ship).start(ship, "tack", "ship")
    assert str(refused.value).endswith(f"kn through the water{told}"), refused.value


@pytest.mark.parametrize("lost", [SailState.UNBENT, SailState.BLOWN_OUT])
@pytest.mark.parametrize(
    "name, standing, told",
    [
        ("tartane", "main.lateen", "."),
        ("tartane", "mizzen.lateen", MIZEN_IN),
        ("xebec", "mizzen.lateen", MIZEN_IN),
    ],
)
def test_362_with_no_sail_that_can_be_set_first_none_is_named(name, standing, told, lost):
    """In ten knots, the jib or the fore lateen unbent or blown out: the sail abaft is to come in,
    as in a fresh breeze; and the tartane under her great lateen is told nothing."""
    ship = load_ship(f"data/ships/{name}.yaml")
    ship.dyn.u = ship.dyn.speed = units.knots_to_ms(1.0)
    ship.extra["true_wind_kn"] = 10.0
    ship.sails[standing].state = SailState.SET
    ship.sails["jib" if name == "tartane" else "fore.lateen"].state = lost
    with pytest.raises(OrderError, match=NO_WAY_TO_STAY) as refused:
        Runner(ship).start(ship, "tack", "ship")
    assert str(refused.value).endswith(f"kn through the water{told}"), refused.value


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


def _in_gusts(name: str, heading: float, kn: float, seed: int, hands: bool = True):
    """Her file steered `heading` in a gusty wind from north, plain sail ordered with all hands,
    or with the watch on deck alone."""
    w = make_world(
        seed,
        f"data/ships/{name}.yaml",
        Scenario(
            wind_from_deg=0.0,
            wind_speed_kn=kn,
            gustiness=0.3,
            variability=0.3,
            ship_heading_deg=heading,
            ship_speed_kn=5.0,
        ),
    )
    for order in ("call all hands", "set plain sail")[0 if hands else 1 :]:
        assert w.submit(order).kind != "order.rejected"
    return w


def _told_astern(w, seconds: int) -> list[str]:
    """Run till the line comes that she lies going astern, `seconds` at the most: what is said."""
    n0 = len(w.log.all())
    for _ in range(seconds):
        w.tick()
        said = [e.text for e in w.log.all()[n0:] if e.kind == "helm.box_off"]
        if said:
            return said
    return []


WEAR_FILLS = "Two minutes going astern and she has not paid off: 'wear ship' fills her."
TRIM_FILLS = "Two minutes going astern and she has not paid off: 'trim sails' fills her."
CLOSE_FILLS = (
    "Two minutes going astern and she has not paid off: "
    "'trim for close hauled' and then 'full and by' fill her."
)
CLOSE_MAY_FILL = (
    "Two minutes going astern and she has not paid off: "
    "'trim for close hauled' and then 'full and by' may fill her, but are not sure to."
)
BOX_FILLS = "Two minutes going astern and she has not paid off: 'box her off' fills her."
JIB_THEN_WEAR = WEAR_FILLS[:-1] + " once the jib is set."
WEAR_THEN_JIB = (
    "Could not wear: she would not come round, nor pay off. 'Set the jib' pays her head off and "
    "fills her."
)
IN_FIRST = (
    "Two minutes going astern and she has not paid off; 'take in the mizzen lateen' and "
    "'take in the main lateen' let her pay off, then 'scud'."
)


def _close_hauled(w, seconds: int) -> None:
    """What the line names a hull of lateens alone on a course, typed one after the other."""
    assert w.submit("trim for close hauled").kind == "sail.trimmed"
    run(w, 2)
    assert w.submit("full and by").kind == "helm.order"
    run(w, seconds)


@pytest.mark.slow
@pytest.mark.parametrize("heading", [292.5, 67.5])
@pytest.mark.parametrize("name", ["tartane", "coastguard-tartane"])
def test_188_caught_aback_on_a_course_she_is_told_what_fills_her_and_it_does(name, heading):
    """All plain sail set from bare poles on a course six points off in a gusty 12 knots, the
    tartanes were taken aback as their sails went up, lay going astern a knot for good and no line
    named an order. Told once, after two minutes of it, in words whose order fills her."""
    w = _in_gusts(name, heading, 12.0, seed=2)
    assert _told_astern(w, 1200) == [WEAR_FILLS]
    assert _told_astern(w, 300) == [], "said once an episode"
    assert units.ms_to_knots(w.ship.dyn.u) < 0.0, "left alone she fills, and the line is idle"
    assert w.submit("wear ship").kind == "order.accepted"
    run(w, 600)
    assert units.ms_to_knots(w.ship.dyn.u) > 1.5


@pytest.mark.slow
@pytest.mark.parametrize(
    ("kn", "seed", "hands"), [(18.0, 1, True), (18.0, 1, False), (40.0, 7, False)]
)
def test_188_the_trader_caught_making_sail_is_told_what_keeps_her_full(kn, seed, hands):
    """The merchant xebec, all plain sail set from bare poles by all hands or by her watch, in a
    fresh breeze and in a gale: she comes up with her sheets still eased and lay a knot astern for
    50 minutes and more, told nothing. `wear ship` does not fill her there, and `trim sails` alone
    fills her and lets her come up again on her course: the two orders named keep her sailing."""
    w = _in_gusts("merchant-xebec", 292.5, kn, seed, hands=hands)
    assert _told_astern(w, 1500) == [CLOSE_FILLS]
    worn = trial_copy(w)
    assert worn.submit("wear ship").kind == "order.accepted"
    run(worn, 900)
    assert units.ms_to_knots(worn.ship.dyn.u) < 0.0, "the wear serves her too, and could be named"
    _close_hauled(w, 1200)
    assert units.ms_to_knots(w.ship.dyn.u) > 4.0


SQUARE_CAUGHT = {
    "bilander": (292.5, 12.0, 2, True, True),
    "brig": (292.5, 18.0, 2, True, True),
    "hermaphrodite-brig": (292.5, 18.0, 1, True, False),
    "corvette-20": (292.5, 18.0, 1, False, True),
}


@pytest.mark.slow
@pytest.mark.parametrize("name", list(SQUARE_CAUGHT))
def test_214_a_square_rigged_ship_caught_making_sail_is_told_to_box_her_off_and_it_serves(name):
    """Carried fault 214: caught aback on her course six points off as her plain sail goes up, a
    square-rigged ship lay going astern for 5 to 30 minutes and no line named an order. She is
    told once, in the midst of making sail where it is still going up, and boxed off she fills."""
    heading, kn, seed, hands, going_up = SQUARE_CAUGHT[name]
    w = _in_gusts(name, heading, kn, seed, hands=hands)
    assert _told_astern(w, 1500) == [BOX_FILLS]
    work = [i.subject_id for i in w.ship.extra["evolutions"].instances]
    assert any(s in w.ship.sails for s in work) == going_up
    left = trial_copy(w)
    assert _told_astern(left, 120) == [], "said once an episode"
    assert w.submit("box her off").kind == "order.accepted"
    run(w, 600)
    assert units.ms_to_knots(w.ship.dyn.u) > 1.5


@pytest.mark.slow
def test_188_the_tartane_kept_full_and_by_is_told_the_wear_too():
    """Kept full and by in 15 knots and the wind come ahead three points, her way wavers about half
    a knot astern: the watch, which counts from a knot, says nothing, and she is told the wear."""
    w = _in_gusts("tartane", 292.5, 15.0, seed=37)
    run(w, 1200)
    assert w.submit("full and by").kind == "helm.order"
    run(w, 300)
    w.wind.follow(math.radians(-3 * 11.25), units.knots_to_ms(15.0))
    assert _told_astern(w, 1200) == [WEAR_FILLS]
    assert w.submit("wear ship").kind == "order.accepted"
    run(w, 600)
    assert units.ms_to_knots(w.ship.dyn.u) > 1.5


# Her sheets as they were left before X-9 (degrees off the centreline)
POLACRES_EASED = {
    "polacre": {"fore.lateen": 46.6, "mizzen.lateen": 48.1, "jib": 45.1},
    "polacre-of-war": {"fore.lateen": 47.5, "mizzen.lateen": 54.2, "jib": 50.9},
}


@pytest.mark.slow
@pytest.mark.parametrize("seed", [37, 38])
@pytest.mark.parametrize("name", list(POLACRES_EASED))
def test_209_close_hauled_and_then_full_and_by_the_polacres_keep_their_way(name, seed):
    """Carried fault 209, the ship session's road in 15 knots and gusts: plain sail set, the wind on
    the beam, `trim for close hauled` and then `full and by`. Before X-9 her lateens' sheets were
    left eased to 47 degrees and more, and she came up, stopped and lay 52 degrees off for good, a
    knot astern, told no order. Now she keeps her way. The same sheets let go to where they were
    left then, she lies so again, and the line names an order that gets her sailing."""
    w = _in_gusts(name, 265.0, 15.0, seed)
    run(w, 1200)
    for order, then in (("trim for close hauled", 420), ("full and by", 400)):
        assert w.submit(order).kind != "order.rejected"
        run(w, then)
    for _ in range(2000):
        w.tick()
        assert units.ms_to_knots(w.ship.dyn.u) > 1.5
    for sid, eased in POLACRES_EASED[name].items():
        yard_trim.set_sheet_angle(w.ship, w.ship.sails[sid], math.radians(eased))
    assert _told_astern(w, 1500) == [TRIM_FILLS]
    assert w.submit("trim sails").kind == "sail.trimmed"
    run(w, 600)
    assert units.ms_to_knots(w.ship.dyn.u) > 4.0


@pytest.mark.slow
@pytest.mark.parametrize("short", [(), ("fore lateen",), ("fore lateen", "mizzen lateen")])
@pytest.mark.parametrize("name", list(POLACRES_EASED))
def test_209_a_polacre_caught_on_her_course_is_told_the_wear_and_it_fills_her(name, short):
    """The wind come six points ahead of the course she steers, she lies going astern and is told
    what serves from there, which is not what serves her full and by; the same with her fore
    lateen in, and with both in, where she was told `box her off` as a square-rigged ship and lay
    without a knot and a half of way on 24 roads of 64 (X-9's first reader)."""
    w = _in_gusts(name, 292.5, 10.0, seed=37)
    run(w, 1200)
    for sail in short:
        assert w.submit(f"take in the {sail}").kind == "order.accepted"
    if short:
        run(w, 500)
        assert not any(w.ship.sails[sail.replace(" ", ".")].is_set for sail in short)
    w.wind.follow(math.radians(-6 * 11.25), units.knots_to_ms(10.0))
    assert _told_astern(w, 1200) == [WEAR_FILLS]
    assert w.submit("wear ship").kind == "order.accepted"
    run(w, 600)
    assert units.ms_to_knots(w.ship.dyn.u) > 1.5


@pytest.mark.slow
def test_188_told_by_the_watch_and_worn_she_is_told_again_when_she_next_lies_astern():
    """Kept full and by, the wind come ahead, the xebec is told `wear ship`, and it leaves her on a
    course with way on her. The watch's word that it had told her stood for good there, being
    taken back only while she is kept full and by, and caught again on that course she lay astern
    for 1,659 seconds of 1,800 and was told nothing (X-9's independent reader)."""
    w = _full_and_by("xebec", 15.0)
    w.wind.follow(math.radians(-7 * 11.25), units.knots_to_ms(15.0))
    (first,) = _told_astern(w, 1800)
    assert first == "Two minutes aback and she has not paid off: 'wear ship' fills her."
    assert w.submit("wear ship").kind == "order.accepted"
    run(w, 1200)
    assert w.ship.dyn.helm_mode is HelmMode.HEADING and w.ship.dyn.u > 1.0
    w.submit("trim sails")
    run(w, 600)
    side = -1.0 if w.ship.dyn.tack == "starboard" else 1.0
    ahead = w.wind.direction_from + side * math.radians(6 * 11.25)
    w.wind.follow(ahead, units.knots_to_ms(15.0))
    assert _told_astern(w, 1200) == [CLOSE_FILLS]


@pytest.mark.parametrize(
    "name, kn, taken_in, kept",
    [
        ("tartane", 7.0, "jib, topsail", ""),
        ("coastguard-tartane", 15.0, "jib, topsail, mizen", "full and by"),
        pytest.param("tartane", 20.0, "jib, topsail, mizen", "", marks=pytest.mark.slow),
        pytest.param("tartane", 27.0, "jib, topsail", "", marks=pytest.mark.slow),
        pytest.param("coastguard-tartane", 10.0, "jib, topsail", "", marks=pytest.mark.slow),
        pytest.param("coastguard-tartane", 27.0, "jib, topsail", "", marks=pytest.mark.slow),
    ],
)
def test_362_a_tartane_astern_under_her_great_lateen_is_told_of_her_jib_and_it_serves_her(
    name, kn, taken_in, kept
):
    """Her jib and topsail in, she lies going astern under her great lateen, which bears her off no
    better than a sail abaft. Old: "'wear ship' fills her", which failed there, and then "'Box her
    off' pays her head off and fills her", which failed too. Done as she is told now, by either
    line, she has way on her ten minutes after."""
    w = _short_of_way(name, kn, taken_in, "", 0, irons=True)
    if kept:
        w.submit(kept)
    assert _told_astern(w, 1500) == [JIB_THEN_WEAR]
    worn = trial_copy(w, raising=True)
    _done_as_told(w, JIB_THEN_WEAR)
    start = worn.clock.tick
    assert worn.submit("wear ship").kind == "order.accepted"
    for _ in range(1500):
        run(worn, 1)
        if given_up := [e.text for e in worn.log if e.tick > start and "Could not" in e.text]:
            break
    assert given_up == [WEAR_THEN_JIB]
    assert worn.submit("set the jib").kind == "order.accepted"
    run(worn, 600)
    assert units.ms_to_knots(worn.ship.dyn.u) > 0.5


def test_362_a_tartane_with_no_jib_that_can_be_set_is_named_no_order_there():
    """Nor is `wear ship` said to fill her where `box her off` is refused her, her yard gone."""
    for lost in (SailState.UNBENT, SailState.BLOWN_OUT):
        w, _memo, said = _two_minutes_astern("tartane", "main.lateen", "mizzen.lateen")
        for head_sail in scripts.head_sails_carried(w.ship):  # the storm jib is bent here too
            head_sail.state = lost
        assert said() == []
        assert scripts.lateen_wear_given_up(w.ship) == ", nor pay off"
        assert scripts.no_head_yards_words(w.ship) == scripts.NO_HEAD_YARDS
        w.ship.sails["jib"].state = SailState.FURLED
        words = f"{scripts.NO_HEAD_YARDS} 'Wear ship' fills her once the jib is set."
        assert scripts.no_head_yards_words(w.ship) == words


def _two_minutes_astern(name: str, *sails: str, mode: HelmMode = HelmMode.HEADING):
    """Her file under these sails, at the second that makes it two minutes going astern a knot, and
    what the line about it says then (`scripts._tell_her_astern`, asked alone, so that each thing
    that stops it is tried with nothing else in the way)."""
    w = make(f"data/ships/{name}.yaml", 292.5, 12.0, 4.0)
    for sl in w.ship.sails.values():
        sl.state = SailState.SET if sl.id in sails else SailState.FURLED
    w.ship.dyn.helm_mode = mode
    w.ship.dyn.u = -units.knots_to_ms(1.0)
    memo = {"astern_s": scripts.BOX_OFF_AFTER_S - 1.0}

    def said(**kw) -> list[str]:
        w.ship.drain_notes()
        scripts._tell_her_astern(w.ship, w.ship.extra["evolutions"], memo, 1.0, **kw)
        return [note[2] for note in w.ship.drain_notes()]

    return w, memo, said


TARTANE_SAILS = ("main.lateen", "mizzen.lateen", "jib")


def _anchored(w) -> None:
    w.ship.extra["ground_tackle"] = SimpleNamespace(anchors=[SimpleNamespace(down=True)])


@pytest.mark.parametrize(
    "stops",
    [
        pytest.param(lambda w: w.ship.extra.__setitem__("hove_to", {}), id="hove to"),
        pytest.param(lambda w: w.ship.extra.__setitem__("aground", True), id="aground"),
        pytest.param(_anchored, id="at anchor"),
        pytest.param(lambda w: w.ship.extra.__setitem__("helm_lost", True), id="helm shot away"),
        pytest.param(lambda w: w.submit("trim sails"), id="a trim in hand"),
        pytest.param(lambda w: w.submit("wear ship"), id="a manoeuvre in hand"),
        pytest.param(lambda w: w.submit("take in the mizen"), id="a lateen in hand"),
    ],
)
def test_188_each_thing_that_stops_the_line_of_a_ship_going_astern_and_counts_afresh(stops):
    """The line is for a ship left so: not lying to, at anchor or aground, her helm whole (every
    order it names is refused without it), and no work in hand that changes what serves. Each alone
    stops it, and the two minutes are counted afresh."""
    _w, memo, said = _two_minutes_astern("tartane", *TARTANE_SAILS)
    assert said() == [WEAR_FILLS]
    w, memo, said = _two_minutes_astern("tartane", *TARTANE_SAILS)
    stops(w)
    w.ship.dyn.helm_mode = HelmMode.HEADING
    assert said() == [] and "astern_s" not in memo


def test_188_she_is_told_from_half_a_knot_and_once_and_the_watchs_own_count_stands_for_it():
    """From half a knot astern; not while the watch counts her aback itself (`watched`), which has
    its own line, nor after that line; once, and again when she has had way on her since."""
    w, memo, said = _two_minutes_astern("tartane", *TARTANE_SAILS)
    w.ship.dyn.u = -units.knots_to_ms(0.4)
    assert said() == []
    w.ship.dyn.u = -units.knots_to_ms(0.6)
    assert said(watched=True) == []
    memo["boxed_off"] = True
    assert said() == []
    del memo["boxed_off"]
    assert said() == [WEAR_FILLS]
    assert said() == []
    w.ship.dyn.u = 0.5
    assert said() == [] and memo == {}
    w.ship.dyn.u = -units.knots_to_ms(1.0)
    memo["astern_s"] = scripts.BOX_OFF_AFTER_S
    assert said() == [WEAR_FILLS]


@pytest.mark.parametrize(
    "name, sails, mode, line",
    [
        ("brig", ("fore.topsail", "main.topsail"), HelmMode.HEADING, BOX_FILLS),
        ("brig", ("fore.topsail", "main.topsail"), HelmMode.FULL_AND_BY, None),
        ("brig", ("main.topsail",), HelmMode.HEADING, None),
        ("smack", ("main.sail", "jib"), HelmMode.HEADING, None),
        ("xebec", ("fore.lateen", "main.lateen", "mizzen.lateen"), HelmMode.HEADING, CLOSE_FILLS),
        ("xebec", ("main.lateen", "mizzen.lateen"), HelmMode.HEADING, IN_FIRST),
        ("xebec", ("fore.lateen", "main.lateen"), HelmMode.FULL_AND_BY, WEAR_FILLS),
        ("tartane", TARTANE_SAILS, HelmMode.FULL_AND_BY, WEAR_FILLS),
        ("tartane", ("main.lateen", "main.topsail"), HelmMode.HEADING, JIB_THEN_WEAR),
        ("tartane", ("main.lateen", "mizzen.lateen"), HelmMode.HEADING, JIB_THEN_WEAR),
        ("tartane", ("main.lateen", "mizzen.lateen"), HelmMode.FULL_AND_BY, JIB_THEN_WEAR),
        ("coastguard-tartane", ("main.lateen",), HelmMode.HEADING, JIB_THEN_WEAR),
        ("polacre", ("fore.lateen", "main.topsail"), HelmMode.HEADING, WEAR_FILLS),
        ("polacre", ("fore.lateen", "main.topsail"), HelmMode.FULL_AND_BY, TRIM_FILLS),
        ("polacre", ("main.topsail", "jib"), HelmMode.HEADING, WEAR_FILLS),
        ("polacre-of-war", ("main.topsail", "jib"), HelmMode.HEADING, WEAR_FILLS),
        ("tartane", ("main.topsail", "jib"), HelmMode.HEADING, WEAR_FILLS),
        ("polacre", ("main.topsail", "jib"), HelmMode.FULL_AND_BY, None),
        ("polacre", ("jib",), HelmMode.HEADING, None),
    ],
)
def test_188_209_214_the_order_named_goes_by_her_canvas_and_how_she_is_kept(
    name, sails, mode, line
):
    """What each is told two minutes astern. No order is named to a brig kept full and by, whom the
    watch boxes off itself, nor to a ship with no square sail set forward; a xebec short of her fore
    lateen is told what must come in first. A polacre goes by her rig, and is told the wear with
    her lateens in as with one standing (old: `box her off`)."""
    _w, _memo, said = _two_minutes_astern(name, *sails, mode=mode)
    assert said() == ([line] if line else [])


@pytest.mark.parametrize(
    "name, sails, line",
    [
        ("cutter", ("topsail", "main.sail", "jib"), CLOSE_MAY_FILL),
        ("topsail-schooner", ("fore.topsail", "main.sail", "jib"), CLOSE_MAY_FILL),
        ("privateer-schooner", ("fore.topsail", "main.sail", "jib"), CLOSE_MAY_FILL),
        ("hermaphrodite-brig", ("fore.topsail", "main.sail", "jib"), BOX_FILLS),
    ],
)
def test_214_a_fore_and_after_is_boxed_off_as_she_makes_sail_and_trimmed_when_caught_after(
    name, sails, line
):
    """X-9's independent reader's second finding. With yards on her foremost mast alone, and no work
    on her sails in hand, `trim for close hauled` and `full and by` served oftener than `box her
    off`, and in light airs not surely, so they are named and not promised (old: they "fill her");
    with her sails still going up it is the box, as before. The hermaphrodite brig, with a yard
    on her main mast to brace against them, is served by either, and keeps the box."""
    w, _memo, said = _two_minutes_astern(name, *sails)
    assert said() == [line]
    w, _memo, said = _two_minutes_astern(name, *sails)
    assert w.submit("take in the jib").kind != "order.rejected"
    assert said() == [BOX_FILLS]


@pytest.mark.parametrize("name", ["tartane", "coastguard-tartane"])
def test_188_a_tartane_whose_jib_is_not_trimmed_yet_is_told_to_trim(name):
    """X-9's independent reader's third finding: caught as she makes sail in 27 knots and more a
    tartane is served by `trim sails`, and with her sails trimmed and the wind come ahead by `wear
    ship`. Her jib's sheet parts the two: eased as it was set, or trimmed. Fallen off with the wind
    abaft her beam, the jib is trimmed so far off, and `wear ship` serves her."""
    for off, degrees, line in (
        (67.5, 60.0, TRIM_FILLS),
        (67.5, 56.0, TRIM_FILLS),
        (67.5, 52.0, WEAR_FILLS),
        (114.0, 60.0, WEAR_FILLS),
    ):
        w, _memo, said = _two_minutes_astern(name, *TARTANE_SAILS)
        jib = w.ship.sails["jib"]
        hauled = yard_trim.sheet_geometry(w.ship, jib).hauled_from_angle(math.radians(degrees))
        for sheet in w.ship.sheets_of(jib):
            sheet.state, sheet.hauled = LineState.BELAYED, hauled
        w.ship.dyn.apparent_wind_angle = math.radians(off)
        w.ship.dyn.apparent_wind_speed = units.knots_to_ms(27.0)
        assert said() == [line], (off, degrees)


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


# -- put about near a lee shore under her fore lateen alone (carried fault 217) -----------------

A_MILE_OFF_THE_LIZARD = {"lat_deg": 49.935, "lon_deg": -5.205}  # south of it, the wind at south


def _off_a_lee_shore(name: str, kn: float, sails: tuple[str, ...]):
    """Her file by the wind on the larboard tack a mile to windward of the Lizard, under `sails`."""
    w = make_world(
        7,
        f"data/ships/{name}.yaml",
        Scenario(
            wind_from_deg=180.0,
            wind_speed_kn=kn,
            gustiness=0.0,
            variability=0.0,
            position=A_MILE_OFF_THE_LIZARD,
            chart="channel-west",
            ship_heading_deg=247.5,
            ship_speed_kn=3.0,
        ),
    )
    for order in ("call all hands", *(f"set the {sail}" for sail in sails)):
        w.submit(order)
    run(w, 400)
    w.submit("full and by")
    run(w, 200)
    return w


NO_MAIN = "no sail is set on her main mast, and without it she is like to miss stays"


@pytest.mark.parametrize(
    "name, kn, sails",
    [
        ("xebec", 35.0, ("fore lateen",)),
        ("merchant-xebec", 30.0, ("fore lateen", "mizzen lateen")),
    ],
)
def test_217_a_xebec_with_no_main_is_worn_off_a_lee_shore_and_told_why(name, kn, sails):
    """Carried fault 217. With no sail on her main mast she has not the after sail to bring her
    through the wind: of 72 tacks at sea in 6 to 35 kn none brought her round. Near a lee shore
    `put her about` tacked her, "where wearing would lose the ground"; she missed stays, and in the
    gale was aground in 21 minutes. It wears her, says why, and she comes round; `tack ship`,
    obeyed, is told so and misses. With her main lateen set too she tacks as before, for the same
    land."""
    w = _off_a_lee_shore(name, kn, sails)
    land = w.readings.value("nearest_land")["metres"]
    assert land < 1.2 * units.NAUTICAL_MILE, land
    ordered = trial_copy(w)
    start = w.clock.tick
    assert w.submit("put her about").kind == "order.accepted"
    run(w, 1200)
    (said,) = [e.text for e in w.log if e.tick >= start and e.kind == "ship.put_about"]
    assert said == f"Put about: wearing, {NO_MAIN}."
    assert [e.kind for e in w.log if e.tick > start and e.kind == "ship.wore"], name
    run(ordered, 600)  # settled by the wind: before it the tack is refused, not close-hauled
    assert ordered.submit("tack ship").kind == "order.accepted"
    run(ordered, 900)
    assert _stays(ordered, start) == ["Missed stays"]
    warned = [e.text for e in ordered.log if e.tick >= start and e.kind == "ship.tack_warned"]
    if kn > READING_TACK_KN:
        assert len(warned) == 1 and warned[0].endswith(f"{NO_MAIN}: 'wear ship' serves."), warned
    beside = _off_a_lee_shore(name, kn, (*sails, "main lateen"))
    verb, why = put_about_choice(beside.ship)
    assert verb == "tack ship" and why.endswith("where wearing would lose the ground"), why


@pytest.mark.parametrize(
    "name, sails, chosen",
    [
        ("polacre", ("fore lateen",), "wear ship"),
        ("polacre-of-war", ("fore lateen", "jib"), "wear ship"),
        ("polacre", ("fore lateen", "mizzen lateen"), "tack ship"),
        ("polacre-of-war", ("fore lateen", "main topsail"), "tack ship"),
        ("tartane", ("mainsail",), "tack ship"),
        ("tartane", ("mainsail", "jib"), "tack ship"),
        ("tartane", ("mizen", "jib"), "tack ship"),
        ("xebec", ("mizzen lateen",), "tack ship"),
        ("coastguard-tartane", ("mainsail", "topsail"), "tack ship"),
        ("brig", ("fore topsail",), "tack ship"),
    ],
)
def test_217_near_a_lee_shore_the_turn_chosen_goes_by_the_masts_she_has_sail_on(
    name, sails, chosen
):
    """The polacres under the fore lateen, a jib with it or not, missed often and lost 1 to 4 km by
    it, where a wear lost 130 to 370 m; with the mizen lateen or a sail on the main they come round.
    The least mend first asked for, any ship of whole lateens with no sail set abaft her foremost
    mast, would have worn the tartanes under the great lateen and a jib or a topsail, who tack every
    time from 10 kn. The rule is for a ship with sail on her fore mast: the tartanes with their
    great lateen in, and the xebec under her mizen alone, choose as before. A ship with no whole
    lateen is not read here."""
    w = _off_a_lee_shore(name, 15.0, sails)
    verb, why = put_about_choice(w.ship)
    assert verb == chosen
    assert why == NO_MAIN if chosen == "wear ship" else why.endswith("would lose the ground"), why


def _reef(w, sid: str) -> str:
    """The reply to `reef the <sail>, one reef`, by her own name for it."""
    from freesail.evolutions.runner import part_name

    return w.submit(f"reef the {part_name(w.ship, sid)}, one reef").text


@pytest.mark.parametrize(
    "name",
    ["shape", *(pytest.param(n, marks=pytest.mark.slow) for n in ("xebec", "merchant-xebec"))],
)
def test_297_the_xebecs_are_told_the_small_lateen_that_shortens_her(name, tmp_path):
    """The owner's order at play, on the xebec's shape with her small lateens and on her two files:
    refused naming the shift, which given next is carried out. Old: "The fore lateen has no reef
    bands; it is set whole or not at all." """
    from tests.test_lateen_gale import write_ship, xebec_storm_doc

    path = f"data/ships/{name}.yaml"
    if name == "shape":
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
