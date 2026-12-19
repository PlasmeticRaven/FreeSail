"""The polacre, a Mediterranean trader under a lateen fore, a square pole main and a lateen mizen
with a small square topsail over it, and the polacre of war of the same hull (package 90, the
second hull; her builder).

Her design is docs/design/Design-Ship-Polacre.md (cited here as Pol-D), from her research note,
docs/design/Research-Polacre-2026-11.md (Pol), her measuring note,
docs/design/ships-design/pages-polacre.md (PP: no plan of her type found, so her hull by rule), the
Spanish note, docs/design/VesselReferences-2026-11-Spanish.md (VR-Sp), and the engine's note for
her lateens, docs/design/Design-Package90-Engine.md (Eng). One module writes two files, one class
in two roles (Pol-D decision 1; Build-Ships.md §5.0 principle 10): `polacre.yaml`, the trader of
sixteen, and `polacre-of-war.yaml`, the Spanish navy's polacre of seventy-one (the file's name the
lead's, nudge 18, Plan §13.1 item 5). `particulars()` gives her hull in the file's frame and raises
in words where a check of Pol-D §2 fails; `write(out_dir, p, role)` builds and dumps one file;
`build(out_dir)` is the generator's hook (`tools/gen_ships.py`, `SHIP_MODULES`). Her two lateens
are cut by `tools/ships/lateen.py`, pure, the tartane's.

**Her sources, each converted once** (Pol-D §1.3).
- Winfield et al. 2023, pp. 1083-1086 (VR-Sp §12; rung B): the Spanish navy's polacra *Angel de
  la Guarda*, reported in 1818, her row: eslora 25.08 m, quilla 22.15 m, manga 7.52 m, puntal
  3.34 m, 71 men, 2 x 12 and 8 x 8 bronze. The book's metres taken, never the pies as English feet.
- Chapman 1781, Table No. 1 (pp. 202-203) and the pinks' Table No. 3 (pp. 206-207), and Steel
  1805 pp. 235-236 (PP §2.1, §2.2, §3; rung R): her draught, drag, load line, greatest section,
  coefficients and the height of her side amidships.
- Forfait 1788 (PP §2.3, §5; read on the page images): Table IV column 3 (a xebec hull with only
  the fore in lateen sail, p. 136) for her fore, her masts' places and rakes and her two lateen
  yards; Table 1 (p. 106, the 91-ft ship) for her main's yards, her mizen and her bowsprit; p. 133
  (the Levant's rule of 4 1/5 breadths) for her main.
- James vol. 3 pp. 33 and 160, vol. 4 p. 346 (Pol §6): her fits.
- Salas 1833 p. 98, Ibanez and Barela 1770 p. 132 (PP §7): her bronze guns' weights.

**The frame (Pol-D §3.4).** x in metres forward of the middle of her load waterline of 24.9 m
(JUDGEMENT), z in metres above the load line; her post and her stem at the water at x -12.45 and
+12.45. The rules' middle is taken as the waterline's (JUDGEMENT, ±0.1 m). Her datum,
`deck_height_m`, is the deck at side amidships, 0.42 m (P-2). A spar's `height_m` is its head (a
yard's, its sling) above the datum, a bowsprit's its outer end's; a sail's `corners_m` are above
the datum, its `centre_height_m` above the water.

**Everything provisional (P-0).** The owner's P-1 to P-4 of 2026-12-05 were taken as recommended
and are provisional until the Biblioteca Virtual de Defensa is searched again for a polacra's plan
(Pol-D §17.2 item 8). Every figure is marked: read or sourced, rule (R), computed, or JUDGEMENT.

**Her notes (the lead's notes of 2026-10-29, item 2).** The file's notes carry sources,
departures and judgements. A figure a rule computes from the file's own keys (an area from a cut,
a rating, the drawn displacement, a port's gap) is printed by `her_report()` and held by her
tests, where it cannot go stale.

**The engine's keys she carries**: `dipping` on her whole lateens (A1a: set to leeward and shifted
round the mast by itself), the hull's `helm: wheel` (A3); her square sails on her pole main and
her mizen topsail over her lateen mizen read by their level (A5) and handed en paquet (A6).

The module is imported only by the generator's entry block, after `gen_ships` is made the running
script, and takes every helper as `g.<name>`. No function or table of the generator is changed;
every other file stays byte for byte as it is.
"""

from __future__ import annotations

import functools
import math
import os
import re
import sys
from dataclasses import dataclass

import gen_ships as g

from ships import lateen, period

FT = g.FT
PIED = period.PIED_DU_ROI_M
LIBRA_KG = 0.4608  # the book's libra (Winfield et al. 2023, pp. 41-46; VR-Sp §7)


def cm(v: float) -> float:
    """A figure to the centimetre (never a "-0.0")."""
    return round(v, 2) + 0.0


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


# ---------------------------------------------------------------------------
# Her row (Winfield et al. 2023, pp. 1083-1086; VR-Sp §12; rung B): Angel de la Guarda, 1818
# ---------------------------------------------------------------------------

ROW = {
    "eslora": 25.08,  # on her lowest deck, over the overhangs (VR-Sp §7)
    "quilla": 22.15,  # the straight keel
    "manga": 7.52,  # whether over the plank, not said (VR-Sp §7)
    "puntal": 3.34,  # depth in hold
    "men": 71,
}
LENGTH = ROW["eslora"]  # L: Forfait's ratios are on her length (PP §5)
BREADTH = ROW["manga"]  # B

# Chapman 1781, the pinks (PP §3.1, §3.3; R): the main frame's depth to the rabbet, the keel under
# it (her draught less h), the drag, and the coefficients her drawn hull is set to meet. The kind
# is JUDGEMENT (PP §3.1: between the frigate-built merchantman and the pure carrier).
CHAPMAN_H = 3.09
CB, CW, CM = 0.52, 0.80, 0.77
SEA_T_PER_M3 = 1.03  # PP §3.3's sea water (312 t on her figures)
KEEL_SHARE = 0.03  # the keel, post and stem, about 3% (JUDGEMENT, PP §3.3)
DRAUGHT = 3.42  # the mean of Chapman's pinks (3.44) and Steel's merchantman (3.41): PP §3.2
DRAG = 0.33  # Chapman's, aft less forward, over her length (PP §3.2)
LWL = 24.9  # JUDGEMENT on her eslora (Pol-D §2.1; PP §3.2, ±0.3 m)
POST_X, STEM_X = -LWL / 2.0, LWL / 2.0
DATUM = 0.42  # `deck_height_m`: computed from her puntal on the Diana's offset (PP §3.4; P-2)
X_GREATEST = 1.93  # Chapman's pinks' main frame before the middle (PP §3.1)
MAIN_HB = BREADTH / 2.0  # the main breadth's half, at the lower height of breadth
BREADTH_Z = 0.10  # Steel's "a few inches" above the load line, taken as 4 in (PP §4.1)
TUMBLEHOME = 0.20  # JUDGEMENT: the rail's half-breadth inside the main breadth amidships
GM = 1.06  # Chapman's loaded GM at the pinks' breadth (PP §3.1), JUDGEMENT not to add her BM's rise
# Her helm (the house's way): clr_x_m set for a little weather helm close-hauled and abeam under
# plain sail in 15 kn, by quarter metres (docs/dev/TuningNotes.md, "Package 90, the polacre");
# kept at +1.0 with her fore lateen led aft while her heave-to is held for the lead (her report).
CLR_X_M = 1.0
# The merchant brig's blade (3.0 m², span 3.7 m) by her lateral plane and after draught: 2.7 m²
# and 3.3 m (JUDGEMENT); 35 degrees the period's stop, a wheel's rate, the brig's.
RUDDER = {"area_m2": 2.7, "max_angle_deg": 35, "rate_deg_s": 3.5, "span_m": 3.3}


def keel_z(x: float) -> float:
    """The keel's lower edge at x: Chapman's drag, 0.33 m deeper aft over her waterline (PP
    §3.2): -3.42 + 0.0133 x."""
    return -DRAUGHT + DRAG / LWL * x


def displacement_t() -> float:
    """Chapman's pinks' block on her own length, beam and depth to the rabbet, in PP §3.3's sea,
    and the keel, post and stem's share: about 321 t."""
    to_rabbet = CB * LENGTH * BREADTH * CHAPMAN_H * SEA_T_PER_M3
    return to_rabbet * (1.0 + KEEL_SHARE)


# ---------------------------------------------------------------------------
# Her profile in metres (Pol-D §3.4; PP §4.1): every point as the design gives it
# ---------------------------------------------------------------------------

# The bulwark's top, taffrail to stem head: 2.05 amidships Steel's (rule), the rest JUDGEMENT on
# the owner's reading of Monleón's print ("reasonably aggressive sheer, a clear step in the rail
# for the raised quarterdeck area").
RAIL_M = [
    [-12.93, 3.45], [-8.0, 3.15], [-4.05, 2.95], [-3.95, 2.20], [-1.0, 2.05], [0.0, 2.05],
    [4.0, 2.20], [8.0, 2.70], [11.0, 3.30], [12.75, 3.85],
]  # fmt: skip
TAFFRAIL_X = RAIL_M[0][0]
STEM_HEAD = tuple(RAIL_M[-1])
# The deck at side: the waist from the step forward (0.42 computed, the rest judged), and the
# raised quarterdeck 0.75 m above it from the step aft (the owner's step; JUDGEMENT on its height).
UPPER_DECK_M = [[-4.0, 0.50], [0.0, 0.42], [6.0, 0.70], [12.4, 1.80]]
QUARTERDECK_M = [[-12.6, 1.60], [-4.0, 1.25]]
STEP_X = -4.0
# The beak (JUDGEMENT): from the stem at the water to its point 4.2 m beyond the stem head,
# Forfait's merchant tartane's éperon, 0.167 L.
HEAD_M = [[12.45, 0.0], [13.4, 1.0], [14.9, 1.9], [16.95, 2.50]]
# The stem's fore face, near upright behind the beak (JUDGEMENT); the forefoot's start at x +9.5.
FOREFOOT_X = 9.5
STEM_M = [[FOREFOOT_X, None], [12.0, -1.5], [12.45, 0.0], list(STEM_HEAD)]
# The square stern (JUDGEMENT): the post's after face raked 8 degrees from the square of the keel
# (the tartane's measured 8.4, rounded), the knuckle at the quarterdeck's level, the transom to
# the taffrail; the transom's half-breadth at the knuckle 0.24 B, a merchantman's square stern,
# and above it tumbling home as her side does amidships, by her TUMBLEHOME (the house's rule:
# every transom widest at its knuckle, the lead's ruling of 2026-11-07, package 75's B2b; her first
# commit's 2.00 m at the taffrail flared, a fault).
HEEL_X = -11.95
KNUCKLE = (-12.675, 1.60)
KNUCKLE_HB = 1.80
TRANSOM_HB = [round(KNUCKLE_HB - TUMBLEHOME, 2), KNUCKLE_HB]  # at the taffrail, at the knuckle
# The transom's round-up at its middle over its ends at the knuckle (JUDGEMENT: none read on her
# print): the brigs' sourced 5 in on their wing transom of 2.93 m half-breadth at the knuckle
# (`tools/ships/hull_brig.py`), carried by her own half-breadth there, as a beam's round-up goes
# with its length; the xebec's way (the lead's nudge 178, her stern's round-up a JUDGEMENT).
ROUND_UP_M = round(5.0 * 0.0254 * TRANSOM_HB[1] / 2.93, 2)
# The main breadth lifted at the ends (PP §4.1, JUDGEMENT): to about 1.2 m at x +11 (the hawse
# holes, under the deck forward) and 1.7 m at x -12 (a little above the wing transom).
BREADTH_LIFT = {"fore": (11.0, 1.2), "aft": (-12.0, 1.7)}
# Her wale (the owner's P-8 of 2026-12-12, Part F of docs/design/Decisions-Package90-2026-11.md:
# "Yes, all three", the wale as pictured, a judgement by the tartane's rule). Steel's rule for a
# merchantman gives its lower edge with her lower height of breadth (pages-polacre.md §2.2) and no
# depth, and no plate of hers is read. The depth is the tartane's band on Chapman's Pl. LVII No. 16
# at its middle, 0.26 m in hers (pages-tartane.md §5.3, §6.2; 0.16 m over the rest of its run),
# carried by the breadths, hers over the tartane's 6.61 m: 0.30 m (JUDGEMENT). Laid along her
# breadth line's stations, its lower edge 0.04 m under the line, so that its top passes 0.02 m under
# her stern chase ports' sill at x -12.0, nudge 184's clearance (JUDGEMENT).
WALE_DEPTH = round(0.26 * BREADTH / 6.61, 2)
WALE_UNDER_LINE = 0.04
# Her stations for the half-breadths, every 1.5 m or so and the greatest section among them.
STATIONS_X = [
    -12.0, -10.5, -9.0, -7.5, -6.0, -4.5, -3.0, -1.5, 0.0, X_GREATEST, 3.5, 5.0, 6.5, 8.0, 9.5,
    11.0, 12.0,
]  # fmt: skip
# Her lines by rule (JUDGEMENT on each exponent; PP §4.1: "none sourced: the default rule with
# form.fullness set so that her drawn hull meets Cw 0.80, Cm 0.77, Cb 0.52"): the half-breadth
# at the water y = Y(1 - u^n) from the greatest section to the stem (the entry, n 6.0, a
# merchantman's full bow) and to the post (the run, n 3.4); the main breadth's line fuller, as a
# waterline higher up (7 forward, 3 aft to the transom's foot at the knuckle); the rail's (7
# forward to the stem head, 3 aft to the transom's top at the taffrail). The exponents set her
# waterline's Cw at 0.80; the fullness her drawn displacement at the filed (her report).
ENTRY_N, RUN_N = 6.0, 3.4
BREADTH_N = {"fore": 7.0, "aft": 3.0}
RAIL_N = {"fore": 7.0, "aft": 3.0}
FULLNESS = [0.30, 0.45]  # [run, entry]: under the water, finer than the default (her report)
# The midship section by Steel's sweeps simplified (`g.midship_section`, judged): the floor's
# rise and the bilge's radius set so that her section to the rabbet meets Chapman's Cm 0.77 on
# her breadth and h (her report). Plainly: Steel's PINKS are "not sharp in the bottom, as they
# are vessels of burthen"; Chapman's coefficient on her broad beam takes a rising floor.
DEADRISE_DEG = 28.0
BILGE_M = 2.0
# The rabbet, the keel's upper edge: Chapman's keel under the rabbet at her draught (her draught
# less h, 0.33 m), along the drag; its half-siding the house's share of the breadth.
KEEL_DEPTH = DRAUGHT - CHAPMAN_H

# The ports (Pol-D §6.2; the lead's ruling of one hull pierced for every fit, nudge 18): seven a
# side for the corsair's fourteen, six in the waist and one on the quarterdeck, with a bow chase
# port on the upper deck and a stern chase port on the quarterdeck, a side. Their places JUDGEMENT:
# the waist's six about 2.24 m apart (7 ft 4 in, a 12-pounder's room) from abaft the main to the
# fore channels; the sill 0.40 m above the deck at side (the brigs' 1 ft 4 in, PP §3.4).
WAIST_PORTS_X = (8.2, 5.96, 3.72, 1.48, -0.76, -3.0)
QUARTERDECK_PORT_X = -7.5
BOW_CHASE_X = 11.0
STERN_CHASE_X = -12.0
SILL_ABOVE_DECK = 0.40
# One size for both decks: the Diana's measured 0.83 by 0.66 m, the Spanish plan whose deck
# calibrates hers (JUDGEMENT, Pol-D §6.2 item 3: a 12-pounder's port, the navy's largest broadside
# gun).
PORT_SIZE = [0.83, 0.66]


def upper_deck_at(x: float) -> float:
    return interp(UPPER_DECK_M, x)


def deck_at(x: float) -> float:
    """Her deck at side above the water at x: the quarterdeck abaft the step, the waist's
    forward of it, each held at its ends."""
    return interp(QUARTERDECK_M, x) if x < STEP_X else upper_deck_at(x)


def rail_at(x: float) -> float:
    return interp(RAIL_M, x)


def water_hb(x: float) -> float:
    """Her half-breadth at the water at x, by her rule (above), nothing beyond her ends."""
    if x >= X_GREATEST:
        u = (x - X_GREATEST) / (STEM_X - X_GREATEST)
        n = ENTRY_N
    else:
        u = (X_GREATEST - x) / (X_GREATEST - POST_X)
        n = RUN_N
    return MAIN_HB * (1.0 - min(u, 1.0) ** n)


def rail_hb(x: float) -> float:
    """Her half-breadth at the rail at x: the tumblehome amidships, to the stem head forward and
    to the transom's top at the taffrail aft."""
    top = MAIN_HB - TUMBLEHOME
    if x >= X_GREATEST:
        u = (x - X_GREATEST) / (STEM_HEAD[0] - X_GREATEST)
        return top * (1.0 - min(u, 1.0) ** RAIL_N["fore"])
    u = (X_GREATEST - x) / (X_GREATEST - TAFFRAIL_X)
    return TRANSOM_HB[0] + (top - TRANSOM_HB[0]) * (1.0 - min(u, 1.0) ** RAIL_N["aft"])


def main_breadth(x: float) -> tuple[float, float]:
    """Her main breadth at x, (z, half-breadth): Steel's height amidships lifted to the ends
    (PP §4.1), its half-breadth a fuller line than the water's, to the transom's foot aft."""
    if x >= X_GREATEST:
        x_end, z_end = BREADTH_LIFT["fore"]
        z = BREADTH_Z + (z_end - BREADTH_Z) * ((x - X_GREATEST) / (x_end - X_GREATEST)) ** 2
        u = (x - X_GREATEST) / (STEM_X - X_GREATEST)
        return z, MAIN_HB * (1.0 - min(u, 1.0) ** BREADTH_N["fore"])
    x_end, z_end = BREADTH_LIFT["aft"]
    z = BREADTH_Z + (z_end - BREADTH_Z) * ((X_GREATEST - x) / (X_GREATEST - x_end)) ** 2
    u = (X_GREATEST - x) / (X_GREATEST - KNUCKLE[0])
    hb = TRANSOM_HB[1] + (MAIN_HB - TRANSOM_HB[1]) * (1.0 - min(u, 1.0) ** BREADTH_N["aft"])
    return z, hb


