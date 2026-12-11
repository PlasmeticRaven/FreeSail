"""The anchor and the cable in the physics (package 34; spec M5 §18; decision 30).

At anchor the ship is free in the water: the stream (`ship.extra["water"]`, the tide's
velocity over the ground, `world/tide.py`) and the wind on her hull and rig move her as
they move a ship under way, and the cable pulls at the hawse. The anchor lies where it
was let go, in the ship's own plane (`Anchor.ground_x`, `ground_y`, metres east and north
of the start), with the water over it the chart's depth and the tide (`Anchor.depth_m`,
which the World keeps up each minute). The cable between them hangs as a catenary with its
weight in the water and stretches as hemp (package 134, the owner's word of 11 December; carried
fault 40): the elastic catenary of a single mooring line (Faltinsen 1990, *Sea Loads on Ships and
Offshore Structures*, ch. 8; Irvine 1981, *Cable Structures*, ch. 1 and 2; the equations below are
stated as derived, `_hang`, `_lift_pull` and `span_m`, and checked by their limits in
`tests/test_anchor_cable_134.py`). Near the anchor it rides by the bight (Luce 1866 ch. XXXIV,
p. 574: "the vessel will swing without passing over her anchor, riding by the bight of the
cable"): the cable lies along the ground and hangs up and down to the hawse, and pulls nothing.
Further, it lifts off the ground toward the hawse and its horizontal pull grows as the hanging
part straightens, the anchor still pulled flat along the ground by the part lying there; further
yet, the whole cable is off the ground and the anchor is pulled upward as well. Hemp's stretch at
its breaking strain is a seventh to a fifth (Luce 1866, ch. IV, 'Rope', the Book of Allowances'
note: "It stretches from one seventh to one fifth ... before breaking"), so its axial stiffness
is the breaking strain over `CABLE_STRETCH_FRACTION`; and a little of hemp's own damping is
added (judgement) on the catenary's own stiffness so that she does not surge on it for ever. The
pull is applied at the hawse, half the waterline forward of the centre, so its athwartships part
swings her head to the pull: that is how she rides head to wind and tide.

The cable's weight: Falconer 1780, CABLE, p. 59 (Cadell's edition), the table of threads and
weights, a cable of 10 inches and 120 fathoms (p. 58) weighing 1,940 lb, the table running as
the square of the circumference; its share in the water `CABLE_WET_FRACTION`, a JUDGEMENT.

What is not modelled, and is said here as the approximation it is: the hawse is taken at the
water (its height over it, three to five metres in a ship of the line, is not added to the
depth); the part of the cable on the ground has no friction there and passes the whole of the
horizontal pull to the anchor; the stream does not act on the cable, nor does it bend; its
upward pull at the anchor and its downward pull at the hawse are not applied to the hull, which
has no heave or pitch to take them; and its drag through the water is the judged damping.

The holding: the pull on the anchor along the ground, against what it holds. An
Admiralty-pattern anchor holds some four times its weight in good ground (judgement,
`HOLDING_PER_WEIGHT`: a modern figure for the old pattern, not the period's, which judged
holding by the ship dragging and by the ground; Falconer 1780, ANCHOR-ground: "neither
too deep, too shallow, nor rocky"), less by the ground's kind (Steel 1794 vol. II, p.
292: in soft and oozy ground "anchors will not hold securely, but come home with little
wind"; in hard and rocky ground they "cannot have much hold"), and less as the cable's
angle at the anchor rises on a short scope (Lever 1808, 'Single Anchor', p. 97: with a
short scope "the angle between the cable and the surface of the bottom is rendered more
obtuse ... its effort is to lift the anchor upwards"; Luce 1866 ch. XXXIV, p. 568: "the
old rule for giving the proper scope to ride by, was three times the depth of water; but
a far safer rule would be five or even six times the depth"). When the pull exceeds the
holding the anchor comes home (Falconer 1780, HOME, p. 157: "said to come home when it loosens
from the ground, by the effort of the cable, and approaches the place where the ship floated"):
it is moved along the bottom toward the ship to the span at which the catenary's pull is what it
holds. It bites when she is brought up by it (Falconer 1780, BITE, p. 37: "to hold fast in the
ground"; `Anchor.brought_up`); one that has come home more than a fathom since it last held
`DRAG_SETTLE_S` after that is dragging (Falconer 1780, DRAGGING, p. 102: "trailing it along the
bottom, after it is loosened from the ground"), however long it took, and `Anchor.dragging` is
set for the World to say so (`judge_cables`). The cable's
tension is judged against its rating as every line is (spec §7.5, `physics/strain.py`'s
rule and constants): it wears above the rating, warns, and parts above half the breaking
strain by the strain stream's draw, when she is adrift.

Everything here is SI inside: metres, newtons, radians, seconds.
"""

