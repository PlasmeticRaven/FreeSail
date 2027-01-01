"""The xebec, the Spanish navy's cruiser under three lateens, and the merchant xebec of the same
hull (package 90, the third hull; her builder).

Her design is docs/design/Design-Ship-Xebec.md (cited here as Xeb-D), from her research note,
docs/design/Research-Xebec-2026-11.md (Xeb), her measuring notes,
docs/design/ships-design/pages-liebre.md (Lie) and pages-zaz4270.md (Pg), and the engine's note
for her lateens and her sweeps, docs/design/Design-Package90-Engine.md (Eng). One module writes
two files, one class in two roles (Xeb-D decision 2; Build-Ships.md §5.0 principle 10):
`xebec.yaml`, the King's xebec of 113 with her class's eighteen 8-pounders of 1759, and
`merchant-xebec.yaml`, the trader of eighteen. `particulars()` gives her hull in the file's
frame and raises in words where a check fails; `write(out_dir, p, role)` builds and dumps one
file; `build(out_dir)` is the generator's hook (`tools/gen_ships.py`, `SHIP_MODULES`). Her three
lateens are cut by `tools/ships/lateen.py`, pure.

**Her sources, each converted once.**
- Winfield et al. 2023, pp. 1141-1158, the *Cazador* class of 1750 (book, by Lie §0, §3.1): her
  size, 33.32 m of eslora by 8.34 m of manga (58 by 14½ codos de ribera), the book's metres being
  the game's figures for its rows (`period`'s note); her guns of 1759 (the owner's X-6).
- *Liebre*'s plan, Cartagena, 4 February 1750 (AGS M. P. y D. 24-001, on the Murcia archive's
  626-px slide; the owner's copy, outside the repository), measured at 8.127 cm a pixel (Lie;
  rung S†, `stand-in`): every line of her profile in metres in the file's frame (Xeb-D §3.4), her
  waterline, her draught, her deck, her ports' run and her one half section; the owner's X-4 and
  X-5 (her proportions at her own size).
- *Minorca*'s ten measured sections (RMG ZAZ4270, Pg §5.5), for the fineness of her ends only
  (X-4; JUDGEMENT on the blend, X-L2).
- Forfait 1788, Table IV, column 1, the all-lateen *Caméléon* of 118 by 30 pieds (read on the page
  image, p. 136, leaf n181: Pg §7): her masts by her breadth, her yards, her places and her éperon
  by her length, as the table's ratios are; her rakes in lignes a pied; her sail and its centre
  (the checks). The owner's X-2b puts her masts at Forfait's places.

**The frame (Xeb-D §3.4).** x in metres forward of the middle of her waterline C, between the mean
of the stern's two drawn lines and the cutwater at C; z in metres above C, level with her keel.
Her datum, `deck_height_m`, is line A, the deck at side, amidships, 0.64 m (Lie §4.2). A spar's
`height_m` is its head (a yard's, its sling) above the datum, a bowsprit's its heel's; a sail's
`corners_m` are above the datum, its `centre_height_m` above the water.

**Her notes (the lead's notes of 2026-10-29, item 2).** The file's notes carry sources,
departures and judgements. A figure a rule computes from the file's own keys (an area from a cut,
the yard's angle, the plain sail's centre) is printed by `her_report()` and held by her tests.

**The engine's keys she carries**: `dipping` on her six whole lateens (A1a: each set to leeward
and changed round its mast by itself); a wheel, the hull's default `helm` (Xeb-D §12, JUDGEMENT);
her boat aboard at the start, as every ship's (the owner's B-1); her `sweeps:` section and each
fit's `sweeps` (stage 0's `SweepsSpec`, Xeb-D §6), read by nothing until the engine's step A7.

The module is imported only by the generator's entry block, after `gen_ships` is made the running
script, and takes every helper as `g.<name>`. No function or table of the generator is changed;
every other file stays byte for byte as it is.

Marks as Xeb-D's: read, measured, computed, book, JUDGEMENT. The images are not in the repository.
"""

from __future__ import annotations

import math
import os
import re
import sys
from dataclasses import dataclass

import gen_ships as g

from ships import lateen, period

FT = g.FT
PIED = period.PIED_DU_ROI_M
# The codo de ribera of 33 dedos, the book's codo for the plans before the Royal Ordinance of 25
# July 1750 (Winfield et al. 2023, pp. 41-46, by Lie §3.1); her 58 by 14½ codos are the book's
# 33.32 by 8.34 m. Used for the check alone: the book's metres are her figures.
CODO_DE_RIBERA_M = 0.574685
# The slide's scale, the book's eslora over the plan's 410 px (Lie §3.2; ±1.5%).
SLIDE_M_PER_PX = 0.08127
# The book's metres against its codos: within two centimetres, the eslora's 58 codos being 33.332
# m against the book's 33.32 (the book's own rounding, or a codo a little short: recorded).
CODO_BAND_M = 0.02


def cm(v: float) -> float:
    """A figure to the centimetre (never a "-0.0")."""
    return round(v, 2) + 0.0


# ---------------------------------------------------------------------------
# Her size: Winfield's Cazador class (book), and Forfait's Caméléon (Table IV, column 1)
# ---------------------------------------------------------------------------

LENGTH = 33.32  # eslora, 58 codos de ribera (Winfield pp. 1141-1158, by Lie §3.1)
BREADTH = 8.34  # manga, 14½ codos de ribera; whether over the plank the book does not say
QUILLA = 28.17  # the straight keel, 49 codos
PUNTAL = 3.53  # depth in hold, 12 pies 8 pulgadas (the inch figure read by two rows: Lie §2)
CODOS = {"eslora": 58.0, "manga": 14.5, "quilla": 49.0}

# Forfait 1788, Table IV, column 1: "Le Caméléon de 20 canons, tout en voiles latines" (read on
# the page image, p. 136; Pg §7), in pieds as the table prints them: a mast's length heel to head
# and its head; a yard's length and its ends, (at the penne, at the car) where two are printed
# (the larger at the penne, as Table II's tartane's are: JUDGEMENT on the order), one figure taken
# for each end where one is; the places from the middle; the rakes in lignes a pied; the sail
# and its centre. Her figures are the table's ratios on her own length and breadth: the masts,
# their heads and the centre's height by the breadth, the yards, their ends, the places, the
# éperon and the centre's place by the length, the sail by the length times the breadth (Pg §7:
# each ratio checks against its length).
CAMELEON = {
    "length": 118.0,
    "breadth": 30.0,
    "fore": (69.0, 6.0),  # 2.300 B; 23 pouces
    "main": (76.0, 7.0),  # 2.533 B; 26 pouces
    "mizzen": (40.0, 4.0),  # 1.333 B; 11 pouces
    "fore_yard": (108.0, (4.0, 4.0)),  # 0.915 L; 10½ pouces
    "main_yard": (120.0, (4.0, 1.25)),  # 1.017 L; 11½ pouces
    "mizzen_yard": (55.0, (2.0, 2.0)),  # 0.466 L; 6 pouces (the OCR's 0.458 another column's)
    "fore_place": 48.0,  # 0.407 L before the middle
    "mizzen_place": -48.0,  # 0.407 L abaft
    "eperon": 22.0,  # 0.187 L
    "sail_sq_pieds": 7408.0,  # 2.093 L B
    "centre_before_middle": 1.0 + 3.0 / 12.0 + 3.0 / 144.0,  # 1 pi 3 po 3 li: 0.011 L
    "centre_height": 49.0 + 8.0 / 12.0 + 4.0 / 144.0,  # 49 pi 8 po 4 li: 1.656 B
}
# The rakes, lignes a pied (Table IV; "li." over the column, "par pi." over the main's): the
# main and the after mast 16 aft, the fore 18 forward; degrees positive aft, as the file's.
RAKE_LIGNES = {"fore": -18.0, "main": 16.0, "mizzen": 16.0}


def by_length(pieds: float) -> float:
    """A figure of the Caméléon's taken to her length, metres."""
    return pieds / CAMELEON["length"] * LENGTH


def by_breadth(pieds: float) -> float:
    """A figure of the Caméléon's taken to her breadth, metres."""
    return pieds / CAMELEON["breadth"] * BREADTH


def rake_deg(name: str) -> float:
    """A mast's rake in degrees, positive aft: so many lignes in the pied's 144."""
    return math.degrees(math.atan(RAKE_LIGNES[name] / 144.0))


FORFAIT_SAIL_M2 = (
    CAMELEON["sail_sq_pieds"] / (CAMELEON["length"] * CAMELEON["breadth"]) * (LENGTH * BREADTH)
)
# Her plain sail within ±5% of Forfait's (JUDGEMENT: the clews' share is set to meet it, so the
# band holds the cut's rounding; the tartane's ±15% held a sail cut by other rules).
SAIL_BAND = 0.05
# Each lateen within a twentieth of the design's split of Forfait's total by the squares of the
# three yards, about 233, 288 and 60 m² (Xeb-D §4.2), her main her largest sail: the lead's ruling
# of nudge 178 (the clews of the fore and the main put to it; the mizen's at the platform's end).
SPLIT_BAND = 0.05


# ---------------------------------------------------------------------------
# Liebre's profile in metres (Xeb-D §3.4; Lie §4 to §7; measured, S†)
# ---------------------------------------------------------------------------

# The keel's lower edge, level: from the stern's outer line where it meets it (x 108.8 px; the
# heel drawn at 112, 0.25 m forward, the outer line taken as the post's: JUDGEMENT) to the
# forefoot's tangent (Lie §5.1). Its depth 0.37 m: its upper line 2.72 m under C (Lie §4.2).
DRAUGHT = 3.10
KEEL_DEPTH = 0.37
KEEL_M = [[-15.19, -DRAUGHT], [13.18, -DRAUGHT]]
KEEL_UPPER_Z = -2.72
# The stern's outer line, raked about 29 degrees from the upright, to the counter's top at the
# rail (Lie §5.1), then upright to the after rail over it (JUDGEMENT: the carved band's height
# there, between the band at x -15.91 and the platform's rail). Its inner line, 0.69 m forward at
# C, a post and a rudder or a post 0.7 m fore and aft (JUDGEMENT): kept for her lateral plane.
STERN_M = [[-15.19, -DRAUGHT], [-16.97, 0.00], [-19.28, 4.11], [-19.28, 5.03]]
STERN_INNER_AT_C = -16.28
# The forefoot, a quarter-ellipse from its tangent on the keel to the cutwater at C (JUDGEMENT on
# its curve: Lie §5.1 traces the two ends), then the stem's fore face, upright, to its head about
# 3.85 m above C (1.0 to 1.3 m over the top of side at the bow, read).
CUTWATER_X = 16.62
STEM_FACE_X = 16.27
STEM_HEAD = (16.27, 3.85)
FOREFOOT_STEPS = 6
# The after rail along the carved band from the counter's top, its scroll end over the waist at
# x -6.56, then the waist's top of side to the stem head (Xeb-D §3.4, Lie §5.2). The platform's
# rail beyond the counter, to its end at x -23.18 and about 5.1 m above C, is no part of her
# side: drawn by the viewer from the words (Xeb-D §11 item 4).
RAIL_M = [
    [-19.28, 5.03], [-15.91, 4.97], [-11.85, 4.45], [-7.78, 4.01], [-6.57, 3.84], [-6.56, 2.70],
    [-3.72, 2.41], [0.34, 2.25], [2.78, 2.21], [8.47, 2.61], [10.91, 3.05], [12.53, 2.72],
    [STEM_HEAD[0], 3.70],
]  # fmt: skip
# Line A, the deck at side (judgement: Lie §5.2), aft of the counter to the bow.
DECK_M = [
    [-15.91, 1.97], [-11.85, 1.29], [-7.78, 0.96], [-3.72, 0.75], [0.34, 0.65], [2.78, 0.63],
    [8.47, 0.86], [12.53, 1.37], [15.78, 2.09],
]  # fmt: skip
DATUM = 0.64  # `deck_height_m`: line A amidships (Lie §4.2, at x 315 px)
# The band from line B to line A, 0.65 m deep amidships, a wale or the heights of breadth
# (judgement, as on Minorca: Lie §5.2); B merges with C from about x -3.7 to +6.0.
WALES_M = [
    [-15.91, 0.95, 1.97], [-11.85, 0.60, 1.29], [-7.78, 0.31, 0.96], [-3.72, 0.00, 0.75],
    [0.34, 0.00, 0.65], [2.78, 0.00, 0.63], [6.00, 0.00, 0.72], [8.47, 0.24, 0.86],
    [12.53, 0.73, 1.37], [15.78, 1.46, 2.09],
]  # fmt: skip
# The greatest breadth by station: the deck plan's outline, scaled by 1.038 to the book's manga
# (JUDGEMENT), its square stern at x -18.67, 0.72 of the greatest across (Lie §6).
GREATEST_HB = [
    [-15.91, 3.25], [-11.85, 3.67], [-7.78, 3.95], [-3.72, 4.10], [0.34, 4.17], [4.41, 4.06],
    [8.47, 3.67], [12.53, 2.49], [14.97, 1.14], [16.27, 0.00],
]  # fmt: skip
# The waterline's half-breadths: Minorca's fineness at 3.05 m above her base, her line nearest
# Liebre's draught over breadth, as fractions of her greatest (4.58 m) times Liebre's at C (4.12
# m), at Minorca's stations' fractions of her length (Pg §5.5; JUDGEMENT on the blend, X-4); to
# nothing at the post and the cutwater at C.
WATER_HB = [
    [-16.97, 0.00], [-13.22, 2.72], [-9.56, 3.70], [-5.87, 3.97], [-2.17, 4.12], [1.55, 4.12],
    [2.27, 4.10], [4.47, 4.10], [7.41, 3.98], [10.35, 3.63], [13.29, 2.43], [CUTWATER_X, 0.00],
]  # fmt: skip
# Minorca's measured sections at her end stations (Pg §5.5), her ends' fineness under water for
# Liebre's hull (the owner's X-4; JUDGEMENT on the blend, X-L2): each station at its fraction of
# Minorca's length on Liebre's, as the waterline's are; each half-breadth at a height above
# Minorca's base, up to her line nearest Liebre's draught over breadth (3.05 m), taken to Liebre's
# body: the base at Liebre's section's lowest point, 2.93 m under C, her 3.05 m at C, and the
# half-breadths by Liebre's 4.12 m at C over Minorca's greatest 4.58 m (JUDGEMENT on the scale).
# Her midship stations (5, the dead flat, A and D) are not taken: the body is Liebre's own section.
MINORCA_HEIGHTS = (0.15, 0.30, 0.61, 0.91, 1.20, 1.52, 1.83, 2.13, 2.42, 2.74)
MINORCA_LINE_Z = 3.05
MINORCA_GREATEST = 4.58
MINORCA_ENDS = {
    "20": (-13.22, (0.12, 0.14, 0.20, 0.31, 0.44, 0.67, 0.96, 1.38, 1.86, 2.48)),
    "15": (-9.56, (0.24, 0.38, 0.69, 1.06, 1.48, 2.01, 2.56, 3.17, 3.63, 3.94)),
    "10": (-5.87, (0.38, 0.65, 1.28, 1.92, 2.56, 3.15, 3.61, 3.93, 4.16, 4.32)),
    "H": (7.41, (0.47, 0.86, 1.64, 2.41, 2.94, 3.48, 3.88, 4.12, 4.27, 4.38)),
    "M": (10.35, (0.39, 0.66, 1.25, 1.82, 2.35, 2.86, 3.26, 3.57, 3.78, 3.94)),
    "Q": (13.29, (0.18, 0.30, 0.57, 0.86, 1.15, 1.49, 1.80, 2.09, 2.32, 2.55)),
}
# Her main breadth's height (the breadth line): the midship section's greatest breadth runs from
# her water to 1.62 m above it (Lie §7, measured), carried along her with the deck's sheer
# (JUDGEMENT), at the deck plan's greatest half-breadths.
BREADTH_TOP_AMIDSHIPS = 1.62