def side_hb(x: float, z: float) -> float:
    """Her side's half-breadth at x and a height z above the water by her own lines, not the
    drawing (Build-Ships.md §5.0 principle 8): straight from the water to the main breadth and
    from it to the rail (JUDGEMENT); for a port's sill."""
    zb, hb_b = main_breadth(x)
    zr = rail_at(x)
    if z <= zb:
        return water_hb(x) + (hb_b - water_hb(x)) * max(z, 0.0) / zb
    return hb_b + (rail_hb(x) - hb_b) * (z - zb) / (zr - zb)


def ports(rise: float = 0.0) -> dict[str, list[list[float]]]:
    """Her port triples by deck, [x, sill, half-breadth at the sill], aft to forward as the
    schema reads a line; each sill above the water of a load line `rise` under the laden
    trader's (`hull_lines`)."""
    upper = sorted([BOW_CHASE_X, *WAIST_PORTS_X])
    quarterdeck = sorted([QUARTERDECK_PORT_X, STERN_CHASE_X])
    out = {}
    for word, xs in (("upper", upper), ("quarterdeck", quarterdeck)):
        rows = []
        for x in xs:
            sill = cm(deck_at(x) + SILL_ABOVE_DECK)
            rows.append([x, cm(sill + rise), cm(side_hb(x, sill))])
        out[word] = rows
    return out


HULL_NOTES = {
    "length_waterline_m": "24.9 m: JUDGEMENT on her eslora of 25.08 m, Angel de la Guarda's "
    "(Winfield et al. 2023, pp. 1083-1086; VR-Sp §12), which is on her lowest deck over its "
    "overhangs; on a deck about 0.4 m above the water the overhangs are a few centimetres each "
    "(PP §3.2, ±0.3 m). Provisional (P-0).",
    "beam_m": "7.52 m, Angel de la Guarda's manga (Winfield et al. 2023, pp. 1083-1086; VR-Sp "
    "§12), the book's metres; whether over the plank is not said (VR-Sp §7). Her beam is nearer "
    "Chapman's frigates' than the pinks' (PP §3.1): broad for her length, as a Mediterranean "
    "trader's (JUDGEMENT on the reason).",
    "draught_m": "3.42 m at the middle of her waterline to the keel's lower edge: the mean of "
    "Chapman 1781's pinks (3.44 m at the main frame, Table No. 1 pp. 202-203) and Steel 1805's "
    "merchantman (3.41 m, the load line at five-eighths of the top-timber line, p. 236), which "
    "agree within 1% (PP §3.2, R). The keel inclined by Chapman's drag, 0.33 m deeper aft over "
    "her length: -3.59 m at the post, -3.25 m at the stem (JUDGEMENT to file it inclined, Pol-D "
    "§17.2 item 9, open for the lead). Not an after draught: Chapman's h is at the main frame.",
    "displacement_kg": "About 321 t (PP §3.3, R with one JUDGEMENT): Chapman's pinks' block, "
    "0.52, on her own length, beam and depth to the rabbet (h, 3.09 m) in sea water of 1.03, "
    "312 t, and about 3% for the keel, post and stem (JUDGEMENT). Her drawn hull is set to meet "
    "it (her report).",
    "gm_m": "1.06 m: Chapman's loaded GM at the pinks' breadth (the pinks' Table No. 3, PP "
    "§3.1), JUDGEMENT not to add the rise of her BM on her broader beam (2.00 m against the "
    "pinks' 1.85); her KM about 4.33 m above the keel's underside (PP §3.3), so her centre of "
    "gravity about 0.17 m under her water.",
    "clr_x_m": "Tuned for her helm as the house tunes it (the bilander's, the tartane's), under "
    "plain sail in 15 kn by quarter metres: +1.0 m, the most weather helm her heave-to allowed in "
    "8 to 25 kn before her fore lateen's clew was led aft (docs/dev/TuningNotes.md, \"Package 90, "
    'the polacre"), kept while her heave-to is held for the lead (her report). Led aft (the '
    "owner's P-5): 5.36 degrees of lee helm close-hauled (67.5 degrees off) and 0.76 of weather "
    "helm abeam, the polacre of war 6.05 and 0.77; hove to in 8 kn she lies 57 to 63 degrees off "
    "(at +1.25 54 to 64, at +1.5 44 to 69), and in 15 and 25 kn she forereaches past truth 12's "
    "1.6 kn at every lever from +0.5 to +3.0. Old, its clew at the foot of the mast: 1.76 of lee "
    "helm and 2.17 of weather, hove to 54 to 62 degrees off in 8 to 25 kn. Her drawn lateral "
    "plane's centroid is in her report; the figure is the engine's balance, not a drawn point.",
    "lateral_area_m2": "The profile under her water: the post's after face, the keel's lower "
    "edge and the stem's fore face, no rudder drawn (computed).",
    "hull_speed_kn": "The files' rule, 1.34 x the root of her waterline in feet (computed), as "
    "the tartane's.",
    "deck_height_m": "The deck at side amidships, about 0.42 m above the water (PP §3.4; the "
    "owner's P-2, 'Low, about 0.4 m', provisional): her puntal of 3.34 m and the Diana's "
    "keel-to-deck offset of 0.50 m (PB-021, measured), less her draught; band 0.27 to 0.54 m. A "
    "laden trader's low waist under a high bulwark, as Chapman draws the tartane's.",
    "rudder": "No rudder sourced: the merchant brig's blade brought to her lateral plane and "
    "her after draught, 2.7 m² and a span of 3.3 m (JUDGEMENT); 35 degrees the period's stop, a "
    "wheel's rate, the brig's (JUDGEMENT). She steers by a wheel, the hull's helm by default, its "
    "key not written as no wheel ship's is (JUDGEMENT, Pol-D §7.1: a trader of her size steering "
    "by a wheel and not a tiller; no source of the type read); package 116's relieving tackles and "
    "'repair the wheel' reach her as every wheel ship.",
}

# The polacre of war's hull notes where her own load line makes them differ from the trader's (the
# owner's P-6 of 2026-12-10, "Float her lighter"; `war_load`, `war_rise`): every other note is the
# trader's, the same hull.
WAR_HULL_NOTES = {
    "length_waterline_m": "Her own water's length, where her raked post and her stem cut her "
    "lighter load line (computed, her report). Her x frame is the laden trader's, the middle of "
    "the trader's water of 24.9 m (JUDGEMENT on her eslora): one hull, one frame, her own "
    "water's middle within a few centimetres of it (JUDGEMENT, ±0.1 m).",
    "draught_m": "At the middle of the laden trader's water to the keel's lower edge on her own "
    "lighter load line (the owner's P-6 of 2026-12-10, 'Float her lighter'): the laden trader's "
    "3.42 m (Chapman's pinks and Steel's merchantman, PP §3.2) less her rise, the layer of her "
    "hull between the two lines holding the weight she does not carry, found on her own lines and "
    "never on the drawing (her module's `war_rise`, her report). The keel inclined by Chapman's "
    "drag as the trader's (JUDGEMENT, Pol-D §17.2 item 9).",
    "displacement_kg": "Her load, with no cargo (the owner's P-6): the laden trader's (Chapman's "
    "pinks' block, PP §3.3), her cargo out (the trader's hold full, its room by the house's "
    "rule, JUDGEMENT) and her own water, provisions, men and guns for the trader's: her module's "
    "`war_load`, each term marked there and printed in her report (Steel 1805 pp. 197-198 for the "
    "men and their effects; the navy's ration, data/crew/ration.yaml; her default fit's pieces and "
    "magazine as filed). No ballast counted beyond what her stores and guns lay low in her "
    "(JUDGEMENT). Her drawn hull is set to meet it (her report).",
    "gm_m": "1.06 m, the laden trader's: Chapman's loaded GM at the pinks' breadth (the pinks' "
    "Table No. 3, PP §3.1). JUDGEMENT, open: no light ship's GM of a pink is read, and she "
    "carries her stores and guns low and no cargo; kept until one is.",
    "lateral_area_m2": "The profile under her own water: the post's after face, the keel's lower "
    "edge and the stem's fore face, no rudder drawn (computed).",
    "deck_height_m": "The deck at side amidships over her own water: the laden trader's 0.42 m "
    "(PP §3.4; the owner's P-2) and her rise (the owner's P-6): the same deck on the same hull.",
    "rudder": "The trader's blade (the merchant brig's brought to her lateral plane and after "
    "draught, JUDGEMENT), its part under her water scaled to her after draught on her lighter "
    "line (JUDGEMENT); 35 degrees the period's stop, a wheel's rate, the brig's (JUDGEMENT). She "
    "steers by a wheel, the hull's helm by default, its key not written as no wheel ship's is "
    "(JUDGEMENT, Pol-D §7.1); package 116's relieving tackles and 'repair the wheel' reach her as "
    "every wheel ship.",
}

PROFILE_NOTES = {
    "profile": "Her lines (Build-Ships.md §5.0-§5.3; Pol-D §3; PP §4): no plan of a polacre was "
    "found (PP §1.1, §9), so her hull by rule on her row: Chapman 1781's pinks (Tables No. 1 and "
    "No. 3) and Steel 1805 (pp. 235-236), and the stated differences of her type (a beak, a "
    "merchantman's floor, a stepped sheer and a square stern), each JUDGEMENT set to hold the "
    "owner's reading of Monleón's print (a check for the eye, never a source of points). "
    "Provisional (P-0) until the Biblioteca Virtual de Defensa is searched again.",
    "profile.rail_m": "The bulwark's top, taffrail to stem head: 2.05 m amidships, Steel's "
    "top-timber line (rule); the rest JUDGEMENT on the owner's 'reasonably aggressive sheer, a "
    "clear step in the rail for the raised quarterdeck area': forward 1.80 m of rise over 12.75 "
    "m, between the Diana's measured sheer and the tartane's; aft 0.15 m to the step, its 0.75 m "
    "at x -4.0, 0.50 m to the taffrail (PP §4.1).",
    "profile.breadth_m": "By station: the half-breadth at the water and at the rail, by her rule "
    "(tools/ships/polacre.py: the water's from the greatest section to the stem and the post, "
    "the rail's to the stem head and the transom's top), set so that her waterline meets "
    "Chapman's pinks' Cw 0.80 (PP §3.1; the targets rule, the lines JUDGEMENT).",
    "profile.keel_m": "The keel's lower edge, inclined by Chapman's drag (PP §3.2, rule); the "
    "forefoot's start at x +9.5 JUDGEMENT.",
    "profile.stem_m": "The forefoot, the stem's fore face near upright behind the beak, through "
    "the water at x +12.45, and the stem head 3.85 m above the water (JUDGEMENT).",
    "profile.stern_m": "The post's after face raked 8 degrees from the square of the keel (the "
    "tartane's measured 8.4, rounded), to the knuckle, and the transom to the taffrail "
    "(JUDGEMENT: the owner's 'sheeted to a short boom atop the transom' makes her stern square).",
    "profile.section_m": "The midship section by Steel's sweeps simplified (`g.midship_section`), "
    "at the greatest section: the main breadth 3.76 m a side 0.10 m above the water (Steel's 'a "
    "few inches'), the side upright under it, 0.20 m of tumblehome to the rail (JUDGEMENT), the "
    "floor's rise and the bilge set so that the section to the rabbet meets Chapman's pinks' Cm "
    "0.77 on her breadth (her report). Plainly: Steel's PINKS are 'not sharp in the bottom'; "
    "Chapman's coefficient on her broad beam takes a rising floor.",
    "profile.decks_m": "The deck at side: the waist from the quarterdeck's step forward, 0.42 m "
    "amidships (computed, PP §3.4) and the rest JUDGEMENT; the raised quarterdeck 0.75 m above "
    "the main deck from x -4.0 aft (the owner's step; its break 2.9 m abaft the main mast so the "
    "main's fife rail stands in the waist, PP §4.1).",
    "profile.ports_m": "One hull pierced for every fit of both files (the lead's ruling, nudge "
    "18): seven a side, six in the waist and one on the quarterdeck, the corsair's fourteen; a "
    "bow chase port and a stern chase port a side (Pol-D §6.2). Their places and the sill, 0.40 "
    "m above the deck at side (the brigs' 1 ft 4 in), JUDGEMENT; the half-breadth at the sill by "
    "her own lines, straight from the main breadth to the rail (JUDGEMENT), never the drawing; "
    "each triple's gap to the drawn side in her report. Shut and empty in trade.",
    "profile.port_size_m": "The Diana's measured 0.83 by 0.66 m, the Spanish plan whose deck "
    "calibrates hers (JUDGEMENT: a 12-pounder's port, the navy's largest broadside gun), on both "
    "decks.",
    "profile.head_m": "The beak (Falconer 1780, PROW: the 'pointed cut-water of a polacre, "
    "xebeck, or galley'), from the stem at the water to its point 4.2 m beyond the stem head, "
    "Forfait's merchant tartane's éperon, 0.167 L (JUDGEMENT, PP §4.1).",
    "profile.breadth_line_m": "The main breadth by station: Steel's lower height of breadth, 0.10 "
    "m, at the greatest section (rule), lifted to about 1.2 m at x +11 and 1.7 m at x -12 "
    "(JUDGEMENT, PP §4.1), its half-breadth a fuller line than the water's.",
    "profile.wales_m": "The wale, a band 0.30 m deep on her breadth line, its lower edge 0.04 m "
    "under the line so that its top passes 0.02 m under her stern chase ports' sill (JUDGEMENT, "
    "the owner's P-8): Steel's rule gives its lower edge with her lower height of breadth "
    "(pages-polacre.md §2.2) and no depth; the depth is the tartane's band at its middle on "
    "Chapman's Pl. LVII No. 16, 0.26 m in hers (pages-tartane.md §5.3, §6.2), carried by the "
    "breadths.",
    "profile.rabbet_m": "The keel's upper edge: Chapman's keel under the rabbet (her draught less "
    "h, 0.33 m) along the drag; its half-siding the house's share of the breadth (JUDGEMENT). "
    "Kept, not drawn.",
    "profile.form": "Her form (Build-Ships.md §5.1): the fullness under the water set so that her "
    "drawn displacement meets the filed (her report), finer than the default; the run the finer.",
    "profile.form.stern": "Square: a flat transom above the knuckle at the quarterdeck's level, "
    "its half-breadths 1.60 m at the taffrail and 1.80 m at the knuckle (0.24 B at the knuckle, "
    "a merchantman's, and tumbling home above it as her side does amidships, 0.20 m, JUDGEMENT; "
    "her first commit's 2.00 m at the taffrail flared, a fault); its foot rounded up 0.08 m at "
    "the middle, the brigs' sourced 5 in on their wing transom (2.93 m half-breadth at the "
    "knuckle) carried by hers (JUDGEMENT: none read on her print).",
    "profile.form.head": "A beak; the schema's words have none, so 'knee', as the tartane's knee "
    "and beak (a departure in the word, recorded).",
    "profile.marks": "Each line's rung (Build-Ships.md §5.0 principles 3 and 4): rule, Chapman's "
    "and Steel's on her row; judged, a judgement at its weakest point.",
}

MARKS = {
    "rail_m": "judged",
    "breadth_m": "judged",
    "keel_m": "rule",
    "stem_m": "judged",
    "stern_m": "judged",
    "wales_m": "judged",
    "section_m": "judged",
    "decks_m": "judged",
    "ports_m": "judged",
    "port_size_m": "judged",
    "head_m": "judged",
    "breadth_line_m": "judged",
    "rabbet_m": "rule",
    "form.fullness": "rule",
    "form.stern": "judged",
    "form.stern.knuckle_z_m": "judged",  # at the quarterdeck's level (KNUCKLE)
    "form.stern.transom_hb_m": "judged",  # 0.24 B at the knuckle, tumbling home (TRANSOM_HB)
    "form.stern.round_up_m": "judged",  # the brigs' 5 in carried by her breadth (ROUND_UP_M)
    "form.head": "judged",
}


@dataclass
class Particulars:
    """Her figures in the file's frame: the hull block and its notes, the profile's lines, and
    how far that frame stands above the laden trader's (`rise`, the polacre of war's lighter
    load line; nought for the trader)."""

    hull: dict
    hull_notes: dict
    lines: dict
    rise: float = 0.0


def midship() -> list[list[float]]:
    """Her midship section at the greatest section (above)."""
    return g.midship_section(
        half_breadth=MAIN_HB,
        breadth_z=BREADTH_Z,
        depth=-keel_z(X_GREATEST),
        deadrise_deg=DEADRISE_DEG,
        bilge_m=BILGE_M,
        tumblehome_m=TUMBLEHOME,
        rail_z=cm(rail_at(X_GREATEST)),
    )