from __future__ import annotations

import math
from typing import Any

from freesail import units
from freesail.physics import strain
from freesail.ship.graph import Ship
from freesail.ship.parts import Anchor, AnchorState, GroundTackle

__all__ = [
    "CABLE_DAMPING_FRACTION",
    "CABLE_KG_PER_M_PER_SQ_IN",
    "CABLE_STRETCH_FRACTION",
    "CABLE_WET_FRACTION",
    "DRAGGING_HOLD_FRACTION",
    "DRAG_HOLDS_AGAIN_S",
    "DRAG_REPORT_MIN_M",
    "DRAG_REPORT_S",
    "DRAG_HOME_M",
    "DRAG_SETTLE_S",
    "GROUND_HOLDING",
    "HAWSE_FRACTION",
    "HOLDING_PER_WEIGHT",
    "RIDING_SCOPE_PER_DEPTH",
    "SHORT_SCOPE_PER_DEPTH",
    "SHORT_STAY_SCOPE_PER_DEPTH",
    "TAUT_PULL_PER_DEPTH_WEIGHT",
    "TRIP_ANGLE_DEG",
    "brought_up_by",
    "cable_ea_n",
    "cable_forces",
    "cable_weight_n_per_m",
    "catenary",
    "ground_factor",
    "judge_cables",
    "scope_wanted_m",
    "span_m",
]