# Liebre's half section (Lie §7): its heights less C's, its half-breadths scaled by 1.112 to her
# beam (JUDGEMENT); its bottom the keel's lower edge as Lie §7 fits it, though it draws no keel;
# above her greatest breadth the tumblehome of 0.30 of the half-breadth, then the bulwark upright.
# It is set at the station of her greatest breadth, x 0.34, and cut at her rail there.
SECTION = [
    [-2.93, 1.68], [-2.77, 2.22], [-2.61, 2.50], [-2.45, 2.77], [-2.12, 3.13], [-1.47, 3.49],
    [-0.66, 3.94], [0.00, 4.12], [0.64, 4.17], [1.62, 4.17], [2.27, 3.67], [3.08, 3.04],
    [3.89, 2.86], [5.11, 3.04],
]  # fmt: skip
MIDSHIP_X = 0.34
# The beak: from where its upper edge leaves the stem's fore face, about 1.5 m above C (line B's
# end, Lie §5.1), rising 6 degrees (measured) to its tip 5.65 m before the stem head (0.170 E;
# the tip's height JUDGEMENT by the slope).
BEAK_FROM = (16.29, 1.50)
BEAK_TIP_X = STEM_HEAD[0] + 5.65
BEAK_RISE_DEG = 6.0
# The boomkin beyond the beak, steeved about 5 degrees, at least 3.9 m beyond its tip on the
# slide (cut by the sheet's edge, Lie §5.1): 3.9 m taken (JUDGEMENT on its length).
BOOMKIN_BEYOND = 3.9
BOOMKIN_STEEVE_DEG = 5.0
# The railed platform at the stern, 3.90 m abaft the counter's top at the rail (0.117 E), its
# rail about 5.1 m above C (Lie §5.1, §5.2): the mizen's sheet led to its end (Xeb-D §4.2).
PLATFORM_END = (-23.18, 5.10)
# Nine gunports a side evenly over Liebre's drawn run of ports (x -8.88 to +9.89, 2.35 m apart),
# the count by the owner's X-7; their sills Liebre's drawn sills at each x (measured, Lie §5.3);
# their half-breadths her greatest at each x (JUDGEMENT: the sills at the top of her greatest
# breadth). Xeb-D §7.2 item 2.
PORTS = [
    [-8.88, 1.98, 3.87], [-6.53, 1.79, 4.00], [-4.19, 1.69, 4.09], [-1.84, 1.58, 4.14],
    [0.51, 1.52, 4.17], [2.85, 1.53, 4.10], [5.20, 1.56, 3.98], [7.55, 1.67, 3.76],
    [9.89, 1.87, 3.25],
]  # fmt: skip
# Minorca's measured 6-pounder ports (Pg §5.4), JUDGEMENT for her 4- to 8-pounders: Liebre's
# drawn ports, about 0.4 m square, are too small for her class's 8-pounders and not identified.
PORT_SIZE = [0.61, 0.59]
# The square stern's half-breadth on the deck plan, 0.72 of the greatest across (Lie §6), at the
# taffrail; at the counter's top, the knuckle, the same, its sides upright (JUDGEMENT: the knuckle's
# breadth is not read, and no house transom flares wider above its knuckle; the first draft's tenth
# less there flared it, which the viewer's rule refuses: her report, 2026-12-10).
TRANSOM_HB = (3.00, 3.00)
# The transom's round-up at its foot, the middle the higher: none is drawn on Liebre's profile, so
# the brig's (her comparator's 0.13 m on its widest 2.93 m, `tools/ships/hull_brig.py`) is taken
# as the same share of her widest 3.00 m (JUDGEMENT, the Concepción's road where her stern was not
# read), so that the viewer draws its arch and the tuck under it.
ROUND_UP_M = round(0.13 / 2.93 * max(TRANSOM_HB), 2)

# Her hull block (Xeb-D §2.1): every figure on C.
LWL = 33.2  # line C, the mean of the stern's two lines to the cutwater (Lie §4.2, ±0.35 m)
GM = 1.0  # JUDGEMENT (Falconer's "great breadth"); KM checked in her report
DISPLACEMENT_T = 360.0  # JUDGEMENT on the coefficient (Xeb-D §2.1; X-5's band 340 to 380 t)
CB_BAND = (0.42, 0.45)  # Minorca's measured light lines (Pg §4.2), moulded
KEEL_AND_PLANK = 1.08  # Minorca's share of keel and plank (Xeb-D §2.1)
SEA_T_PER_M3 = 1.026
# Her helm (the house's way, the tartane's and the bilander's): clr_x_m set for a little weather
# helm close-hauled and abeam under plain sail in 15 kn, measured by half metres
# (docs/dev/TuningNotes.md, the xebec's section). -0.5 on her first cut; -1.5 since her main was
# made her largest sail (the lead's nudge 178), her sail's centre 0.98 m further aft.
CLR_X_M = -1.5
# Her rudder (JUDGEMENT: none drawn whole on the slide; the brig-sloop's blade by her size):
# about 3 per cent of her lateral plane, its span her draught less the heel's room, a wheel's
# rate (the brig's), 35 degrees the period's stop.
RUDDER = {"area_m2": 3.0, "max_angle_deg": 35, "rate_deg_s": 3.5, "span_m": 3.0}


def interp(pts, x):
    """A line's height at x, straight between its points and held at its ends."""
    if x <= pts[0][0]:
        return pts[0][1]
    if x >= pts[-1][0]:
        return pts[-1][1]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:], strict=False):
        if x0 <= x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0) if x1 != x0 else z1
    return pts[-1][1]


def deck_at(x: float) -> float:
    """Her deck at side above the water at x: line A, held at its ends."""
    return interp(DECK_M, x)


def rail_at(x: float) -> float:
    return interp(RAIL_M, x)


def section_hb(z: float) -> float:
    """Her midship section's half-breadth at a height above the water."""
    return interp(SECTION, z)


def forefoot() -> list[list[float]]:
    """The forefoot, a quarter-ellipse from its tangent on the keel to the cutwater at C."""
    x0, a, b = KEEL_M[-1][0], CUTWATER_X - KEEL_M[-1][0], DRAUGHT
    out = []
    for i in range(FOREFOOT_STEPS + 1):
        t = math.radians(90.0 * i / FOREFOOT_STEPS)
        out.append([cm(x0 + a * math.sin(t)), cm(-b * math.cos(t))])
    return out


def stem_line() -> list[list[float]]:
    """The forefoot, then the stem's fore face upright to its head (Lie §5.1)."""
    return [*forefoot(), [STEM_FACE_X, 1.60], [STEM_FACE_X, 3.56], list(STEM_HEAD)]


def beak_top_line() -> list[list[float]]:
    """The beak's upper edge from the stem's face to its tip."""
    tip_z = BEAK_FROM[1] + (BEAK_TIP_X - BEAK_FROM[0]) * math.tan(math.radians(BEAK_RISE_DEG))
    return [list(BEAK_FROM), [cm(BEAK_TIP_X), cm(tip_z)]]


def beak_line() -> list[list[float]]:
    """The beak's underside, the head's fore edge as the schema means it: from the cutwater at C
    to the tip (JUDGEMENT, the owner's V-g48: the slide shows no lower edge)."""
    return [[CUTWATER_X, 0.0], beak_top_line()[-1]]


def boomkin_line() -> list[list[float]]:
    """The boomkin's middle line, laid on the beak's tip and steeved as the slide has it (the
    owner's V-g48), from the stem head's x by the spar's length."""
    tip_x, tip_z = beak_top_line()[-1]
    steeve = math.radians(BOOMKIN_STEEVE_DEG)
    heel_z = tip_z - (tip_x - STEM_HEAD[0]) * math.tan(steeve)
    length = cm(BEAK_TIP_X + BOOMKIN_BEYOND - STEM_HEAD[0])
    end = [STEM_HEAD[0] + length * math.cos(steeve), heel_z + length * math.sin(steeve)]
    return [[STEM_HEAD[0], cm(heel_z)], [cm(end[0]), cm(end[1])]]


def breadth_line() -> list[list[float]]:
    """By the deck plan's stations and Minorca's end stations: the half-breadth at the water
    (Minorca's fineness on Liebre's waterline, never more than the greatest there) and at the
    rail (her greatest there by the section's share at the rail's height, the midship section's
    shape carried along her: JUDGEMENT)."""
    out = []
    greatest = max(hb for _x, hb in GREATEST_HB)
    xs = sorted({x for x, hb in GREATEST_HB if hb > 0.0} | {x for x, _h in MINORCA_ENDS.values()})
    for x in xs:
        hb = interp(GREATEST_HB, x)
        water = min(interp(WATER_HB, x), hb)
        rail = hb * section_hb(rail_at(x)) / greatest
        out.append([x, cm(water), cm(rail)])
    return out


def main_breadth_line() -> list[list[float]]:
    """Her main breadth, [x, z, hb], at the deck plan's stations: the greatest half-breadth at
    the top of the midship section's greatest, carried with the deck's sheer."""
    return [
        [x, cm(BREADTH_TOP_AMIDSHIPS + deck_at(x) - DATUM), hb] for x, hb in GREATEST_HB if hb > 0.0
    ]


def end_sections() -> list[list[float]]:
    """Minorca's end sections under her water on Liebre's body, [x, z, hb]."""
    bottom = SECTION[0][0]
    k_z = -bottom / MINORCA_LINE_Z
    k_y = interp(SECTION, 0.0) / MINORCA_GREATEST
    out = []
    for x, hbs in sorted(MINORCA_ENDS.values()):
        for z, hb in zip(MINORCA_HEIGHTS, hbs, strict=True):
            out.append([x, cm(bottom + z * k_z), cm(hb * k_y)])
    return out


def section_line() -> list[list[float]]:
    """The midship section cut at her rail at its station: the points under the rail and the
    rail's own, at the section's half-breadth there."""
    top = cm(rail_at(MIDSHIP_X))
    pts = [list(p) for p in SECTION if p[0] < top]
    pts.append([top, cm(section_hb(top))])
    return pts


def lateral_plane(stern_x_at_c: float) -> tuple[float, float]:
    """Her lateral plane under C, the keel and the forefoot, the stern's line given at C (the
    inner line for the plane without the rudder's band), and its centroid's x."""
    heel = STERN_M[0][0] + (stern_x_at_c - STERN_M[1][0])
    pts = [(stern_x_at_c, 0.0), (heel, -DRAUGHT), *[(x, z) for x, z in forefoot()]]
    a, cx, _cz = lateen.area_centroid(pts)
    return a, cx


def midship_area() -> float:
    """The midship section's area under C, both sides, to the keel's lower edge (computed)."""
    pts = sorted(p for p in SECTION if p[0] <= 0.0)
    area = 0.0
    for (z0, h0), (z1, h1) in zip(pts, pts[1:], strict=False):
        area += (z1 - z0) * (h0 + h1)
    return area + (pts[0][0] + DRAUGHT) * 0.0  # the keel's own band is the plank's, not counted


def displacement_band() -> tuple[float, float]:
    """The coefficient's band on her waterline, breadth and moulded draught to the keel's upper
    line, with Minorca's share of keel and plank (Xeb-D §2.1), tonnes."""
    moulded = -KEEL_UPPER_Z
    low, high = (cb * LWL * BREADTH * moulded * SEA_T_PER_M3 * KEEL_AND_PLANK for cb in CB_BAND)
    return low, high