def hull_lines(rise: float = 0.0) -> dict:
    """The profile's lines as `g.hull_profile` takes them: one hull, pierced for every fit, in
    the frame of the file's own load line, `rise` above the laden trader's (her water lower on
    the same hull): every height raised by it, and her half-breadths at the water read at that
    line by her own rule (`waterline_hb`), never from the drawing."""

    def up(pts):
        return [[x, z + rise] for x, z in pts]

    keel = up([[HEEL_X, keel_z(HEEL_X)], [0.0, -DRAUGHT], [FOREFOOT_X, keel_z(FOREFOOT_X)]])
    stem = up([[FOREFOOT_X, keel_z(FOREFOOT_X)], *STEM_M[1:]])
    stern = up([[HEEL_X, keel_z(HEEL_X)], [POST_X, 0.0], list(KNUCKLE), list(RAIL_M[0])])
    half_siding = g.KEEL_SIDING_OF_BREADTH * BREADTH / 2.0
    p = ports(rise)
    return {
        "rail": up(RAIL_M),
        "breadth": [[x, waterline_hb(x, -rise), rail_hb(x)] for x in STATIONS_X],
        "keel": keel,
        "stem": stem,
        "stern": stern,
        "section": [[z + rise, hb] for z, hb in midship()],
        "decks": {"upper": up(UPPER_DECK_M), "quarterdeck": up(QUARTERDECK_M)},
        "ports": p,
        "port_size": {word: list(PORT_SIZE) for word in p},
        "head": up(HEAD_M),
        "breadth_line": [
            [x, z + rise, hb] for x, (z, hb) in ((x, main_breadth(x)) for x in STATIONS_X)
        ],
        "wales": wales(rise),
        "rabbet": [[x, z + KEEL_DEPTH, half_siding] for x, z in keel],
    }


def wales(rise: float = 0.0) -> list[list[float]]:
    """Her wale (above): at each of her breadth line's stations, its lower edge and its upper,
    laid on the line as her file gives it (to the centimetre) in the frame `rise` above the laden
    trader's, so that it is 0.30 m deep at every station."""
    edges = []
    for x in STATIONS_X:
        lower = cm(cm(main_breadth(x)[0] + rise) - WALE_UNDER_LINE)
        edges.append([x, lower, cm(lower + WALE_DEPTH)])
    return edges


def _at_water(line) -> float:
    """x where a line of [x, z] points first meets the water, z nought, straight between them."""
    for (x0, z0), (x1, z1) in zip(line, line[1:], strict=False):
        if (z0 <= 0.0 <= z1) or (z1 <= 0.0 <= z0):
            return x0 if z1 == z0 else x0 + (x1 - x0) * (0.0 - z0) / (z1 - z0)
    raise ValueError("her line never meets the water.")


def lateral_plane(lines: dict | None = None) -> tuple[float, float]:
    """Her lateral plane under the water, the post, the keel and the stem, each end where it
    meets the water of the file's load line: area and x."""
    ln = lines or hull_lines()
    pts = [(_at_water(ln["stern"]), 0.0), *((x, z) for x, z in reversed(ln["stern"]) if z < 0.0)]
    pts += [(x, z) for x, z in ln["keel"][1:]]
    pts += [(x, z) for x, z in ln["stem"][1:] if z < 0.0]
    pts.append((_at_water(ln["stem"]), 0.0))
    area, cx, _cz = lateen.area_centroid(pts)
    return abs(area), cx


# ---------------------------------------------------------------------------
# The polacre of war's load line (the owner's P-6 of 2026-12-10, "Float her lighter", Part F of
# docs/design/Decisions-Package90-2026-11.md)
# ---------------------------------------------------------------------------

# Her load line is the laden trader's (Chapman's pinks' draught, PP §3.2). A ship of war carries no
# cargo: the polacre of war's load is the laden trader's, her cargo out and the war's own water,
# provisions, men and guns in place of the trader's. Each term (`war_load()`; her report prints
# them):
# - the cargo: the room her hold gives the trader (`g.hold_for`, the merchant brig's share of her
#   burthen; Falconer 1780, HOLD), the laden trader's hold full ("deep laden", her look; JUDGEMENT),
#   its tons taken as tonnes (JUDGEMENT);
# - water: each file's `water_tons` (`COMPANY`), a ton the tun of 252 wine gallons
#   (data/crew/ration.yaml);
# - provisions: each file's men and days (`COMPANY`) at 2.0 kg a man a day: the navy's ration
#   (data/crew/ration.yaml: a week's seven pounds of biscuit, four of beef and two of pork, two
#   pints of pease, three of oatmeal, six ounces of butter and twelve of cheese), a pint of wine a
#   day for the gallon of beer (its Art. II), about 1.6 kg, and its casks and bags a quarter more
#   (JUDGEMENT on the measures' weights and the casks);
# - men: Steel's "men and effects", 102 tons for 700 men in Steel's ship of eighty guns fitted for
#   sea (pp. 197-198, read (OCR): docs/design/Research-74-2026-10.md §3.5), about 148 kg a man;
# - guns: her default fit's pieces as filed (`weight_cwt`), their carriages a quarter of the pieces
#   (JUDGEMENT), its magazine as filed (`g.fit_magazine`): the shot at the round's weight a shot,
#   grape and chain taken at the round's (JUDGEMENT), and the powder, filled and in barrels;
# - no ballast counted beyond what her stores and guns lay low in her (JUDGEMENT), and her GM the
#   laden trader's (JUDGEMENT, open: no light ship's GM of a pink is read).
# The line is found on her hull below the laden trader's water (`waterline_hb`): her lines there
# are the house's rule on her keys (PP §4.1), the hull both files share, its layer between the two
# lines holding the weight the war file does not carry, at PP §3.3's sea; her half-breadths at her
# own water read off the same, so that her file draws the same hull at a lower line (no port triple
# and no figure the physics reads taken from it: Build-Ships.md §5.0 principle 8). The x frame
# stays the trader's (one hull, one frame): her own waterline's middle is within a few centimetres
# of it, inside the JUDGEMENT of ±0.1 m.
PROVISIONS_KG_A_MAN_A_DAY = 2.0
MAN_AND_EFFECTS_T = 102.0 * g.LB_PER_TON * 0.45359237 / 1000.0 / 700.0
CARRIAGE_OF_PIECE = 0.25
WATER_TON_T = 252.0 * 3.785411784 / 1000.0  # a tun of 252 wine gallons of 231 cubic inches
LB_T = 0.45359237 / 1000.0


def stem_x_at(z: float) -> float:
    """Her stem's fore face at a height z above the laden trader's water (z under the stem head)."""
    line = [[FOREFOOT_X, keel_z(FOREFOOT_X)], *STEM_M[1:]]
    return interp([[zz, x] for x, zz in line], z)


def post_x_at(z: float) -> float:
    """Her post's after face at a height z at or under the laden trader's water, on its rake."""
    (x0, z0), (x1, z1) = (HEEL_X, keel_z(HEEL_X)), (POST_X, 0.0)
    return x0 + (x1 - x0) * (z - z0) / (z1 - z0)


@functools.cache
def trader_hull():
    """The laden trader's hull as the house's rule draws her lines from her keys
    (`freesail/ship/form.py`; PP §4.1: no lines of hers sourced, her hull below the water the
    default rule's, its fullness set to meet her figures): the hull both files share."""
    from freesail.ship.schema import _parse_hull

    p = particulars(TRADER)
    profile_into(p, [])
    return _parse_hull(p.hull, "the laden trader")


def waterline_hb(x: float, z: float) -> float:
    """Her half-breadth at x on a waterline z at or under the laden trader's: on hers, her water's
    rule (`water_hb`); under it, her hull's by the rule her lines below the water are drawn by
    (`trader_hull`), the same hull read at a lower line and nothing of it moved."""
    from freesail.ship import form

    return water_hb(x) if z == 0.0 else form.half_breadth_at(trader_hull(), x, z)


def waterplane_m2(z: float, steps: int = 400) -> float:
    """Her waterplane's area on the line z, both sides, by her rule (Simpson's)."""
    a, b = post_x_at(z), stem_x_at(z)
    h = (b - a) / steps
    total = waterline_hb(a, z) + waterline_hb(b, z)
    for i in range(1, steps):
        total += (4.0 if i % 2 else 2.0) * waterline_hb(a + i * h, z)
    return 2.0 * total * h / 3.0


def war_load() -> dict[str, float]:
    """The polacre of war's load, tonnes, term by term (above): the laden trader's, then each
    change to it."""
    from freesail.ship.parts import BARREL_LB

    trader, war = COMPANY[TRADER], COMPANY[WAR]
    _name, _src, guns, _note = her_fits({"ports_m": ports()}, WAR)[0]  # the default, FIT_1800
    magazine = g.fit_magazine(guns, {"long": g.KINGS_ROUNDS}, g.exercise_allowance(len(guns)))
    pieces = sum(gun["weight_cwt"] for gun, _ in guns) * g.CWT_KG / 1000.0
    shot_lb = sum(p * n for p, kinds in magazine["shot"].items() for n in kinds.values())
    filled_lb = sum(
        n * magazine["charges"][k][p]
        for k, ps in magazine["cartridges"].items()
        for p, n in ps.items()
    )
    powder_lb = filled_lb + magazine["powder_barrels"] * BARREL_LB
    a_day_t = PROVISIONS_KG_A_MAN_A_DAY / 1000.0
    return {
        "the laden trader": displacement_t(),
        "her cargo out": -round(BURTHEN_TONS * g.HOLD_OF_BURTHEN_TRADER),
        "the water": (war["water_tons"] - trader["water_tons"]) * WATER_TON_T,
        "the provisions": (
            war["complement"] * war["provisions_days"]
            - trader["complement"] * trader["provisions_days"]
        )
        * a_day_t,
        "the men": (war["complement"] - trader["complement"]) * MAN_AND_EFFECTS_T,
        "the guns": pieces * (1.0 + CARRIAGE_OF_PIECE),
        "the shot and powder": (shot_lb + powder_lb) * LB_T,
    }


@functools.cache
def war_rise() -> float:
    """How far the polacre of war's load line lies under the laden trader's, m to the
    centimetre: the layer of her hull between them, by her own waterplanes, holds the weight
    she does not carry (above)."""
    out_m3 = (displacement_t() - sum(war_load().values())) / SEA_T_PER_M3

    def layer(r: float) -> float:
        zs = [-r * k / 8.0 for k in range(9)]
        w = [1, 4, 2, 4, 2, 4, 2, 4, 1]
        return r / 24.0 * sum(wi * waterplane_m2(z) for wi, z in zip(w, zs, strict=True))

    lo, hi = 0.0, 1.5
    for _ in range(24):
        mid = (lo + hi) / 2.0
        lo, hi = (mid, hi) if layer(mid) < out_m3 else (lo, mid)
    return cm((lo + hi) / 2.0)


def particulars(role: str = "trader") -> Particulars:
    """Her figures in the file's frame, and the checks of Pol-D §2 that need no rig raised in
    words (never an `assert`, which `python -O` strips) before the file is written. The polacre
    of war's frame is her own lighter load line (the owner's P-6), `war_rise()` under the laden
    trader's: her draught, deck, displacement, waterline, lateral plane and rudder's blade read
    on it; her GM and her balance the trader's (JUDGEMENT; her clr measured on both)."""
    drawn_t = displacement_t()
    if abs(drawn_t - 321.0) > 2.0:
        raise ValueError(
            f"her displacement by Chapman's pinks is {drawn_t:.1f} t; about 321 t is her design's "
            "(Pol-D §2.1, PP §3.3)."
        )
    if abs(keel_z(POST_X) + 3.585) > 0.01 or abs(keel_z(STEM_X) + 3.255) > 0.01:
        raise ValueError("her keel's drag misses Chapman's 0.33 m (PP §3.2).")
    rise = war_rise() if role == WAR else 0.0
    lines = hull_lines(rise)
    area, _cx = lateral_plane(lines)
    lwl = cm(stem_x_at(-rise) - post_x_at(-rise)) if rise else LWL
    load_t = sum(war_load().values()) if rise else drawn_t
    after = -keel_z(POST_X)  # her after draught, the laden trader's
    blade = (after - rise) / after  # the rudder's blade under her water, as her after draught
    hull = {
        "length_waterline_m": lwl,
        "beam_m": BREADTH,
        "draught_m": cm(DRAUGHT - rise),
        "displacement_kg": float(round(load_t * 1000.0, -2)),
        "gm_m": GM,
        "clr_x_m": CLR_X_M,
        "lateral_area_m2": round(area, 1),
        "hull_speed_kn": round(1.34 * math.sqrt(lwl / FT), 1),
        "deck_height_m": cm(DATUM + rise),
        "rudder": {
            **RUDDER,
            "area_m2": round(RUDDER["area_m2"] * blade, 1),
            "span_m": round(RUDDER["span_m"] * blade, 1),
        },
    }
    notes = {**HULL_NOTES, **(WAR_HULL_NOTES if role == WAR else {})}
    return Particulars(hull=hull, hull_notes=notes, lines=lines, rise=rise)


def profile_into(p: Particulars, report: list) -> dict:
    """Her profile and shape keys added to `p.hull` through `g.hull_profile` and `g.hull_form`,
    their notes to `p.hull_notes`; the drawn hull and each port triple's gap reported. Nothing of
    hers is measured, so no gap raises (Build-Ships.md §5.3)."""
    ln = dict(p.lines)
    rail, breadth = ln.pop("rail"), ln.pop("breadth")
    p.hull["profile"] = g.hull_profile(rail, breadth, **ln)
    form = {
        "fullness": list(FULLNESS),
        "stern": {
            "type": "square",
            "knuckle_z_m": cm(KNUCKLE[1] + p.rise),
            "transom_hb_m": list(TRANSOM_HB),
            "round_up_m": ROUND_UP_M,
        },
        "head": "knee",
    }
    gaps = g.hull_form(p.hull, form=form, marks=dict(MARKS), report=report)
    p.hull_notes.update(PROFILE_NOTES)
    return gaps


# ---------------------------------------------------------------------------
# Her Builder: the shared helpers' computed figures kept out of her notes (the tartane's)
# ---------------------------------------------------------------------------


class HerBuilder(g.Builder):
    """The generator's Builder, with the figures its shared helpers compute from her own keys kept
    out of her notes (the lead's notes of 2026-10-29, item 2): a spar's rating is its
    `rating_kn`. What each rule is and what it read stays."""

    RATED = re.compile(r" -> [0-9.]+ kN")

    def rate_spars(self):
        """`Builder.rate_spars`, its figures left in the file's `rating_kn` alone."""
        super().rate_spars()
        self.notes = {key: self.RATED.sub("", note) for key, note in self.notes.items()}


# ---------------------------------------------------------------------------
# The rig (Pol-D §4; PP §5): three pole masts, the two lateens, the main's square sails, the
# mizen topsail, the headsails on their stays
# ---------------------------------------------------------------------------