# What an anchor holds in good ground, as a multiple of its weight: judgement (a modern
# figure for the Admiralty pattern, which held poorly beside a patent anchor; the
# period's texts give no number).
HOLDING_PER_WEIGHT = 4.0
# The ground's share of that, by the words of the chart's bottom note (judgement on Steel
# 1794 vol. II p. 292 and Falconer 1780, ANCHOR-ground; the words are the notes' own).
GROUND_HOLDING: tuple[tuple[str, float], ...] = (
    ("rock", 0.3),
    ("stone", 0.4),
    ("ooze", 0.5),
    ("oozy", 0.5),
    ("weed", 0.6),
    ("shell", 0.6),
    ("gravel", 0.7),
    ("mud", 0.8),
    ("clay", 1.0),
    ("sand", 1.0),
    ("good ground", 1.0),
)
DEFAULT_GROUND_HOLDING = 0.9
# The cable's angle at the anchor at which it lifts the fluke out: judgement on Lever's
# words (above); the holding falls in a straight line from the horizontal to this.
TRIP_ANGLE_DEG = 35.0
# An anchor lifted past its tripping angle, or dragging on its side, still holds this
# part of its full holding (judgement: a quarter, about its own weight in good ground;
# an anchor coming home is not a free weight on the bottom).
DRAGGING_HOLD_FRACTION = 0.25
# An anchor that has bitten (`Anchor.brought_up`) is dragging once it has come home more than
# this since it last held DRAG_SETTLE_S (package 134, the owner's word of 11 December: a fathom,
# JUDGEMENT above the half metre a bite settles by), however long it took: a snub that moved it
# 113 m in 23 one-minute pieces, each under the minute's run that was asked before, was never
# "dragging". Before it has bitten the ground moves as it bites and nothing is said, unless it
# comes home further than the scope veered (JUDGEMENT: it has not bitten at all, it drives).
# `judge_cables` keeps the reckoning once a tick from what `cable_forces` did in its substeps.
DRAG_HOME_M = 1.8288
DRAG_SETTLE_S = 300.0
# While a dragging goes on the log says how far the anchor has come no oftener than this
# (package 37f; the brief's quarter of an hour), and only if it has come this much further
# since it last said (judgement: two fathoms, more than a snub moves it).
DRAG_REPORT_S = 900.0
DRAG_REPORT_MIN_M = 3.6576
# The log's "holds again" (package 37k; the review's G8, 37f's own note): only when the
# anchor has held this long, a quarter of an hour; an anchor that comes home again within
# it is the same dragging, one urgent line however often it relapses. The physics' flag
# (`Anchor.dragging`, what the reading says now) still falls after DRAG_SETTLE_S.
DRAG_HOLDS_AGAIN_S = 900.0
# The hemp cable's stretch at its breaking strain (Luce 1866, ch. IV: one seventh to one
# fifth); the axial stiffness follows.
CABLE_STRETCH_FRACTION = 0.15
# A hemp cable's weight in air for each square inch of its circumference, per metre (Falconer
# 1780, CABLE, p. 59, Cadell's edition: 10 inches and 120 fathoms (p. 58) weigh 1,940 lb, and
# the table runs as the square of the circumference): 0.0401 kg.
CABLE_KG_PER_M_PER_SQ_IN = 1940.0 * 0.45359237 / (120.0 * 1.8288) / 100.0
# The share of that weight the cable keeps in sea water: JUDGEMENT on tarred and soaked hemp at
# about 1.40 against the sea's 1.025 (hemp fibre alone near 1.48): 1 - 1.025 / 1.40.
CABLE_WET_FRACTION = 0.27
# The cable is said taut, she riding by it, while its horizontal pull is more than this part of
# the weight in the water of a depth of it (JUDGEMENT: the bight lifted from up and down; at it
# the hanging part leaves the hawse some 70 degrees from the horizontal). Below it she rides by
# the bight, "slack" in the readings, though the catenary pulls a little.
TAUT_PULL_PER_DEPTH_WEIGHT = 0.5
# Hemp's own damping, as a fraction of critical on the ship's surge mass: judgement, so
# that a ship brought up surges on her cable a few times and settles.
CABLE_DAMPING_FRACTION = 0.2
# The hawse-holes, where the cable leaves the ship: half the waterline forward of the
# centre (the stem; judgement).
HAWSE_FRACTION = 0.5
# The scope to ride by: five times the depth (Luce 1866 ch. XXXIV, p. 568, "a far safer
# rule would be five or even six times the depth"); the old rule of three (the same);
# a short stay, hove in for weighing, a cable and a half the depth (judgement on Luce's
# "the old rule for a short stay was, that the cable should be in a line with the fore
# topmast stay", ch. XXI, which at a frigate's rake is about that).
RIDING_SCOPE_PER_DEPTH = 5.0
SHORT_SCOPE_PER_DEPTH = 3.0
SHORT_STAY_SCOPE_PER_DEPTH = 1.5


def ground_factor(bottom: str) -> float:
    """The holding of a ground by the words of its bottom note: the mean of the grounds it
    names (package 37f; the review of gate 5c's playtests, 10.5). A note of two grounds,
    "rock and mud" in the Goulet, "sand and rock" at Roscoff, was held as the first word
    of the table found in it, which is the worst, bare rock, and the Goulet held a third
    of good ground where the pilot anchors on it. A rule, not a table: `GROUND_HOLDING`
    keeps its figures, each ground named counts once ("ooze" and "oozy" are one), and a
    note that names none of them is `DEFAULT_GROUND_HOLDING`."""
    words = (bottom or "").lower()
    found: dict[str, float] = {}
    for key, factor in GROUND_HOLDING:
        if key in words:
            found.setdefault(key[:3], factor)  # "ooze" and "oozy": one ground
    if not found:
        return DEFAULT_GROUND_HOLDING
    return sum(found.values()) / len(found)