HULL_NOTES = {
    "length_waterline_m": "33.2 m: Liebre's line C, the load waterline (judgement, strongly "
    "supported: the one straight line across the hull, level to the keel, drawn post to stem; Lie "
    "§4.1), from the mean of the stern's two drawn lines (32.90 m from the inner, 33.59 from the "
    "outer) to the cutwater; measured on the slide at 8.127 cm a pixel (Lie §4.2, ±0.35 m). Was "
    "28.5 m, JUDGEMENT, on Minorca's hull (the owner's X-4 retired it).",
    "beam_m": "8.34 m, the book's manga of the Cazador class, 14½ codos de ribera (Winfield et al. "
    "2023, pp. 1141-1158, by Lie §3.1); whether over the plank is not said. The plan's deck plan "
    "gives 8.03 m (-3.7%), its section 7.50 (Lie §3.3). Her proportions at her own size: the "
    "owner's X-4 and X-5 (2026-12-05).",
    "draught_m": "3.10 m to the keel's lower edge, level: line C parallel to the keel within 0.1 "
    "degree (38.5, 38.1 and 37.8 px aft, amidships and forward; a drag of under 5 cm can be "
    "neither shown nor excluded), measured (Lie §4.1, §4.2, ±0.08 m). The tartane's and the "
    "Diana's causes, a stated after draught and a load line drawn inclined, were looked for and do "
    "not arise.",
    "displacement_kg": "About 360 t, JUDGEMENT on the coefficient (Xeb-D §2.1): a block of 0.42 "
    "to 0.45 moulded, Minorca's measured light lines (Pg §4.2), on her waterline, her breadth and "
    "her moulded draught to the keel's upper line (2.72 m), with Minorca's share of keel and "
    "plank, gives the band in her report; the slide gives one section only (Lie §4.2). X-5's 340 "
    "to 380 t.",
    "gm_m": "1.0 m, JUDGEMENT (Falconer 1780's 'great breadth' of the type; Xeb-D §2.1). Her KM, "
    "about 4.8 to 4.95 m above the keel's lower edge (Minorca's measured BM scaled to her figures; "
    "computed in the design), puts her centre of gravity about 0.7 to 0.85 m above her water.",
    "clr_x_m": "Set for her helm as the house sets it (the tartane's, the bilander's), by half "
    "metres: a little weather helm close-hauled and abeam under plain sail in 15 kn "
    "(docs/dev/TuningNotes.md, the xebec's section). Her drawn lateral plane's centroid is in her "
    "report; the figure is the engine's balance, not a drawn point.",
    "lateral_area_m2": "Her profile under C, the keel and the forefoot, with the stern's inner "
    "line, the rudder's band left out (Xeb-D §2.1: about 98 m², JUDGEMENT on the forefoot's curve "
    "and on which stern line is the post): computed from her file's own lines, the figure in her "
    "report. The generator's 0.85 rule would give 87.5.",
    "hull_speed_kn": "The files' rule, 1.34 x the root of her waterline in feet, 108.9 ft "
    "(computed; Xeb-D §2.1, R).",
    "deck_height_m": "Line A amidships, 0.64 m above C (Lie §4.2, §5.2): judgement that A is the "
    "deck at side, the book's puntal fitting it and the section's crossing line standing at its "
    "height (Lie §3.3, §7). Her deck rises 1.3 m aft and 1.4 m forward; her waist's top of side "
    "stands 2.2 m above the water amidships. Plainly: her port sills stand 0.89 m above it, high "
    "for carriage guns; the deck may lie higher (Lie §5.2, not settled; for the lead, Xeb-D §18.3 "
    "item 6c).",
    "rudder": "Not drawn whole on the slide (the stern's two lines a post and a rudder, or a post "
    "0.7 m fore and aft: Lie §5.1): the brig-sloop's blade by her size, about 3 per cent of her "
    "lateral plane, its span her draught less the heel's room (JUDGEMENT); 35 degrees the "
    "period's stop, a wheel's rate, the brig's (JUDGEMENT).",
}

PROFILE_NOTES = {
    "profile": "Her lines (Build-Ships.md §5.0-§5.3; Xeb-D §3): the Spanish xebec Liebre, "
    "Cartagena, 4 February 1750, of the Cazador class (AGS M. P. y D. 24-001), measured on the "
    "Murcia archive's 626-px slide (Lie; never copied) at 8.127 cm a pixel, the book's eslora over "
    "the plan's 410 px (±1.5%): rung S†, her type's plan at its own size, by the owner's X-4 and "
    "X-5. Her load line is C; every point is in its frame (Xeb-D §3.4). Her ends' fineness under "
    "water is Minorca's measured sections' (RMG ZAZ4270; Pg §5.5), blended (JUDGEMENT, X-L2).",
    "profile.rail_m": "The top of the side, from the counter's top: the after rail along the "
    "carved band to its scroll end over the waist at x -6.56, then the waist's top of side, nearly "
    "level, 2.21 m above the water at its lowest, a hump at x 10.91, to the stem head (Lie §5.2, "
    "measured). The railed platform beyond the counter, 3.90 m to its end at x -23.18 and its rail "
    "about 5.1 m above C, is in words: the viewer's to draw (Xeb-D §11 item 4).",
    "profile.breadth_m": "By the deck plan's stations: the half-breadth at the water, Minorca's "
    "fineness at her line nearest Liebre's draught over breadth on Liebre's 4.12 m at C (Pg §5.5; "
    "JUDGEMENT on the blend, X-4), never more than the greatest there; and at the rail, the deck "
    "plan's greatest scaled by 1.038 to the book's manga, by the midship section's share at the "
    "rail's height (its tumblehome carried along her: JUDGEMENT).",
    "profile.keel_m": "The keel's lower edge, level, 3.10 m under C, from the stern's outer line "
    "to the forefoot's tangent (Lie §5.1; the heel drawn 0.25 m forward of the outer line).",
    "profile.stem_m": "The forefoot, a quarter-ellipse from its tangent to the cutwater at C "
    "(JUDGEMENT on its curve), then the stem's fore face, upright, to its head, a post with a "
    "knob about 3.85 m above C (Lie §5.1, read: no figurehead).",
    "profile.stern_m": "The stern's outer line, raked about 29 degrees from the upright "
    "(measured), from the keel to the counter's top at the rail, then upright to the after rail "
    "over it (JUDGEMENT): no quarter gallery. Its inner line, 0.69 m forward and parallel, read as "
    "the post's with a rudder abaft it, or the post 0.7 m fore and aft (judgement, Lie §5.1).",
    "profile.wales_m": "The band from line B to line A, 0.65 m deep amidships, a wale or the "
    "heights of breadth (judgement, as on Minorca: Lie §5.2); B merges with C from x -3.7 to +6.0.",
    "profile.section_m": "Liebre's half section (Lie §7): a flat floor of about 6 degrees, a round "
    "bilge, the greatest breadth from the water to 1.6 m above it, a tumblehome of 0.30 of the "
    "half-breadth; its half-breadths scaled by 1.112 to her beam (JUDGEMENT: the section is 10% "
    "under the book's breadth), set at her greatest breadth's station, x 0.34, cut at her rail.",
    "profile.decks_m": "Line A, the deck at side (judgement, Lie §5.2): 0.64 m above the water "
    "amidships, rising 1.3 m aft and 1.4 m forward. Her one gun deck.",
    "profile.ports_m": "Nine gunports a side, the owner's X-7 ('Nine gunports + sweeps'), evenly "
    "over Liebre's drawn run of ports, x -8.88 to +9.89, 2.35 m apart; their sills Liebre's drawn "
    "sills at each x, about 1.5 m above the water (measured, Lie §5.3); their half-breadths her "
    "greatest at each x (JUDGEMENT). A smaller sweep port between each pair, in words (Xeb-D §6). "
    "Liebre's own twelve small ports a side, 1.71 m apart, are read as both kinds (X-7).",
    "profile.port_size_m": "Minorca's measured 6-pounder ports, 0.61 by 0.59 m (Pg §5.4), "
    "JUDGEMENT for her 4- to 8-pounders; Liebre's drawn ports, about 0.4 m square, are too small "
    "for eight-pounders (Lie §5.3).",
    "profile.head_m": "The beak's underside, from the cutwater at the water to the tip (JUDGEMENT: "
    "the slide draws no lower edge; the owner's V-g48).",
    "profile.head_spar_m": "The boomkin's middle line, laid on the beak's tip, steeved 5 degrees "
    "(measured, Lie §5.1; the owner's V-g48), 9.55 m by the spar's length (JUDGEMENT).",
    "profile.head_top_m": "The beak's upper edge from the stem's fore face, rising 6 degrees "
    "(measured) to its tip 5.65 m before the stem head (0.170 of her length; Lie §5.1), the tip's "
    "height by the slope (JUDGEMENT); the boomkin beyond it, the spar.",
    "profile.breadth_line_m": "Her main breadth: the deck plan's greatest half-breadths (Lie §6, "
    "scaled by 1.038 to the book's manga) at the top of the midship section's greatest, 1.62 m "
    "above C amidships (Lie §7, measured), carried along her with the deck's sheer (JUDGEMENT).",
    "profile.sections_m": "Minorca's measured sections at her end stations 20, 15, 10, H, M and "
    "Q (RMG ZAZ4270, Pg §5.5), under her water, for the fineness of Liebre's ends (the owner's "
    "X-4; JUDGEMENT on the blend, X-L2): each at its station's fraction of Minorca's length on "
    "Liebre's, Minorca's base at Liebre's section's lowest point and her 3.05-m line at C, the "
    "half-breadths by Liebre's 4.12 m at C over Minorca's greatest 4.58. Her after body 'like a "
    "galley's' below (Pg §5.5). The body between is Liebre's own section.",
    "profile.form": "Her form (Build-Ships.md §5.1): no fullness beyond the default; her end "
    "sections draw the ends.",
    "profile.form.stern": "Raked, about 29 degrees from the upright on the slide (measured), its "
    "transom square on the deck plan, 0.72 of the greatest breadth across at the taffrail (Lie "
    "§6), the half-breadth at the counter's top the same, its sides upright (JUDGEMENT: not "
    "read); the knuckle the counter's top; its round-up the brig's share of her transom (0.13 m "
    "on 2.93), none being drawn on her plan (JUDGEMENT). The railed platform beyond it in words "
    "(X-3).",
    "profile.form.head": "No figurehead: a stem-head post with a knob and the long beak beyond it "
    "(Lie §5.1, read; X-3), a plain knee in the schema's words.",
    "profile.marks": "Each line's rung (Build-Ships.md §5.0 principles 3 and 4): stand-in, S†, "
    "Liebre's plan at her size; judged, a judgement at its weakest point.",
}

MARKS = {
    "rail_m": "stand-in",
    "breadth_m": "judged",
    "keel_m": "stand-in",
    "stem_m": "judged",
    "stern_m": "stand-in",
    "wales_m": "stand-in",
    "section_m": "stand-in",
    "decks_m": "stand-in",
    "ports_m": "stand-in",
    "port_size_m": "judged",
    "head_m": "judged",
    "head_top_m": "stand-in",
    "head_spar_m": "judged",
    "breadth_line_m": "judged",
    "sections_m": "stand-in",
    "form.fullness": "judged",
    "form.stern": "stand-in",
    "form.stern.knuckle_z_m": "stand-in",
    "form.stern.transom_hb_m": "judged",
    "form.stern.round_up_m": "judged",
    "form.head": "stand-in",
}


@dataclass
class Particulars:
    """Her figures in the file's frame: the hull block and its notes, and the profile's lines."""

    hull: dict
    hull_notes: dict
    lines: dict


def hull_lines(armed: bool) -> dict:
    """The profile's lines as `g.hull_profile` takes them. Both files have her ports: the trader
    is the same hull, and her armed fit's guns stand in them (the bilander's road)."""
    del armed
    return {
        "rail": RAIL_M,
        "breadth": breadth_line(),
        "keel": KEEL_M,
        "stem": stem_line(),
        "stern": STERN_M,
        "wales": WALES_M,
        "section": section_line(),
        "decks": {"upper": DECK_M},
        "breadth_line": main_breadth_line(),
        "sections": end_sections(),
        "ports": {"upper": PORTS},
        "port_size": {"upper": list(PORT_SIZE)},
        "head": beak_line(),
        "head_top": beak_top_line(),
        "head_spar": boomkin_line(),
    }


def particulars(armed: bool) -> Particulars:
    """Her figures in the file's frame, and the checks of Xeb-D §1.3 that need no rig raised in
    words (never an `assert`, which `python -O` strips) before the file is written."""
    for word, metres in (("eslora", LENGTH), ("manga", BREADTH), ("quilla", QUILLA)):
        codos = CODOS[word] * CODO_DE_RIBERA_M
        if abs(codos - metres) > CODO_BAND_M:
            raise ValueError(
                f"her {word}, {CODOS[word]:g} codos de ribera, is {codos:.3f} m against the "
                f"book's {metres:g}; within {CODO_BAND_M * 100:g} cm is wanted (Lie §3.1)."
            )
    lat, _cx = lateral_plane(STERN_INNER_AT_C)
    hull = {
        "length_waterline_m": LWL,
        "beam_m": BREADTH,
        "draught_m": DRAUGHT,
        "displacement_kg": DISPLACEMENT_T * 1000.0,
        "gm_m": GM,
        "clr_x_m": CLR_X_M,
        "lateral_area_m2": round(lat, 1),
        "hull_speed_kn": round(1.34 * math.sqrt(LWL / FT), 1),
        "deck_height_m": DATUM,
        "rudder": dict(RUDDER),
    }
    return Particulars(hull=hull, hull_notes=dict(HULL_NOTES), lines=hull_lines(armed))