# Forfait 1788 (PP §5.1; R unless said): each mast's place from the middle as a share of her length
# (Table IV column 3), its rake in lignes a pied (a slope over 144 lignes) or degrees, its length
# heel to head (or truck) in breadths, and its eyes (the heights of its rigging from the heel,
# computed in PP §5.1 by the eye rule, p. 132). The main's rake JUDGEMENT (column 3's figure
# illegible, 0.4 to 7.5 degrees: 4 the merchant brig's, Fincham p. 88); its length the Levant's
# 4 1/5 breadths (p. 133; P-1, "Tall, 31.6 m").
MAST_RULES = {
    "fore": {"place": 0.407, "rake": -math.degrees(math.atan(18.0 / 144.0)),
             "length": 2.300 * BREADTH, "eyes": (2.300 * BREADTH - 6.0 / 30.0 * BREADTH,)},
    "main": {"place": -0.044, "rake": 4.0, "length": 4.2 * BREADTH,
             "eyes": (15.39, 24.85, 29.67)},
    "mizzen": {"place": -0.367, "rake": math.degrees(math.atan(16.0 / 144.0)),
               "length": 17.69, "eyes": (10.53, 15.90)},
}  # fmt: skip
# The heels on the keelson about 2.0 m under the water at the middle, following the keel's drag
# (JUDGEMENT: the merchant brig's step, Fincham p. 88, scaled; PP §4.2).
HEEL_UNDER_WATER = 2.0
# Forfait's yards in her length (PP §5.2; R): the fore lateen's (Table IV columns 1 and 3; P-4),
# the mizen lateen's (column 3), the main's three and the mizen topsail's (Table 1, the 91-ft
# ship, with the Levant main); the bowsprit's whole length in breadths (Table 1).
YARD_OF_LENGTH = {
    "fore.lateen_yard": 0.915,
    "mizzen.lateen_yard": 0.466,
    "main.yard": 0.482,
    "main.topsail.yard": 0.360,
    "main.topgallant.yard": 0.230,
    "mizzen.topsail.yard": 0.240,
}
BOWSPRIT_OF_BREADTH = 1.366
# The fore lateen yard's angle to the horizontal: 70 degrees, PP §5.2's check (JUDGEMENT on the
# angle: "slung near her fore's head and peaked at 70°, its car about 7 m above the water over the
# beak"); the mizen's the fore's (JUDGEMENT: "semblable", Forfait pp. 124-125, the tartane's).
YARD_DEG = 70.0
# A lateen yard's ends beyond its head: the Humble's (Forfait Table II: the tartane's), the great
# yard's 1 1/2 and 3/4 pieds on 75, the mizen's a pied each on 47 (JUDGEMENT on the carrying).
FORE_ENDS = (0.75 / 75.0, 1.5 / 75.0)  # (car, penne) as shares of the yard
MIZEN_ENDS = (1.0 / 47.0, 1.0 / 47.0)
LUFF_M = 0.3  # the tack's short drop under the throat, the tartane's (JUDGEMENT)
# The fore lateen's clew, led aft (the owner's P-5 of 2026-12-10, "Lead it aft now", Part F of
# docs/design/Decisions-Package90-2026-11.md): Pol-D §4.3's "the clew aft", on her deck 7 m abaft
# the foot of the fore mast (JUDGEMENT, the figure her report put, x +3.21). At the foot of the mast
# (the tartane's reading of Forfait p. 121, made for the tartane's plate) the sail was 64 m², under
# the merchant brig's polar at every angle; led aft it is 141 m² (her report; "about 139" in the
# question, a rough figure). Forfait's Table IV column 3 gives the Caméléon's sail as 10,252
# square pieds, which sails it counts not read: context only, never her figure. P-5's clew on her
# deck is kept as the measure of her sail's area, which the owner's P-9 holds.
P5_CLEW_AFT_ON_DECK_M = 7.0
# The fore lateen's clew on her rail (the owner's P-9 of 2026-12-18: on her deck it stood 1.6 m
# under her rail, 0.57 m above the water, and eased the view swung it out past her side near the
# water, "droopiness" in the sail's shape): on her rail at its place, as the xebec's clews are,
# and as far aft as holds the area P-5 gave her (`fore_clew_aft_m`, found by halving as the
# xebec's `clew_shares` is; JUDGEMENT on the rule). Searched from P-5's 7 m, where on the rail
# the sail is smaller, to the foot of the main mast.
# The mizen lateen's sheet to a short boom over the transom (the owner's reading, "lateen sheeted
# to a short boom atop the transom"): the boom's end abaft the taffrail by the tartane's
# outrigger's share of her mizen yard (JUDGEMENT, Pol-D §4.4: "by the lugger's in proportion to
# her mizen yard"): the tartane's outrigger two-thirds outboard of 0.364 of her 20.38 m (4.95 m,
# tools/ships/tartane.py) on her mizen yard of 15.27 m (data/ships/tartane.yaml); its clew on the
# taffrail, the sheet led aft through the boom's end.
BOOM_OUTBOARD_OF_MIZEN_YARD = 2.0 / 3.0 * 0.364 * 20.38 / 15.27
# The main's yards by the merchant brig's places (`g.brig`): the course yard 2 ft under the lower
# eye, the topsail and topgallant yards 1 ft under their eyes; the mizen topsail yard 1 ft under
# the mizen's upper eye.
COURSE_UNDER_EYE = 2.0 * FT
UPPER_UNDER_EYE = 1.0 * FT
# The square sails cut as the merchant brig's (`g.brig`, as the frigate's): the course 0.42 of its
# yard deep, its head and foot 0.9 of it, its centre 0.45 of its depth under the yard; a topsail's
# head 0.82 of its yard and its foot 0.9 of the course yard; a topgallant's head 0.89 of its yard
# and its foot 0.9 of the topsail yard. The mizen topsail loose-footed (Pol-D §4.4a; the tartane's
# topsail's road): its head 0.82 of its yard, its foot 0.9 of its own yard, its foot 3 pieds clear
# above the mizen lateen's slings.
COURSE_DEPTH_OF_YARD = 0.42
MIZEN_TOPSAIL_CLEAR = 3.0 * PIED
REEF_BANDS = {"main.course": 1, "main.topsail": 3, "main.topgallant": 0, "mizzen.topsail": 0}
# Brace limits the merchant brig's level for level (JUDGEMENT, Pol-D §4.2): the main's 62, 64, 66;
# the mizen topsail yard as the topgallant's (JUDGEMENT).
BRACE_LIMIT_DEG = {
    "main.yard": 62,
    "main.topsail.yard": 64,
    "main.topgallant.yard": 66,
    "mizzen.topsail.yard": 66,
}
# The bowsprit (Pol-D §4.1): one piece, no jib-boom, its whole length Forfait's; its heel stepped
# against the fore mast's fore side (JUDGEMENT: the period's step), so its outboard is the rest.
# Steeved 15 degrees (JUDGEMENT), its heel 0.3 m above the deck (JUDGEMENT).
BOWSPRIT_STEEVE_DEG = 15.0
BOWSPRIT_HEEL_ABOVE_DECK = 0.3
FORE_HALF_DIAMETER = 0.24  # 0.48 m at the deck (PP §5.1: 23 pouces on 69 pieds)
# The headsails on standing stays from the fore masthead (P-3, Pol-D §4.5): the fore staysail's
# tacked on the bowsprit over the beak's point, clear forward of the fore lateen's car; the jib's
# half-way from there to the bowsprit's end; the outer jib's at its end (JUDGEMENT). Each cut by
# the cutter's foresail rule on its stay, the tartane's jib's (Fincham 1843 art. 87): the luff 0.85
# of the stay, the foot 0.9 of the tack's span to the mast at the deck, the leech 0.8 of the luff;
# the clew 3 pieds above the deck.
HEADSAILS = ("fore.staysail", "jib", "outer_jib")
LUFF_OF_STAY = 0.85
FOOT_OF_SPAN = 0.9
LEECH_OF_LUFF = 0.8
CLEW_ABOVE_DECK = 3.0 * PIED
STORM_SHARE = 2.0 / 3.0  # Steel 1794 p. 190, the sloop's: the storm sail two-thirds of the first

CANVAS = {
    "main.course": g.BRIG_CANVAS["main.course"],
    "main.topsail": g.BRIG_CANVAS["main.topsail"],
    "main.topgallant": g.BRIG_CANVAS["main.topgallant"],
    "mizzen.topsail": (
        g.BRIG_CANVAS["main.topgallant"][0],
        "JUDGEMENT: a small topsail of the main topgallant's size, its canvas; "
        + g.BRIG_CANVAS["main.topgallant"][1],
    ),
    "fore.lateen": (2, "JUDGEMENT: no period number for a lateen found; the tartane's great "
                    "lateen's, the lugger's lug's"),
    "mizzen.lateen": (3, "JUDGEMENT: a lighter lateen than the fore's, the tartane's mizen's"),
    "fore.staysail": (
        g.BRIG_CANVAS["fore.topmast_staysail"][0],
        "JUDGEMENT: her innermost headsail, the brig's fore topmast staysail's; "
        + g.BRIG_CANVAS["fore.topmast_staysail"][1],
    ),
    "jib": g.BRIG_CANVAS["jib"],
    "outer_jib": g.BRIG_CANVAS["flying_jib"],
    "main.staysail": g.BRIG_CANVAS["main.staysail"],
    "storm": g.BRIG_CANVAS["storm"],
}  # fmt: skip

# Rope sizes, inches of circumference (JUDGEMENT on every carrying), rated by Luce 1866 ch. IV as
# every line is: her square sails the merchant brig's (the frigate's table x 0.8, the main's
# factor 1.0), the mizen topsail the topgallant's; her lateens the tartane's for like yards, the
# fore's her great lateen's, the mizen's her mizen's; her headsails the tartane's jib's.
SQUARE_ROPE_LEVEL = {
    "main.course": "course",
    "main.topsail": "topsail",
    "main.topgallant": "topgallant",
    "mizzen.topsail": "topgallant",
}
ROPE_SCALE = g.BRIG_MAST_ROPE_FACTOR["main"] * g.BRIG_ROPE_SCALE
LATEEN_ROPE = {
    "fore": {"halyard": (4.5, 2), "guy": (3.0, 1), "vang": (2.5, 1), "sheet": (3.5, 2),
             "tack": (3.5, 1)},
    "mizzen": {"halyard": (3.0, 2), "guy": (2.0, 1), "vang": (2.0, 1), "sheet": (2.5, 2),
               "tack": (2.5, 1)},
}  # fmt: skip
HEAD_ROPE = {"halyard": (3.0, 2), "sheet": (3.0, 1), "downhaul": (2.5, 1)}
STAY_IN = {"fore.stay": 5.0, "jib.stay": 4.0, "outer_jib.stay": 3.5, "main.stay": 6.0}
SHROUDS = {"fore": (6.0, 3), "main": (7.0, 4), "mizzen": (3.5, 2)}  # a side (JUDGEMENT)
BACKSTAY = (5.0, 2)  # the main's, a side (JUDGEMENT)
# The winds her spars are rated in (`g.design_kn`): the house's, and the tartane's lateen's 45 kn
# for her two lateen yards (JUDGEMENT, the tartane's: a lateen is kept aloft in a blow).
DESIGN_WIND = dict(g.DESIGN_WIND_KN, lateen=45.0)
PROV = " Provisional (truth 9), see gen_ships.py."


@dataclass
class Mast:
    """A mast's line in the frame: its x at the deck at side, its rake, its heel, its length heel
    to head and its eyes (the heights of its rigging from the heel)."""

    name: str
    x_deck: float
    deck_z: float
    rake_deg: float
    heel_z: float
    length: float
    eyes: tuple[float, ...]

    def x_at(self, z: float) -> float:
        """The mast's raked line's x at a height above the water."""
        return self.x_deck - math.tan(math.radians(self.rake_deg)) * (z - self.deck_z)

    def up(self, along: float) -> float:
        """The height above the water of the point `along` metres up the mast from its heel."""
        return self.heel_z + along * math.cos(math.radians(self.rake_deg))

    @property
    def eyes_z(self) -> tuple[float, ...]:
        return tuple(self.up(e) for e in self.eyes)

    @property
    def head_z(self) -> float:
        return self.up(self.length)


def masts() -> dict[str, Mast]:
    """Her three pole masts at Forfait's places, each heel on the keelson; the rake filed to the
    tenth of a degree, the figure every reader takes."""
    out = {}
    for name, r in MAST_RULES.items():
        x = r["place"] * LENGTH
        out[name] = Mast(
            name=name,
            x_deck=x,
            deck_z=deck_at(x),
            rake_deg=round(r["rake"], 1),
            heel_z=-HEEL_UNDER_WATER + DRAG / LWL * x,
            length=r["length"],
            eyes=tuple(r["eyes"]),
        )
    return out


def yard_m(sid: str) -> float:
    return YARD_OF_LENGTH[sid] * LENGTH


def boom_end() -> float:
    """The mizen sheet's boom's end over the transom, x."""
    return TAFFRAIL_X - BOOM_OUTBOARD_OF_MIZEN_YARD * yard_m("mizzen.lateen_yard")


def cut_lateen(mast: Mast, name: str, ends: tuple[float, float], clew) -> dict:
    """One whole lateen by `lateen.cut`: its yard slung at its mast's lower eye on the raked line,
    peaked `YARD_DEG`, its head the yard less `ends`, a short luff under the throat, its clew at
    `clew` (x, z above the water)."""
    length = yard_m(f"{name}.lateen_yard")
    return lateen.cut(
        yard_m=length,
        car_end_m=ends[0] * length,
        penne_end_m=ends[1] * length,
        yard_deg=YARD_DEG,
        sling_z=mast.eyes_z[0],
        mast_x_at=mast.x_at,
        luff_m=LUFF_M,
        clew=clew,
    )


def fore_clew_aft_m(m: dict[str, Mast]) -> float:
    """How far abaft the foot of the fore mast her fore lateen's clew stands on her rail (the
    owner's P-9): as far as holds the area P-5's clew gave it on her deck
    (`P5_CLEW_AFT_ON_DECK_M`), by halving, as the xebec's `clew_shares` is."""
    fore = m["fore"]

    def on_rail(aft: float) -> dict:
        x = fore.x_deck - aft
        return cut_lateen(fore, "fore", FORE_ENDS, (x, rail_at(x)))

    x5 = fore.x_deck - P5_CLEW_AFT_ON_DECK_M
    want = cut_lateen(fore, "fore", FORE_ENDS, (x5, deck_at(x5)))["area"]
    lo, hi = P5_CLEW_AFT_ON_DECK_M, fore.x_deck - m["main"].x_deck
    if not on_rail(lo)["area"] < want < on_rail(hi)["area"]:
        raise ValueError(
            f"no clew on her rail between {lo:.2f} m abaft the fore mast and the main mast gives "
            f"the fore lateen P-5's {want:.1f} m²."
        )
    for _ in range(50):
        mid = (lo + hi) / 2.0
        if on_rail(mid)["area"] < want:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def lateen_cuts(m: dict[str, Mast]) -> dict:
    """Her two whole lateens (Pol-D §4.3, §4.4), by `cut_lateen`:
    - the fore lateen on its yard slung a third from the car at the fore's hounds on its raked
      line, peaked 70 degrees; its head the yard less its ends; its clew on her rail,
      `fore_clew_aft_m` abaft the foot of the mast, its area P-5's (Pol-D §4.3, "the clew aft";
      the owner's P-5 and P-9);
    - the mizen lateen on its yard slung at the mizen's lower eye, peaked as the fore's; its clew
      on the taffrail, its sheet through the boom's end over the transom (the owner's reading)."""
    fore, miz = m["fore"], m["mizzen"]
    aft = fore_clew_aft_m(m)
    clew_x = fore.x_deck - aft
    out = {"yard_deg": YARD_DEG, "fore_clew_aft_m": aft}
    out["fore"] = cut_lateen(fore, "fore", FORE_ENDS, (clew_x, rail_at(clew_x)))
    out["mizzen"] = cut_lateen(miz, "mizzen", MIZEN_ENDS, tuple(RAIL_M[0]))
    return out


def square_cuts(m: dict[str, Mast]) -> dict:
    """The main's course, topsail and topgallant and the mizen topsail: each yard's height above
    the water, the sail's area, depth and centre (x, z)."""
    main, miz = m["main"], m["mizzen"]
    lower, top, tg = main.eyes_z
    course_z = lower - COURSE_UNDER_EYE
    topsail_z = top - UPPER_UNDER_EYE
    tg_z = tg - UPPER_UNDER_EYE
    course, topsail, tgy = (
        yard_m(s) for s in ("main.yard", "main.topsail.yard", "main.topgallant.yard")
    )
    out = {}
    depth = COURSE_DEPTH_OF_YARD * course
    out["main.course"] = {
        "yard_z": course_z,
        "head": 0.9 * course,
        "foot": 0.9 * course,
        "depth": depth,
        "centre_z": course_z - 0.45 * depth,
    }
    for sid, yz, below_z, head, foot in (
        ("main.topsail", topsail_z, course_z, 0.82 * topsail, 0.9 * course),
        ("main.topgallant", tg_z, topsail_z, 0.89 * tgy, 0.9 * topsail),
    ):
        depth = yz - below_z
        out[sid] = {
            "yard_z": yz,
            "head": head,
            "foot": foot,
            "depth": depth,
            "centre_z": below_z + 0.5 * depth,
        }
    mts = yard_m("mizzen.topsail.yard")
    yz = miz.eyes_z[1] - UPPER_UNDER_EYE
    foot_z = miz.eyes_z[0] + MIZEN_TOPSAIL_CLEAR
    depth = yz - foot_z
    out["mizzen.topsail"] = {
        "yard_z": yz,
        "head": 0.82 * mts,
        "foot": 0.9 * mts,
        "depth": depth,
        "centre_z": foot_z + 0.5 * depth,
    }
    for sid, c in out.items():
        mast = miz if sid.startswith("mizzen") else main
        c["area"] = (c["head"] + c["foot"]) / 2.0 * c["depth"]
        c["centre"] = (mast.x_at(c["centre_z"]), c["centre_z"])
    return out


def bowsprit(m: dict[str, Mast]) -> dict:
    """Her bowsprit's line (above): its heel against the fore mast, where it passes the stem's
    fore face, its outboard length and its outer end, and a point on it at x."""
    fore = m["fore"]
    hx = fore.x_deck + FORE_HALF_DIAMETER
    hz = deck_at(hx) + BOWSPRIT_HEEL_ABOVE_DECK
    t = math.tan(math.radians(BOWSPRIT_STEEVE_DEG))
    # the stem's fore face above the water, straight from the water to the stem head
    (x0, z0), (x1, z1) = STEM_M[2], STEM_M[3]
    k = (x1 - x0) / (z1 - z0)
    z_s = (hz + (x0 - hx) * t) / (1.0 - k * t)
    x_s = x0 + k * z_s
    whole = BOWSPRIT_OF_BREADTH * BREADTH
    inboard = (x_s - hx) / math.cos(math.radians(BOWSPRIT_STEEVE_DEG))
    out = whole - inboard
    c, s = math.cos(math.radians(BOWSPRIT_STEEVE_DEG)), math.sin(math.radians(BOWSPRIT_STEEVE_DEG))
    end = (x_s + out * c, z_s + out * s)
    return {
        "heel": (hx, hz),
        "at_stem": (x_s, z_s),
        "whole": whole,
        "inboard": inboard,
        "outboard": out,
        "end": end,
        "z_at": lambda x: z_s + (x - x_s) * t,
    }


def head_cuts(m: dict[str, Mast], bs: dict) -> dict:
    """Her three headsails on their stays from the fore masthead, each by the cutter's foresail
    rule (above); the storm fore staysail two-thirds of the fore staysail, cut alike about its
    tack on its stay."""
    fore = m["fore"]
    top = (fore.x_at(fore.head_z), fore.head_z)
    beak_x = HEAD_M[-1][0]
    tacks_x = {
        "fore.staysail": beak_x,
        "jib": (beak_x + bs["end"][0]) / 2.0,
        "outer_jib": bs["end"][0],
    }
    out = {}
    for sid, tx in tacks_x.items():
        tack = (tx, bs["z_at"](tx))
        stay = math.dist(tack, top)
        luff = LUFF_OF_STAY * stay
        foot = FOOT_OF_SPAN * (tack[0] - fore.x_deck)
        leech = LEECH_OF_LUFF * luff
        s = (luff + foot + leech) / 2.0
        area = math.sqrt(s * (s - luff) * (s - foot) * (s - leech))
        head = (
            tack[0] + (top[0] - tack[0]) * luff / stay,
            tack[1] + (top[1] - tack[1]) * luff / stay,
        )
        cx = tack[0] - foot
        clew = (cx, deck_at(cx) + CLEW_ABOVE_DECK)
        corners = [tack, head, clew]
        out[sid] = {
            "corners": corners,
            "area": area,
            "centre": (sum(p[0] for p in corners) / 3.0, sum(p[1] for p in corners) / 3.0),
            "stay": stay,
            "top": top,
            "luff": luff,
            "foot": foot,
            "leech": leech,
        }
    fss = out["fore.staysail"]
    k = math.sqrt(STORM_SHARE)
    tack = fss["corners"][0]
    storm = [
        tack,
        *(
            (tack[0] + k * (p[0] - tack[0]), tack[1] + k * (p[1] - tack[1]))
            for p in fss["corners"][1:]
        ),
    ]
    out["fore.storm_staysail"] = {
        "corners": storm,
        "area": STORM_SHARE * fss["area"],
        "centre": (sum(p[0] for p in storm) / 3.0, sum(p[1] for p in storm) / 3.0),
    }
    return out