def scope_wanted_m(depth_m: float, per_depth: float = RIDING_SCOPE_PER_DEPTH) -> float:
    """The cable a depth wants, in metres."""
    return per_depth * max(depth_m, 0.0)


def holding_n(anchor: Anchor, angle_rad: float) -> float:
    """What the anchor holds along the ground now, in newtons."""
    lift = max(0.0, 1.0 - math.sin(max(angle_rad, 0.0)) / math.sin(math.radians(TRIP_ANGLE_DEG)))
    lift = max(lift, DRAGGING_HOLD_FRACTION)
    return HOLDING_PER_WEIGHT * anchor.weight_kn * 1000.0 * ground_factor(anchor.bottom) * lift


def hawse_position(ship: Ship) -> tuple[float, float]:
    d = ship.dyn
    lever = HAWSE_FRACTION * ship.hull.length
    return d.x + math.sin(d.heading) * lever, d.y + math.cos(d.heading) * lever


def cable_weight_n_per_m(anchor: Anchor) -> float:
    """The cable's weight in the water, newtons a metre: Falconer's table by its circumference,
    its wet share `CABLE_WET_FRACTION` (0.106 N a metre for each square inch: the frigate's
    19-inch cable 38 N, the cutter's 9.5-inch 9.6 N)."""
    c = max(float(anchor.cable_in), 0.5)
    return CABLE_KG_PER_M_PER_SQ_IN * c * c * CABLE_WET_FRACTION * units.G


def cable_ea_n(anchor: Anchor) -> float:
    """The cable's axial stiffness, newtons: its breaking strain over `CABLE_STRETCH_FRACTION`
    (the straight spring before package 134 had k = EA / scope)."""
    breaking = strain.CARRY_AWAY_RATIO * anchor.cable_kn * 1000.0
    return max(breaking, 1.0) / CABLE_STRETCH_FRACTION


# The catenary's solutions are taken to these (metres, and newtons as a part of the pull), and
# are pure functions of their arguments: no state is kept between substeps, so that a world run
# on from a checkpoint pulls as the one that wrote it did.
_SPAN_TOL_M = 1e-7
_ITER_MAX = 200


class CatenaryUnsolved(ArithmeticError):
    """The catenary was not solved to its tolerance: raised, never a wrong pull returned."""


def _asinh(x: float) -> float:
    """asinh written by `log` and `sqrt` (package 134, the lead's ruling: `math.asinh` was never
    among the functions the game called, and is not in package 128's census of the two Linux
    systems; `log` there answered alike in 20,000 arguments and `sqrt` is exact by IEEE 754)."""
    if x < 0.0:
        return -_asinh(-x)
    return math.log(x + math.sqrt(x * x + 1.0))


def _hang(H: float, w: float, h: float, ea: float) -> float:
    """The length of cable hanging from the hawse to where it touches the ground, with the
    horizontal pull H, in depth h: the root of sqrt(a^2 + s^2) - a + w s^2 / (2 EA) = h, a = H/w
    (the elastic catenary with no pull up at its foot, its own stretch under its weight
    included). Increasing in s; Newton from the inelastic root sqrt(h^2 + 2 h a), which lies
    above it (the stretch term is positive there), so that each step falls toward it."""
    a = H / w
    s = math.sqrt(h * h + 2.0 * h * a)
    for _ in range(_ITER_MAX):
        r = math.sqrt(a * a + s * s)
        g = r - a + w * s * s / (2.0 * ea) - h
        dg = s / r + w * s / ea
        step = g / dg
        s -= step
        if s <= 0.0:
            s = 0.5 * (s + step)
        if abs(step) <= _SPAN_TOL_M * 1e-2:
            return s
    raise CatenaryUnsolved(f"hanging length at H={H!r}, w={w!r}, h={h!r}, EA={ea!r}")