def profile_into(p: Particulars, report: list) -> dict:
    """Her profile and shape keys added to `p.hull` through `g.hull_profile` and `g.hull_form`,
    their notes to `p.hull_notes`; the drawn hull and each port triple's gap reported. Her ports
    are spread evenly over Liebre's drawn run, not drawn one by one, so no gap is held."""
    ln = dict(p.lines)
    rail, breadth = ln.pop("rail"), ln.pop("breadth")
    p.hull["profile"] = g.hull_profile(rail, breadth, **ln)
    form = {
        "fullness": [1.0, 1.0],
        "stern": {
            "type": "raked",
            "knuckle_z_m": STERN_M[2][1],
            "transom_hb_m": list(TRANSOM_HB),
            "round_up_m": ROUND_UP_M,
        },
        "head": "knee",
    }
    marks = {k: v for k, v in MARKS.items() if k.removesuffix("_m") in ln or "." in k}
    marks.update({k: MARKS[k] for k in ("rail_m", "breadth_m")})
    gaps = g.hull_form(p.hull, form=form, marks=marks, measured=(), report=report)
    p.hull_notes.update(PROFILE_NOTES)
    return gaps


# ---------------------------------------------------------------------------
# Her Builder: the shared helpers' computed figures kept out of her notes, and her sweeps
# ---------------------------------------------------------------------------


class HerBuilder(g.Builder):
    """The generator's Builder, with the figures its shared helpers compute from her own keys kept
    out of her notes (the lead's notes of 2026-10-29, item 2), as the tartane's; and her `sweeps:`
    section's notes written above its keys, which the generator's `dump` does not know."""

    RATED = re.compile(r" -> [0-9.]+ kN")

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.sweeps_notes: dict[str, str] = {}

    def rate_spars(self):
        """`Builder.rate_spars`, its figures left in the file's `rating_kn` alone."""
        super().rate_spars()
        self.notes = {key: self.RATED.sub("", note) for key, note in self.notes.items()}

    def dump(self, path, header):
        """`Builder.dump`, then her sweeps' notes put above the section and its keys, and above
        each fit's `sweeps`, as the generator notes the oars of a boat's file."""
        super().dump(path, header)
        if not self.sweeps_notes:
            return
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        out = []
        in_sweeps = False
        for line in lines:
            if line.startswith("sweeps:"):
                in_sweeps = True
                out.append("# " + self.sweeps_notes["section"])
            elif in_sweeps and not line.startswith("  "):
                in_sweeps = False
            if in_sweeps and (m := re.match(r"^  (\w+):", line)):
                note = self.sweeps_notes.get(m.group(1))
                if note:
                    out.append("  # " + note)
            if re.match(r"^      sweeps: \d+$", line):
                out.append("      # " + self.sweeps_notes["fit"])
            out.append(line)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out) + "\n")


# ---------------------------------------------------------------------------
# The rig (Xeb-D §4): three masts at Forfait's places, three whole lateens, the small lateens
# ---------------------------------------------------------------------------

# Each mast's heel on a keelson over the keel's upper line (JUDGEMENT: none drawn; the tartane's
# 0.25 m).
KEELSON_M = 0.25
HEEL_Z = KEEL_UPPER_Z + KEELSON_M
# A lateen's tack a short drop under its throat, 0.1 of its leech (Xeb-D §4.2, JUDGEMENT: the
# sail three-cornered, Lescallier p. 378, written with four corners for the drawing).
LUFF_OF_LEECH = 0.1
# The small lateens, each about 0.6 of its large one (Xeb-D §4.2, JUDGEMENT: Forfait's "two
# square sails of half the area" for the trade's vessels, p. 129, the nearest figure), cut alike
# about the throat, as the tartane's bouffette.
SMALL_SHARE = 0.6
# The bare mizzen topmast, 0.4 of the mizen (Xeb-D §4.1, JUDGEMENT: Lescallier pp. 398-399, Steel
# "lately added"; Table IV's column 1 gives none), its head above the mizen's cap.
MIZZEN_TOPMAST_OF_MAST = 0.4

CANVAS = {
    "lateen": (2, "JUDGEMENT: no period number for a lateen found; the tartane's great lateen's, "
               "the lugger's lug's"),
    "mizen": (3, "JUDGEMENT: a lighter lateen than the great sails, the tartane's mizen's"),
    "small": (1, "JUDGEMENT: storm lateens, of the heaviest, as the tartane's bouffette"),
}  # fmt: skip
# Rope sizes, inches of circumference (JUDGEMENT: no table of a xebec's rigging found; the
# tartane's sizes for like gear brought to her yards' lengths, the mizen's as the tartane's of
# the like yard), rated by Luce 1866 ch. IV as every line is: (circumference, parts).
LATEEN_ROPE = {
    "fore": {"halyard": (5.5, 2), "guy": (3.5, 1), "vang": (3.0, 1), "sheet": (4.5, 2),
             "tack": (4.5, 1)},
    "main": {"halyard": (6.0, 2), "guy": (4.0, 1), "vang": (3.5, 1), "sheet": (5.0, 2),
             "tack": (5.0, 1)},
    "mizzen": {"halyard": (3.0, 2), "guy": (2.0, 1), "vang": (2.0, 1), "sheet": (2.5, 2),
               "tack": (2.5, 1)},
}  # fmt: skip
SMALL_ROPE = {"fore": (3.5, 2), "main": (4.0, 2), "mizzen": (2.0, 2)}  # sheet; the tack one part
SHROUDS = {"fore": (6.5, 4), "main": (7.0, 4), "mizzen": (4.0, 2)}  # a side
# The winds her yards are rated in (`g.design_kn`): the house's, and the tartane's for a lateen
# yard, 45 knots (her design wind's note: kept aloft in a blow with its small lateen bent).
DESIGN_WIND = dict(g.DESIGN_WIND_KN, lateen=45.0)
NAMES_OF_MASTS = ("fore", "main", "mizzen")
NEXT_AFT = {"fore": "main", "main": "mizzen"}


@dataclass
class Mast:
    """A mast's line in the frame: its x at the deck at side, its rake, its heel, its hounds and
    its head above the water."""

    name: str
    x_deck: float
    deck_z: float
    rake_deg: float
    heel_z: float
    length: float
    head: float

    def x_at(self, z: float) -> float:
        """The mast's raked line's x at a height above the water (a forward rake negative)."""
        return self.x_deck - math.tan(math.radians(self.rake_deg)) * (z - self.deck_z)

    def up(self, along: float) -> float:
        """The height above the water of the point `along` metres up the mast from its heel."""
        return self.heel_z + along * math.cos(math.radians(self.rake_deg))

    @property
    def hounds_z(self) -> float:
        return self.up(self.length - self.head)

    @property
    def head_z(self) -> float:
        return self.up(self.length)


# The middle of her length, E, the book's eslora, in her frame: Liebre's slide has E's middle at
# 290.5 px and her main's stump at 296.0 px, drawn at x +0.02 m (Lie §5.4, §6, measured), so E's
# middle stands 0.45 m abaft the stump, at x -0.43 (computed). Forfait's places are from the middle
# of his length, the length his ratios are on (Table IV: the Caméléon's 118 pieds), and her ratios
# are on E: so her places are from E's middle, not C's (JUDGEMENT on the reading; the design put
# them at C's middle, -13.56, 0.00 and +13.56, where its own check against Liebre's drawn masts,
# within 0.02 of her length, fails at the mizen by 0.023: the cause, mended here and reported).
MAIN_STUMP_PX, E_MIDDLE_PX, MAIN_DRAWN_X = 296.0, 290.5, 0.02
E_MIDDLE_X = round(MAIN_DRAWN_X - (MAIN_STUMP_PX - E_MIDDLE_PX) * SLIDE_M_PER_PX, 2)


def masts() -> dict[str, Mast]:
    """Her three masts at Forfait's places, the main at the middle of her length and the fore
    and the mizen 48 pieds of the Caméléon's 118 before and abaft (the owner's X-2b), each raked
    as the table has it, each heel on a keelson over the keel's upper line."""
    places = {"fore": CAMELEON["fore_place"], "main": 0.0, "mizzen": CAMELEON["mizzen_place"]}
    out = {}
    for name in NAMES_OF_MASTS:
        length, head = CAMELEON[name]
        x = E_MIDDLE_X + by_length(places[name])
        out[name] = Mast(
            name=name,
            x_deck=x,
            deck_z=deck_at(x),
            rake_deg=rake_deg(name),
            heel_z=HEEL_Z,
            length=by_breadth(length),
            head=by_breadth(head),
        )
    return out


def yard_figures(name: str) -> tuple[float, float, float]:
    """A lateen yard's length and its ends (at the car, at the penne), metres."""
    length, (penne, car) = CAMELEON[f"{name}_yard"]
    return by_length(length), by_length(car), by_length(penne)