def main_staysail_corners(m: dict[str, Mast]) -> list[tuple[float, float]]:
    """Her main staysail, the brig's (`g.between_the_masts`, Steel's): a triangle on the main
    stay from the main's lower eye to the fore mast a metre above its deck, its foot a fifth of the
    main's lower eye's height above the deck, its peak a tenth of the course yard before the
    mast; heights above the datum, as `g.stay_sail_cut` takes them."""
    main, fore = m["main"], m["fore"]
    eye = main.eyes_z[0]
    upper = (main.x_at(eye), eye - DATUM)
    lower = (fore.x_at(fore.deck_z + 1.0), fore.deck_z + 1.0 - DATUM)
    foot_z = main.deck_z - DATUM + 0.2 * (eye - main.deck_z)
    top_x = upper[0] + g.TOP_REACH_OF_YARD * yard_m("main.yard")
    peak_z = g.stay_point(upper, lower, top_x)
    return g.stay_sail_cut(upper, lower, peak_z - foot_z, peak_x=top_x)


def above_datum(z: float) -> float:
    return cm(z - DATUM)


def written(corners) -> list[list[float]]:
    """Corners above the datum, to the centimetre, as the file writes them."""
    return [[cm(x), cm(z - DATUM)] for x, z in corners]


def as_water(corners) -> list[tuple[float, float]]:
    """Written corners back above the water."""
    return [(x, z + DATUM) for x, z in corners]


def check_rig(m: dict[str, Mast], cuts: dict, squares: dict, heads: dict) -> list[str]:
    """Pol-D's checks on her rig, each raised in words: each lateen's sling a third along its yard
    within 0.1 m of its mast's raked line, its peak and clew inboard of the taffrail (the fore's)
    or the boom's end (the mizen's), its tack and clew on or above her deck; the mizen topsail's
    foot clear above the mizen lateen's slings (A5's reading of a topsail over a lateen); the
    fore lateen's car abaft the fore staysail's stay (P-3: the yard's lower arm under the stays).
    Returns the report's sentences."""
    out = []
    for name, aft_x, ends in (
        ("fore", TAFFRAIL_X, FORE_ENDS),
        ("mizzen", boom_end(), MIZEN_ENDS),
    ):
        length = yard_m(f"{name}.lateen_yard")
        cut = dict(cuts[name], corners=as_water(written(cuts[name]["corners"])))
        lateen.check(
            cut,
            lateen.lines(f"{name}.lateen_yard", f"{name}.lateen"),
            mast_x_at=m[name].x_at,
            aft_x=aft_x,
            sail_id=f"{name}.lateen",
            yard_m=length,
            ends=(ends[0] * length, ends[1] * length),
            deck_at=lambda x: deck_at(x) - 0.006,  # the corners as written, to the centimetre
        )
    mts = squares["mizzen.topsail"]
    foot = mts["centre_z"] - 0.5 * mts["depth"]
    if not foot > cuts["mizzen"]["sling"][1]:
        raise ValueError(
            f"the mizen topsail's foot stands {foot:.2f} m above her water, not clear above the "
            f"mizen lateen's slings at {cuts['mizzen']['sling'][1]:.2f} m (Pol-D §4.4a)."
        )
    car = cuts["fore"]["car"]
    tack, _head, _clew = heads["fore.staysail"]["corners"]
    top = heads["fore.staysail"]["top"]
    stay_z = top[1] + (car[0] - top[0]) * (tack[1] - top[1]) / (tack[0] - top[0])
    if not car[1] < stay_z:
        raise ValueError(
            f"the fore lateen's car at ({car[0]:.2f}, {car[1]:.2f}) stands over the fore "
            f"staysail's stay ({stay_z:.2f} m there); the yard's lower arm lies under the stays "
            "(P-3, Pol-D §4.5)."
        )
    out.append(
        f"the fore lateen's car {stay_z - car[1]:.2f} m under the fore staysail's stay at its x; "
        f"the mizen topsail's foot {foot - cuts['mizzen']['sling'][1]:.2f} m over the mizen "
        "lateen's slings."
    )
    return out


# ---------------------------------------------------------------------------
# The two files: her name, her era note and header, her role's company and guns
# ---------------------------------------------------------------------------

TRADER, WAR = "trader", "war"
FILES = {TRADER: "polacre.yaml", WAR: "polacre-of-war.yaml"}
PEOPLE = {TRADER: "polacre", WAR: "polacre-of-war"}
# Her names (JUDGEMENT): the trader a saint's, as the Spanish coasters were named; the polacre of
# war her row's own ship's, whose hull and company she is (Winfield et al. 2023, pp. 1083-1086),
# as the corvette is the Diana of her plan. A scenario names her as it will.
NAMES = {TRADER: "San Antonio", WAR: "Angel de la Guarda"}

RIG_WORDS = (
    "a polacre: three pole masts and no tops, a lateen fore raked forward, a square main of one "
    "stick with course, topsail and topgallant, a lateen mizen with a small loose-footed square "
    "topsail over it and its sheet to a short boom over the transom, three headsails on a "
    "bowsprit of one piece over a beak"
)


def era_notes(role: str, hull: dict) -> str:
    """Her era note; its first clause, before its colon, is the class her readings serve
    (`api.readings.ship_class_words`). The note is served, so it names no later book: her row's
    source (Winfield et al. 2023, pp. 1083-1086) and the San Josef's (James vol. 3 p. 33) stand
    in this module, where the note points (the lead's nudge 190, (a); nudge 178, the xebec's
    choice 5). Her fits' years stay: they are her fits' own. Her draught and waterline are her
    file's own, read from `hull` (the lead's reader, S1 of nudge 265: the polacre of war's note
    gave the trader's 3.42 m and 24.9 m, where she floats at 3.14 m and 24.78 m)."""
    hull = (
        " Angel de la Guarda's row, 25.08 by 7.52 m, 3.34 m in the hold, her hull by Chapman's "
        "and Steel's rules (no plan of her type found), her masts and yards by Forfait 1788; her "
        f"draught {hull['draught_m']:g} m, her waterline {hull['length_waterline_m']:g} m. "
        "Provisional until a polacra's plan is found."
    )
    if role == TRADER:
        return (
            "A polacre, a Spanish trader of the Mediterranean: "
            + RIG_WORDS[len("a polacre: ") :]
            + "."
            + hull
            + " Unarmed by default, pierced seven a side, her ports shut in trade; a company of "
            "sixteen. Undated. See tools/ships/polacre.py for every figure's source."
        )
    return (
        "A polacre of war, the Spanish navy's, the same hull as the trader: "
        + RIG_WORDS[len("a polacre: ") :]
        + "."
        + hull
        + " The San Josef's fourteen brass guns of 1800 by default, her own ten of 1818 beside "
        "them; a company of seventy-one, forty-nine seamen and twenty-two soldiers. Undated. See "
        "tools/ships/polacre.py for every figure's source."
    )


def header(role: str) -> str:
    what = (
        "a Spanish trader of the Mediterranean under lateens and a square pole main"
        if role == TRADER
        else "the Spanish navy's polacre of the same hull, with the San Josef's brass guns"
    )
    return (
        f"# The polacre {NAMES[role]}: {what};\n"
        "# Angel de la Guarda's row (Winfield et al. 2023) by Chapman's and Steel's rules and\n"
        "# Forfait's masts, no plan of her type found. Provisional (P-0).\n"
        "# Generated by tools/gen_ships.py (tools/ships/polacre.py, her lateens by\n"
        "# tools/ships/lateen.py); edit those and rerun, do not edit this file. Her design:\n"
        "# docs/design/Design-Ship-Polacre.md. Rope: the merchant brig's and the tartane's for\n"
        "# like gear (judgement). Spar ratings are provisional, set for truth 9 with the M1 sail\n"
        "# curves; see the script. Canvas: Steel 1794 vol. I; cloth ratings from the number by\n"
        "# Luce App. E. Units: metres, m2, kg, kN. Comments mark judgements.\n"
    )


def write(out_dir: str, p: Particulars, role: str) -> dict:
    """Build one of her files and dump it to `out_dir`: the hull, the masts and yards, the two
    lateens, the main's square sails and the mizen topsail, the headsails and the staysail, the
    storm canvas, the groups and the aliases (Pol-D §4's order); then her company and stores, her
    guns and bill, the hold, the pumps and the boats (the house's order), and her descriptions.
    Returns her report's figures."""
    report: list[str] = []
    gaps = profile_into(p, report)
    rep: dict = {"hull": report, "gaps": gaps}
    b = HerBuilder(NAMES[role], "polacre", era_notes(role, p.hull), p.hull, p.hull_notes)
    m = masts()
    cuts = lateen_cuts(m)
    squares = square_cuts(m)
    bs = bowsprit(m)
    heads = head_cuts(m, bs)
    rep["rig"] = check_rig(m, cuts, squares, heads)
    rep.update(masts=m, cuts=cuts, squares=squares, bowsprit=bs, heads=heads)
    spars(b, m, cuts, squares, bs, heads, p.rise)
    sails(b, m, cuts, squares, heads, p.rise)
    groups_and_aliases(b)
    ground_tackle(b, p.hull["draught_m"])
    company(b, role)
    fits = her_fits(p.hull["profile"], role)
    armament(b, role, fits)
    quarter_bill(b, role, fits)
    rep["bill"] = {name: at_the_guns(guns) for name, _s, guns, _n in fits}
    hold_pumps_boats(b, role)
    b.descriptions(DESCRIPTIONS[role])
    b.dump(os.path.join(out_dir, FILES[role]), header(role))
    rep["plain"] = sum(
        next(s["area_m2"] for s in b.doc["sails"] if s["id"] == sid)
        for sid in b.doc["groups"]["plain sail"]
    )
    rep["sails"] = {s["id"]: s for s in b.doc["sails"]}
    return rep


def loads(
    cuts: dict, squares: dict, heads: dict, rise: float = 0.0
) -> dict[str, tuple[float, float, str]]:
    """Each working sail's (area, centre above the file's water, `rise` over the laden trader's,
    curve class) for the spars' ratings."""
    out = {
        "fore.lateen": (cuts["fore"]["area"], cuts["fore"]["centre"][1], "lateen"),
        "mizzen.lateen": (cuts["mizzen"]["area"], cuts["mizzen"]["centre"][1], "lateen"),
    }
    for sid in HEADSAILS:
        out[sid] = (heads[sid]["area"], heads[sid]["centre"][1], "jibheaded")
    for sid, sq in squares.items():
        out[sid] = (sq["area"], sq["centre"][1], "square")
    return {k: (round(a), round(z + rise, 1), c) for k, (a, z, c) in out.items()}


def spars(
    b, m: dict[str, Mast], cuts: dict, squares: dict, bs: dict, heads: dict, rise: float = 0.0
) -> None:
    """Her spars (Pol-D §4.1-§4.5; PP §5): the fore, a lateen pole raked forward, and its lateen
    yard; the main, a square pole with its three yards and no topmast; the mizen, a pole, its
    lateen yard and its topsail yard over it; the bowsprit of one piece; the shrouds and the
    stays. A mast's `x_m` is its line at the datum, its `height_m` its head above the datum; a
    yard's `height_m` its sling's; filed as the smack files her one stick (Pol-D decision 5).
    Her sails' loads stand `rise` higher over the polacre of war's water."""
    ld = loads(cuts, squares, heads, rise)
    dw = DESIGN_WIND
    fore, main, miz = m["fore"], m["main"], m["mizzen"]
    b.spar(
        "fore.mast",
        "mast",
        x_m=cm(fore.x_at(DATUM)),
        rake_deg=fore.rake_deg,
        height_m=above_datum(fore.head_z),
        rating_kn=g.design_kn([ld["fore.lateen"], *(ld[s] for s in HEADSAILS)], dw["lower"]),
        note="the fore, a lateen mast of one stick (Lescallier 1791 p. 376: 'gros & courts'), "
        "17.30 m heel to head, 2.300 of her breadth, its head 1.50 m (6/30 B), 0.48 m at the "
        "deck (23 pouces on 69 pieds), stepped 0.407 of her length before the middle and raked "
        "forward 18 lignes a pied, 7.1 degrees (Forfait 1788 Table IV column 3, p. 136, read on "
        "the page image: PP §5.1, R). Its heel on the keelson about 2.0 m under the water, "
        "following the drag (JUDGEMENT, PP §4.2). Its rating by every sail on it, the lateen and "
        "the three headsails on their stays from its head." + PROV,
    )
    b.spar(
        "fore.lateen_yard",
        "lateen_yard",
        on="fore.mast",
        length_m=cm(yard_m("fore.lateen_yard")),
        height_m=above_datum(cuts["fore"]["sling"][1]),
        rating_kn=g.design_kn([ld["fore.lateen"]], dw["lateen"]),
        note="the fore lateen yard, 0.915 of her length (Forfait 1788 Table IV columns 1 and 3, "
        "p. 136: PP §5.2, R; the owner's P-4, provisional), of two pieces (Lescallier 1791 "
        "p. 378), slung a third of its length from the car (p. 379) at the fore's hounds, where "
        "its jeers' block hangs under the head (the tartane's reading of Forfait p. 121); "
        "height_m the sling. Peaked 70 degrees (PP §5.2's check, JUDGEMENT on the angle), its car "
        "over the beak, held down by the ourses to the weather bow (Lescallier p. 379). Not "
        "braced: its trim is its "
        "sheet's, its ourses' and its vangs'.",
    )
    for sid, level in (
        ("main.yard", "course"),
        ("main.topsail.yard", "topsail"),
        ("main.topgallant.yard", "topgallant"),
    ):
        sail = {"course": "main.course"}.get(level, f"main.{level}")
        carried = {
            "course": ("main.course", "main.topsail", "main.topgallant"),
            "topsail": ("main.topsail", "main.topgallant"),
            "topgallant": ("main.topgallant",),
        }[level]
        if level == "course":
            b.spar(
                "main.mast",
                "mast",
                x_m=cm(main.x_at(DATUM)),
                rake_deg=main.rake_deg,
                height_m=above_datum(main.head_z),
                rating_kn=g.design_kn([ld[s] for s in carried], dw["lower"]),
                note="the main, a pole of one stick carrying the course, topsail and topgallant "
                "yards, no topmast, topgallant or royal mast (Pol-D decision 5, filed as the "
                "smack's one stick; Lescallier 1791 pp. 370-372): 31.58 m heel to truck, the "
                "Levant's rule of 4 1/5 breadths (Forfait 1788 p. 133, the fraction read on the "
                "page image; the owner's P-1, 'Tall, 31.6 m', provisional), checked at 31.27 m by "
                "the eye rule (p. 132) on Table 1's 91-ft ship, -1.0%; its eyes 15.39, 24.85 and "
                "29.67 m from the heel (PP §5.1, computed); stepped 0.044 of her length abaft the "
                "middle (Table IV column 3, R); raked aft 4 degrees (JUDGEMENT: column 3's figure "
                "illegible, 0.4 to 7.5; the merchant brig's, Fincham p. 88; the owner's reading of "
                "the print). Its heel on the keelson about 2.0 m under the water (JUDGEMENT). Its "
                "rating by every sail on it, no higher than a three-piece main's lower mast "
                "(JUDGEMENT, Pol-D §4.1: 'less able to stand a strong wind')." + PROV,
            )
        b.spar(
            sid,
            "yard",
            on="main.mast",
            length_m=cm(yard_m(sid)),
            height_m=above_datum(squares[sail]["yard_z"]),
            brace_limit_deg=BRACE_LIMIT_DEG[sid],
            rating_kn=g.design_kn(
                [ld[s] for s in carried], dw["lower" if level == "course" else level]
            ),
            note=f"the main {level} yard, {YARD_OF_LENGTH[sid]:.3f} of her length (Forfait 1788 "
            "Table 1, the 91-ft ship, p. 106, with the Levant main: PP §5.2, R), crossing the "
            + (
                "mast 2 ft under its lower eye"
                if level == "course"
                else f"pole's own head above the yard below, 1 ft under its {level} eye"
            )
            + " (the merchant brig's places); braced "
            f"{BRACE_LIMIT_DEG[sid]} degrees from square, the merchant brig's (JUDGEMENT)."
            + (
                " Footropes on it alone (Steel 1794 p. 236): the topsail and topgallant are "
                "loosed and furled from it, their yards lowered for it (A6)."
                if level == "course"
                else " On her pole a topsail by its level, handed en paquet (A5, A6)."
                if level == "topsail"
                else " On her pole a topgallant by its level, handed en paquet (A5, A6)."
            )
            + PROV,
        )
    b.spar(
        "mizzen.mast",
        "mast",
        x_m=cm(miz.x_at(DATUM)),
        rake_deg=miz.rake_deg,
        height_m=above_datum(miz.head_z),
        rating_kn=g.design_kn([ld["mizzen.lateen"], ld["mizzen.topsail"]], dw["lower"]),
        note="the mizen, a pole of one stick carrying the lateen yard and the small topsail's yard "
        "over it: 17.69 m heel to truck, Forfait's ships' mizen (1.575 B, head 1/9) and its "
        "topmast (0.953 B, pole a quarter) as one stick by the eye rule (Table 1, p. 106; PP "
        "§5.1, R), its eyes 10.53 and 15.90 m from the heel; stepped 0.367 of her length abaft the "
        "middle and raked aft 16 lignes a pied, 6.3 degrees (Table IV column 3). Its truck about "
        "the fore's head (the owner's reading of the print holds). Its heel on the keelson about "
        "2.0 m under the water (JUDGEMENT)." + PROV,
    )
    b.spar(
        "mizzen.lateen_yard",
        "lateen_yard",
        on="mizzen.mast",
        length_m=cm(yard_m("mizzen.lateen_yard")),
        height_m=above_datum(cuts["mizzen"]["sling"][1]),
        rating_kn=g.design_kn([ld["mizzen.lateen"]], dw["lateen"]),
        note="the mizen lateen yard, 0.466 of her length (Forfait 1788 Table IV column 3: PP "
        "§5.2, R; P-4, provisional), about half the fore's (0.51); slung a third of its length "
        "from the car at the mizen's lower eye, peaked as the fore's (JUDGEMENT: 'semblable', "
        "Forfait pp. 124-125); height_m the sling.",
    )
    b.spar(
        "mizzen.topsail.yard",
        "yard",
        on="mizzen.mast",
        length_m=cm(yard_m("mizzen.topsail.yard")),
        height_m=above_datum(squares["mizzen.topsail"]["yard_z"]),
        brace_limit_deg=BRACE_LIMIT_DEG["mizzen.topsail.yard"],
        rating_kn=g.design_kn([ld["mizzen.topsail"]], dw["topsail"]),
        note="the mizen topsail yard, 0.240 of her length, Forfait's perroquet d'artimon (Table "
        "1, p. 106: PP §5.2, R), the main topgallant yard's size (the owner's reading holds); "
        "hoisted on the mizen's own head 1 ft under its upper eye, above the lateen yard's sling "
        "(Pol-D §4.4a: carried, the owner's 'Carry it'); no yard below it. Braced 66 degrees "
        "from square (JUDGEMENT), with the main's at mainsail haul, her after yard." + PROV,
    )
    b.spar(
        "bowsprit",
        "bowsprit",
        x_m=cm(bs["at_stem"][0]),
        length_m=cm(bs["outboard"]),
        height_m=above_datum(bs["end"][1]),
        rating_kn=g.design_kn([ld[s] for s in HEADSAILS], dw["lower"]),
        note="the bowsprit, one piece, no jib-boom (Lescallier 1791 p. 370: 'bout de beaupré "
        "aussi d'une seule pièce'; Steel 1794 p. 236): 1.366 of her breadth whole (Forfait 1788 "
        "Table 1, p. 106: PP §5.1, R), its heel stepped against the fore mast's fore side "
        "(JUDGEMENT), so that what lies outboard of the stem is the rest, its length_m; steeved "
        "15 degrees (JUDGEMENT). Plainly: the design's 'about 6 m outboard' (JUDGEMENT, for the "
        "owner's 'reasonably short') would put its heel abaft the fore mast, her fore standing "
        "0.407 of her length before the middle; it is longer outboard, and the shortest that "
        "takes three headsails' tacks clear of the fore lateen's car (her report). It carries "
        "them on stays from the fore masthead." + PROV,
    )
    for name, mast in (("fore", "fore.mast"), ("main", "main.mast"), ("mizzen", "mizzen.mast")):
        circ, parts = SHROUDS[name]
        if name == "main":
            words = (
                f"the main's shrouds, {parts} a side of {circ:g} in (JUDGEMENT: a square pole "
                "of her size, the brig's 7.5 in a size down), set up to her channels"
            )
        else:
            words = (
                f"the {name}'s column shrouds (haubans à colonne), {parts} a side of {circ:g} in "
                "(JUDGEMENT, the tartane's for like masts): a pendant from the masthead, a block "
                "at its foot and a runner set up by a tackle, cast off when the lateen yard is "
                "changed round the mast (Lescallier pp. 377-378; Fincham p. 60)"
            )
        b.sided(f"{name}.shrouds", "shroud", mast, rating=g.rope_kn(circ, parts), note=words + ".")
    b.sided(
        "main.backstay",
        "backstay",
        "main.mast",
        rating=g.rope_kn(*BACKSTAY),
        note=f"the main's backstays from its upper eyes, {BACKSTAY[1]} a side of {BACKSTAY[0]:g} "
        "in (JUDGEMENT: the brig's topmast backstays on a pole).",
    )
    for sid, words in (
        ("fore.stay", "the fore staysail's"),
        ("jib.stay", "the jib's"),
        ("outer_jib.stay", "the outer jib's"),
    ):
        b.line(
            sid,
            "stay",
            "fore.mast",
            rating=g.rope_kn(STAY_IN[sid]),
            note=f"{words} standing stay, from the fore masthead, above the lateen yard's slings, "
            "to the bowsprit (the owner's P-3, 'Standing stays', Pol-D §4.5; provisional): the "
            "yard's lower arm lies to leeward of them on either tack, and its change passes the "
            f"car abaft the mast (the lead's ruling of 2026-11-18). {STAY_IN[sid]:g} in "
            "(JUDGEMENT).",
        )
    b.line(
        "main.stay",
        "stay",
        "main.mast",
        rating=g.rope_kn(STAY_IN["main.stay"]),
        note="the main stay, from the main's lower eye to the fore mast a metre above its deck "
        "(the brig's, Steel 1794 vol. I), the main staysail's; "
        f"{STAY_IN['main.stay']:g} in (JUDGEMENT).",
    )
    b.line(
        "bobstay",
        "stay",
        "bowsprit",
        rating=g.rope_kn(5.0),
        note="the bobstay, from the bowsprit's end to the beak's knee (JUDGEMENT); 5 in.",
    )