def _lift_height(H: float, va: float, w: float, length: float, ea: float) -> float:
    """The height of the hawse over the anchor of a cable wholly off the ground, horizontal pull
    H and upward pull va at the anchor: a[sqrt(1 + ((va + wL)/H)^2) - sqrt(1 + (va/H)^2)] +
    (va L + w L^2 / 2) / EA (Irvine 1981's elastic catenary, the anchor at its foot)."""
    a = H / w
    t = va + w * length
    return (
        math.sqrt(a * a + (t / w) ** 2)
        - math.sqrt(a * a + (va / w) ** 2)
        + (va * length + 0.5 * w * length * length) / ea
    )


def _lift_pull(H: float, w: float, h: float, length: float, ea: float) -> float:
    """The upward pull at the anchor of a cable wholly off the ground with horizontal pull H in
    depth h: the root in va >= 0 of `_lift_height` = h, which increases with va. Bracketed and
    stepped by Newton, by halves where Newton leaves the bracket."""
    if _lift_height(H, 0.0, w, length, ea) >= h:
        return 0.0
    lo, hi = 0.0, max(w * length, H, 1.0)
    while _lift_height(H, hi, w, length, ea) < h:
        lo, hi = hi, hi * 2.0
        if hi > 1e15:
            raise CatenaryUnsolved(f"anchor's pull at H={H!r}, h={h!r}, L={length!r}")
    va = 0.5 * (lo + hi)
    for _ in range(_ITER_MAX):
        f = _lift_height(H, va, w, length, ea) - h
        if f < 0.0:
            lo = va
        else:
            hi = va
        t = va + w * length
        df = (t / math.sqrt(H * H + t * t) - va / math.sqrt(H * H + va * va)) / w + length / ea
        nxt = va - f / df if df > 0.0 else 0.5 * (lo + hi)
        if not lo < nxt < hi:
            nxt = 0.5 * (lo + hi)
        if abs(nxt - va) <= 1e-9 * max(1.0, va) or hi - lo <= 1e-9 * max(1.0, va):
            return nxt
        va = nxt
    raise CatenaryUnsolved(f"anchor's pull at H={H!r}, h={h!r}, L={length!r}")


def span_m(H: float, w: float, h: float, length: float, ea: float) -> tuple[float, float, float]:
    """The catenary at horizontal pull H (newtons) in depth h with a scope `length`: (X, va, s),
    the horizontal span from the hawse to the anchor, the upward pull at the anchor, and the
    length hanging off the ground (all of it when va > 0). Stated as derived:

    - With part of the cable on the ground (s < L, va = 0): the grounded part lies straight and
      stretches by H/EA a metre; the hanging part is the elastic catenary with no pull up at its
      foot, so X = (L - s)(1 + H/EA) + a asinh(s/a) + H s/EA = L - s + a asinh(s/a) + H L/EA.
    - Wholly off the ground (va > 0): X = a[asinh((va + wL)/H) - asinh(va/H)] + H L/EA.

    The two meet where s = L and va = 0, and the first is the second with L put for s at va = 0:
    the pull and its slope run on across the lift-off. As EA grows the first is the inelastic
    touchdown span L - sqrt(h^2 + 2ah) + a acosh(1 + h/a), since asinh(s/a) = acosh(1 + h/a)
    there. At H = 0 the cable hangs up and down, s the root of s + w s^2/(2 EA) = h, and lies
    along the ground beyond it, X = L - s."""
    if H <= 0.0:
        k = w / ea
        s = 2.0 * h / (1.0 + math.sqrt(1.0 + 2.0 * k * h))  # s + k s^2 / 2 = h
        if s < length:
            return length - s, 0.0, s
        return 0.0, max(0.0, w * length), length  # short of the ground: lifted, as below
    s = _hang(H, w, h, ea)
    a = H / w
    if s < length:
        return length - s + a * _asinh(s / a) + H * length / ea, 0.0, s
    va = _lift_pull(H, w, h, length, ea)
    x = a * (_asinh((va + w * length) / H) - _asinh(va / H)) + H * length / ea
    return x, va, length


