/* projection.js: the ship as a small 3D skeleton, and its orthographic projection.
 *
 * Pure functions, no DOM, so this file can be tested in Node or reused by a
 * later renderer. Two steps:
 *
 *   buildSkeleton(graph, snapshot) -> skeleton
 *       From the ship graph (/api/ship: spars, sails, lines, hull) and the
 *       current snapshot (brace angles, sheet angles, sail states, reefs,
 *       apparent wind) build figures in SHIP COORDINATES: x forward, y to
 *       starboard, z up from the waterline, metres. Every figure carries the
 *       id and class of the part it stands for; nothing is drawn that is
 *       not a part or a hull dimension.
 *
 *   project(skeleton, facing, heel) -> scene
 *       Heel the skeleton about the waterline, then project it
 *       orthographically for a viewer at bearing `facing` from the ship
 *       (radians clockwise from the bow: 0 ahead, pi/2 on the starboard
 *       beam, pi astern, 3pi/2 on the larboard beam). Screen x is to the
 *       right, screen y is DOWN (SVG), the sea line is y = 0. Figures come
 *       back sorted far to near for painter's drawing.
 *
 * Conventions the skeleton relies on (from the ship files, spec section 6):
 *   spar.height_m   above the deck at midships; for a bowsprit-family spar,
 *                   the height of its outer end
 *   spar.x_m        root spars only; a child spar stands at its parent's x, but
 *                   a yard under the bowsprit or the jib-boom at its own (package 75)
 *   brace_angle     radians from square, positive = starboard yardarm forward
 *   sheet_angle     radians from the centreline, unsigned; the sail lies to lee
 *   heel            radians, positive = heeled to starboard
 *
 * Package 37n (the owner's note 6 of 2026-10-09): a square sail is cut as its ship file's
 * notes say it was worked, between its yard and the yardarms below (CLEW_SPREAD,
 * HEAD_SPREAD, `squareCut`), and a yard stands at its hoist: lowered on the cap while its
 * sail is not set, down with each reef, halfway while the halyards are worked, on the
 * lower cap with a struck topmast housed beside the lower mast head (YARD_ON_CAP_M,
 * HOUSED_ABOVE_CAP_M, STEP_HOIST). The frame stays the ship file's rig at its hoists.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("./oars.js"));
  else root.Projection = factory(root.Oars);
})(typeof self !== "undefined" ? self : this, function (Oars) {
  "use strict";

  // Drawing constants: judgements that stand in for data the files do not carry.
  var GAFF_PEAK_ANGLE = (35 * Math.PI) / 180; // a gaff peaks about this much above the horizontal
  var LOOSE_FOOT_HEIGHT_M = 1.5; // foot of a loose-footed gaff sail above the deck
  // A boom on a hull drawn from her profile is topped up by its lifts this much above the level,
  // to clear her taffrail (judgement, the owner's of 2026-11-05: "a couple of degrees more vertical
  // to properly clear the stern"); its trim by the lifts waits for the handling of the sails
  var BOOM_STEEVE = (3 * Math.PI) / 180;
  var JIB_LUFF_FRACTION = 0.7; // a jib's head stops this far up its stay
  var JIB_TACK_FRACTION = 0.04; // and its tack this far up from the stay's foot (`stemTackFraction` on a drawn stem head)
  var BELLY = 0.12; // belly of a drawing sail, as a fraction of its shorter side
  var FOOT_SAG = 0.06; // sag of a square sail's foot, fraction of its depth
  var IN_GEAR_DEPTH = 0.35; // a sail in the gear hangs this fraction of its depth
  var DOUBLING = 0.12; // an upper mast overlaps the one below by this fraction of its height
  var MAST_CLASSES = { mast: 1, topmast: 1, topgallant_mast: 1, royal_mast: 1 };
  var HEAD_CLASSES = { bowsprit: 1, jib_boom: 1, flying_jib_boom: 1 };
  var YARD_CLASSES = { yard: 1, lug_yard: 1, lateen_yard: 1 };
  var FURLED_ISH = { furled: 1, sent_down: 1 }; // sent_down: a flying sail stowed (package 57)
  var GATHERED = { in_the_gear: 1, loosed: 1 };
  // States in which a sail draws and bellies: set, and goose-winged (half of it set).
  var DRAWING = { set: 1, goose_winged: 1 };
  // Spars that swing about a pivot (a yard about its slings, a gaff or boom about the mast):
  // the fixed frame reaches as far as they can swing (spec M3 §9 item 14).
  var SWINGING = { yard: 1, lug_yard: 1, lateen_yard: 1, gaff: 1, boom: 1, sprit: 1, studdingsail_boom: 1 };
  // Sails at the same depth along the view axis are drawn in this order, nearest last (spec
  // M0-M2 §12 item 9, judgement): staysails and jibs in the centreline plane, then the gaff
  // sails, then the square sails whose belly stands out from their yards, then the studding
  // sails outside them.
  var SAIL_CLASS_RANK = { jibheaded: 0, gaff: 1, sprit: 1, lateen: 2, lug: 2, square: 3, studding: 4 };
  var WATER_SAIL_FOOT_M = 0.5; // a save-all or water sail comes down to this height off the water (the ship files)
  var UNDER_BOOM_HEAD = 0.6; // and its head spreads along this much of its boom's outer end (the ship files)
  var CURVE_SAMPLES = 6; // points per curved edge when a sail is cut in two at a mast
  // A stay with no run to another spar (the frigate's storm mizzen's, "hooked under the after
  // trestle-tree, and set up on deck", Luce 1884 ch. X; "a horse, abaft and parallel to the
  // mizen-mast", Steel 1794): it hangs parallel to its mast, this far abaft it (judgement:
  // the after end of the trestle-trees), and the sail on it is placed from the ship file.
  var STAY_ABAFT_M = 0.6;
  // Package 37n: a square sail as its file has it (the owner's note 6 of 2026-10-09: the
  // cutter's square sail drawn too short). The ship files' sails are worked by
  // tools/gen_ships.py on one rule, which their notes state ("between its yard and the
  // yardarms below (head 0.82 of the yard)"): the clews spread to nine-tenths of the yard
  // below, and the head is what the area leaves over the depth between the two yards; a
  // sail with no yard below it (a course, the cutter's square sail) is as broad as
  // nine-tenths of its own yard, head and foot, and as deep as its area over that. The
  // viewer drew every square sail the whole yard broad and its area over the whole yard
  // deep: a tenth too shallow for a course, and a topgallant or royal too deep by a sixth.
  var CLEW_SPREAD = 0.9; // the clews at nine-tenths of the yard below (gen_ships.py)
  var HEAD_SPREAD = 0.9; // a sail with no yard below: head and foot nine-tenths of its yard
  // Package 37n: a yard at its hoist (the owner's note 6). A yard that hoists (one on an
  // upper mast with a halyard, its square sail bent) stands at the ship file's height while
  // its sail is set, comes down with each reef by the depth the reef takes out of the sail,
  // and is lowered on the cap of the mast below while the sail is not set ("sheeted home and
  // not hoisted", loosed, in the gear, furled); a step of hoisting or settling the halyards
  // in hand draws it halfway, the work in its stages (docs/design/Presentation.md). Struck
  // topmasts (strike_topmasts.yaml: "topsail yards lowered on the caps") are housed, the
  // topmast's head just above the lower cap and its yard on that cap; a yard or a mast sent
  // down on deck is not drawn, as before. A yard on a lower mast does not move: the lower
  // yards hang in their slings, and the cutter's square-sail yard, which the file crosses
  // "as a yard the engine can hoist and brace", is the yard her topsail sheets to.
  var YARD_ON_CAP_M = 0.3; // a lowered yard's slings above the cap it rests on (judgement)
  var HOUSED_ABOVE_CAP_M = 0.6; // a housed topmast's head above the lower cap: its own cap's depth (judgement)
  var HOISTED_STATES = { set: 1, goose_winged: 1, blown_out: 1, wrecked: 1 };
  // the steps of the square sail's evolutions that move its yard (data/evolutions/*_square.yaml):
  // hoisting or settling the halyards, halfway; reefing or shaking out, down on the cap
  // and a pole's upper yard let go and lowered onto the yard below as its sail is clewed up there
  // (package 90, V2: take_in_pole.yaml's and furl_pole.yaml's step), halfway
  var STEP_HOIST = { hoist: 0.5, settle_halyards: 0.5, clew_down: 0.5, reef: 0, shake_out: 0, lower_and_clew_up: 0.5 };
  // Package 57 (the owner's notes 4 and 5 of the Éclair's first cruise; the lead's finding
  // of 18:29). A square yard is slung before its mast, the sail hanging before the yard, so
  // that from ahead the sail hides the mast and from astern the mast hides the sail: the
  // yard's slings stand this fraction of the beam before the mast (judgement: the mast's
  // half-diameter and the yard's, about a twentieth of the beam). A lug lies on the lee side
  // of its mast, slung a third of its yard from the fore end with two thirds of the sail
  // abaft the mast (Forfait 1788 pp. 5 to 6; Steel 1794, LUGGER), the whole cut swung about
  // its slings by the sheet's angle: the slings this fraction of the beam to leeward of the
  // mast (judgement: the mast's half-diameter). A lug lowered, or a sail set flying and sent
  // down, lies on deck with its yard, this high above the deck (judgement).
  var YARD_BEFORE_MAST_OF_BEAM = 0.05;
  var LUG_LEE_OF_MAST_OF_BEAM = 0.03;
  var ON_DECK_M = 0.6;
  // A lateen yard's foot swung out over her rail (`overTheRail`) clears it by this much, metres, and
  // begins to lift this far short of it, as a share of the way out to it from the yard's slings
  // (judgement: a yard's own thickness, and 1.3 m within it on the xebecs' mizen); its sail's luff
  // is taken up at the tack by no more than this share, so that its corner never closes on itself
  var OVER_RAIL_M = 0.2;
  var LIFTS_FROM = 0.5;
  var LUFF_TAKEN_UP = 0.6;
  // A bowsprit her head sails are tacked along (`throughStem`): how far off its line a tack or its
  // filed end may stand and still be on it, and how far under her stem head it must leave her stem
  // to be drawn there and not from the stem head (judgement: the polacres' leaves it 1.5 m under;
  // the liners', whose tacks run so too, within 0.1 m of it, and stand as they stood)
  var ON_SPRIT_M = 0.05;
  var UNDER_STEM_HEAD_M = 0.5;
  // A lateen yard with no cut slopes up toward its after end this much (radians; judgement, the
  // figure the viewer always gave one). Package 90 (V1) makes a whole lateen's cut from it where
  // its file gives none (`lateenCorners`).
  var LATEEN_TILT = 0.8;
  // Package 75 (B5.3; docs/design/Design-ShipsEngineExtensions.md §6.2). A yard under the
  // bowsprit or the jib-boom (the spritsail yard, the sprit-topsail yard) stands at its own
  // station, where its file has it. Its braces lead to the fore stay and up to the fore top,
  // drawn to the fore mast's head less a metre; the spritsail's sheets lead aft along the side
  // to a sheave abaft the foremost fore shroud (Lavery I30), drawn to the side (`sideEnd`) this
  // far abaft the fore mast (judgement).
  var SPRIT_SHEET_ABAFT_M = 1.0;
  var FORE_TOP_BELOW_HEAD_M = 1.0;
  // Package 75 (B5.4; docs/design/Design-ShipsEngineExtensions.md §6.3, §5.9 with the lead's ruling
  // on the bilander's §17 lead item 4). A settee's one sheet leads to a block on the deck a fathom
  // abaft where its clew stands with the sail at its floor, and abreast of it: the block the trim
  // gives a settee's cut (freesail/evolutions/trim.py, the lug's floor of 8 degrees and
  // LOOSE_FOOTED_LEAD_AFT_M), here from the clew as the drawing swings the cut about its slings.
  // Drawn on the deck, not at the taffrail on the centreline (Ext §6.3 as designed; the lead's
  // ruling departs from it).
  var SETTEE_SHEET_FLOOR = (8 * Math.PI) / 180;
  var SETTEE_LEAD_AFT_M = 1.8288;
  // A settee's derrick (the martinet, Lescallier 1791 p. 390) holds its yard's after part, drawn
  // from this share of the way from the slings to the peak, as the mizen yard's (Steel 1794 vol. I
  // p. 207: the derrick between the slings and the peak; judgement)
  var SETTEE_DERRICK_ALONG = 2 / 3;
  // Package 75 (B5.1; docs/design/Build-Ships.md §6): a hull whose file gives a profile
  // (`hull.profile`, §5.1: x forward of midships, z above her waterline) is drawn from it, as
  // herself. Each side is drawn in strips, one polygon between each two neighbouring stations,
  // so that the views ahead and astern are filled (one polygon a side left about 40% of the
  // hull unfilled dead ahead, measured in the hull design's scratch); the seams are not drawn,
  // and an outline strokes the rail, the stem, the low edge and the stern. The stations are the
  // rail's and the half-breadths' x's with a grid of sixteen between the taffrail and the stem
  // head, and the points where the stern's and the stem's lines come up out of the cut.
  var CUT_Z_M = -0.8; // the side's low edge, below the water (today's cut, judgement)
  var CUT_SHARE = 0.92; // of the water's half-breadth there, without a midship section (today's)
  var STATION_GRID = 16;
  var DECK_SHARE = 0.95; // a deck at this share of the rail's half-breadth: inside the bulwark (judgement)
  // A deck lies inside the side, but a strip of the side near the ends is tall, and its middle
  // can sort behind a deck it hides (the 64's counter seen on the quarter, by 3 cm, measured):
  // each deck strip is sorted this much farther than its middle (judgement); a lower mast's foot,
  // standing on one, sorts nearer than it (package 90, nudge 97: `buildSkeleton`, `sortDepth`).
  var DECK_BEHIND_M = 0.5;
  var EYE_ABOVE_DECK_M = 1.65, CLEAR_OF_MAST_M = 1.5; // the view from her deck (judgement)
  var FOOT_ON_DECK_M = 0.05; // a mast's foot within this of a deck strip's height stands on it
  var FOOT_CLEAR_M = 0.01; // and sorts at least this much nearer than it (judgement)
  // Each deck's strake of ports drawn as a band, from the sill up the port's depth: optional,
  // kept only if the owner's screenshot check keeps it (§6). No port is drawn: they are 81's.
  var PORT_BANDS = true;
  // package 90 (nudge 97): a band's end follows the drawn side to within this, split in two at most
  // BAND_SPLITS times between two heights its stations give (`bandOn`; judgement, the test's 2 mm
  // halved)
  var BAND_ON_SIDE_M = 0.001;
  var BAND_SPLITS = 10;
  var STEP_M = 1e-10; // a step of the side: its two corners this close in height, or closer
  // Package 75 (B5.6; Build-Ships.md §6, the form's drawing): where the graph serves the hull as
  // drawn (`hull.stations`, freesail/ship/form.py's rule), the strips stand on those stations and
  // go down to the drawn depth D(x) = max(0.8 m, the water's half-breadth there x tan 20 deg), no
  // deeper than the hull: so no cut edge rises out of the water below 20 degrees of heel (the
  // flat cut does at 8.5 degrees on the frigate, measured in the hull design's scratch).
  var UNDERWATER_HEEL_DEG = 20; // judgement
  // The hull below the waterline, drawn as the owner chooses on the sheets (§19.1 item 16):
  // "hidden" by the sea, as in life, so that only what heel lifts out of it shows (proposed);
  // "faint", seen through the sea; or "solid", a band as the hull was drawn before. `project`
  // takes another in its options; a hull with no profile is drawn as before whatever it says.
  var UNDERWATER = "hidden";
  var UNDERWATER_WAYS = { hidden: 1, faint: 1, solid: 1 };
  // A quarter gallery is a plain box on each quarter (§5.0 principle 9), standing out from the
  // side by this much (judgement: about 2 ft 6 in; no source the files hold gives it).
  var GALLERY_OUT_M = 0.75;
  // A stern light is a plain dark mark in its bay, this share of the bay's breadth across the
  // band (judgement: the rest are the pilasters and mullions between). No opening is drawn.
  var LIGHT_SHARE = 0.6;
  // The plain shape on the knee of the head (`form.head`), at its top: a figure this share of the
  // head's height above the water tall and half that deep, a scroll a third of it across, a
  // billet half of it tall and a quarter deep (judgement; carving is later work).
  var FIGURE_SHARE = 0.3;
  // The knee of the head has breadth, its half-siding this much each side of the middle line
  // (judgement: about a 64's stem's, unread), so that seen ahead or astern it is a strip, not a
  // hairline; the figure on it stands as broad as it is deep, a scroll or a billet as the knee.
  var HEAD_SIDING_M = 0.2;
  // Where a deck ends with another running on under it, a bulkhead closes the space between
  // them (`deckEndFigures`): not within this of the rail's ends, and only where the deck below
  // runs on this far each way (judgement), its face drawn through this many heights of the side.
  var DECK_END_CLEAR_M = 0.5;
  var DECK_END_LEVELS = 6;
  // A served station's lowest point lies on the stern's or the stem's line within this (the
  // stations are served to the millimetre).
  var ON_LINE_M = 0.002;
  var ROUND_UP_SAMPLES = 8; // points along each half of a transom's rounded foot
  // Package 75, the viewer step for the rig's lines (the lead's ruling of 2026-10-31): a rail that
  // ends in a step this short fore and aft (the cutter's 1 cm, the smack's) stops under a stem head
  // standing above it, its last point that box's top (`railAtStem`).
  var RAIL_STEP_M = 0.05;
  // The same ruling: a head sail's tack on a stay landing on the stem head stands this far over the
  // highest of the drawn side its foot runs above (`stemTackFraction`; judgement, a hair, so that
  // the foot's line is not stroked along the rail's).
  var STEM_TACK_CLEAR_M = 0.02;

  // -- vectors ----------------------------------------------------------------

  function v(x, y, z) {
    return [x, y, z];
  }
  function add(a, b) {
    return [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  }
  function sub(a, b) {
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  }
  function mul(a, k) {
    return [a[0] * k, a[1] * k, a[2] * k];
  }
  function lerp(a, b, t) {
    return add(a, mul(sub(b, a), t));
  }
  function dot(a, b) {
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  }
  function len(a) {
    return Math.sqrt(dot(a, a));
  }
  function norm(a) {
    var l = len(a);
    return l > 1e-9 ? mul(a, 1 / l) : [0, 0, 0];
  }
  function cross(a, b) {
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  }

  // -- the skeleton ------------------------------------------------------------

  function indexBy(list, key) {
    var out = {};
    (list || []).forEach(function (item) {
      out[item[key]] = item;
    });
    return out;
  }

  function sideSign(side) {
    return side === "larboard" ? -1 : 1;
  }

  /** The horizontal direction a fore-and-aft sail's foot lies along: aft, swung
   *  to the lee side by the sheet angle. tack is "starboard" or "larboard". */
  function sheetDirection(sheetAngle, tack) {
    var lee = tack === "larboard" ? 1 : -1; // wind on the larboard side: sail to starboard
    var g = Math.abs(sheetAngle || 0);
    return [-Math.cos(g), lee * Math.sin(g), 0];
  }

  /** The direction the air moves, in ship coordinates, from the apparent wind angle
   *  (positive on the starboard bow). */
  function windVector(apparentAngle) {
    var a = apparentAngle || 0;
    return [-Math.cos(a), -Math.sin(a), 0];
  }

  /** Where a sail's belly goes: along its normal, away from the wind. */
  function bellyDirection(normal, wind) {
    var n = norm(normal);
    var s = dot(n, wind);
    if (Math.abs(s) < 1e-6) return [0, 0, 0];
    return mul(n, s > 0 ? 1 : -1);
  }

  /** A goose-winged sail's four corners in the square sail's order (larboard yardarm,
   *  starboard yardarm, starboard clew, larboard clew), so a sheet finds its clew: the
   *  weather clew sheeted home `down` below its yardarm, the lee clew hauled up to its
   *  yardarm. `yard` has the skeleton's `a` (larboard arm) and `b` (starboard arm); `tack`
   *  is the side the wind is on. */
  function gooseWingCorners(yard, down, tack) {
    return gooseWingOf([yard.a, yard.b, add(yard.b, down), add(yard.a, down)], tack);
  }

  /** The same from a square sail's own corners [larboard head, starboard head, starboard
   *  clew, larboard clew] (package 37n: the head inside the yardarms, the clews at the yard
   *  below's): the lee clew hauled up to the lee end of the head. */
  function gooseWingOf(c, tack) {
    if (tack === "larboard") return [c[0], c[1], c[1], c[3]];
    return [c[0], c[1], c[2], c[0]];
  }

  /** The triangle of a goose-winged sail from its corners: [lee yardarm, weather
   *  yardarm, weather clew]. */
  function gooseWingTriangle(corners, tack) {
    return tack === "larboard" ? [corners[1], corners[0], corners[3]] : [corners[0], corners[1], corners[2]];
  }

  function gooseWingCentre(corners, tack) {
    var t = gooseWingTriangle(corners, tack);
    return mul(add(add(t[0], t[1]), t[2]), 1 / 3);
  }

  function centroid(points) {
    var s = [0, 0, 0];
    points.forEach(function (p) {
      s = add(s, p);
    });
    return points.length ? mul(s, 1 / points.length) : s;
  }

  /** The points of a path ([[P], [C, P], ...]) as a polyline, each quadratic edge
   *  sampled at CURVE_SAMPLES points. */
  function flattenPath(path) {
    var out = [path[0][0]];
    var prev = path[0][0];
    for (var i = 1; i < path.length; i++) {
      var seg = path[i];
      if (seg.length === 2) {
        for (var k = 1; k <= CURVE_SAMPLES; k++) {
          var t = k / CURVE_SAMPLES;
          var a = lerp(prev, seg[0], t), b = lerp(seg[0], seg[1], t);
          out.push(lerp(a, b, t));
        }
        prev = seg[1];
      } else {
        out.push(seg[0]);
        prev = seg[0];
      }
    }
    return out;
  }

  /** Cut a closed polygon (3D points) by the plane x = x0: [the part forward of it,
   *  the part abaft it] (Sutherland-Hodgman against each half-space). */
  function splitAtX(points, x0) {
    function clip(keep) {
      var out = [];
      for (var i = 0; i < points.length; i++) {
        var p = points[i], q = points[(i + 1) % points.length];
        var pin = keep(p[0]), qin = keep(q[0]);
        if (pin) out.push(p);
        if (pin !== qin) {
          var t = (x0 - p[0]) / (q[0] - p[0]);
          out.push(lerp(p, q, t));
        }
      }
      return out;
    }
    return [
      clip(function (x) {
        return x >= x0;
      }),
      clip(function (x) {
        return x < x0;
      }),
    ];
  }

  /** Package 90 (nudge 93, the launch's lug): cut a closed path ([[P], [C, P] or [P], ...]) by the
   *  plane x = x0 as `splitAtX` cuts a polygon, keeping its curves: [the part forward of it, the
   *  part abaft it], each a path ending where it began, its cut a straight edge. Each quadratic
   *  edge is split where it crosses the plane (de Casteljau) and its pieces kept, curved, on their
   *  sides. The cut was made on the outline sampled at CURVE_SAMPLES points an edge, so a sail cut
   *  at its mast drew each curved edge as six straight ones cornered between them: seen from the
   *  quarter, a lug's luff lying along its mast showed its corners against it as a kink. */
  function splitPathAtX(path, x0) {
    var edges = []; // [from, control or null, to], each wholly on one side of the plane
    function onPlane(p) {
      return [x0, p[1], p[2]];
    }
    function line(p, q) {
      if ((p[0] - x0) * (q[0] - x0) < 0) {
        var m = onPlane(lerp(p, q, (x0 - p[0]) / (q[0] - p[0])));
        edges.push([p, null, m], [m, null, q]);
      } else edges.push([p, null, q]);
    }
    function curve(p, c, q) {
      // x(t) = p + 2t(c - p) + t^2 (p - 2c + q) = x0, for 0 < t < 1
      var A = p[0] - 2 * c[0] + q[0], B = 2 * (c[0] - p[0]), C = p[0] - x0;
      var ts = [];
      if (Math.abs(A) < 1e-12) {
        if (Math.abs(B) > 1e-12) ts.push(-C / B);
      } else if (B * B - 4 * A * C > 0) {
        var r = Math.sqrt(B * B - 4 * A * C);
        ts.push((-B - r) / (2 * A), (-B + r) / (2 * A));
      }
      ts = ts
        .filter(function (t) {
          return t > 1e-9 && t < 1 - 1e-9;
        })
        .sort(function (a, b) {
          return a - b;
        });
      var from = p, ctrl = c, done = 0;
      ts.forEach(function (t) {
        var u = (t - done) / (1 - done); // along what is left of the edge
        var a = lerp(from, ctrl, u), b = lerp(ctrl, q, u), m = onPlane(lerp(a, b, u));
        edges.push([from, a, m]);
        from = m;
        ctrl = b;
        done = t;
      });
      edges.push([from, ctrl, q]);
    }
    var prev = path[0][0];
    for (var i = 1; i < path.length; i++) {
      var seg = path[i], to = seg[seg.length - 1];
      if (seg.length === 2) curve(prev, seg[0], to);
      else line(prev, to);
      prev = to;
    }
    if (len(sub(prev, path[0][0])) > 1e-9) line(prev, path[0][0]);
    function part(keep) {
      var out = [], pen = null;
      edges.forEach(function (e) {
        var mid = e[1] ? add(mul(add(e[0], e[2]), 0.25), mul(e[1], 0.5)) : lerp(e[0], e[2], 0.5);
        if (!keep(mid[0])) return;
        if (pen === null || len(sub(pen, e[0])) > 1e-9) out.push([e[0]]); // along the cut
        out.push(e[1] ? [e[1], e[2]] : [e[2]]);
        pen = e[2];
      });
      if (out.length && len(sub(pen, out[0][0])) > 1e-9) out.push([out[0][0]]); // back along the cut
      return out;
    }
    return [
      part(function (x) {
        return x >= x0;
      }),
      part(function (x) {
        return x < x0;
      }),
    ];
  }

  /** Package 90 (the owner's note T-v2 of 2026-11-28, "a pinched section" at a lateen's forward
   *  end): the control point of one edge of a sail, from `p` to `q`, bellied by `belly`, the
   *  sail's own belly (BELLY of `ref`, the length it is reckoned by, twice over: a quadratic peaks
   *  halfway to its control), but never more than BELLY of the edge's own length. The belly was
   *  reckoned once for the whole sail and laid on every edge whatever its length, so a short edge
   *  bellied into a thin tongue: a whole lateen's luff at its car, 0.30 m long, 2.56 m out on the
   *  tartane's great lateen; a settee's, a lug's. An edge at least `ref` long is as it was. */
  function edgeControl(p, q, belly, ref) {
    var L = len(sub(q, p));
    var k = ref > L ? L / ref : 1;
    return add(lerp(p, q, 0.5), mul(belly, k));
  }

  /** Package 90 (nudge 93): the sag of a drawing sail's foot from C to D, straight down, by the
   *  rule the belly is laid by (`edgeControl`): FOOT_SAG of the sail's depth, twice over, but
   *  never more than FOOT_SAG of the foot's own length. A ringtail's foot has no length, its clew
   *  and tack at one point; by the depth alone it hung a spike straight down from its clew once the
   *  foot's belly was laid by its own length, 0.80 m on the corvette's to 1.12 m on the
   *  schooners'. */
  function footSag(C, D, depth) {
    return v(0, 0, -2 * FOOT_SAG * Math.min(depth, len(sub(D, C))));
  }

  /**
   * Build the skeleton. `graph` is /api/ship; `snapshot` is /api/state (may be
   * null for a static drawing: then brace angles and states come from the graph).
   */
  function buildSkeleton(graph, snapshot, options) {
    var hull = graph.hull;
    var deck = hull.deck_height_m || 1.5;
    var profile = drawnProfile(hull); // package 75: her side, decks and stem, where the file gives them
    var snapSpars = indexBy(snapshot && snapshot.spars, "id");
    var snapSails = indexBy(snapshot && snapshot.sails, "id");
    var snapLines = indexBy(snapshot && snapshot.lines, "id");
    var tack = (snapshot && snapshot.ship && snapshot.ship.tack) || "starboard";
    var wind = windVector(snapshot && snapshot.wind ? snapshot.wind.apparent_angle : Math.PI);
    var busy = {};
    var stepOn = {}; // the step in hand on each subject (package 37n: a yard's hoist)
    ((snapshot && snapshot.evolutions_in_progress) || []).forEach(function (e) {
      if (e.waiting) return;
      busy[e.subject] = e.id;
      if (e.step) stepOn[e.subject] = e.step;
    });

    var sailsBySpar = {}; // spar id -> sails with a role on it
    graph.sails.forEach(function (s) {
      Object.keys(s.roles || {}).forEach(function (role) {
        var target = s.roles[role];
        (sailsBySpar[target] = sailsBySpar[target] || []).push(s);
      });
    });
    var sparSpecs = indexBy(graph.spars, "id");
    var sailSpecs = indexBy(graph.sails, "id");

    function sparState(id) {
      var s = snapSpars[id];
      return s ? s.state : "sound";
    }
    function braceAngle(spec) {
      var s = snapSpars[spec.id];
      return s ? s.brace_angle : spec.brace_angle || 0;
    }
    function sailDyn(spec) {
      var s = snapSails[spec.id] || {};
      return {
        state: s.state || spec.state || "furled",
        reefs: s.reefs != null ? s.reefs : spec.reefs || 0,
        sheet_angle: s.sheet_angle != null ? s.sheet_angle : spec.sheet_angle || 0,
        backed: !!s.backed,
        lug_side: s.lug_side != null ? s.lug_side : spec.lug_side || null,
        // package 75 (B5.4; Ext §6.4): a settee's yard lowered on deck to be dipped, served only
        // while it is
        yard_lowered: !!s.yard_lowered,
        // package 98, step 3: a settee's sheet held over to windward, served only while it is
        sheet_side: s.sheet_side || null,
        // package 90 (V3's hash; the lead's nudge 88, item 2): a whole lateen's yard peaked up and
        // its car passed round its mast, served only while its change is in hand, by itself or in
        // a tack, a wear, a fill away, a box-haul or a box off (V1 read the shift by itself from
        // the evolutions in hand, `change_lateen` in its gear, and drew no other)
        shifting: !!s.shifting,
      };
    }
    var beamM = hull.beam_m || 8;
    var yardBefore = YARD_BEFORE_MAST_OF_BEAM * beamM;
    var lugLee = LUG_LEE_OF_MAST_OF_BEAM * beamM;
    /** Package 90 (the owner's notes T-v4 and T-v4b of 2026-12-05: on the good hand the great
     *  lateen "pinch[es] towards the mast at the center", where the mizen "appears correctly on
     *  both tacks", and the bouffette stays "filled on the incorrect tack, rather than pressing
     *  against the mast"). Whether a whole lateen is on the good hand (`lateenCut`): its yard to
     *  leeward of its mast (`ss`, +1 starboard), its cloth there too (`sw`), and not held aback. A
     *  lug's and a settee's cut swings on the good hand about its mast's raked line (`lugCut`,
     *  V-l), and their clews are not held out: they lie abaft their slings and go out with their
     *  sheets. */
    function clearOfMast(ss, sw, backed) {
      var lee = tack === "starboard" ? -1 : 1;
      return !backed && ss === lee && sw === lee;
    }
    /** A sail set flying and stowed (package 57): sent down on deck with its yard. */
    function sentDownFlying(spec) {
      // the game says `sent_down` for a flying sail stowed (the owner's finding of 2026-10-18:
      // the lugger's topsails drawn at the masthead while sent down), `furled` for a bent one
      var st = sailDyn(spec).state;
      return !!(spec && spec.flying) && (st === "sent_down" || st === "furled");
    }
    /** The sail whose yard this is, if any. */
    function sailOnYard(yardId) {
      var on = (sailsBySpar[yardId] || []).filter(function (s) {
        return (s.roles || {}).yard === yardId;
      });
      var bent = on.filter(function (s) {
        return sailDyn(s).state !== "unbent";
      });
      return bent[0] || on[0] || null;
    }
    /** Whether a yard is crossed only for flying sails (package 57: sent up with its sail and
     *  struck with it): the tartane's tréou's, the royals'. A sail over such a yard was cut for
     *  her plain sail, with no yard below it (`squareCut`, T-v5). */
    function crossedForFlying(yardId) {
      var list = (sailsBySpar[yardId] || []).filter(function (s) {
        return (s.roles || {}).yard === yardId;
      });
      return list.length > 0 && list.every(function (s) {
        return !!s.flying;
      });
    }
    /** Whether a yard is on deck with its flying sail sent down (package 57). */
    function yardOnDeck(yardId) {
      var list = (sailsBySpar[yardId] || []).filter(function (s) {
        return (s.roles || {}).yard === yardId;
      });
      return list.length > 0 && list.every(sentDownFlying);
    }
    /** The side a lug lies on, +1 starboard: its own (package 43b), its lower lug's for a lug
     *  topsail (package 57), else the lee side of the tack. */
    function lugSideSign(spec) {
      var host = spec.sheeted_to ? sailSpecs[spec.sheeted_to] : null;
      var side = host ? sailDyn(host).lug_side : spec.dipping ? sailDyn(spec).lug_side : null;
      // a standing lug (the mizen, the taille-vent) is not dipped: its sheet holds it to
      // leeward of the tack it is on, whichever side of the mast its yard hangs
      if (!side) side = tack === "starboard" ? "larboard" : "starboard";
      return sideSign(side);
    }
    /** Whether a lug is hoisted (set, or drawn as set: blown out, wrecked, goose-winged). A
     *  settee's yard (package 75, B5.4; Ext §6.3) stays aloft to set, take in and furl its sail,
     *  and is on deck only while the engine has it lowered to be dipped (`yard_lowered`). */
    function lugHoisted(spec) {
      if (spec.settee) return !sailDyn(spec).yard_lowered;
      var st = sailDyn(spec).state;
      return st === "set" || st === "goose_winged" || st === "blown_out" || st === "wrecked";
    }
    /** A lug cut from its file (package 57): its corners [tack, throat, peak, clew] in the
     *  fore-and-aft plane, swung about its slings (a third along the yard from the throat;
     *  a lug topsail about its lower lug's, to whose peak its clew is sheeted) by the
     *  sheet's angle to the side it lies on, two thirds of it abaft the mast, the slings on
     *  the lee side of the mast; lowered, along the deck. `mastAt(id)` places a mast.
     *  A settee (package 75, B5.4; Ext §6.3): its slings on the side its yard hangs
     *  (`lug_side`), the cloth swung to the lee of the tack, where its one sheet lies it
     *  wherever the yard hangs unless that sheet is held over to windward
     *  (freesail/evolutions/trim.py's `read_sheet`; Ext §5.5 step 3): with the yard on the
     *  weather side, after she is through the wind and until it is dipped, the sail lies
     *  against the mast. Held over (hung in stays, Ext §5.5 step 2, or hauled to windward by
     *  order) it is drawn on the side its sheet holds it (`sheet_side`, package 98, step 3).
     *  And its sheet's block (`block`, SETTEE_SHEET_FLOOR), on the lee side wherever the sheet
     *  holds the cloth. Package 90 (V-l, the owner's ruling of 2026-12-05): swung about its
     *  slings' upright, the cloth below them swung to windward through a raked mast, which
     *  stands forward of that upright there (on the good hand at 0.56 rad the lugger's main and
     *  mizen lugs 0.04 and 0.65 m to windward of their masts' lines, at 5aac478). On the good
     *  hand (`clearOfMast`, its pivot's) the cut swings whole about its pivot mast's raked line
     *  through its slings, as a whole lateen's does (`lateenCut`); about an upright mast the two
     *  swings are one. A lug topsail swings with its lower lug, its clew at that lug's peak; a
     *  settee's block stands by its clew on that swing. Returns {pts, pivotMast, along, normal,
     *  onDeck, block}, or null with no cut. */
    function lugCut(spec, mastAt) {
      if (!spec || !spec.corners_m || spec.corners_m.length !== 4) return null;
      var host = spec.sheeted_to ? sailSpecs[spec.sheeted_to] : null;
      var pivot = host && host.corners_m ? host : spec;
      var pc = pivot.corners_m;
      var sx = pc[1][0] + (pc[2][0] - pc[1][0]) / 3;
      var sz = pc[1][1] + (pc[2][1] - pc[1][1]) / 3;
      var M = mastAt((pivot.roles || {}).mast);
      var shift = M && M.xAt ? M.xAt(deck + sz) - sx : 0;
      var down = !lugHoisted(spec) || (host && !lugHoisted(host));
      var a = sailDyn(host || spec).sheet_angle || 0;
      var ss = lugSideSign(spec);
      // the side the cloth swings to: a settee's to the lee of the tack, or where its sheet is
      // held over to windward (`sheet_side`, served while it is: package 98, step 3)
      var held = spec.settee ? sailDyn(spec).sheet_side : null;
      var sw = spec.settee ? (held ? (held === "starboard" ? 1 : -1) : tack === "starboard" ? -1 : 1) : ss;
      var ca = Math.cos(a), sa = Math.sin(a);
      var mx = sx + shift;
      var run = M && M.xAt ? M.xAt(deck + sz + 1) - mx : 0;
      var axis = norm(v(run, 0, 1));
      // the good hand on a raked mast: about its pivot mast's raked line through its slings (V-l);
      // about an upright one the two swings are one, and the upright's is kept to the last digit
      var clear = !down && run !== 0 && clearOfMast(ss, sw, sailDyn(host || spec).backed);
      /** A corner of the cut, from its slings, swung by `turn` about that line (Rodrigues). */
      function about(q, turn) {
        var r = v(q[0] - sx, 0, q[1] - sz), ct = Math.cos(turn), st = Math.sin(turn);
        return add(add(mul(r, ct), mul(cross(axis, r), st)), mul(axis, dot(axis, r) * (1 - ct)));
      }
      var pts = spec.corners_m.map(function (q) {
        var dx = q[0] - sx;
        if (down) return v(mx + dx, 0, deck + ON_DECK_M);
        if (!clear) return v(mx + dx * ca, ss * lugLee - sw * dx * sa, deck + q[1]);
        var p = about(q, -sw * a);
        return v(mx + p[0], ss * lugLee + p[1], deck + sz + p[2]);
      });
      var along = down ? [-1, 0, 0] : [-ca, sw * sa, 0];
      var block = null;
      if (spec.settee) {
        // a fathom abaft the clew at the sail's floor and abreast of it, on the lee side, with
        // the yard on that side of the mast, on the good hand's swing: a fixed block, wherever
        // the yard hangs now
        var leeSign = tack === "starboard" ? -1 : 1;
        var floorClew = about(spec.corners_m[3], -leeSign * SETTEE_SHEET_FLOOR);
        var bx = mx + floorClew[0] - SETTEE_LEAD_AFT_M;
        var bz = profile ? deckAt(profile, bx) : null;
        block = v(bx, leeSign * lugLee + floorClew[1], bz === null ? deck : bz);
      }
      return {
        pts: pts,
        pivotMast: M,
        along: along,
        normal: cross(along, [0, 0, 1]),
        onDeck: down,
        block: block,
      };
    }
    /** Package 90 (V1; docs/design/Plan-Package90.md §6; Design-Package90-Engine.md §2, §11): a
     *  whole lateen, the engine's (`scripts.is_whole_lateen`): class `lateen` with `dipping`, not
     *  cut at the mast. The 64's and the 74's mizen course and driver are never one. */
    function wholeLateen(spec) {
      return !!(spec && spec.class === "lateen" && spec.dipping && !spec.cut_at_mast);
    }
    /** A whole lateen's corners [tack, throat, peak, clew] (x, height above the deck): its file's
     *  cut (tools/ships/lateen.py's contract), or, with none (the engine's probes), one made from
     *  its yard and its area (judgement): the head the whole yard at LATEEN_TILT, slung a third of
     *  it from the car on its mast's raked line at the yard's height, the tack at the car, and the
     *  clew a loose foot's height above the deck, as far aft as gives the triangle its area, and
     *  no farther aft than the penne nor forward of the car. */
    function lateenCorners(spec, yard, M) {
      if (spec.corners_m && spec.corners_m.length === 4) return spec.corners_m;
      if (!yard || !M || !M.xAt) return null;
      var L = yard.length_m || 0, H = yard.height_m || 0;
      var sx = M.xAt(deck + H), run = Math.cos(LATEEN_TILT), rise = Math.sin(LATEEN_TILT);
      var car = [sx + (L / 3) * run, H - (L / 3) * rise];
      var penne = [sx - ((2 * L) / 3) * run, H + ((2 * L) / 3) * rise];
      var cz = LOOSE_FOOT_HEIGHT_M;
      var under = (penne[0] - car[0]) * (cz - car[1]); // twice the area with the clew under the car
      var cx = car[0] - (2 * (spec.area_m2 || 0) - under) / Math.max(penne[1] - car[1], 1e-6);
      return [car, car, penne, [Math.min(Math.max(cx, penne[0]), car[0]), cz]];
    }
    /** The owner's note 4 of 2026-12-21 ("Visible reefs for lateens in the new viewer") and their word
     *  of the 22nd ("For the reef, we can go with the "along the yard" for lateens"): a sail's
     *  corners [tack, throat, peak, clew] in its file's plane with its reefs in, its reef taken in
     *  along its yard. Its bands lie obliquely (Lescallier 1791, "un ris placé obliquement"), each
     *  from its throat to its leech, so many of them as leave the share `left` of its area, the
     *  engine's (`reefFraction`): the wedge of cloth above the band is rolled along the yard, and
     *  the band is the head, on the yard from the throat as far as it is long; the cloth below it
     *  is as it was cut, turned up about the throat, its clew with it, its tack at its place. */
    function reefedCut(c, left) {
      if (!(left < 1)) return c;
      var tack0 = c[0], T = c[1], P = c[2], C = c[3];
      var head = [P[0] - T[0], P[1] - T[1]], headL = Math.hypot(head[0], head[1]);
      if (headL < 1e-9) return c;
      function areaOf(p) {
        var a = 0;
        for (var i = 0; i < p.length; i++) {
          var q = p[(i + 1) % p.length];
          a += p[i][0] * q[1] - q[0] * p[i][1];
        }
        return Math.abs(a) / 2;
      }
      function tied(s) { // reefed on the band that meets the leech a share `s` of its length down
        var bx = P[0] + (C[0] - P[0]) * s - T[0], bz = P[1] + (C[1] - P[1]) * s - T[1];
        var long = Math.hypot(bx, bz);
        // the turn that lays the band along the head
        var co = (bx * head[0] + bz * head[1]) / (long * headL), si = (bx * head[1] - bz * head[0]) / (long * headL);
        var x = C[0] - T[0], z = C[1] - T[1];
        return [
          tack0,
          T,
          [T[0] + (head[0] * long) / headL, T[1] + (head[1] * long) / headL],
          [T[0] + x * co - z * si, T[1] + x * si + z * co],
        ];
      }
      var whole = areaOf(c), lo = 0, hi = 1;
      for (var i = 0; i < 50; i++) {
        var mid = (lo + hi) / 2;
        if (areaOf(tied(mid)) > left * whole) lo = mid;
        else hi = mid;
      }
      return tied((lo + hi) / 2);
    }
    /** A lateen yard's foot over her rail and not through her bulwark (carried fault 246: the
     *  xebecs' mizen, whose foot stands inside a rail that is higher than it is). It is lifted about
     *  the yard's slings, in the sail's own plane, before its sheet swings it, so that the yard
     *  turns about its mast by its sheet's angle as it did. It lifts as the foot nears the rail, is
     *  highest as it goes over, and sinks again as the yard lies across, as far as the yard clears
     *  the rail by OVER_RAIL_M where it crosses it. Only a yard whose foot, hauled flat (`flatX`),
     *  stands within her bulwarks comes to them so: the tartane's great yard's stands over her
     *  stem-head, where they meet. `footAt(lift)` is the foot swung, so lifted. Returns
     *  {lift, near, rail}: `near`, how near the foot is to going over, 0 to 1, and `rail`, her
     *  rail's height there; or null where it never comes near, or stands over it. */
    function overTheRail(sling, flatX, footAt) {
      if (!profile) return null;
      var rail = drawnRailAt(hull);
      if (rail(flatX).hb <= Math.abs(sling[1])) return null;
      function crossing(foot) { // where the yard comes to her rail: at its foot, while that is within
        var side = foot[1] < 0 ? -1 : 1, q = foot, at = rail(foot[0]), far = (side * foot[1]) / at.hb;
        for (var i = 0, a = 0, b = 1; far > 1 && i < 24; i++) { // without: down the yard to it
          var m = (a + b) / 2;
          q = add(sling, mul(sub(foot, sling), m));
          at = rail(q[0]);
          if (side * q[1] < at.hb) a = m;
          else b = m;
        }
        return { far: far, top: at.z + OVER_RAIL_M, z: q[2] };
      }
      var flat = footAt(0), c = crossing(flat);
      if (flat[2] >= c.top) return null;
      var lo = 0, hi = Math.atan2(sling[2] - flat[2], Math.hypot(flat[0] - sling[0], flat[1] - sling[1]));
      if (c.z >= c.top) hi = 0;
      for (var k = 0; k < 24 && hi > 0; k++) {
        var mid = (lo + hi) / 2, m = crossing(footAt(mid));
        if (m.z >= m.top) hi = mid;
        else lo = mid;
      }
      c = crossing(footAt(hi));
      var near = Math.min(Math.max((c.far - LIFTS_FROM) / (1 - LIFTS_FROM), 0), 1);
      near = near * near * (3 - 2 * near);
      return near > 0 ? { lift: hi * near, near: near, rail: c.top - OVER_RAIL_M } : null;
    }
    /** A whole lateen drawn (V1): three corners on its yard, the yard slung a third of its length
     *  from its car (the lower, fore end) on its mast's raked line, where its head crosses the
     *  yard's height in its file's cut (Lescallier 1791 p. 379; tools/ships/lateen.py), a mast's
     *  half-diameter to the side it hangs on (`lug_side`, the engine's side: `lugSideSign`); the
     *  whole cut swung about its slings by its sheet's angle, as a lug's. The cloth lies to the lee
     *  of the tack wherever the yard hangs, so that on the bad hand, its yard to windward, it lies
     *  against the mast, as a settee's does; held aback (`backed`, the engine's A1d: its cloth
     *  held on the weather side, the wind on its outer face) it lies to windward, pressed on the
     *  mast. Its yard is never lowered, as a lug's is: aloft to set, take in and furl it. While it
     *  is shifted round its mast (`peaked`, read by the caller) the yard is peaked up by its
     *  halyard and stands up the mast's raked line abaft the mast, its car passed round there (the
     *  lead's ruling: Willaumez, MUDER), slung where it was and raised only as far as keeps its car
     *  above the deck. `inPlane`: in the fore-and-aft plane, unswung, slung on the middle line (the
     *  fixed frame's rig). Package 90 (T-v4b): its cloth hangs from its yard, its luff, and its
     *  clew is where its sheet holds it. Swung whole about its slings, a clew under them stayed
     *  on the swing's axis: the tartane's great lateen's, on deck at the foot of her upright main
     *  (her file, Forfait p. 121), never went out with its sheet, and the cloth converged on the
     *  mast's foot on either hand; the mizen's and the bouffette's, 0.85 and 1.20 m forward of
     *  their slings, went to windward as the peak went to leeward (0.45 and 0.64 m at 0.56 rad).
     *  On the good hand (`clearOfMast`) the cut swings whole about its mast's raked line through
     *  its slings, as a course cut at the mast does (`mastCut`), where it swung about the slings'
     *  upright, so that a raked mast passed through the cloth wherever that lay forward of the
     *  upright below the slings (the mizen's outline, athwart the mast at its own place, 0.25 m to
     *  windward of its line at 0.56 rad; the engine's probe's 5.2 degrees, the mast 0.83 m to the
     *  lee of the cloth's plane at the deck at 1.3); about an upright mast the two swings are one.
     *  While its cloth stands on its sheet (not brailed up in its gear, loosed or furled, when it
     *  hangs from its yard as cut, on its swing) its clew stands out to leeward with its sheet on
     *  the good hand, the cloth hinged on its yard: off its slings' fore-and-aft plane by its
     *  distance below the head's line times the sine of the sheet's angle (`belowHead`), where the
     *  swing leaves it short of that, its height and its place fore and aft as cut; its tack stays
     *  at the car. Her clew is never let below the height it is cut at: the polacre's fore mast is
     *  raked forward, and the swing about it let her clew down 0.47 m with her sheet at 60 degrees
     *  and 0.86 at 85 (the owner's word of 22 December: the clew up, the yard's swing whole). On the
     *  bad hand, not aback, it is pressed on its mast, where its yard lies to
     *  windward: a clew forward of its mast at its own height is held on the mast there, on the
     *  face its yard is on (the bouffette's). One at or abaft it stands where the swing about the
     *  slings' upright puts it, as before: the great lateen's, under its slings at its upright
     *  main, lies on the mast; the mizen's, filed 1 mm abaft its raked mast's line at its height,
     *  0.85 m forward of its slings, lies 0.45 m to windward of the mast's face at 0.56 rad, the
     *  cloth standing off the raked mast below the slings, as the owner saw it ("The mizzen
     *  appears correctly on both tacks"). Aback, as before.
     *  Returns {pts, sling, car, penne, peaked, along, normal, cloth, pivotMast, reach, heights},
     *  or null for any other sail. */
    function lateenCut(spec, mastAt, inPlane) {
      if (!wholeLateen(spec)) return null;
      var yard = sparSpecs[(spec.roles || {}).yard];
      var M = yard && yard.parent ? mastAt(yard.parent) : null;
      var c = lateenCorners(spec, yard, M);
      if (!c) return null;
      var throat = c[1], peak = c[2];
      var hx = peak[0] - throat[0], hz = peak[1] - throat[1];
      var headL = Math.hypot(hx, hz);
      if (headL < 1e-6) return null;
      var ux = hx / headL, uz = hz / headL; // along the head, toward the peak
      var H = yard && yard.height_m != null ? yard.height_m : throat[1] + hz / 3;
      var t = Math.abs(hz) > 1e-6 ? (H - throat[1]) / hz : 1 / 3;
      if (!(t >= 0 && t <= 1)) t = 1 / 3;
      var sx = throat[0] + t * hx, sz = throat[1] + t * hz;
      var L = Math.max((yard && yard.length_m) || 0, headL);
      var mx = M && M.xAt ? M.xAt(deck + sz) : sx;
      var dyn = sailDyn(spec);
      var a = inPlane ? 0 : dyn.sheet_angle || 0;
      var ss = inPlane ? 0 : lugSideSign(spec);
      var leeSign = tack === "starboard" ? -1 : 1;
      var sw = dyn.backed ? -leeSign : leeSign; // the side the cloth lies on
      var clear = !inPlane && clearOfMast(ss, sw, dyn.backed); // the good hand (T-v4b)
      var pressed = !inPlane && !dyn.backed && ss === -leeSign; // the bad hand
      var ca = Math.cos(a), sa = Math.sin(a);
      var aft = ux <= 0 ? 1 : -1; // the head's line toward its after end
      /** How far a point of the cut lies below its head's line, square to it (0 above it). */
      function belowHead(q) {
        return Math.max(0, aft * ((q[1] - throat[1]) * ux - (q[0] - throat[0]) * uz));
      }
      // up the mast's raked line from its slings
      var axis = M && M.xAt ? norm(v(M.xAt(deck + sz + 1) - mx, 0, 1)) : [0, 0, 1];
      var turn = -sw * a, ct = Math.cos(turn), st = Math.sin(turn);
      function place(q) {
        var dx = q[0] - sx;
        if (!clear) return v(mx + dx * ca, ss * lugLee - sw * dx * sa, deck + q[1]);
        // the good hand: about its mast's raked line through its slings (Rodrigues, as `mastCut`)
        var r = v(dx, 0, q[1] - sz);
        var p = add(add(mul(r, ct), mul(cross(axis, r), st)), mul(axis, dot(axis, r) * (1 - ct)));
        return v(mx + p[0], ss * lugLee + p[1], deck + sz + p[2]);
      }
      var carQ = [sx - (ux * L) / 3, sz - (uz * L) / 3];
      var penneQ = [sx + (ux * 2 * L) / 3, sz + (uz * 2 * L) / 3];
      /** A point of the cut turned about its slings, its fore end up by `lift`. */
      function raised(q, lift) {
        var x = q[0] - sx, z = q[1] - sz, cl = Math.cos(lift), sl = Math.sin(lift);
        return [sx + x * cl - z * sl, sz + x * sl + z * cl];
      }
      // peaked: up the mast's raked line, a mast's half-diameter abaft it on the middle line
      var base = v(mx - lugLee, 0, deck + sz);
      var under = deck + ON_DECK_M - (base[2] - (axis[2] * L) / 3);
      if (under > 0) base = add(base, mul(axis, under / axis[2]));
      function up(d) {
        return add(base, mul(axis, d));
      }
      // its sheet holds its clew while its cloth stands on it: brailed up in its gear, loosed or
      // furled, the cloth hangs from its yard as cut, on its swing
      var sheeted = !inPlane && !GATHERED[dyn.state] && !FURLED_ISH[dyn.state];
      // its reefs in, while its cloth stands on its sheet: tied up along its yard (`reefedCut`)
      var cut = sheeted ? reefedCut(c, reefFraction(spec, dyn)) : c;
      var pts = cut.map(place);
      if (clear && sheeted) {
        // its clew out to leeward with its sheet, as far as the cloth hinged on its yard holds it
        // off its slings' plane, where the swing leaves it short of that
        var held = belowHead(cut[3]) * sa, off = sw * (pts[3][1] - ss * lugLee);
        if (held > off) pts[3][1] += sw * (held - off);
        // and never let below the height it is cut at: about a mast raked forward the swing lets it
        // down as it goes out (the owner's word of 22 December; the yard's swing is untouched)
        if (deck + cut[3][1] - pts[3][2] > 1e-9) pts[3][2] = deck + cut[3][1];
      }
      var clewX = M && M.xAt ? M.xAt(deck + c[3][1]) : null;
      var mastX = M && M.xAt ? M.xAt(deck + cut[3][1]) : null; // the mast at its clew's height, reefed or whole
      if (pressed && sheeted && mastX !== null && cut[3][0] > mastX) pts[3] = v(mastX, ss * lugLee, deck + cut[3][1]);
      // its reach about its slings and the heights it reaches, swung any way on either hand: on
      // the good hand each point about its mast's raked line, which carries it up or down as far
      // as it lies off that line times the rake's sine; on the bad hand a clew may lie on its mast.
      // Every reef it can take in is in it too, its clew turned up and aft (`reefedCut`)
      var reach = clewX === null ? 0 : Math.abs(clewX - mx);
      var heights = [deck + carQ[1], deck + penneQ[1], deck + c[0][1], deck + c[3][1]];
      var rake = Math.sqrt(Math.max(0, 1 - axis[2] * axis[2]));
      var clews = [c[3]];
      for (var n = 1; n <= (spec.reef_bands || 0); n++) clews.push(reefedCut(c, reefFraction(spec, { reefs: n }))[3]);
      [carQ, penneQ].concat(c, clews).forEach(function (q) {
        var r = v(q[0] - sx, 0, q[1] - sz);
        var par = dot(axis, r), off = len(sub(r, mul(axis, par)));
        reach = Math.max(reach, Math.abs(q[0] - sx), Math.abs(par) * rake + off);
        if (rake > 1e-9) heights.push(deck + sz + par * axis[2] - off * rake, deck + sz + par * axis[2] + off * rake);
      });
      // and its clew held out by its sheet on the good hand, as far as it goes at any sheet: swung
      // about the raked line, its hold square to the cloth's fore-and-aft plane (by the degree)
      clews.forEach(function (q) {
        var rc = v(q[0] - sx, 0, q[1] - sz), bh = belowHead(q);
        for (var deg = 0; deg <= 90; deg++) {
          var cg = Math.cos((deg * Math.PI) / 180), sg = Math.sin((deg * Math.PI) / 180);
          var pc = add(add(mul(rc, cg), mul(cross(axis, rc), sg)), mul(axis, dot(axis, rc) * (1 - cg)));
          reach = Math.max(reach, Math.hypot(pc[0], Math.max(Math.abs(pc[1]), bh * sg)));
        }
      });
      var along = [-ca, sw * sa, 0];
      var sling = v(mx, ss * lugLee, deck + sz), car = place(carQ), penne = place(penneQ);
      var over = inPlane ? null : overTheRail(sling, mx + carQ[0] - sx, function (lift) {
        return place(raised(carQ, lift));
      });
      if (over) {
        // the yard and the head on it, lifted and swung; the tack goes with its throat, and is
        // hauled up toward it as far as her rail; its clew stays where its sheet holds it
        var luff = sub(pts[1], pts[0]);
        if (over.lift > 0) {
          car = place(raised(carQ, over.lift));
          penne = place(raised(penneQ, over.lift));
          pts[1] = place(raised(cut[1], over.lift));
          pts[2] = place(raised(cut[2], over.lift));
        }
        var short = luff[2] > 1e-9 ? (over.rail - (pts[1][2] - luff[2])) / luff[2] : 0;
        if (over.lift > 0 || short > 0) {
          pts[0] = sub(pts[1], mul(luff, 1 - Math.min(Math.max(short, 0), LUFF_TAKEN_UP) * over.near));
        }
      }
      return {
        pts: pts,
        sling: sling,
        car: car,
        penne: penne,
        peaked: { sling: base, car: up(-L / 3), penne: up((2 * L) / 3), throat: up(-t * headL), peak: up((1 - t) * headL) },
        along: along,
        normal: cross(along, [0, 0, 1]),
        cloth: sw,
        pivotMast: M,
        reach: reach + lugLee,
        heights: heights,
      };
    }
    /** Package 75 (B5.2; docs/design/Design-ShipsEngineExtensions.md §6.1): a lateen cut at
     *  the mast (the 64's and the 74's mizen course), its corners [tack, throat, peak, clew]
     *  swung whole about its mast's raked line, where its luff is laced, by the sheet's angle
     *  to the sheet's side, as a gaff is (`sheetDirection`); `inPlane`, not swung, as the file
     *  has it (the fixed frame's rig). The yard's truss is on the mast at the throat's height.
     *  `mastAt(id)` places a mast. Returns {pts, truss, aft, normal, mast}, aft the swung
     *  direction of the ship's stern, or null for any other sail. `swungBy`, another sail
     *  whose sheet swings these corners (B5.5; Ext §17.6: the mizen yard laid on the course's
     *  corners and swung by the driver's sheet while the driver is bent). */
    function mastCut(spec, mastAt, inPlane, swungBy) {
      if (!spec || !spec.cut_at_mast || !spec.corners_m || spec.corners_m.length !== 4) return null;
      var M = mastAt((spec.roles || {}).mast);
      if (!M || !M.xAt) return null;
      var tz = deck + spec.corners_m[1][1];
      var truss = v(M.xAt(tz), 0, tz);
      var axis = norm(v(M.xAt(tz + 1) - M.xAt(tz), 0, 1)); // up the mast's raked line
      var lee = tack === "larboard" ? 1 : -1; // as `sheetDirection`: to starboard on the larboard tack
      var turn = inPlane ? 0 : -lee * Math.abs(sailDyn(swungBy || spec).sheet_angle || 0);
      var c = Math.cos(turn), s = Math.sin(turn);
      function swing(p) {
        // about the axis through the truss, by `turn` (Rodrigues)
        return add(add(mul(p, c), mul(cross(axis, p), s)), mul(axis, dot(axis, p) * (1 - c)));
      }
      var pts = spec.corners_m.map(function (q) {
        return add(truss, swing(sub(v(q[0], 0, deck + q[1]), truss)));
      });
      return { pts: pts, truss: truss, aft: swing(v(-1, 0, 0)), normal: swing(v(0, 1, 0)), mast: M };
    }
    /** The sails cut at the mast whose yard this is, bent or not, in the file's order (package
     *  75, B5.5; Ext §17.6): the mizen course, and the driver where she carries one. */
    function cutAtMastOn(yardId) {
      return (sailsBySpar[yardId] || []).filter(function (s) {
        return (s.roles || {}).yard === yardId && !!s.cut_at_mast;
      });
    }
    /** A gaff sail filed with its four corners [tack, throat, peak, clew], on a hull drawn from
     *  her profile (package 75, the razee's spanker, her stage B): the run and the rise of its head
     *  and the length of its foot, by which its gaff and its sail are drawn as they are filed, in
     *  place of the fixed peak (GAFF_PEAK_ANGLE) and the whole of its spars; or null. */
    function gaffCutOn(gaffId) {
      if (!profile) return null;
      var sail = (sailsBySpar[gaffId] || []).filter(function (s) {
        return s.class === "gaff" && s.corners_m && s.corners_m.length === 4;
      })[0];
      if (!sail) return null;
      var c = sail.corners_m;
      var run = c[1][0] - c[2][0], rise = c[2][1] - c[1][1];
      return { angle: Math.atan2(rise, run), head: Math.hypot(run, rise), foot: Math.abs(c[0][0] - c[3][0]) };
    }

    /** Whether a sail cut at the mast is spread on this boom, bent or not (package 75, B5.5;
     *  Ext §17.6: the driver's boom). */
    function boomOfCut(sparId) {
      return (sailsBySpar[sparId] || []).some(function (s) {
        return !!s.cut_at_mast && (s.roles || {}).boom === sparId;
      });
    }
    /** Whether the boom of a sail cut at the mast is rigged in, on the booms with the driver
     *  below: served `rigged_out` false, the snapshot's, else the graph's (package 75; Ext
     *  §17.11, the owner's: the boom out only while the driver is bent, which replaces §17.6's
     *  "the boom lies amidships"). It is not drawn, nor its sheet, as a spare on the booms is
     *  not. It is still placed, so that its swing stays in the fixed frame (`fullRigFrame`) and
     *  the view does not rescale at the shift. A served true, and every other boom, stands as
     *  it stood: a gaff sail's boom is never rigged in, and the schema refuses it the key. */
    function boomRiggedIn(sparId) {
      var spec = sparSpecs[sparId];
      if (!spec || spec.class !== "boom" || !boomOfCut(sparId)) return false;
      var s = snapSpars[sparId];
      return (s && s.rigged_out != null ? s.rigged_out : spec.rigged_out) === false;
    }
    /** Whether a studding sail boom is rigged out: the snapshot's state (spec 3b §7), else
     *  the ship file's (booms start rigged in), else out while a sail on it is not stowed. */
    function riggedOut(spec) {
      var s = snapSpars[spec.id];
      if (s && s.rigged_out != null) return !!s.rigged_out;
      if (spec.rigged_out != null) return !!spec.rigged_out;
      var sail = (sailsBySpar[spec.id] || [])[0];
      return sail ? !FURLED_ISH[sailDyn(sail).state] : true;
    }
    /** The sheet angle of the sail using this gaff or boom, if any: a gaff or sprit sail's, or
     *  a lateen cut at the mast that is not unbent (package 75, B5.5; Ext §17.6: the driver on
     *  its boom). With the driver in the sail room its boom has no angle: rigged in it is not
     *  drawn (`boomRiggedIn`, Ext §17.11), and it lies amidships only for the time it stands out
     *  with the sail below, from its own phase to the bend and from the unbend to its own phase. */
    function sheetAngleOf(sparId) {
      var list = sailsBySpar[sparId] || [];
      for (var i = 0; i < list.length; i++) {
        if (list[i].class === "gaff" || list[i].class === "sprit") return sailDyn(list[i]).sheet_angle;
        if (list[i].cut_at_mast && sailDyn(list[i]).state !== "unbent") return sailDyn(list[i]).sheet_angle;
      }
      return 0;
    }

    // -- where each spar is (package 37n) --------------------------------------------

    var halyardOf = {};
    graph.lines.forEach(function (ln) {
      if (ln.class === "halyard") halyardOf[ln.of] = ln.id;
    });
    /** The lower mast a spar stands on, by the ship file's parents. */
    function chainTop(spec) {
      var cur = spec;
      while (cur && cur.parent && sparSpecs[cur.parent]) cur = sparSpecs[cur.parent];
      return cur ? cur.id : null;
    }
    /** The square sail bent to a yard, if any. */
    function squareSailOn(yardId) {
      return (
        (sailsBySpar[yardId] || []).filter(function (s) {
          return s.class === "square" && (s.roles || {}).yard === yardId;
        })[0] || null
      );
    }
    /** The yard below each square yard on the same mast, by the ship file's heights: the
     *  yard whose arms its sail's clews are sheeted to. */
    var yardBelowId = {};
    (function () {
      var yards = graph.spars.filter(function (s) {
        return s.class === "yard";
      });
      yards.forEach(function (y) {
        var top = chainTop(y);
        var best = null;
        yards.forEach(function (o) {
          if (o === y || chainTop(o) !== top || (o.height_m || 0) >= (y.height_m || 0)) return;
          if (best === null || o.height_m > best.height_m) best = o;
        });
        if (best) yardBelowId[y.id] = best.id;
      });
    })();
    function isUpperMast(spec) {
      return !!(spec && MAST_CLASSES[spec.class] && spec.parent);
    }
    /** A yard crossed under the bowsprit or the jib-boom (package 75, B5.3; Ext §6.2): a spar
     *  of class `yard` whose chain roots at a bowsprit, as `Ship.under_bowsprit` has it. */
    function underBowsprit(spec) {
      return !!(spec && spec.class === "yard" && (sparSpecs[chainTop(spec)] || {}).class === "bowsprit");
    }
    /** A topsail over a bare yard the ship file does not carry (the schooner's fore yard,
     *  "a bare spread yard for the topsail's foot; it is not a part here", gen_ships.py):
     *  its sail's foot where that yard is, at its hoist, the file's centre midway down the
     *  sail as the generator puts a sail's between two yards; {z, depth}, or null for any
     *  other yard. */
    function bareFoot(spec) {
      if (yardBelowId[spec.id] || !isUpperMast(sparSpecs[spec.parent])) return null;
      var sail = squareSailOn(spec.id);
      if (!sail) return null;
      var top = deck + (spec.height_m || 0);
      var depth = 2 * (top - (sail.centre_height_m || 0));
      return depth > 0.5 ? { z: top - depth, depth: depth } : null;
    }
    /** Whether a yard hoists: on an upper mast, with a halyard and a square sail bent. */
    function hoists(spec) {
      return spec.class === "yard" && isUpperMast(sparSpecs[spec.parent]) && !!halyardOf[spec.id] && !!squareSailOn(spec.id);
    }
    /** A struck topmast (strike_topmasts.yaml): housed, not on deck. */
    function housed(spec) {
      return spec.class === "topmast" && sparState(spec.id) === "sent_down";
    }
    /** A yard on a topmast sent down with it, by the strike: lowered on the lower cap. Only
     *  the strike sends a topmast's yards down; the light yards sent down go on deck. */
    function onCap(spec) {
      return spec.class === "yard" && sparState(spec.id) === "sent_down" && (sparSpecs[spec.parent] || {}).class === "topmast";
    }
    /** Package 90 (V2; A6; docs/design/Design-Ship-Polacre.md §5.1, §13): the yards above the
     *  lowest on a pole mast, the mast and topmast in one stick, read from the parts as filed as
     *  the engine reads them (`Ship.on_pole`, `Ship.is_pole_mast`, `Ship.yard_level`): a yard on a
     *  lower mast with no topmast stepped on it, above another yard on that mast by the file's
     *  heights and order, or with no yard below it set over a lateen yard on the mast, its sail's
     *  foot above that yard (the engine's own arithmetic, `_square_foot_m`: since its served step,
     *  at one datum, the deck, the sail's centre filed above the water brought down to it; before,
     *  the centre above the water was set against the yard above the deck, the foot too high by
     *  twice her deck's height). The smack's topsail yard is the one committed. A pole is drawn as
     *  the one spar it is filed, with no doubling. */
    var poleYard = {};
    (function () {
      var yards = graph.spars.filter(function (s) {
        return s.class === "yard";
      });
      var levels = ["mast", "topmast", "topgallant_mast", "royal_mast"];
      yards.forEach(function (y, order) {
        var root = sparSpecs[chainTop(y)];
        var mast = sparSpecs[y.parent];
        if (!root || !mast || mast.class !== "mast" || mast.parent) return;
        var stepped = graph.spars.some(function (s) {
          return s.parent === mast.id && s.class === "topmast";
        });
        if (stepped) return;
        var level = Math.max(levels.indexOf(mast.class), 0);
        yards.forEach(function (o, i) {
          var oh = o.height_m || 0, yh = y.height_m || 0;
          if (o.parent === y.parent && (oh < yh || (oh === yh && i < order))) level += 1;
        });
        if (level === 0) {
          var sq = squareSailOn(y.id);
          var foot = sq ? 2 * ((sq.centre_height_m || 0) - deck) - (y.height_m || 0) : null;
          graph.spars.forEach(function (lat) {
            if (level || foot === null || lat.class !== "lateen_yard" || chainTop(lat) !== root.id) return;
            var ls = (sailsBySpar[lat.id] || []).filter(function (s) {
              return (s.roles || {}).yard === lat.id;
            })[0];
            var lh = lat.height_m || 0;
            if (ls && ls.class === "lateen" && !ls.cut_at_mast && lh < (y.height_m || 0) && foot > lh) level = 1;
          });
        }
        if (level > 0) poleYard[y.id] = true;
      });
    })();
    /** Whether the yard below stands to take a sail's clews or a yard lowered onto it: aloft, not
     *  sent down nor on deck with its flying sail (package 90, V2: the tartane's tréou's yard in
     *  her plain sail, served `sound` and drawn on deck, `yardOnDeck`). A yard below that does not
     *  stand is no yard below: the sail over it hangs from its own yard, loose-footed along it,
     *  as every square sail with no yard below does, and its sheets come down to the side. */
    function standsBelow(B) {
      return !!(B && B.arm && !sentDown(B) && !B.onDeck);
    }
    /** Where a pole's upper yard is lowered to (package 90, V2; A6's `take_in_pole`, "amener en
     *  paquet", Lescallier 1791 p. 371): onto the yard below where that stands (`resolve`d), its
     *  slings a little above that yard's (YARD_ON_CAP_M); where none stands, down to the hounds,
     *  at the height the file gives the highest yard below it on its mast, of any class (the
     *  tartane's tréou's, swayed up to the hounds, and her lateen's slings; the polacre's mizen
     *  lateen's), as the engine's words say ("down to the hounds"). */
    function poleLowered(spec, resolve) {
      var belowId = yardBelowId[spec.id];
      var B = belowId ? resolve(belowId) : null;
      if (standsBelow(B)) return B.centre[2] + YARD_ON_CAP_M;
      var hounds = null;
      graph.spars.forEach(function (s) {
        if (s === spec || s.parent !== spec.parent || !YARD_CLASSES[s.class]) return;
        if ((s.height_m || 0) < (spec.height_m || 0) && (hounds === null || s.height_m > hounds)) hounds = s.height_m || 0;
      });
      return deck + (hounds === null ? spec.height_m || 0 : hounds) + YARD_ON_CAP_M;
    }
    /** How far up a hoisting yard is: 1 at its hoist, 0 lowered, a half while the halyards
     *  are worked (STEP_HOIST). */
    function hoistFraction(spec) {
      if (onCap(spec)) return 0;
      var sail = squareSailOn(spec.id);
      if (!sail) return 1;
      var h = HOISTED_STATES[sailDyn(sail).state] ? 1 : 0;
      var step = stepOn[sail.id];
      if (step !== undefined && STEP_HOIST[step] !== undefined) h = STEP_HOIST[step];
      return h;
    }

    /** Every spar placed: `where` false for the ship file's rig, every spar aloft at its own
     *  height (the view's fixed frame); true for where each is now, a yard at its hoist and a
     *  struck topmast housed (package 37n). */
    function placeSpars(where) {
      var spars = {};
      /** A bowsprit through her stem (carried fault 86; the owner's V-g48), as her file has it:
       *  two or more of her head sails tacked along one line, which from the spar's filed place at
       *  her stem (`x_m`) reaches by its filed length its end's filed height, and leaves her stem
       *  well under the stem head. The spar lies on that line: {stem, clear, end, heel}, `clear`
       *  where it comes out over her beak's top, its heel where the line comes to her fore mast's
       *  fore side. Null for every other. */
      function throughStem(spec, stemZ) {
        var L = spec.length_m || 0, H = spec.height_m || 0, x0 = spec.x_m || 0;
        var tacks = graph.sails
          .filter(function (s) {
            return s.corners_m && s.corners_m.length === 3 && s.corners_m[0][0] > x0;
          })
          .map(function (s) {
            return s.corners_m[0];
          })
          .sort(function (p, q) {
            return p[0] - q[0];
          });
        if (tacks.length < 2) return null;
        var inner = tacks[0], outer = tacks[tacks.length - 1], run = outer[0] - inner[0];
        if (run < 1) return null;
        var slope = (outer[1] - inner[1]) / run;
        function lineZ(x) {
          return outer[1] + slope * (x - outer[0]);
        }
        var endX = x0 + L / Math.sqrt(1 + slope * slope);
        var fair = tacks.every(function (t) {
          return Math.abs(t[1] - lineZ(t[0])) <= ON_SPRIT_M;
        });
        if (!fair || Math.abs(lineZ(endX) - H) > ON_SPRIT_M) return null;
        if (stemZ - (deck + lineZ(x0)) < UNDER_STEM_HEAD_M) return null;
        var foremast = graph.spars
          .filter(function (s) {
            return s.class === "mast" && (s.x_m || 0) < x0;
          })
          .sort(function (p, q) {
            return q.x_m - p.x_m;
          })[0];
        var hx = x0;
        if (foremast) {
          var m = resolve(foremast.id), half = LUG_LEE_OF_MAST_OF_BEAM * (hull.beam_m || 8);
          // where the line meets the mast's fore side, the mast raked: x = m0 + ms (z - deck)
          var m0 = m.xAt(deck) + half, ms = m.xAt(deck + 1) - m.xAt(deck);
          hx = (m0 + ms * (outer[1] - slope * outer[0])) / (1 - ms * slope);
        }
        function on(x) {
          return v(x, 0, deck + lineZ(x));
        }
        // the head is drawn with its top level back to the stem, at its last point's height
        var knee = hull.profile && hull.profile.head_m, clearX = x0;
        if (knee && knee.length && slope > 0) {
          var top = knee[knee.length - 1];
          clearX = Math.min(Math.max(x0 + (top[1] - deck - lineZ(x0)) / slope, x0), Math.max(top[0], x0));
        }
        return { stem: on(x0), clear: on(clearX), end: on(endX), heel: on(hx) };
      }

      function resolve(id) {
        if (spars[id]) return spars[id];
        var spec = sparSpecs[id];
        if (!spec) return null;
        var parent = spec.parent ? resolve(spec.parent) : null;
        var L = spec.length_m || 0;
        var H = spec.height_m || 0;
        var r = { id: id, cls: spec.class, spec: spec, parent: parent, state: sparState(id), side: spec.side };
        if (spec.class === "mast" || (MAST_CLASSES[spec.class] && !parent)) {
          // a lower mast: its rake (positive aft) carries every point on it aft as it rises
          r.x = spec.x_m || 0;
          r.rake = spec.rake || 0;
          var slope = -Math.tan(r.rake);
          r.xAt = function (z) { return (spec.x_m || 0) + slope * (z - deck); };
          // package 75 (B5.1): with a profile, the foot on the uppermost deck where the rake
          // line meets it (`deckAt`), the head where the file has it
          var footZ = profile ? footOnDeck(profile, r.xAt) : null;
          if (footZ === null) footZ = deck;
          r.a = v(r.xAt(footZ), 0, footZ);
          r.b = v(r.xAt(deck + H), 0, deck + H);
          r.head = r.b;
          r.foot = r.a;
        } else if (MAST_CLASSES[spec.class]) {
          // an upper mast continues the line of the one below
          r.rake = parent.rake || 0;
          r.xAt = parent.xAt || function () { return parent.x; };
          var footZ = parent.head[2];
          if (where && housed(spec)) {
            // struck (package 37n): lowered through the cap until its head stands just
            // above the lower cap, its heel down abaft the lower mast head
            footZ = parent.head[2] + HOUSED_ABOVE_CAP_M - H;
            r.housed = true;
          }
          r.x = r.xAt(footZ);
          r.foot = v(r.x, 0, footZ);
          r.head = v(r.xAt(footZ + H), 0, footZ + H);
          // the doubling: drawn, not a position; a housed mast is drawn from its heel
          r.a = r.housed ? r.foot : v(r.xAt(footZ - DOUBLING * H), 0, footZ - DOUBLING * H);
          r.b = r.head;
        } else if (spec.class === "bowsprit") {
          r.x = spec.x_m || 0;
          r.a = v(r.x, 0, deck);
          var dz = Math.min(H, L * 0.95);
          // package 75 (B5.1, B5.3; Indf §12.3; the lead's ruling of 2026-10-29): with a
          // profile, the heel at the stem head, or the rail there if that is lower, and the
          // whole spar from there, its length rising to its end's height as the file has it,
          // so that the yards under it hang from a bowsprit that stands where the file has
          // it; the jib-boom roots at its end. B5.1 drew the heel there and left the end where
          // a heel on the datum put it, short of the file's length. A file's end no higher than
          // the stem head gives no rise from it (the cutter's, the lugger's, the smack's): that
          // spar lies level, and is rooted at the rail at the stem (`railAtStem`), what the drawn
          // hull has nearest the height their sheets give a bowsprit there, or on a beak's top
          // under it (`levelRoot`); the files carry no key for it, and their end's height, a
          // figure the physics reads, stays as it is
          var heel = profile ? stemHead(profile) : null;
          if (heel) {
            if (deck + H <= heel[1]) heel = [heel[0], levelRoot(profile, heel[1])];
            r.a = v(heel[0], 0, heel[1]);
            dz = Math.min(Math.max(deck + H - heel[1], 0), L * 0.95);
          }
          r.b = v(r.a[0] + Math.sqrt(Math.max(L * L - dz * dz, 0)), 0, r.a[2] + dz);
          // a spar laid on the head, a boomkin, as its file has its middle line (`head_spar_m`;
          // package 135, V-g48: the xebec's, steeved 5 degrees along a beak that rises 6)
          var laid = profile && profile.head_spar_m;
          if (laid && laid.length >= 2) {
            var last = laid[laid.length - 1];
            r.a = v(laid[0][0], 0, laid[0][1]);
            r.b = v(last[0], 0, last[1]);
          }
          var through = heel && !laid ? throughStem(spec, stemHead(profile)[1]) : null;
          if (through) {
            r.a = through.stem;
            r.b = through.end;
            r.inboard = through.heel;
            r.clear = through.clear;
          }
          r.tip = r.b;
        } else if (HEAD_CLASSES[spec.class]) {
          var rootP = parent && parent.tip ? parent.tip : v(hull.length_waterline_m / 2, 0, deck);
          var tipZ = deck + H;
          var dz2 = Math.max(Math.min(tipZ - rootP[2], L * 0.7), 0);
          r.x = rootP[0];
          r.a = rootP;
          r.b = v(rootP[0] + Math.sqrt(Math.max(L * L - dz2 * dz2, 0)), 0, rootP[2] + dz2);
          r.tip = r.b;
        } else if (spec.class === "lateen_yard" && mastCut(sailOnYard(id), resolve)) {
          // package 75 (B5.2; Ext §6.1): the mizen yard of a course cut at the mast, slung at
          // its truss on the mast at the throat's height, its after part along the sail's head
          // to the peak, swung with the sail to the sheet's side; its bare fore part on the
          // same line forward of the mast by the rest of its length, so that it lies to
          // windward as the after part lies to leeward. Aloft in every state: it is not
          // lowered to set, take in or furl its sail. The frame takes it in the file's plane
          // and reaches its swing about the truss (`fullRigFrame`: `pivot` and `reach`) at the
          // heights of the yard's ends and the sail's foot (`heights`), so that the swung peak
          // and clew stay inside it when she heels.
          // B5.5 (Ext §17.6): the yard's line is the course's, the sail cut at the mast with no
          // boom, bent or not, swung by the sheet of the sail bent on the yard; so the yard does
          // not move when the driver is shifted for the course. The frame reaches each sail cut
          // at the mast on it, bent or not: the driver's peak on its driver yard, and its foot
          // at the boom's height
          var bentOn = sailOnYard(id);
          var cuts = cutAtMastOn(id);
          var lineBy = cuts.filter(function (s) {
            return !(s.roles || {}).boom;
          })[0] || bentOn;
          var mc = mastCut(lineBy, resolve, !where, bentOn) || mastCut(bentOn, resolve, !where);
          var truss = mc.truss, peakY = mc.pts[2];
          var headL = len(sub(peakY, truss));
          var fore = Math.max((spec.length_m || headL) - headL, 0);
          r.x = truss[0];
          r.arm = norm(sub(peakY, truss));
          r.a = sub(truss, mul(r.arm, fore)); // the heel, forward of the mast and to windward
          r.b = peakY;
          r.centre = lerp(r.a, r.b, 0.5);
          r.half = (spec.length_m || headL) / 2;
          r.normal = mc.normal;
          r.brace = 0;
          r.hoist = 1;
          r.truss = truss;
          r.cutAtMast = true;
          r.pivot = truss;
          r.reach = Math.max(headL, fore);
          r.heights = [r.a[2], r.b[2], mc.pts[0][2], mc.pts[3][2]]; // heel, peak, tack, clew
          cuts.forEach(function (s) {
            var other = s === lineBy ? null : mastCut(s, resolve, true);
            if (!other) return;
            r.reach = Math.max(r.reach, len(sub(other.pts[2], truss)));
            r.heights.push(other.pts[2][2], other.pts[0][2], other.pts[3][2]); // peak, tack, clew
          });
        } else if (spec.class === "lateen_yard" && lateenCut(sailOnYard(id), resolve, !where)) {
          // package 90 (V1): a whole lateen's yard (`lateenCut`), from its car to its penne along
          // its head, slung a third of it from the car on its mast's raked line, swung with its
          // sail; aloft in every state, and peaked up abaft the mast while its sail is served
          // `shifting`, its change round the mast in hand. The frame takes it in the file's plane and reaches
          // its swing about its slings every way at the heights of its ends and its sail's tack
          // and clew, and the yard peaked up (`framePts`), so that the view does not rescale as it
          // is sheeted, shifted or furled; and each whole lateen filed on the yard, bent or not (the
          // tartane's bouffette, bent in the great lateen's place)
          var wsp = sailOnYard(id);
          var wl = lateenCut(wsp, resolve, !where);
          var peaked = !!(where && sailDyn(wsp).shifting);
          r.x = wl.pivotMast ? wl.pivotMast.x : spec.x_m || 0;
          r.a = peaked ? wl.peaked.car : wl.car;
          r.b = peaked ? wl.peaked.penne : wl.penne;
          r.centre = peaked ? wl.peaked.sling : wl.sling;
          r.half = len(sub(r.b, r.a)) / 2;
          r.arm = norm(sub(r.b, r.a));
          r.normal = wl.normal;
          r.brace = 0;
          r.hoist = 1;
          r.peaked = peaked;
          r.pivot = wl.sling;
          r.reach = wl.reach;
          r.heights = wl.heights.slice();
          r.everyWay = true;
          r.framePts = [wl.peaked.car, wl.peaked.penne];
          (sailsBySpar[id] || []).forEach(function (s) {
            if (s === wsp || (s.roles || {}).yard !== id) return;
            var other = lateenCut(s, resolve, true);
            if (!other) return;
            r.reach = Math.max(r.reach, other.reach);
            r.heights.push.apply(r.heights, other.heights);
            r.framePts.push(other.peaked.car, other.peaked.penne);
          });
        } else if (
          where &&
          (spec.class === "lug_yard" || spec.class === "lateen_yard") &&
          lugCut(sailOnYard(id), resolve)
        ) {
          // package 57: a lug's yard from its cut, slung a third from its fore end on its
          // side of the mast, or on deck while its lug is lowered or sent down; and so a whole
          // lateen's yard with its cut (package 75, B5.2; Ext §6.1), as a standing sail on its
          // lee side, until the package that builds a whole lateen draws it as its own
          var lc = lugCut(sailOnYard(id), resolve);
          var lsp = sailOnYard(id);
          var throatP = lc.pts[1], peakP = lc.pts[2];
          r.x = lc.pivotMast ? lc.pivotMast.x : spec.x_m || 0;
          r.a = throatP;
          r.b = peakP;
          r.centre = lerp(throatP, peakP, 1 / 3);
          r.half = (spec.length_m || len(sub(peakP, throatP))) / 2;
          r.arm = norm(sub(peakP, throatP));
          r.normal = lc.normal;
          r.brace = 0;
          r.hoist = lc.onDeck ? 0 : 1;
          r.onDeck = lc.onDeck;
          r.flyingDown = sentDownFlying(lsp);
          // package 75 (B5.4): a settee's derrick from its after part; its yard drawn as its
          // head, throat to peak, as every lug's, so a yard filed longer than its head (the
          // bilander's, Bil §4.4) is drawn to the head, its `length_m` reaching only the frame
          r.settee = !!lsp.settee;
        } else if (where && spec.class === "yard" && yardOnDeck(id)) {
          // package 57: a royal set flying and sent down: its yard on deck, fore and aft,
          // beside the foot of its lower mast
          var lowerM = resolve(chainTop(spec));
          var Ld = spec.length_m || 0;
          r.x = lowerM ? lowerM.x : spec.x_m || 0;
          // on the drawn deck at the mast where a profile gives one (package 75: a datum
          // above the waist, as the razee's under D18 (c), would float it over her rail)
          var onDeck = profile ? deckAt(profile, r.x) : null;
          r.centre = v(r.x, 0.25 * beamM, (onDeck === null ? deck : onDeck) + ON_DECK_M);
          r.arm = [1, 0, 0];
          r.half = Ld / 2;
          r.a = sub(r.centre, mul(r.arm, r.half));
          r.b = add(r.centre, mul(r.arm, r.half));
          r.normal = [0, 1, 0];
          r.brace = 0;
          r.hoist = 0;
          r.onDeck = true;
          r.flyingDown = true;
        } else if (YARD_CLASSES[spec.class]) {
          var th = braceAngle(spec);
          // at its hoist (package 37n): the file's height, or lowered on the cap of the mast
          // below, or between while the halyards are worked; reefed, its sail's depth less
          // what the reefs take out above the yard below
          var z = deck + H;
          r.hoist = 1;
          // package 90 (V2; A6): a pole's upper yard is lowered as a topmast's is, onto the yard
          // below or down to the hounds (`poleLowered`) while its sail is not set; a pole yard with
          // no square sail bent stands where it is filed
          var pole = !!(where && parent && poleYard[id] && squareSailOn(id));
          if (poleYard[id]) r.onPole = true;
          if (where && parent && ((parent.parent && (onCap(spec) || hoists(spec))) || pole)) {
            var lowered = pole ? poleLowered(spec, resolve) : parent.parent.head[2] + YARD_ON_CAP_M;
            var hoisted = z;
            var sailOn = squareSailOn(id);
            var belowId = yardBelowId[id];
            var bare = bareFoot(spec);
            if (sailOn && !onCap(spec)) {
              var rf = reefFraction(sailOn, sailDyn(sailOn));
              // the yard below where it stands (package 90, V2: not one on deck with its flying
              // sail, which the sail's reefs are not taken out above)
              if (belowId && standsBelow(resolve(belowId))) {
                var below = resolve(belowId);
                var gap = z - (deck + (sparSpecs[belowId].height_m || 0));
                hoisted = below.centre[2] + gap * rf;
              } else if (bare) {
                hoisted = bare.z + bare.depth * rf;
              }
            }
            // never below its cap (a sail set over a yard below that is lowered: the clews
            // are sheeted to it, and the halyards can bring the yard no lower)
            hoisted = Math.max(hoisted, lowered);
            r.hoist = hoistFraction(spec);
            r.onCap = onCap(spec);
            z = lowered + r.hoist * (hoisted - lowered);
          }
          r.x = parent ? (parent.xAt ? parent.xAt(z) : parent.x) : spec.x_m || 0;
          // package 75 (B5.3; Ext §6.2): a yard under the bowsprit or the jib-boom at its own
          // station (its file's `x_m`; its spar's x where a file gives none), not at its spar's
          // heel, where the trial's spritsail hung with its foot under the water (Eng §5); it
          // neither hoists nor is slung before a mast
          if (underBowsprit(spec)) {
            r.x = spec.x_m || r.x;
            r.everyWay = true; // the frame reaches its swing every way (`fullRigFrame`)
            // and at the foot of the sail hanging from it, as well as at its slings, so that the
            // foot stays inside the frame when she heels: on the razee, with no sprit-topsail
            // yard above it, the spritsail set and braced passed the frame by 2 cm (measured)
            var hangs = yardBelowId[id] ? null : squareSailOn(id);
            if (hangs) r.heights = [z, z - hangs.area_m2 / Math.max(HEAD_SPREAD * L, 1)];
          }
          // package 57: a square yard is slung before its mast (YARD_BEFORE_MAST_OF_BEAM)
          if (spec.class === "yard" && parent && MAST_CLASSES[parent.cls]) r.x += yardBefore;
          r.centre = v(r.x, 0, z);
          r.arm = [Math.sin(th), Math.cos(th), 0]; // direction of the starboard yardarm
          r.half = L / 2;
          r.brace = th;
          var tilt = spec.class === "lateen_yard" ? LATEEN_TILT : spec.class === "lug_yard" ? 0.35 : 0;
          if (tilt) {
            // a lug or lateen yard slopes up toward its after end
            r.arm = norm([r.arm[0] * Math.cos(tilt), r.arm[1] * Math.cos(tilt), Math.sin(tilt)]);
          }
          r.a = sub(r.centre, mul(r.arm, r.half)); // larboard arm
          r.b = add(r.centre, mul(r.arm, r.half)); // starboard arm
          r.normal = [Math.cos(th), -Math.sin(th), 0];
        } else if (spec.class === "gaff") {
          r.x = parent ? (parent.xAt ? parent.xAt(deck + H) : parent.x) : spec.x_m || 0;
          var gDir = sheetDirection(sheetAngleOf(id), tack);
          r.a = v(r.x, 0, deck + H); // the throat, at the mast
          var gCut = gaffCutOn(id);
          var gPeak = gCut ? gCut.angle : GAFF_PEAK_ANGLE;
          r.b = add(r.a, add(mul(gDir, L * Math.cos(gPeak)), v(0, 0, L * Math.sin(gPeak))));
          r.dir = gDir;
        } else if (spec.class === "boom") {
          r.x = parent ? (parent.xAt ? parent.xAt(deck + H) : parent.x) : spec.x_m || 0;
          var bDir = sheetDirection(sheetAngleOf(id), tack);
          // on a hull drawn from her profile the boom is topped up by its lifts (BOOM_STEEVE),
          // and its sail's foot, its sheet and a ringtail boom follow its line; with no
          // profile it lies level, as before
          var bUp = profile ? BOOM_STEEVE : 0;
          if (bUp) bDir = add(mul(bDir, Math.cos(bUp)), v(0, 0, Math.sin(bUp)));
          r.a = v(r.x, 0, deck + H);
          r.b = add(r.a, mul(bDir, L));
          r.dir = bDir;
          // package 75 (B5.5; Ext §17.6): a driver's boom reaches far beyond the taffrail, and
          // swung to the quarter past the frame's four directions: its swing is reached every
          // way, so that the view does not rescale as it is sheeted or as the driver is shifted:
          // rigged in as well as out, for it is placed here either way and only its figure goes
          // (`boomRiggedIn`, Ext §17.11).
          // So does the razee's spanker boom, as long, 7.4 m past the four directions seen on the
          // quarter (measured): every boom on a hull drawn from her profile (her stage B)
          if (boomOfCut(id) || profile) r.everyWay = true;
        } else if (spec.class === "sprit") {
          r.x = parent ? parent.x : spec.x_m || 0;
          var sDir = sheetDirection(sheetAngleOf(id), tack);
          r.a = v(r.x, 0, deck + 1.0);
          r.b = add(r.a, add(mul(sDir, L * Math.cos(0.9)), v(0, 0, L * Math.sin(0.9))));
          r.dir = sDir;
        } else if (spec.class === "studdingsail_boom") {
          var rigged = riggedOut(spec);
          r.rigged = rigged;
          if (parent && parent.dir && !parent.arm) {
            // the ringtail boom: run out beyond the end of the gaff sail's boom, along it,
            // or lashed alongside it when rigged in (Steel 1794: "lashed occasionally to the
            // outer end of the main-sail-boom")
            var endP = parent.b;
            r.x = parent.x;
            r.dir = parent.dir;
            r.a = rigged ? endP : sub(endP, mul(parent.dir, L));
            r.b = rigged ? add(endP, mul(parent.dir, L)) : endP;
            r.full = [endP, add(endP, mul(parent.dir, L))];
            r.normal = cross(parent.dir, [0, 0, 1]);
            r.pivot = parent.a; // it swings with the boom about the mast
            r.reach = len(sub(parent.b, parent.a)) + L;
            if (parent.everyWay) r.everyWay = true; // and is reached as its boom is
          } else {
            var ss = sideSign(spec.side);
            var yard = parent && parent.arm ? parent : null;
            var arm = yard ? yard.arm : [0, 1, 0];
            var cx = yard ? yard.x : parent ? parent.x : 0;
            var reach = yard ? yard.half : 0;
            // rigged out beyond the yardarm below it; run in along the yard when rigged in
            r.x = cx;
            var inboard = v(cx + ss * reach * arm[0], ss * reach * arm[1], deck + H);
            r.a = rigged ? inboard : add(inboard, mul(arm, -ss * L));
            r.b = rigged ? add(inboard, mul(arm, ss * L)) : inboard;
            r.full = [inboard, add(inboard, mul(arm, ss * L))];
            r.arm = arm;
            r.normal = yard ? yard.normal : [1, 0, 0];
            r.pivot = yard ? yard.centre : v(cx, 0, deck + H);
            r.reach = reach + L;
          }
        } else {
          r.x = parent ? parent.x : spec.x_m || 0;
          r.a = v(r.x, 0, deck);
          r.b = v(r.x, 0, deck + H);
        }
        spars[id] = r;
        return r;
      }
      graph.spars.forEach(function (s) {
        resolve(s.id);
      });
      return spars;
    }
    var home = placeSpars(false);
    var spars = placeSpars(true);

    // Masts (lower) in order along the ship, and the head rig, for stay landings.
    var lowerMasts = graph.spars
      .filter(function (s) {
        return s.class === "mast";
      })
      .map(function (s) {
        return spars[s.id];
      })
      .sort(function (p, q) {
        return q.x - p.x;
      }); // foremost first
    var headRig = graph.spars
      .filter(function (s) {
        return HEAD_CLASSES[s.class];
      })
      .map(function (s) {
        return spars[s.id];
      })
      .sort(function (p, q) {
        return p.tip[0] - q.tip[0];
      }); // innermost first
    var stemX = hull.length_waterline_m / 2;
    if (headRig.length) stemX = Math.min(stemX, headRig[0].a[0]);
    // Where a line led to the stem lands: half the file's length and the datum, or on a hull drawn
    // from her profile the drawn stem head (the lead's ruling of 2026-10-31). Half her length and
    // the datum stand inside her since the hull step, so that a head sail's tack on such a stay was
    // under the rail and its foot, running level aft, showed through the side as a pale tab.
    var stemFoot = v(stemX, 0, deck);
    if (profile) {
      var stemTop = stemHead(profile);
      stemFoot = v(stemTop[0], 0, stemTop[1]);
    }

    function lowerMastOf(spar) {
      var cur = spar;
      while (cur && cur.parent) cur = cur.parent;
      return cur;
    }
    function mastChainTops(mast) {
      // the heads of a lower mast and everything stepped on it, lowest first
      var tops = [];
      graph.spars.forEach(function (s) {
        if (!MAST_CLASSES[s.class]) return;
        var r = spars[s.id];
        if (lowerMastOf(r) === mast) tops.push(r.head);
      });
      tops.sort(function (p, q) {
        return p[2] - q[2];
      });
      return tops;
    }

    /** Where each stay lands, by the level of the spar it is of (lower mast 0,
     *  topmast 1, topgallant 2, royal 3), as the period rig did it: from the
     *  foremost mast, level k lands on the k-th spar of the head rig (the stem,
     *  the bowsprit end, the jib boom end, the flying jib boom end), or the
     *  outermost when the rig runs out (and where two of them carry a sail each, or have one
     *  head, the sail that stands farther out is carried one spar farther: `headLanding`); from
     *  an after mast, level k lands on the head of level k-1 of the mast ahead, and level 0 at
     *  its foot. */
    var stayFoot = {};
    function mastLevel(spar) {
      var k = 0;
      var cur = spar;
      while (cur && cur.parent) {
        k += 1;
        cur = cur.parent;
      }
      return k;
    }
    /** Whether a stay has no run forward to another spar: the sails hanked to it lie abaft
     *  the mast it is of (the storm mizzen's vertical stay under the mizzen trestle-trees),
     *  where every stay that runs forward carries its sails forward of its mast. */
    function hangsAbaft(ln, sp) {
      var on = (sailsBySpar[ln.id] || []).filter(function (s) {
        return s.class === "jibheaded";
      });
      return on.length > 0 && on.every(function (s) {
        return (s.x_m || 0) < (sp.x || 0);
      });
    }

    /** Where the outermost of the sails hanked to a stay is tacked, as her file has it. */
    function outermostTack(stayId) {
      return (sailsBySpar[stayId] || []).reduce(function (out, s) {
        var t = s.corners_m && s.corners_m.length === 3 ? s.corners_m[0] : null;
        return t && (!out || t[0] > out[0]) ? v(t[0], 0, deck + t[1]) : out;
      }, null);
    }

    /** Which spar of the head rig each of the foremost mast's stays lands on, by its number (0 the
     *  stem): its level's; but no two that carry a sail on one spar, nor two from one head, the one
     *  whose sail stands farther out (its file's `x_m`) carried to the next beyond. A jib's stay is of the topmast as the fore topmast staysail's is, and both landed
     *  on the bowsprit's end: one sail lay over the other, and the jib stood up to 8 m abaft its
     *  place by the ship's file (the frigate's; package 135, the trial). So did the jib's of the smack,
     *  the lugger and the two schooners on the forestay, by the lead's ruling of 2026-10-31, which
     *  stands for the forestay and its staysail, and for the jib no longer (the owner, 2027-01-01,
     *  V-g81: "Definite yes on the jibs"): each jib goes out to the bowsprit's end. */
    var headLanding = (function () {
      var out = {}, before = [];
      graph.lines.filter(function (ln) {
        var sp = ln.class === "stay" && spars[ln.of], mast = sp && lowerMastOf(sp);
        return mast && MAST_CLASSES[mast.cls] && lowerMasts.indexOf(mast) <= 0 && !hangsAbaft(ln, sp);
      }).map(function (ln) {
        var out = (sailsBySpar[ln.id] || []).map(function (s) { return s.x_m || 0; });
        return { id: ln.id, of: ln.of, level: mastLevel(spars[ln.of]), sail: out.length > 0, x: out.length ? Math.max.apply(null, out) : -Infinity };
      }).sort(function (p, q) {
        return p.level - q.level || (p.x < q.x ? -1 : p.x > q.x ? 1 : 0);
      }).forEach(function (s) {
        var at = s.level;
        before.forEach(function (b) {
          if (b.of === s.of || (b.sail && s.sail)) at = Math.max(at, b.at + 1);
        });
        before.push({ of: s.of, sail: s.sail, at: at });
        out[s.id] = at;
      });
      return out;
    })();

    graph.lines.forEach(function (ln) {
      if (ln.class !== "stay") return;
      var sp = spars[ln.of];
      if (!sp) return;
      var mast = lowerMastOf(sp);
      if (!mast || !MAST_CLASSES[mast.cls]) return; // bobstays and martingales: not sail stays
      if (hangsAbaft(ln, sp)) {
        // parallel to the mast, under the after end of its trestle-trees, down to the deck
        var aft = v(-STAY_ABAFT_M, 0, 0);
        stayFoot[ln.id] = { head: add(sp.head, aft), foot: add(sp.foot, aft), abaft: true };
        return;
      }
      var level = mastLevel(sp);
      var idx = lowerMasts.indexOf(mast);
      var land;
      if (idx <= 0) {
        var outer = headRig.map(function (h) {
          return h.tip;
        });
        var on = headLanding[ln.id];
        land = on === 0 || !outer.length ? stemFoot : outer[Math.min(on - 1, outer.length - 1)];
      } else {
        var ahead = lowerMasts[idx - 1];
        var tops = mastChainTops(ahead); // lowest first
        land = level === 0 || !tops.length ? ahead.foot : tops[Math.min(level - 1, tops.length - 1)];
      }
      // on a bowsprit through her stem each head stay lands at its own sail's tack, the outermost
      // of the sails hanked to it, where her file has it on the spar
      var tacked = idx <= 0 && headRig.length && headRig[0].inboard ? outermostTack(ln.id) : null;
      if (tacked) land = tacked;
      stayFoot[ln.id] = { head: sp.head, foot: land };
      if (profile && land === stemFoot) stayFoot[ln.id].onStem = true;
      if (tacked) stayFoot[ln.id].tacked = true;
    });

    /** How far up a stay landing on the stem head its sail's tack stands: on the stem head, or
     *  where the side stands higher than that within reach of the foot, running level aft, the
     *  least that keeps it over the side (the brig's rail 0.20 m over her stem head, the smack's
     *  box 0.14 m over the rail's end, the lugger's cap 0.09 m). So the tack arrives at the stem
     *  head (the lead's ruling of 2026-10-31), neither standing off it in the air, as
     *  JIB_TACK_FRACTION's 4% of such a stay would, 0.53 to 0.79 m, nor lying under the rail. */
    function stemTackFraction(F, up, luffFraction) {
      var reach = Math.max(0.9 * luffFraction * len(up), 2); // the longest `b` allows it
      var over = drawnRailAt(hull).highestBetween(F[0] - reach, F[0]) + STEM_TACK_CLEAR_M - F[2];
      return Math.max(over, 0) / Math.max(up[2], 0.1);
    }

    // -- sails -------------------------------------------------------------------

    /** A spar sent down (the topgallant masts in a gale), or stepped on one: it is on
     *  deck, and it and everything on it are drawn no more than a wrecked spar's
     *  dependents are. A wreck cleared away (package 30b: "cleared") is on deck or over
     *  the side, and is not drawn either. A struck topmast is housed and the yard struck
     *  with it lies on the lower cap (package 37n): both are drawn where they are. */
    function sentDown(r) {
      for (var cur = r; cur; cur = cur.parent) {
        if (cur.state === "cleared") return true;
        if (cur.state === "sent_down" && !cur.housed && !cur.onCap) return true;
      }
      return false;
    }
    var lineOf = indexBy(graph.lines, "id");

    /** Where a sheet or a brace that comes down to the side ends, on side `sign`, abreast `x`.
     *  On a hull drawn from her profile, her drawn rail there: its height and the side's
     *  half-breadth at that height, `x` held between the taffrail and the stem head, so that a
     *  clew braced past the stem brings its line to the stem head and one abaft her stern to the
     *  taffrail, not to the air beyond them (the lead's ruling of 2026-10-31). With no profile,
     *  half the beam at the datum: where the old hull's rail stood, so that those ends lay on it,
     *  and the rule every line of the eight stood on until the hull step raised their rails. */
    function sideEnd(sign, x) {
      if (!profile) return v(x, (sign * beam) / 2, deck);
      var rail = drawnRailAt(hull)(x);
      return v(rail.x, sign * rail.hb, rail.z);
    }

    /** Where a sheet from forward of the fore mast ends on side `sign`: on the side, a little
     *  abaft that mast (SPRIT_SHEET_ABAFT_M). */
    function foreSheetLead(sign) {
      return sideEnd(sign, lowerMasts[0].x - SPRIT_SHEET_ABAFT_M);
    }

    var figures = [];
    graph.spars.forEach(function (s) {
      var r = spars[s.id];
      if (sentDown(r)) return;
      if (boomRiggedIn(s.id)) return; // on the booms, as a spare is (Ext §17.11)
      var fig = {
        kind: "spar",
        id: s.id,
        cls: s.class,
        // a housed topmast and the yard on the cap are struck, not on deck (package 37n)
        state: r.housed || r.onCap ? "struck" : r.state,
        side: s.side,
        pts: [r.a, r.b],
        busy: !!busy[s.id],
      };
      if (s.top) figures.push.apply(figures, topFigures(s, r, deck));
      if (r.hoist !== undefined) fig.hoist = r.hoist; // a yard: 1 at its hoist, 0 lowered
      if (r.flyingDown) fig.state = "sent_down_flying"; // package 57: on deck with its sail
      if (s.class === "yard" && !r.onDeck) fig.brace = r.brace || 0; // package 57: said in its title
      // package 75 (B5.3): a yard under the bowsprit or the jib-boom hangs from no mast, and is
      // sorted at its own middle; that correction would move it half its spar's run forward
      if (YARD_CLASSES[s.class] && r.parent && !r.onDeck && !underBowsprit(s)) {
        fig.mastId = r.parent.id; // the painter's correction for the mast's rake (package 57)
        fig.centre = r.centre;
      }
      // package 75 (the 64's stage B): a jib-boom with a yard hung under it is sorted at its
      // heel: the sprit topsail stands forward of the spar all the way up to that yard, and sorted
      // at the spar's middle the spar was drawn over the sail from ahead, ending in its cloth
      if (s.class === "jib_boom" && graph.spars.some(function (y) { return y.parent === s.id && underBowsprit(y); })) {
        fig.sortAt = r.a;
      }
      // package 75 (the 64's stage B): the mizen yard reaches far fore and aft of its mast, its
      // after part up to 8.3 m abaft the mizzen topsail, so as one figure it stood on the wrong
      // side of that sail either way: from astern the topsail hid the part that carries the
      // course's head, and from the bow that part crossed the topsail. It is cut at its truss
      // into two pieces, each sorted at its own middle, as a lower mast's foot is below
      if (r.cutAtMast) {
        var foreOfYard = {};
        Object.keys(fig).forEach(function (key) {
          foreOfYard[key] = fig[key];
        });
        foreOfYard.pts = [r.a, r.truss];
        foreOfYard.piece = "fore";
        delete foreOfYard.mastId;
        delete foreOfYard.centre;
        foreOfYard.sortAt = lerp(r.a, r.truss, 0.5);
        figures.push(foreOfYard);
        fig.pts = [r.truss, r.b];
        delete fig.mastId;
        delete fig.centre;
        fig.sortAt = lerp(r.truss, r.b, 0.5);
      }
      // package 75 (B5.6): with a profile, a lower mast's foot, from the deck it stands on up to
      // the top of the side there, is a piece of its own sorted at its own middle, so that the
      // near side is drawn over it however the ship heels (one figure, sorted at the middle of
      // the mast, came nearer than the near side heeled 20 degrees toward the viewer); the rest
      // is sorted at the whole mast's middle, as the mast was
      var side = profile && MAST_CLASSES[s.class] && !r.parent ? lineAt(profile.rail_m, r.a[0]) : null;
      if (side !== null && side > r.a[2] + 1e-6 && side < r.b[2] - 1e-6) {
        var cut = v(r.xAt(side), 0, side);
        var foot = {};
        Object.keys(fig).forEach(function (key) {
          foot[key] = fig[key];
        });
        foot.pts = [r.a, cut];
        foot.piece = "foot";
        figures.push(foot);
        fig.pts = [cut, r.b];
        fig.sortAt = lerp(r.a, r.b, 0.5);
      }
      // a bowsprit through her stem: what lies in her and in her beak, down to her fore mast, is a
      // piece of its own sorted at its own middle, so that her near bow is drawn over it
      if (r.inboard) {
        var within = {};
        Object.keys(fig).forEach(function (key) {
          within[key] = fig[key];
        });
        within.pts = [r.inboard, r.clear];
        fig.pts = [r.clear, r.b];
        within.piece = "heel";
        figures.push(within);
      }
      figures.push(fig);
    });

    function quadArea(p) {
      // planar-ish quad area by two triangles
      function tri(a, b, c) {
        return 0.5 * len(cross(sub(b, a), sub(c, a)));
      }
      return tri(p[0], p[1], p[2]) + tri(p[0], p[2], p[3]);
    }

    /** A four-cornered sail: head A->B, then leech B->C, foot C->D, leech D->A.
     *  Returns a 3D path: [[P], [C, P], ...] with quadratic control points. */
    function quadSail(corners, normal, dyn, depthHint) {
      var A = corners[0], B = corners[1], C = corners[2], D = corners[3];
      var depth = depthHint || len(sub(D, A));
      var width = len(sub(B, A));
      // control points sit at twice the offset: a quadratic curve peaks halfway to its control;
      // each edge bellied no more than BELLY of its own length (`edgeControl`, package 90)
      var ref = Math.min(depth, width);
      var belly = [0, 0, 0];
      if (DRAWING[dyn.state]) belly = mul(bellyDirection(normal, wind), 2 * BELLY * ref);
      var midBC = edgeControl(B, C, belly, ref);
      var midCD = add(edgeControl(C, D, belly, ref), DRAWING[dyn.state] ? footSag(C, D, depth) : [0, 0, 0]);
      var midDA = edgeControl(D, A, belly, ref);
      return [[A], [lerp(A, B, 0.5), B], [midBC, C], [midCD, D], [midDA, A]];
    }

    /** A goose-winged course or topsail: the triangle head (lee yardarm to weather
     *  yardarm), weather leech down to the weather clew, and the foot rising from the
     *  weather clew to the lee clew hauled up at the lee yardarm. */
    function gooseWingPath(corners, normal, tackSide, depth) {
      var t = gooseWingTriangle(corners, tackSide);
      var lee = t[0], weather = t[1], clew = t[2];
      var ref = Math.min(depth, len(sub(weather, lee)));
      var belly = mul(bellyDirection(normal, wind), 2 * BELLY * ref);
      return [[lee], [lerp(lee, weather, 0.5), weather], [edgeControl(weather, clew, mul(belly, 0.5), ref), clew], [edgeControl(clew, lee, belly, ref), lee]];
    }

    /** A bundle along a spar from a to b: a thin lens. */
    function bundle(a, b, thickness) {
      var down = v(0, 0, -thickness);
      var up = v(0, 0, thickness * 0.4);
      return [[a], [add(lerp(a, b, 0.5), down), b], [add(lerp(a, b, 0.5), up), a]];
    }

    /** A sail hauled up in its gear: hanging IN_GEAR_DEPTH of its depth in festoons. */
    function gathered(A, B, depth, hang) {
      var dir = norm(sub(B, A));
      var w = len(sub(B, A));
      var n = 3;
      var path = [[A], [lerp(A, B, 0.5), B]];
      var down = mul(hang, depth * IN_GEAR_DEPTH);
      var prev = B;
      for (var i = 1; i <= n; i++) {
        var t = 1 - i / n;
        var p = add(add(A, mul(dir, w * t)), i === n ? [0, 0, 0] : down);
        var c = add(lerp(prev, p, 0.5), mul(hang, depth * IN_GEAR_DEPTH * 0.6));
        path.push([c, p]);
        prev = p;
      }
      return path;
    }

    /** A torn outline of the same quad. */
    function torn(corners) {
      var A = corners[0], B = corners[1], C = corners[2], D = corners[3];
      var path = [[A], [lerp(A, B, 0.5), B]];
      var steps = 5;
      for (var i = 1; i <= steps; i++) {
        var t = i / steps;
        var p = lerp(B, C, t * 0.6);
        var jag = mul(sub(A, B), (i % 2 ? 0.06 : -0.02));
        path.push([add(lerp(B, C, (t - 0.5 / steps) * 0.6), jag), p]);
      }
      for (var j = 1; j <= steps; j++) {
        var u = j / steps;
        var q = lerp(D, A, 0.4 + u * 0.6);
        var jag2 = mul(sub(B, A), (j % 2 ? 0.05 : -0.02));
        path.push([add(lerp(D, A, 0.4 + (u - 0.5 / steps) * 0.6), jag2), q]);
      }
      return path;
    }

    /** Drooping, for a wrecked sail: one clew fallen. */
    function drooping(corners) {
      var A = corners[0], B = corners[1], C = corners[2], D = corners[3];
      var fall = v(0, 0, -0.4 * len(sub(D, A)));
      var C2 = add(C, fall);
      return [[A], [lerp(A, B, 0.5), B], [add(lerp(B, C2, 0.5), mul(fall, 0.3)), C2], [lerp(C2, D, 0.5), D], [lerp(D, A, 0.5), A]];
    }

    function sailFigure(spec, dyn, corners, normal, spar, depth) {
      var fig = {
        kind: "sail",
        id: spec.id,
        cls: spec.class,
        state: dyn.state,
        backed: dyn.backed,
        reefs: dyn.reefs,
        busy: !!busy[spec.id],
      };
      if (dyn.state === "furled") {
        fig.path = bundle(spar.a, spar.b, 0.25 + 0.03 * len(sub(spar.b, spar.a)));
      } else if (dyn.state === "in_the_gear") {
        fig.path = gathered(corners[0], corners[1], depth, norm(sub(corners[3], corners[0])));
      } else if (dyn.state === "blown_out") {
        fig.path = torn(corners);
      } else if (dyn.state === "wrecked") {
        fig.path = drooping(corners);
      } else {
        fig.path = quadSail(corners, normal, dyn, depth);
      }
      fig.corners = corners;
      fig.centre = centroid(corners); // its place along the view axis (project)
      return fig;
    }

    /** A staysail whose cloth reaches from one side of a lower mast to the other, cut at
     *  the mast into the part forward and the part abaft, each with its own centre, so
     *  that the mast can be drawn between them; any other sail as it is. */
    function piecesAtMast(fig) {
      if (!(fig.stay || fig.cutMast) || !fig.path) return [fig];
      var pts = flattenPath(fig.path);
      var minX = Infinity, maxX = -Infinity;
      pts.forEach(function (p) {
        minX = Math.min(minX, p[0]);
        maxX = Math.max(maxX, p[0]);
      });
      var cutAt = fig.cutMast ? [fig.cutMast] : lowerMasts; // a lug at its own mast (package 57)
      for (var i = 0; i < cutAt.length; i++) {
        var m = cutAt[i];
        var mx = m.xAt ? m.xAt(fig.centre[2]) : m.x;
        if (mx <= minX + 0.3 || mx >= maxX - 0.3) continue;
        var halves = splitAtX(pts, mx);
        // package 90 (nudge 93): each piece drawn with its curves (`splitPathAtX`); its centre,
        // which places it along the view axis, and its share of the view's bounds from its
        // outline sampled, as before (a curve's control stands off it, past the frame on the
        // yawl's lug seen from ahead heeled, which would rescale the view while the lug is set)
        var parts = splitPathAtX(fig.path, mx);
        var out = [];
        halves.forEach(function (poly, k) {
          if (poly.length < 3 || parts[k].length < 2) return;
          var piece = {};
          Object.keys(fig).forEach(function (key) {
            piece[key] = fig[key];
          });
          piece.path = parts[k];
          piece.sampled = poly; // its outline sampled, which holds its share of the view (`project`)
          piece.centre = centroid(poly);
          piece.piece = k === 0 ? "forward" : "abaft";
          piece.mast = m.id;
          piece.cut = mx; // the mast's x at the sail's centre height, where it is cut
          // package 135 (step 1): the whole sail's path, which the WebGL view (shipgl.js) draws
          // once, its depth buffer sorting it against the mast pixel by pixel; the SVG reads none
          piece.whole = fig.path;
          out.push(piece);
        });
        return out.length ? out : [fig];
      }
      return [fig];
    }

    function reefFraction(spec, dyn) {
      var bands = spec.reef_bands || 0;
      var reefs = Math.min(Math.max(dyn.reefs || 0, 0), bands);
      return Math.max(1 - (spec.reef_factor || 0) * reefs, 0.2);
    }

    /** A square sail's corners from its file (package 37n; CLEW_SPREAD, HEAD_SPREAD):
     *  [larboard head, starboard head, starboard clew, larboard clew], the head along its
     *  yard where the yard is now and the clews at the arms of the yard below where that is
     *  now; and the depth it is reckoned by for its belly and its festoons, its own between
     *  the yards at their hoists, less the reefs. A sail with no yard below hangs from its
     *  yard as deep as its area over its breadth, less the reefs (a course's reef bands are
     *  at its head: its foot rises). A sprit topsail, between two yards under the bowsprit
     *  (package 75, the 64's stage B; Ext §6.2, risk 9): its depth is the slant between the
     *  yards, along which the sail lies, not the heights between them.
     *  A sail over a yard crossed only for a flying sail (`crossedForFlying`: the tartane's
     *  topsail over her tréou's yard) was cut for her plain sail, when that yard is on deck:
     *  its head as cut with no yard below, HEAD_SPREAD of its yard, and its own depth the area
     *  over that. With the yard crossed and standing its clews are sheeted down to it, by its
     *  sheets to the yard's arms, but are not cut to reach them: they come down onto the yard
     *  spread from the sail's own breadth toward CLEW_SPREAD of the yard by the share of the
     *  gap its own depth falls short of (T-v5, the owner's note of 2026-12-05). The head is
     *  not narrowed to the file's area: the sail is drawn larger than it counts by what the
     *  sheeting stretches it. Before, the head was solved from the area against the clews at
     *  the arms, as for a sail cut to the yard below, and clamped at half its yard. */
    function squareCut(spec, dyn, Y) {
      var L = Y.half * 2;
      var belowId = yardBelowId[Y.id];
      var B = belowId ? spars[belowId] : null;
      var gap = belowId ? (Y.spec.height_m || 0) - (sparSpecs[belowId].height_m || 0) : 0;
      // package 90 (V2): only a yard below that stands takes the clews (`standsBelow`)
      if (standsBelow(B) && gap > 0.5) {
        var along = underBowsprit(Y.spec) ? len(sub(Y.centre, B.centre)) : gap;
        var foot = CLEW_SPREAD * B.half * 2;
        var head = Math.min(Math.max((2 * spec.area_m2) / along - foot, 0.5 * L), L);
        if (crossedForFlying(belowId)) {
          var own = HEAD_SPREAD * L;
          var shortOf = 1 - spec.area_m2 / Math.max(own, 1) / along; // the share it falls short
          head = own;
          foot = Math.min(own + (foot - own) * Math.min(Math.max(shortOf, 0), 1), foot);
        }
        // the clews at the yard below's arms; where that yard is lowered further than the
        // sail reaches (a topgallant set over a topsail on the cap), at the sail's own depth
        var reach = Y.centre[2] - gap * reefFraction(spec, dyn);
        var fc = B.centre[2] >= reach - 0.05 ? B.centre : v(B.centre[0], B.centre[1], reach);
        return {
          corners: [sub(Y.centre, mul(Y.arm, head / 2)), add(Y.centre, mul(Y.arm, head / 2)), add(fc, mul(B.arm, foot / 2)), sub(fc, mul(B.arm, foot / 2))],
          depth: along * reefFraction(spec, dyn),
          head: head,
          foot: foot,
        };
      }
      var spread = HEAD_SPREAD * L;
      var bare = bareFoot(Y.spec);
      if (bare) {
        // over a bare yard the file does not carry: the foot where that yard is, as broad as
        // the area leaves over the depth at the hoist
        var wide = Math.min(Math.max((2 * spec.area_m2) / bare.depth - spread, spread), 2 * L);
        var fx = Y.parent && Y.parent.xAt ? Y.parent.xAt(bare.z) : Y.x;
        var fc = v(fx, 0, bare.z);
        return {
          corners: [sub(Y.centre, mul(Y.arm, spread / 2)), add(Y.centre, mul(Y.arm, spread / 2)), add(fc, mul(Y.arm, wide / 2)), sub(fc, mul(Y.arm, wide / 2))],
          depth: bare.depth * reefFraction(spec, dyn),
          head: spread,
          foot: wide,
        };
      }
      var deep = (spec.area_m2 / Math.max(spread, 1)) * reefFraction(spec, dyn);
      var a = sub(Y.centre, mul(Y.arm, spread / 2));
      var b = add(Y.centre, mul(Y.arm, spread / 2));
      var down = v(0, 0, -deep);
      return { corners: [a, b, add(b, down), add(a, down)], depth: deep, head: spread, foot: spread };
    }

    graph.sails.forEach(function (spec) {
      var dyn = sailDyn(spec);
      var roles = spec.roles || {};
      var cls = spec.class;
      if (dyn.state === "unbent") return; // nothing on the yard: the sail is in the sail room
      if (sentDownFlying(spec)) return; // package 57: sent down on deck with its yard
      var onDeck = Object.keys(roles).some(function (role) {
        var target = roles[role];
        var sp = spars[target] || (lineOf[target] ? spars[lineOf[target].of] : null);
        return sp ? sentDown(sp) : false;
      });
      if (onDeck) return; // sent down with its spar
      if (cls === "lateen" && spec.cut_at_mast) {
        // package 75 (B5.2; Ext §6.1): the mizen course cut at the mast, on its corners swung
        // about the mast (`mastCut`), its luff on the mast and its head along its yard. The
        // reef raises the foot as a gaff sail's does: the tack up the mast and the clew with
        // it. Brailed up in the gear, it is gathered to the mast and up under the yard;
        // furled, a bundle along the yard's after part, aloft (Falconer 1780, YARD).
        // B5.5 (Ext §17.6): the driver, cut at the mast and spread on its boom, in the same
        // way: its throat and peak on its corners swung about the mast, the head straight
        // along the yard's line and on beyond the yard's peak; its tack at the boom's jaws and
        // its clew along the boom at the file's foot, the boom swung by its sheet as a gaff
        // sail's is; no reef (Steel names none in the driver). Brailed in the gear as the
        // course is; furled, a bundle along its head, the yard's after part and the driver yard
        var mcs = mastCut(spec, function (mid) {
          return spars[mid];
        });
        if (!mcs) return;
        var mp = mcs.pts; // tack, throat, peak, clew
        var rfc = reefFraction(spec, dyn);
        var tackC = lerp(mp[0], mp[1], 1 - rfc);
        var clewC = add(mp[3], v(0, 0, tackC[2] - mp[0][2]));
        var BmC = roles.boom ? spars[roles.boom] : null;
        if (BmC && BmC.dir) {
          tackC = BmC.a;
          clewC = add(BmC.a, mul(BmC.dir, Math.min(len(sub(mp[3], mp[0])), len(sub(BmC.b, BmC.a)))));
        }
        var luffC = len(sub(mp[1], tackC));
        var cfig = sailFigure(spec, dyn, [mp[1], mp[2], clewC, tackC], mcs.normal, spars[roles.yard] || mcs.mast, luffC);
        cfig.mastId = mcs.mast.id;
        cfig.clewAt = clewC; // where its sheet is drawn from
        // its luff is laced to the mast (Falconer 1780; Ext §3.4), so it does not belly as a leech
        // does: drawn it stood a metre off the mast (the 64's course and driver, measured)
        if (cfig.path.length === 5) cfig.path[4] = [lerp(tackC, mp[1], 0.5), mp[1]];
        // Steel's driver yard, which "expands the head of the driver without the peek of the
        // gaff" (Steel 1794 vol. I, OCR l. 20863), is not filed as a spar: it goes aloft with
        // the sail and comes down with it. Beyond the mizen yard's peak the head is drawn on
        // it, a spar line drawn with the sail; its inner part lies along the mizen yard and is
        // drawn as it
        var Yc = spars[roles.yard];
        var driverYard = null;
        if (BmC && Yc && Yc.cutAtMast && len(sub(mp[2], Yc.truss)) > len(sub(Yc.b, Yc.truss))) {
          driverYard = { kind: "spar", id: spec.id, cls: "driver_yard", of: spec.id, state: "sound", pts: [Yc.b, mp[2]], busy: !!busy[spec.id], mastId: mcs.mast.id, centre: lerp(Yc.b, mp[2], 0.5) };
        }
        if (dyn.state === "furled") {
          cfig.path = bundle(mp[1], mp[2], 0.35);
        } else if (dyn.state === "in_the_gear") {
          var upC = lerp(mp[1], mp[0], IN_GEAR_DEPTH); // the foot hauled up the mast
          var underC = lerp(mp[1], mp[2], IN_GEAR_DEPTH); // and the leech in under the yard
          cfig.path = [[mp[1]], [lerp(mp[1], underC, 0.5), underC], [add(lerp(underC, upC, 0.5), mul(mcs.aft, 0.8)), upC], [lerp(upC, mp[1], 0.5), mp[1]]];
          // the clew brailed in with the foot and the leech: on the bundle's after side, the
          // middle of the curve between them, not where it stood with the sail set
          cfig.clewAt = add(lerp(underC, upC, 0.5), mul(mcs.aft, 0.4));
        }
        figures.push(cfig);
        if (driverYard) figures.push(driverYard);
      } else if (cls === "square" || cls === "lug" || cls === "lateen") {
        var Y = spars[roles.yard];
        if (!Y || !Y.arm) return;
        var corners, depth;
        if (cls === "square") {
          // from the file's figures (package 37n): squareCut
          var cut = squareCut(spec, dyn, Y);
          corners = cut.corners;
          depth = cut.depth;
        } else if (wholeLateen(spec) && Y.pivot) {
          // package 90 (V1): a whole lateen on its cut (`lateenCut`), three-cornered, its head along
          // its yard, on its side of the mast and against it on the bad hand; set, drawing its
          // cloth to the side it lies on. In its gear, brailed up under its yard aloft, its
          // festoons straight down by the gear's share of its depth square to the yard, the clew in
          // the after festoon (the settee's rule); furled, a bundle along its head aloft; shifted
          // round its mast, a bundle along its yard peaked up (`Y.peaked`), its sheet not drawn
          var wc = lateenCut(spec, function (mid) {
            return spars[mid];
          }, false);
          var wp = wc.pts; // tack, throat, peak, clew
          var wfig = sailFigure(spec, dyn, [wp[1], wp[2], wp[3], wp[0]], wc.normal, Y, len(sub(wp[2], wp[3])));
          if (Y.peaked) {
            wfig.path = bundle(wc.peaked.throat, wc.peaked.peak, 0.35);
            wfig.peaked = true;
            wfig.corners = [wc.peaked.throat, wc.peaked.peak, wc.peaked.peak, wc.peaked.throat];
            wfig.centre = lerp(wc.peaked.throat, wc.peaked.peak, 0.5);
          } else if (dyn.state === "furled") {
            wfig.path = bundle(wp[1], wp[2], 0.3);
          } else if (dyn.state === "in_the_gear") {
            var headW = sub(wp[2], wp[1]);
            var deepW = len(cross(headW, sub(wp[3], wp[1]))) / Math.max(len(headW), 1e-9);
            wfig.path = gathered(wp[1], wp[2], deepW, [0, 0, -1]);
            wfig.clewAt = add(lerp(wp[1], wp[2], 2 / 3), v(0, 0, -deepW * IN_GEAR_DEPTH));
          }
          wfig.cloth = wc.cloth;
          // cut at its mast for the painter while it stands about it; peaked, it is abaft it
          wfig.cutMast = Y.peaked ? null : wc.pivotMast;
          wfig.mastId = wc.pivotMast ? wc.pivotMast.id : null;
          piecesAtMast(wfig).forEach(function (f) {
            figures.push(f);
          });
          return;
        } else if ((cls === "lug" || cls === "lateen") && spec.corners_m) {
          // package 57: a lug from its cut, on its side of the mast (`lugCut`); and a whole
          // lateen with its cut (package 75, B5.2; Ext §6.1), as a standing lug on its lee side
          var lcut = lugCut(spec, function (mid) {
            return spars[mid];
          });
          var lp = lcut.pts; // tack, throat, peak, clew
          var lfig = sailFigure(spec, dyn, [lp[1], lp[2], lp[3], lp[0]], lcut.normal, Y, len(sub(lp[2], lp[3])));
          if (lcut.onDeck) lfig.path = bundle(lp[1], lp[2], 0.3);
          if (spec.settee) {
            // package 75 (B5.4; Ext §6.3): a settee clewed up hangs in its gear under its yard
            // aloft, its festoons straight down by the gear's share of its depth square to the
            // yard (the clew's distance from the head), not of its leech, which near the slings
            // would bring it down almost to the tack; its clew hauled up in the after festoon,
            // where its sheet is drawn from. Furled, a bundle along the yard aloft; lowered, on
            // deck as a lug. Its sheet goes to its block (`lugCut`)
            if (!lcut.onDeck && dyn.state === "in_the_gear") {
              var headS = sub(lp[2], lp[1]);
              var deepS = len(cross(headS, sub(lp[3], lp[1]))) / Math.max(len(headS), 1e-9);
              lfig.path = gathered(lp[1], lp[2], deepS, [0, 0, -1]);
              lfig.clewAt = add(lerp(lp[1], lp[2], 2 / 3), v(0, 0, -deepS * IN_GEAR_DEPTH));
            }
            lfig.block = lcut.block;
          }
          lfig.cutMast = lcut.pivotMast;
          lfig.mastId = lcut.pivotMast ? lcut.pivotMast.id : null;
          piecesAtMast(lfig).forEach(function (f) {
            figures.push(f);
          });
          return;
        } else {
          // a lug or a lateen: from its yard's ends, its area over the yard
          var L = Y.half * 2;
          depth = (spec.area_m2 / Math.max(L, 1)) * reefFraction(spec, dyn);
          var down = v(0, 0, -depth);
          corners = [Y.a, Y.b, add(Y.b, down), add(Y.a, down)];
        }
        if (dyn.state === "goose_winged") {
          // the lee clew hauled up to the yard, the weather clew sheeted home: a triangle
          // from the weather clew to the yard, its foot rising to the lee yardarm (spec M3
          // §9 item 13; physics/sails.py: half the area, its centre out to weather)
          corners = gooseWingOf(corners, tack);
          var gw = sailFigure(spec, dyn, corners, Y.normal, Y, depth);
          gw.path = gooseWingPath(corners, Y.normal, tack, depth);
          gw.centre = gooseWingCentre(corners, tack);
          figures.push(gw);
          return;
        }
        var sqFig = sailFigure(spec, dyn, corners, Y.normal, Y, depth);
        // sorted against its mast; a sail under the bowsprit or the jib-boom at its own centre
        // (package 75, B5.3)
        sqFig.mastId = Y.parent && !underBowsprit(Y.spec) ? Y.parent.id : null;
        figures.push(sqFig);
      } else if (cls === "gaff" || cls === "sprit") {
        var M = spars[roles.mast];
        var G = spars[roles.gaff || roles.sprit];
        var Bm = roles.boom ? spars[roles.boom] : null;
        if (!M || !G) return;
        var throat = G.a;
        var peak = G.b;
        var footZ = Bm ? Bm.a[2] : deck + LOOSE_FOOT_HEIGHT_M;
        var luff = throat[2] - footZ;
        var raise = luff * (1 - reefFraction(spec, dyn));
        var tackPt = v(M.x, 0, footZ + raise);
        var clew;
        var cutG = Bm && Bm.dir && cls === "gaff" ? gaffCutOn(roles.gaff) : null;
        if (cutG) {
          // her spanker on its file's cut: its head and foot the file's along the gaff and the
          // boom, which it does not fill, its tack at the jaws. By the fixed rule it was drawn 215
          // m2 against the filed 191, its peak 1.6 m farther aft (the razee, measured)
          var gaffL = len(sub(G.b, G.a));
          peak = lerp(G.a, G.b, Math.min(cutG.head / gaffL, 1));
          tackPt = add(Bm.a, v(0, 0, raise));
          clew = add(add(Bm.a, mul(Bm.dir, Math.min(cutG.foot, len(sub(Bm.b, Bm.a))))), v(0, 0, raise));
        } else if (Bm) {
          clew = add(Bm.b, v(0, 0, raise));
        } else {
          // loose-footed: the clew from the area, in the plane of the sail
          var px = len(sub(v(peak[0], peak[1], 0), v(throat[0], throat[1], 0)));
          var c = (2 * spec.area_m2 - px * (throat[2] - footZ)) / Math.max(peak[2] - footZ, 1);
          c = Math.max(Math.min(c, (G.spec.length_m || 5) * 2.5), 1);
          clew = add(v(M.x, 0, footZ + raise), mul(G.dir, c));
        }
        var normalG = cross(G.dir, [0, 0, 1]);
        var cornersG = [throat, peak, clew, tackPt];
        var fig = sailFigure(spec, dyn, cornersG, normalG, Bm || M, luff);
        fig.mastId = M.id;
        // her spanker's foot is laced along its boom, which clears her taffrail by a centimetre
        // (the lead's ruling of 2026-10-30): no sag below it, and furled it lies on the boom. By
        // the rule for the rest the foot hung 0.62 m under the boom and the bundle 0.35 m, through
        // her taffrail (the razee, measured)
        if (cutG && DRAWING[dyn.state]) fig.path[3][0] = sub(fig.path[3][0], footSag(clew, tackPt, luff));
        if (dyn.state === "furled") {
          var bundleT = 0.3 + 0.02 * (Bm ? Bm.spec.length_m || 0 : 0);
          fig.path = cutG
            ? [[Bm.a], [add(lerp(Bm.a, Bm.b, 0.5), v(0, 0, bundleT)), Bm.b], [lerp(Bm.a, Bm.b, 0.5), Bm.a]]
            : Bm ? bundle(Bm.a, Bm.b, bundleT) : bundle(v(M.x, 0.15, footZ), v(M.x, 0.15, throat[2]), 0.5);
        } else if (dyn.state === "in_the_gear") {
          // brailed in to the mast: a narrow gathered shape along the luff
          var brailW = 0.25;
          fig.path = [[throat], [lerp(throat, peak, 0.15), lerp(throat, peak, brailW)], [add(lerp(lerp(throat, peak, brailW), lerp(tackPt, clew, brailW), 0.5), mul(G.dir, 0.8)), lerp(tackPt, clew, brailW)], [lerp(lerp(tackPt, clew, brailW), tackPt, 0.5), tackPt], [lerp(tackPt, throat, 0.5), throat]];
        }
        figures.push(fig);
      } else if (cls === "jibheaded") {
        var stay = roles.stay ? stayFoot[roles.stay] : null;
        var Mm = roles.mast ? spars[roles.mast] : null;
        var head, tackJ, clewJ, along, normalJ, sparFor;
        var nockJ = null;
        if (spec.corners_m && spec.corners_m.length >= 3) {
          // package 57: a staysail cut as its file has it (Steel's shapes: a triangle, or
          // four-sided with a bunt), its head on the stay and its tack fast, the clew swung
          // to leeward about the tack by the sheet
          var cm = spec.corners_m;
          var four = cm.length === 4;
          var tq = cm[0], pq = four ? cm[2] : cm[1], cq = four ? cm[3] : cm[2];
          tackJ = v(tq[0], 0, deck + tq[1]);
          head = v(pq[0], 0, deck + pq[1]);
          if (four) nockJ = v(cm[1][0], 0, deck + cm[1][1]);
          along = sheetDirection(dyn.sheet_angle, tack);
          clewJ = add(add(tackJ, mul(along, Math.abs(cq[0] - tq[0]))), v(0, 0, cq[1] - tq[1]));
          normalJ = cross(along, norm(sub(head, nockJ || tackJ)));
          sparFor = { a: tackJ, b: lerp(tackJ, head, 0.35) };
        } else if (stay && stay.abaft) {
          // a jib-headed sail on a stay with no run (the storm mizzen), from its file: a
          // right-angled triangle whose luff stands up the stay from its tack and whose foot
          // runs aft towards the taffrail ("the foot is extended towards the taffarel by a
          // sheet", Steel 1794, 'Storm mizen'). The file's centre is the triangle's centroid,
          // so the foot is three times its distance abaft the stay's foot, the luff is twice
          // the area over the foot, and the tack lies a third of the luff below the centre.
          var Sa = stay.head, Fa = stay.foot;
          var upA = sub(Sa, Fa);
          var footLen = Math.max(3 * (Fa[0] + STAY_ABAFT_M - (spec.x_m || 0)), 1);
          var luffA = (2 * spec.area_m2) / footLen;
          var tackZ = Math.max((spec.centre_height_m || 0) - luffA / 3, Fa[2] + 0.3);
          var headZ = Math.min(tackZ + luffA, Sa[2]);
          var rise = Math.max(upA[2], 0.1);
          tackJ = add(Fa, mul(upA, (tackZ - Fa[2]) / rise));
          head = add(Fa, mul(upA, (headZ - Fa[2]) / rise));
          along = sheetDirection(dyn.sheet_angle, tack);
          clewJ = add(tackJ, mul(along, footLen));
          normalJ = cross(along, norm(upA));
          sparFor = { a: tackJ, b: lerp(tackJ, head, 0.35) };
        } else if (stay) {
          var S = stay.head, F = stay.foot;
          var up = sub(S, F);
          var f = JIB_LUFF_FRACTION * reefFraction(spec, dyn);
          tackJ = add(F, mul(up, stay.onStem ? stemTackFraction(F, up, f) : JIB_TACK_FRACTION));
          head = add(F, mul(up, f));
          var luffLen = len(sub(head, tackJ));
          var horiz = len(v(up[0], up[1], 0));
          var theta = Math.atan2(up[2], Math.max(horiz, 0.1));
          var b = (2 * spec.area_m2) / Math.max(luffLen * Math.sin(Math.max(theta, 0.2)), 1);
          b = Math.min(b, Math.max(luffLen * 0.9, 2));
          along = sheetDirection(dyn.sheet_angle, tack);
          clewJ = add(tackJ, mul(along, b));
          normalJ = cross(along, norm(up));
          sparFor = { a: F, b: lerp(F, S, 0.3) };
        } else if (Mm) {
          head = Mm.head;
          tackJ = Mm.foot;
          var gaffBelow = null;
          graph.spars.forEach(function (s) {
            if (s.class === "gaff" && Mm.parent && s.parent === Mm.parent.id) gaffBelow = spars[s.id];
          });
          along = gaffBelow ? gaffBelow.dir : sheetDirection(dyn.sheet_angle, tack);
          if (gaffBelow) {
            clewJ = gaffBelow.b;
          } else {
            var luff2 = head[2] - tackJ[2];
            clewJ = add(tackJ, mul(along, (2 * spec.area_m2) / Math.max(luff2, 1)));
          }
          normalJ = cross(along, [0, 0, 1]);
          sparFor = { a: tackJ, b: lerp(tackJ, head, 0.35) };
        } else {
          return;
        }
        var figJ = {
          kind: "sail",
          id: spec.id,
          cls: cls,
          state: dyn.state,
          backed: dyn.backed,
          reefs: dyn.reefs,
          busy: !!busy[spec.id],
          corners: [tackJ, head, clewJ],
          centre: centroid([tackJ, head, clewJ]),
          stay: roles.stay || null,
        };
        if (dyn.state === "furled" || GATHERED[dyn.state]) {
          figJ.path = bundle(sparFor.a, sparFor.b, 0.35);
        } else if (dyn.state === "blown_out") {
          figJ.path = torn([tackJ, head, clewJ, lerp(clewJ, tackJ, 0.5)]);
        } else if (dyn.state === "wrecked") {
          figJ.path = [[tackJ], [lerp(tackJ, head, 0.5), head], [add(lerp(head, clewJ, 0.5), v(0, 0, -2)), add(clewJ, v(0, 0, -1.5))], [lerp(clewJ, tackJ, 0.5), tackJ]];
        } else {
          // its leech and its foot each bellied no more than BELLY of its own length (`edgeControl`)
          var refJ = Math.min(len(sub(clewJ, tackJ)), len(sub(head, tackJ)));
          var bellyJ = dyn.state === "set" ? mul(bellyDirection(normalJ, wind), 2 * BELLY * refJ) : [0, 0, 0];
          var leechJ = edgeControl(head, clewJ, bellyJ, refJ);
          var footJ = edgeControl(clewJ, tackJ, mul(bellyJ, 0.6), refJ);
          figJ.path = [[tackJ], [lerp(tackJ, head, 0.5), head], [leechJ, clewJ], [footJ, tackJ]];
          if (nockJ) {
            // four-sided: the head from the nock to the peak along the stay, the bunt from
            // the tack up to the nock
            figJ.path = [[nockJ], [lerp(nockJ, head, 0.5), head], [leechJ, clewJ], [footJ, tackJ], [lerp(tackJ, nockJ, 0.5), nockJ]];
            figJ.centre = centroid([tackJ, nockJ, head, clewJ]);
          }
        }
        // a staysail that crosses a mast is drawn in two parts, each in its own place along
        // the view axis (spec M0-M2 §12 item 9)
        piecesAtMast(figJ).forEach(function (f) {
          figures.push(f);
        });
      } else if (cls === "studding") {
        var boom = spars[roles.boom];
        var Yd = roles.yard ? spars[roles.yard] : null;
        if (!boom) return;
        if (dyn.state === "furled") return; // a studding sail not set is below, on deck
        var Lb = boom.spec.length_m || 5;
        var normalS = boom.normal || [1, 0, 0];
        var cornersS;
        if (spec.centre_height_m < Math.min(boom.a[2], boom.b[2])) {
          // a save-all or a water sail: spread under its boom, the head along its outer
          // part, the foot down near the water (the ship files' shapes)
          var hA = lerp(boom.a, boom.b, 1 - UNDER_BOOM_HEAD);
          var hB = boom.b;
          cornersS = [hA, hB, v(hB[0], hB[1], WATER_SAIL_FOOT_M), v(hA[0], hA[1], WATER_SAIL_FOOT_M)];
          if (boom.dir) normalS = cross(boom.dir, [0, 0, 1]);
        } else if (Yd && Yd.arm) {
          var ss2 = sideSign(spec.side);
          var headA = ss2 > 0 ? Yd.b : Yd.a;
          cornersS = [headA, add(headA, mul(boom.arm || [0, 1, 0], ss2 * Lb)), boom.b, boom.a];
        } else if (boom.dir) {
          // the ringtail: outside the gaff sail's after leech, from the gaff end down to the
          // boom end, its foot on the ringtail boom (Kipping 1847, 'Ringtail Sails')
          var hostBoom = spars[boom.spec.parent];
          var host = ((hostBoom && sailsBySpar[hostBoom.id]) || []).filter(function (s) {
            return s.class === "gaff" || s.class === "sprit";
          })[0];
          var Gh = host ? spars[(host.roles || {}).gaff] : null;
          var clewH = hostBoom ? hostBoom.b : boom.a;
          var peakH = Gh ? Gh.b : add(clewH, v(0, 0, spec.area_m2 / Math.max(Lb, 1)));
          var deep = Math.max(peakH[2] - clewH[2], 1);
          var headW = Math.max((2 * spec.area_m2) / deep - Lb, 0.5);
          cornersS = [peakH, add(peakH, mul(boom.dir, headW)), boom.b, clewH];
          normalS = cross(boom.dir, [0, 0, 1]);
        } else {
          var hZ = boom.a[2] + spec.area_m2 / Math.max(Lb, 1);
          cornersS = [v(boom.a[0], boom.a[1], hZ), v(boom.b[0], boom.b[1], hZ), boom.b, boom.a];
        }
        var depthS = Math.max(cornersS[0][2] - cornersS[3][2], 0.5);
        figures.push(sailFigure(spec, dyn, cornersS, normalS, boom, depthS));
      }
    });

    // -- braces and sheets ----------------------------------------------------------

    var sailFigById = {};
    figures.forEach(function (f) {
      if (f.kind === "sail") sailFigById[f.id] = f;
    });
    var beam = hull.beam_m || 8;

    /** The nearest lower mast more than half a metre abaft x, the yard `Y`'s own lower mast not
     *  among them. Package 90 (the Concepcion's report, §C.2): a yard is slung before its mast
     *  (YARD_BEFORE_MAST_OF_BEAM), and where its mast stands upright, or nearly, and her beam is
     *  broad, it hangs more than half a metre forward of that mast's foot, and its braces led to
     *  its own mast: her nine yards' (her mizzen yards' up her own mizzen, 24.1 to 27.3 m, not to
     *  her rail), and the fore yards' of the 74, the 64 and the razee, 0.50 to 0.71 m forward of
     *  their fore mast's foot (to it, not to the main mast). */
    function mastAftOf(x, Y) {
      var own = Y;
      while (own && own.parent) own = own.parent;
      var best = null;
      lowerMasts.forEach(function (m) {
        if (m !== own && m.x < x - 0.5 && (best === null || m.x > best.x)) best = m;
      });
      return best;
    }
    // the yard below on the same mast by the file's heights (package 37n), whatever their
    // hoists now; it was the nearest yard below within half a metre fore and aft, which a
    // raked mast's yards could miss
    function yardBelow(Y) {
      var id = yardBelowId[Y.id];
      var B = id ? spars[id] : null;
      return standsBelow(B) ? B : null; // package 90 (V2): not one on deck with its flying sail
    }

    graph.lines.forEach(function (ln) {
      var state = (snapLines[ln.id] || {}).state || ln.state || "belayed";
      if (ln.class === "stay") {
        // the stays of a bowsprit through her stem (`throughStem`): each head stay from its
        // masthead to its sail's tack, and the bobstay from the spar's end to the beak's point
        // (the owner's V-g48), while both stand. No other ship's standing rigging is drawn
        var sprit = headRig[0], knee = profile && profile.head_m, foot = stayFoot[ln.id];
        function stands(q) {
          return q && !sentDown(q) && q.state !== "wrecked";
        }
        if (!sprit || !sprit.inboard || !stands(sprit) || !stands(spars[ln.of])) return;
        var ends = null;
        if (foot && foot.tacked) ends = [foot.head, foot.foot];
        else if (ln.of === sprit.id && knee && knee.length) {
          var point = knee[knee.length - 1];
          ends = [sprit.b, v(point[0], 0, point[1])];
        }
        if (!ends) return;
        if (state === "parted") ends[1] = add(ends[0], v(-1.5, 0, -2.5));
        figures.push({ kind: "line", id: ln.id, cls: "stay", of: ln.of, state: state, pts: ends, busy: false });
      } else if (ln.class === "brace") {
        var Y = spars[ln.of];
        if (!Y || !Y.arm || sentDown(Y) || Y.onDeck) return;
        var ss = sideSign(ln.side);
        var from = ss > 0 ? Y.b : Y.a;
        var m = mastAftOf(Y.x, Y);
        var to = m ? v(m.x, ss * 0.3, Math.min(Y.centre[2], m.head[2] - 1)) : sideEnd(ss, Y.x - Y.half * 0.8);
        if (underBowsprit(Y.spec) && lowerMasts.length) {
          // package 75 (B5.3; Ext §6.2): a yard under the bowsprit or the jib-boom is braced
          // up to the fore top (Lavery I30), not level aft
          var foreM = lowerMasts[0];
          var topZ = foreM.head[2] - FORE_TOP_BELOW_HEAD_M;
          to = v(foreM.xAt ? foreM.xAt(topZ) : foreM.x, ss * 0.3, topZ);
        }
        if (state === "parted") to = add(from, v(-1.5, 0, -2.5));
        figures.push({ kind: "line", id: ln.id, cls: "brace", of: ln.of, state: state, pts: [from, to], busy: !!busy[ln.of] });
      } else if (ln.class === "lift") {
        // package 75 (B5.1; the owner's answer, Build-Ships.md §19.1 item 7): faint, from the
        // yard's arm on its side up to the head of the mast it hangs on. A spar with no arms
        // (a gaff) has none drawn. The mizen yard of a course cut at the mast (B5.2; Ext §6.1)
        // is held up by its after part, where the sail hangs: its lifts from about the middle
        // of that part, the starboard one a twentieth of it nearer the peak and the larboard
        // one a twentieth nearer the mast, so that the pair are not drawn one over the other;
        // the derrick (its lift with no side) from two-thirds along it toward the peak,
        // "between the slings and the peak" (Steel 1794 vol. I p. 207; judgement)
        // A yard under the bowsprit or the jib-boom (B5.3; Ext §6.2) is lifted as every yard is,
        // up to the head of the spar it hangs on: that spar's end.
        var Yl = spars[ln.of];
        var liftedFrom = Yl && Yl.parent ? Yl.parent.head || (underBowsprit(Yl.spec) ? Yl.parent.tip : null) : null;
        if (!Yl || !Yl.arm || sentDown(Yl) || Yl.onDeck || !liftedFrom) return;
        var arm = sideSign(ln.side) > 0 ? Yl.b : Yl.a;
        if (Yl.cutAtMast) {
          arm = lerp(Yl.truss, Yl.b, ln.side ? 0.5 + 0.05 * sideSign(ln.side) : 2 / 3);
        }
        // package 75 (B5.4): a settee's derrick, its yard's one lift, from its after part
        // (SETTEE_DERRICK_ALONG), not from the peak
        if (Yl.settee && !ln.side) arm = lerp(Yl.centre, Yl.b, SETTEE_DERRICK_ALONG);
        var up = state === "parted" ? add(arm, v(0, 0, -2.5)) : liftedFrom;
        figures.push({ kind: "line", id: ln.id, cls: "lift", of: ln.of, state: state, pts: [arm, up], busy: !!busy[ln.of] });
      } else if (ln.class === "sheet") {
        var sf = sailFigById[ln.of];
        if (!sf || sf.state === "furled" || !sf.corners) return;
        if (sf.state === "goose_winged" && ln.side === (tack === "starboard" ? "larboard" : "starboard")) return; // the lee clew is up
        var pts;
        var sheetSpec = sailSpecs[ln.of] || {};
        if (sheetSpec.cut_at_mast) {
          // package 75 (B5.2; Ext §6.1): the mizen course's one sheet, from its clew (brailed
          // in with the sail in the gear) to the taffrail on the centreline, where its horse is
          // (Steel 1794 vol. I p. 208). The driver's (B5.5; Ext §17.6) is rove through its
          // boom's end, its tackle to the taffrail: drawn from the boom's end, set or in the
          // gear, and not furled, as every sheet. With its boom rigged in there is no end to reeve
          // it through (Ext §17.11), which is only the driver bent in the wreck of a boom carried
          // away on the booms: the engine rigs it out before the bend
          var BmS = spars[(sheetSpec.roles || {}).boom];
          if (BmS && boomRiggedIn(BmS.id)) return;
          pts = [BmS && BmS.dir ? BmS.b : sf.clewAt || sf.corners[2], taffrail(hull)];
        } else if (sheetSpec.settee && sf.block) {
          // package 75 (B5.4; Ext §6.3, §5.9 with the lead's ruling): a settee's one sheet from its
          // clew (hauled up in its gear, or on deck with its yard lowered) to its block on the deck
          // a fathom abaft the clew at its floor, on the lee side (`lugCut`)
          pts = [sf.clewAt || sf.corners[2], sf.block];
        } else if (wholeLateen(sheetSpec) && sf.cloth) {
          // package 90 (V1): a whole lateen's one sheet, hauled aft and to leeward (Lescallier 1791
          // p. 379), from its clew (brailed in with the sail in its gear) to the side its cloth lies
          // on two metres abaft, as any single sheet; while its yard is peaked to be shifted round
          // its mast it is not drawn
          if (sf.peaked) return;
          var wClew = sf.clewAt || sf.corners[2];
          pts = [wClew, sideEnd(sf.cloth, wClew[0] - 2)];
        } else if ((sf.cls === "lug" || sf.cls === "lateen") && sheetSpec.corners_m) {
          // package 57: a lug's sheet from its clew aft to the lee side, and a whole lateen's
          // drawn as a lug (package 75); a lug topsail's is at its lower lug's peak, where its
          // clew is, and is not drawn
          if (sheetSpec.sheeted_to) return;
          var lc2 = sf.corners[2];
          var lugLeeSide = lc2[1] >= 0 ? 1 : -1;
          pts = [lc2, sideEnd(lugLeeSide, lc2[0] - 1)];
        } else if (sf.corners.length === 4 && (sf.cls === "square" || sf.cls === "lug" || sf.cls === "lateen")) {
          var s2 = sideSign(ln.side);
          var Yy = spars[((sailSpecs[ln.of] || {}).roles || {}).yard];
          var clew = s2 > 0 ? sf.corners[2] : sf.corners[3];
          var below = Yy ? yardBelow(Yy) : null;
          var lead = below ? (s2 > 0 ? below.b : below.a) : sideEnd(s2, clew[0]);
          if (!below && Yy && underBowsprit(Yy.spec) && lowerMasts.length) {
            // package 75 (B5.3; Ext §6.2): the spritsail's sheets aft to the side abaft the
            // fore mast (Lavery I30), not abreast the clew forward of the stem; the
            // sprit topsail's go to the spritsail yard's arms, as every topsail's to the yard below
            lead = foreSheetLead(s2);
          }
          pts = [clew, lead];
        } else {
          var clew2 = sf.corners[2];
          var lee = sideSign(ln.side || (tack === "starboard" ? "larboard" : "starboard"));
          pts = [clew2, sideEnd(lee, clew2[0] - 2)];
          // package 75 (her stage B): on a hull drawn from her profile the sheet of a sail forward
          // of the fore mast, whose rule above stopped abreast the knee of the head, in the air,
          // leads aft to her drawn side abaft the fore mast, as the spritsail's does
          if (profile && lowerMasts.length && sheetSpec.x_m > lowerMasts[0].x) pts = [clew2, foreSheetLead(lee)];
          // package 75 (the razee, her stage B): on a hull drawn from her profile the sheet of a
          // sail on a boom swung about the mast (her spanker's, her ringtail's) is drawn from its
          // clew to the taffrail on the centreline, as the driver's is (Ext §17.6), not to the
          // side abaft the clew: that boom overhangs her stern by 9 m, and that lead stood 11 m
          // abaft her, in the air. It is rove at the boom's end, as the driver's is
          var boomS = spars[(sheetSpec.roles || {}).boom];
          if (profile && boomS && boomS.dir) pts = [sheetSpec.class === "gaff" ? boomS.b : clew2, taffrail(hull)];
        }
        if (state === "parted") pts = [pts[0], add(pts[0], v(-1, 0, -2))];
        var sheetFig = { kind: "line", id: ln.id, cls: "sheet", of: ln.of, state: state, pts: pts, busy: !!busy[ln.of] };
        // the same ruling: a weather sheet comes across her from the lee clew to the weather rail,
        // over the rail now and no longer hidden under it, and passes the sails between by the mast;
        // drawn at one depth it goes behind whatever stands nearer than its far end (`sortFar`),
        // not over a sail its clew is behind, where it stopped in the middle of the cloth
        if (profile && pts[0][1] * pts[1][1] < 0) sheetFig.sortFar = true;
        figures.push(sheetFig);
      } else if (ln.class === "bowline") {
        // hauled out (spec 3b §4): a faint line from the middle of the leech forward, to
        // the mast ahead or, from the foremast, to the head rig (spec 3b §8)
        var snapB = snapLines[ln.id] || {};
        var hauled = snapB.hauled != null ? snapB.hauled : ln.hauled;
        if (state !== "belayed" || !(hauled >= 1 - 1e-9)) return;
        var bf = sailFigById[ln.of];
        if (!bf || !bf.corners || bf.corners.length !== 4 || !DRAWING[bf.state]) return;
        var sb = sideSign(ln.side);
        var leech = sb > 0 ? lerp(bf.corners[1], bf.corners[2], 0.5) : lerp(bf.corners[0], bf.corners[3], 0.5);
        figures.push({ kind: "line", id: ln.id, cls: "bowline", of: ln.of, state: state, pts: [leech, bowlineLead(leech)], busy: !!busy[ln.of] });
      }
    });

    /** Where a bowline leads: to the mast ahead of the leech, a little below it, or from
     *  the foremast to the bowsprit's end (the stem if there is none). */
    function bowlineLead(p) {
      var best = null;
      lowerMasts.forEach(function (m) {
        if (m.x > p[0] + 0.5 && (best === null || m.x < best.x)) best = m;
      });
      if (best) {
        var z = Math.min(p[2] - 1, best.head[2] - 1);
        return v(best.xAt ? best.xAt(z) : best.x, 0, z);
      }
      return headRig.length ? headRig[0].b : stemFoot;
    }

    // Package 57 (the owner's note 5): the painter sets a sail or a yard against its mast
    // as it stands at its own height, not the mast's middle: a raked mast's middle is
    // forward of its upper part, and a topsail set before the topmast's head was drawn
    // behind the mast from ahead. Each carries the point it is sorted by, its centre moved
    // fore and aft by the mast's middle less the mast where the sail is.
    figures.forEach(function (f) {
      if (!f.mastId || !f.centre) return;
      var mr = spars[f.mastId];
      if (!mr || !mr.a || !mr.b) return;
      var mid = lerp(mr.a, mr.b, 0.5);
      var here = mr.xAt ? mr.xAt(f.centre[2]) : mr.x;
      f.sortAt = add(f.centre, v(mid[0] - here, 0, 0));
    });

    // -- the hull --------------------------------------------------------------------

    figures.push.apply(figures, hullFigures(hull));

    // package 90 (nudge 97): a lower mast's foot stands on the deck strips at its foot (two where
    // two meet), and is sorted FOOT_CLEAR_M nearer than each of them, or nearer (`onDecks`,
    // `sortDepth`). Sorted at its own middle alone against a strip's, a foot far along a long strip
    // came behind it: the Concepcion's main mast, 0.8 m forward of her upper deck's strip's middle
    // (her stations 1.76 m apart at her ports), had the deck drawn over its foot seen on the
    // quarter, by 0.066 m; and the frigate's mizzen seen from ahead heeled toward the viewer, by
    // 0.10 m. A foot on no strip of its deck (the lugger's mizen, stepped abaft her deck's end) is
    // sorted at its own middle alone, as before.
    var deckStrips = figures.filter(function (f) {
      return f.kind === "hull" && f.part === "deck";
    });
    figures.forEach(function (f) {
      if (f.kind !== "spar" || f.piece !== "foot") return;
      var x = f.pts[0][0], z = f.pts[0][2];
      var under = deckStrips.filter(function (d) {
        var p = d.pts, xa = p[0][0], xb = p[1][0];
        if (x < Math.min(xa, xb) - 1e-9 || x > Math.max(xa, xb) + 1e-9) return false;
        var t = xb !== xa ? (x - xa) / (xb - xa) : 0;
        return Math.abs(p[0][2] + (p[1][2] - p[0][2]) * t - z) <= FOOT_ON_DECK_M;
      });
      if (under.length) {
        f.onDecks = under.map(function (d) {
          return { at: centroid(d.pts), bias: d.sortBias || 0 };
        });
      }
    });

    // Package 82: a boat's oars, drawn from her thwarts while they are out (the snapshot's `oars`), and
    // from package 135 a ship's own sweeps (`sweeps`), by one stroke (client/oars.js); laid in, none is
    // drawn. Here at the snapshot's own moment, on the flat water
    var oars = oarPoses(graph, snapshot, (snapshot && snapshot.tick) || 0);
    if (oars.length) figures.push.apply(figures, Oars.figuresOf(oars, snapshot));
    // package 81: the guns, the ports, the shot holes and the flags (Design-ViewerAction.md);
    // `options.outs` moves a gun's muzzle while it recoils or runs out between snapshots
    figures.push.apply(figures, actionFigures(graph, snapshot, hull, spars, options && options.outs, stayFoot));
    // package 90 (V3): the boats she tows astern, her frame holding each while she is drawn in
    // tow (the boat's viewer list, Design-Package90-Boat.md §2.5, item 3)
    var tow = towedBoatFigures(graph, snapshot, hull);
    figures.push.apply(figures, tow.figures);
    var frame = fullRigFrame(graph, home, hull).concat(actionFrame(graph, hull, home), tow.frame, oars.length ? Oars.reachOf(oars) : []);
    return { figures: figures, hull: hull, spars: spars, stays: stayFoot, frame: frame };
  }

  /** The full rig's reach, for the view's fixed scale (spec M3 §9 item 14): every spar in
   *  the ship file, aloft whatever its state now, with each swinging spar's reach about its
   *  pivot in all four horizontal directions (at each height its swing reaches from, for the
   *  mizen yard of a course cut at the mast: package 75), so that no brace or sheet angle
   *  and no spar sent down changes it; and the hull. A yard under the bowsprit (package 75,
   *  B5.3) stands foremost of the rig, where braced its arm reaches past the four directions
   *  seen on the bow: its swing is reached every way, by sixteen points about its slings whose
   *  figure's sides touch the circle its arms sweep, at the height of its slings and of the
   *  foot of a sail hanging from it. So is a driver's boom about its jaws
   *  (B5.5), rigged in or out (Ext §17.11, so that the shift does not rescale the view): it
   *  reaches far beyond the taffrail, and sheeted to the quarter its end reaches
   *  past the four directions seen on the quarter; and every boom on a hull drawn from her
   *  profile (the razee's spanker's, her stage B; the eight's since the hull step). */
  function fullRigFrame(graph, spars, hull) {
    var pts = [];
    var dirs = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0]];
    var everyWay = [];
    for (var k = 0; k < 16; k++) {
      everyWay.push(mul([Math.cos((k * Math.PI) / 8), Math.sin((k * Math.PI) / 8), 0], 1 / Math.cos(Math.PI / 16)));
    }
    graph.spars.forEach(function (s) {
      var r = spars[s.id];
      if (!r) return;
      var ends = r.full || [r.a, r.b];
      pts.push(ends[0], ends[1]);
      if (r.framePts) pts.push.apply(pts, r.framePts); // a whole lateen's yard peaked (package 90, V1)
      if (!SWINGING[s.class]) return;
      var pivot, reach;
      if (r.pivot) {
        // a studding sail boom: out beyond its yardarm, however braced; the mizen yard of a
        // course cut at the mast about its truss (package 75)
        pivot = r.pivot;
        reach = r.reach;
      } else if (r.centre) {
        pivot = r.centre; // a yard about its slings
        reach = r.half;
      } else {
        pivot = r.a; // a gaff, boom or sprit about its mast
        reach = len(sub(r.b, r.a));
      }
      // at the pivot's height, or at each height a swing reaches from (the mizen yard's)
      (r.heights || [pivot[2]]).forEach(function (z) {
        var at = v(pivot[0], pivot[1], z);
        (r.everyWay ? everyWay : dirs).forEach(function (d) {
          pts.push(add(at, mul(d, reach)));
        });
      });
    });
    hullFigures(hull).forEach(function (f) {
      pts.push.apply(pts, f.pts);
    });
    return pts;
  }

  /** The hull as a lens-shaped deck with sheer and two side faces down to just
   *  below the waterline (the sea covers the rest). From length, beam,
   *  freeboard and a sheer that rises toward the bow. A hull whose file gives a
   *  profile is drawn from it instead (package 75): on the stations the graph serves
   *  (`formHullFigures`, B5.6), or on B5.1's from the profile where it serves none
   *  (`profileHullFigures`). */
  function hullFigures(hull) {
    if (servedStations(hull)) return formHullFigures(hull);
    if (drawnProfile(hull)) return profileHullFigures(hull);
    var L = hull.length_waterline_m;
    var B = hull.beam_m;
    var F = hull.deck_height_m || 1.5;
    var sternX = -L / 2 - 0.02 * L;
    var bowX = L / 2 + 0.06 * L;
    var n = 14;
    var stbd = [], larb = [], stbdLow = [], larbLow = [];
    for (var i = 0; i <= n; i++) {
      var t = -1 + (2 * i) / n; // -1 stern, +1 bow
      var x = sternX + ((t + 1) / 2) * (bowX - sternX);
      var half = i === n ? 0 : (B / 2) * Math.pow(1 - Math.pow(Math.abs(t), 2.2), 0.55);
      if (i === 0) half = B * 0.28; // the transom
      var z = F * (1 + 0.12 * t * t + 0.1 * t);
      stbd.push([x, half, z]);
      larb.push([x, -half, z]);
      stbdLow.push([x, half * 0.92, -0.8]);
      larbLow.push([x, -half * 0.92, -0.8]);
    }
    var deckPoly = stbd.concat(larb.slice().reverse());
    var stbdFace = stbd.concat(stbdLow.slice().reverse());
    var larbFace = larb.concat(larbLow.slice().reverse());
    var transom = [stbd[0], larb[0], larbLow[0], stbdLow[0]];
    return [
      { kind: "hull", part: "deck", pts: deckPoly },
      { kind: "hull", part: "side", side: "starboard", pts: stbdFace },
      { kind: "hull", part: "side", side: "larboard", pts: larbFace },
      { kind: "hull", part: "transom", pts: transom },
    ];
  }

  // -- the hull from her profile (package 75, B5.1) --------------------------------------

  /** The hull's profile where the file gives one the drawing can stand on (`rail_m` and
   *  `breadth_m`, which §5.2 requires of every profile), else null. */
  function drawnProfile(hull) {
    var p = hull && hull.profile;
    if (!(p && p.rail_m && p.rail_m.length && p.breadth_m && p.breadth_m.length)) return null;
    return hull.open ? openProfile(hull, p) : p;
  }

  /** An open boat's (`hull.open`): her floor as she is drawn, from her transom to her stem, at her
   *  boards' height over the water (BOAT_BOARDS, the boat astern's own) where her file has it lower. In life it lies below the
   *  water round her, and here the sea would be drawn inside her. Her mast stands on it. */
  function openProfile(hull, p) {
    if (!hull.openDrawn) {
      var least = BOAT_BOARDS * hull.length_waterline_m, decks = {};
      var end = function (edge, x, z) { // her stem or her stern at the height z, LINING_M within it
        return edge && edge.length ? xAtHeight(edge, z) - Math.sign(x) * LINING_M : x;
      };
      Object.keys(p.decks_m || {}).forEach(function (w) {
        var line = p.decks_m[w].map(function (q) { return [q[0], Math.max(q[1], least)]; });
        // from her transom to her stem, where her file's floor stops short of them
        var aft = line[0], fore = line[line.length - 1];
        var x0 = end(p.stern_m, aft[0], aft[1]), x1 = end(p.stem_m, fore[0], fore[1]);
        if (x0 < aft[0]) line.unshift([x0, aft[1]]);
        if (x1 > fore[0]) line.push([x1, fore[1]]);
        decks[w] = line;
      });
      hull.openDrawn = Object.assign({}, p, { decks_m: decks });
    }
    return hull.openDrawn;
  }

  // a thwart's height, the share of the way from her boards to her rail; its breadth fore and aft
  // and the stern sheets', shares of her length; how far before his oar a man sits, metres; and
  // where the hindmost oar, the stern sheets and an eye in them are
  // (judgement); and how thick her side is
  var LINING_M = 0.02, THWART_RISE = 0.6, THWART_OF_LENGTH = 0.024, SHEETS_OF_LENGTH = 0.07, BEFORE_OAR_M = 0.3;
  var SHEETS_FROM_STERN = 0.07, EYE_IN_SHEETS_M = 1.2, SHEETS_BESIDE = 0.45;

  /** The middle of a boat's stern sheets along her, metres from amidships. */
  function sternSheets(hull) {
    return -hull.length_waterline_m * (0.5 - SHEETS_FROM_STERN);
  }

  /** The place of a boat's `i`th oar of `n` along her: two and two, the foremost first. */
  function oarAt(hull, i, n) {
    var pairs = Math.ceil(n / 2), span = (hull.length_waterline_m || 8) * 0.55;
    return pairs > 1 ? span * (0.5 - Math.floor(i / 2) / (pairs - 1)) : 0;
  }

  var OAR_PLACES = typeof WeakMap === "function" ? new WeakMap() : null; // where they are shipped, once a hull

  /** Her oars or her sweeps as they are at the game's clock `t` in `water` (`Oars.posesOf`), from where
   *  her hull has them shipped: a boat's at her gunwale by her thwarts, a ship's through small ports
   *  between her guns; [] with none out. */
  function oarPoses(graph, snapshot, t, water, ahead) {
    if (!Oars || !graph || !Oars.served(snapshot)) return [];
    var hull = graph.hull, profile = drawnProfile(hull);
    var kept = (OAR_PLACES && OAR_PLACES.get(hull)) || {};
    if (OAR_PLACES) OAR_PLACES.set(hull, kept);
    return Oars.posesOf({
      placesOf: function (kind, number) {
        var key = kind + number, deck = hull.deck_height_m || 1.5, hb = (hull.beam_m || 8) / 2, decks = (profile && profile.decks_m) || {};
        return kept[key] || (kept[key] = Oars.placesOf({
          length: hull.length_waterline_m || 8,
          side: profile ? drawnSideAt(hull) : function () { return hb; },
          rail: profile ? drawnRailAt(hull) : function () { return { z: deck, hb: hb }; },
          deck: function (x) { return decks.upper ? lineAt(decks.upper, x) : deck; },
          ports: ((profile && (profile.ports_m || {}).upper) || []).map(function (p) { return p[0]; }),
          portWide: ((profile && (profile.port_size_m || {}).upper) || [0])[0],
          oarAt: function (i, n) { return oarAt(hull, i, n); },
        }, kind, number));
      },
    }, snapshot, t, water, ahead);
  }

  /** The same for the WebGL view (`Oars.drawnOf`), or null with none out. */
  function oarsDrawn(graph, snapshot, t, water, ahead) {
    var poses = oarPoses(graph, snapshot, t, water, ahead);
    return poses.length ? Oars.drawnOf(poses, snapshot, water, drawnProfile(graph.hull) ? drawnSideAt(graph.hull) : null) : null;
  }

  /** An open boat's inside over her boards: her thwarts and her stern sheets, each a plank from
   *  side to side, and the inner face of her sides from her boards to her rail, `hbAt(x, z)` the
   *  drawn side's half-breadth; [] for a ship. */
  function thwartFigures(hull, hbAt) {
    var p = hull.open && drawnProfile(hull);
    if (!p) return [];
    var L = hull.length_waterline_m, n = hull.open.oars || 0, figs = [];
    var floor = (p.decks_m || {}).upper || [];
    var xs = floor.length < 2 ? [] : p.rail_m.concat(p.breadth_m, floor)
      .map(function (q) { return Math.min(Math.max(q[0], floor[0][0]), floor[floor.length - 1][0]); })
      .sort(function (a, b) { return a - b; });
    for (var k = 0; k + 1 < xs.length; k++) {
      if (xs[k + 1] - xs[k] < 1e-6) continue;
      [1, -1].forEach(function (sign) {
        var side = function (x, top) {
          var z = top ? lineAt(p.rail_m, x) : lineAt(floor, x);
          return v(x, sign * Math.max(hbAt(x, z) - LINING_M, 0), z);
        };
        figs.push({
          kind: "hull", part: "deck", cls: "strip", deck: "lining", outward: v(0, -sign, 0),
          pts: [side(xs[k]), side(xs[k + 1]), side(xs[k + 1], true), side(xs[k], true)],
        });
      });
    }
    function plank(x, fore) {
      var b = deckAt(p, x), z = b === null ? 0 : b;
      z += THWART_RISE * (lineAt(p.rail_m, x) - z);
      function edge(at, sign) {
        // her side between the water's half-breadth and the rail's, at the plank's height
        var q = z / lineAt(p.rail_m, at), lo = lineAt(p.breadth_m, at, 1), hi = lineAt(p.breadth_m, at, 2);
        return v(at, sign * DECK_SHARE * (lo + Math.min(Math.max(q, 0), 1) * (hi - lo)), z);
      }
      var a = x - fore / 2, b2 = x + fore / 2;
      figs.push({
        kind: "hull", part: "deck", cls: "strip", deck: "thwart", outward: v(0, 0, 1),
        pts: [edge(a, 1), edge(b2, 1), edge(b2, -1), edge(a, -1)],
      });
    }
    for (var i = 0; i < n; i += 2) plank(oarAt(hull, i, n) + BEFORE_OAR_M, THWART_OF_LENGTH * L);
    plank(sternSheets(hull), SHEETS_OF_LENGTH * L);
    return figs;
  }

  /** The value at `x` of a line of [x, value, ...] points, x increasing: straight between two
   *  points, held at the first and the last beyond them (freesail/ship/profile.py's `interp`).
   *  `k` picks which of a point's numbers is the value: its second by default. */
  function lineAt(points, x, k) {
    k = k || 1;
    var n = points.length;
    if (x <= points[0][0]) return points[0][k];
    if (x >= points[n - 1][0]) return points[n - 1][k];
    for (var i = 1; i < n; i++) {
      if (x <= points[i][0]) {
        var p = points[i - 1], q = points[i];
        return p[k] + ((q[k] - p[k]) * (x - p[0])) / (q[0] - p[0]);
      }
    }
    return points[n - 1][k];
  }

  /** Where a line of [x, z] points, z rising (the stem's or the stern's), stands at height z:
   *  its x, held beyond its ends. */
  function xAtHeight(line, z) {
    var n = line.length;
    if (z <= line[0][1]) return line[0][0];
    if (z >= line[n - 1][1]) return line[n - 1][0];
    for (var i = 1; i < n; i++) {
      if (z <= line[i][1]) {
        var p = line[i - 1], q = line[i];
        return q[1] === p[1] ? p[0] : p[0] + ((q[0] - p[0]) * (z - p[1])) / (q[1] - p[1]);
      }
    }
    return line[n - 1][0];
  }

  /** The lowest height, not below `floor`, at which such a line stands at `x`; null where it
   *  never does. */
  function heightAtX(line, x, floor) {
    for (var i = 1; i < line.length; i++) {
      var p = line[i - 1], q = line[i];
      if ((p[0] - x) * (q[0] - x) > 0) continue;
      var z = q[0] === p[0] ? Math.max(p[1], floor) : p[1] + ((q[1] - p[1]) * (x - p[0])) / (q[0] - p[0]);
      if (z >= floor - 1e-9 && z <= Math.max(p[1], q[1]) + 1e-9) return Math.max(z, floor);
    }
    return null;
  }

  /** The uppermost deck at `x` (freesail/ship/profile.py's `deck_at`): of the decks whose
   *  extent holds x, the highest there; beyond every deck's extent, the nearest deck's end,
   *  held; null, a profile that gives no decks. */
  function deckAt(profile, x) {
    var decks = profile.decks_m || {};
    var words = Object.keys(decks);
    if (!words.length) return null;
    var best = null;
    words.forEach(function (w) {
      var pts = decks[w];
      if (pts[0][0] <= x && x <= pts[pts.length - 1][0]) {
        var z = lineAt(pts, x);
        if (best === null || z > best) best = z;
      }
    });
    if (best !== null) return best;
    function gap(pts) {
      return x < pts[0][0] ? pts[0][0] - x : x - pts[pts.length - 1][0];
    }
    var nearest = Infinity;
    words.forEach(function (w) {
      nearest = Math.min(nearest, gap(decks[w]));
    });
    words.forEach(function (w) {
      if (gap(decks[w]) !== nearest) return;
      var z = lineAt(decks[w], x);
      if (best === null || z > best) best = z;
    });
    return best;
  }

  /** The outline of a lower mast's top (package 135) as its file has it (`spec.top`), its points
   *  [x fore of the mast's middle, y], from the after side round by starboard: "the aftside to be
   *  straight, and the 'thwartship sides square from thence, at the breadth, to the aftside of the
   *  foremost cross-tree, where the fore part breaks in with an elliptical curve" (Steel 1794 vol.
   *  I, TOPS). The square hole for the mast begins a fifth of the length before the after side and is
   *  half the length long (Steel); the mast's middle stands TOP_ABAFT of the length before that
   *  side, at the hole's after end, the topmast's heel before it. */
  var TOP_ABAFT = 0.27, TOP_SQUARE = 0.695, TOP_CURVE = [90, 60, 30, 0, -30, -60, -90], TOP_RIM_M = 0.15;
  function topOutline(top) {
    var L = top.length_m, b = top.breadth_m / 2, x0 = -TOP_ABAFT * L, x1 = x0 + TOP_SQUARE * L;
    return [[x0, -b], [x0, b]].concat(TOP_CURVE.map(function (deg) {
      var a = (deg * Math.PI) / 180;
      return [x1 + (1 - TOP_SQUARE) * L * Math.cos(a), b * Math.sin(a)];
    }));
  }

  /** A top's figures: its platform, level and closed (its hole and its rail are not drawn), and
   *  the rim round it, a board on edge. The platform is sorted with its mast, before it. */
  function topFigures(spec, r, deck) {
    var z = deck + spec.top.height_m, x = r.xAt(z), out = topOutline(spec.top);
    var name = spec.id.indexOf(".") > 0 ? "the " + spec.id.split(".")[0] + " top" : "the top";
    function fig(part, pts, sortAt) {
      var f = { kind: "top", id: spec.id + ".top", part: part, words: name, pts: pts };
      if (sortAt) f.sortAt = sortAt;
      return f;
    }
    function at(q, down) { return v(x + q[0], q[1], z - down); }
    var figs = [fig("platform", out.map(function (q) { return at(q, 0); }), lerp(r.a, r.b, 0.5))];
    out.forEach(function (q, i) {
      var n = out[(i + 1) % out.length];
      figs.push(fig("rim", [at(q, 0), at(n, 0), at(n, TOP_RIM_M), at(q, TOP_RIM_M)]));
    });
    return figs;
  }

  /** In an open boat the eye is a man's who sits in her stern sheets, to one side or the other of
   *  her middle line, so that he looks along her sail and not into it. */
  function sheetsStand(hull, p) {
    var x = sternSheets(hull), half = lineAt(p.breadth_m, x, 2), on = deckAt(p, x);
    return { at: [x, 0, (on || 0) + EYE_IN_SHEETS_M], half: half, beside: SHEETS_BESIDE * half };
  }

  /** Where the eye stands in the view from her deck (a pilot; the owner, V-g61: "at head height on
   *  the quarterdeck, approximately where a wheel might be, or slightly abaft the middle of the
   *  ship"): {at: [x, 0, z] in her own axes, `EYE_ABOVE_DECK_M` over the deck there; half: her half
   *  breadth there, for an eye taken to the rail}. The middle of the open quarterdeck (before the
   *  roundhouse where she has one); with none, half way from amidships to her upper deck's after
   *  end; and `CLEAR_OF_MAST_M` before any mast that stood nearer. `poop`: on the roundhouse's deck
   *  where she has one, to look astern over what hides it from her quarterdeck. */
  function deckStand(graph, poop) {
    var hull = graph.hull, p = drawnProfile(hull), decks = (p && p.decks_m) || {}, x, z;
    if (hull.open && p) return sheetsStand(hull, p);
    var ends = function (w) {
      var d = decks[w];
      return d && d.length ? [d[0][0], d[d.length - 1][0]] : null;
    };
    var qd = ends("quarterdeck"), house = ends("roundhouse"), upper = ends("upper");
    if (poop && house) x = (house[0] + house[1]) / 2;
    else if (qd) x = (Math.max(qd[0], house ? house[1] : -Infinity) + qd[1]) / 2;
    else x = 0.5 * (upper ? upper[0] : -hull.length_waterline_m / 2);
    graph.spars.forEach(function (s) {
      if (s.class === "mast" && Math.abs(x - s.x_m) < CLEAR_OF_MAST_M) x = s.x_m + CLEAR_OF_MAST_M;
    });
    z = p ? deckAt(p, x) : null;
    if (z === null) z = hull.deck_height_m || 1.5;
    return { at: [x, 0, z + EYE_ABOVE_DECK_M], half: p ? lineAt(p.breadth_m, x, 2) : hull.beam_m / 2 };
  }

  // with no forecastle's deck on file, this share of her upper deck abaft its fore end; a man's room
  // before a mast, and how far beside it he stands with none; and how far over her bows his eye is,
  // stepped up on the bitts or the bowsprit's heel to see over them, and the most he steps up
  // (judgement)
  var FORECASTLE_SHARE = 0.18, FORE_ROOM_M = 0.8, BESIDE_MAST_M = 1.2, OVER_BOWS_M = 0.3, STEP_UP_M = 1.6;
  /** The forecastle's stand, as `deckStand`'s: the middle of its deck where her file has one, else
   *  forward on her upper deck; before a mast that is in the way, or where there is not the room
   *  beside it (`beside`, how far from her middle line); and high enough to look over her bows. */
  function forecastleStand(graph) {
    var hull = graph.hull, p = drawnProfile(hull), decks = (p && p.decks_m) || {};
    if (hull.open && p) return sheetsStand(hull, p);
    var fc = decks.forecastle, up = decks.upper, L = hull.length_waterline_m;
    var a = up && up.length ? up[0][0] : -L / 2, b = up && up.length ? up[up.length - 1][0] : L / 2;
    var x = fc && fc.length ? (fc[0][0] + fc[fc.length - 1][0]) / 2 : b - FORECASTLE_SHARE * (b - a);
    var end = fc && fc.length ? fc[fc.length - 1][0] : b, beside = 0;
    graph.spars.forEach(function (s) {
      if (s.class !== "mast" || s.x_m <= x - CLEAR_OF_MAST_M) return; // abaft him
      beside = s.x_m + CLEAR_OF_MAST_M + FORE_ROOM_M <= end ? 0 : BESIDE_MAST_M;
      x = s.x_m + (beside ? 0 : CLEAR_OF_MAST_M);
    });
    var z = p ? deckAt(p, x) : null;
    z = (z === null ? hull.deck_height_m || 1.5 : z) + EYE_ABOVE_DECK_M;
    var bows = p ? p.rail_m.reduce(function (m, q) { return q[0] >= x ? Math.max(m, q[1]) : m; }, lineAt(p.rail_m, x)) : z - 1;
    z += Math.min(Math.max(bows + OVER_BOWS_M - z, 0), STEP_UP_M);
    var half = p ? lineAt(p.breadth_m, x, 2) : hull.beam_m / 2;
    return { at: [x, 0, z], half: half, beside: Math.min(beside, half / 2) };
  }

  /** A lower mast's foot on the drawn deck: the height at which its rake line (`xAt`) meets
   *  the uppermost deck there; null without decks. */
  function footOnDeck(profile, xAt) {
    var z = deckAt(profile, xAt(0));
    if (z === null) return null;
    for (var k = 0; k < 3; k++) z = deckAt(profile, xAt(z)); // the rake moves it a hair
    return z;
  }

  /** The taffrail on the centreline, where a sheet led to the stern is drawn to (package 75,
   *  B5.2; Ext §6.1): where the file gives a profile the stern's line's top, the top of the drawn
   *  transom, or the rail's after end with no stern's line (the same point but on the cutter,
   *  whose rail ends 0.28 m forward of her taffrail), else the stern of the hull `hullFigures`
   *  draws without one (0.52 of her length abaft midships, at its sheer there). */
  function taffrail(hull) {
    var p = drawnProfile(hull);
    if (p) {
      var top = p.stern_m && p.stern_m.length ? p.stern_m[p.stern_m.length - 1] : p.rail_m[0];
      return v(top[0], 0, top[1]);
    }
    var L = hull.length_waterline_m;
    return v(-L / 2 - 0.02 * L, 0, (hull.deck_height_m || 1.5) * 1.02);
  }

  /** The stem head, the top of the stem's fore edge (`stem_m`'s last point; the rail's last
   *  without a stem), as [x, z]: lowered to the rail at its x where that is lower (§6), where
   *  the bowsprit's heel is drawn and a stay led to the stem lands. */
  function stemHead(profile) {
    var stem = profile.stem_m && profile.stem_m.length ? profile.stem_m : null;
    var rail = profile.rail_m;
    var head = stem ? stem[stem.length - 1] : rail[rail.length - 1];
    return [head[0], Math.min(head[1], lineAt(rail, head[0]))];
  }

  /** The height of the rail at the stem: at its fore end, or, where it ends in a step
   *  (RAIL_STEP_M) up a stem head standing above it, at that step's foot. */
  function railAtStem(profile) {
    var rail = profile.rail_m, n = rail.length;
    var end = rail[n - 1], before = n > 1 ? rail[n - 2] : end;
    return end[0] - before[0] <= RAIL_STEP_M && before[1] < end[1] ? before[1] : end[1];
  }

  /** Where a level spar, its file's end no higher than the stem head `stemZ`, is rooted at the
   *  stem: at the rail there (`railAtStem`), no higher than the stem head; or, on a hull with a
   *  head whose top stands under that, a beak, on the head's top, which the drawing runs level
   *  back to the stem (`headFigures`), the spar laid on it. Package 90 (the lead's nudge 104):
   *  the tartane's éperon, the berthelot laid on her beak (her design's §4.3, her Pages §5.4),
   *  was rooted at her bow rail at the stem, 3.67 m above her water, 0.82 m over her beak's top
   *  at 2.85; the three level spars of today's files are on hulls with no head. */
  function levelRoot(profile, stemZ) {
    var z = Math.min(stemZ, railAtStem(profile));
    var knee = profile.head_m, stem = profile.stem_m;
    if (knee && knee.length >= 2 && stem && stem.length >= 2) z = Math.min(z, knee[knee.length - 1][1]);
    return z;
  }

  /**
   * The hull as her profile draws it (B5.1, §6): the stations aft to forward, each {x, pts},
   * its points [z, half-breadth] from its low edge up to the top of the side. Pure; the
   * served `hull.stations` (form.py's rule) take its place at B5.6.
   *
   * - The top of the side is `rail_m`; forward of it, where the rail ends abaft the stem head
   *   (a beakhead bulkhead), the head rule, straight from the rail's end to the stem head.
   * - The low edge is the cut, CUT_Z_M below the water, but abaft the post and forward of the
   *   stem, where it is the stern's and the stem's lines, so that the side closes along them:
   *   the stem on the middle line up to the stem head, the post on it up to the counter's
   *   knuckle (`form.stern.knuckle_z_m`; the water where the file gives none, form.py's
   *   default), and above the knuckle the transom's edge.
   * - The half-breadths are `breadth_m`'s at the water and at the rail, the water's run in to
   *   nothing at the post and the stem, the rail's to nothing at the stem head and held aft
   *   (the transom). Below the water the midship section (`section_m`) is scaled by the
   *   water's half-breadth against its own at the water (judgement); without one, the side
   *   runs straight to CUT_SHARE of it at the cut.
   * - Above the water, where the side tumbles home, the section's upper shape is fitted between
   *   the water's and the rail's half-breadths, its height stretched to the station's top; where
   *   it flares toward the bow the side runs straight from one to the other, and abaft
   *   midships it reaches the rail's at the knuckle and stands at it above (judgement: scaled by
   *   the water's half-breadth alone, as §6 has it, the counter and the bow's upper works were
   *   pinched to a sliver, the 64's counter 0.26 m from the middle line under a rail 3.51 m out).
   *   Abaft the post, above the knuckle, the counter stands at the rail's half-breadth
   *   (judgement: the transom's own half-breadths are B5.6's).
   */
  function profileHull(profile) {
    var rail = profile.rail_m;
    var br = profile.breadth_m;
    var stem = profile.stem_m && profile.stem_m.length > 1 ? profile.stem_m : null;
    var stern = profile.stern_m && profile.stern_m.length > 1 ? profile.stern_m : null;
    var sec = profile.section_m && profile.section_m.length > 1 ? profile.section_m : null;
    var sternForm = (profile.form || {}).stern || {};
    var taffrail = rail[0];
    var railEnd = rail[rail.length - 1];
    var head = stem ? stem[stem.length - 1] : railEnd;
    var headRule = head[0] > railEnd[0] + 1e-6;
    var xAft = taffrail[0];
    var xFore = Math.max(head[0], railEnd[0]);
    var postCut = stern ? xAtHeight(stern, CUT_Z_M) : -Infinity;
    var postWater = stern ? xAtHeight(stern, 0) : -Infinity;
    var stemCut = stem ? xAtHeight(stem, CUT_Z_M) : Infinity;
    var stemWater = stem ? xAtHeight(stem, 0) : Infinity;
    var knuckle = sternForm.knuckle_z_m != null ? sternForm.knuckle_z_m : stern ? 0 : CUT_Z_M;
    var b0 = br[0], b1 = br[br.length - 1];

    function topAt(x) {
      if (headRule && x > railEnd[0]) return railEnd[1] + ((head[1] - railEnd[1]) * (x - railEnd[0])) / (head[0] - railEnd[0]);
      return lineAt(rail, x);
    }
    /** The low edge, and the line it is on: "cut", "post", "transom" or "stem". */
    function lowAt(x) {
      var z = null, on = "cut";
      if (stern && x < postCut) {
        z = heightAtX(stern, x, CUT_Z_M);
        on = z !== null && z >= knuckle - 1e-9 ? "transom" : "post";
      } else if (stem && x > stemCut) {
        z = heightAtX(stem, x, CUT_Z_M);
        on = "stem";
      } else {
        z = CUT_Z_M;
      }
      return { z: z === null ? Infinity : z, on: on };
    }
    function waterHB(x) {
      if (stern && x < b0[0]) return x <= postWater ? 0 : (b0[1] * (x - postWater)) / (b0[0] - postWater);
      if (stem && x > b1[0]) return x >= stemWater ? 0 : (b1[1] * (stemWater - x)) / (stemWater - b1[0]);
      return lineAt(br, x, 1);
    }
    function railHB(x) {
      if (stem && x > b1[0]) return x >= xFore ? 0 : (b1[2] * (xFore - x)) / (xFore - b1[0]);
      return lineAt(br, x, 2);
    }
    // the section's upper shape, from the water to the top of the side at midships
    var s0 = sec ? lineAt(sec, 0) : 0;
    var zRef = sec ? Math.min(Math.max(topAt(0), 0.1), sec[sec.length - 1][0]) : 0;
    var sRef = sec ? lineAt(sec, zRef) : 0;
    var shaped = !!sec && s0 > 0 && Math.abs(sRef - s0) > 1e-6;
    function sideHB(z, top, w, r, counter) {
      if (z < 0) return sec && s0 > 0 ? (lineAt(sec, z) * w) / s0 : w * (1 - ((1 - CUT_SHARE) * z) / CUT_Z_M);
      var t = top > 1e-6 ? Math.min(z / top, 1) : 1;
      if (shaped && r < w) return w + ((r - w) * (lineAt(sec, t * zRef) - s0)) / (sRef - s0);
      if (counter) return w + (r - w) * Math.min(z / knuckle, 1);
      return w + (r - w) * t;
    }

    function station(x) {
      var top = topAt(x);
      var low = lowAt(x);
      var z0 = Math.min(low.z, top);
      var w = waterHB(x), r = railHB(x);
      // abaft midships, where the side flares out to the counter, it reaches the rail's
      // half-breadth at the knuckle, the counter's foot, and stands at it above (judgement)
      var counter = x < 0 && r > w && knuckle > 0 && knuckle < top;
      var zs = [z0, top];
      if (z0 < 0 && top > 0) zs.push(0);
      if (counter) zs.push(knuckle);
      if (sec) {
        sec.forEach(function (p) {
          if (p[0] < 0) zs.push(p[0]);
          else if (p[0] > 0 && p[0] < zRef && shaped && r < w) zs.push((p[0] * top) / zRef);
        });
      }
      zs = zs
        .filter(function (z) {
          return z >= z0 && z <= top;
        })
        .sort(function (a, b) {
          return a - b;
        })
        .filter(function (z, i, all) {
          return i === 0 || z - all[i - 1] > 1e-6;
        });
      var pts = zs.map(function (z) {
        if (low.on === "transom") return [z, r]; // the counter, at the rail's half-breadth
        return [z, sideHB(z, top, w, r, counter)];
      });
      if (low.on === "post" || low.on === "stem") pts[0][1] = 0; // on the middle line
      // at the knuckle the counter's underside closes in to the post: the station there
      // starts on the middle line, for the strip forward of it (`post`)
      var post = low.on === "transom" && Math.abs(z0 - knuckle) < 1e-6 && z0 < top;
      if (post) pts.unshift([z0, 0]);
      return { x: x, pts: pts, on: z0 < top ? low.on : "end", post: post };
    }

    var xs = [];
    rail.forEach(function (p) {
      xs.push(p[0]);
    });
    br.forEach(function (p) {
      xs.push(p[0]);
    });
    for (var k = 0; k <= STATION_GRID; k++) xs.push(xAft + ((xFore - xAft) * k) / STATION_GRID);
    [stern, stem].forEach(function (line) {
      (line || []).forEach(function (p) {
        if (p[1] > CUT_Z_M) xs.push(p[0]);
      });
    });
    if (stern) xs.push(postCut, postWater, xAtHeight(stern, knuckle));
    if (stem) xs.push(stemCut, stemWater);
    xs = xs
      .filter(function (x) {
        return x >= xAft - 1e-9 && x <= xFore + 1e-9;
      })
      .sort(function (a, b) {
        return a - b;
      })
      .filter(function (x, i, all) {
        return i === 0 || x - all[i - 1] > 1e-4;
      });
    return {
      stations: xs.map(station),
      station: station,
      knuckle: knuckle,
      railEnd: railEnd,
      head: head,
      headRule: headRule,
      railHB: railHB,
    };
  }

  /** A station's points on the side: at the knuckle, without its point on the post. */
  function sidePts(st) {
    return st.post ? st.pts.slice(1) : st.pts;
  }

  /** A station's half-breadth at height z on the side, straight between its points, held
   *  beyond them. */
  function hbOnStation(st, z) {
    var pts = sidePts(st);
    if (z <= pts[0][0]) return pts[0][1];
    for (var i = 1; i < pts.length; i++) {
      if (z <= pts[i][0]) {
        var p = pts[i - 1], q = pts[i];
        return q[0] === p[0] ? q[1] : p[1] + ((q[1] - p[1]) * (z - p[0])) / (q[0] - p[0]);
      }
    }
    return pts[pts.length - 1][1];
  }

  /** Whether a deck's ports are cut in the side, so that its strake is drawn as a band: each
   *  port's middle below the rail at its x. Not where the guns fire over the rail, as the 64's
   *  forecastle and roundhouse carronades do, their middles 0.3 m above it; a port cut in the
   *  side may reach the rail (the 64's foremost quarterdeck port, 2 cm over it), and its band
   *  is held to the top of the side. */
  function portsInSide(profile, ports, size) {
    return ports.every(function (p) {
      return p[1] + size[1] / 2 <= lineAt(profile.rail_m, p[0]);
    });
  }

  /** The normal of a face of three points or more, away from the middle line on its side
   *  (`sign`, +1 the starboard), or up where `sign` is 0: its area vector, so that a face cut to
   *  a triangle keeps it and a band following the side's stations, of more points and not flat,
   *  is judged by the whole of itself; on four points it is the cross of the diagonals. A figure
   *  carrying it as `outward` is seen only from that side of its face (`project`): a wale or band
   *  on the outside of the side, not through the far bulwark seen from inboard; a deck from
   *  above. */
  function faceOut(pts, sign) {
    var n = v(0, 0, 0);
    for (var i = 1; i + 1 < pts.length; i++) {
      n = add(n, cross(sub(pts[i], pts[0]), sub(pts[i + 1], pts[0])));
    }
    var along = sign ? sign * n[1] : n[2];
    return along < 0 ? mul(n, -1) : n;
  }

  /**
   * The faces across the ship where a deck ends with another running on under it (`part:
   * bulkhead`, B5.6): the 64's roundhouse front, her quarterdeck's breast and her forecastle's
   * after end, the razee's breast and forecastle. Each stands at the deck's end, from the deck
   * below there up to the top of the side, between the drawn side's half-breadths at its
   * heights (`hbAt`), sorted at its middle: so that the decks beyond it, and the space under the
   * higher deck, are not seen through where a two-decker has a bulkhead or a breastwork
   * (judgement: no opening drawn; derived from `decks_m` and `rail_m` alone). Each is seen only
   * from the open side, abaft a deck's after end and forward of its fore end: from the other it
   * stands under the deck it closes, and would be painted over it. A deck's end within
   * DECK_END_CLEAR_M of the rail's ends, or with no deck running on under it by as much each way,
   * has none.
   */
  function deckEndFigures(profile, topAt, hbAt) {
    var decks = profile.decks_m || {};
    var words = Object.keys(decks);
    var rail = profile.rail_m;
    var xAft = rail[0][0], xFore = rail[rail.length - 1][0];
    var figs = [];
    words.forEach(function (word) {
      var pts = decks[word];
      [pts[0][0], pts[pts.length - 1][0]].forEach(function (x) {
        if (x - xAft < DECK_END_CLEAR_M || xFore - x < DECK_END_CLEAR_M) return;
        var z = lineAt(pts, x);
        var below = null;
        words.forEach(function (other) {
          var q = decks[other];
          if (q[0][0] > x - DECK_END_CLEAR_M || q[q.length - 1][0] < x + DECK_END_CLEAR_M) return;
          var zq = lineAt(q, x);
          if (zq < z && (below === null || zq > below)) below = zq;
        });
        var top = topAt(x);
        if (below === null || !(top - below > 1e-6)) return;
        var side = [];
        for (var k = 0; k <= DECK_END_LEVELS; k++) {
          var zk = below + ((top - below) * k) / DECK_END_LEVELS;
          side.push(v(x, hbAt(x, zk), zk));
        }
        var face = side.concat(
          side
            .slice()
            .reverse()
            .map(function (p) {
              return v(p[0], -p[1], p[2]);
            })
        );
        // `closes`: a deck's end walled for want of knowing better, which the WebGL view leaves open
        // where her file says what walls she has (`bulkheads_m`; client/inside.js). This view keeps it:
        // its painter's order has no place for what is within her, and its eye is level with the sea
        figs.push({ kind: "hull", part: "bulkhead", deck: word, closes: true, pts: face, sortAt: centroid(face), outward: v(x === pts[0][0] ? -1 : 1, 0, 0) });
      });
    });
    return figs;
  }

  var PROFILE_HULLS = typeof WeakMap === "function" ? new WeakMap() : null; // drawn once a profile

  /**
   * The hull's figures from her profile (B5.1, §6), in SHIP COORDINATES as `hullFigures`, each
   * long line cut at the stations so that the painter sorts it piece by piece:
   * - `deck` strips (class `strip`), each deck of `decks_m` at its own heights and over its
   *   extent, at DECK_SHARE of the rail's half-breadth (or of the side's at the deck's height,
   *   where the side flares below the rail), the lowest first, each sorted DECK_BEHIND_M
   *   farther than its middle and seen only from above (`outward`);
   * - `bottom` strips across the cut, between the two sides' low edges;
   * - `side` strips, one polygon a side between each two neighbouring stations from the low
   *   edge to the top of the side, each sorted at its middle (`sortAt`); on each, a hair nearer
   *   (the same point, later), the main `wale` and the `band` of each deck's ports, each seen
   *   only from outboard (`outward`), and the `outline` along its top and its low edge (the cut, the stem, the post, the transom's
   *   edge), stroked with no fill. One outline a side, sorted at one depth, is painted over by
   *   its own near strips, or paints the far rail over the near side seen on the bow;
   * - `transom` strips across the stern, up its line from the counter's knuckle to the
   *   taffrail, with the outline across the knuckle and the taffrail;
   * - the `bulkhead`, where the rail ends abaft the stem head: the face across the bow between
   *   the two sides' tops along the head rule, so that the bow is not hollow seen from ahead;
   *   and one across the ship where a deck ends with another running on under it
   *   (`deckEndFigures`).
   */
  function profileHullFigures(hull) {
    var profile = drawnProfile(hull);
    var kept = PROFILE_HULLS && PROFILE_HULLS.get(profile);
    if (kept) return kept;
    var H = profileHull(profile);
    var st = H.stations;
    var figs = [];
    function at(s, sign, p) {
      return v(s.x, sign * p[1], p[0]);
    }
    function low(s) {
      return s.pts[0];
    }
    function top(s) {
      return s.pts[s.pts.length - 1];
    }
    /** A band between two lines of height along a strip, on the drawn side: `zl(x)` and `zu(x)`
     *  over [x0, x1], cut to the side's low edge and top; null where nothing is left. */
    function band(a, b, sign, x0, x1, zl, zu) {
      var xa = Math.max(a.x, x0), xb = Math.min(b.x, x1);
      if (xb - xa < 1e-6) return null;
      function edge(x, upper) {
        var t = b.x > a.x ? (x - a.x) / (b.x - a.x) : 0;
        var lo = low(a)[0] + (low(b)[0] - low(a)[0]) * t;
        var hi = top(a)[0] + (top(b)[0] - top(a)[0]) * t;
        var z = Math.min(Math.max(upper ? zu(x) : zl(x), lo), hi);
        var hb = hbOnStation(a, z) + (hbOnStation(b, z) - hbOnStation(a, z)) * t;
        return v(x, sign * hb, z);
      }
      var pts = [edge(xa, false), edge(xb, false), edge(xb, true), edge(xa, true)];
      return pts[3][2] - pts[0][2] > 1e-6 || pts[2][2] - pts[1][2] > 1e-6 ? pts : null;
    }
    var wales = profile.wales_m && profile.wales_m.length ? profile.wales_m : null;
    // a deck's band where its ports are cut in the side (`portsInSide`): not where the guns fire
    // over it (the 64's forecastle and roundhouse carronades)
    var portRuns = [];
    if (PORT_BANDS) {
      Object.keys(profile.ports_m || {}).forEach(function (word) {
        var ports = profile.ports_m[word];
        var size = (profile.port_size_m || {})[word];
        if (!ports || !ports.length || !size) return;
        if (portsInSide(profile, ports, size)) portRuns.push({ deck: word, ports: ports, x0: ports[0][0] - size[0] / 2, x1: ports[ports.length - 1][0] + size[0] / 2, depth: size[1] });
      });
    }

    // the decks first, the lowest first: at the same depth a higher deck is drawn over a lower
    // one, and the side over a deck (dead ahead or astern a deck and the strip beside it tie)
    var decks = profile.decks_m || {};
    Object.keys(decks)
      .map(function (word) {
        var pts = decks[word];
        var mean = 0;
        pts.forEach(function (p) {
          mean += p[1] / pts.length;
        });
        return { word: word, pts: pts, mean: mean };
      })
      .sort(function (p, q) {
        return p.mean - q.mean;
      })
      .forEach(function (d) {
        var d0 = d.pts[0][0], d1 = d.pts[d.pts.length - 1][0];
        function edge(x, sign) {
          // inside the rail, and inside the side at its own height where the side flares
          // below the rail toward the ends
          var z = lineAt(d.pts, x);
          var hb = Math.min(H.railHB(x), hbOnStation(H.station(x), z));
          return v(x, sign * DECK_SHARE * hb, z);
        }
        for (var j = 0; j + 1 < st.length; j++) {
          var xa = Math.max(st[j].x, d0), xb = Math.min(st[j + 1].x, d1);
          if (xb - xa < 1e-6) continue;
          var plank = [edge(xa, 1), edge(xb, 1), edge(xb, -1), edge(xa, -1)];
          figs.push({ kind: "hull", part: "deck", cls: "strip", deck: d.word, pts: plank, sortBias: DECK_BEHIND_M, outward: faceOut(plank, 0) });
        }
      });

    // the bottom across the cut, between the two sides' low edges, so that a hull heeled away
    // from the viewer does not show her low decks through it (the drawn depth is B5.6's)
    for (var c = 0; c + 1 < st.length; c++) {
      var ca = low(st[c]), cb = low(st[c + 1]);
      if (ca[0] > CUT_Z_M + 1e-9 || cb[0] > CUT_Z_M + 1e-9) continue;
      var floor = [at(st[c], 1, ca), at(st[c + 1], 1, cb), at(st[c + 1], -1, cb), at(st[c], -1, ca)];
      figs.push({ kind: "hull", part: "bottom", cls: "strip", pts: floor });
    }

    for (var i = 0; i + 1 < st.length; i++) {
      var a = st[i], b = st[i + 1];
      var bPts = sidePts(b); // the strip abaft the knuckle's station stands on the side
      [1, -1].forEach(function (sign) {
        var side = sign > 0 ? "starboard" : "larboard";
        var la = at(a, sign, low(a)), ta = at(a, sign, top(a)), lb = at(b, sign, bPts[0]), tb = at(b, sign, top(b));
        var mid = centroid([la, ta, tb, lb]);
        var pts = a.pts
          .map(function (p) {
            return at(a, sign, p);
          })
          .concat(
            bPts
              .slice()
              .reverse()
              .map(function (p) {
                return at(b, sign, p);
              })
          );
        figs.push({ kind: "hull", part: "side", side: side, cls: "strip", pts: pts, sortAt: mid });
        if (wales) {
          var w = band(a, b, sign, wales[0][0], wales[wales.length - 1][0], function (x) {
            return lineAt(wales, x, 1);
          }, function (x) {
            return lineAt(wales, x, 2);
          });
          if (w) figs.push({ kind: "hull", part: "wale", side: side, cls: "strip", pts: w, sortAt: mid, outward: faceOut(w, sign) });
        }
        portRuns.forEach(function (run) {
          var sill = function (x) {
            return lineAt(run.ports, x, 1);
          };
          var p = band(a, b, sign, run.x0, run.x1, sill, function (x) {
            return sill(x) + run.depth;
          });
          if (p) figs.push({ kind: "hull", part: "band", side: side, cls: "strip", deck: run.deck, pts: p, sortAt: mid, outward: faceOut(p, sign) });
        });
        figs.push({ kind: "hull", part: "outline", side: side, pts: [ta, tb], sortAt: mid });
        figs.push({ kind: "hull", part: "outline", side: side, pts: [la, lb], sortAt: mid });
        // at the knuckle, from the post out to the transom's edge
        if (a.post) figs.push({ kind: "hull", part: "outline", side: side, pts: [la, at(a, sign, a.pts[1])], sortAt: mid });
        // the ends' own edges: the stern's or the bow's where a station stands upright there
        [[i === 0, a], [i + 2 === st.length, b]].forEach(function (end) {
          if (!end[0] || sidePts(end[1]).length < 2) return;
          figs.push({
            kind: "hull",
            part: "outline",
            side: side,
            pts: sidePts(end[1]).map(function (p) {
              return at(end[1], sign, p);
            }),
            sortAt: mid,
          });
        });
      });
    }

    // the transom: up the stern's line from the knuckle to the taffrail, on the sides' after
    // edges (the stations whose low edge is the transom's), or the aftmost station's
    var aft = st.filter(function (s) {
      return s.on === "transom";
    });
    var edgeAft = aft.length
      ? aft
          .map(function (s) {
            return at(s, 1, sidePts(s)[0]);
          })
          .reverse()
      : st[0].pts
          .filter(function (p) {
            return p[0] >= H.knuckle - 1e-9;
          })
          .map(function (p) {
            return at(st[0], 1, p);
          });
    var stern0 = st[0];
    var taff = at(stern0, 1, top(stern0));
    if (!edgeAft.length || len(sub(edgeAft[edgeAft.length - 1], taff)) > 1e-9) edgeAft.push(taff);
    // in strips across the stern too, each sorted at its own middle on the stern's line, so that
    // the decks inside are drawn behind it seen from astern
    function across(p) {
      return v(p[0], -p[1], p[2]);
    }
    for (var e = 0; e + 1 < edgeAft.length; e++) {
      var p0 = edgeAft[e], p1 = edgeAft[e + 1];
      var face = [p0, p1, across(p1), across(p0)];
      var middle = centroid(face);
      figs.push({ kind: "hull", part: "transom", cls: "strip", pts: face, sortAt: middle });
      if (e === 0) figs.push({ kind: "hull", part: "outline", pts: [p0, across(p0)], sortAt: middle }); // the knuckle
      if (e + 2 === edgeAft.length) figs.push({ kind: "hull", part: "outline", pts: [p1, across(p1)], sortAt: middle }); // the taffrail
    }

    // where a deck ends with another running on under it, the face across the ship between them
    figs.push.apply(
      figs,
      deckEndFigures(
        profile,
        function (x) {
          return top(H.station(x))[0];
        },
        function (x, z) {
          return hbOnStation(H.station(x), z);
        }
      )
    );

    // a profile with no stem ends forward in an upright station: its face closes the bow
    var foremost = st[st.length - 1];
    if (foremost.pts.length > 1) {
      var bow = foremost.pts.map(function (p) {
        return at(foremost, 1, p);
      });
      figs.push({ kind: "hull", part: "bulkhead", pts: bow.concat(bow.slice().reverse().map(across)) });
    }
    // the head rule's face across the bow, from the rail's end to the stem head
    if (H.headRule) {
      var fore = st.filter(function (s) {
        return s.x >= H.railEnd[0] - 1e-9;
      });
      var cap = fore.map(function (s) {
        return at(s, 1, top(s));
      });
      if (cap.length > 1) {
        figs.push({
          kind: "hull",
          part: "bulkhead",
          pts: cap.concat(
            cap
              .slice()
              .reverse()
              .map(function (p) {
                return v(p[0], -p[1], p[2]);
              })
          ),
        });
      }
    }
    figs.forEach(function (f) {
      f.sea = true; // below the water as the owner chooses (UNDERWATER)
    });
    if (PROFILE_HULLS) PROFILE_HULLS.set(profile, figs);
    return figs;
  }

  // -- the hull's form as served (package 75, B5.6) ----------------------------------------

  /** The hull as drawn, served by /api/ship for a file with a profile (`hull.stations`, stage
   *  0H: freesail/ship/form.py's stations, the stern's closure first and the stem's last, each
   *  station its [x, z, hb] from its lowest point up to the top of the side), else null. */
  function servedStations(hull) {
    var st = hull && hull.stations;
    return drawnProfile(hull) && st && st.length >= 3 ? st : null;
  }

  /** The last of a station's points at or below height z, its index; -1 below its lowest. */
  function belowOn(pts, z) {
    for (var i = pts.length - 1; i >= 0; i--) if (pts[i][1] <= z) return i;
    return -1;
  }

  /** A station's point at height z, [x, z, hb] (x moves up a closure): straight between its
   *  points, held at its lowest and its highest; where two points stand at one height (a
   *  transom's foot), the upper from that height up (form.py's `_hb_on`). */
  function pointOn(pts, z) {
    var n = pts.length;
    if (z <= pts[0][1]) return [pts[0][0], z, pts[0][2]];
    if (z >= pts[n - 1][1]) return [pts[n - 1][0], z, pts[n - 1][2]];
    var i = belowOn(pts, z);
    var p = pts[i], q = pts[i + 1];
    if (q[1] <= p[1]) return [p[0], z, p[2]];
    var t = (z - p[1]) / (q[1] - p[1]);
    return [p[0] + (q[0] - p[0]) * t, z, p[2] + (q[2] - p[2]) * t];
  }

  function samePoint(p, q) {
    return Math.abs(p[0] - q[0]) < 1e-9 && Math.abs(p[1] - q[1]) < 1e-9 && Math.abs(p[2] - q[2]) < 1e-9;
  }

  /**
   * The served stations as the viewer draws them (B5.6, §6), aft to forward, each {pts, x, cut,
   * low, top}: its points [x, z, hb] low to high, cut at the drawn depth D = max(0.8 m, its
   * half-breadth at the water x tan UNDERWATER_HEEL_DEG) where it goes deeper, and kept whole
   * where it does not (no deeper than the hull). The first and the last are the stern's and the
   * stem's closures, whose x follows their line up (x null); the others stand at one x each.
   *
   * The low line runs aft to forward round the hull's lower edge: down the stern's line from
   * the taffrail to its cut, along the bottom through the stations that reach the cut, and up
   * the stem's line to the stem head. A station over the counter or along the bow (form.py's
   * end stations, at the rail's points beyond the others) stands on it where the stern's or the
   * stem's line crosses its x; each station's `pos` is its lowest point's place on it. Between
   * two stations the side's low edge is the low line between their places.
   *
   * Also: `hbAt(x, z)`, the drawn side's half-breadth (form.py's rule: straight at each height
   * from station to station and on to the stern's and the stem's lines, nothing outside them
   * or above the top of the side); `topAt(x)` and `lowAt(x)`, the side's top and low edge.
   */
  function formHull(hull) {
    var tanHeel = Math.tan((UNDERWATER_HEEL_DEG * Math.PI) / 180);
    var served = servedStations(hull);
    var all = served.map(function (pts, i) {
      var top = pts[pts.length - 1];
      var water = pts[0][1] < 0 && top[1] > 0 ? pointOn(pts, 0)[2] : 0;
      var floor = -Math.max(-CUT_Z_M, water * tanHeel);
      var cut = pts[0][1] < floor - 1e-9;
      var kept = pts;
      if (cut) {
        kept = [pointOn(pts, floor)];
        pts.forEach(function (p) {
          if (p[1] > floor + 1e-9) kept.push(p);
        });
      }
      var end = i === 0 || i === served.length - 1;
      return { pts: kept, x: end ? null : pts[0][0], cut: cut, low: kept[0], top: kept[kept.length - 1], depth: -floor };
    });
    var aft = all[0], fore = all[all.length - 1];
    var mid = all.slice(1, -1).filter(function (s) {
      return s.top[1] - s.low[1] > 1e-6;
    });
    var S = [aft].concat(mid, [fore]);

    /** The segment of a closure's line on which a point stands (its index), or -1. */
    function segmentOn(line, p) {
      for (var i = 0; i + 1 < line.length; i++) {
        var a = line[i], b = line[i + 1];
        if (p[1] < Math.min(a[1], b[1]) - 1e-9 || p[1] > Math.max(a[1], b[1]) + 1e-9) continue;
        var x = b[1] > a[1] ? a[0] + ((b[0] - a[0]) * (p[1] - a[1])) / (b[1] - a[1]) : a[0];
        if (Math.abs(x - p[0]) <= ON_LINE_M) return i;
      }
      return -1;
    }
    var onAft = {}, onFore = {};
    mid.forEach(function (s) {
      if (s.cut) return;
      var j = segmentOn(aft.pts, s.low);
      if (j >= 0) {
        s.on = "aft";
        (onAft[j] = onAft[j] || []).push(s);
        return;
      }
      j = segmentOn(fore.pts, s.low);
      if (j >= 0) {
        s.on = "fore";
        (onFore[j] = onFore[j] || []).push(s);
      }
    });
    var L = [];
    function place(s) {
      if (L.length && samePoint(L[L.length - 1], s.low)) s.pos = L.length - 1;
      else {
        s.pos = L.length;
        L.push(s.low);
      }
    }
    function pushLine(p) {
      if (!L.length || !samePoint(L[L.length - 1], p)) L.push(p);
    }
    // down the stern's line, the stations over the counter in their places on it
    for (var k = aft.pts.length - 1; k >= 0; k--) {
      pushLine(aft.pts[k]);
      if (k > 0) {
        (onAft[k - 1] || [])
          .sort(function (p, q) {
            return q.low[1] - p.low[1];
          })
          .forEach(place);
      }
    }
    var bottomFrom = L.length - 1;
    mid.forEach(function (s) {
      if (!s.on) place(s);
    });
    var bottomTo = L.length;
    // up the stem's line, the stations along the bow in their places on it
    for (k = 0; k < fore.pts.length; k++) {
      pushLine(fore.pts[k]);
      (onFore[k] || [])
        .sort(function (p, q) {
          return p.low[1] - q.low[1];
        })
        .forEach(place);
    }
    aft.pos = 0;
    fore.pos = L.length - 1;

    var tops = S.map(function (s) {
      return [s.top[0], s.top[1]];
    });
    function topAt(x) {
      return lineAt(tops, x);
    }
    function lowAt(x) {
      var best = Infinity;
      for (var i = 1; i < L.length; i++) {
        var p = L[i - 1], q = L[i];
        if ((p[0] - x) * (q[0] - x) > 0) continue;
        var z = q[0] === p[0] ? Math.min(p[1], q[1]) : p[1] + ((q[1] - p[1]) * (x - p[0])) / (q[0] - p[0]);
        best = Math.min(best, z);
      }
      return best;
    }
    function hbAt(x, z) {
      if (z > topAt(x) + 1e-6 || z < lowAt(x) - 1e-6) return 0;
      // the side at height z, aft to forward: the stern's line, each station that stands there
      // (held at its top where the top of the side rises between it and the next), the stem's
      var line = [];
      function add(s, closure) {
        if (z < s.low[1] - 1e-9 || (closure && z > s.top[1] + 1e-9)) return;
        var p = pointOn(s.pts, Math.min(z, s.top[1]));
        var px = closure ? p[0] : s.x;
        if (!line.length || px > line[line.length - 1][0] + 1e-9) line.push([px, p[2]]);
      }
      add(aft, true);
      mid.forEach(function (s) {
        add(s, false);
      });
      add(fore, true);
      if (!line.length || x < line[0][0] - 1e-9 || x > line[line.length - 1][0] + 1e-9) return 0;
      return lineAt(line, x);
    }
    return { stations: S, aft: aft, fore: fore, mid: mid, low: L, bottom: [bottomFrom, bottomTo], hbAt: hbAt, topAt: topAt, lowAt: lowAt };
  }

  var FORM_HULLS = typeof WeakMap === "function" ? new WeakMap() : null; // drawn once a graph
  var DRAWN_RAILS = typeof WeakMap === "function" ? new WeakMap() : null; // reckoned once a profile
  var DRAWN_SIDES = typeof WeakMap === "function" ? new WeakMap() : null; // reckoned once a profile

  /** Her drawn side's half-breadth, (x, z) => metres, on a hull drawn from its profile: read by a
   *  boat's oars at her gunwale (package 82), the rig's lines having their own rail (`drawnRailAt`). */
  function drawnSideAt(hull) {
    var profile = drawnProfile(hull);
    var kept = DRAWN_SIDES && DRAWN_SIDES.get(profile);
    if (kept) return kept;
    var hb;
    if (servedStations(hull)) {
      hb = formHull(hull).hbAt;
    } else {
      var H = profileHull(profile);
      hb = function (x, z) {
        return hbOnStation(H.station(x), z);
      };
    }
    if (DRAWN_SIDES) DRAWN_SIDES.set(profile, hb);
    return hb;
  }

  /** Her drawn rail, (x) => {x, z, hb}, on a hull drawn from its profile: the top of the side at
   *  x, as the outline strokes it, straight from station to station, and its half-breadth, x held
   *  between the side's after end, the taffrail, and its fore end, the stem head. On the served
   *  stations, or the profile's own where the graph serves none. */
  function drawnRailAt(hull) {
    var profile = drawnProfile(hull);
    var kept = DRAWN_RAILS && DRAWN_RAILS.get(profile);
    if (kept) return kept;
    var tops; // [x, z, hb] aft to forward
    if (servedStations(hull)) {
      tops = formHull(hull).stations.map(function (s) {
        return s.top;
      });
    } else {
      tops = profileHull(profile).stations.map(function (st) {
        var pts = sidePts(st);
        var top = pts[pts.length - 1];
        return [st.x, top[0], top[1]];
      });
    }
    function at(x) {
      var held = Math.min(Math.max(x, tops[0][0]), tops[tops.length - 1][0]);
      return { x: held, z: lineAt(tops, held, 1), hb: lineAt(tops, held, 2) };
    }
    /** The rail's highest from x0 to x1: straight between stations, so at a station or an end. */
    at.highestBetween = function (x0, x1) {
      var top = Math.max(lineAt(tops, x0, 1), lineAt(tops, x1, 1));
      tops.forEach(function (t) {
        if (t[0] > x0 && t[0] < x1 && t[1] > top) top = t[1];
      });
      return top;
    };
    if (DRAWN_RAILS) DRAWN_RAILS.set(profile, at);
    return at;
  }

  /**
   * The hull's figures on the served stations (B5.6, §6), in SHIP COORDINATES as `hullFigures`,
   * each marked `sea` (drawn below the water as UNDERWATER has it):
   * - `side` strips, one polygon a side between each two neighbouring stations, from the low
   *   line to the top of the side, each sorted at its middle; on each, a hair nearer (its middle,
   *   later), the main `wale`, the channel wale (`wale`, class `channel`) and the `band` of
   *   each deck's ports, each seen only from outboard (`outward`, so not on the far bulwark's
   *   inside seen over the near side); and the `outline` along its top and its stretch of the low
   *   line;
   * - `bottom` strips across the low line where it runs along the bottom;
   * - `deck` strips, each deck at DECK_SHARE of the drawn side's half-breadth at its height, each
   *   seen only from above;
   * - a `bulkhead` across the ship where a deck ends with another running on under it
   *   (`deckEndFigures`);
   * - the stern by `form.stern.type`: square or raked, the `transom` from its knuckle at its
   *   edges, its foot rounded up by `round_up_m` to the middle line, up the stern's line to the
   *   taffrail at `transom_hb_m`; round, none, the strips closing to the middle line;
   * - each band of `lights_m`, n plain dark marks (`light`) spread within its half-breadth across
   *   the transom or the drawn face of a round stern; no opening (the ports are package 81's);
   * - each tier of `galleries_m`, a plain box (`gallery`) on each quarter at its extent and
   *   heights, standing GALLERY_OUT_M out from the side;
   * - `head`: the knee between `head_m` and the stem, under `head_top_m` where a file has its upper
   *   edge and level from its top where none has, HEAD_SIDING_M each side of the middle line,
   *   from the drawn depth to the head's top and back to the stem head, with a plain shape (class
   *   `figure`, `scroll` or `billet`) at its top as `form.head` says;
   * - the `bulkhead` across the bow under the head rule, where the rail ends abaft the stem head.
   */
  function formHullFigures(hull) {
    var served = servedStations(hull);
    var kept = FORM_HULLS && FORM_HULLS.get(served);
    if (kept) return kept;
    var profile = drawnProfile(hull);
    var H = formHull(hull);
    var S = H.stations, L = H.low;
    var figs = [];
    function at(p, sign) {
      return v(p[0], sign * p[2], p[1]);
    }
    function across(p) {
      return v(p[0], -p[1], p[2]);
    }
    function between(lo, hi, z) {
      return Math.min(Math.max(z, lo), hi);
    }

    // the decks first, the lowest first: at the same depth a higher deck is drawn over a lower
    // one, and the side over a deck
    var decks = profile.decks_m || {};
    Object.keys(decks)
      .map(function (word) {
        var pts = decks[word];
        var mean = 0;
        pts.forEach(function (p) {
          mean += p[1] / pts.length;
        });
        return { word: word, pts: pts, mean: mean };
      })
      .sort(function (p, q) {
        return p.mean - q.mean;
      })
      .forEach(function (d) {
        var d0 = d.pts[0][0], d1 = d.pts[d.pts.length - 1][0];
        var xs = d.pts.map(function (p) {
          return p[0];
        });
        H.mid.forEach(function (s) {
          if (s.x > d0 && s.x < d1) xs.push(s.x);
        });
        xs.sort(function (a, b) {
          return a - b;
        });
        function edge(x, sign) {
          var z = lineAt(d.pts, x);
          var hb = H.hbAt(x, z);
          return v(x, sign * (hull.open ? Math.max(hb - LINING_M, 0) : DECK_SHARE * hb), z); // a boat's to her plank
        }
        for (var j = 0; j + 1 < xs.length; j++) {
          var xa = xs[j], xb = xs[j + 1];
          if (xb - xa < 1e-6) continue;
          var plank = [edge(xa, 1), edge(xb, 1), edge(xb, -1), edge(xa, -1)];
          figs.push({ kind: "hull", part: "deck", cls: "strip", deck: d.word, pts: plank, sortBias: DECK_BEHIND_M, outward: faceOut(plank, 0) });
        }
      });

    figs.push.apply(figs, thwartFigures(hull, H.hbAt));

    // the bottom along the low line where it runs from the stern's cut to the stem's
    for (var c = H.bottom[0]; c < H.bottom[1]; c++) {
      var ca = L[c], cb = L[c + 1];
      figs.push({ kind: "hull", part: "bottom", cls: "strip", pts: [at(ca, 1), at(cb, 1), at(cb, -1), at(ca, -1)] });
    }

    // the bands on the side: the main wale, the channel wale, and each deck's strake of ports
    // where they are cut in the side below the rail (not where the guns fire over it)
    var bands = [];
    [["wales_m", ""], ["channel_wales_m", "channel"]].forEach(function (w) {
      var line = profile[w[0]];
      if (!line || !line.length) return;
      bands.push({
        part: "wale",
        cls: w[1] ? "strip " + w[1] : "strip",
        x0: line[0][0],
        x1: line[line.length - 1][0],
        zl: function (x) {
          return lineAt(line, x, 1);
        },
        zu: function (x) {
          return lineAt(line, x, 2);
        },
      });
    });
    if (PORT_BANDS) {
      Object.keys(profile.ports_m || {}).forEach(function (word) {
        var ports = profile.ports_m[word];
        var size = (profile.port_size_m || {})[word];
        if (!ports || !ports.length || !size || !portsInSide(profile, ports, size)) return;
        bands.push({
          part: "band",
          cls: "strip",
          deck: word,
          x0: ports[0][0] - size[0] / 2,
          x1: ports[ports.length - 1][0] + size[0] / 2,
          zl: function (x) {
            return lineAt(ports, x, 1);
          },
          zu: function (x) {
            return lineAt(ports, x, 1) + size[1];
          },
        });
      });
    }
    /** A band over one strip, [xa, xb] cut to its extent and, beside a closure, to where the
     *  stern's or the stem's line stands at its heights; its two ends on the drawn side, within
     *  the side's low edge and top, each following the side from the band's lower height to its
     *  upper through every height the strip's two stations have a point at. A straight chord
     *  between the two heights ran inside the side's curve, and from ahead and astern the side
     *  showed past it strip by strip, a comb along the band. Null where nothing is left. */
    function bandOn(A, B, sign, b) {
      var xa = Math.max(A === H.aft ? -Infinity : A.x, b.x0);
      var xb = Math.min(B === H.fore ? Infinity : B.x, b.x1);
      if (A === H.aft) xa = Math.max(xa, pointOn(A.pts, b.zl(xa))[0], pointOn(A.pts, b.zu(xa))[0]);
      if (B === H.fore) xb = Math.min(xb, pointOn(B.pts, b.zl(xb))[0], pointOn(B.pts, b.zu(xb))[0]);
      if (xb - xa < 1e-6) return null;
      var levels = A.pts.concat(B.pts)
        .map(function (p) {
          return p[1];
        })
        .sort(function (p, q) {
          return p - q;
        });
      /** The heights an end at x runs through, the band's lower to its upper: every height the
       *  strip's two stations have a point at, between which the side runs straight between
       *  stations; and, package 90 (nudge 97), more wherever the side at x stands off the straight
       *  line between two of those (`onTheSide`). Where the side runs to the stern's or the stem's
       *  line it can step: that line running level (a knuckle, the counter's foot), the side at
       *  each height below runs to one end of the run and above to the other. The Concepcion's
       *  lower tier's band, its after end at x -28.775 half a port aft of her aftmost port, crossed
       *  her knuckle's height, 2.82 m, where her side steps 0.38 m, and stood 0.244 m off it. */
      function heights(x) {
        var z0 = between(H.lowAt(x), H.topAt(x), b.zl(x));
        var z1 = between(H.lowAt(x), H.topAt(x), b.zu(x));
        var zs = [z0];
        levels.forEach(function (z) {
          if (z > zs[zs.length - 1] + 1e-6 && z < z1 - 1e-6) zs.push(z);
        });
        zs.push(z1);
        var out = [zs[0]];
        for (var i = 1; i < zs.length; i++) onTheSide(x, zs[i - 1], zs[i], 0, out);
        return out;
      }
      /** The heights from above `lo` to `hi` at x: split in two while the side stands more than
       *  BAND_ON_SIDE_M off the straight line between them at an eighth of it; where it still does
       *  after BAND_SPLITS halvings, the side steps there, and the end steps with it, a corner on
       *  either side of the height it steps at (found by halving to STEP_M). */
      function onTheSide(x, lo, hi, depth, out) {
        var hbLo = H.hbAt(x, lo), hbHi = H.hbAt(x, hi);
        var off = false;
        for (var k = 1; k < 8 && !off; k++) {
          var t = k / 8;
          off = Math.abs(H.hbAt(x, lo + (hi - lo) * t) - (hbLo + (hbHi - hbLo) * t)) > BAND_ON_SIDE_M;
        }
        if (!off) return out.push(hi);
        if (depth < BAND_SPLITS) {
          var m = (lo + hi) / 2;
          onTheSide(x, lo, m, depth + 1, out);
          onTheSide(x, m, hi, depth + 1, out);
          return;
        }
        var a = lo, b = hi;
        while (b - a > STEP_M) {
          var c = (a + b) / 2, hbC = H.hbAt(x, c);
          if (Math.abs(hbC - H.hbAt(x, a)) < Math.abs(H.hbAt(x, b) - hbC)) a = c;
          else b = c;
        }
        if (a > lo) out.push(a);
        out.push(b);
        if (hi > b) out.push(hi);
      }
      function onSide(x, z) {
        return v(x, sign * H.hbAt(x, z), z);
      }
      var aft = heights(xa), fore = heights(xb);
      if (!(aft[aft.length - 1] - aft[0] > 1e-6 || fore[fore.length - 1] - fore[0] > 1e-6)) return null;
      var pts = [onSide(xa, aft[0])];
      fore.forEach(function (z) {
        pts.push(onSide(xb, z));
      });
      aft.slice(1).reverse().forEach(function (z) {
        pts.push(onSide(xa, z));
      });
      return pts;
    }

    // the side, strip by strip: up the after station, down the forward one, and back along the
    // low line between their places on it (the stern's or the stem's line beside a closure)
    var stripOf = { starboard: [], larboard: [] };
    for (var i = 0; i + 1 < S.length; i++) {
      var A = S[i], B = S[i + 1];
      if (A === H.aft && B === H.fore) continue;
      var ring = [];
      var k;
      if (A === H.aft) {
        for (k = B.pos; k >= 0; k--) ring.push(L[k]);
        for (k = B.pts.length - 1; k >= 1; k--) ring.push(B.pts[k]);
      } else {
        A.pts.forEach(function (p) {
          ring.push(p);
        });
        if (B === H.fore) for (k = L.length - 1; k > A.pos; k--) ring.push(L[k]);
        else {
          for (k = B.pts.length - 1; k >= 0; k--) ring.push(B.pts[k]);
          for (k = B.pos - 1; k > A.pos; k--) ring.push(L[k]);
        }
      }
      var lowPath = L.slice(A.pos, B.pos + 1);
      [1, -1].forEach(function (sign) {
        var side = sign > 0 ? "starboard" : "larboard";
        var pts = ring.map(function (p) {
          return at(p, sign);
        });
        var mid = centroid(pts);
        // `faces`: seen from inside, it goes first (`project`), by the part of it above the water,
        // the run's turn under it not counting. A closing strip, twisted, has no one way.
        var above = pts.filter(function (p) {
          return p[2] >= 0;
        });
        var strip = { kind: "hull", part: "side", side: side, cls: "strip", pts: pts, sortAt: mid, faces: A === H.aft || B === H.fore ? null : faceOut(above.length >= 3 ? above : pts, sign) };
        figs.push(strip);
        stripOf[side].push({ A: A, B: B, fig: strip });
        bands.forEach(function (b) {
          var p = bandOn(A, B, sign, b);
          if (p) figs.push({ kind: "hull", part: b.part, side: side, cls: b.cls, deck: b.deck, pts: p, sortAt: mid, outward: faceOut(p, sign) });
        });
        figs.push({ kind: "hull", part: "outline", side: side, pts: [at(A.top, sign), at(B.top, sign)], sortAt: mid });
        figs.push({
          kind: "hull",
          part: "outline",
          side: side,
          pts: lowPath.map(function (p) {
            return at(p, sign);
          }),
          sortAt: mid,
        });
      });
    }

    var stern = (profile.form || {}).stern || null;
    var face = stern && stern.type !== "round" && stern.transom_hb_m ? transomFigures(H.aft, stern) : null;
    if (face) figs.push.apply(figs, face.figs);
    if (stern) figs.push.apply(figs, lightFigures(H, stern, face, stripOf));
    if (stern) figs.push.apply(figs, galleryFigures(H, stern));
    figs.push.apply(figs, headFigures(H, profile));
    figs.push.apply(figs, deckEndFigures(profile, H.topAt, H.hbAt));

    // the head rule's face across the bow, from the rail's end to the stem head, so that the bow
    // is not hollow seen from ahead (B5.1's bulkhead)
    var railEnd = profile.rail_m[profile.rail_m.length - 1];
    if (H.fore.top[0] > railEnd[0] + 1e-6) {
      var cap = S.filter(function (s) {
        return s.top[0] >= railEnd[0] - 1e-9;
      }).map(function (s) {
        return at(s.top, 1);
      });
      if (cap.length > 1) figs.push({ kind: "hull", part: "bulkhead", pts: cap.concat(cap.slice().reverse().map(across)) });
    }
    figs.forEach(function (f) {
      // an open boat's boards and thwarts are dry: rolled under the water's level they are still
      // seen, within her sides, and not the sea in their place
      f.sea = !(hull.open && f.part === "deck");
    });
    if (FORM_HULLS) FORM_HULLS.set(served, figs);
    return figs;
  }

  /**
   * A square or raked stern's transom (B5.6): the face across the stern between the two sides'
   * edges on the stern's line, from its foot to the taffrail, in strips at the line's points
   * and at each band of lights' heights, each sorted at its middle. Its foot at its edges is the
   * knuckle (`knuckle_z_m`), where the served stern's line closes to the transom's half-breadth
   * (`transom_hb_m`'s second); from there it is rounded up `round_up_m` to the middle line, as a
   * beam rounds up (the 64's wing transom, 4 in higher at the middle line than at its ends, on
   * her body plan), an arch on the stern's line at its heights. Under the arch, the tuck, the
   * planking's end below the wing transom, is drawn as the side (class `tuck`), so that the
   * stern is not open there. Its top the taffrail across `transom_hb_m`'s first. The outline
   * along its foot and across its top. Returns {figs, strips (each {z0, z1, fig}), on (the edge
   * at a height)}, or null.
   */
  function transomFigures(aft, stern) {
    var pts = aft.pts;
    var first = -1;
    for (var i = 0; i < pts.length; i++) {
      if (pts[i][2] > 1e-9) {
        first = i;
        break;
      }
    }
    if (first < 0) return null;
    var edge = pts.slice(first); // the transom's edge, its foot up to the taffrail
    var zk = edge[0][1], top = edge[edge.length - 1][1];
    if (top - zk < 1e-6) return null;
    var rise = Math.min(Math.max(stern.round_up_m || 0, 0), top - zk);
    function on(z) {
      return pointOn(edge, z);
    }
    var lights = (stern.lights_m || []).map(function (b) {
      return [b[0], b[1]];
    });
    var inside = function (z) {
      return lights.some(function (b) {
        return z > b[0] + 1e-9 && z < b[1] - 1e-9;
      });
    };
    // the levels above the arch's crown: the lowest strip runs from the arch up to the first
    var crown = zk + rise;
    var zs = [zk, top];
    edge.forEach(function (p) {
      if (p[1] > crown && p[1] < top && !inside(p[1])) zs.push(p[1]);
    });
    lights.forEach(function (b) {
      b.forEach(function (z) {
        if (z > crown && z < top) zs.push(z);
      });
    });
    zs = zs
      .sort(function (a, b) {
        return a - b;
      })
      .filter(function (z, j, all) {
        return j === 0 || z - all[j - 1] > 1e-6;
      });
    var figs = [], strips = [];
    function corner(z, sign) {
      var p = on(z);
      return v(p[0], sign * p[2], z);
    }
    // the foot, an arch from the knuckle at the edges up to its crown at the middle line
    var half = on(zk)[2];
    var foot = [];
    for (var j = -ROUND_UP_SAMPLES; j <= ROUND_UP_SAMPLES; j++) {
      var t = j / ROUND_UP_SAMPLES;
      var z = zk + rise * (1 - t * t);
      foot.push(v(on(z)[0], half * t, z));
    }
    for (var e = 0; e + 1 < zs.length; e++) {
      var lower = e === 0 && rise > 1e-6 ? foot : [corner(zs[e], -1), corner(zs[e], 1)];
      var quad = lower.concat([corner(zs[e + 1], 1), corner(zs[e + 1], -1)]);
      var middle = centroid([corner(zs[e], -1), corner(zs[e], 1), corner(zs[e + 1], 1), corner(zs[e + 1], -1)]);
      var strip = { kind: "hull", part: "transom", cls: "strip", pts: quad, sortAt: middle, faces: v(-1, 0, 0) };
      figs.push(strip);
      strips.push({ z0: zs[e], z1: zs[e + 1], fig: strip });
      // under the arch, the tuck, sorted with the strip above it
      if (e === 0 && rise > 1e-6) figs.push({ kind: "hull", part: "transom", cls: "strip tuck", pts: foot, sortAt: middle });
    }
    var low = strips[0].fig.sortAt, high = strips[strips.length - 1].fig.sortAt;
    figs.push({ kind: "hull", part: "outline", pts: foot, sortAt: low }); // the knuckle
    figs.push({ kind: "hull", part: "outline", pts: [corner(top, -1), corner(top, 1)], sortAt: high }); // the taffrail
    return { figs: figs, strips: strips, on: on };
  }

  /**
   * Each band of `lights_m` (B5.6; §5.0 principle 9): n plain dark marks across the stern's face
   * in n even bays within ±hb, each LIGHT_SHARE of its bay across, from the band's low z to its
   * high: on the transom (on its strip there, and sorted with it), cut to the transom's foot and
   * top, or on the drawn face of a round stern (the side at that half-breadth and height, sorted
   * with the side's strip there).
   */
  function lightFigures(H, stern, face, stripOf) {
    var figs = [];
    (stern.lights_m || []).forEach(function (band, b) {
      var zl = band[0], zh = band[1], n = Math.round(band[2]), hb = band[3];
      if (face) {
        // on the transom and nowhere above or below it: the razee's band, filed above her
        // taffrail (her short roundhouse not yet in her profile), is cut to it
        zl = Math.max(zl, face.strips[0].z0);
        zh = Math.min(zh, face.strips[face.strips.length - 1].z1);
      }
      if (!(n >= 1) || !(hb > 0) || !(zh > zl + 1e-6)) return;
      var bay = (2 * hb) / n;
      var host = null;
      if (face) {
        var zm = 0.5 * (zl + zh);
        face.strips.forEach(function (s) {
          if (zm >= s.z0 - 1e-9 && zm <= s.z1 + 1e-9 && !host) host = s.fig;
        });
        if (!host) host = face.strips[zm < face.strips[0].z0 ? 0 : face.strips.length - 1].fig;
      }
      var xl = face ? face.on(zl)[0] : 0, xh = face ? face.on(zh)[0] : 0;
      for (var i = 0; i < n; i++) {
        var yc = -hb + bay * (i + 0.5);
        var y0 = yc - (LIGHT_SHARE * bay) / 2, y1 = yc + (LIGHT_SHARE * bay) / 2;
        // each seen only from abaft its face (`outward`): aft and down the transom's rake, or
        // out round a round stern
        var mark = { kind: "hull", part: "light", band: b };
        if (face) {
          mark.pts = [v(xl, y0, zl), v(xl, y1, zl), v(xh, y1, zh), v(xh, y0, zh)];
          mark.sortAt = host.sortAt;
          mark.outward = v(-1, 0, (xh - xl) / (zh - zl));
        } else {
          mark.pts = [roundFace(H, y0, zl), roundFace(H, y1, zl), roundFace(H, y1, zh), roundFace(H, y0, zh)];
          if (mark.pts.indexOf(null) >= 0) continue;
          mark.sortAt = roundHost(stripOf, yc, centroid(mark.pts));
          mark.outward = v(-1, yc / hb, 0);
        }
        figs.push(mark);
      }
    });
    return figs;
  }

  /** On a round stern, the drawn side's point at half-breadth |y| and height z, nearest the
   *  stern: where the side, straight at that height from the stern's line forward station by
   *  station, first reaches |y|; null where it never does. */
  function roundFace(H, y, z) {
    var want = Math.abs(y);
    var prev = null;
    var line = [H.aft].concat(H.mid);
    for (var i = 0; i < line.length; i++) {
      var s = line[i];
      if (z < s.low[1] - 1e-9 || z > s.top[1] + 1e-9) continue;
      var p = pointOn(s.pts, z);
      var here = [s.x === null ? p[0] : s.x, p[2]];
      if (prev && here[1] >= want && prev[1] <= want) {
        var t = here[1] > prev[1] ? (want - prev[1]) / (here[1] - prev[1]) : 0;
        return v(prev[0] + (here[0] - prev[0]) * t, y, z);
      }
      if (!prev && here[1] >= want) return v(here[0], y, z);
      prev = here;
    }
    return null;
  }

  /** The side strip a mark on a round stern lies on (its side by y, its strip by x), whose sort
   *  point it takes; its own middle where there is none. */
  function roundHost(stripOf, y, mid) {
    var list = stripOf[y >= 0 ? "starboard" : "larboard"];
    for (var i = 0; i < list.length; i++) {
      var A = list[i].A, B = list[i].B;
      var x0 = A.x === null ? -Infinity : A.x, x1 = B.x === null ? Infinity : B.x;
      if (mid[0] >= x0 && mid[0] <= x1) return list[i].fig.sortAt;
    }
    return mid;
  }

  /**
   * Each tier of `galleries_m` (B5.6; §5.0 principle 9): a plain box on each quarter at its
   * extent [x_aft, x_fore] and heights [z_low, z_high], its inner edges on the drawn side, its
   * outer face GALLERY_OUT_M beyond the side's widest there; five faces a side, each sorted at
   * its own middle. No opening. A gallery hangs on the side: a tier is cut to the top of the side
   * over its extent and to the stern's line at its heights (the razee's, filed above and abaft
   * her taffrail, her short roundhouse not yet in her profile).
   */
  function galleryFigures(H, stern) {
    var figs = [];
    /** The side's half-breadth at x, at z or at the top of the side where z stands above it; the
     *  stern's line's at z abaft it. */
    function inner(x, z) {
      var hb = H.hbAt(x, Math.min(Math.max(z, H.lowAt(x)), H.topAt(x)));
      return hb > 0 ? hb : pointOn(H.aft.pts, z)[2];
    }
    (stern.galleries_m || []).forEach(function (tier, t) {
      var x0 = tier[0], x1 = tier[1], zl = tier[2], zh = tier[3];
      var tops = [x0, x1];
      H.mid.forEach(function (s) {
        if (s.x > x0 && s.x < x1) tops.push(s.x);
      });
      zh = Math.min.apply(null, [zh].concat(tops.map(H.topAt)));
      x0 = Math.max(x0, pointOn(H.aft.pts, zl)[0], pointOn(H.aft.pts, zh)[0]);
      if (!(x1 - x0 > 1e-6) || !(zh - zl > 1e-6)) return;
      var yi = { al: inner(x0, zl), ah: inner(x0, zh), fl: inner(x1, zl), fh: inner(x1, zh) };
      var out = Math.max(yi.al, yi.ah, yi.fl, yi.fh, inner(0.5 * (x0 + x1), 0.5 * (zl + zh))) + GALLERY_OUT_M;
      [1, -1].forEach(function (sign) {
        var side = sign > 0 ? "starboard" : "larboard";
        var faces = [
          [v(x0, out, zl), v(x1, out, zl), v(x1, out, zh), v(x0, out, zh)], // outboard
          [v(x0, yi.al, zl), v(x0, out, zl), v(x0, out, zh), v(x0, yi.ah, zh)], // aft
          [v(x1, yi.fl, zl), v(x1, out, zl), v(x1, out, zh), v(x1, yi.fh, zh)], // forward
          [v(x0, yi.ah, zh), v(x1, yi.fh, zh), v(x1, out, zh), v(x0, out, zh)], // its top
          [v(x0, yi.al, zl), v(x1, yi.fl, zl), v(x1, out, zl), v(x0, out, zl)], // its foot
        ];
        faces.forEach(function (f) {
          var pts = f.map(function (p) {
            return v(p[0], sign * p[1], p[2]);
          });
          figs.push({ kind: "hull", part: "gallery", side: side, tier: t, pts: pts, sortAt: centroid(pts) });
        });
      });
    });
    return figs;
  }

  /**
   * The head (B5.6): the knee of the head between its fore edge (`head_m`, and `stem_m` under it
   * where the knee leaves the stem above the water, so that the block does not start in the air)
   * and the stem (`stem_m`), from the foot of the stem's closure (the drawn depth, or where the low
   * line reaches the stem above it) up the knee to its top, straight back to the stem head and
   * down the stem, a block HEAD_SIDING_M each side of the middle line: its two sides, each seen
   * only from its own side, and its fore edge in strips (class `strip`) up the knee, and along its
   * top back to the stem head where nothing stands on it. At its top, its front on the knee, a plain shape for what `form.head` stands
   * there (FIGURE_SHARE): an upright oval for a figure, as broad across the ship as it is deep,
   * a round for a scroll and a block for a billet, each as broad as the knee; each drawn as its
   * two sides and its face across the ship at its middle, and the knee's fore edge stopping at
   * its foot. Seen ahead or astern, the head is a strip with the shape at its top. A knee whose
   * top stands below the stem head (the schooners', under the bowsprit) goes back level from its
   * top to the stem at that height and stops there: the straight line to the stem head filled a
   * wedge no sheet has. The block's back along the stem, across the ship (class `strip back`),
   * closes it: its sides stand off the stem by HEAD_SIDING_M, and seen from abaft the beam the sky
   * showed between them and the stem.
   */
  function headFigures(H, profile) {
    var knee = profile.head_m, stem = profile.stem_m;
    if (!knee || knee.length < 2 || !stem || stem.length < 2) return [];
    var floor = H.fore.low[1];
    /** A line of [x, z] points, z rising, from `floor` up. */
    function cutLine(line) {
      var out = [[xAtHeight(line, floor), floor]];
      line.forEach(function (p) {
        if (p[1] > floor + 1e-9) out.push(p);
      });
      return out;
    }
    var under = stem.filter(function (p) {
      return p[1] < knee[0][1] - 1e-9;
    });
    var front = cutLine(under.concat(knee)), back = cutLine(stem);
    if (front.length < 2 || back.length < 1) return [];
    var kneeTop = knee[knee.length - 1][1];
    // a head whose upper edge does not run level (a beak that rises to its tip): its own line
    // from the stem to the tip, `head_top_m`, closes it (package 135, V-g48: the xebec's)
    var top = profile.head_top_m && profile.head_top_m.length >= 2 ? profile.head_top_m : null;
    if (top) {
      back = back
        .filter(function (p) {
          return p[1] < top[0][1] - 1e-9;
        })
        .concat([[xAtHeight(stem, top[0][1]), top[0][1]]]);
    } else if (kneeTop < back[back.length - 1][1] - 1e-9) {
      back = back
        .filter(function (p) {
          return p[1] < kneeTop - 1e-9;
        })
        .concat([[xAtHeight(stem, kneeTop), kneeTop]]);
    }
    var figs = [];
    /** A shape of [x, z] points (along the ship) or [y, z] (across it at x) as figures: its two
     *  sides at ±half, each seen from its own side, or its face across the ship. The first drawn,
     *  the plate, sorts at its own middle; what stands on it sorts with it and so paints straight
     *  after it, wherever the two middles lie along the view. */
    var plateAt = {};
    function sides(outline, half, cls) {
      [1, -1].forEach(function (sign) {
        var pts = outline.map(function (p) {
          return v(p[0], sign * half, p[1]);
        });
        if (!plateAt[sign]) plateAt[sign] = centroid(pts);
        var f = { kind: "hull", part: "head", side: sign > 0 ? "starboard" : "larboard", pts: pts, sortAt: plateAt[sign], outward: v(0, sign, 0) };
        if (cls) f.cls = cls;
        figs.push(f);
      });
    }
    // the upper edge from the tip back to the stem, less the ends the two other lines have
    var tip = knee[knee.length - 1];
    var over = !top ? [] : top.slice(1).reverse().filter(function (p) {
      return Math.abs(p[0] - tip[0]) > 1e-9 || Math.abs(p[1] - tip[1]) > 1e-9;
    });
    sides(front.concat(over, back.slice().reverse()), HEAD_SIDING_M, null);
    var word = (profile.form || {}).head;
    var topZ = knee[knee.length - 1][1];
    var tall = FIGURE_SHARE * topZ;
    var shaped = tall > 0 && (word === "figure" || word === "scroll" || word === "billet");
    var foot = topZ; // where the knee's fore edge stops: under the shape, or at its top
    if (shaped) {
      var w = word === "figure" ? tall / 2 : word === "scroll" ? tall / 3 : tall / 4;
      var h = word === "figure" ? tall : word === "scroll" ? tall / 3 : tall / 2;
      var half = word === "figure" ? w / 2 : HEAD_SIDING_M;
      var zc = topZ - h / 2;
      var xc = xAtHeight(knee, zc) - w / 2;
      foot = topZ - h;
      var along = [], across = [];
      if (word === "billet") {
        along = [[xc - w / 2, foot], [xc + w / 2, foot], [xc + w / 2, topZ], [xc - w / 2, topZ]];
        across = [[-half, foot], [half, foot], [half, topZ], [-half, topZ]];
      } else {
        for (var j = 0; j < 16; j++) {
          var a = (2 * Math.PI * j) / 16;
          along.push([xc + (w / 2) * Math.cos(a), zc + (h / 2) * Math.sin(a)]);
          across.push([half * Math.cos(a), zc + (h / 2) * Math.sin(a)]);
        }
      }
      sides(along, half, word);
      var face = across.map(function (p) {
        return v(xc, p[0], p[1]);
      });
      figs.push({ kind: "hull", part: "head", cls: word, pts: face, sortAt: centroid(face) });
    }
    // the knee's fore edge, across the ship, up to the shape's foot or along the top to the stem
    // head
    var edge = front.filter(function (p) {
      return p[1] <= foot + 1e-9;
    });
    if (shaped && edge[edge.length - 1][1] < foot - 1e-9) edge.push([xAtHeight(knee, foot), foot]);
    if (!shaped) edge = edge.concat(over, [back[back.length - 1]]);
    for (var k = 0; k + 1 < edge.length; k++) {
      var p = edge[k], q = edge[k + 1];
      var strip = [v(p[0], -HEAD_SIDING_M, p[1]), v(q[0], -HEAD_SIDING_M, q[1]), v(q[0], HEAD_SIDING_M, q[1]), v(p[0], HEAD_SIDING_M, p[1])];
      figs.push({ kind: "hull", part: "head", cls: "strip", pts: strip, sortAt: centroid(strip) });
    }
    // its back along the stem, across the ship
    for (var m = 0; m + 1 < back.length; m++) {
      var c = back[m], e = back[m + 1];
      var closing = [v(c[0], -HEAD_SIDING_M, c[1]), v(e[0], -HEAD_SIDING_M, e[1]), v(e[0], HEAD_SIDING_M, e[1]), v(c[0], HEAD_SIDING_M, c[1])];
      figs.push({ kind: "hull", part: "head", cls: "strip back", pts: closing, sortAt: centroid(closing) });
    }
    return figs;
  }

  // -- projection --------------------------------------------------------------------

  /** Heel a point about the waterline (the x axis), positive to starboard. */
  function heelPoint(p, heel) {
    var c = Math.cos(heel), s = Math.sin(heel);
    return [p[0], p[1] * c + p[2] * s, -p[1] * s + p[2] * c];
  }

  /** Orthographic projection for a viewer at bearing `facing` from the ship. */
  function makeProjector(facing, heel) {
    var d = [-Math.cos(facing), -Math.sin(facing), 0]; // viewer -> ship
    var right = [Math.sin(facing), -Math.cos(facing), 0]; // up x d
    return function (p) {
      var q = heelPoint(p, heel || 0);
      return { x: dot(q, right), y: -q[2], depth: dot(q, d) };
    };
  }

  function projectPath(path, proj) {
    return path.map(function (seg) {
      return seg.map(proj);
    });
  }

  function meanDepth(points) {
    var s = 0;
    points.forEach(function (p) {
      s += p.depth;
    });
    return points.length ? s / points.length : 0;
  }

  /** The depth a figure is sorted at, seen by `proj` (`project`), from its projected points `all`
   *  (its path's or its points', when not given): a sail at its centre and a figure with a
   *  `sortAt` at that point, a figure marked `sortFar` at its farthest point, any other at the mean
   *  of its points; package 75, a figure inside another (a deck within the side) this much farther
   *  (`sortBias`); package 90 (nudge 97), a lower mast's foot no farther than FOOT_CLEAR_M short of
   *  each deck strip it stands on (`onDecks`). One rule, read by `project` and by the tests. */
  function sortDepth(f, proj, all) {
    if (!all) all = f.path ? [].concat.apply([], projectPath(f.path, proj)) : f.pts.map(proj);
    var at = f.sortAt || (f.kind === "sail" ? f.centre : null);
    var depth = at ? proj(at).depth : f.sortFar ? farDepth(all) : meanDepth(all);
    if (f.sortBias) depth += f.sortBias;
    if (f.onDecks) {
      f.onDecks.forEach(function (d) {
        depth = Math.min(depth, proj(d.at).depth + d.bias - FOOT_CLEAR_M);
      });
    }
    return depth;
  }

  /** The depth of the farthest of `points` from the viewer. */
  function farDepth(points) {
    return Math.max.apply(
      null,
      points.map(function (p) {
        return p.depth;
      })
    );
  }

  /** A projected polygon cut at the sea line (screen y = 0): the part above it (`below` false)
   *  or under it (true), as one polygon of three points or more; null where none is left. */
  function clipAtSea(pts, below) {
    function keep(p) {
      return below ? p.y >= 0 : p.y <= 0;
    }
    function cross(p, q) {
      var t = p.y / (p.y - q.y);
      return { x: p.x + (q.x - p.x) * t, y: 0, depth: p.depth + (q.depth - p.depth) * t };
    }
    var out = [];
    for (var i = 0; i < pts.length; i++) {
      var p = pts[i], q = pts[(i + 1) % pts.length];
      if (keep(p)) out.push(p);
      if (keep(p) !== keep(q) && p.y !== q.y) out.push(cross(p, q));
    }
    return out.length >= 3 ? out : null;
  }

  /** A projected line cut at the sea line: its runs above it (`below` false) or under it. */
  function runsAtSea(pts, below) {
    function keep(p) {
      return below ? p.y >= 0 : p.y <= 0;
    }
    var runs = [], run = [];
    for (var i = 0; i < pts.length; i++) {
      var p = pts[i], q = pts[i + 1];
      if (keep(p)) run.push(p);
      if (q && keep(p) !== keep(q) && p.y !== q.y) {
        var t = p.y / (p.y - q.y);
        var c = { x: p.x + (q.x - p.x) * t, y: 0, depth: p.depth + (q.depth - p.depth) * t };
        run.push(c);
        if (!keep(q)) {
          if (run.length > 1) runs.push(run);
          run = [];
        }
      }
    }
    if (run.length > 1) runs.push(run);
    return runs;
  }

  /** A hull figure as the sea leaves it (B5.6, UNDERWATER): above the sea line as drawn; under
   *  it, nothing ("hidden"), or the part there marked `under` ("faint"). Each piece keeps the
   *  figure's depth, so that the painter's order does not change. */
  function atSea(g, way) {
    var under = false, over = false;
    g.pts.forEach(function (p) {
      if (p.y > 0) under = true;
      if (p.y < 0) over = true;
    });
    if (!under) return [g];
    var line = g.part === "outline";
    var pieces = [];
    function piece(pts, below) {
      var h = {};
      Object.keys(g).forEach(function (key) {
        h[key] = g[key];
      });
      h.pts = pts;
      if (below) h.under = true;
      pieces.push(h);
    }
    [false, true].forEach(function (below) {
      if (below && way !== "faint") return;
      if (!below && !over) return;
      if (line) {
        runsAtSea(g.pts, below).forEach(function (run) {
          piece(run, below);
        });
      } else {
        var pts = clipAtSea(g.pts, below);
        if (pts) piece(pts, below);
      }
    });
    return pieces;
  }

  /** A figure's middle in ship coordinates: of its points, or of a path's segments' ends. */
  function shipMiddle(f) {
    var pts = f.pts || f.path.map(function (seg) {
      return seg[seg.length - 1];
    });
    var sum = pts.reduce(add, v(0, 0, 0));
    return mul(sum, 1 / pts.length);
  }

  /**
   * Project a skeleton. Returns {figures, bounds} where each figure has 2D
   * points (screen x right, y down, sea line at y = 0) and a depth; figures
   * are sorted far to near. `options.underwater` names how a hull drawn from her
   * profile is drawn below the water: "hidden", "faint" or "solid" (UNDERWATER by
   * default; package 75, B5.6). The bounds hold the whole drawn hull whichever it is.
   */
  function project(skeleton, facing, heel, options) {
    var proj = makeProjector(facing, heel);
    // package 90 (V3): a figure on the water clear of her, a boat in tow, floats upright: its
    // points (`upright`: every one, or those named) projected unheeled, the rest with her heel
    var level = makeProjector(facing, 0);
    function projAt(f) {
      if (!f.upright) return proj;
      return function (p, i) {
        return (f.upright === true || f.upright[i]) ? level(p) : proj(p);
      };
    }
    var way = (options && options.underwater) || UNDERWATER;
    if (!UNDERWATER_WAYS[way]) throw new Error("the hull below the water is drawn hidden, faint or solid, not '" + way + "'");
    var toViewer = [Math.cos(facing), Math.sin(facing), 0];
    var out = [];
    var minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    function note(p) {
      if (p.x < minX) minX = p.x;
      if (p.x > maxX) maxX = p.x;
      if (p.y < minY) minY = p.y;
      if (p.y > maxY) maxY = p.y;
    }
    skeleton.figures.forEach(function (f) {
      var g = { kind: f.kind, id: f.id, cls: f.cls, state: f.state, side: f.side, part: f.part, of: f.of, busy: f.busy, backed: f.backed, reefs: f.reefs, piece: f.piece, hoist: f.hoist, brace: f.brace, words: f.words };
      var all = [];
      if (f.path) {
        g.path = projectPath(f.path, proj);
        g.path.forEach(function (seg) {
          seg.forEach(function (p) {
            all.push(p);
          });
        });
      } else {
        g.pts = f.pts.map(projAt(f));
        all = g.pts;
      }
      // package 90 (nudge 93): a sail cut at its mast holds its share of the bounds by its outline
      // sampled, as it did when it was drawn so (`piecesAtMast`)
      (f.sampled ? f.sampled.map(proj) : all).forEach(note);
      // package 75 (B5.6): a figure on one face of the hull (a stern light, a wale or a band on
      // the outside of the side, a deck's top, a side of the head) is seen only from that face's
      // side, and not edge on (within rounding: dead astern, sin(pi) leaves a hair)
      if (f.outward && dot(norm(heelPoint(f.outward, f.upright === true ? 0 : heel || 0)), toViewer) <= 1e-9) return;
      // a sail stands where its centre is along the view axis (spec M0-M2 §12 item 9),
      // not where the mean of its outline's control points happens to fall
      // package 57: a sail or a yard by its point against its mast (`sortAt`)
      var at = f.sortAt || (f.kind === "sail" ? f.centre : null);
      g.depth = sortDepth(f, proj, all);
      // the hull step's landing (the lead's point 10): the depth of a figure's middle cannot order
      // a closed body's faces, so a face seen from inside goes first and the stern, seen from
      // abaft, last (`sortFigures`, which reads where each figure stands in the ship)
      g.at = at || shipMiddle(f);
      if (f.faces && dot(norm(heelPoint(f.faces, heel || 0)), toViewer) <= -HULL_INSIDE_BY) {
        g.layer = HULL_INSIDE;
        g.faces = f.faces;
      }
      else if (f.part === "gallery" && (f.side === "starboard" ? 1 : -1) * toViewer[1] < 0 && toViewer[0] > HULL_ABAFT) g.layer = HULL_INSIDE;
      else if (((f.part === "transom" && f.cls) || f.part === "light") && toViewer[0] < HULL_ABAFT) g.layer = HULL_STERN;
      // package 75 (B5.6): a hull drawn from her profile, below the water as `way` has it
      if (f.sea && g.pts && way !== "solid") out.push.apply(out, atSea(g, way));
      else out.push(g);
    });
    // The fixed scale (spec M3 §9 item 14): the frame of the full rig, every spar as the
    // ship file has it aloft and swung as far as it swings, so that spars sent down leave
    // the sky they filled and bracing round does not rescale the view.
    (skeleton.frame || []).forEach(function (p) {
      note(proj(p));
    });
    return { figures: sortFigures(out), bounds: { minX: minX, maxX: maxX, minY: minY, maxY: maxY } };
  }

  /** Painter's order, far first (spec M0-M2 §12 item 9). Depths within DEPTH_TIE of each
   *  other are a tie: then hull before rig, lines, sails before their spars, and among
   *  sails by class (SAIL_CLASS_RANK). The sort is stable, so the ship file's order
   *  settles what is left.
   *
   *  Then a hull drawn from her profile, by `layer` (the hull step's landing). `HULL_INSIDE` first
   *  of all: she is a closed body, so what stands in her cannot lie behind a face seen from inside,
   *  and that face can cover nothing of hers: without this her far side's strips, each sorted at
   *  its own middle, cut across the deck's far edge when she is seen near end on. Only a rig figure
   *  standing beyond that face's plane, outside her (a lug or a spanker abaft her stern), lies
   *  behind it, and it stays before it as the depths have it. `HULL_STERN` at the end of the hull's
   *  figures, so that the side's after strips do not nibble the transom seen from abaft, but before
   *  a rig figure abaft it. Everything else keeps its order, the rig against the rest of the hull
   *  among it. */
  var DEPTH_TIE = 1e-3; // metres
  // package 98, step 3: a gun ranks with the hull's furniture, after the hull on a tie and
  // before the rig; a flag as a sail does (§12.3)
  var KIND_RANK = { hull: 0, boat: 0, gun: 0.5, line: 1, sail: 2, flag: 2, top: 2.5, spar: 3 };
  var HULL_INSIDE = 1, HULL_STERN = 2;
  // Judgement, measured against a depth buffer on all ten files: a strip nearly edge on, the cosine
  // under this, stays at its depth, its upper and lower parts lying each way; and the stern takes
  // its layer from about 120 degrees off the bow, nearer the beam the quarter standing before it.
  var HULL_INSIDE_BY = 0.2, HULL_ABAFT = -0.5;
  /** Each flag's figures together at its first's place, in the drawing's order (their ids'
   *  last number), whatever lay within DEPTH_TIE of its middle (package 98, step 3). */
  function flagsWhole(sorted) {
    var groups = {};
    sorted.forEach(function (f) {
      if (f.kind === "flag" && f.of) (groups[f.of] = groups[f.of] || []).push(f);
    });
    var keys = Object.keys(groups);
    if (!keys.length) return sorted;
    keys.forEach(function (k) {
      groups[k].sort(function (a, b) {
        return Number(a.id.split(".").pop()) - Number(b.id.split(".").pop());
      });
    });
    var out = [];
    sorted.forEach(function (f) {
      if (f.kind !== "flag" || !f.of) return out.push(f);
      var g = groups[f.of];
      if (g) {
        out.push.apply(out, g);
        delete groups[f.of];
      }
    });
    return out;
  }

  function sortFigures(figs) {
    var sorted = figs
      .map(function (f, i) {
        return { f: f, i: i };
      })
      .sort(function (p, q) {
        var a = p.f, b = q.f;
        if (Math.abs(a.depth - b.depth) > DEPTH_TIE) return b.depth - a.depth;
        var k = (KIND_RANK[a.kind] || 0) - (KIND_RANK[b.kind] || 0);
        if (k) return k;
        if (a.kind === "sail") {
          var c = (SAIL_CLASS_RANK[a.cls] || 0) - (SAIL_CLASS_RANK[b.cls] || 0);
          if (c) return c;
        }
        return p.i - q.i;
      })
      .map(function (e) {
        return e.f;
      });
    sorted = flagsWhole(sorted);
    function inLayer(layer) {
      return sorted.filter(function (f) {
        return f.layer === layer;
      });
    }
    var inside = inLayer(HULL_INSIDE), stern = inLayer(HULL_STERN);
    if (!inside.length && !stern.length) return sorted;
    var rest = sorted.filter(function (f) {
      return !f.layer;
    });
    var end = rest.length;
    while (end > 0 && rest[end - 1].kind !== "hull") end--;
    if (stern.length) {
      var foremost = Math.max.apply(null, stern.map(function (f) { return f.at[0]; }));
      for (var r = 0; r < end; r++) {
        if (rest[r].kind !== "hull" && rest[r].at[0] < foremost && rest[r].depth < stern[stern.length - 1].depth) end = r;
      }
    }
    var order = rest.slice(0, end).concat(stern, rest.slice(end));
    var held = order.map(function () { return []; });
    held.push([]);
    inside.forEach(function (face) {
      var after = 0;
      for (var i = 0; face.faces && i < order.length; i++) {
        var o = order[i];
        if (o.kind !== "hull" && o.depth > face.depth && dot(sub(o.at, face.at), face.faces) > 0) after = i + 1;
      }
      held[after].push(face);
    });
    var out = [];
    order.forEach(function (f, i) {
      out.push.apply(out, held[i]);
      out.push(f);
    });
    return out.concat(held[order.length]);
  }

  /** SVG path data from a projected path ([[P], [C, P], ...]). */
  function pathData(path, closed) {
    var d = "";
    path.forEach(function (seg, i) {
      if (i === 0) d += "M" + seg[0].x.toFixed(2) + " " + seg[0].y.toFixed(2);
      else if (seg.length === 2) d += " Q" + seg[0].x.toFixed(2) + " " + seg[0].y.toFixed(2) + " " + seg[1].x.toFixed(2) + " " + seg[1].y.toFixed(2);
      else d += " L" + seg[0].x.toFixed(2) + " " + seg[0].y.toFixed(2);
    });
    return closed ? d + " Z" : d;
  }

  /** The facing for the viewer abeam to leeward: the milestone 2 default. */
  function leewardFacing(tack) {
    return tack === "larboard" ? Math.PI / 2 : (3 * Math.PI) / 2;
  }

  // -- the boat in tow (package 90, V3; A4; the tartane's design §10 item 6) -------------------
  //
  // Each boat the graph serves (`boats`: her id, her name, `towed` and her length; every ship's
  // one boat, which stands for all, and any her file tows: Design-Package90-Boat.md §2.5, item
  // 1), drawn on her painter while the snapshot serves her `place` "in_tow", for every ship (§2.5,
  // item 2); aboard, away or lost, she is not drawn (item 5). A static drawing, with no snapshot,
  // draws her as the graph serves her, in tow where `towed`. Her painter runs
  // TOWED_ASTERN_M from the taffrail on the middle line to her stem head (the engine's scope,
  // `world/boats.py`: a short painter's length, so that she rides clear of the stern), and she lies
  // on the water on the middle line abaft it, her file's length; a second boat in tow, on her own
  // painter from the transom of the boat before her in tow, as boats are towed in a string, or
  // from the taffrail where no boat before her is in tow. She is drawn on
  // the lines of the sixteen-foot yawl's file (BOAT_LINES), the boat the tartane tows, scaled to
  // her length (judgement: she is served her length alone; the five committed boats' files are a
  // quarter as broad as they are long, 0.245 to 0.257). She floats upright, so her figures are
  // drawn unheeled (`upright`), and her painter's inboard end heels with the ship. The frame holds
  // her box while she is drawn, and not while she is aboard, away or lost, so the view rescales in
  // one step as she is veered astern, hoisted in or sent away (the owner's T-h and B-7; §2.5,
  // item 3). That revisits T-f's fixed frame for the boat alone: until then her box was held
  // whenever her file towed her, in tow or not. The snapshot serves `in_tow` beside `place`,
  // which agrees with it on every snapshot the engine serves (`boat_place`); the drawing reads
  // `place`, as §2.5 names it.
  // Open as she is, she has an inside (package 135, nudge 428): the inner face of her sides and her
  // transom, a plank within them, down to her bottom boards, and the boards. It is seen from above
  // alone (its `outward` is up), so a level view, every plain drawing of her, is what it was; the
  // orbit, whose eye looks down on her, showed the sea through her without it.
  var TOWED_ASTERN_M = 12.0;
  // Her lines, each a fraction of her length: [from her transom along her, half-breadth at the
  // water, at the gunwale, the gunwale's height over the water], the yawl's (4.9 m between her
  // transom and her stem head; her breadths at her five stations and her rail, her stem head)
  var BOAT_LINES = [
    [0.0, 0.027, 0.045, 0.051],
    [0.249, 0.071, 0.1, 0.041],
    [0.5, 0.106, 0.122, 0.037],
    [0.751, 0.071, 0.1, 0.045],
    [0.951, 0.031, 0.051, 0.064],
    [1.0, 0.0, 0.0, 0.069],
  ];
  // her plank's thickness and her bottom boards' height over the water, each a fraction of her
  // length (judgement: 1 1/2 inches and 5 inches in a launch of 25 feet)
  var BOAT_PLANK = 0.005, BOAT_BOARDS = 0.017;

  /** The boats in tow, {figures, frame} (see above). */
  function towedBoatFigures(graph, snapshot, hull) {
    var served = indexBy(snapshot && snapshot.boats, "id");
    var towed = (graph.boats || []).filter(function (b) {
      if (!(b.length_m > 0)) return false;
      if (!snapshot) return !!b.towed;
      return !!served[b.id] && served[b.id].place === "in_tow";
    });
    var out = { figures: [], frame: [] };
    if (!towed.length) return out;
    var from = taffrail(hull);
    var fromShip = true;
    var widest = Math.max.apply(null, BOAT_LINES.map(function (l) { return l[2]; }));
    var highest = Math.max.apply(null, BOAT_LINES.map(function (l) { return l[3]; }));
    towed.forEach(function (b) {
      var L = b.length_m, x0 = from[0] - TOWED_ASTERN_M - L;
      function at(t, hb, z) {
        return v(x0 + t * L, hb * L, z * L);
      }
      [0, 1].forEach(function (t) {
        [1, -1].forEach(function (sign) {
          out.frame.push(at(t, sign * widest, 0), at(t, sign * widest, highest));
        });
      });
      var stern = at(0, 0, BOAT_LINES[0][3]);
      var words = (b.name || "the boat") + ", in tow";
      [1, -1].forEach(function (sign) {
        var side = sign > 0 ? "starboard" : "larboard";
        for (var i = 0; i + 1 < BOAT_LINES.length; i++) {
          var p = BOAT_LINES[i], q = BOAT_LINES[i + 1];
          var pts = [at(p[0], sign * p[1], 0), at(q[0], sign * q[1], 0), at(q[0], sign * q[2], q[3]), at(p[0], sign * p[2], p[3])];
          var n = norm(cross(sub(pts[1], pts[0]), sub(pts[3], pts[0])));
          if (n[1] * sign < 0) n = mul(n, -1);
          out.figures.push({ kind: "boat", part: "side", cls: "strip", side: side, id: b.id, words: words, pts: pts, outward: n, upright: true });
        }
        out.figures.push({
          kind: "boat", part: "gunwale", side: side, id: b.id, words: words, upright: true,
          pts: BOAT_LINES.map(function (l) {
            return at(l[0], sign * l[2], l[3]);
          }),
        });
      });
      var t0 = BOAT_LINES[0];
      out.figures.push({
        kind: "boat", part: "transom", id: b.id, words: words, upright: true, outward: v(-1, 0, 0),
        pts: [at(0, -t0[1], 0), at(0, t0[1], 0), at(0, t0[2], t0[3]), at(0, -t0[2], t0[3])],
      });
      // her inside, seen from above alone: each station's half-breadth within her plank, at her
      // boards and at her gunwale
      var within = BOAT_LINES.map(function (l) {
        var low = l[1] + ((l[2] - l[1]) * BOAT_BOARDS) / l[3];
        return [Math.min(Math.max(l[0], BOAT_PLANK), 1 - BOAT_PLANK), Math.max(low - BOAT_PLANK, 0), Math.max(l[2] - BOAT_PLANK, 0), l[3]];
      });
      function inside(cls, pts) {
        out.figures.push({ kind: "boat", part: "inside", cls: cls, id: b.id, words: words, pts: pts, outward: v(0, 0, 1), upright: true });
      }
      [1, -1].forEach(function (sign) {
        for (var i = 0; i + 1 < within.length; i++) {
          var p = within[i], q = within[i + 1];
          inside("strip", [at(p[0], sign * p[1], BOAT_BOARDS), at(q[0], sign * q[1], BOAT_BOARDS), at(q[0], sign * q[2], q[3]), at(p[0], sign * p[2], p[3])]);
        }
      });
      var w0 = within[0];
      inside("strip", [at(w0[0], -w0[1], BOAT_BOARDS), at(w0[0], w0[1], BOAT_BOARDS), at(w0[0], w0[2], w0[3]), at(w0[0], -w0[2], w0[3])]);
      var starboard = within.map(function (l) { return at(l[0], l[1], BOAT_BOARDS); });
      var larboard = within.map(function (l) { return at(l[0], -l[1], BOAT_BOARDS); });
      inside("strip boards", starboard.concat(larboard.reverse()));
      var last = BOAT_LINES[BOAT_LINES.length - 1];
      out.figures.push({ kind: "line", id: b.id + ".painter", cls: "painter", state: "belayed", of: b.id, pts: [from, at(1, 0, last[3])], busy: false, upright: [!fromShip, true] });
      from = stern;
      fromShip = false;
    });
    return out;
  }

  // -- the action (package 81; docs/design/Design-ViewerAction.md) -------------------------
  //
  // The guns, the ports, the shot holes and the flags, from what the server serves: the graph's
  // `guns` and `ports` (each gun placed by the one rule, `freesail/api/viewer_guns.py`) and the
  // snapshot's `guns`, `damage` and `flags`. A hull the server places no gun on (no profile, or
  // a file without the contract) draws as before. The flash, the plume and the recoil are
  // effects on the clock between snapshots (`clockAt`, `firingsBetween`, `effects`), outside
  // the frame, which holds every gun run out and every flag's swing instead (`actionFrame`).

  // §2.5, §3.3 (judgement; the questions to the owner's shelf, §11.2)
  // a lid hauled up from hanging shut, outboard: 80 degrees (it was 70, at which nine ships' guns run
  // out touched or passed through their lids, by up to 7 cm; at 80 every gun of every ship clears)
  var LID_OPEN_DEG = 80;
  var LID_THICK_M = 0.06; // a lid's plank, where it is drawn a solid thing (judgement)
  // nudge 295, item 2 (V-g49): a port's face laid on her drawn side (`portFace`): a column at each
  // of her stations within it, between which her side runs straight (FACE_COLS even ones on a hull
  // with none served), and as few rows, up to FACE_ROWS, as lay it within FACE_OFF_M of her side,
  // well inside a layer of the WebGL view's (30 mm): in three rows the 64's port at 21.09 m abaft
  // the middle lay 26 mm within it, and her wale was drawn over the port from off her bow
  var FACE_COLS = 6, FACE_ROWS = 8, FACE_OFF_M = 0.004;
  // package 90, V4: a port is named by its deck as the log names it ("the lee lower-deck ports",
  // `freesail/combat/ports.py`'s `_DECKS_SAID_SO`): these decks with "-deck", every other deck
  // its own word ("a quarterdeck port"); "a lower-deck port", "a middle-deck port"
  var DECKS_SAID_SO = ["lower", "middle", "upper"];
  var OUT_SHARE = { long: 0.33, carronade: 0.25, swivel: 0.5 }; // run out: the muzzle outboard
  var RECOIL_SHARE = { long: 0.4, carronade: 0.15, swivel: 0 }; // run in: the muzzle inboard
  var HOUSED_INBOARD_M = 0.1; // secured: the muzzle just inside the side
  // package 98, step 3 (the owner's play of 2026-11-09): a port gun's inboard figures sort with
  // its port's strip of the side, this much farther, so that a gun secured or run in is behind
  // her side and its lid from outboard on every file (sorted at their own middles, a steep
  // deadrise put the strip's middle inboard of the whole gun); judgement, over DEPTH_TIE
  var PORT_GUN_BEHIND_M = 0.01;
  var TRUNNION_SHARE = 3 / 7; // the trunnions from the base ring, of the length
  var CARRIAGE_SHARE = 0.45; // a truck carriage's length, of its gun's
  var SLIDE_SHARE = 1.6; // a carronade's or a pivot's slide, of its gun's
  var DISMOUNT_TIP_DEG = 15; // a gun off its carriage lies tipped on the deck
  var YOKE_M = 0.04; // a swivel's yoke, drawn as a post this wide
  var HOLE_SIDES = 8;
  // §4.2 (judgement, to be held against the period's words: R3, R6)
  var FLASH_S = 0.15;
  var FLASH_CALIBRES = 6;
  // a gun's outside at the muzzle in calibres of her bore (`viewer_guns.MUZZLE_CALIBRES`)
  var MUZZLE_CALIBRES = 2.2;
  var THROW_M = 4; // the smoke thrown out along the barrel at 6 lb of powder
  var PLUME_GROW_S = 2.5;
  var PLUME_RADIUS_M = 3; // at 6 lb of powder, grown
  var PLUME_LIFE_S = 30;
  var PLUME_SPREAD = 0.04; // the plume widens this share of its radius a second after it is grown
  var PLUME_CHARGE_LB = 6;
  var RECOIL_S = 0.4;
  var RUN_OUT_S = 2;
  // §12.3 (judgement; question 7)
  var FLAG_DROOP_DEG = 15;
  var ENSIGN_STAFF_M = 2.5;
  var BOAT_STAFF_OF_LENGTH = 0.2; // an open boat's, a share of her length (judgement)
  var ENSIGN_STAFF_RAKE_DEG = 15;
  var JACKSTAFF_M = 1.5;
  var ENSIGN_FLY_OF_BEAM = 0.5;
  var PENDANT_OF_MAIN_YARD = 0.6;
  var PENDANT_HOIST_M = 0.3;

  function gunState(snapshot, id) {
    var guns = (snapshot && snapshot.guns) || [];
    // with the colour of the set's carriages, where the snapshot says one (the owner's V-g80)
    var red = snapshot && snapshot.carriages;
    for (var i = 0; i < guns.length; i++) if (guns[i].id === id) return red ? Object.assign({ carriages: red }, guns[i]) : guns[i];
    return { id: id, state: "secured", loaded: false, shut: false, fired: 0, carriages: red || undefined };
  }

  /** The strips of the side as drawn, by side: [{x0, x1, mid}], for a port or a hole to be
   *  sorted with the strip it lies on (as the bands are) and painted after it. */
  var SIDE_STRIPS = typeof WeakMap === "function" ? new WeakMap() : null;
  function sideStrips(hull) {
    var kept = SIDE_STRIPS && SIDE_STRIPS.get(hull);
    if (kept) return kept;
    var out = { starboard: [], larboard: [] };
    hullFigures(hull).forEach(function (f) {
      if (f.part !== "side" || !f.side || !f.sortAt) return;
      var xs = f.pts.map(function (p) {
        return p[0];
      });
      out[f.side].push({ x0: Math.min.apply(null, xs), x1: Math.max.apply(null, xs), mid: f.sortAt });
    });
    if (SIDE_STRIPS) SIDE_STRIPS.set(hull, out);
    return out;
  }
  function stripMid(hull, side, x, fallback) {
    var best = null;
    sideStrips(hull)[side].forEach(function (s) {
      if (s.x0 - 1e-9 <= x && x <= s.x1 + 1e-9 && (!best || s.x1 - s.x0 < best.x1 - best.x0)) best = s;
    });
    return best ? best.mid : fallback;
  }

  /** The slope of a deck's line at x (rise over run), for a port's edges parallel to it
   *  (Falconer 1780, PORTS). */
  function deckSlope(profile, deck, x) {
    var pts = (profile.decks_m || {})[deck];
    if (!pts || pts.length < 2) return 0;
    return (lineAt(pts, x + 0.5) - lineAt(pts, x - 0.5)) / 1.0;
  }

  /** A port's opening on the drawn side, [x, z] corners from its sill's after end round: its
   *  sill at the triple's, its top as cut, its edges parallel to its deck. */
  function portCorners(profile, port) {
    var w = port.width_m / 2;
    var s = deckSlope(profile, port.deck, port.x_m);
    var depth = port.top_m - port.sill_m;
    return [
      [port.x_m - w, port.sill_m - s * w],
      [port.x_m + w, port.sill_m + s * w],
      [port.x_m + w, port.sill_m + s * w + depth],
      [port.x_m - w, port.sill_m - s * w + depth],
    ];
  }

  /** Whether the port on `side` is open: its gun cast loose (run in or out, or off its carriage)
   *  and the sea not at its sill; shut for a gun secured, a port shut by the sea and an empty
   *  port (Design-ViewerAction.md §2.5). */
  function portOpen(port, side, snapshot) {
    var id = port.guns[side] || port.guns.both;
    if (!id) return false;
    var st = gunState(snapshot, id);
    return !st.shut && st.state !== "secured";
  }

  /** Nudge 295, item 2 (V-g49, the owner's note: "The gun ports are hidden underneath the light
   *  streak on the sides of xebec, and possibly the polacre"): a port's face on her drawn side,
   *  its corners `pts` [sill aft, sill forward, top forward, top aft] on her side `sign` (+1
   *  starboard): rows of points from its sill to its top, at its ends and at each of her stations
   *  within its width (`stationsX`), each on her drawn side (`hbAt`, the form's rule her strips
   *  and her band are laid by) at its own place fore and aft and its height. The port is a flat
   *  figure with its corners on her side; where her side rounds within its width, at her bows and
   *  her quarters, her side and her band stood in front of its middle (the polacre's foremost
   *  port's 0.16 m, the three-decker's aftermost 0.74 m), and the WebGL view, laying it a layer
   *  nearer than her band, drew her band over it. That view lays its fill on this face, the
   *  surface her band is laid on, so that it is drawn on her band as the plain view draws it; its
   *  corners and its outline are as before. */
  function portFace(pts, sign, hbAt, railAt, stationsX) {
    var x0 = pts[0][0], x1 = pts[1][0], cols = [0, 1];
    stationsX.forEach(function (x) {
      if (x1 - x0 > 1e-9 && x > x0 && x < x1) cols.push((x - x0) / (x1 - x0));
    });
    if (!stationsX.length) for (var i = 1; i < FACE_COLS; i++) cols.push(i / FACE_COLS);
    cols.sort(function (a, b) {
      return a - b;
    });
    cols = cols.filter(function (u, k) {
      return k === 0 || u - cols[k - 1] > 1e-6; // two stations at one place, once
    });
    function at(u, w) {
      var p = lerp(lerp(pts[0], pts[1], u), lerp(pts[3], pts[2], u), w);
      // held to her rail as its corners are: her sheer dips below a straight edge between them,
      // and above her side `hbAt` gives none
      var z = Math.min(p[2], railAt(p[0]).z - ON_LINE_M);
      return v(p[0], sign * hbAt(p[0], z), z);
    }
    function rowsOf(n) {
      var rows = [];
      for (var j = 0; j <= n; j++) {
        rows.push(cols.map(function (u) {
          return at(u, j / n);
        }));
      }
      return rows;
    }
    // how far her side stands off the face laid in these rows: at the middle of each edge up it,
    // and of each cell, whose two triangles meet on its middle
    function off(rows) {
      var most = 0, n = rows.length - 1;
      for (var j = 0; j < n; j++) {
        cols.forEach(function (u, k) {
          var a = rows[j][k], up = rows[j + 1][k];
          most = Math.max(most, Math.abs(at(u, (j + 0.5) / n)[1] - (a[1] + up[1]) / 2));
          if (k + 1 < cols.length) most = Math.max(most, Math.abs(at((u + cols[k + 1]) / 2, (j + 0.5) / n)[1] - (a[1] + rows[j + 1][k + 1][1]) / 2));
        });
      }
      return most;
    }
    var n = 1, rows = rowsOf(n);
    while (n < FACE_ROWS && off(rows) > FACE_OFF_M) rows = rowsOf((n *= 2));
    return rows;
  }
  // each port's face, worked once: the same on her side whatever she does
  var FACES = typeof WeakMap === "function" ? new WeakMap() : null;

  function portFigures(hull, graph, snapshot) {
    var ports = (graph && graph.ports) || [];
    if (!ports.length) return [];
    var profile = drawnProfile(hull);
    var hbAt = drawnSideAt(hull);
    var railAt = drawnRailAt(hull);
    var stationsX = servedStations(hull)
      ? formHull(hull).stations.map(function (st) {
          return st.x;
        })
      : [];
    var figs = [];
    ports.forEach(function (port) {
      var faces = (FACES && FACES.get(port)) || {};
      if (FACES) FACES.set(port, faces);
      // a port cut to the rail follows it where it steps down within the port's width (the
      // 64's foremost quarterdeck port, at her breast)
      var corners = portCorners(profile, port).map(function (c, i) {
        return i < 2 ? c : [c[0], Math.min(c[1], railAt(c[0]).z - ON_LINE_M)];
      });
      [1, -1].forEach(function (sign) {
        var side = sign > 0 ? "starboard" : "larboard";
        var pts = corners.map(function (c) {
          return v(c[0], sign * hbAt(c[0], c[1]), c[1]);
        });
        if (!faces[side]) faces[side] = portFace(pts, sign, hbAt, railAt, stationsX);
        var mid = stripMid(hull, side, port.x_m, centroid(pts));
        var open = portOpen(port, side, snapshot);
        var gid = port.guns[side] || port.guns.both;
        var deckWords = (DECKS_SAID_SO.indexOf(port.deck) >= 0 ? port.deck + "-deck" : port.deck) + " port";
        var aPort = (/^[aeiou]/.test(deckWords) ? "an " : "a ") + deckWords;
        var words = open ? aPort + ", open" : !gid ? "an empty " + deckWords + ", its lid shut" : gunState(snapshot, gid).shut ? aPort + ", shut, the sea at its sill" : aPort + ", its lid shut";
        figs.push({ kind: "hull", part: open ? "port" : "lid", side: side, cls: open ? "open" : "shut", pts: pts, sortAt: mid, outward: faceOut(pts, sign), sea: true, words: words, deck: port.deck, at_x: port.x_m, face: faces[side] });
        if (open) {
          // the lid hauled up outboard about its hinge along the port's top
          var a = (LID_OPEN_DEG * Math.PI) / 180;
          var top = [pts[3], pts[2]];
          var depth = port.top_m - port.sill_m;
          var swing = v(0, sign * Math.sin(a) * depth, -Math.cos(a) * depth);
          var lid = [top[0], top[1], add(top[1], swing), add(top[0], swing)];
          var slab = faces[side + " lid"] || (faces[side + " lid"] = lidSolid(lid, sign, hbAt, railAt));
          figs.push({ kind: "hull", part: "lid", side: side, cls: "open", pts: lid, sortAt: centroid(lid), sea: true, words: aPort + "'s lid, hauled up", deck: port.deck, at_x: port.x_m, solid: slab.solid, ropes: slab.ropes });
        }
      });
    });
    return figs;
  }

  /** A lid hauled up as the WebGL view lays it: a plank LID_THICK_M through, its plate the under
   *  face, and the two lanyards it is held up by, from near its lower corners to her side over it. On
   *  a far ship its plate alone. */
  function lidSolid(lid, sign, hbAt, railAt) {
    var n = norm(cross(sub(lid[1], lid[0]), sub(lid[3], lid[0])));
    if (n[2] < 0) n = mul(n, -1);
    var top = lid.map(function (p) { return add(p, mul(n, LID_THICK_M)); }), S = new Shape(), mid = centroid(lid);
    S.quad(lid[0], lid[1], lid[2], lid[3], mul(n, -1));
    S.quad(top[0], top[1], top[2], top[3], n);
    for (var i = 0; i < 4; i++) {
      var j = (i + 1) % 4, out = norm(sub(lerp(lid[i], lid[j], 0.5), mid));
      S.quad(lid[i], lid[j], top[j], top[i], out);
    }
    var tris = [new Float32Array(S.at)];
    var lines = [0.12, 0.88].map(function (w) {
      var a = lerp(top[3], top[2], w), x = lerp(top[0], top[1], w)[0], z = Math.min(top[0][2] + 0.45 * Math.abs(a[1] - lid[0][1]), railAt(x).z - ON_LINE_M);
      return { of: "tackle", pts: [a, v(x, sign * hbAt(x, z), z)] };
    });
    return { solid: function (fine) { return fine ? tris : null; }, ropes: function () { return lines; } };
  }

  /** The direction a gun's bore points, (x, y, z), by its place: square to its side, a chaser
   *  trained toward its end, a pivot by its training (a relative bearing from the bow, starboard
   *  positive; fore and aft secured). */
  function gunDirection(gun, st) {
    var t;
    if (gun.how === "pivot") {
      t = ((st && st.train_deg) || 0) * (Math.PI / 180);
      return v(Math.cos(t), Math.sin(t), 0);
    }
    var sign = gun.side === "larboard" ? -1 : 1;
    t = ((gun.train_deg || 0) * Math.PI) / 180;
    var end = gun.place === "stern" ? -1 : 1;
    return v(end * Math.sin(t), sign * Math.cos(t), 0);
  }

  /** How far the muzzle stands outboard of the side (negative inboard) in a state (§3.3). */
  function muzzleOut(gun, state) {
    var L = gun.length_m;
    if (state === "run out") return (OUT_SHARE[gun.kind] || 0.3) * L;
    if (state === "run in") return -(RECOIL_SHARE[gun.kind] || 0) * L;
    return -HOUSED_INBOARD_M;
  }

  /** The point on the side (or the rail) the gun's bore comes out at, and its direction. */
  function gunMount(hull, gun, st) {
    var d = gunDirection(gun, st);
    if (gun.how === "pivot") return { at: v(gun.x_m, 0, gun.axis_z_m), d: d };
    var sign = gun.side === "larboard" ? -1 : 1;
    var y;
    if (gun.how === "port") y = drawnSideAt(hull)(gun.x_m, gun.axis_z_m);
    else y = drawnRailAt(hull)(gun.x_m).hb;
    return { at: v(gun.x_m, sign * y, gun.axis_z_m), d: d };
  }

  /** A tapered barrel from `breech` to `muzzle` as two crossed quads (one upright, one flat),
   *  so that it shows from any side: [quads]. */
  function barrelQuads(breech, muzzle, rb, rm) {
    var d = norm(sub(muzzle, breech));
    var up = v(0, 0, 1);
    var flat = norm(cross(d, up));
    if (!isFinite(flat[0])) flat = v(0, 1, 0);
    return [up, flat].map(function (n) {
      return [add(breech, mul(n, rb)), add(muzzle, mul(n, rm)), sub(muzzle, mul(n, rm)), sub(breech, mul(n, rb))];
    });
  }

  /** A quad cut at u = 0 along `d` from `at` into the parts inboard (u < 0) and outboard. */
  function cutAtSide(quad, at, d) {
    var u = quad.map(function (p) {
      return dot(sub(p, at), d);
    });
    function part(keepOut) {
      var out = [];
      for (var i = 0; i < quad.length; i++) {
        var j = (i + 1) % quad.length;
        var ui = u[i], uj = u[j];
        var inI = keepOut ? ui >= 0 : ui <= 0;
        if (inI) out.push(quad[i]);
        if ((ui < 0 && uj > 0) || (ui > 0 && uj < 0)) out.push(lerp(quad[i], quad[j], ui / (ui - uj)));
      }
      return out.length >= 3 ? out : null;
    }
    return { inboard: part(false), outboard: part(true) };
  }

  // -- a gun as a solid thing (the owner's V-g51: the guns and their carriages drawn in their true
  // shape) ---------------------------------------------------------------------------------------
  //
  // A gun's figures are as above, flat plates that the plain view paints in order; the WebGL view,
  // which sorts by depth, lays the gun's own solid in their place (`solid`, `ropes`: functions, so
  // that a figure is as it was to everything else). The barrel is turned about its bore from a
  // profile in calibres; its carriage, its slide or its yoke is built of plain blocks and wheels;
  // the breeching and the side tackles are lines. All of it stands by the same muzzle and the same
  // trunnions as the plates, so it recoils, runs out and trains as they do.
  //
  // A gun's own axes: u along the bore from its base ring toward its muzzle, s across it, h its
  // height over the deck it stands on. Two shapes each: `fine` for a ship near enough to see it,
  // and `far` with fewer sides; and of a gun on a deck closed over for its whole length (a two-decker's
  // lower deck), which is seen through its port alone, the barrel from its trunnions forward is fine
  // and the rest far, and on a far ship its barrel alone is drawn (`closedOver`). A gun under a
  // quarterdeck or a forecastle is drawn as the rest of its deck's, seen from the waist. The
  // proportions are the period's common ones, read off no one
  // drawing (judgement), in calibres of the bore (c) and lengths of the gun (L).
  var IRON = 0, WOOD = 1, BORE = 2;
  var SOLID_SIDES = { fine: 12, far: 6 }, TRUCK_SIDES = { fine: 10, far: 6 };
  // a deck this far over a gun's own is over its head; and a deck open over this much of its length
  // has a waist (judgement: a deck's own line runs a little past the one over it at her ends)
  var UNDER_DECK_M = 1.2, WAIST_SHARE = 0.1;
  var SIDE_CLEAR_M = 0.06; // a carriage's or a slide's fore end, this far within her drawn side
  var SLIDE_OF_PIVOT = 1.3; // a pivot's slide, of its gun's length
  var WITHIN_MOST_M = 3; // no thing is looked for a place within her side farther in than this
  var BOLT_CLEAR_M = 0.12; // a breeching's ring bolt in her side, this far from its port's edge
  var ROPE_STEPS = 10; // the breeching's bight on each side, in so many straight lines

  /** Triangles in a gun's own axes: each corner's place and its face's normal. */
  function Shape() {
    this.at = [];
  }
  Shape.prototype.tri = function (a, b, c, na, nb, nc) {
    nb = nb || na;
    nc = nc || na;
    this.at.push(a[0], a[1], a[2], na[0], na[1], na[2], b[0], b[1], b[2], nb[0], nb[1], nb[2], c[0], c[1], c[2], nc[0], nc[1], nc[2]);
  };
  Shape.prototype.quad = function (a, b, c, d, n) {
    this.tri(a, b, c, n);
    this.tri(a, c, d, n);
  };
  /** A block from u0 to u1, s0 to s1 and h0 to h1, its under face left out. */
  Shape.prototype.block = function (u0, u1, s0, s1, h0, h1) {
    this.quad([u0, s0, h1], [u1, s0, h1], [u1, s1, h1], [u0, s1, h1], [0, 0, 1]);
    this.quad([u0, s0, h0], [u1, s0, h0], [u1, s0, h1], [u0, s0, h1], [0, -1, 0]);
    this.quad([u0, s1, h0], [u1, s1, h0], [u1, s1, h1], [u0, s1, h1], [0, 1, 0]);
    this.quad([u0, s0, h0], [u0, s1, h0], [u0, s1, h1], [u0, s0, h1], [-1, 0, 0]);
    this.quad([u1, s0, h0], [u1, s1, h0], [u1, s1, h1], [u1, s0, h1], [1, 0, 0]);
  };
  /** A round thing turned about an axis through `o` along `w`, its profile [[how far along it, its
   *  radius], ...] in `sides` sides: round across, and each length of the profile its own face. */
  Shape.prototype.turned = function (o, w, profile, sides) {
    var e = Math.abs(w[2]) > 0.5 ? [1, 0, 0] : [0, 0, 1];
    e = norm(sub(e, mul(w, dot(e, w)))); // square to the axis, where it is tilted
    var f = [w[1] * e[2] - w[2] * e[1], w[2] * e[0] - w[0] * e[2], w[0] * e[1] - w[1] * e[0]];
    var round = [];
    for (var k = 0; k <= sides; k++) {
      // a side's flat underneath and on top, so that a seven-sided far barrel is level
      var a = (2 * Math.PI * (k + 0.5)) / sides, c = Math.cos(a), s = Math.sin(a);
      round.push([e[0] * c + f[0] * s, e[1] * c + f[1] * s, e[2] * c + f[2] * s]);
    }
    function at(p, q) {
      return [o[0] + w[0] * p[0] + q[0] * p[1], o[1] + w[1] * p[0] + q[1] * p[1], o[2] + w[2] * p[0] + q[2] * p[1]];
    }
    for (var i = 0; i + 1 < profile.length; i++) {
      var p = profile[i], q = profile[i + 1], run = q[0] - p[0], rise = q[1] - p[1], l = Math.sqrt(run * run + rise * rise);
      if (l < 1e-9) continue;
      var out = run / l, along = -rise / l;
      for (var j = 0; j < sides; j++) {
        var g = round[j], h = round[j + 1];
        var ng = [g[0] * out + w[0] * along, g[1] * out + w[1] * along, g[2] * out + w[2] * along];
        var nh = [h[0] * out + w[0] * along, h[1] * out + w[1] * along, h[2] * out + w[2] * along];
        if (q[1] > 1e-9) this.tri(at(p, g), at(q, g), at(q, h), ng, ng, nh);
        if (p[1] > 1e-9) this.tri(at(p, g), at(q, h), at(p, h), ng, nh, nh);
      }
    }
  };
  /** A cheek: a plank from s0 to s1 under the line `tops` ([[u from, u to, h], ...], its steps from
   *  forward aft), its foot at h0. */
  Shape.prototype.cheek = function (tops, s0, s1, h0) {
    for (var i = 0; i < tops.length; i++) {
      var t = tops[i], a = t[0], b = t[1], h = t[2], foot = i + 1 < tops.length ? tops[i + 1][2] : h0;
      this.quad([a, s0, h], [b, s0, h], [b, s1, h], [a, s1, h], [0, 0, 1]);
      this.quad([a, s0, h0], [b, s0, h0], [b, s0, h], [a, s0, h], [0, -1, 0]);
      this.quad([a, s1, h0], [b, s1, h0], [b, s1, h], [a, s1, h], [0, 1, 0]);
      this.quad([a, s0, foot], [a, s1, foot], [a, s1, h], [a, s0, h], [-1, 0, 0]);
      if (!i) this.quad([b, s0, h0], [b, s1, h0], [b, s1, h], [b, s0, h], [1, 0, 0]);
    }
  };

  /** A long gun's outside from its button to the lip of its muzzle, [[u, radius], ...]: the button
   *  and its neck, the base ring, the first and second reinforces with a ring where each ends, the
   *  chase tapering to the neck, and the swell of the muzzle. `rb` its base ring's radius, `rm` its
   *  swell's (the figure served). */
  function longProfile(L, c, rb, rm, shape) {
    var neck = Math.min(0.86 * c, 0.8 * rm), r2 = (2 / 7) * L, r3 = TRUNNION_SHARE * L + 0.9 * c, ring = 0.2 * c;
    var aft = [[-1.7 * c, 0], [-1.3 * c, 0.5 * c], [-0.3 * c, 0.72 * rb], [0, rb], [r3, 0.78 * rb]];
    if (shape === "far") return aft.concat([[L - 1.9 * c, neck], [L - 0.5 * c, rm], [L, 0.9 * rm]]);
    var chase = [
      [r3 + ring, 0.76 * rb], [L - 2.6 * c, 1.04 * neck], [L - 2.45 * c, 1.16 * neck], [L - 2.3 * c, 1.03 * neck],
      [L - 1.7 * c, neck], [L - 1.0 * c, 0.86 * rm], [L - 0.5 * c, rm], [L - 0.28 * c, rm], [L - 0.2 * c, 0.9 * rm], [L, 0.84 * rm],
    ];
    if (shape === "port") return aft.concat(chase);
    return [
      [-2.05 * c, 0], [-1.9 * c, 0.4 * c], [-1.55 * c, 0.56 * c], [-1.15 * c, 0.36 * c], [-0.8 * c, 0.4 * c], [-0.4 * c, 0.8 * rb], [-0.14 * c, 0.92 * rb],
      [-0.1 * c, rb], [0.16 * c, rb], [0.26 * c, 0.94 * rb],
      [r2 - ring, 0.89 * rb], [r2, 0.95 * rb], [r2 + ring, 0.86 * rb],
      [r3 - ring, 0.81 * rb], [r3, 0.87 * rb],
    ].concat(chase);
  }

  /** A carronade's: short and thick, its chamber's end a step above its chase, a plain moulding
   *  round its muzzle. */
  function carronadeProfile(L, c, rb, rm, shape) {
    var step = 0.52 * L;
    if (shape === "far") return [[-1.1 * c, 0], [-0.8 * c, 0.4 * c], [0, rb], [step, 0.92 * rb], [L - 0.8 * c, 0.76 * rb], [L - 0.7 * c, rm], [L, 0.94 * rm]];
    return [
      [-1.4 * c, 0], [-1.28 * c, 0.34 * c], [-1.02 * c, 0.44 * c], [-0.7 * c, 0.34 * c], [-0.28 * c, 0.78 * rb], [-0.08 * c, 0.92 * rb],
      [-0.06 * c, rb], [0.16 * c, rb], [0.24 * c, 0.95 * rb],
      [step - 0.24 * c, 0.9 * rb], [step - 0.14 * c, 0.96 * rb], [step, 0.95 * rb], [step + 0.05 * c, 0.84 * rb],
      [L - 0.95 * c, 0.76 * rb], [L - 0.68 * c, rm], [L - 0.2 * c, rm], [L - 0.14 * c, 0.9 * rm], [L, 0.86 * rm],
    ];
  }

  /** The bore seen in the muzzle: its lip's face in iron, and the dark of it. */
  function muzzleOf(iron, dark, L, c, lip, h, fine) {
    var sides = fine ? SOLID_SIDES.fine : SOLID_SIDES.far, deep = fine ? 0.5 * c : 0;
    iron.turned([0, 0, h], [1, 0, 0], [[L, lip], [L, 0.5 * c]], sides);
    // the bore's sides face inward: its profile run back toward the breech
    if (deep) dark.turned([0, 0, h], [1, 0, 0], [[L, 0.5 * c], [L - deep, 0.5 * c]], sides);
    dark.turned([0, 0, h], [1, 0, 0], [[L - deep, 0.5 * c], [L - deep, 0]], sides);
  }

  /** A truck carriage under a long gun whose bore is `h` over the deck, or the same cheeks on a
   *  pivot's slide (`on`: the slide's top): two stepped cheeks, the transom between them, two
   *  axletrees on four trucks, the stool bed with the quoin under the breech, the trunnions in the
   *  cheeks under their cap-squares. Gives what the ropes are made fast to: {outer, aft, foot, high}. */
  function truckCarriage(iron, wood, L, c, rb, h, on, fine) {
    var ut = TRUNNION_SHARE * L, inner = 0.86 * rb + 0.06 * c, outer = inner + 0.95 * c;
    var r = on === null ? Math.min(0.225 * h, 1.7 * c) : 0, r2 = 0.86 * r;
    var foot = on === null ? r + 0.35 * c : on + 0.25 * c, top = Math.max(h, foot + c);
    var aft = -0.045 * L, fore = ut + 1.5 * c, flat = ut - 1.3 * c, steps = fine ? 4 : 2;
    var tops = [[flat, fore, top]], low = foot + 0.42 * (top - foot);
    for (var k = 1; k <= steps; k++) {
      tops.push([flat - ((flat - aft) * k) / steps, flat - ((flat - aft) * (k - 1)) / steps, top + ((low - top) * k) / steps]);
    }
    if (fine) {
      [1, -1].forEach(function (s) {
        wood.cheek(tops, s > 0 ? inner : -outer, s > 0 ? outer : -inner, foot);
        // the trunnion and its cap-square
        iron.turned([ut, 0, h], [0, s, 0], [[inner, 0.5 * c], [outer + 0.06 * c, 0.5 * c], [outer + 0.06 * c, 0]], 8);
        iron.block(ut - 0.75 * c, ut + 0.75 * c, s > 0 ? inner + 0.15 * c : -outer + 0.15 * c, s > 0 ? outer - 0.15 * c : -inner - 0.15 * c, h, h + 0.58 * c);
      });
      wood.block(ut - 0.5 * c, ut + 0.5 * c, -inner, inner, foot, Math.max(h - 1.35 * rb, foot + 0.3 * c));
      // the stool bed from the after axletree to the middle of the cheeks, and the quoin on it
      var under = h - rb, bed = Math.max(under - 0.95 * c, foot - 0.1 * c), q0 = -0.9 * c, q1 = 1.7 * c, w = 0.5 * inner;
      wood.block(aft, 0.24 * L, -inner, inner, bed - 0.35 * c, bed);
      var hi = Math.max(under, bed + 0.15 * c);
      wood.quad([q0, -w, hi], [0.1 * c, -w, hi], [0.1 * c, w, hi], [q0, w, hi], [0, 0, 1]);
      wood.quad([0.1 * c, -w, hi], [q1, -w, bed], [q1, w, bed], [0.1 * c, w, hi], norm([hi - bed, 0, q1]));
      wood.quad([q0, -w, bed], [q0, w, bed], [q0, w, hi], [q0, -w, hi], [-1, 0, 0]);
      [1, -1].forEach(function (s) {
        wood.quad([q0, s * w, bed], [q1, s * w, bed], [0.1 * c, s * w, hi], [q0, s * w, hi], [0, s, 0]);
      });
    } else {
      tops.forEach(function (t) {
        wood.block(t[0], t[1], -outer, outer, foot, t[2] - (t[2] > h - 0.5 * rb ? 0.5 * rb : 0));
      });
    }
    if (on === null) {
      [[ut, r], [aft + 1.7 * c, r2]].forEach(function (axle) {
        var tree = 0.48 * c;
        if (fine) wood.block(axle[0] - tree, axle[0] + tree, -outer - 0.1 * c, outer + 0.1 * c, axle[1] - 0.5 * tree, foot);
        [1, -1].forEach(function (s) {
          var a = outer + 0.08 * c, b = outer + 0.95 * c, e = axle[1];
          wood.turned([axle[0], 0, e], [0, s, 0], fine ? [[a, 0], [a, e], [b, e], [b, 0]] : [[a, e], [b, e], [b, 0]], TRUCK_SIDES[fine ? "fine" : "far"]);
          if (fine) iron.turned([axle[0], 0, e], [0, s, 0], [[b + 0.12 * c, 0.32 * c], [b + 0.18 * c, 0]], 6); // its axle's end
        });
      });
    }
    return { outer: outer, aft: aft, foot: foot, high: low, wide: on === null ? outer + 0.95 * c : outer, fore: on === null ? Math.max(fore, ut + r) : fore };
  }

  /** A carronade's bed under it, which slides with it: a block, the loop under the gun bolted down
   *  to it, and the screw that lifts its breech. `low` the slide's top. */
  function carronadeBed(iron, wood, L, c, rb, h, low, fine) {
    var wide = 1.05 * c, top = Math.max(h - rb - 0.3 * c, low + 0.3 * c), aft = -1.5 * c, fore = 0.68 * L;
    wood.block(aft, fore, -wide, wide, low, top);
    if (fine) {
      iron.block(0.5 * L - 0.4 * c, 0.5 * L + 0.4 * c, -0.35 * c, 0.35 * c, top, h - 0.8 * rb);
      iron.turned([-0.92 * c, 0, top], [0, 0, 1], [[0, 0.17 * c], [h - top + 0.75 * c, 0.17 * c], [h - top + 0.75 * c, 0]], 6);
      iron.block(-1.02 * c, -0.82 * c, -0.5 * c, 0.5 * c, h + 0.5 * c, h + 0.66 * c);
    }
    return { outer: wide, aft: aft, foot: low, high: top, wide: wide, fore: fore };
  }

  /** A slide, `u` 0 at its fore end and its length aft of it: two planks with the slot between
   *  them, on a chock under its fore end, where it turns on its bolt, and on two trucks that run
   *  athwart it under its after end. */
  function slideOf(iron, wood, long, c, low, top, fine) {
    var wide = 1.2 * c, slot = fine ? 0.2 * c : 0;
    if (slot) {
      wood.block(-long, 0, slot, wide, low, top);
      wood.block(-long, 0, -wide, -slot, low, top);
      iron.turned([-0.6 * c, 0, top], [0, 0, 1], [[0, 0.32 * c], [0.12 * c, 0.32 * c], [0.12 * c, 0]], 6);
    } else wood.block(-long, 0, -wide, wide, low, top);
    wood.block(-1.5 * c, -0.05 * c, -0.8 * wide, 0.8 * wide, 0, low);
    var r = low / 2, at = -long + Math.max(1.1 * c, r);
    if (r > 0.02) {
      wood.block(at - 0.35 * c, at + 0.35 * c, -0.75 * wide, 0.75 * wide, r, low);
      [1, -1].forEach(function (s) {
        wood.turned([at, s * 0.72 * wide, r], [1, 0, 0], [[-0.3 * c, 0], [-0.3 * c, r], [0.3 * c, r], [0.3 * c, 0]], TRUCK_SIDES[fine ? "fine" : "far"]);
      });
    }
  }

  /** A pivot's slide, `u` 0 at the pivot: two long beams tied across, on a turning block at the
   *  pivot and on trucks that run round it under each end. */
  function pivotSlide(iron, wood, L, c, half, low, top, fine) {
    var long = SLIDE_OF_PIVOT * L, fore = 0.27 * long, aft = fore - long, r = Math.min(0.9 * c, low / 2);
    [1, -1].forEach(function (s) {
      wood.block(aft, fore, s * half - 0.6 * c, s * half + 0.6 * c, low, top);
    });
    [fore - 0.7 * c, aft + 0.7 * c, (fore + aft) / 2].forEach(function (u) {
      wood.block(u - 0.6 * c, u + 0.6 * c, -half, half, low, top - 0.3 * c);
    });
    wood.turned([0, 0, 0], [0, 0, 1], [[0, 3.1 * c], [0.4 * low, 3.1 * c], [0.4 * low, 2.3 * c], [low, 2.3 * c]], SOLID_SIDES[fine ? "fine" : "far"]);
    [fore - 1.3 * c, aft + 1.3 * c].forEach(function (u) {
      [1, -1].forEach(function (s) {
        wood.block(u - 0.5 * c, u + 0.5 * c, s * half - 0.5 * c, s * half + 0.5 * c, r, low);
        iron.turned([u, s * half, r], [1, 0, 0], [[-0.75 * c, 0], [-0.75 * c, r], [0.75 * c, r], [0.75 * c, 0]], TRUCK_SIDES[fine ? "fine" : "far"]);
      });
    });
  }

  /** A swivel in its crutch on the rail: the gun, its trunnions, the iron fork and its pin, the
   *  bar at its breech it is pointed by, and the wooden stock the pin stands in. */
  function swivelMount(iron, wood, L, c, rb, h, fine) {
    var ut = TRUNNION_SHARE * L, in0 = 0.9 * rb, arm = 0.018, low = h - 1.5 * rb, stock = Math.max(0.35 * low, 0.01);
    [1, -1].forEach(function (s) {
      iron.block(ut - arm, ut + arm, s > 0 ? in0 : -in0 - 2 * arm, s > 0 ? in0 + 2 * arm : -in0, low, h + arm);
    });
    iron.block(ut - arm, ut + arm, -in0, in0, low - 2 * arm, low);
    iron.block(ut - arm, ut + arm, -arm, arm, stock, low);
    if (fine) iron.turned([-1.9 * c, 0, h], norm([-1, 0, 0.18]), [[0, 0.012], [0.32, 0.012], [0.32, 0.02], [0.4, 0.016], [0.4, 0]], 6);
    wood.block(ut - 0.06, ut + 0.06, -0.06, 0.06, 0, stock);
  }

  // what is worked of each gun and kept: its shapes, where each last stood (`posed`), where her side
  // lets a thing of it stand (`withinHers`) and its ropes as last led
  var SOLIDS = typeof WeakMap === "function" ? new WeakMap() : null;
  function solidsKept(gun) {
    var kept = SOLIDS && SOLIDS.get(gun);
    if (!kept) {
      kept = { shapes: {}, posed: {}, within: {}, ropes: null };
      if (SOLIDS) SOLIDS.set(gun, kept);
    }
    return kept;
  }

  /** A gun's solid in its own axes, worked once for each shape: `barrel`; `moves`, what goes with it
   *  ([iron, wood, bore] each); `stays`, what does not (a slide), u 0 at its fore end or its pivot;
   *  and `hold`, what the ropes are made fast to. `shape` "fine", "port" (on a ship drawn fine, a
   *  gun's on a closed deck), "far", or "bare" (its barrel alone: such a gun's on a far ship). */
  function solidOf(gun, shape) {
    var kept = solidsKept(gun).shapes;
    if (kept[shape]) return kept[shape];
    var fine = shape === "fine", near = fine || shape === "port", sides = SOLID_SIDES[near ? "fine" : "far"];
    var L = gun.length_m, rb = gun.breech_m / 2, rm = gun.muzzle_m / 2, c = gun.bore_m || gun.muzzle_m / MUZZLE_CALIBRES;
    var h = gun.axis_z_m - gun.deck_z_m, short = gun.kind === "carronade", hold = null, slide = null;
    function shapes() {
      return [new Shape(), new Shape(), new Shape()];
    }
    var barrel = shapes(), moves = shapes(), stays = shapes();
    var profile = (short ? carronadeProfile : longProfile)(L, c, rb, rm, near ? shape : "far");
    barrel[IRON].turned([0, 0, h], [1, 0, 0], profile, sides);
    muzzleOf(barrel[IRON], barrel[BORE], L, c, profile[profile.length - 1][1], h, near);
    if (shape !== "bare") {
      if (gun.how === "rail") swivelMount(moves[IRON], moves[WOOD], L, c, rb, h, fine);
      else if (gun.how === "pivot") {
        var on = Math.max(h - 4.4 * c, 0.3 * h);
        hold = truckCarriage(moves[IRON], moves[WOOD], L, c, rb, h, on, fine);
        pivotSlide(stays[IRON], stays[WOOD], L, c, hold.outer - 0.5 * c, Math.max(on - 1.5 * c, 0.4 * on), on, fine);
      } else if (short) {
        var under = Math.max(h - rb, 0.2), top = 0.56 * under, low = 0.3 * under;
        hold = carronadeBed(moves[IRON], moves[WOOD], L, c, rb, h, top, fine);
        slideOf(stays[IRON], stays[WOOD], SLIDE_SHARE * L, c, low, top, fine);
        slide = { wide: 1.2 * c, top: top };
      } else hold = truckCarriage(moves[IRON], moves[WOOD], L, c, rb, h, null, fine);
    }
    function packed(list) {
      return list.map(function (s) {
        return new Float32Array(s.at);
      });
    }
    return (kept[shape] = { barrel: packed(barrel), moves: packed(moves), stays: packed(stays), hold: hold, slide: slide, c: c });
  }

  /** Whether the deck a gun stands on is closed over by others for its whole length, with no waist. */
  var CLOSED = typeof WeakMap === "function" ? new WeakMap() : null;
  function closedOver(hull, gun) {
    var profile = drawnProfile(hull), decks = (profile && profile.decks_m) || {};
    // her deck by its height where the gun stands: a ship in sight's guns are served with no deck's name
    var deck = Object.keys(decks).filter(function (w) {
      return decks[w].length > 1 && Math.abs(lineAt(decks[w], gun.x_m) - gun.deck_z_m) < 0.05;
    })[0], own = decks[deck];
    if (!own) return false;
    var kept = (CLOSED && CLOSED.get(profile)) || {};
    if (CLOSED) CLOSED.set(profile, kept);
    if (kept[deck] !== undefined) return kept[deck];
    var a = own[0][0], b = own[own.length - 1][0], open = 0, n = 60;
    for (var i = 0; i < n; i++) {
      var x = a + ((b - a) * (i + 0.5)) / n, z = lineAt(own, x);
      var over = Object.keys(decks).some(function (w) {
        var d = decks[w];
        return d.length > 1 && d[0][0] <= x && d[d.length - 1][0] >= x && lineAt(d, x) > z + UNDER_DECK_M;
      });
      if (!over) open += 1;
    }
    return (kept[deck] = open < WAIST_SHARE * n);
  }

  /** How far along the bore's way `d` from `at`, where the bore meets her side, a thing may come
   *  and stand `clear` metres within her drawn side at each of the hands `across` and the heights
   *  `zs` (0 or less): a carriage cut off at her breadth at the bore's height stood through her
   *  side at its foot, where she is narrower (carried fault 466). */
  function withinSide(hull, at, d, across, zs, clear) {
    var hbAt = drawnSideAt(hull), rail = drawnRailAt(hull), most = 0;
    function inside(u, s, z) {
      var x = at[0] + d[0] * u + d[1] * s, y = at[1] + d[1] * u - d[0] * s;
      return Math.abs(y) <= hbAt(x, Math.min(z, rail(x).z - ON_LINE_M)) - clear;
    }
    across.forEach(function (s) {
      zs.forEach(function (z) {
        if (inside(most, s, z)) return;
        var lo = most - 0.25, hi = most;
        while (lo > -WITHIN_MOST_M && !inside(lo, s, z)) lo -= 0.25;
        hi = Math.min(lo + 0.25, hi);
        for (var n = 0; n < 10; n++) {
          var mid = (lo + hi) / 2;
          if (inside(mid, s, z)) lo = mid;
          else hi = mid;
        }
        most = lo;
      });
    });
    return most;
  }
  /** `withinSide` for a gun in a port or over the rail, whose way never changes: worked once for each
   *  thing (`what`) that asks it. */
  function withinHers(hull, gun, m, what, across, zs, clear) {
    var kept = solidsKept(gun).within;
    if (kept[what] === undefined) kept[what] = withinSide(hull, m.at, m.d, across, zs, clear);
    return kept[what];
  }
  /** Five heights from `z0` to `z1`, her side running between them. */
  function heights(z0, z1) {
    return [0, 0.25, 0.5, 0.75, 1].map(function (k) {
      return z0 + (z1 - z0) * k;
    });
  }

  /** A gun's pose's triangles in her own axes, [x, y, z, its normal's three, ...]: the shape `of` in
   *  the gun's axes, u 0 at `o` along `d`, its deck at `z`; kept for the pose it was last in. */
  function posed(gun, key, of, o, d, z) {
    var kept = solidsKept(gun).posed, was = kept[key];
    if (was && was.of === of && was.o[0] === o[0] && was.o[1] === o[1] && was.z === z && was.d[0] === d[0] && was.d[1] === d[1]) return was.at;
    var out = new Float32Array(of.length), dx = d[0], dy = d[1];
    for (var i = 0; i < of.length; i += 6) {
      var u = of[i], s = of[i + 1], nu = of[i + 3], ns = of[i + 4];
      out[i] = o[0] + dx * u + dy * s;
      out[i + 1] = o[1] + dy * u - dx * s;
      out[i + 2] = z + of[i + 2];
      out[i + 3] = dx * nu + dy * ns;
      out[i + 4] = dy * nu - dx * ns;
      out[i + 5] = of[i + 5];
    }
    kept[key] = { of: of, o: o, d: d, z: z, at: out };
    return out;
  }

  /** A carriage thrown on its side: turned about the bore's way a quarter over, to stand on its
   *  trucks' ends beside its gun, `by` its hand's nearest to the gun. */
  function thrownOver(of, wide, by) {
    var out = new Float32Array(of.length);
    for (var i = 0; i < of.length; i += 6) {
      out[i] = of[i];
      out[i + 1] = by + of[i + 2];
      out[i + 2] = wide - of[i + 1];
      out[i + 3] = of[i + 3];
      out[i + 4] = of[i + 5];
      out[i + 5] = -of[i + 4];
    }
    return out;
  }

  /** The gun's solid as it stands, and its ropes: `solids(fine)`, its triangles by what they are
   *  made of ({iron, wood, bore}, each a list of `posed`'s), and `ropes()`, its breeching's and its
   *  side tackles' lines. `breech` the middle of its base ring, `m` its mount (`gunMount`). */
  function gunSolid(hull, gun, st, m, breech) {
    var down = st.state === "dismounted", d = m.d, z = gun.deck_z_m, port = gun.how === "port" || gun.how === "over the rail";
    var under = closedOver(hull, gun);
    function parts(fine) {
      var name = under ? (fine ? "port" : "bare") : fine ? "fine" : "far";
      var S = solidOf(gun, name), H = S.hold, out = { iron: [], wood: [], bore: [] };
      function put(key, shapes, o, way, height) {
        ["iron", "wood", "bore"].forEach(function (of, i) {
          if (shapes[i].length) out[of].push(posed(gun, name + key + of, shapes[i], o, way, height));
        });
      }
      if (down) {
        put("barrel", S.barrel, breech.at, breech.d, breech.at[2] - gun.axis_z_m + z);
        if (H && !S.slide && gun.how !== "pivot") {
          S.over = S.over || S.moves.map(function (of) { return thrownOver(of, H.wide, gun.breech_m / 2 + 0.15); });
        }
        put("moves", S.over || S.moves, runIn(), d, z);
      } else {
        put("barrel", S.barrel, breech.at, d, z);
        put("moves", S.moves, [breech.at[0] - d[0] * back(H), breech.at[1] - d[1] * back(H)], d, z);
      }
      if (S.slide) {
        var u = withinHers(hull, gun, m, "slide", [-S.slide.wide, 0, S.slide.wide], heights(z, z + S.slide.top), SIDE_CLEAR_M);
        put("stays", S.stays, [m.at[0] + d[0] * u, m.at[1] + d[1] * u], d, z);
      } else if (gun.how === "pivot") put("stays", S.stays, [m.at[0], m.at[1]], d, z);
      return out;
    }
    // where the base ring stands with the gun run in
    function runIn() {
      var L = gun.length_m, u = gun.how === "pivot" ? -(TRUNNION_SHARE + RECOIL_SHARE.long) * L : gun.how === "rail" ? -TRUNNION_SHARE * L : muzzleOut(gun, "run in") - L;
      return [m.at[0] + d[0] * u, m.at[1] + d[1] * u];
    }
    // how far a carriage that would meet her side stands back from its gun's place
    function back(H) {
      if (!port || !H) return 0;
      var u = dot(sub(v(breech.at[0], breech.at[1], 0), v(m.at[0], m.at[1], 0)), d) + H.fore;
      return Math.max(0, u - withinHers(hull, gun, m, "carriage" + H.wide, [-H.wide, 0, H.wide], heights(z, z + H.high), SIDE_CLEAR_M));
    }
    function ropes() {
      if (down || under) return [];
      var kept = solidsKept(gun), stood = [breech.at[0], breech.at[1], d[0], d[1]].join();
      if (kept.ropes && kept.ropes.stood === stood) return kept.ropes.lines;
      var S = solidOf(gun, "fine"), H = S.hold, c = S.c, h = gun.axis_z_m - z, lines = [];
      kept.ropes = { stood: stood, lines: lines };
      if (!H) return lines;
      // her widest port's half, where a gun's own deck is not served: no bolt stands in an opening
      var sizes = (drawnProfile(hull) || {}).port_size_m || {}, portHalf = 0;
      Object.keys(sizes).forEach(function (w) {
        if (!gun.deck || w === gun.deck) portHalf = Math.max(portHalf, sizes[w][0] / 2);
      });
      var own = dot(sub(v(breech.at[0], breech.at[1], 0), v(m.at[0], m.at[1], 0)), d), was = back(H);
      var inn = runIn(), home = dot(sub(v(inn[0], inn[1], 0), v(m.at[0], m.at[1], 0)), d);
      function at(u, s, up) {
        return v(m.at[0] + d[0] * u + d[1] * s, m.at[1] + d[1] * u - d[0] * s, z + up);
      }
      [1, -1].forEach(function (s) {
        // made fast to ring bolts in her side beside the port and clear of its opening, or on a pivot
        // at its slide's fore end
        var across = s * (port ? Math.max(H.wide + 0.2, portHalf + BOLT_CLEAR_M) : H.outer), hb = 0.5 * h, ht = 0.34 * h, ub, ut;
        if (port) {
          var rail = drawnRailAt(hull)(gun.x_m).z - z - 0.08;
          hb = Math.min(hb, rail);
          ht = Math.min(ht, rail);
          ub = withinHers(hull, gun, m, "breeching" + s, [across], [z + hb], 0.02);
          ut = withinHers(hull, gun, m, "tackle" + s, [across], [z + ht], 0.02);
        } else {
          ub = ut = 0.25 * SLIDE_OF_PIVOT * gun.length_m;
          hb = H.foot + 0.3 * c;
          ht = H.foot;
        }
        var ring = H.aft + 0.36 * (H.fore - H.aft), high = 0.5 * (H.foot + H.high), by = s * (H.outer + 0.02);
        var fast = at(ub, across, hb), cheek = at(own - was + ring, by, high), far = at(home + ring, by, high);
        // the breeching: as long as brings the gun up run in, its slack lying on the deck in a bight
        var long = len(sub(far, fast)), now = len(sub(cheek, fast)), slack = Math.max(long - now, 0);
        var sag = Math.sqrt(0.375 * slack * Math.max(now, 0.3)), bow = Math.min(0.3, 0.2 * slack), run = [];
        for (var k = 0; k <= ROPE_STEPS; k++) {
          var w = k / ROPE_STEPS, q = lerp(fast, cheek, w), hang = 4 * w * (1 - w);
          run.push(v(q[0] + d[1] * s * bow * hang, q[1] - d[0] * s * bow * hang, Math.max(q[2] - sag * hang, Math.min(z + 0.03, q[2]))));
        }
        run.push(at(own - 0.84 * c, 0, h));
        lines.push({ of: "breeching", pts: run });
        lines.push({ of: "tackle", pts: [at(ut, across, ht), at(own - was + H.aft + 0.2 * (H.fore - H.aft), by, H.foot + 0.25 * (H.high - H.foot))] });
      });
      return lines;
    }
    return { parts: parts, ropes: ropes };
  }

  /** One gun's figures, its muzzle `out` metres outboard of where its bore meets the side. */
  function gunFigures(hull, gun, st, out) {
    var figs = gunFiguresAt(hull, gun, st, out);
    if (gun.how !== "port") return figs;
    var side = gun.side === "larboard" ? "larboard" : "starboard";
    figs.forEach(function (f) {
      if (f.piece === "outboard") return; // outboard of the side: at its own middle
      f.sortAt = stripMid(hull, side, gun.x_m, f.sortAt);
      f.sortBias = PORT_GUN_BEHIND_M;
    });
    return figs;
  }

  function gunFiguresAt(hull, gun, st, out) {
    var m = gunMount(hull, gun, st);
    var L = gun.length_m, rb = gun.breech_m / 2, rm = gun.muzzle_m / 2;
    var words = (gun.name ? gun.name + ", a " + gun.kind_words : "a gun") + ": " + (st.shut ? "run in, the sea at its port" : st.state);
    var base = { kind: "gun", id: gun.id, cls: gun.kind, state: st.state.replace(/ /g, "_"), side: gun.side, words: words };
    function fig(part, pts, piece) {
      var f = {};
      Object.keys(base).forEach(function (k) {
        f[k] = base[k];
      });
      f.part = part;
      if (part === "carriage" && st.carriages) f.cls += " " + st.carriages; // red, a navy's (V-g80)
      f.pts = pts;
      if (piece) f.piece = piece;
      f.sortAt = centroid(pts);
      return f;
    }
    var figs = [];
    var breech, muzzle;
    /** The figures as they are laid in the WebGL view: the gun's solid in the stead of its plates,
     *  each part of it on the first figure of its kind, the rest laid as nothing. */
    function solidly(d) {
      var S = gunSolid(hull, gun, st, m, { at: breech, d: d }), made = {}, laid = {};
      function of(part) {
        return function (fine) {
          var name = fine ? "fine" : "far";
          made[name] = made[name] || S.parts(fine);
          return part ? made[name][part] : [];
        };
      }
      figs.forEach(function (f) {
        var part = { barrel: "iron", muzzle: "bore", carriage: "wood" }[f.part];
        f.solid = of(laid[part] ? null : part);
        if (f.part === "carriage" && !laid[part]) f.ropes = S.ropes;
        laid[part] = true;
      });
      return figs;
    }
    /** The plate of the carriage a gun has come off, where it stands run in: a truck carriage thrown
     *  over beside its gun, a slide or a swivel's stock in its place. */
    function emptyCarriage() {
      var on = gun.kind === "carronade" || gun.how === "pivot" || gun.how === "rail", half = (on ? SLIDE_SHARE : CARRIAGE_SHARE) * L * 0.5;
      if (gun.how === "rail") half = YOKE_M / 2;
      var by = on ? 0 : rb + 0.3, mid = gun.how === "rail" ? 0 : gun.how === "pivot" ? -RECOIL_SHARE.long * L : muzzleOut(gun, "run in") - L * (1 - TRUNNION_SHARE);
      if (gun.how === "port" || gun.how === "over the rail") mid = Math.min(mid, withinHers(hull, gun, m, "plate", [0], heights(gun.deck_z_m, gun.axis_z_m - rb), SIDE_CLEAR_M) - half);
      function at(u, z) {
        return v(m.at[0] + m.d[0] * u + m.d[1] * by, m.at[1] + m.d[1] * u - m.d[0] * by, z);
      }
      var z1 = gun.deck_z_m + (on ? 0.5 : 1) * (gun.axis_z_m - rb - gun.deck_z_m);
      return [at(mid - half, gun.deck_z_m), at(mid + half, gun.deck_z_m), at(mid + half, z1), at(mid - half, z1)];
    }
    if (st.state === "dismounted") {
      // off its carriage, on the deck at its port, tipped (§3.3); a carronade or a pivot gun beside
      // its slide, and a swivel on the deck under its rail
      var tip = (DISMOUNT_TIP_DEG * Math.PI) / 180;
      var dd = norm(v(m.d[0] * Math.cos(tip) + m.d[1] * Math.sin(tip), m.d[1] * Math.cos(tip) - m.d[0] * Math.sin(tip), 0));
      var deckZ = gun.how === "rail" ? deckAt(drawnProfile(hull), gun.x_m) : null;
      if (deckZ === null) deckZ = gun.deck_z_m;
      var aside = gun.kind === "carronade" || gun.how === "pivot" ? -2.2 * rb : 0;
      var clear = gun.how === "pivot" ? -0.3 : Math.min(-0.3, withinHers(hull, gun, m, "down", [aside - rm, aside + rm], heights(deckZ, deckZ + 2 * rb), SIDE_CLEAR_M));
      muzzle = v(m.at[0] + m.d[0] * clear + m.d[1] * aside, m.at[1] + m.d[1] * clear - m.d[0] * aside, deckZ + rb);
      breech = sub(muzzle, mul(dd, L));
      barrelQuads(breech, muzzle, rb, rm).forEach(function (q) {
        figs.push(fig("barrel", q));
      });
      figs.push(fig("carriage", emptyCarriage()));
      return solidly(dd);
    }
    if (gun.how === "pivot") {
      var back = st.state === "run in" ? (RECOIL_SHARE[gun.kind] || 0) * L : 0;
      breech = sub(m.at, mul(m.d, L * TRUNNION_SHARE + back));
      muzzle = add(breech, mul(m.d, L));
    } else {
      muzzle = add(m.at, mul(m.d, out));
      breech = sub(muzzle, mul(m.d, L));
    }
    // the muzzle's face, square to the bore, so that a gun pointed at the viewer shows
    var dirM = norm(sub(muzzle, breech));
    var e1 = norm(cross(dirM, v(0, 0, 1)));
    if (!isFinite(e1[0])) e1 = v(0, 1, 0);
    var e2 = cross(e1, dirM);
    var face = [];
    for (var k = 0; k < 8; k++) {
      var ak = (2 * Math.PI * k) / 8;
      face.push(add(muzzle, add(mul(e1, Math.cos(ak) * rm), mul(e2, Math.sin(ak) * rm))));
    }
    figs.push(fig("muzzle", face, gun.how === "port" && out <= 0 ? "inboard" : "outboard"));
    barrelQuads(breech, muzzle, rb, rm).forEach(function (q) {
      if (gun.how === "port" && out > 0) {
        var cut = cutAtSide(q, m.at, m.d);
        if (cut.inboard) figs.push(fig("barrel", cut.inboard, "inboard"));
        if (cut.outboard) figs.push(fig("barrel", cut.outboard, "outboard"));
      } else figs.push(fig("barrel", q));
    });
    // the carriage, the slide or the yoke under it (§3.1): an upright plate along the bore
    var foot = gun.deck_z_m;
    var under = gun.axis_z_m - rb;
    if (gun.how === "rail") {
      // the swivel's yoke: a post on the rail up to its bore
      var across = mul(norm(cross(m.d, v(0, 0, 1))), YOKE_M / 2);
      var low = v(m.at[0], m.at[1], foot), high = v(m.at[0], m.at[1], under);
      figs.push(fig("carriage", [add(low, across), add(high, across), sub(high, across), sub(low, across)]));
      return solidly(m.d);
    }
    var trunnion = add(breech, mul(m.d, L * TRUNNION_SHARE));
    var len = (gun.kind === "carronade" || gun.how === "pivot" ? SLIDE_SHARE : CARRIAGE_SHARE) * L;
    var c0 = sub(trunnion, mul(m.d, len / 2)), c1 = add(trunnion, mul(m.d, len / 2));
    if (gun.how !== "pivot") {
      // the carriage stays inboard of the side, at its foot as at its head, in a port or over the
      // rail (carried fault 466)
      var u1 = dot(sub(c1, m.at), m.d) - withinHers(hull, gun, m, "plate", [0], heights(foot, under), SIDE_CLEAR_M);
      if (u1 > 0) {
        c1 = sub(c1, mul(m.d, u1));
        c0 = sub(c0, mul(m.d, u1));
      }
    }
    figs.push(fig("carriage", [v(c0[0], c0[1], foot), v(c1[0], c1[1], foot), v(c1[0], c1[1], under), v(c0[0], c0[1], under)]));
    return solidly(m.d);
  }

  /** A shot hole's figure (§5): an octagon of its diameter on the drawn side at its place
   *  against the waterline, held under the rail by its own radius. */
  function holeFigures(hull, holes) {
    if (!holes || !holes.length) return [];
    var profile = drawnProfile(hull);
    if (!profile) return [];
    var hbAt = drawnSideAt(hull), railAt = drawnRailAt(hull);
    return holes.map(function (h) {
      var sign = h.side === "larboard" ? -1 : 1;
      var r = Math.max(h.diameter_m, 0.05) / 2;
      var z = Math.min(h.z_m, railAt(h.x_m).z - r);
      var pts = [];
      for (var k = 0; k < HOLE_SIDES; k++) {
        var a = (2 * Math.PI * k) / HOLE_SIDES;
        var x = h.x_m + r * Math.cos(a), zz = z + r * Math.sin(a);
        pts.push(v(x, sign * hbAt(x, zz), zz));
      }
      var side = sign > 0 ? "starboard" : "larboard";
      return { kind: "hull", part: "hole", side: side, cls: h.plugged ? "plugged" : "open", pts: pts, sortAt: stripMid(hull, side, h.x_m, centroid(pts)), outward: faceOut(pts, sign), sea: true, words: "a shot hole " + (h.z_m <= 0 ? "between wind and water" : "through the side") + " to " + side + (h.plugged ? ", plugged" : "") };
    });
  }

  // -- the flags (§12) ----------------------------------------------------------------------

  var FLAG_PIECES = { topgallant: "topgallant_mast", royal: "royal_mast", top: "topmast" };

  /** The masts by name ('fore', 'main', 'mizen'; a mast of one ship-rigged as 'mizzen' answers
   *  to 'mizen'), from the graph's root masts; a ship of one mast has it as her main. */
  function mastsByName(graph) {
    var masts = graph.spars.filter(function (s) {
      return s.class === "mast" && !s.parent;
    });
    var out = {};
    masts.forEach(function (s) {
      var word = s.id.split(".")[0];
      if (word === "mizzen") word = "mizen";
      out[word] = s;
    });
    if (masts.length === 1 && !out.main) out.main = masts[0];
    return { byName: out, list: masts };
  }

  /** A mast's chain of pieces stepped on it, the lower mast first. */
  function mastChain(graph, mast) {
    var chain = [mast];
    var at = mast;
    for (;;) {
      var next = graph.spars.filter(function (s) {
        return s.parent === at.id && MAST_CLASSES[s.class];
      })[0];
      if (!next) break;
      chain.push(next);
      at = next;
    }
    return chain;
  }

  function topOf(r) {
    if (!r || !r.a || !r.b) return null;
    return r.a[2] >= r.b[2] ? r.a : r.b;
  }

  /** The aftmost mast's gaff as placed ({a: throat, b: peak}), or null. */
  function peakGaff(graph, spars) {
    var aft = mastsByName(graph).list.slice().sort(function (a, b) {
      return (a.x_m || 0) - (b.x_m || 0);
    })[0];
    var gaff = aft && graph.spars.filter(function (s) {
      return s.class === "gaff" && s.parent === aft.id;
    })[0];
    var r = gaff && spars[gaff.id];
    return r && r.a && r.b ? r : null;
  }

  /** The point of a flag's place word on the drawn spars (the top of its hoist), or null where
   *  the ship has no such place (§12.2). */
  function flagPlace(graph, hull, spars, word, side) {
    var M = mastsByName(graph);
    var parts = word.split(" ");
    if (word === "peak") {
      var g = peakGaff(graph, spars);
      return g ? g.b : flagPlace(graph, hull, spars, "staff");
    }
    if (word === "staff") {
      var t = taffrail(hull);
      var rake = (ENSIGN_STAFF_RAKE_DEG * Math.PI) / 180;
      var long = hull.open ? BOAT_STAFF_OF_LENGTH * hull.length_waterline_m : ENSIGN_STAFF_M;
      return add(t, v(-Math.sin(rake) * long, 0, Math.cos(rake) * long));
    }
    if (word === "jackstaff") {
      var bs = graph.spars.filter(function (s) {
        return s.class === "bowsprit";
      })[0];
      var r = bs && spars[bs.id];
      if (!r || !r.b) return null;
      var end = r.b[0] >= r.a[0] ? r.b : r.a;
      return add(end, v(0, 0, JACKSTAFF_M));
    }
    var mast = M.byName[parts[0]];
    if (!mast && parts[0] === "fore" && M.list.length) {
      // a vessel of one mast flies at her fore what a ship flies at hers (package 98, step 3:
      // the flag of truce at the fore truck); her foremost mast
      mast = M.list.reduce(function (a, b) {
        return (b.x_m !== undefined ? b.x_m : 0) > (a.x_m !== undefined ? a.x_m : 0) ? b : a;
      });
    }
    if (!mast) return null;
    var chain = mastChain(graph, mast);
    if (parts[parts.length - 1] === "yardarm") {
      // package 102 (step 3): a yard's arm, the lower yard's or the named one's ('fore
      // topsail yardarm'), the arm on `side` (the weather's, as the caller gives it; else
      // the starboard's); null where the mast crosses no such yard
      var named = parts.length === 3 ? parts[1] : "";
      var onMast = chain.map(function (s) {
        return s.id;
      });
      var yard = graph.spars.filter(function (s) {
        if (s.class !== "yard" || onMast.indexOf(s.parent) < 0) return false;
        return named ? s.id.indexOf("." + named + ".") > 0 : s.parent === mast.id;
      })[0];
      var ry = yard && spars[yard.id];
      if (!ry || !ry.a || !ry.b) return null;
      var sgn = side < 0 ? -1 : 1;
      return sgn * ry.a[1] >= sgn * ry.b[1] ? ry.a : ry.b;
    }
    if (parts[1] === "truck") return topOf(spars[chain[chain.length - 1].id]);
    if (parts[parts.length - 1] === "masthead") {
      var cls = FLAG_PIECES[parts[1]] || parts[1] + "_mast";
      var piece = chain.filter(function (s) {
        return s.class === cls;
      })[0];
      return topOf(spars[(piece || chain[chain.length - 1]).id]);
    }
    if (parts[1] === "rigging") {
      var lower = spars[mast.id];
      if (!lower || !lower.a) return null;
      var mid = lerp(lower.a, lower.b, 0.55);
      var hb = drawnProfile(hull) ? drawnRailAt(hull)(mid[0]).hb : (hull.beam_m || 6) / 2;
      return v(mid[0], hb * 0.9, mid[2]); // the weather side's sign is set by the caller
    }
    return null;
  }

  // package 102 (step 3): a signal flag's fly a share of her beam, a signal pendant's longer,
  // each hoist by its drawing's proportion; the flags of a hoist bent on one under another
  // with this much of the halyard between (judgement, Design-ViewerAction.md §12.3)
  var SIGNAL_FLY_OF_BEAM = 0.3, SIGNAL_PENDANT_OF_BEAM = 0.6, SIGNAL_GAP_M = 0.15;
  function signalSize(hull, flag) {
    var beam = hull.beam_m || 6;
    var d = flag.drawing || {};
    var p = d.proportion || [2, 3];
    if (d.kind === "pendant") {
      var pf = beam * SIGNAL_PENDANT_OF_BEAM;
      return { fly: pf, hoist: (pf * p[0]) / p[1], pendant: true };
    }
    var f = beam * SIGNAL_FLY_OF_BEAM;
    return { fly: f, hoist: (f * p[0]) / p[1] };
  }

  function flagSize(hull, graph, flag) {
    var beam = hull.beam_m || 6;
    var p = (flag.drawing && flag.drawing.proportion) || [1, 2];
    var name = (flag.name || "").toLowerCase();
    if (name.indexOf("pendant") >= 0) {
      var yard = graph.spars.filter(function (s) {
        return s.id.indexOf("main.") === 0 && s.class === "yard";
      })[0];
      var fly = (yard ? yard.length_m : beam * 2) * PENDANT_OF_MAIN_YARD;
      return { fly: fly, hoist: PENDANT_HOIST_M, pendant: true };
    }
    var ensign = beam * ENSIGN_FLY_OF_BEAM;
    var f = name.indexOf("jack") >= 0 ? ensign / 2 : ensign;
    return { fly: f, hoist: (f * p[0]) / p[1] };
  }

  /** The flags' figures (§12.3): each stiff at its place, its fly to leeward of the apparent wind
   *  drooped FLAG_DROOP_DEG, in its drawing's rectangles; nothing at a place the ship lacks. */
  function flagFigures(graph, hull, spars, snapshot, stays) {
    var flags = (snapshot && snapshot.flags) || [];
    var hung = (snapshot && snapshot.dressed) || [];
    if (!flags.length && !((snapshot && snapshot.hoists) || []).length && !hung.length) return [];
    var app = snapshot.wind ? snapshot.wind.apparent_angle : 0;
    var w = windVector(app);
    var lee = norm(v(w[0], w[1], 0));
    if (!isFinite(lee[0])) lee = v(-1, 0, 0);
    var droop = (FLAG_DROOP_DEG * Math.PI) / 180;
    var flyDir = add(mul(lee, Math.cos(droop)), v(0, 0, -Math.sin(droop)));
    var weather = Math.sin(app || 0) >= 0 ? 1 : -1;
    var figs = [];
    flags.forEach(function (flag, n) {
      var at = flagPlace(graph, hull, spars, flag.place);
      if (!at) return;
      if (flag.place.indexOf("rigging") >= 0) at = v(at[0], weather * at[1], at[2]);
      if (hull.open && flag.place === "peak" && !peakGaff(graph, spars)) {
        // a boat's ensign on its staff, shipped at her transom
        figs.push({ kind: "spar", id: "ensign.staff", cls: "staff", state: "sound", pts: [taffrail(hull), at] });
      }
      drawFlag(flag, at, flagSize(hull, graph, flag), "flag." + n, (flag.words || flag.name) + ", at the " + flag.place);
    });
    // package 102 (step 3): the signals flying on her own ship (`snapshot.hoists`), each
    // down its halyard from its place, the uppermost flag first, one under another
    ((snapshot && snapshot.hoists) || []).forEach(function (h, hn) {
      var at = flagPlace(graph, hull, spars, h.place, weather);
      if (!at) return;
      if (h.place.indexOf("rigging") >= 0) at = v(at[0], weather * at[1], at[2]);
      var drop = 0;
      (h.flags || []).forEach(function (flag, j) {
        var size = signalSize(hull, flag);
        var words = (flag.words || flag.name) + ", in the hoist " + (h.words || "") + " at the " + h.place;
        drawFlag(flag, add(at, v(0, 0, -drop)), size, "hoist." + hn + "." + j, words);
        drop += size.hoist + SIGNAL_GAP_M;
      });
    });
    // package 102 (step 4): her flags hung while she is dressed (`snapshot.dressed`): each at a
    // yardarm's or the shrouds' side, along a stay (a share of the way from its head to its
    // foot) or along a span between two places; nothing at a place she lacks
    hung.forEach(function (d, dn) {
      var at = null;
      if (d.stay) {
        var st = stays && stays[d.stay];
        if (st && st.head && st.foot) at = lerp(st.head, st.foot, d.along || 0.5);
      } else if (d.to) {
        var a = flagPlace(graph, hull, spars, d.place), b = flagPlace(graph, hull, spars, d.to);
        if (a && b) at = lerp(a, b, d.along || 0.5);
      } else {
        at = flagPlace(graph, hull, spars, d.place, d.side);
        if (at && d.place.indexOf("rigging") >= 0) at = v(at[0], (d.side || weather) * Math.abs(at[1]), at[2]);
      }
      if (!at) return;
      (d.flags || []).forEach(function (flag, j) {
        var words = (flag.words || flag.name) + ", the ship dressed";
        drawFlag(flag, at, signalSize(hull, flag), "dressed." + dn + "." + j, words);
      });
    });
    function drawFlag(flag, at, size, of, words) {
      var down = v(0, 0, -size.hoist);
      var shape = (flag.drawing && flag.drawing.shape) || "";
      function point(fx, fy) {
        var y = flag.drawing && flag.drawing.inverted ? 1 - fy : fy;
        // package 102: a triangle tapers to a point at its fly (`shape`)
        var taper = size.pendant ? 1 - fx * 0.9 : shape === "triangle" ? 1 - fx : 1;
        return add(add(at, mul(flyDir, fx * size.fly)), mul(down, 0.5 + (y - 0.5) * taper));
      }
      // package 98, step 3: the flag sorts as one at its middle (§12.3, "as a sail does"), its
      // parts and its lines painted in the drawing's order (`n`, served by 76's file), so that
      // a canton and its crosses do not come and go with the bearing
      var middle = centroid([point(0, 0), point(1, 0), point(1, 1), point(0, 1)]);
      var drawing = flag.drawing || {};
      var items = (drawing.parts || [{ rect: [0, 0, 1, 1], colour: "cloth" }])
        .concat(drawing.lines || [])
        .concat(drawing.polys || []); // package 102: the polygons, in the drawing's order too
      items = items
        .map(function (p, i) {
          return { p: p, at: p.n !== undefined ? p.n : i };
        })
        .sort(function (a, b) {
          return a.at - b.at;
        });
      var k = 0; // each figure's number, in the drawing's order (a part cut in two takes two)
      items.forEach(function (it) {
        var p = it.p;
        var polys;
        if (p.line) {
          var band = flagLineSquare(p, size);
          polys = band ? [band] : [];
        } else if (p.poly) {
          polys = [p.poly.map(function (q) { return [Number(q[0]), Number(q[1])]; })];
        } else {
          var r = p.rect || [0, 0, 1, 1];
          polys = [[[r[0], r[1]], [r[2], r[1]], [r[2], r[3]], [r[0], r[3]]]];
        }
        if (shape === "swallowtail") polys = swallowTail(polys, drawing.cut || SWALLOWTAIL_CUT);
        polys.forEach(function (sq) {
          if (sq.length < 3) return;
          var pts = sq.map(function (q) { return point(q[0], q[1]); });
          figs.push({ kind: "flag", id: of + "." + k, of: of, piece: p.line ? "line" : "", cls: "colour-" + (p.colour || "cloth"), part: flag.name, words: words, pts: pts, sortAt: middle });
          k += 1;
        });
      });
    }
    return figs;
  }

  /** A drawing's line as `flagLine` cuts it, on the flag's own square ([x, y] each 0 to 1),
   *  not yet put on the flag; null where nothing of it is left (package 102: so that an
   *  outline may cut it before it is put). */
  function flagLineSquare(p, size) {
    return flagLine(p, size, function (fx, fy) {
      return [fx, fy];
    });
  }

  // package 102: a swallow tail's cut where the drawing gives none, a share of the fly
  // (judgement, read off the plates; freesail/world/flags.py SWALLOWTAIL_CUT)
  var SWALLOWTAIL_CUT = 1 / 3;
  /** The polygons (on the flag's own square) with the swallow tail's notch taken out: the
   *  triangle from the fly's two corners to the middle of the hoist line `cut` in from the
   *  fly. Each comes back as its part above the middle and its part below, each cut by its
   *  own edge of the notch. */
  function swallowTail(polys, cut) {
    var ax = 1 - cut, out = [];
    polys.forEach(function (poly) {
      // above the middle: keep the side of the edge from (ax, .5) to (1, 0) toward the hoist
      var up = clipHalf(clipPoly(poly, 1, 0.5, -1), [ax, 0.5], [1, 0]);
      var low = clipHalf(clipPoly(poly, 1, 0.5, 1), [1, 1], [ax, 0.5]);
      if (up.length >= 3) out.push(up);
      if (low.length >= 3) out.push(low);
    });
    return out;
  }

  /** A polygon of [x, y] cut to the left of the directed edge a to b (y down, x along the fly:
   *  the side the hoist lies on for the notch's edges as `swallowTail` gives them). */
  function clipHalf(poly, a, b) {
    function side(q) {
      return (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]);
    }
    var out = [];
    for (var i = 0; i < poly.length; i++) {
      var p = poly[i], q = poly[(i + 1) % poly.length];
      var dp = side(p), dq = side(q);
      if (dp <= 0) out.push(p);
      if ((dp <= 0) !== (dq <= 0)) {
        var t = dp / (dp - dq);
        out.push([p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])]);
      }
    }
    return out;
  }

  /** A drawing's line on a flag (76's `{line: [[x, y], [x, y]], width}`, on the flag's own
   *  square, the width a share of the hoist): a band of that width about the line, cut to the
   *  rectangle its ends span (a saltire's arm ends at the canton's corners), as a polygon put
   *  on the flag by `point`; null where nothing of it is left. */
  function flagLine(p, size, point) {
    var a = p.line[0], b = p.line[1];
    var F = size.fly || 1, H = size.hoist || 1;
    var ax = a[0] * F, ay = a[1] * H, bx = b[0] * F, by = b[1] * H;
    var len = Math.hypot(bx - ax, by - ay);
    if (!(len > 0)) return null;
    var w = ((p.width || 0.02) * H) / 2;
    var nx = (-(by - ay) / len) * w, ny = ((bx - ax) / len) * w;
    var poly = [[ax + nx, ay + ny], [bx + nx, by + ny], [bx - nx, by - ny], [ax - nx, ay - ny]];
    var x0 = Math.min(ax, bx), x1 = Math.max(ax, bx), y0 = Math.min(ay, by), y1 = Math.max(ay, by);
    poly = clipPoly(poly, 0, x0, 1);
    poly = clipPoly(poly, 0, x1, -1);
    poly = clipPoly(poly, 1, y0, 1);
    poly = clipPoly(poly, 1, y1, -1);
    if (poly.length < 3) return null;
    return poly.map(function (q) {
      return point(q[0] / F, q[1] / H);
    });
  }

  /** A polygon of [x, y] cut to the half plane `sign * (q[axis] - at) >= 0`. */
  function clipPoly(poly, axis, at, sign) {
    var out = [];
    for (var i = 0; i < poly.length; i++) {
      var p = poly[i], q = poly[(i + 1) % poly.length];
      var dp = sign * (p[axis] - at), dq = sign * (q[axis] - at);
      if (dp >= 0) out.push(p);
      if ((dp >= 0) !== (dq >= 0)) {
        var t = dp / (dp - dq);
        out.push([p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])]);
      }
    }
    return out;
  }

  /** The action's figures in ship coordinates: the ports and their lids, the guns by their
   *  states, the shot holes, and the flags. `outs` (optional) moves a gun's muzzle to so many
   *  metres outboard while it recoils or runs out (`effects`' `moving`). */
  function actionFigures(graph, snapshot, hull, spars, outs, stays) {
    var figs = [];
    if (!drawnProfile(hull)) return []; // a hull with no profile draws as 75 left her (§1)
    figs.push.apply(figs, portFigures(hull, graph, snapshot));
    (graph.guns || []).forEach(function (gun) {
      if (!gun.how) return;
      var st = gunState(snapshot, gun.id);
      var out = outs && outs[gun.id] !== undefined ? outs[gun.id] : muzzleOut(gun, st.state);
      figs.push.apply(figs, gunFigures(hull, gun, st, out));
    });
    figs.push.apply(figs, holeFigures(hull, snapshot && snapshot.damage && snapshot.damage.holes));
    figs.push.apply(figs, flagFigures(graph, hull, spars, snapshot, stays));
    return figs;
  }

  /** The frame's share of the action (§6 item 3): every gun run out and run in, every lid
   *  hauled up, and every flag place's largest fly swung every way, so that no state of the guns
   *  or the colours rescales the view. Plumes are not in it. */
  var ACTION_FRAMES = typeof WeakMap === "function" ? new WeakMap() : null; // reckoned once a graph
  function actionFrame(graph, hull, spars) {
    var kept = ACTION_FRAMES && ACTION_FRAMES.get(graph);
    if (kept) return kept;
    var pts = reckonActionFrame(graph, hull, spars);
    if (ACTION_FRAMES) ACTION_FRAMES.set(graph, pts);
    return pts;
  }
  /** `actionFrame`'s points: of the graph and the full rig alone (the frame's spars), whatever
   *  the snapshot, so reckoned once a graph. */
  function reckonActionFrame(graph, hull, spars) {
    var pts = [];
    if (!drawnProfile(hull)) return pts; // as 75 left her (§1)
    {
        (graph.guns || []).forEach(function (gun) {
        if (!gun.how) return;
        ["run out", "run in", "secured"].forEach(function (state) {
          gunFigures(hull, gun, { state: state, train_deg: 0 }, muzzleOut(gun, state)).forEach(function (f) {
            pts.push.apply(pts, f.pts);
          });
        });
        if (gun.how === "pivot") {
          // swung every way about its pivot
          for (var k = 0; k < 16; k++) {
            gunFigures(hull, gun, { state: "run out", train_deg: k * 22.5 }, 0).forEach(function (f) {
              pts.push.apply(pts, f.pts);
            });
          }
        }
      });
      var opened = { guns: graph.guns.map(function (g) {
        return { id: g.id, state: "run out", shut: false };
      }) };
      portFigures(hull, graph, opened).forEach(function (f) {
        pts.push.apply(pts, f.pts);
      });
    }
    // each place with the flags that may fly there (an ensign or a jack anywhere, the pendant at
    // a truck or a masthead), its fly swung every way drooped as it is drawn, its hoist below
    var ensign = flagSize(hull, graph, { name: "ensign" });
    var pendant = flagSize(hull, graph, { name: "pendant" });
    var droop = (FLAG_DROOP_DEG * Math.PI) / 180;
    var words = ["peak", "staff", "jackstaff", "fore truck", "main truck", "mizen truck", "fore rigging", "main rigging", "mizen rigging"];
    words.forEach(function (word) {
      var at = flagPlace(graph, hull, spars, word);
      if (!at) return;
      // the peak swings with its gaff's sheet and tack: held swung every way about the throat,
      // at the peak's height, as the frame holds the gaff itself
      var swing = 0;
      var gaff = word === "peak" ? peakGaff(graph, spars) : null;
      if (gaff) {
        swing = Math.hypot(gaff.b[0] - gaff.a[0], gaff.b[1] - gaff.a[1]);
        at = v(gaff.a[0], gaff.a[1], gaff.b[2]);
      }
      var sizes = word.indexOf("truck") >= 0 ? [ensign, pendant] : [ensign];
      [1, -1].forEach(function (s) {
        var p = v(at[0], s * at[1], at[2]);
        sizes.forEach(function (size) {
          var out = (size.fly * Math.cos(droop) + swing) / Math.cos(Math.PI / 16);
          var drop = size.fly * Math.sin(droop);
          for (var k = 0; k < 16; k++) {
            var a = (k * Math.PI) / 8;
            var tip = add(p, v(Math.cos(a) * out, Math.sin(a) * out, -drop));
            pts.push(tip, add(tip, v(0, 0, -size.hoist)));
          }
          pts.push(add(p, v(0, 0, -size.hoist)));
        });
      });
    });
    return pts;
  }

  // -- the clock and the effects (§4, §6) ---------------------------------------------------

  /** The game's time now, in ticks (seconds), between snapshots: the snapshot's tick, and the
   *  real seconds since it came times the clock's compression while the clock runs (held while
   *  held), never beyond the next snapshot's tick. */
  function clockAt(snapTick, arrivedMs, nowMs, compression, running, every) {
    if (!running) return snapTick;
    var t = snapTick + ((nowMs - arrivedMs) / 1000) * (compression || 1);
    return Math.min(t, snapTick + (every || 1));
  }

  /** The rounds fired between two snapshots (§4.1): one {gun, tick} a round each gun's count
   *  rose by, stamped with the later snapshot's tick; none against no earlier snapshot. */
  function firingsBetween(prev, snap) {
    if (!prev || !snap || !prev.guns || !snap.guns) return [];
    var before = {};
    prev.guns.forEach(function (g) {
      before[g.id] = g.fired;
    });
    var out = [];
    snap.guns.forEach(function (g) {
      if (!(g.id in before)) return;
      for (var n = before[g.id]; n < g.fired; n++) out.push({ gun: g.id, tick: snap.tick });
    });
    return out;
  }

  /** The figures of the flash, the plume and the recoil alive at time `t` (§4.2), in ship
   *  coordinates for the plume's origin and drifted in the air: {figures (ship coordinates,
   *  each `air`: not heeled with her), moving ({gun id: muzzle out} while a gun recoils or runs
   *  out), alive (whether anything is)}. `charges` gives each gun's powder in pounds (the
   *  graph's), `runs` the guns run out at a tick ({gun id: tick}). */
  function effects(graph, snapshot, firings, t, runs) {
    var hull = graph.hull;
    var byId = {};
    (graph.guns || []).forEach(function (g) {
      byId[g.id] = g;
    });
    var wind = snapshot && snapshot.wind ? snapshot.wind : {};
    var drift = mul(windVector(wind.apparent_angle || 0), wind.apparent_speed || 0);
    var figs = [], moving = {}, alive = false;
    (firings || []).forEach(function (f, n) {
      var gun = byId[f.gun];
      if (!gun || !gun.how) return;
      var age = t - f.tick;
      if (age < 0 || age > PLUME_LIFE_S) return;
      alive = true;
      var st = gunState(snapshot, gun.id);
      var m = gunMount(hull, gun, st);
      var outNow = muzzleOut(gun, "run out");
      var muzzle = gun.how === "pivot" ? add(m.at, mul(m.d, gun.length_m * (1 - TRUNNION_SHARE))) : add(m.at, mul(m.d, outNow));
      if (age < RECOIL_S && gun.how !== "pivot") {
        var k = age / RECOIL_S;
        moving[gun.id] = outNow + (muzzleOut(gun, "run in") - outNow) * k;
      }
      // another ship's round is served by the size of its smoke, and her guns with no charge
      var scale = f.smoke || Math.pow((gun.charge_lb || PLUME_CHARGE_LB) / PLUME_CHARGE_LB, 1 / 3);
      var ofIt = gun.name || "a gun";
      if (age < FLASH_S) {
        // a star at the muzzle, drawn facing the viewer (`projectEffects`)
        // the flash by the gun's bore, or by her muzzle's outside where no bore is served
        var fr = ((gun.bore_m || gun.muzzle_m / MUZZLE_CALIBRES) * FLASH_CALIBRES) / 2;
        var fc = add(muzzle, mul(m.d, fr * 0.6));
        figs.push({ kind: "effect", id: "flash." + n, cls: "flash", at: fc, radius: fr, star: true, words: "the flash of " + ofIt });
      }
      var grow = Math.min(age / PLUME_GROW_S, 1);
      var radius = PLUME_RADIUS_M * scale * (0.25 + 0.75 * grow) * (1 + PLUME_SPREAD * Math.max(age - PLUME_GROW_S, 0));
      var thrown = mul(m.d, THROW_M * scale * Math.sqrt(grow));
      var away = add(thrown, mul(drift, age)); // in the air from the muzzle as heeled
      var thin = 1 - age / PLUME_LIFE_S;
      figs.push({ kind: "effect", id: "plume." + n, cls: "plume", origin: muzzle, centre: away, radius: radius, opacity: Math.max(thin, 0) * 0.85, air: true, words: "the smoke of " + ofIt });
    });
    Object.keys(runs || {}).forEach(function (id) {
      var gun = byId[id];
      var age = t - runs[id];
      if (!gun || age < 0 || age >= RUN_OUT_S || moving[id] !== undefined) return;
      alive = true;
      var from = muzzleOut(gun, "run in"), to = muzzleOut(gun, "run out");
      moving[id] = from + (to - from) * (age / RUN_OUT_S);
    });
    return { figures: figs, moving: moving, alive: alive || Object.keys(moving).length > 0 };
  }

  /** Project the effects' figures (`effects`' own) for a view: the plume, in the air, is not
   *  heeled with her; each comes back with its depth for the two layers, behind her middle and
   *  before it. They are not in the frame (§6). */
  function projectEffects(figs, facing, heel) {
    var proj = makeProjector(facing, heel);
    var still = makeProjector(facing, 0);
    var mid = proj(v(0, 0, 0)).depth;
    return figs.map(function (f) {
      // smoke and flash are drawn facing the viewer: a disc (the plume, a little flattened) or a
      // star about the point's projection. The muzzle heels with her; the smoke from it is in
      // the air as it stands.
      var c, depth;
      if (f.air) {
        var base = heelPoint(f.origin, heel || 0);
        var air = add(base, f.centre);
        // smoke lies on the water, it does not sink into it: its foot held at the sea
        air = v(air[0], air[1], Math.max(air[2], f.radius * 0.8));
        c = still(air);
      } else c = proj(f.at);
      depth = c.depth;
      var pts = [];
      var n = f.star ? 10 : 16;
      for (var k = 0; k < n; k++) {
        var a = (2 * Math.PI * k) / n;
        var r = f.star && k % 2 ? f.radius * 0.4 : f.radius;
        pts.push({ x: c.x + Math.cos(a) * r, y: c.y + Math.sin(a) * r * (f.star ? 1 : 0.8) });
      }
      return { kind: f.kind, id: f.id, cls: f.cls, pts: pts, centre: { x: c.x, y: c.y }, depth: depth, behind: depth > mid, opacity: f.opacity, words: f.words };
    });
  }

  return {
    buildSkeleton: buildSkeleton,
    deckStand: deckStand,
    forecastleStand: forecastleStand,
    EYE_ABOVE_DECK_M: EYE_ABOVE_DECK_M,
    topOutline: topOutline,
    drawnSideAt: drawnSideAt,
    drawnRailAt: drawnRailAt,
    project: project,
    pathData: pathData,
    leewardFacing: leewardFacing,
    heelPoint: heelPoint,
    makeProjector: makeProjector,
    sheetDirection: sheetDirection,
    windVector: windVector,
    hullFigures: hullFigures,
    oarPoses: oarPoses,
    oarsDrawn: oarsDrawn,
    profileHull: profileHull,
    profileHullFigures: profileHullFigures,
    formHull: formHull,
    formHullFigures: formHullFigures,
    faceOut: faceOut,
    gooseWingCorners: gooseWingCorners,
    gooseWingOf: gooseWingOf,
    gooseWingTriangle: gooseWingTriangle,
    flattenPath: flattenPath,
    splitAtX: splitAtX,
    splitPathAtX: splitPathAtX,
    sortDepth: sortDepth,
    footSag: footSag,
    edgeControl: edgeControl,
    sortFigures: sortFigures,
    actionFigures: actionFigures,
    actionFrame: actionFrame,
    portCorners: portCorners,
    muzzleOut: muzzleOut,
    clockAt: clockAt,
    firingsBetween: firingsBetween,
    effects: effects,
    projectEffects: projectEffects,
    flagPlace: flagPlace,
    constants: {
      GAFF_PEAK_ANGLE: GAFF_PEAK_ANGLE,
      LOOSE_FOOT_HEIGHT_M: LOOSE_FOOT_HEIGHT_M,
      JIB_LUFF_FRACTION: JIB_LUFF_FRACTION,
      BELLY: BELLY,
      CLEW_SPREAD: CLEW_SPREAD,
      HEAD_SPREAD: HEAD_SPREAD,
      YARD_ON_CAP_M: YARD_ON_CAP_M,
      HOUSED_ABOVE_CAP_M: HOUSED_ABOVE_CAP_M,
      YARD_BEFORE_MAST_OF_BEAM: YARD_BEFORE_MAST_OF_BEAM,
      LUG_LEE_OF_MAST_OF_BEAM: LUG_LEE_OF_MAST_OF_BEAM,
      ON_DECK_M: ON_DECK_M,
      CUT_Z_M: CUT_Z_M,
      CUT_SHARE: CUT_SHARE,
      DECK_SHARE: DECK_SHARE,
      UNDERWATER_HEEL_DEG: UNDERWATER_HEEL_DEG,
      UNDERWATER: UNDERWATER,
      GALLERY_OUT_M: GALLERY_OUT_M,
      LIGHT_SHARE: LIGHT_SHARE,
      FIGURE_SHARE: FIGURE_SHARE,
      HEAD_SIDING_M: HEAD_SIDING_M,
      DECK_END_CLEAR_M: DECK_END_CLEAR_M,
      LID_OPEN_DEG: LID_OPEN_DEG,
      DECKS_SAID_SO: DECKS_SAID_SO,
      OUT_SHARE: OUT_SHARE,
      RECOIL_SHARE: RECOIL_SHARE,
      HOUSED_INBOARD_M: HOUSED_INBOARD_M,
      FLASH_S: FLASH_S,
      PLUME_GROW_S: PLUME_GROW_S,
      PLUME_LIFE_S: PLUME_LIFE_S,
      RECOIL_S: RECOIL_S,
      RUN_OUT_S: RUN_OUT_S,
      FLAG_DROOP_DEG: FLAG_DROOP_DEG,
    },
  };
});