def car_over_the_beak(m: dict[str, Mast]) -> float:
    """The fore yard's angle to the horizontal at which its car stands over the beak's tip, the
    fore lateen tacked on the beak (Forfait p. 128; Xeb-D §4.2), degrees: by halving."""
    fore = m["fore"]
    yard, _car, _penne = yard_figures("fore")
    reach = lateen.SLING_OF_YARD * yard
    sx = fore.x_at(fore.hounds_z)

    def beyond(deg):
        return sx + reach * math.cos(math.radians(deg)) - BEAK_TIP_X

    lo, hi = 1.0, 89.0
    if beyond(lo) <= 0.0 or beyond(hi) >= 0.0:
        raise ValueError(
            "the fore yard's car cannot be brought over the beak's tip from its sling."
        )
    for _ in range(60):
        mid = (lo + hi) / 2.0
        if beyond(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def clew_at(m: dict[str, Mast], name: str, share: float) -> tuple[float, float]:
    """A lateen's clew on her rail: the fore's and the main's at `share` of the way aft from its
    own mast to the next (its sheet led there, JUDGEMENT), the mizen's at the platform's end, its
    sheet led to it (Xeb-D §4.2)."""
    if name == "mizzen":
        return PLATFORM_END
    own, nxt = m[name].x_deck, m[NEXT_AFT[name]].x_deck
    x = own + share * (nxt - own)
    return (x, rail_at(x))


def cut_one(m: dict[str, Mast], name: str, deg: float, share: float) -> dict:
    """One whole lateen by `lateen.cut`: its yard slung at its mast's hounds on the raked line,
    where its jeers' block hangs at the foot of the head (Forfait p. 121, as the tartane's), at
    `deg`; its luff 0.1 of its leech, found in turn."""
    mast = m[name]
    yard, car, penne = yard_figures(name)
    luff = 1.0
    for _ in range(4):
        c = lateen.cut(
            yard_m=yard,
            car_end_m=car,
            penne_end_m=penne,
            yard_deg=deg,
            sling_z=mast.hounds_z,
            mast_x_at=mast.x_at,
            luff_m=luff,
            clew=clew_at(m, name, share),
        )
        luff = LUFF_OF_LEECH * c["leech"]
    return c


def by_the_yards(m: dict[str, Mast], deg: float) -> dict[str, float]:
    """The fore's and the main's areas wanted: what the mizen's cut leaves of Forfait's 2.093 of
    her length times her breadth (Table IV, column 1: the total, no corner, Pg §7), shared between
    them as the squares of their yards (Xeb-D §4.2: the design's split; the lead's ruling of
    nudge 178, her main her largest sail; JUDGEMENT on the rule)."""
    left = FORFAIT_SAIL_M2 - cut_one(m, "mizzen", deg, 0.0)["area"]
    squares = {name: yard_figures(name)[0] ** 2 for name in ("fore", "main")}
    whole = sum(squares.values())
    return {name: left * sq / whole for name, sq in squares.items()}


def clew_shares(m: dict[str, Mast], deg: float) -> dict[str, float]:
    """The share of the way aft at which the fore's and the main's clews are each put so that its
    lateen has its area by the yards (`by_the_yards`): her plain sail then Forfait's, and its split
    the design's (JUDGEMENT: the clew the one free corner, Forfait giving none), by halving."""
    out = {}
    for name, want in by_the_yards(m, deg).items():
        lo, hi = 0.2, 1.0
        if not cut_one(m, name, deg, lo)["area"] < want < cut_one(m, name, deg, hi)["area"]:
            raise ValueError(
                f"no clew between a fifth of the way aft and the next mast gives the {name} "
                f"lateen its {want:.0f} m² by the squares of the yards."
            )
        for _ in range(50):
            mid = (lo + hi) / 2.0
            if cut_one(m, name, deg, mid)["area"] < want:
                lo = mid
            else:
                hi = mid
        out[name] = (lo + hi) / 2.0
    return out


def about_throat(c: dict, share: float) -> dict:
    """A small lateen cut alike about its large one's throat, `share` of its area."""
    k = math.sqrt(share)
    tack, throat, peak, clew = c["corners"]

    def scaled(p):
        return (throat[0] + k * (p[0] - throat[0]), throat[1] + k * (p[1] - throat[1]))

    corners = [tack, throat, scaled(peak), scaled(clew)]
    area, cx, cz = lateen.area_centroid(corners)
    return {"corners": corners, "area": area, "centre": (cx, cz)}


def lateen_cuts(m: dict[str, Mast]) -> dict:
    """Her three lateens (Xeb-D §4.2), by `lateen.cut`: each yard Forfait's, slung at its mast's
    hounds a third of its length from the car; the fore yard peaked so that its car stands over
    the beak's tip (Forfait p. 128: the fore lateen tacked on the beak), the main's and the
    mizen's at its angle (JUDGEMENT, as the tartane's mizen at her great yard's); each luff 0.1
    of its leech; the clews on her rail, the fore's and the main's each at its own share of the
    way aft to the next mast, put so that her plain sail is Forfait's and split as the squares of
    the yards, her main her largest sail; the mizen's at the platform's end. Then the small
    lateens, each 0.6 of its own, cut alike about its throat."""
    deg = car_over_the_beak(m)
    shares = clew_shares(m, deg)
    out = {"yard_deg": deg, "shares": shares}
    for name in NAMES_OF_MASTS:
        out[name] = cut_one(m, name, deg, shares.get(name, 0.0))
        out[f"{name}.small"] = about_throat(out[name], SMALL_SHARE)
    return out


def above_datum(z: float) -> float:
    return cm(z - DATUM)


def written(corners) -> list[list[float]]:
    """Corners above the datum, to the centimetre, as the file writes them."""
    return [[cm(x), cm(z - DATUM)] for x, z in corners]


def as_water(corners) -> list[tuple[float, float]]:
    """Written corners back above the water."""
    return [(x, z + DATUM) for x, z in corners]


def check_rig(m: dict[str, Mast], cuts: dict) -> list[str]:
    """Xeb-D §1.3's checks on her rig, each raised in words: each lateen's sling a third along its
    yard within 0.1 m of its mast's raked line, its head the yard less its ends, its peak and clew
    inboard of the platform's end, its tack and clew on or above her deck (`lateen.check`); the
    masts at Forfait's places and within 0.02 of her length of Liebre's drawn masts (Lie §5.4);
    her plain sail within the band of Forfait's. Returns the report's sentences."""
    out = []
    drawn = {"fore": 13.76, "main": 0.02, "mizzen": -14.33}
    for name in NAMES_OF_MASTS:
        off = (m[name].x_deck - drawn[name]) / LENGTH
        if abs(off) > 0.02:
            raise ValueError(
                f"her {name} mast stands {off:+.3f} of her length off Liebre's drawn mast; "
                "within 0.02 is wanted (Xeb-D §1.3)."
            )
        yard, car, penne = yard_figures(name)
        cut = dict(cuts[name], corners=as_water(written(cuts[name]["corners"])))
        lateen.check(
            cut,
            lateen.lines(f"{name}.lateen_yard", f"{name}.lateen"),
            mast_x_at=m[name].x_at,
            aft_x=PLATFORM_END[0],
            sail_id=f"{name}.lateen",
            yard_m=yard,
            ends=(car, penne),
            deck_at=lambda x: deck_at(x) - 0.006,  # the corners as written, to the centimetre
        )
    plain = sum(cuts[name]["area"] for name in NAMES_OF_MASTS)
    off = plain / FORFAIT_SAIL_M2 - 1.0
    if abs(off) > SAIL_BAND:
        raise ValueError(
            f"her plain sail is {plain:.1f} m², {off:+.1%} of Forfait's {FORFAIT_SAIL_M2:.1f} m²; "
            f"within ±{SAIL_BAND:.0%} is wanted (Xeb-D §4.2)."
        )
    out.append(
        f"her plain sail {plain:.1f} m² against Forfait's {FORFAIT_SAIL_M2:.1f} m² (2.093 of her "
        f"length times her breadth): {off:+.1%}, the clews put to meet it."
    )
    squares = {name: yard_figures(name)[0] ** 2 for name in NAMES_OF_MASTS}
    split = []
    for name in NAMES_OF_MASTS:
        design = FORFAIT_SAIL_M2 * squares[name] / sum(squares.values())
        off = cuts[name]["area"] / design - 1.0
        if abs(off) > SPLIT_BAND:
            raise ValueError(
                f"her {name} lateen is {cuts[name]['area']:.1f} m², {off:+.1%} of the design's "
                f"{design:.1f} m² by the squares of the yards; within ±{SPLIT_BAND:.0%} is wanted "
                "(Xeb-D §4.2; the lead's ruling of nudge 178)."
            )
        split.append(f"the {name} {cuts[name]['area']:.1f} against {design:.1f} ({off:+.1%})")
    if max(NAMES_OF_MASTS, key=lambda name: cuts[name]["area"]) != "main":
        raise ValueError(
            "her main lateen is not her largest sail; her yards make it so (Forfait's fore yard "
            "0.9 of the main's: the lead's ruling of nudge 178)."
        )
    out.append(
        "her split by the squares of the yards, her main her largest sail: "
        + "; ".join(split)
        + " m²."
    )
    return out


PROV = " Provisional (truth 9), see gen_ships.py."


# ---------------------------------------------------------------------------
# The two files: her name, her era note and header, her role's company and guns
# ---------------------------------------------------------------------------

KINGS, TRADER = "kings", "trader"
FILES = {KINGS: "xebec.yaml", TRADER: "merchant-xebec.yaml"}
PEOPLE = {KINGS: "xebec", TRADER: "merchant-xebec"}
# Her names (JUDGEMENT): the King's xebec her plan's own, Liebre, of the Cazador class (Lie §0);
# the trader a Virgin's name, as the Catalan coasters were named.
NAMES = {KINGS: "Liebre", TRADER: "Nuestra Señora del Carmen"}

RIG_WORDS = (
    "a xebec under three whole lateens: the fore raked forward and tacked on her long beak, the "
    "main raked aft at the middle, the mizen raked aft and sheeted to the railed platform over "
    "her stern, each lateen yard slung a third from its car and changed round its mast; three "
    "small lateens in the sail room for a blow; sweeps between her ports"
)
# Her era note names no later book (the lead's nudge 190, the polacre's rule: an era note is
# served, `x-words:ship-words`); its class and plan are sourced here, at LENGTH and BEAM's notes.
HULL_WORDS = (
    " The Cazador class of 1750, 33.32 by 8.34 m (58 by 14½ codos de ribera), on the plan "
    "of Liebre, Cartagena 1750, measured at her own size; Forfait 1788's all-lateen Caméléon "
    "(Table IV) for her masts, yards and sail by her length and breadth; her draught 3.10 m on her "
    "load line, her waterline 33.2 m."
)


def era_notes(role: str) -> str:
    """Her era note; its first clause, before its colon, is the class her readings serve
    (`api.readings.ship_class_words`)."""
    if role == TRADER:
        return (
            "A Spanish merchant xebec, the same hull as the King's: "
            + RIG_WORDS.replace("; sweeps between her ports", "")
            + "."
            + HULL_WORDS
            + " Unarmed, a trader of eighteen: her master (patrón) and mate, fourteen seamen, a "
            "boy and a cook. Undated. See tools/ships/xebec.py for every figure's source."
        )
    return (
        "A Spanish xebec of war: "
        + RIG_WORDS
        + "."
        + HULL_WORDS
        + " Her class's eighteen 8-pounders of 1759 at nine ports a side, fourteen pedreros on "
        "the rail, sixteen sweeps, and a company of 113, of whom 38 soldiers, as the África's. "
        "Undated. See tools/ships/xebec.py for every figure's source."
    )


def header(role: str) -> str:
    what = (
        "the Spanish navy's cruiser under three lateens, with her class's eighteen 8-pounders"
        if role == KINGS
        else "a merchant xebec of the same hull, unarmed"
    )
    return (
        f"# The xebec {NAMES[role]}: {what};\n"
        "# Winfield's Cazador class of 1750 on the plan of Liebre (measured at her size on the\n"
        "# archive's slide, never copied), her rig Forfait 1788's Caméléon (Table IV).\n"
        "# Generated by tools/gen_ships.py (tools/ships/xebec.py, her lateens by\n"
        "# tools/ships/lateen.py); edit those and rerun, do not edit this file. Her design:\n"
        "# docs/design/Design-Ship-Xebec.md. Rope: the tartane's for like gear (judgement).\n"
        "# Spar ratings are provisional, set for truth 9 with the M1 sail curves; see the\n"
        "# script. Canvas: Steel 1794 vol. I; cloth ratings from the number by Luce App. E.\n"
        "# Units: metres, m2, kg, kN. Comments mark judgements.\n"
    )


def write(out_dir: str, p: Particulars, role: str) -> dict:
    """Build one of her files and dump it to `out_dir`: the hull, the masts and yards, the
    three lateens, the boomkin, the small lateens, the groups and the aliases (Xeb-D §4's
    order); then her ground tackle, company and stores, the guns and the bill, her sweeps, the
    hold, the pumps and the boat (the house's order), and her descriptions. Returns her
    report's figures."""
    report: list[str] = []
    gaps = profile_into(p, report)
    rep: dict = {"hull": report, "gaps": gaps}
    b = HerBuilder(NAMES[role], "xebec", era_notes(role), p.hull, p.hull_notes)
    m = masts()
    cuts = lateen_cuts(m)
    rep["rig"] = check_rig(m, cuts)
    rep.update(masts=m, cuts=cuts)
    spars(b, m, cuts)
    sails(b, cuts)
    groups_and_aliases(b)
    ground_tackle(b)
    company(b, role)
    fits = her_fits(p.hull["profile"], role)
    armament(b, fits, role)
    rep["fits"] = {name: fit_figures(guns) for name, _s, guns, _r, _n in fits}
    quarter_bill(b, fits[0][2], role)
    if role == KINGS:
        sweeps(b)
    hold_pumps_boat(b, role)
    b.descriptions(DESCRIPTIONS[role])
    b.dump(os.path.join(out_dir, FILES[role]), header(role))
    rep["plain"] = sum(
        next(s["area_m2"] for s in b.doc["sails"] if s["id"] == sid)
        for sid in b.doc["groups"]["plain sail"]
    )
    return rep


def loads(cuts: dict) -> dict[str, tuple[float, float, str]]:
    """Each working sail's (area, centre above her water, curve class) for the spars' ratings,
    and each small lateen's for the topmast's."""
    out = {}
    for name in NAMES_OF_MASTS:
        for key in (name, f"{name}.small"):
            c = cuts[key]
            out[key] = (round(c["area"]), round(c["centre"][1], 1), "lateen")
    return out


MAST_WORDS = {
    "fore": "the fore mast (trinquete), 69 pieds heel to head on the Caméléon's 30 of breadth, its "
    "head 6, stepped 48 pieds before the middle on her 118 of length, raked forward 18 lignes a "
    "pied (Forfait 1788 Table IV, column 1, read on the page image: Pg §7), each on her own "
    "breadth and length: the owner's X-2b. A block masthead with sheaves for the jeers, no top, "
    "cap or crosstrees (Steel, Fincham). Liebre draws her fore at x 13.76 m and raked about 20 "
    "degrees forward (Lie §5.4): the eye's check, not a figure (X-2b).",
    "main": "the main mast (maestro), 76 pieds heel to head, its head 7, at the middle, raked aft "
    "16 lignes a pied (Forfait 1788 Table IV, column 1, read: Pg §7; X-2, X-2b). Plainly: Steel's "
    "'nearly upright', Minorca's upright main and Liebre's stump 3 degrees forward disagree with "
    "the table; the owner ruled Forfait's rakes. A block masthead, no top.",
    "mizzen": "the mizen (mesana), 40 pieds heel to head, its head 4, stepped 48 pieds abaft the "
    "middle, raked aft 16 lignes a pied (Forfait 1788 Table IV, column 1, read: Pg §7; Forfait p. "
    "129, the after mast raked aft). Liebre draws hers at x -14.33 m (Lie §5.4).",
}
HEEL_WORDS = (
    " Its heel on a keelson 0.25 m over the keel's upper line (JUDGEMENT: none drawn, the "
    "tartane's), 2.47 m under her water. Her masts' lengths are the table's on the book's 8.34 m "
    "of breadth; the design's 21.11, 19.17 and 11.11 m stand on 14½ codos at 0.574685 m (8.333 m), "
    "a centimetre or two shorter (recorded)."
)
YARD_WORDS = {
    "fore": "the fore lateen yard (entena del trinquete), 108 pieds on the Caméléon's 118, its "
    "ends 4 pieds each, 10½ pouces in the slings (Forfait 1788 Table IV, column 1, read: Pg §7), "
    "0.915 of her length; of two pieces of fir fished together (Lescallier 1791 p. 378)",
    "main": "the main lateen yard (entena maestra), 120 pieds on the Caméléon's 118, longer than "
    "her hull, its ends 4 and 1¼ pieds (the larger taken at the penne as the tartane's: "
    "JUDGEMENT on the order), 11½ pouces in the slings (Forfait 1788 Table IV, column 1, read: Pg "
    "§7); of two pieces fished",
    "mizzen": "the mizen lateen yard, 55 pieds on the Caméléon's 118, its ends 2 pieds each, 6 "
    "pouces (Forfait 1788 Table IV, column 1, read on the page image: Pg §7; the OCR's 0.458 is "
    "another column's)",
}


def spars(b, m: dict[str, Mast], cuts: dict) -> None:
    """Her spars (Xeb-D §4.1, §4.2): three masts at Forfait's places with their lateen yards, the
    mizen's bare topmast, the boomkin beyond the beak. A mast's `x_m` is its line at the datum,
    its `height_m` its head above the datum; a yard's `height_m` its sling's; a bowsprit's its
    heel's."""
    ld = loads(cuts)
    dw = DESIGN_WIND
    deg = cuts["yard_deg"]
    for name in NAMES_OF_MASTS:
        mast = m[name]
        b.spar(
            f"{name}.mast",
            "mast",
            x_m=cm(mast.x_at(DATUM)),
            rake_deg=round(mast.rake_deg, 2),
            height_m=above_datum(mast.head_z),
            rating_kn=g.design_kn([ld[name]], dw["lower"]),
            note=MAST_WORDS[name] + HEEL_WORDS + PROV,
        )
        if name == "mizzen":
            top = MIZZEN_TOPMAST_OF_MAST * mast.length
            b.spar(
                "mizzen.topmast",
                "topmast",
                steps_on="mizzen.mast",
                height_m=cm(top - mast.head),
                rating_kn=g.design_kn([ld["mizzen.small"]], dw["topsail"]),
                note=f"the mizen's bare topmast, one piece, no topgallant, {top:.2f} m, 0.4 of the "
                "mizen (JUDGEMENT: Lescallier pp. 398-399, Steel 'lately added'; Table IV's column "
                "1 gives none), its height above the mizen's head the whole less its doubling. "
                "Bare: no square yard is crossed on it (Xeb-D §4.3, decision 5; a square mizen "
                "topsail would be her head yards and laid aback to heave her to). Rated for the "
                "mizen's small lateen in a topsail's wind (JUDGEMENT: it carries no sail)." + PROV,
            )
        yard, car, penne = yard_figures(name)
        b.spar(
            f"{name}.lateen_yard",
            "lateen_yard",
            on=f"{name}.mast",
            length_m=cm(yard),
            height_m=above_datum(cuts[name]["sling"][1]),
            rating_kn=g.design_kn([ld[name]], dw["lateen"]),
            note=YARD_WORDS[name] + ", slung by its parrel a third of its length from the car at "
            "the mast's hounds, where its jeers' block hangs at the foot of the head (Forfait p. "
            f"121, as the tartane's); height_m the sling. Peaked {deg:.1f} degrees, the fore "
            "yard's angle with its car over the beak's tip (her report; JUDGEMENT for the main and "
            "the mizen, at the fore's). Not braced: its trim is its sheet's, its ourses' and its "
            "vangs'.",
        )
    beak_z = beak_top_line()
    heel_z = (beak_z[0][1] + beak_z[1][1]) / 2.0
    b.spar(
        "bowsprit",
        "bowsprit",
        x_m=STEM_HEAD[0],
        length_m=cm(BEAK_TIP_X + BOOMKIN_BEYOND - STEM_HEAD[0]),
        height_m=above_datum(heel_z),
        rating_kn=g.design_kn([ld["fore"]], dw["lateen"]),
        note="the boomkin, 'a sort of boomkin woolded and confined to the prow' (Steel), laid on "
        "the beak from the stem head and 3.9 m beyond the beak's tip, the length Liebre shows "
        "before the slide's edge cuts it (Lie §5.1; JUDGEMENT on its length; the owner's X-3); "
        "steeved about 5 degrees on the slide, filed level (the schema's bowsprit takes no "
        "steeve), its heel at the beak's mean height (JUDGEMENT). A fixed spar: the fore tack's "
        "lashing and the fore ourse's lead (Forfait p. 128: the fore lateen tacked on the beak). "
        "Rated for the fore lateen in a lateen yard's wind (JUDGEMENT)." + PROV,
    )
    for name in NAMES_OF_MASTS:
        circ, parts = SHROUDS[name]
        b.sided(
            f"{name}.shrouds",
            "shroud",
            f"{name}.mast",
            rating=g.rope_kn(circ, parts),
            note=f"the {name} mast's column shrouds, {parts} a side of {circ:g} in (JUDGEMENT on "
            "the count and the size): a pendant from the masthead, a single block at its foot and "
            "a runner set up by a tackle to the gunwale, cast off when the yard is changed round "
            "the mast (Lescallier pp. 377-378; Röding).",
        )


def lateen_lines(b, name: str) -> None:
    """A lateen's lines by `lateen.lines` (Lescallier p. 379), each rated from its size."""
    rope = LATEEN_ROPE[name]
    lead = {
        "fore": "the forward one to the boomkin's end",
        "main": "the forward one to the fore channel",
        "mizzen": "the forward one to the main channel",
    }[name]
    words = {
        "jeers": "the jeers (drisse) through the masthead's sheave (Forfait p. 121)",
        "ourse": f"the ourses at the car to windward, {lead} (Lescallier pp. 379, 393; Steel): a "
        "guy a side, as the settee's are filed",
        "oste": "the brace (oste) at the penne on its pendant: a vang a side, a lateen yard being "
        "no braced yard",
        "van": "the vang (van) at the penne on its pendant and fall, which steadies the yard and "
        "takes its strain: a vang a side",
        "sheet": "the one sheet, hauled aft and to leeward (Lescallier p. 379)"
        + (", led to the platform's end" if name == "mizzen" else ""),
        "tack": "the tack at the car's lashing"
        + (", on the beak (Forfait p. 128)" if name == "fore" else ""),
    }
    seen = set()
    for lid, cls, of, side in lateen.lines(f"{name}.lateen_yard", f"{name}.lateen"):
        circ, parts = rope[cls]
        part = lid.split(".")[-2] if side else lid.split(".")[-1]
        note = None
        if part not in seen:
            seen.add(part)
            note = f"{words[part]}; {circ:g} in" + (f", {parts} parts" if parts > 1 else "")
            note += " (JUDGEMENT)."
        b.line(lid, cls, of, side=side, rating=g.rope_kn(circ, parts), note=note, parts=parts)


SAIL_WORDS = {
    "fore": "the fore lateen (vela del trinquete), whole, three-cornered (Lescallier p. 378), its "
    "car over the beak's tip and tacked there (Forfait p. 128)",
    "main": "the main lateen (vela maestra), whole, three-cornered (Lescallier p. 378), her "
    "largest sail, on the longest of her yards",
    "mizzen": "the mizen lateen (mesana), whole, its sheet led to the railed platform's end over "
    "the stern (Lie §5.1; Xeb-D §4.2), worked as a ship's mizen going about and eased as she "
    "pays off",
}


def sails(b, cuts: dict) -> None:
    """Her sails (Xeb-D §4.2): the three whole lateens; in the sail room the three small."""
    deg, shares = cuts["yard_deg"], cuts["shares"]
    for name in NAMES_OF_MASTS:
        c = cuts[name]
        corners = written(c["corners"])
        area, cx, cz = lateen.area_centroid(as_water(corners))
        canvas = CANVAS["mizen" if name == "mizzen" else "lateen"]
        clew = (
            "at the platform's end, its sheet's lead"
            if name == "mizzen"
            else f"on her rail {shares[name]:.2f} of the way aft to the next mast"
        )
        b.sail(
            f"{name}.lateen",
            "lateen",
            yard=f"{name}.lateen_yard",
            area_m2=round(area),
            reef_bands=0,
            x_m=cm(cx),
            centre_height_m=round(cz, 1),
            canvas_no=canvas[0],
            cloth_rating_kn=g.cloth(round(area), canvas[0]),
            corners_m=corners,
            note=f"{SAIL_WORDS[name]}; cut by tools/ships/lateen.py: its head the yard less its "
            f"ends (Forfait p. 121), the yard peaked {deg:.1f} degrees, the tack a luff of 0.1 of "
            f"the leech under the throat (JUDGEMENT, Xeb-D §4.2), the clew {clew}. The fore's and "
            "the main's clews are each put so that her plain sail is Forfait's 2.093 of her "
            "length times her breadth (Table IV, column 1: the total, no corner), shared by the "
            "squares of the yards, her main her largest sail (Xeb-D §4.2; JUDGEMENT on the "
            "corner and the rule). No reef "
            "bands: her small lateen is shifted for it (Falconer; Fincham p. 60; Steel). Whole, "
            "with no cut_at_mast, and dipping: set to leeward of its mast and changed round it by "
            "itself (the engine's step A1a)." + g.canvas_note(canvas),
            dipping=True,
        )
    for name in NAMES_OF_MASTS:
        c = cuts[f"{name}.small"]
        corners = written(c["corners"])
        area, cx, cz = lateen.area_centroid(as_water(corners))
        b.sail(
            f"{name}.small_lateen",
            "lateen",
            yard=f"{name}.lateen_yard",
            area_m2=round(area),
            x_m=cm(cx),
            centre_height_m=round(cz, 1),
            canvas_no=CANVAS["small"][0],
            cloth_rating_kn=g.cloth(round(area), CANVAS["small"][0]),
            corners_m=corners,
            bent=False,
            in_place_of=f"{name}.lateen",
            note=f"the small {name} lateen, bent to the same yard in the large one's place in a "
            "blow (Falconer; Fincham p. 60; Steel; Lescallier p. 395, the bouffette): 0.6 of its "
            "area (JUDGEMENT: Forfait's 'two square sails of half the area' for the trade's "
            "vessels, p. 129, the nearest figure), cut alike about its throat as the tartane's "
            "bouffette; in the sail room; dipping as its large one."
            + g.canvas_note(CANVAS["small"]),
            dipping=True,
        )
    for name in NAMES_OF_MASTS:
        lateen_lines(b, name)
    for name in NAMES_OF_MASTS:
        circ, parts = SMALL_ROPE[name]
        sid = f"{name}.small_lateen"
        b.line(f"{sid}.sheet", "sheet", sid, rating=g.rope_kn(circ, parts), parts=parts)
        b.line(f"{sid}.tack", "tack", sid, rating=g.rope_kn(circ, 1))


def groups_and_aliases(b) -> None:
    """Her groups and aliases (Xeb-D §4.2): never "courses", her lateens being no courses (the
    gale's reduction must not reef them as such). Her design's "lateens" group waits, as the
    tartane's did, on a one-word family the standing book's fitting knows
    (`standing.book.SAIL_FAMILIES`, truth 7-625), which is not hers to add."""
    working = ["fore.lateen", "main.lateen", "mizzen.lateen"]
    small = ["fore.small_lateen", "main.small_lateen", "mizzen.small_lateen"]
    b.group("plain sail", working)
    b.group("all sail", working)
    b.group("fore-and-aft sails", working)
    b.group("storm canvas", small)
    b.group("lower masts", ["fore.mast", "main.mast", "mizzen.mast"])
    for words, target in (
        ("foresail", "fore.lateen"),
        ("fore sail", "fore.lateen"),
        ("the foresail", "fore.lateen"),
        ("fore lateen", "fore.lateen"),
        ("the fore lateen", "fore.lateen"),
        ("mainsail", "main.lateen"),
        ("main sail", "main.lateen"),
        ("the mainsail", "main.lateen"),
        ("main lateen", "main.lateen"),
        ("the main lateen", "main.lateen"),
        ("mizen", "mizzen.lateen"),
        ("mizzen", "mizzen.lateen"),
        ("the mizen", "mizzen.lateen"),
        ("mizen lateen", "mizzen.lateen"),
        ("the mizen lateen", "mizzen.lateen"),
        ("small foresail", "fore.small_lateen"),
        ("the small foresail", "fore.small_lateen"),
        ("small mainsail", "main.small_lateen"),
        ("the small mainsail", "main.small_lateen"),
        ("small mizen", "mizzen.small_lateen"),
        ("the small mizen", "mizzen.small_lateen"),
        ("fore yard", "fore.lateen_yard"),
        ("main yard", "main.lateen_yard"),
        ("mizen yard", "mizzen.lateen_yard"),
        ("boomkin", "bowsprit"),
        ("the boomkin", "bowsprit"),
    ):
        b.alias(words, target)


# ---------------------------------------------------------------------------
# Her company, her stores, her ground tackle, her boat (Xeb-D §8, §14)
# ---------------------------------------------------------------------------

# The King's 113 (Xeb-D §8.1; James 1837 vol. II p. 365, the África's): 75 seamen and boys and 38
# soldiers, the soldiers a station of their own (the Diana's marines; the spanish kit,
# data/marines.yaml, by her nation). The seamen's stations by her work (JUDGEMENT): no tops, her
# hands work from the deck stations, as the tartane's. The trader's 18 (JUDGEMENT, §8.1): the
# master (patrón) and the mate as posts heading the larboard and starboard watch (ruling 11, as
# the tartane's), fourteen seamen, a boy and a cook.
COMPANY = {
    KINGS: {
        "complement": 113,
        "stations": {
            "forecastle": 22,
            "afterguard": 20,
            "waisters": 18,
            "marines": 38,
            "idlers": 8,
        },
        "ratings": {"able": 0.45, "ordinary": 0.35, "landsman": 0.20},
        "idlers": {
            "carpenter's crew": 2,
            "sailmaker's crew": 1,
            "cooper": 1,
            "cook": 1,
            "steward": 1,
            "servant": 1,
            "surgeon's mate": 1,
        },
        "water_tons": 25,
        "provisions_days": 60,
        "cordage_fathoms": 250,
        "shot_plugs": 16,
    },
    TRADER: {
        "complement": 18,
        "stations": {"forecastle": 8, "afterguard": 7, "idlers": 1},
        "ratings": {"able": 0.75, "ordinary": 0.20, "landsman": 0.05},
        "idlers": {"cook": 1},
        "water_tons": 5,
        "provisions_days": 30,
        "cordage_fathoms": 120,
        "shot_plugs": 4,
    },
}
STATION_WORDS = {
    "forecastle": "Hands per station, both watches together (Xeb-D §8; JUDGEMENT): she has no "
    "tops, and her hands work from the deck stations, as the tartane's. Forecastlemen, for the "
    "anchors, the beak and the fore lateen's car and ourses",
    "afterguard": "Afterguard, at the lateens' sheets, the mizen and the helm",
    "waisters": "Waisters, the guns' crews beyond the sail's hands, and the sweeps",
    "marines": "Her soldiers, 38 of the África's 113 (James 1837 vol. II p. 365): at small arms in "
    "action and at the sweeps by the bill (Xeb-D §6, §8.2), the marines' kit by her nation's "
    "(data/marines.yaml, spanish)",
    "idlers": "Idlers: the trades below",
}
# Her burthen for the house's rules of tackle and hold (Xeb-D §2.1, §14): about 370 tons on
# Liebre's puntal (computed in the design; JUDGEMENT on the rule).
BURTHEN_TONS = 370.0
# Her boats (Xeb-D §14): the King's a launch, 25 ft, the house's launch's file (Luce's rule gives
# 27 ft on her length: the house's nearest launch, JUDGEMENT); the trader's a long-boat, 18 ft, as
# the bilander's, a trader with one boat (JUDGEMENT; old: a yawl of 16 ft, the tartane's road, which
# carries a tenth of a ton and could not take her own kedge of 120 kg, package 151); both aboard at
# the start (the owner's B-1).
BOATS = {
    KINGS: ("launch", "launch", "the launch", 25.0, "data/ships/boat-launch-25.yaml"),
    TRADER: ("boat", "launch", "the boat", 18.0, "data/ships/boat-launch-18.yaml"),
}


def company(b, role: str) -> None:
    """Her crew section (Xeb-D §8), the people drawn at muster from her people file (§8.3), and
    her stores beside them (§14). Her complement checked against her posts and stations."""
    c = COMPANY[role]
    posts, drawn = g.wardroom(PEOPLE[role])
    on_stations = sum(c["stations"].values())
    if len(posts) + on_stations != c["complement"]:
        raise ValueError(
            f"xebec: her {len(posts)} posts and {on_stations} hands on station make "
            f"{len(posts) + on_stations}, not her {c['complement']}."
        )
    complement_words = {
        KINGS: "113, the África's (James 1837 vol. II p. 365): 75 seamen and boys and 38 "
        "soldiers. Beside her: the regulation of 1788's xebec with lateen sails of 16 to 20 guns, "
        "142 with 26 soldiers (Winfield et al. 2023 p. 1446; VR-Sp §15); Nuestra Señora de África "
        "(ii), 127 (VR-Sp §13). The regency's 150 and the privateer's 59 are departures for their "
        "fits, recorded (Xeb-D §8.1).",
        TRADER: "Eighteen (Xeb-D §8.1, JUDGEMENT): her master (patrón) and mate heading the two "
        "watches, fourteen seamen, a boy and a cook: between the merchant rule's five a hundred "
        "tons and Falconer's 'labour of three square-rigged ships'.",
    }[role]
    entries = [
        (("complement",), c["complement"], complement_words),
        (
            ("names",),
            "spanish",
            "Her people's names from the spanish list in data/crew/names.yaml (N1), which reads "
            "her as Spain's where a scenario gives no nation (world/nations.py); a scenario names "
            "her nation and her people as it will.",
        ),
    ]
    for st, n in c["stations"].items():
        entries.append((("stations", st), n, STATION_WORDS[st] + f": {n}."))
    entries += [
        (
            ("ratings", "able"),
            c["ratings"]["able"],
            "Share of the seamen by rating (JUDGEMENT): "
            + (
                "a coaster's able seamen, her boy a landsman."
                if role == TRADER
                else "a King's cruiser's mixed company of the Mediterranean levy."
            )
            + f" Able: {c['ratings']['able']:.2f}.",
        ),
        (("ratings", "ordinary"), c["ratings"]["ordinary"], None),
        (("ratings", "landsman"), c["ratings"]["landsman"], None),
    ]
    entries += [
        (
            ("posts", post),
            None,
            (
                f"Station holders by post (spec M3 2.3): {' and '.join(posts)}, as "
                f"data/people/{PEOPLE[role]}.yaml gives them; names are drawn at muster."
            )
            if i == 0
            else None,
        )
        for i, post in enumerate(posts)
    ]
    for i, (trade, n) in enumerate(c["idlers"].items()):
        entries.append(
            (
                ("idlers_by_trade", trade),
                n,
                "How the idlers are made up (JUDGEMENT)." if i == 0 else None,
            )
        )
    days = c["provisions_days"]
    entries += [
        (
            ("stores", "water_tons"),
            c["water_tons"],
            f"Water for {days} days: {c['complement']} men at a gallon a day, and some over "
            "(JUDGEMENT; Xeb-D §14).",
        ),
        (
            ("stores", "provisions_days"),
            days,
            "Provisions: two months, a Mediterranean cruiser's from her port (JUDGEMENT)."
            if role == KINGS
            else "Provisions: a month, a coaster's passage and its delays (JUDGEMENT).",
        ),
        (("stores", "spare_spars"), {}, None),
        (("stores", "cordage_fathoms"), c["cordage_fathoms"], "Spare rope (JUDGEMENT)."),
        (
            ("stores", "shot_plugs"),
            c["shot_plugs"],
            g.SHOT_PLUGS_NOTE
            + (" A cruiser of her size's (JUDGEMENT)." if role == KINGS else " A trader's 4."),
        ),
        *g.ration_entries(
            "a coaster's articles promised the like, as the merchant brig's (judgement: no scale "
            "of the period's Mediterranean service is in the references)"
            if role == TRADER
            else "a King's xebec victualled as the King's ships (judgement)"
        ),
    ]
    b.crew(entries)
    b.people(
        "The named people beyond the posts (package 35, spec M5 §22): "
        + (
            "the guardiamarina as the messenger, the sergeant of her soldiers"
            if role == KINGS
            else "the boy as the messenger"
        )
        + f"; see data/people/{PEOPLE[role]}.yaml.",
        drawn,
    )
    b.spare_spars(
        "The booms: a spare lateen yard's piece (Xeb-D §14; JUDGEMENT after Luce 1866 ch. XVII, "
        "scaled down); see tools/ships/xebec.py.",
        [("yard", 1, "A spare piece of a lateen yard, fished in for a sprung one (JUDGEMENT).")],
    )
    canvas = {s["id"]: s["canvas_no"] for s in b.doc["sails"]}
    b.sail_room(
        "The sail room (spec 3b §6.3): her spare sails (Xeb-D §14); see tools/ships/xebec.py.",
        [
            (
                "main.lateen",
                canvas["main.lateen"],
                "A second main lateen, the sail she wears out (JUDGEMENT).",
            ),
            (
                "fore.small_lateen",
                canvas["fore.small_lateen"],
                "The three small lateens, her storm canvas (Xeb-D §4.2; spec 3b §6.4).",
            ),
            ("main.small_lateen", canvas["main.small_lateen"], None),
            ("mizzen.small_lateen", canvas["mizzen.small_lateen"], None),
        ],
    )


def ground_tackle(b) -> None:
    """Her ground tackle by the house's rule on her burthen, beam and draught (Xeb-D §14; the
    brig's and the bilander's)."""
    g.ground_tackle_for(b, BURTHEN_TONS, BREADTH / FT, DRAUGHT / FT)
    b.tackle_notes[("anchors", "best_bower")] += (
        " Her burthen about 370 tons on Liebre's puntal (Xeb-D §2.1, computed; JUDGEMENT on the "
        "rule)."
    )


def hold_pumps_boat(b, role: str) -> None:
    """Her hold a trader's half of her burthen, a cruiser's share for the King's; two hand pumps
    (Xeb-D §14: two pumps, JUDGEMENT on their kind); her one boat, aboard at the start."""
    kings = role == KINGS
    g.hold_for(
        b,
        BURTHEN_TONS,
        kings,
        "a cruiser's stores and prizes: judgement, a ship of war's share"
        if kings
        else "a coaster's hold, her trade: judgement, the merchant brig's share",
    )
    b.pumps(
        g.PUMPS_NOTE + " Two hand pumps (Xeb-D §14; JUDGEMENT on their kind).",
        g.pump_entries(0, 2, ["the starboard pump", "the larboard pump"]),
    )
    bid, kind, name, feet, file = BOATS[role]
    launch = g.LAUNCH_LENGTH_FACTOR * math.sqrt(LENGTH / FT)
    if not kings:
        launch *= g.SMALL_VESSEL_BOAT_FACTOR
    note = (
        f"Her one boat, a launch of {feet:g} ft, the house's launch's file (Luce's rule gives "
        f"{launch:.0f} ft on her length: the nearest launch filed, JUDGEMENT; Xeb-D §14). "
        if kings
        else f"Her one boat, a long-boat of {feet:g} ft, as the bilander's (JUDGEMENT; Xeb-D "
        "§14 has a yawl of 16 ft, which could not carry her kedge). "
    ) + (
        "Griped on deck at the start, as every ship's boat is (the owner's B-1), hoisted out by "
        "order and in again."
    )
    b.boats(
        g.BOATS_NOTE,
        g.boat_entries(LENGTH / FT, kings, [(bid, kind, name, feet / launch, note, file)]),
    )


# ---------------------------------------------------------------------------
# Her guns, magazine and quarter bill (Xeb-D §7; package 81's checklist), and her sweeps (§6)
# ---------------------------------------------------------------------------

# Her guns' weights, the nearest pattern in Adye's tables (package 81's item 4): the 8 at the 9 of
# 7 ft 6 in, 24½ cwt (`period.ADYE_LONG_GUN_CWT`; JUDGEMENT, the British run 6 and 9, the Armada's
# iron 8 not yet read: Xeb-D §7.1), listed; the 6 at the 6 of 8 ft, 22 cwt (the same table); the
# 4 at the 4 of 6 ft, 12 cwt 1 qr (Adye 1804 p. 155, the tartane's reading). Their crews,
# Falconer's to a number (`period.FALCONER_CREW`), the 8's the 9's six (JUDGEMENT, the nearest).
GUN_CWT = {8: period.ADYE_LONG_GUN_CWT[9][(7, 6)], 6: period.ADYE_LONG_GUN_CWT[6][(8, 0)], 4: 12.25}
GUN_CREW = {8: period.FALCONER_CREW[9], 6: period.FALCONER_CREW[6], 4: period.FALCONER_CREW[4]}
SWEEPS = 16
# The fits (Xeb-D §7.1): (name, source, pounder, the ports by number from forward, swivels, the
# allowance, sweeps, note). The pedreros are filed as the house's swivel, the one swivel pattern
# the files carry (JUDGEMENT: the Regulation's 2-pounder pedrero and James's brass 4-pounders on
# swivels recorded in words, no pattern of either filed).
ALL_PORTS = tuple(range(1, 10))
MIDSHIP_SEVEN = tuple(range(2, 9))
FITS = {
    KINGS: [
        (
            "cazador 1759",
            "Winfield et al. 2023, pp. 1141-1158, the Cazador class by 1759 (book, by Lie §0); "
            "the owner's X-6",
            8,
            ALL_PORTS,
            14,
            "kings",
            SWEEPS,
            "Her class's guns by 1759 (the owner's X-6, the default): eighteen long 8-pounders, a "
            "gun at every port, and fourteen pedreros on the rail, seven a side (the class's as "
            "built in 1750: JUDGEMENT for 1759, the book giving none then). The 1750 count of "
            "sixteen 8-pounders is recorded, not filed. The 8 filed at Adye's 9 of 7 ft 6 in, "
            "24½ cwt (JUDGEMENT, the Armada's iron 8 not read: Xeb-D §7.1), its weight listed; six "
            "men to the pair, Falconer's to a 9. The King's allowance of shot (JUDGEMENT, as every "
            "man of war's file).",
        ),
        (
            "regulation 1752",
            "Winfield et al. 2023, pp. 1134-1136, the Regulation of 5 August 1752 (book)",
            4,
            MIDSHIP_SEVEN,
            20,
            "kings",
            SWEEPS,
            "The Regulation's xebec: fourteen long 4-pounders at the seven ports of nine nearest "
            "midships, the foremost and the aftermost of each side empty (JUDGEMENT: the weight "
            "amidships), and twenty pedreros on the rail, ten a side.",
        ),
        (
            "regulation 1752, of 18",
            "Winfield et al. 2023, pp. 1134-1136, the Regulation of 5 August 1752 (book)",
            6,
            ALL_PORTS,
            30,
            "kings",
            SWEEPS,
            "The Regulation's xebec of eighteen: long 6-pounders at every port, and thirty "
            "pedreros, fifteen a side (Minorca's own count, and the class's count by 1759).",
        ),
        (
            "africa 1799",
            "James 1837 vol. II p. 365 (book)",
            4,
            MIDSHIP_SEVEN,
            4,
            "kings",
            SWEEPS,
            "The África's: fourteen long Spanish 4-pounders at the seven midship ports, and four "
            "brass 4-pounders on swivels, filed as the house's swivels (JUDGEMENT, above).",
        ),
        (
            "privateer",
            "James 1837 vol. V p. 128 (book), the César's four guns",
            4,
            (4, 6),
            6,
            "hired",
            SWEEPS,
            "A privateer's: four long 4-pounders at the ports either side of the midship port, "
            "and six swivels (JUDGEMENT on the César's four guns); her own company of 59 is a "
            "departure, the file's 113 filed (Xeb-D §8.1). A privateer's allowance of shot, the "
            "hired cutter's (JUDGEMENT).",
        ),
    ],
    TRADER: [
        (
            "armed merchant",
            "JUDGEMENT, the bilander's road (Xeb-D §7.1)",
            4,
            (5,),
            4,
            "merchant",
            None,
            "A trader's guns against the corsairs: two long 4-pounders at the midship ports and "
            "four swivels on the rail (JUDGEMENT); a merchant's allowance of shot. No sweeps: "
            "none of a merchant xebec's was read (Xeb-D §6).",
        ),
    ],
}
ROUNDS = {"kings": g.KINGS_ROUNDS, "hired": g.HIRED_ROUNDS, "merchant": g.MERCHANT_ROUNDS}
# The pedreros on the rail, spread evenly from her quarter to her bow, none drawn (JUDGEMENT).
SWIVEL_RUN = (-11.0, 11.5)
SMALL_ARMS = {KINGS: 8, TRADER: 2}
BOARDERS = {KINGS: 30, TRADER: 6}
PORTS_NOTE = (
    " Each in its own port, numbered from forward, its height the port's sill (Liebre's drawn "
    "sills, Lie §5.3); plainly, the sills stand 0.89 m above the deck at side as line A puts it, "
    "high for a carriage gun (Xeb-D §7.2 item 2; for the lead, §18.3 item 6c)."
)


def her_guns(profile: dict, pounder: int, numbers, swivel_count: int, note: str | None) -> list:
    """A fit's guns: a pair of `pounder` long guns at each port numbered in `numbers` from
    forward, its height the port's sill; `swivel_count` swivels on the rail, spread evenly."""
    ports = sorted(profile["ports_m"]["upper"], key=lambda t: -t[0])
    guns = []
    for number in numbers:
        x, sill, _hb = ports[number - 1]
        made = g.broadside_pair(
            number,
            "long",
            pounder,
            GUN_CWT[pounder],
            x,
            sill,
            note if not guns else None,
            deck="upper",
            round_to=0.01,
        )
        for gun, _ in made:
            gun["crew"] = GUN_CREW[pounder]  # an existing key, so the key order stands
        guns += made
    if swivel_count:
        pairs = swivel_count // 2 + swivel_count % 2
        lo, hi = SWIVEL_RUN
        xs = [hi - (hi - lo) * i / max(1, pairs - 1) for i in range(pairs)]
        on_the_rail = g.swivels(
            swivel_count,
            xs,
            0.0,
            f"{swivel_count} pedreros on the rail as the house's half-pounder swivels, spread "
            "evenly from her bow to her quarter (JUDGEMENT on their places, none drawn), a man "
            "each when a man is spare.",
            round_to=0.01,
        )
        for gun, _note in on_the_rail:
            gun["height_m"] = cm(rail_at(gun["x_m"]))
        guns += on_the_rail
    return guns


def her_fits(profile: dict, role: str) -> list:
    """Her fits as `Builder.armament` takes them, each with its sweeps."""
    out = []
    for name, source, pounder, numbers, swivel_count, rounds, sweeps_n, note in FITS[role]:
        guns = her_guns(profile, pounder, numbers, swivel_count, note + PORTS_NOTE)
        long_guns = sum(1 for gun, _ in guns if gun["kind"] == "long")
        magazine = g.fit_magazine(
            guns,
            {"long": ROUNDS[rounds], "swivel": g.SWIVEL_ROUNDS},
            g.exercise_allowance(long_guns) if rounds == "kings" else 0,
        )
        out.append((name, source, guns, magazine, sweeps_n))
    return out


def fit_figures(guns) -> tuple[int, int, int]:
    """A fit's pieces, its broadside in pounds, and the men its side wants at the beat."""
    side = [gun for gun, _ in guns if gun["place"] != "broadside" or gun["side"] == g.SIDES[0]]
    broadside = sum(gun["pounder"] for gun in side if gun["place"] == "broadside")
    return len(guns), broadside, sum(gun["crew"] for gun in side)


def armament(b, fits, role: str) -> None:
    """Her fits (Xeb-D §7.1), the King's file's default "cazador 1759" (X-6), the trader's
    unarmed with an armed merchant's fit; each fit's sweeps (§6)."""
    notes = {name: note for name, _s, _p, _n, _sw, _r, _sp, note in FITS[role]}
    b.armament(
        "The armament (spec M7 7; package 70): "
        + (
            "her five fits by their sources (Xeb-D §7.1), the default her class's guns of 1759 "
            "(the owner's X-6); the regency's fit is held for package 123 (the corsair's role). "
            if role == KINGS
            else "unarmed by default, and an armed merchant's fit (Xeb-D §7.1). "
        )
        + "Every figure's source is in tools/ships/xebec.py.",
        "cazador 1759" if role == KINGS else g.UNARMED,
        [(name, source, guns, magazine, notes[name]) for name, source, guns, magazine, _s in fits],
    )
    for name, _source, _guns, _magazine, sweeps_n in fits:
        if sweeps_n:
            b.doc["armament"]["fits"][name]["sweeps"] = sweeps_n


def quarter_bill(b, guns, role: str) -> None:
    kings = role == KINGS
    b.quarter_bill(
        g.QUARTER_BILL_NOTE,
        [
            (
                "forecastle",
                4 if kings else 2,
                "The trimmers: forecastlemen for the fore lateen's car and ourses (JUDGEMENT).",
            ),
            ("afterguard", 4 if kings else 2, "The afterguard at the lateens' sheets (JUDGEMENT)."),
        ],
        2 if kings else 1,
        0,
        "sail before guns",
        {
            "helm": (
                "Two at the wheel (JUDGEMENT: a wheel, Xeb-D §12)."
                if kings
                else "One at the wheel (JUDGEMENT: a wheel, Xeb-D §12)."
            ),
            "powder": "The powder beyond the idlers: none; her idlers pass the cartridges "
            "(JUDGEMENT).",
            "priority": g.PRIORITY_NOTE,
        },
        small_arms=SMALL_ARMS[role],
        boarders=BOARDERS[role],
        small_arms_note=(
            "Eight of her seamen at small arms beside her soldiers at their own station "
            "(JUDGEMENT, the brig's)."
            if kings
            else "Two of her best shots (JUDGEMENT)."
        ),
        boarders_note=(
            "Thirty of her seamen with cutlass and pistol, her soldiers beside them (JUDGEMENT, "
            "the brig's)."
            if kings
            else "Six of her seamen (JUDGEMENT)."
        ),
        filling=g.filling_party(guns),
    )


SWEEPS_SPEC = {"number": SWEEPS, "men_each": 3, "thrust_n": 50, "power_w": 60, "tiring_h": 3.0}
SWEEPS_NOTES = {
    "section": "Her sweeps (package 90, Xeb-D §6; stage 0's SweepsSpec): a ship's own, never "
    "`oars:`, which makes a hull a boat. Read by nothing until the engine's step A7 builds them.",
    "number": "Sixteen, eight a side, a sweep port between each pair of her nine gunports "
    "(Willaumez 1831, CHEBEC; the owner's X-7; JUDGEMENT on her nine ports).",
    "men_each": "Three at each (JUDGEMENT: between a boat's one and a galleass's six or seven, "
    "Falconer, for a sweep of her length).",
    "thrust_n": "A man's pull, package 82's boats' (physics/oars.py), one law for every oar.",
    "power_w": "A man's power, the same.",
    "tiring_h": "Fitted so that her speed falls by about half in three hours, Forfait 1788 p. "
    "126's galley's shape (JUDGEMENT).",
    "fit": "Her sweeps with this fit (Xeb-D §6: the King's and the privateer's with them).",
}


def sweeps(b) -> None:
    """Her `sweeps:` section (Xeb-D §6), its notes written above it by `HerBuilder.dump`."""
    b.doc["sweeps"] = dict(SWEEPS_SPEC)
    b.sweeps_notes = dict(SWEEPS_NOTES)


# ---------------------------------------------------------------------------
# Her descriptions (Xeb-D §9, §10), in her own files by SW-4's form
# ---------------------------------------------------------------------------

DESCRIPTIONS = {
    KINGS: [
        (
            "xebec",
            "a xebec",
            "a xebec of war, nine ports a side",
            "The tops make her out a xebec: three masts, long lateen yards, the fore raked far "
            "forward (Röding, 'weit vorüber'); a polacre's tops show a square main and the "
            "tartane one mast (judgement on the words, Xeb-D §10). Within a mile and a half her "
            "nine ports a side. Her fit her file's default, her class's guns of 1759; the King's "
            "ship's role, a cruiser and a commodore's (Xeb-D §9.1; Build-Ships.md §8.2).",
            "cazador 1759",
            ["kings-ship", "cruiser", "commodore"],
        ),
        (
            "privateer xebec",
            "a xebec",
            "a xebec, pierced for guns, full of men",
            "At four miles a xebec, as the King's; within a mile and a half the glass finds her "
            "ports and her crowded decks (judgement on the words, Xeb-D §10). Barcelona's César, "
            "France's Espérance (Xeb-D §9.1); the privateer's fit and role.",
            "privateer",
            ["privateer"],
        ),
    ],
    TRADER: [
        (
            "merchant xebec",
            "a xebec",
            "a xebec, deep laden",
            "At four miles a xebec, as the King's; 'deep laden' the merchantman's look, as the "
            "merchant brig's and the tartane's (judgement on the words, Xeb-D §10). Unarmed, her "
            "file's default; a merchant's role in the coasting trade of Catalonia, the Balearics, "
            "Genoa and Malta (Xeb-D §9.1).",
            g.UNARMED,
            ["merchant"],
        ),
    ],
}


# ---------------------------------------------------------------------------
# The generator's report and the hook
# ---------------------------------------------------------------------------


def centre_of_effort(cuts: dict) -> tuple[float, float, float]:
    """Her plain sail's area and centre (x, z above her water), from her cuts."""
    parts = [(cuts[n]["area"], *cuts[n]["centre"]) for n in NAMES_OF_MASTS]
    area = sum(a for a, _, _ in parts)
    return area, sum(a * x for a, x, _ in parts) / area, sum(a * z for a, _, z in parts) / area


def her_report(p: Particulars, rep: dict, role: str) -> str:
    """The generator's report: what her rules compute from her file's own keys, printed as her
    file is written and held by her tests (the lead's notes of 2026-10-29, item 2)."""
    w = FILES[role].removesuffix(".yaml")
    out = [f"{w}: {line}" for line in rep["hull"]]
    low, high = displacement_band()
    out.append(
        f"{w}: her displacement {DISPLACEMENT_T:g} t filed (JUDGEMENT), against {low:.0f} to "
        f"{high:.0f} t on a block of {CB_BAND[0]:g} to {CB_BAND[1]:g} moulded with Minorca's share "
        "of keel and plank."
    )
    lat, cx = lateral_plane(STERN_INNER_AT_C)
    lat_out, cx_out = lateral_plane(STERN_M[1][0])
    out.append(
        f"{w}: her lateral plane {lat:.1f} m² to the stern's inner line, centroid x {cx:+.2f} "
        f"({lat_out:.1f} m² and {cx_out:+.2f} to the outer)."
    )
    m = rep["masts"]
    for name, mast in m.items():
        out.append(
            f"{w}: the {name} mast at x {mast.x_deck:.2f} on the deck, raked {mast.rake_deg:+.2f} "
            f"degrees, {mast.length:.2f} m: heel {mast.heel_z:.2f}, hounds {mast.hounds_z:.2f}, "
            f"head {mast.head_z:.2f} m above her water."
        )
    cuts = rep["cuts"]
    out.append(
        f"{w}: the yards peaked {cuts['yard_deg']:.1f} degrees, the fore's car over the beak's "
        f"tip at x {BEAK_TIP_X:.2f}; the fore's clew {cuts['shares']['fore']:.3f} of the way "
        f"aft, the main's {cuts['shares']['main']:.3f}."
    )
    for name in (*NAMES_OF_MASTS, *(f"{n}.small" for n in NAMES_OF_MASTS)):
        c = cuts[name]
        corners = ", ".join(f"({x:.2f}, {z:.2f})" for x, z in c["corners"])
        out.append(
            f"{w}: the {name} lateen {c['area']:.1f} m², its centre ({c['centre'][0]:.2f}, "
            f"{c['centre'][1]:.2f}); tack, throat, peak, clew above her water {corners}."
        )
    for name in NAMES_OF_MASTS:
        share = cuts[f"{name}.small"]["area"] / cuts[name]["area"]
        out.append(f"{w}: the small {name} lateen {share:.2f} of its large one.")
    out += [f"{w}: {line}" for line in rep["rig"]]
    area, cx, cz = centre_of_effort(cuts)
    fx = by_length(CAMELEON["centre_before_middle"])
    fz = by_breadth(CAMELEON["centre_height"])
    out.append(
        f"{w}: her plain sail's centre ({cx:.2f}, {cz:.2f}) on {area:.1f} m², against Forfait's "
        f"({fx:.2f}, {fz:.2f}) (Table IV, column 1: reported, not tuned to); the split "
        + " / ".join(f"{cuts[n]['area']:.0f}" for n in NAMES_OF_MASTS)
        + " m² against the design's 233 / 288 / 60 by the squares of the yards."
    )
    out.append(f"{w}: plain sail as filed {rep['plain']} m².")
    for name, (pieces, broadside, men) in rep["fits"].items():
        out.append(
            f"{w}: fit '{name}', {pieces} pieces, a broadside of {broadside} lb, {men} men at a "
            "side's guns at the beat."
        )
    return "\n".join(out)


def build(out_dir: str) -> None:
    """Write her two files to `out_dir`, `xebec.yaml` and `merchant-xebec.yaml`, through
    `write()`; the checks of Xeb-D §1.3 raised before each is written."""
    for role, armed in ((KINGS, True), (TRADER, False)):
        p = particulars(armed)
        rep = write(out_dir, p, role)
        print(her_report(p, rep, role), file=sys.stderr)