def catenary(x: float, w: float, h: float, length: float, ea: float) -> tuple[float, float, float]:
    """The horizontal pull H at span x (metres): (H, va, s) as `span_m` gives them. Nought while
    she rides by the bight (x at or within the span at no pull); beyond, the root of the span's
    rise with H, which is continuous and increasing: bracketed, then stepped by the false
    position with the Illinois weighting and by halves, to `_SPAN_TOL_M`. Raises
    `CatenaryUnsolved` rather than return a pull it has not found."""
    x0, _, s0 = span_m(0.0, w, h, length, ea)
    if x <= x0:
        return 0.0, 0.0, s0
    lo, flo = 0.0, x0 - x
    hi = max(w * h, 1.0)
    fhi = span_m(hi, w, h, length, ea)[0] - x
    while fhi < 0.0:
        lo, flo = hi, fhi
        hi *= 4.0
        if hi > 1e13:
            raise CatenaryUnsolved(f"no pull reaches the span {x!r} (h={h!r}, L={length!r})")
        fhi = span_m(hi, w, h, length, ea)[0] - x
    side = 0
    for _ in range(_ITER_MAX):
        H = (lo * fhi - hi * flo) / (fhi - flo) if fhi != flo else 0.5 * (lo + hi)
        if not lo < H < hi:
            H = 0.5 * (lo + hi)
        xs, va, s = span_m(H, w, h, length, ea)
        f = xs - x
        if abs(f) <= _SPAN_TOL_M or hi - lo <= 1e-12 * max(1.0, H):
            return H, va, s
        if f < 0.0:
            lo, flo = H, f
            if side == -1:
                fhi *= 0.5
            side = -1
        else:
            hi, fhi = H, f
            if side == 1:
                flo *= 0.5
            side = 1
    raise CatenaryUnsolved(f"the pull at span {x!r} (h={h!r}, L={length!r}, w={w!r})")


def cable_forces(ship: Ship, water: tuple[float, float], h: float) -> tuple[float, float, float]:
    """The cable's pull on the ship this substep: (ahead N, to starboard N, yaw N m), and the
    anchors' loads, holding and coming home set for the tick. The horizontal pull is the
    catenary's at the span from the hawse to the anchor (`catenary`), with hemp's damping on
    the catenary's own stiffness there; the anchor holds at the cable's angle to the ground at
    it, nought while any of it lies there; the tension at the hawse, judged against the cable's
    rating, is the pull and the hanging weight together."""
    tackle = ship.extra.get("ground_tackle")
    if not isinstance(tackle, GroundTackle):
        return 0.0, 0.0, 0.0
    down = tackle.down()
    if not down:
        return 0.0, 0.0, 0.0
    d = ship.dyn
    hull = ship.hull
    sin_h, cos_h = math.sin(d.heading), math.cos(d.heading)
    lever = HAWSE_FRACTION * hull.length
    hx, hy = d.x + sin_h * lever, d.y + cos_h * lever
    # the hawse's velocity over the ground: the ship's through the water, the water's, and
    # the swing's part at the bow
    vgx = d.u * sin_h + d.v * cos_h + water[0] + d.r * lever * cos_h
    vgy = d.u * cos_h - d.v * sin_h + water[1] - d.r * lever * sin_h
    mass = hull.spec.displacement_kg
    fwd = stb = yaw = 0.0
    for anchor in down:
        if anchor.ground_x is None or anchor.ground_y is None:
            continue
        dx, dy = anchor.ground_x - hx, anchor.ground_y - hy
        dist = math.sqrt(dx * dx + dy * dy)
        depth = max(anchor.depth_m, 0.0)
        scope = anchor.scope_m
        w = cable_weight_n_per_m(anchor)
        ea = cable_ea_n(anchor)
        H, va, hanging = catenary(dist, w, depth, scope, ea) if dist > 1e-6 else (0.0, 0.0, 0.0)
        if H <= 0.0:
            anchor.taut = False
            anchor.cable_load_kn = (va + w * min(hanging or depth, scope)) / 1000.0
            anchor.holding_kn = holding_n(anchor, 0.0) / 1000.0
            continue
        ux, uy = dx / dist, dy / dist  # toward the anchor
        angle = math.atan2(va, H)  # the cable's at the anchor: flat while some lies on the ground
        # the catenary's own stiffness here, for hemp's damping on it (the slope of the pull with
        # the span: the same pure function a little further out)
        dH = max(1e-4 * H, 1.0)
        dx_span = span_m(H + dH, w, depth, scope, ea)[0] - dist  # dist is the span at H
        k = dH / dx_span if dx_span > 0.0 else 0.0
        rate = -(vgx * ux + vgy * uy)  # the hawse drawing away from the anchor
        c = 2.0 * CABLE_DAMPING_FRACTION * math.sqrt(k * mass)
        pull = max(0.0, H + c * rate)
        holds = holding_n(anchor, angle)
        anchor.holding_kn = holds / 1000.0
        if anchor.heaving and not ship.extra.get("aground"):
            # the capstan heaves the ship up to her anchor: the cable's pull brings her
            # ahead, and the anchor is not said to drag (it is broken out when the cable
            # is up and down, the weigh script's word). Aground the ship does not come:
            # the capstan's pull on a ship the ground holds brings the anchor home past
            # what it holds, as below (the kedging off, `world.ground`)
            pass
        elif pull > holds:
            # it comes home: toward the ship along the cable's line, to the span at which the
            # catenary's pull is what it holds
            home_x, va, hanging = span_m(holds, w, depth, scope, ea)
            if home_x < dist:
                anchor.ground_x = hx + ux * home_x
                anchor.ground_y = hy + uy * home_x
                anchor.came_home = True
                anchor.moved_m += dist - home_x  # how far it came, for the log
            pull = holds
        anchor.taut = H > TAUT_PULL_PER_DEPTH_WEIGHT * w * depth
        anchor.cable_load_kn = math.sqrt(pull * pull + (va + w * hanging) ** 2) / 1000.0
        fx, fy = pull * ux, pull * uy
        a_fwd = fx * sin_h + fy * cos_h
        a_stb = fx * cos_h - fy * sin_h
        fwd += a_fwd
        stb += a_stb
        yaw += a_stb * lever
    return fwd, stb, yaw