def lateen_lines(b, name: str) -> None:
    """A lateen's lines by `lateen.lines` (Lescallier p. 379), each rated from its size."""
    rope = LATEEN_ROPE[name]
    words = {
        "jeers": "the jeers (drisse) at the masthead",
        "ourse": "the ourses (à proue, à poupe) at the car to windward, the forward one to the "
        "bowsprit (Lescallier pp. 379, 393): a guy a side, as the settee's are filed",
        "oste": "the brace (oste) at the penne on its pendant: a vang a side, a lateen yard being "
        "no braced yard",
        "van": "the vang (van) at the penne on its pendant and fall: a vang a side",
        "sheet": "the one sheet, hauled aft and to leeward (Lescallier p. 379)"
        + (", through the boom's end over the transom" if name == "mizzen" else ""),
        "tack": "the tack at the car",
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


def sails(b, m: dict[str, Mast], cuts: dict, squares: dict, heads: dict, rise: float = 0.0) -> None:
    """Her sails (Pol-D §4): the fore lateen, the main's course, topsail and topgallant, the
    mizen lateen and its topsail, the three headsails, the main staysail; in the sail room the
    storm fore staysail. Each centre above the file's water, `rise` over the laden trader's."""
    for name in ("fore", "mizzen"):
        cut = cuts[name]
        corners = written(cut["corners"])
        area, cx, cz = lateen.area_centroid(as_water(corners))
        canvas = CANVAS[f"{name}.lateen"]
        if name == "fore":
            words = (
                "the fore lateen (the Spanish trinquete), whole, three-cornered, cut by "
                "tools/ships/lateen.py: its head the yard less its ends (the Humble's shares, the "
                "tartane's: JUDGEMENT); the yard peaked 70 degrees (PP §5.2's check), and the clew "
                f"led aft on her rail, {cuts['fore_clew_aft_m']:.2f} m abaft the foot of the mast, "
                "as far as holds the area its clew on her deck 7 m abaft gave it (Pol-D §4.3, "
                "'the clew aft'; the owner's P-5 of 2026-12-10 and P-9 of 2026-12-18, the xebec's "
                "clews on her rail; JUDGEMENT on the rule); the tack a short luff under the throat "
                "(JUDGEMENT). Old: the clew on her deck 7 m abaft, 1.6 m under her rail (P-5), "
                "and before it at the foot of the mast (the tartane's reading of Forfait p. 121), "
                "a sail small for her yard. One reef band (Lescallier: oblique in the period; the "
                "engine's parallel to the foot). Never a course (Pol-D §4.3)."
            )
        else:
            words = (
                f"the mizen lateen, whole, smaller (Pol-D §4.4), cut by the same tool: its head "
                "the yard less its ends, the yard peaked as the fore's (JUDGEMENT); its clew on "
                "the taffrail, its sheet through the end of a short boom over the transom, "
                f"{boom_end():.2f} m in her frame (the owner's reading, 'lateen sheeted to a short "
                "boom atop the transom'; the boom's length the tartane's outrigger's share of her "
                "mizen yard, JUDGEMENT). Plainly: its clew on the taffrail, the owner's reading "
                "of its sheet binding it. Kept set hove to, never a driver "
                "(Pol-D §5.2). One reef band."
            )
        b.sail(
            f"{name}.lateen",
            "lateen",
            yard=f"{name}.lateen_yard",
            area_m2=round(area),
            reef_bands=1,
            x_m=cm(cx),
            centre_height_m=round(cz + rise, 1),
            canvas_no=canvas[0],
            cloth_rating_kn=g.cloth(round(area), canvas[0]),
            corners_m=corners,
            note=words + " Whole, with no cut_at_mast, and dipping: set to leeward of its mast "
            "and shifted round it or left by itself (the engine's steps A1a to A1d)."
            + g.canvas_note(canvas),
            dipping=True,
        )
    for sid, yard in (
        ("main.course", "main.yard"),
        ("main.topsail", "main.topsail.yard"),
        ("main.topgallant", "main.topgallant.yard"),
        ("mizzen.topsail", "mizzen.topsail.yard"),
    ):
        sq = squares[sid]
        area = round(sq["area"])
        canvas = CANVAS[sid]
        if sid == "main.course":
            cut = "0.42 of its yard deep, its head and foot 0.9 of the yard"
        elif sid == "main.topsail":
            cut = "its head 0.82 of its yard, its foot 0.9 of the course yard"
        elif sid == "main.topgallant":
            cut = "its head 0.89 of its yard, its foot 0.9 of the topsail yard"
        else:
            cut = (
                "loose-footed, no yard below it, its sheets to the deck: its head 0.82 of its "
                "yard, its foot 0.9 of its own yard, its foot 3 pieds clear above the mizen "
                "lateen's slings, the tartane's topsail's road (Pol-D §4.4a; JUDGEMENT, no "
                "source giving its depth); a topsail over its lateen by the engine's reading "
                "(A5), handed en paquet (A6)"
            )
        b.sail(
            sid,
            "square",
            yard=yard,
            area_m2=area,
            reef_bands=REEF_BANDS[sid],
            x_m=cm(sq["centre"][0]),
            centre_height_m=round(sq["centre"][1] + rise, 1),
            canvas_no=canvas[0],
            cloth_rating_kn=g.cloth(area, canvas[0]),
            note=f"the {sid.replace('mizzen', 'mizen').replace('.', ' ')}, {cut}"
            + (" (the merchant brig's rule, as the frigate's)" if sid.startswith("main") else "")
            + f"; {REEF_BANDS[sid]} reef band{'s' if REEF_BANDS[sid] != 1 else ''}."
            + g.canvas_note(canvas),
        )
    head_words = {
        "fore.staysail": "the fore staysail, the innermost of her three headsails (the owner's "
        "reading of the print, 'Three headsails'; JUDGEMENT on their names and cut), tacked on "
        "the bowsprit over the beak's point, clear forward of the fore lateen's car",
        "jib": "the jib, tacked on the bowsprit half-way from the fore staysail's tack to its end",
        "outer_jib": "the outer jib, tacked at the bowsprit's end; the largest of the three by its "
        "longer stay, a light sail of the lightest canvas (JUDGEMENT, open to the owner's eye)",
    }
    for sid in HEADSAILS:
        h = heads[sid]
        canvas = CANVAS[sid]
        b.sail(
            sid,
            "jibheaded",
            stay=f"{sid if sid != 'fore.staysail' else 'fore'}.stay",
            area_m2=round(h["area"]),
            x_m=cm(h["centre"][0]),
            centre_height_m=round(h["centre"][1] + rise, 1),
            canvas_no=canvas[0],
            cloth_rating_kn=g.cloth(round(h["area"]), canvas[0]),
            corners_m=written(h["corners"]),
            note=f"{head_words[sid]}: cut by the cutter's foresail rule on its stay, the "
            "tartane's jib's (Fincham 1843 art. 87): the luff 0.85 of the stay, the foot 0.9 of "
            "its tack's span to the fore mast at the deck, the leech 0.8 of the luff; its clew "
            "3 pieds above the deck. No reef bands." + g.canvas_note(canvas),
        )
    g.staysail_from_cut(
        b,
        "main.staysail",
        "main.stay",
        main_staysail_corners(m),
        DATUM + rise,
        CANVAS["main.staysail"],
        3.0,
        "her lying-to staysail (JUDGEMENT, Pol-D §4.5: the heave-to's and lie a-try's staysail; "
        "none sourced), the brig's rule (Steel's main staysail on her main stay): its foot a "
        "fifth of the main's lower eye's height above the deck, its peak a tenth of the course "
        "yard before the mast.",
    )
    st = heads["fore.storm_staysail"]
    storm = round(st["area"])
    b.sail(
        "fore.storm_staysail",
        "jibheaded",
        stay="fore.stay",
        area_m2=storm,
        x_m=cm(st["centre"][0]),
        centre_height_m=round(st["centre"][1] + rise, 1),
        canvas_no=CANVAS["storm"][0],
        cloth_rating_kn=g.storm_cloth(storm),
        corners_m=written(st["corners"]),
        bent=False,
        in_place_of="fore.staysail",
        note="the storm fore staysail, two-thirds of the fore staysail (Steel 1794 p. 190, the "
        "sloop's), cut alike about its tack on the fore stay (Pol-D §4.5); in the sail room."
        + g.canvas_note(CANVAS["storm"], storm=True),
    )
    # -- their lines ---------------------------------------------------------------------
    lateen_lines(b, "fore")
    lateen_lines(b, "mizzen")
    for sid, yard in (
        ("main.course", "main.yard"),
        ("main.topsail", "main.topsail.yard"),
        ("main.topgallant", "main.topgallant.yard"),
        ("mizzen.topsail", "mizzen.topsail.yard"),
    ):
        level = SQUARE_ROPE_LEVEL[sid]
        sizes = {cls: g.quarter(c * ROPE_SCALE) for cls, c in g.FRIGATE_ROPE[level].items()}
        g.square_sail_lines(
            b,
            sid,
            yard,
            sizes,
            hoisting=sid != "main.course",
            course=sid == "main.course",
            reef=REEF_BANDS[sid] > 0,
            bowline=sid == "main.topsail",
        )
    for sid in (*HEADSAILS, "fore.storm_staysail"):
        b.line(f"{sid}.halyard", "halyard", sid, rating=g.rope_kn(*HEAD_ROPE["halyard"]), parts=2)
        b.sided(f"{sid}.sheet", "sheet", sid, rating=g.rope_kn(*HEAD_ROPE["sheet"]))
        b.line(f"{sid}.downhaul", "downhaul", sid, rating=g.rope_kn(*HEAD_ROPE["downhaul"]))


def groups_and_aliases(b) -> None:
    """Her groups and aliases (Pol-D §4.6): her lateens never "courses" (the gale's reduction must
    not reef them as one). Her design's "lateens" group is not filed: a one-word family of sails
    is one the standing book's fitting knows (`standing.book.SAIL_FAMILIES`, truth 7-625: "a new
    one is added on purpose"), and it holds none; the practice's and the order's clause read her
    whole lateens from her sails (A1a, A1b), as the tartane's are read."""
    # plain sail as Pol-D §4.6 has it (the topgallant in all sail), set in this order: the jib
    # and the topsails cast her head before the lateens draw, as the tartane's (JUDGEMENT)
    plain = [
        "jib",
        "main.topsail",
        "mizzen.topsail",
        "main.course",
        "fore.lateen",
        "mizzen.lateen",
    ]
    b.group("plain sail", plain)
    b.group(
        "all sail",
        [*plain, "main.topgallant", "fore.staysail", "outer_jib", "main.staysail"],
    )
    b.group("courses", ["main.course"])
    b.group("topsails", ["main.topsail", "mizzen.topsail"])
    b.group("topgallants", ["main.topgallant"])
    b.group("square sails", ["main.course", "main.topsail", "main.topgallant", "mizzen.topsail"])
    b.group(
        "fore-and-aft sails",
        ["fore.lateen", "mizzen.lateen", "fore.staysail", "jib", "outer_jib", "main.staysail"],
    )
    b.group("headsails", list(HEADSAILS))
    b.group("jibs", ["jib", "outer_jib"])
    b.group("staysails", ["fore.staysail", "main.staysail"])
    b.group("staysails between the masts", ["main.staysail"])
    b.group("lying-to staysails", ["main.staysail"])
    b.group("storm canvas", ["fore.storm_staysail"])
    b.group("storm staysails", ["fore.storm_staysail"])
    main_yards = ["main.yard", "main.topsail.yard", "main.topgallant.yard"]
    b.group("main yards", main_yards)
    b.group("mizzen yards", ["mizzen.topsail.yard"])
    b.group("yards", [*main_yards, "mizzen.topsail.yard"])
    b.group("lower yards", ["main.yard"])
    b.group("topsail yards", ["main.topsail.yard", "mizzen.topsail.yard"])
    b.group("topgallant yards", ["main.topgallant.yard"])
    # her head yards the main's, her foremost mast with yards, and her after yard the mizen
    # topsail's, as the engine swings them (`evolutions.scripts.head_and_after_yards`)
    b.group("head yards", main_yards)
    b.group("after yards", ["mizzen.topsail.yard"])
    b.group("lower masts", ["fore.mast", "main.mast", "mizzen.mast"])
    for words, target in (
        ("mainsail", "main.course"),
        ("main sail", "main.course"),
        ("foresail", "fore.lateen"),
        ("fore sail", "fore.lateen"),
        ("fore lateen", "fore.lateen"),
        ("the fore lateen", "fore.lateen"),
        ("trinquete", "fore.lateen"),
        ("mizen", "mizzen.lateen"),
        ("mizzen", "mizzen.lateen"),
        ("the mizen", "mizzen.lateen"),
        ("mizen lateen", "mizzen.lateen"),
        ("the mizen lateen", "mizzen.lateen"),
        ("mizen topsail", "mizzen.topsail"),
        ("mizzen topsail", "mizzen.topsail"),
        ("main topsail", "main.topsail"),
        ("main topgallant", "main.topgallant"),
        ("fore staysail", "fore.staysail"),
        ("outer jib", "outer_jib"),
        ("main staysail", "main.staysail"),
        ("storm staysail", "fore.storm_staysail"),
        ("fore yard", "fore.lateen_yard"),
        ("main yard", "main.yard"),
        ("mizen yard", "mizzen.lateen_yard"),
        ("mizen yards", "mizzen yards"),
        ("head sails", "headsails"),
        ("topgallant sails", "topgallants"),
        ("upper yards", "topgallant yards"),
        ("sails", "all sail"),
    ):
        b.alias(words, target)


# ---------------------------------------------------------------------------
# Her company, her stores, her ground tackle, her boats (Pol-D §7, §8)
# ---------------------------------------------------------------------------

# The trader, sixteen (Pol-D decision 12, §7.1; JUDGEMENT within twelve to twenty: no trading
# polacre's crew was read, Pol §5.3): the master and the mate (posts, working officers by ruling
# 11, each heading a watch), a boatswain, a carpenter and a cook, nine seamen and two boys. Her
# stations (JUDGEMENT): she has no tops, and her hands work aloft from the deck; the forecastle the
# fore lateen's car and ourses, the headsails and the anchors; the main top the main's square sails
# and the mizen topsail aloft; the afterguard the lateens' sheets, the mizen and the wheel; each
# station of four, so the muster watches each two a side (freesail/crew/muster.py, rule 3): six a
# watch with its post. The polacre of war, seventy-one (§7.2): her commander, a second and a pilot
# as posts; the twenty-two soldiers (James vol. 3 p. 33; Angel de la Guarda's own 71, Winfield et
# al. 2023 pp. 1083-1086), Spain's kit; the rest the trader's stations grown and her waisters for
# the guns, the idlers the trades below (JUDGEMENT).
COMPANY = {
    TRADER: {
        "complement": 16,
        "stations": {"forecastle": 4, "main_top": 4, "afterguard": 4, "idlers": 2},
        "ratings": {"able": 0.83, "ordinary": 0.17, "landsman": 0.0},
        "idlers": {"carpenter's crew": 1, "cook": 1},
        "water_tons": 8,
        "provisions_days": 60,
        "cordage_fathoms": 120,
        "shot_plugs": 4,
    },
    WAR: {
        "complement": ROW["men"],
        "stations": {
            "forecastle": 8,
            "main_top": 10,
            "afterguard": 8,
            "waisters": 14,
            "marines": 22,
            "idlers": 6,
        },
        "ratings": {"able": 0.45, "ordinary": 0.35, "landsman": 0.20},
        "idlers": {"carpenter's crew": 2, "sailmaker's crew": 1, "armourer": 1, "cook": 1,
                   "steward": 1},
        "water_tons": 24,
        "provisions_days": 90,
        "cordage_fathoms": 200,
        "shot_plugs": 12,
    },
}  # fmt: skip
STATION_WORDS = {
    "forecastle": "Hands per station, both watches together (JUDGEMENT): she has no tops, and "
    "her hands work aloft from the deck stations. Forecastlemen, for the fore lateen's car and "
    "ourses, the headsails and the anchors",
    "main_top": "The main's topmen, for its square sails aloft and the mizen topsail, loosed "
    "and furled from the lower yard (Steel 1794 p. 236)",
    "afterguard": "Afterguard, at the lateens' sheets, the mizen and the wheel; the boys among "
    "them",
    "waisters": "Waisters, the guns' crews beyond the sail's hands",
    "marines": "Her soldiers: the San Josef's twenty-two (James vol. 3 p. 33), in Angel de la "
    "Guarda's seventy-one (Winfield et al. 2023, pp. 1083-1086); Spain's kit (data/marines.yaml, "
    "`spanish`). They stand watch and work as afterguard, never aloft",
    "idlers": "Idlers: the trades below, who stand no night watches",
}
STATION_BILL_WORDS = {
    TRADER: {
        "afterguard": " The muster watches each station's four two a side: six hands a watch with "
        "its post, the master's the larboard and the mate's the starboard. Plainly: Pol-D §7.1's "
        "'seven and six' counts the carpenter in a watch; its table keeps the carpenter an idler.",
    },
}
# Her burthen for the house's rules of tackle, hold and boats (Pol-D §2.1, C, computed): the old
# English measure on her figures, 82.3 ft less three-fifths of 24.7 ft, by 24.7, by 12.3, over 94.
LENGTH_FT = LENGTH / FT
BREADTH_FT = BREADTH / FT
BURTHEN_TONS = float(round((LENGTH_FT - 0.6 * BREADTH_FT) * BREADTH_FT * BREADTH_FT / 2.0 / 94.0))


def company(b, role: str) -> None:
    """Her crew section (Pol-D §7), the people drawn at muster from her people file (§7.3), and her
    stores beside them (§8). Her complement checked against her posts and stations."""
    c = COMPANY[role]
    posts, drawn = g.wardroom(PEOPLE[role])
    on_stations = sum(c["stations"].values())
    if len(posts) + on_stations != c["complement"]:
        raise ValueError(
            f"polacre: her {len(posts)} posts and {on_stations} hands on station make "
            f"{len(posts) + on_stations}, not her {c['complement']}."
        )
    if sum(c["idlers"].values()) != c["stations"]["idlers"]:
        raise ValueError("polacre: her idlers by trade do not make her idlers.")
    complement_words = {
        TRADER: "Sixteen (Pol-D decision 12, §7.1): the master and the mate, a boatswain, a "
        "carpenter, a cook, nine seamen and two boys. JUDGEMENT within twelve to twenty: no "
        "trading polacre's crew was read (Pol §5.3); the Mediterranean manned more heavily than "
        "the North Sea, and the lateens' change wants hands (the fore's nine and the mizen's five "
        "call all hands: too_few).",
        WAR: "Seventy-one: the San Josef's forty-nine seamen and twenty-two soldiers (James vol. 3 "
        "p. 33), and Angel de la Guarda's own seventy-one (Winfield et al. 2023, pp. 1083-1086), "
        "whose hull she is (Pol-D §7.2). Her commander, a second and a pilot the posts "
        "(JUDGEMENT on the second and the pilot). The corsair's eighty (James vol. 3 p. 160) "
        "would be filed at these seventy-one, a departure, when its fit is written (N2).",
    }[role]
    entries = [
        (("complement",), c["complement"], complement_words),
        (
            ("names",),
            "spanish",
            "Her people's names from the spanish list in data/crew/names.yaml (N1), which reads "
            "her as Spain's where a scenario gives no nation (world/nations.py); a scenario "
            "names her nation and her people as it will.",
        ),
    ]
    for st, n in c["stations"].items():
        words = STATION_WORDS[st] + f": {n}." + STATION_BILL_WORDS.get(role, {}).get(st, "")
        entries.append((("stations", st), n, words))
    entries += [
        (
            ("ratings", "able"),
            c["ratings"]["able"],
            "Share of the seamen by rating (JUDGEMENT): "
            + (
                "her nine seamen and her boatswain able, her two boys ordinary."
                if role == TRADER
                else "a navy's mixed company."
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
                "How the idlers are made up (JUDGEMENT), in the engine's trades: "
                + (
                    "her carpenter, no post in a trader, of the carpenter's crew; "
                    if role == TRADER
                    else "her carpenter and their mate of the carpenter's crew, no warrant "
                    "carpenter in a vessel of her size; "
                )
                + "the carpenter for 'repair the wheel' (package 116)."
                if i == 0
                else None,
            )
        )
    entries += [
        (
            ("stores", "water_tons"),
            c["water_tons"],
            f"Water for her passage: {c['complement']} men at a gallon a day, and some over "
            "(JUDGEMENT).",
        ),
        (
            ("stores", "provisions_days"),
            c["provisions_days"],
            "Provisions: "
            + ("two months, a Mediterranean passage" if role == TRADER else "three months")
            + " (JUDGEMENT).",
        ),
        (("stores", "spare_spars"), {}, None),
        (("stores", "cordage_fathoms"), c["cordage_fathoms"], "Spare rope (JUDGEMENT)."),
        (
            ("stores", "shot_plugs"),
            c["shot_plugs"],
            g.SHOT_PLUGS_NOTE + " By her company (JUDGEMENT).",
        ),
        *g.ration_entries(
            "a trader's articles promised the like, as the merchant brig's (judgement: no scale "
            "of the period's Mediterranean service is in the references)"
            if role == TRADER
            else "a man-of-war's, no Spanish table being in the tree (judgement)"
        ),
    ]
    b.crew(entries)
    b.people(
        "The named people beyond the posts (package 35, spec M5 §22): each drawn from their "
        f"station at muster, the counts above unchanged; see data/people/{PEOPLE[role]}.yaml.",
        drawn,
    )
    b.spare_spars(
        "The booms: a spare yard (JUDGEMENT after Luce 1866 ch. XVII, scaled down); see "
        "tools/ships/polacre.py.",
        [("yard", 1, "A spare topsail yard (JUDGEMENT, after Luce 1866).")],
    )
    canvas = {s["id"]: s["canvas_no"] for s in b.doc["sails"]}
    b.sail_room(
        "The sail room (spec 3b §6.3): her spare sails; see tools/ships/polacre.py.",
        [
            (
                "fore.lateen",
                canvas["fore.lateen"],
                "A second fore lateen, main topsail and jib, the sails she wears out (JUDGEMENT).",
            ),
            ("main.topsail", canvas["main.topsail"], None),
            ("jib", canvas["jib"], None),
            (
                "fore.storm_staysail",
                canvas["fore.storm_staysail"],
                "The storm fore staysail, her storm canvas (Pol-D §4.5; spec 3b §6.4).",
            ),
        ],
    )


def ground_tackle(b, draught: float) -> None:
    """Her ground tackle by the house's rule on her burthen, beam and the file's draught (Pol-D
    §8; the merchant brig's)."""
    g.ground_tackle_for(b, BURTHEN_TONS, BREADTH_FT, draught / FT)
    b.tackle_notes[("anchors", "best_bower")] += (
        f" Her burthen {BURTHEN_TONS:g} tons by the old English measure on her row (Pol-D §2.1, "
        "computed); her anchor let go by a watch too small for it calls all hands (package 116, "
        "let_go_anchor's too_few)."
    )


def hold_pumps_boats(b, role: str) -> None:
    """Her hold a trader's share of her burthen, a ship of war's for the navy's; two hand pumps;
    a long-boat amidships and a jolly boat, the merchant brig's (Pol-D §8)."""
    trader = role == TRADER
    g.hold_for(
        b,
        BURTHEN_TONS,
        not trader,
        "a Mediterranean trader's hold, her trade: judgement, the merchant brig's share"
        if trader
        else "a ship of war's stores: judgement, a ship of war's share",
    )
    b.pumps(
        g.PUMPS_NOTE + " Two hand pumps, as the merchant brig's (JUDGEMENT).",
        g.pump_entries(0, 2, ["the starboard pump", "the larboard pump"]),
    )
    b.boats(
        g.BOATS_NOTE,
        g.boat_entries(
            LENGTH_FT,
            not trader,
            [
                (
                    "long_boat",
                    "launch",
                    "the long-boat",
                    1.0,
                    "The long-boat, stowed amidships (the merchant brig's; Luce's rule on her "
                    "length, JUDGEMENT on its carrying to a Mediterranean hull: Pol-D §8).",
                ),
                (
                    "jolly_boat",
                    "jolly boat",
                    "the jolly boat",
                    g.JOLLY_BOAT_OF_LAUNCH,
                    "The jolly boat on deck (JUDGEMENT in the size), manned as a hull on the "
                    "16-ft yawl's file (package 82), as the merchant brig's.",
                    "data/ships/boat-yawl-16.yaml",
                ),
            ],
        ),
    )


# ---------------------------------------------------------------------------
# Her guns, magazines and quarter bills (Pol-D §6; package 81's checklist)
# ---------------------------------------------------------------------------

# The Spanish bronze series, Salas 1833 p. 98, the mean of the Seville castings to 1827, within 4%
# of Ibanez and Barela 1770 p. 132 (PP §7.1, read on the page images): libras a piece. The 18 and
# the 6 are not in the series: JUDGEMENT by the weight per pound of shot between their neighbours
# (PP §7.2). A navy vessel's bronze taken as the land service's series (JUDGEMENT, PP §7.1).
BRONZE_LIBRAS = {24: 6435, 18: 4860, 12: 3600, 8: 2600, 6: 2030, 4: 1410}
# Each gun filed at the pattern of nearest weight in Adye's tables (package 81's item 4; Adye 1804
# p. 155: `period.ADYE_LONG_GUN_CWT`, and the viewer's table for the 12 of 9 ft, the 9 of 7 ft and
# the 4 of 6 ft), its bronze weight listed beside it in her report when more than a tenth off. An
# 8-pounder at the 9's 7-ft pattern, as the Diana's (23.0 cwt). The armed trader's 6-pounders
# English iron, a trader's short gun of 6 ft (JUDGEMENT; James vol. 4 p. 346 gives no length).
PATTERN_CWT = {
    24: period.ADYE_LONG_GUN_CWT[24][(10, 0)],
    18: period.ADYE_LONG_GUN_CWT[18][(9, 6)],
    12: 32.0,  # Adye's 12 of 9 ft 0 in (p. 155; the viewer's LONG_PATTERNS)
    8: 23.0,  # Adye's 9 of 7 ft 0 in (the Diana's 8)
    6: 16.5,  # Adye's 6 of 6 ft 0 in, 16 cwt 2 qr (p. 155; the viewer's LONG_PATTERNS)
    4: 12.25,  # Adye's 4 of 6 ft 0 in, 12 cwt 1 qr (the tartane's)
}
# The men to the pair of a number: Falconer 1780, QUARTERS (`period.FALCONER_CREW`), the 8 the 9's
# six (the Diana's), the 4 four (the tartane's: "To a 4 ... 4").
CREW = {24: period.FALCONER_CREW[24], 18: period.FALCONER_CREW[18], 12: period.FALCONER_CREW[12],
        8: period.FALCONER_CREW[9], 6: period.FALCONER_CREW[6], 4: 4}  # fmt: skip
POUNDS_NOTE = (
    "Each gun's pounds as her navy named it (the owner's decision 9): a Spanish 24-pounder fires "
    "24 Spanish pounds, about 24 1/3 English at the book's libra of 0.4608 kg (Winfield et al. "
    "2023, pp. 41-46); James's English words for her fit are taken as her navy's calibres. Each "
    "filed at the Adye pattern of nearest weight, her bronze weight in her report."
)
FIT_TRADER = "armed trader"
FIT_1800 = "spanish navy 1800"
FIT_1818 = "spanish navy 1818"
# The corsair's fit (Pol-D §6.1, decision 11): fourteen small guns, seven a side, "probably
# 4-pounders", 80 men (James vol. 3 p. 160, a Tripolitan polacre-ship, Dale's cruise). Not written:
# it waits for N2's `corsair` role and its book, outside her builder's row, and takes neither
# `privateer` nor `cruiser` in their place (the coordinating session's message, answering her
# report's §1). Held here as data, unused; her hull is pierced for it (seven a side).
CORSAIR = {"guns": 14, "a_side": 7, "pounder": 4, "men": 80, "source": "James vol. 3 p. 160"}


def places(profile: dict) -> dict:
    """Her gun places by name: the waist's six ports forward first (w1 to w6), the quarterdeck's
    port (q), the bow and the stern chase ports; each (x, sill, deck)."""
    sill = {(deck, x): s for deck, rows in profile["ports_m"].items() for x, s, _hb in rows}
    at = {f"w{i}": (x, sill[("upper", x)], "upper") for i, x in enumerate(WAIST_PORTS_X, 1)}
    at["bow"] = (BOW_CHASE_X, sill[("upper", BOW_CHASE_X)], "upper")
    at["q"] = (QUARTERDECK_PORT_X, sill[("quarterdeck", QUARTERDECK_PORT_X)], "quarterdeck")
    at["stern"] = (STERN_CHASE_X, sill[("quarterdeck", STERN_CHASE_X)], "quarterdeck")
    return at


def broadside(at: dict, spec, notes: dict) -> list:
    """A fit's broadside guns from [(place, pounder)], numbered from forward, a pair a number."""
    guns = []
    for number, (place, pounder) in enumerate(spec, start=1):
        x, sill, deck = at[place]
        made = g.broadside_pair(
            number,
            "long",
            pounder,
            PATTERN_CWT[pounder],
            x,
            sill,
            notes.get(pounder),
            deck=deck,
            round_to=0.01,
        )
        notes.pop(pounder, None)
        for gun, _ in made:
            gun["crew"] = CREW[pounder]  # an existing key, so the key order stands
        guns += made
    return guns


def chase(at: dict, place: str, pounder: int, note: str) -> list:
    x, sill, deck = at[place]
    made = g.chasers(
        place, "long", pounder, PATTERN_CWT[pounder], x, sill, note, deck=deck, round_to=0.01
    )
    for gun, _ in made:
        gun["crew"] = CREW[pounder]
    return made


def her_fits(profile: dict, role: str) -> list:
    """Her fits in her file (Pol-D §6.1), as (name, source, guns, note), the default first."""
    at = places(profile)
    if role == TRADER:
        guns = broadside(
            at,
            [("w2", 6), ("w3", 6), ("w4", 6)],
            {
                6: "Six long 6-pounders, three a side in the waist (James vol. 4 p. 346: a "
                "polacre-ship of six long 6-pounders, 1808); English iron of 6 ft, 16 cwt 2 qr "
                "(Adye 1804 p. 155; JUDGEMENT on the length), five men to the pair (Falconer "
                "1780, QUARTERS; D31 (c)); her other ports shut and empty."
            },
        )
        return [
            (
                FIT_TRADER,
                "James vol. 4 p. 346 (a polacre-ship of six long 6-pounders and 20 to 30 men, "
                "1808); Adye 1804 p. 155, the piece; Falconer 1780 (QUARTERS), the crews; the "
                "places judgement",
                guns,
                "The armed trader: six long 6-pounders, three a side in the waist's middle ports, "
                "her other four ports a side and her chase ports shut (Pol-D §6.1). Her sixteen "
                "cannot man a side's guns, the wheel and the sails together: at the beat the "
                "bill's trimmers and helmsman are told off first and the guns take what is left.",
            )
        ]
    fit_1800 = broadside(
        at,
        [("w2", 4), ("w3", 12), ("w4", 12), ("w5", 4), ("w6", 4)],
        {
            12: "The San Josef's 12-pounders, two a side in the waist's middle (JUDGEMENT on the "
            "places), brass of 3,600 libras (1,659 kg, 32.7 cwt: Salas 1833 p. 98), filed at "
            "Adye's 12 of 9 ft (32 cwt); seven men to the pair (Falconer). " + POUNDS_NOTE,
            4: "The San Josef's 4-pounders, three a side either side of the 12s (JUDGEMENT on the "
            "places), brass of 1,410 libras (650 kg, 12.8 cwt: Salas), filed at Adye's 4 of 6 "
            "ft (12 cwt 1 qr); four men to the pair (Falconer).",
        },
    )
    fit_1800 += chase(
        at,
        "bow",
        24,
        "Two long 24-pounders as bow chasers (James vol. 3 p. 33), brass of 6,435 libras (2,965 "
        "kg, 58.4 cwt: Salas), filed at Adye's 24 of 10 ft (52 cwt), listed; eleven men to the "
        "pair (Falconer), each in the bow chase port of its side.",
    )
    fit_1800 += chase(
        at,
        "stern",
        18,
        "Two long brass 18-pounders as stern chasers (James vol. 3 p. 33), about 4,860 libras "
        "(2,240 kg, 44.1 cwt: JUDGEMENT, no bronze 18 in the series, PP §7.2), filed at Adye's 18 "
        "of 9 ft 6 in (42 cwt); nine men to the pair (Falconer), each in the stern chase port of "
        "its side on the quarterdeck.",
    )
    fit_1818 = broadside(
        at,
        [("w2", 8), ("w3", 12), ("w4", 8), ("w5", 8), ("w6", 8)],
        {
            8: "Angel de la Guarda's own 8-pounders, four a side (Winfield et al. 2023, pp. "
            "1083-1086), brass of 2,600 libras (1,198 kg, 23.6 cwt: Salas; the long pattern, "
            "JUDGEMENT), filed at Adye's 9 of 7 ft (23 cwt), as the Diana's 8s; six men to the "
            "pair (Falconer's 9). " + POUNDS_NOTE,
            12: "Her 12-pounders, one a side amidships (JUDGEMENT on the place), brass of 3,600 "
            "libras (Salas), filed at Adye's 12 of 9 ft (32 cwt); seven men to the pair.",
        },
    )
    return [
        (
            FIT_1800,
            "James vol. 3 p. 33 (the San Josef, 'the Spanish national polacre-ship', 1800: two "
            "long 24-pounders, two long brass 18-pounders, four 12- and six 4-pounders, all "
            "brass, 49 seamen and 22 soldiers); Salas 1833 p. 98, the weights; Adye 1804 p. 155, "
            "the patterns; Falconer 1780 (QUARTERS), the crews; the places judgement",
            fit_1800,
            "The navy's fit of 1800, her file's default: the San Josef's fourteen brass guns, two "
            "24-pounders in her bow chase ports and two 18-pounders in her stern chase ports, "
            "two 12s and three 4s a side in the waist; the waist's foremost port and the "
            "quarterdeck's shut.",
        ),
        (
            FIT_1818,
            "Winfield et al. 2023, pp. 1083-1086 (Angel de la Guarda, 1818: 2 x 12-pdr and 8 x "
            "8-pdr, bronze); Salas 1833 p. 98, the weights; the places judgement",
            fit_1818,
            "Her own ten of 1818, the pick of Pol-D §6.1 for the lead (JUDGEMENT): one 12 and four "
            "8s a side in the waist; her chase ports, the waist's foremost and the quarterdeck's "
            "shut. A scenario names it (ship: {fit: spanish navy 1818}).",
        ),
    ]


GUNS_NOTE = {
    TRADER: (
        "The armament (spec M7 7; package 70's shape; Pol-D §6): unarmed by default, a trader "
        "pierced seven a side with her ports shut, as the print shows her (the owner's reading), "
        "and one fit a scenario may name (ship: {fit: armed trader}). Each gun on its port of the "
        "hull's profile to the centimetre with its deck named (Build-Ships.md §5.3 and §6's "
        "checklist); the piece Adye 1804's and the crews Falconer 1780's (D31 (c)); the magazine "
        "a trader's. Every figure's source is in tools/ships/polacre.py."
    ),
    WAR: (
        "The armament (spec M7 7; package 70; Pol-D §6): the navy's fits by their dates, the San "
        "Josef's of 1800 the default (Pol-D §6.1) and her own of 1818 beside it; each gun on its "
        "port (package 81's checklist), its weight the Adye pattern nearest its bronze's, its "
        "crew by the period's sources (D31 (c)), the magazine the King's allowance by kind and "
        "calibre. The corsair's fit waits on N2's role and book (her report's open questions). "
        "Every figure's source is in tools/ships/polacre.py."
    ),
}


def check_fits(fits, profile) -> None:
    """Every gun of every fit on a triple of its deck to the centimetre, no two in one port of a
    side (package 81's checklist), raised in words."""
    for name, _src, guns, _note in fits:
        taken = set()
        for gun, _n in guns:
            triples = profile["ports_m"][gun["deck"]]
            on = [
                i
                for i, (x, sill, _hb) in enumerate(triples)
                if abs(gun["x_m"] - x) <= 0.005 and abs(gun["height_m"] - sill) <= 0.005
            ]
            if not on:
                raise ValueError(
                    f"polacre: her fit '{name}' puts {gun['id']} at x {gun['x_m']} m, "
                    f"{gun['height_m']} m above her water, on no triple of her {gun['deck']} deck."
                )
            if (gun["deck"], gun["side"], on[0]) in taken:
                raise ValueError(f"polacre: her fit '{name}' puts two guns in one port.")
            taken.add((gun["deck"], gun["side"], on[0]))


def armament(b, role: str, fits) -> None:
    """Her fits and their magazines: the armed trader's a trader's (`g.MERCHANT_ROUNDS`, no
    exercise); the navy's the King's allowance with the exercise of a ship of one deck, as every
    man-of-war's file."""
    check_fits(fits, b.doc["hull"]["profile"])
    if role == TRADER:
        name, src, guns, note = fits[0]
        magazine = g.fit_magazine(guns, {"long": g.MERCHANT_ROUNDS})
        b.armament(GUNS_NOTE[TRADER], g.UNARMED, [(name, src, guns, magazine, note)])
        return
    rounds = {"long": g.KINGS_ROUNDS}
    b.armament(
        GUNS_NOTE[WAR],
        FIT_1800,
        [
            (name, src, guns, g.fit_magazine(guns, rounds, g.exercise_allowance(len(guns))), note)
            for name, src, guns, note in fits
        ],
    )


def at_the_guns(guns) -> int:
    """The men her fit wants at the beat: one crew to a broadside pair, one to each chase pair."""
    pairs = {(gun["place"], gun.get("number")) for gun, _ in guns}
    by = {(gun["place"], gun.get("number")): gun["crew"] for gun, _ in guns}
    return sum(by[p] for p in pairs)


def quarter_bill(b, role: str, fits) -> None:
    """Her quarter bill set against her default fit, or the armed trader's in the trader's file as
    Build-Ships.md §9.1 sets an unarmed default's: the trimmers, the wheel, the powder, the filling
    party, the priority, the small-arms men and the boarders."""
    guns = fits[0][2]
    if role == TRADER:
        b.quarter_bill(
            g.QUARTER_BILL_NOTE,
            [
                (
                    "forecastle",
                    1,
                    "The trimmers: a hand of each station for the lateens' and the main's sheets "
                    "and braces (JUDGEMENT, the merchant brig's share).",
                ),
                ("main_top", 1, None),
                ("afterguard", 1, None),
            ],
            1,
            0,
            "sail before guns",
            {
                "helm": "One man at the wheel (JUDGEMENT, the merchant brig's).",
                "powder": "The powder beyond the idlers: none; the cook and the carpenter pass it "
                "(JUDGEMENT).",
                "priority": "A merchantman's weapon is her heels: the sails before the guns "
                "(JUDGEMENT), the merchant brig's.",
            },
            small_arms=2,
            boarders=4,
            small_arms_note="Two men with the master's muskets from the cabin (JUDGEMENT: a "
            "trader's chest of arms), the merchant brig's.",
            boarders_note="Four of her hands: a trader does not board (JUDGEMENT, the merchant "
            "brig's share of her company).",
            filling=g.filling_party(guns),
        )
        return
    b.quarter_bill(
        g.QUARTER_BILL_NOTE,
        [
            (
                "forecastle",
                2,
                "The trimmers: the fore lateen's sheet and ourses, the main's braces and the "
                "mizen's sheet, two of each station (JUDGEMENT).",
            ),
            ("main_top", 2, None),
            ("afterguard", 2, None),
        ],
        2,
        2,
        "sail before guns",
        {
            "helm": "Two at the wheel (JUDGEMENT, a man-of-war's).",
            "powder": "Two of the waisters to pass the cartridges beyond the idlers (JUDGEMENT).",
            "priority": g.PRIORITY_NOTE,
        },
        small_arms=12,
        boarders=20,
        small_arms_note="Twelve of her soldiers with their muskets (JUDGEMENT; the rest at the "
        "guns and the braces).",
        boarders_note="Twenty of her seamen and soldiers with cutlass and pistol (JUDGEMENT).",
        filling=g.filling_party(guns),
    )


# ---------------------------------------------------------------------------
# Her descriptions (Pol-D §9), in her own files by SW-4's form
# ---------------------------------------------------------------------------

DESCRIPTIONS = {
    TRADER: [
        (
            "polacre",
            "a polacre",
            "a polacre, a Mediterranean trader, deep laden",
            "The tops make her out a polacre: three masts with no tops, the fore raked forward "
            "under a great lateen, the square sails on the main alone, a lateen on the mizen "
            "(Falconer, Steel, Lescallier: the rig named on sight); a pole mast's want of tops "
            "tells her from a ship or a barque at the distance where masts are told (JUDGEMENT on "
            "the words, Pol-D §9). 'Deep laden' the merchantman's look. Unarmed, her file's "
            "default; a merchant's role (Build-Ships.md §8.2).",
            g.UNARMED,
            ["merchant"],
        ),
        (
            "armed polacre",
            "a polacre",
            "a polacre, an armed trader, three ports a side",
            "At four miles a polacre, as the trader; within a mile and a half the glass makes "
            "out her guns run out in three ports a side (JUDGEMENT on the words, Pol-D §9). Her "
            "fit the armed trader; a merchant's and a privateer's roles (James's polacre-ship of "
            "six 6-pounders).",
            FIT_TRADER,
            ["merchant", "privateer"],
        ),
    ],
    WAR: [
        (
            "polacre of war",
            "a polacre",
            "a polacre of war, five ports a side and chase guns in her bow",
            "At four miles a polacre, as the trader; within a mile and a half the glass makes her "
            "out a King's, five ports a side with their guns and chase guns in her bow (JUDGEMENT "
            "on the words, Pol-D §9). Her fit her file's default, the San Josef's of 1800; a "
            "King's ship's and a cruiser's roles.",
            FIT_1800,
            ["kings-ship", "cruiser"],
        ),
    ],
}


# ---------------------------------------------------------------------------
# The generator's report and the hook
# ---------------------------------------------------------------------------


def section_area_to_rabbet(section) -> float:
    """Her midship section's area under the water and above the rabbet, both sides, m²."""
    rabbet = keel_z(X_GREATEST) + KEEL_DEPTH
    pts = sorted((z, hb) for z, hb in section)
    zs = sorted({rabbet, 0.0} | {z for z, _ in pts if rabbet < z < 0.0})
    line = [[z, hb] for z, hb in pts]
    return 2.0 * sum(
        (b - a) * (interp(line, a) + interp(line, b)) / 2.0
        for a, b in zip(zs, zs[1:], strict=False)
    )


def waterline_cw(rise: float = 0.0) -> float:
    """The coefficient of the file's waterline, `rise` under the laden trader's, from her own
    half-breadths on it, her ends at nothing."""
    z = -rise
    ends = (post_x_at(z), stem_x_at(z))
    pts = [(ends[0], 0.0), *((x, waterline_hb(x, z)) for x in STATIONS_X), (ends[1], 0.0)]
    area = 2.0 * sum(
        (b[0] - a[0]) * (a[1] + b[1]) / 2.0 for a, b in zip(pts, pts[1:], strict=False)
    )
    return area / ((ends[1] - ends[0]) * BREADTH)


def her_report(p: Particulars, rep: dict, role: str) -> str:
    """The generator's report: what her rules compute from her file's own keys, printed as her
    file is written and held by her tests (the lead's notes of 2026-10-29, item 2)."""
    w = FILES[role].removesuffix(".yaml")
    up = p.rise  # the file's water under the laden trader's: her heights above her own
    out = [f"{w}: {line}" for line in rep["hull"]]
    if up:
        terms = "; ".join(f"{k} {v:+.1f} t" for k, v in war_load().items())
        out.append(
            f"{w}: her load, no cargo (the owner's P-6): {terms}; "
            f"{p.hull['displacement_kg'] / 1000:.1f} t; she floats {up:.2f} m higher than the "
            "laden trader, her own lines read there: her draught "
            f"{p.hull['draught_m']:.2f} m, her deck {p.hull['deck_height_m']:.2f} m over her "
            f"water, her waterline {p.hull['length_waterline_m']:.2f} m."
        )
    area, cx = lateral_plane(p.lines)
    cm_h = section_area_to_rabbet(midship()) / (BREADTH * (-keel_z(X_GREATEST) - KEEL_DEPTH))
    out.append(
        f"{w}: her waterline's Cw {waterline_cw(up):.3f} (Chapman's pinks {CW}"
        + (f" at the laden trader's line, hers there {waterline_cw():.3f}" if up else "")
        + "); her midship "
        f"section's Cm to the rabbet {cm_h:.3f} ({CM}); her lateral plane {area:.1f} m², its "
        f"centroid x {cx:+.2f}; her burthen {BURTHEN_TONS:g} tons."
    )
    for name, mast in rep["masts"].items():
        eyes = ", ".join(f"{z + up:.2f}" for z in mast.eyes_z)
        out.append(
            f"{w}: the {name} mast at x {mast.x_deck:.2f} on the deck, raked {mast.rake_deg:+g} "
            f"degrees: heel {mast.heel_z + up:.2f}, eyes {eyes}, head {mast.head_z + up:.2f} m "
            "above her "
            "water."
        )
    for name in ("fore", "mizzen"):
        c = rep["cuts"][name]
        corners = ", ".join(f"({x:.2f}, {z + up:.2f})" for x, z in c["corners"])
        out.append(
            f"{w}: the {name} lateen {c['area']:.1f} m², its centre ({c['centre'][0]:.2f}, "
            f"{c['centre'][1] + up:.2f}), its car ({c['car'][0]:.2f}, {c['car'][1] + up:.2f}); "
            "tack, "
            f"throat, peak, clew above her water {corners}."
        )
    for sid, sq in rep["squares"].items():
        out.append(
            f"{w}: {sid} {sq['area']:.1f} m², {sq['depth']:.2f} m deep, its yard "
            f"{sq['yard_z'] + up:.2f} m above her water."
        )
    bs = rep["bowsprit"]
    out.append(
        f"{w}: the bowsprit {bs['whole']:.2f} m whole, {bs['inboard']:.2f} inboard of the stem's "
        f"fore face and {bs['outboard']:.2f} outboard, its end at ({bs['end'][0]:.2f}, "
        f"{bs['end'][1] + up:.2f}); the mizen sheet's boom's end at x {boom_end():.2f}."
    )
    for sid in (*HEADSAILS, "fore.storm_staysail"):
        h = rep["heads"][sid]
        stay = f" on a stay of {h['stay']:.2f} m" if "stay" in h else ""
        out.append(f"{w}: {sid} {h['area']:.1f} m²{stay}.")
    out += [f"{w}: {line}" for line in rep["rig"]]
    out.append(f"{w}: plain sail as filed {rep['plain']} m².")
    whole = sum(s["area_m2"] for s in rep["sails"].values() if s.get("bent", True))
    out.append(f"{w}: her working sail as filed, every bent sail, {whole} m².")
    for name, n in rep["bill"].items():
        out.append(f"{w}: the fit '{name}' wants {n} men at the beat, a crew to each pair.")
    return "\n".join(out)


def build(out_dir: str) -> None:
    """Write her two files to `out_dir`, `polacre.yaml` and `polacre-of-war.yaml`, through
    `write()`; the checks of Pol-D §2 raised before each is written."""
    for role in (TRADER, WAR):
        p = particulars(role)
        rep = write(out_dir, p, role)
        print(her_report(p, rep, role), file=sys.stderr)