def brought_up_by(anchor: Anchor) -> None:
    """The anchor has bitten and brought her up: marked so, and its coming home reckoned
    afresh from here. What it came home in biting (an anchor drags a little as it takes the
    ground and the cable brings her head to it) was judged against the scope, not the
    fathom; carried past the bite, the Rosas frigate's 11 m of biting was a dragging the
    tick she was said to be brought up (package 134)."""
    anchor.brought_up = True
    anchor.drag_s = 0.0
    anchor.drag_m = 0.0


def judge_cables(ship: Ship, dt: float) -> None:
    """Once a tick: the coming home judged by distance (an anchor that has bitten and come home
    more than `DRAG_HOME_M` since it last held `DRAG_SETTLE_S` is dragging, and holds again
    after `DRAG_SETTLE_S` holding; one that has not bitten, more than its scope), and the cables
    of the anchors down against their ratings, by the strain model's rule (spec §7.5): worn
    above the rating, warned once in ten minutes, parted above half the breaking strain by the
    strain stream's draw or when worn out."""
    tackle = ship.extra.get("ground_tackle")
    if not isinstance(tackle, GroundTackle):
        return
    stream = strain._stream(ship, None)
    st = strain.strain_state(ship)
    for anchor in tackle.anchors:
        if not anchor.down or anchor.heaving:
            anchor.dragging = False
            anchor.came_home = False
            anchor.drag_s = anchor.hold_s = 0.0
            anchor.moved_m = anchor.drag_m = 0.0
            continue
        # Package 134 (the owner's word of 11 December; carried fault 40): one coming home is
        # reckoned from the first tick the anchor moves after it last held DRAG_SETTLE_S, in
        # metres (`drag_m`) and in seconds (`drag_s`); it is a dragging by the metres alone.
        # Before, by the seconds alone: a minute together, forgiven as it held, so that the
        # Paimboeuf frigate's anchor came home 113 m in snubs and was never said to drag.
        if anchor.came_home:
            if anchor.drag_s <= 0.0:
                anchor.drag_m = 0.0  # a new coming home: how far is counted from here
            anchor.drag_s += dt
            anchor.hold_s = 0.0
            anchor.drag_m += anchor.moved_m
            bound = DRAG_HOME_M if anchor.brought_up else max(anchor.scope_m, DRAG_HOME_M)
            if anchor.drag_m > bound:
                anchor.dragging = True
        else:
            anchor.hold_s += dt
            if anchor.hold_s >= DRAG_SETTLE_S:
                anchor.drag_s = 0.0
                anchor.dragging = False
        anchor.came_home = False
        anchor.moved_m = 0.0
    for anchor in tackle.down():
        ratio = anchor.cable_strain_ratio
        if ratio <= strain.DECAY_RATIO:
            continue
        anchor.cable_condition = max(
            0.0,
            anchor.cable_condition
            - strain.DECAY_POINTS_PER_MINUTE * (ratio - strain.DECAY_RATIO) * dt / 60.0,
        )
        parts = anchor.cable_condition <= 0.0 or (
            stream is not None
            and ratio > strain.CARRY_AWAY_RATIO
            and stream.random() < strain.failure_probability(ratio, dt)
        )
        name = f"{anchor.name} cable"
        if parts:
            anchor.state = AnchorState.LOST
            anchor.cable_load_kn = 0.0
            anchor.taut = False
            anchor.dragging = False
            lost = f"{name[:1].upper()}{name[1:]} parted; the anchor is lost, and she is adrift."
            ship.note(
                "urgent",
                "cable.parted",
                lost,
                subject=anchor.id,
                data={
                    "anchor": anchor.id,
                    "ratio": round(ratio, 2),
                    "scope_fathoms": anchor.scope_fathoms,
                },
            )
            continue
        key = f"cable:{anchor.id}"
        dire = ratio > strain.CARRY_AWAY_RATIO
        if not strain.warning_due(st, key, dire):  # the dire one said after a lesser one
            continue
        words = (
            "stranding at the hawse; it will not hold much longer: veer more cable, or let go "
            "the second anchor."
            if dire
            else "bar-taut and surging on the bitts."
        )
        ship.note(
            "notable",
            "strain.warning",
            f"{name[:1].upper()}{name[1:]} {words}",
            subject=anchor.id,
            data={
                "ratio": round(ratio, 2),
                "load_kn": round(anchor.cable_load_kn, 1),
                "rating_kn": anchor.cable_kn,
            },
        )


def riding_words(ship: Ship, tide_state: Any, wind_from_rad: float) -> str:
    """How she rides, in the log's words: 'riding to the flood, the wind across the
    tide' (Lever 1808, 'Single Anchor': the leeward tide, the weather tide; Falconer
    1780, RIDING: athwart, between the wind and tide, easy, hard)."""
    tackle = ship.extra.get("ground_tackle")
    riding = tackle.riding_by() if isinstance(tackle, GroundTackle) else None
    by = f" by {riding.name}" if riding is not None else ""
    if tide_state is None or tide_state.slack or tide_state.flood is None:
        # at the turn, or where no stream runs (package 58a): she lies head to wind
        return f"Riding{by}, head to wind."
    stream = math.radians(tide_state.stream_toward_deg)
    # the tide "from" is the opposite of the way it runs; the wind "from" is given
    between = abs(units.wrap_pi(wind_from_rad - (stream + math.pi)))
    points = units.rad_to_points(between)
    which = "the flood" if tide_state.flood else "the ebb"
    if points < 4.0:
        how = "wind and tide together"  # a leeward tide: both ahead (Lever)
    elif points > 12.0:
        how = "a windward tide, the wind against the tide"
    else:
        how = "the wind across the tide"
    taut = ""
    if riding is not None and riding.taut and riding.cable_strain_ratio > 0.5:
        taut = ", riding hard"
    return f"Riding{by} to {which}, {how}{taut}."
