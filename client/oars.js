/* oars.js: the oars of a boat and the sweeps of a ship, and the one stroke they are pulled by (package
 * 135; the owner's V-g101: "do the sweeps move at all? If not, they should be animated for ships and
 * boats eventually"). Pure geometry, in the hull's own metres (x ahead, y to starboard, z up from her
 * water). It draws what is served (a boat's `oars`, a ship's `sweeps`: how many, whether they are out,
 * how many are manned, the stroke) and asks nothing of how she is pulled (freesail/physics/oars.py).
 *
 * The stroke: catch, pull, feather, return. It is where the game's clock says (`phaseAt`) and nothing
 * is kept of it from one picture to the next, so that a page, a page opened this moment and a model's
 * picture have the blades in one place; it goes faster as the clock does, as the wake and the roll
 * do. A sweep's is slower than an oar's, and both are slower at `easy all`. What is drawn is true:
 * - laid in: nothing (`served` gives null);
 * - pulled: those that are manned go together, both sides in one time; the rest lie level and still;
 * - lying on them, or nobody at them: all held out level, the blades flat, clear of the water;
 * - the blade goes into the water where the water is (`water`), as she heels and heaves and as the
 *   seaway passes under it, as far as an oar can be raised and lowered where it is shipped; and what
 *   is under the water is not drawn.
 *
 * - `placesOf(ship, kind, number)`: where each is shipped.
 * - `posesOf(ship, snapshot, t, water, ahead)`: each as it is at `t`, or [] with none out.
 * - `figuresOf(poses)`: for the plain view, a line for each and another for its blade.
 * - `drawnOf(poses, water)`: for the WebGL view, each a round loom and shaft and a flat blade, as
 *   `ShipGL`'s `laidStanding` lays a ship's standing rigging.
 * - `reachOf(poses)`: how far they reach, for the view's frame, which no stroke then moves.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.Oars = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  var DEG = Math.PI / 180;

  // The stroke and the things themselves, an oar's and a sweep's. All judgement: no source at hand gives
  // a stroke's time or a blade's size. Röding's sweeps of 30 to 45 feet on frigates and privateers
  // (docs/design/Report-Package90-Sweeps.md) bear the sweep's length out.
  var KINDS = {
    oar: {
      a_minute: 28, // full strokes a minute, at `give way`
      fore: 34 * DEG, aft: 30 * DEG, // how far the blade is carried before the beam and abaft it
      dip: 0.2, clear: 0.24, // the blade's end under the water in the pull and over it in the return
      within: 0.85, most: 1.05, without: 2.8, // the loom, of her half breadth there and at most; the rest, of the loom
      grip: 0.019, loom: 0.032, shaft: 0.024, // the radii of what the hands hold, the loom and the shaft
      blade: 0.3, wide: 0.15, thick: 0.02, // the blade's length, of what is outboard; its breadth and thickness
      raised: 14 * DEG, lowered: -34 * DEG, // the steepest it is held in its rowlock
      words: "an oar",
    },
    sweep: {
      a_minute: 16,
      fore: 20 * DEG, aft: 18 * DEG,
      dip: 0.45, clear: 0.45,
      within: 0.62, most: 3.2, without: 2.7,
      grip: 0.034, loom: 0.07, shaft: 0.05,
      blade: 0.3, wide: 0.26, thick: 0.035,
      raised: 10 * DEG, lowered: -32 * DEG,
      words: "a sweep",
    },
  };
  // the part of the stroke's time the blade is in the water, and how long it takes to go in and to come
  // out; then the blade is turned flat, and up again before the next catch; and where the stroke
  // stands at the clock's whole minutes, the middle of the pull
  var PULL = 0.44, WETTING = 0.07, FEATHER = [0.47, 0.57], SQUARE = [0.86, 0.95], AT_NOUGHT = 0.2;
  var EASY = 0.2; // the share of its pace a stroke would keep as it dies: `easy all`, half the stroke, goes at 0.6

  // where a sweep is worked: through a small port, its middle this far over the deck, as far as her own
  // sheet has the brig's (sills 0.42 m over the deck, ports 0.21 m high: pages-zaz4491.md, 5.7); or
  // over the rail of a hull with fewer gun ports than sweeps a side and a rail this low (the lugger)
  var PORT_OVER_DECK_M = 0.52, LOW_RAIL_M = 1.0, OVER_RAIL_M = 0.05, UNDER_RAIL_M = 0.2;
  // the port drawn round it while it is out; how far from her side it is drawn, over her painted strake
  var PORT_M = [0.3, 0.26], PROUD_M = 0.11;
  // ports are as good as evenly spaced while the widest gap is this many times the narrowest; where they
  // are not, the sweeps are spaced evenly along her, this far apart at most, over this share of her
  // length, and none nearer a gun port's edge than this, nor than this to the next
  var EVEN = 1.35, APART_M = 2.4, ALONG = 0.62, CLEAR_OF_PORT_M = 0.18, LEAST_APART_M = 0.6;
  // the plain view's lines go this far under, so that no gap shows at the water's edge
  var UNDER_M = 0.05;

  function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
  function mul(a, k) { return [a[0] * k, a[1] * k, a[2] * k]; }
  function lerp(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function unit(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return mul(a, 1 / l); }
  function held(x, lo, hi) { return Math.min(Math.max(x, lo), hi); }
  function eased(x, lo, hi) { var u = held((x - lo) / (hi - lo), 0, 1); return u * u * (3 - 2 * u); }

  /** What is served of them while they are out: {kind, number, manned, stroke}; null laid in or none. */
  function served(snapshot) {
    var s = snapshot || {}, kind = s.sweeps ? "sweep" : "oar", o = s.sweeps || s.oars;
    if (!o || !o.out || !(o.number > 0)) return null;
    return { kind: kind, number: o.number, manned: held(o.manned || 0, 0, o.number), stroke: o.stroke || 0 };
  }

  /** Whether any of them is being pulled. */
  function pulled(snapshot) {
    var o = served(snapshot);
    return !!o && o.manned > 0 && o.stroke > 0;
  }

  /** How many strokes a minute they are pulled at `stroke` (1 `give way`, 0.5 `easy all`). */
  function paceOf(kind, stroke) {
    return stroke > 0 ? KINDS[kind].a_minute * (EASY + (1 - EASY) * Math.min(stroke, 1)) : 0;
  }

  /** How far through the stroke they are at the game's clock `t`, in seconds: 0 the catch, up to 1, the
   *  next. `ahead`: a part of a stroke of her own, so that no two boats in sight pull in one time. */
  function phaseAt(t, kind, stroke, ahead) {
    var p = ((t || 0) * paceOf(kind, stroke)) / 60 + AT_NOUGHT + (ahead || 0);
    return p - Math.floor(p);
  }

  /** The stroke at `phase`: how far the blade is carried fore and aft (1 as far forward as it goes, -1 as
   *  far aft), how deep it is (1 in the pull, 0 in the return) and how flat it is turned (1 feathered). */
  function strokeAt(phase) {
    var pulls = phase < PULL, u = pulls ? phase / PULL : (phase - PULL) / (1 - PULL);
    var carried = Math.cos(Math.PI * u), half = WETTING / 2;
    return {
      swing: pulls ? carried : -carried,
      deep: phase > 0.75 ? eased(phase, 1 - half, 1 + half) : Math.min(eased(phase, -half, half), 1 - eased(phase, PULL - half, PULL + half)),
      flat: Math.min(eased(phase, FEATHER[0], FEATHER[1]), 1 - eased(phase, SQUARE[0], SQUARE[1])),
    };
  }

  /** Which of `number`, two and two along her, are manned with `manned` at them: the pairs nearest the
   *  middle of the row first, and an odd one to starboard (judgement). */
  function mannedOf(number, manned) {
    var mid = (Math.ceil(number / 2) - 1) / 2, order = [];
    for (var i = 0; i < number; i++) order.push(i);
    order.sort(function (a, b) {
      return Math.abs(Math.floor(a / 2) - mid) - Math.abs(Math.floor(b / 2) - mid) || a - b;
    });
    var at = [];
    order.forEach(function (i, k) { at[i] = k < manned; });
    return at;
  }

  /** Where a ship's sweeps stand along her, `n` a side, aft to fore: between her gun ports, one to a
   *  gap, the gaps nearest amidships ("one between each port in midships", Steel 1805) and one abaft the
   *  aftermost port where she is a gap short; or, her ports unevenly spaced or too few, evenly along her
   *  and clear of them. */
  function alongOf(ship, n) {
    var ports = (ship.ports || []).slice().sort(function (a, b) { return a - b; }), gaps = [], i;
    for (i = 1; i < ports.length; i++) gaps.push({ x: (ports[i - 1] + ports[i]) / 2, wide: ports[i] - ports[i - 1] });
    if (gaps.length && gaps.length === n - 1) gaps.unshift({ x: ports[0] - gaps[0].wide / 2, wide: gaps[0].wide });
    var best = null;
    for (i = 0; i + n <= gaps.length; i++) {
      var row = gaps.slice(i, i + n), wide = row.map(function (g) { return g.wide; });
      if (Math.max.apply(null, wide) > EVEN * Math.min.apply(null, wide)) continue;
      var off = Math.abs(row.reduce(function (s, g) { return s + g.x / n; }, 0));
      if (!best || off < best.off - 1e-9) best = { off: off, xs: row.map(function (g) { return g.x; }) };
    }
    if (best) return best.xs;
    var apart = n > 1 ? Math.min(APART_M, (ALONG * ship.length) / (n - 1)) : 0, clear = (ship.portWide || 0) / 2 + CLEAR_OF_PORT_M, out = [];
    for (i = 0; i < n; i++) {
      var x = (i - (n - 1) / 2) * apart;
      if (i) x = Math.max(x, out[i - 1] + LEAST_APART_M);
      ports.forEach(function (p) {
        if (Math.abs(x - p) < clear) x = x < p && (!i || p - clear > out[i - 1] + LEAST_APART_M) ? p - clear : p + clear;
      });
      out.push(x);
    }
    return out;
  }

  /** Where each of them is shipped, two and two, the foremost first, starboard and then larboard, as a
   *  boat's thwarts are: [{x, y, z (the rowlock, or the middle of the sweep's port), side, port (the height
   *  of a port to draw round it), within, without (its lengths inboard and outboard of there)}]. `ship`:
   *  {length, side(x, z) her half breadth, rail(x) {z, hb}, deck(x), ports, portWide, oarAt(i, n)}. */
  function placesOf(ship, kind, number) {
    var K = KINDS[kind], out = [], xs = kind === "sweep" ? alongOf(ship, Math.ceil(number / 2)).reverse() : null;
    for (var i = 0; i < number; i++) {
      var x = xs ? xs[Math.floor(i / 2)] : ship.oarAt(i, number), side = i % 2 ? -1 : 1, rail = ship.rail(x), z = rail.z + OVER_RAIL_M, hb = rail.hb, port = false;
      if (xs) {
        var deck = ship.deck(x), low = (ship.ports || []).length < xs.length && rail.z - deck <= LOW_RAIL_M;
        if (!low) {
          z = Math.min(deck + PORT_OVER_DECK_M, rail.z - UNDER_RAIL_M);
          hb = ship.side(x, z);
          port = true;
        }
      }
      var within = Math.min(K.within * hb, K.most);
      out.push({ x: x, y: side * hb, z: z, side: side, port: port, within: within, without: within * K.without });
    }
    return out;
  }

  // the water with no sea on it, her heel as served
  function flat(snapshot) {
    return { heel: (snapshot && snapshot.ship && snapshot.ship.heel) || 0, lift: 0, height: null };
  }

  /** How high the point `p` of hers stands over the water's own level as she lies in `water`. */
  function highOf(p, water) {
    return -p[1] * Math.sin(water.heel) + p[2] * Math.cos(water.heel) + water.lift;
  }

  /** The water's height at the point `p` of hers. */
  function waterAt(p, water) {
    return water.height ? water.height(p[0], p[1] * Math.cos(water.heel) + p[2] * Math.sin(water.heel)) : 0;
  }

  /** Each of them as it is at the game's clock `t`. `water`: {heel (hers as drawn, her roll in it), lift
   *  (her heave), height(x, y) (the water's over its own level, at a point as she lies upright), or null}.
   *  Each {kind, i, side, state ("pulling", "lying_on", "unmanned"), pivot, hand, root, tip, broad (the way
   *  the blade is wide), thin, water (its height at the blade), place}. */
  function posesOf(ship, snapshot, t, water, ahead) {
    var o = served(snapshot);
    if (!o) return [];
    water = water || flat(snapshot);
    var K = KINDS[o.kind], places = ship.placesOf(o.kind, o.number), at = mannedOf(o.number, o.manned), phase = phaseAt(t, o.kind, o.stroke, ahead), s = strokeAt(phase);
    return places.map(function (p, i) {
      var pulls = at[i] && o.stroke > 0, pivot = [p.x, p.y, p.z], L = p.without;
      var swing = !pulls ? 0 : s.swing > 0 ? s.swing * K.fore : s.swing * K.aft, flatness = pulls ? s.flat : 1;
      // the water where the blade comes to, by the oar as it would lie a little under the level
      var wet = waterAt(add(pivot, [L * Math.sin(swing), p.side * L * Math.cos(swing), -0.15 * L]), water), high = highOf(pivot, water);
      // the height its end is to have: in the water or over it in the stroke; held out, as high as its
      // rowlock, and clear of the water
      var to = pulls ? wet + K.clear - (K.clear + K.dip) * s.deep : Math.max(high, wet + K.clear);
      // and the angle from her own level that gives it so, as she is heeled
      var a = Math.cos(water.heel), b = p.side * Math.cos(swing) * Math.sin(water.heel);
      var rise = Math.atan2(b, a) + Math.asin(held((to - high) / (L * Math.hypot(a, b)), -1, 1));
      rise = held(rise, K.lowered, K.raised);
      var d = [Math.cos(rise) * Math.sin(swing), p.side * Math.cos(rise) * Math.cos(swing), Math.sin(rise)];
      var across = unit(cross(d, [0, 0, 1])), up = cross(across, d), f = (flatness * Math.PI) / 2;
      return {
        kind: o.kind, i: i, side: p.side, place: p, phase: pulls ? phase : null,
        state: pulls ? "pulling" : at[i] ? "lying_on" : "unmanned",
        pivot: pivot, hand: add(pivot, mul(d, -p.within)), root: add(pivot, mul(d, L * (1 - K.blade))), tip: add(pivot, mul(d, L)),
        broad: add(mul(up, Math.cos(f)), mul(across, Math.sin(f))), thin: add(mul(up, -Math.sin(f)), mul(across, Math.cos(f))),
        water: wet,
      };
    });
  }

  /** The part of a line `a` to `b` that is over the water's height `wet`, as [a, b]; null with none. */
  function dryOf(a, b, wet, water) {
    var ha = highOf(a, water) - wet, hb = highOf(b, water) - wet;
    if (ha <= 0 && hb <= 0) return null;
    if (ha >= 0 && hb >= 0) return [a, b];
    var at = lerp(a, b, ha / (ha - hb));
    return ha > 0 ? [a, at] : [at, b];
  }

  /** The part of a convex face that is over the water's height `wet`; null with none. */
  function dryFace(pts, wet, water) {
    var out = [];
    pts.forEach(function (p, i) {
      var q = pts[(i + 1) % pts.length], hp = highOf(p, water) - wet, hq = highOf(q, water) - wet;
      if (hp >= 0) out.push(p);
      if ((hp > 0 && hq < 0) || (hp < 0 && hq > 0)) out.push(lerp(p, q, hp / (hp - hq)));
    });
    return out.length > 2 ? out : null;
  }

  function sayOf(pose) {
    return KINDS[pose.kind].words + { pulling: ", pulling", lying_on: ", the men lying on it", unmanned: ", out and nobody at it" }[pose.state];
  }

  /** The plain view's: a line for each from its hand to its end, and its blade a broader one, both let go
   *  a little under the water (the WebGL view draws them whole, and not these: `undrawn`). */
  function figuresOf(poses, snapshot) {
    var figs = [], water = flat(snapshot);
    poses.forEach(function (p) {
      [["", p.hand], ["_blade", p.root]].forEach(function (k) {
        var pts = dryOf(k[1], p.tip, p.water - UNDER_M, water);
        if (pts) figs.push({ kind: "spar", id: p.kind + "." + (p.i + 1) + (k[0] ? ".blade" : ""), cls: p.kind + k[0], state: p.state, side: p.side > 0 ? "starboard" : "larboard", pts: pts, busy: false, undrawn: true });
      });
    });
    return figs;
  }

  /** How far they reach wherever they are in the stroke: points for the view's frame. */
  function reachOf(poses) {
    var out = [];
    poses.forEach(function (p) {
      var q = p.place, K = KINDS[p.kind], L = q.without;
      [[K.fore, -1], [-K.aft, -1], [0, 1]].forEach(function (w) {
        out.push([q.x + L * Math.sin(w[0]), q.y + q.side * L, q.z + (w[1] > 0 ? L * Math.sin(K.raised) : -q.z)]);
      });
    });
    return out;
  }

  /** The WebGL view's: {key, faces, ropes}, as `ShipGL`'s `laidStanding` takes a ship's rigging. `key`
   *  says where they all are, so that their shadows are drawn anew only when one has moved. */
  function drawnOf(poses, snapshot, water, sideAt) {
    if (!poses.length) return null;
    water = water || flat(snapshot);
    var faces = [], ropes = [];
    poses.forEach(function (p) {
      var K = KINDS[p.kind], what = sayOf(p), q = p.place, neck = lerp(p.root, p.tip, 0.28);
      [[p.hand, lerp(p.hand, p.pivot, 0.35), K.grip], [lerp(p.hand, p.pivot, 0.35), lerp(p.pivot, p.root, 0.12), K.loom], [lerp(p.pivot, p.root, 0.12), lerp(p.root, p.tip, 0.1), K.shaft]].forEach(function (r) {
        var pts = dryOf(r[0], r[1], p.water, water);
        if (pts) ropes.push({ a: pts[0], b: pts[1], r: r[2], cls: "oar", what: what });
      });
      // the blade: broadening from the shaft to its whole breadth, and on to its square end
      function ring(at, wide) {
        var w = mul(p.broad, wide / 2), t = mul(p.thin, K.thick / 2), nw = mul(w, -1), nt = mul(t, -1);
        return [add(at, add(w, t)), add(at, add(nw, t)), add(at, add(nw, nt)), add(at, add(w, nt))];
      }
      var rings = [ring(p.root, 2 * K.shaft), ring(neck, K.wide), ring(p.tip, K.wide)], ways = [p.thin, mul(p.broad, -1), mul(p.thin, -1), p.broad];
      function face(pts, n) {
        pts = dryFace(pts, p.water, water);
        if (pts) faces.push({ pts: pts, n: n, cls: "oar", what: what });
      }
      for (var k = 0; k < 2; k++) {
        for (var j = 0; j < 4; j++) face([rings[k][j], rings[k][(j + 1) % 4], rings[k + 1][(j + 1) % 4], rings[k + 1][j]], ways[j]);
      }
      face(rings[2], unit(add(p.tip, mul(p.root, -1))));
      if (!q.port) return;
      // her sweep port, open while the sweep is out through it
      var x = PORT_M[0] / 2, z = PORT_M[1] / 2;
      faces.push({
        pts: [[-x, -z], [x, -z], [x, z], [-x, z]].map(function (c) { return [q.x + c[0], q.side * (sideAt(q.x + c[0], q.z + c[1]) + PROUD_M), q.z + c[1]]; }),
        n: [0, q.side, 0], cls: "sweep_port", what: "a sweep port, open",
      });
    });
    return {
      key: poses.map(function (p) { return p.tip.concat(p.broad[2]).map(function (c) { return Math.round(c * 100); }).join("/"); }).join(),
      faces: faces,
      ropes: ropes,
    };
  }

  return {
    KINDS: KINDS,
    served: served,
    pulled: pulled,
    paceOf: paceOf,
    phaseAt: phaseAt,
    strokeAt: strokeAt,
    mannedOf: mannedOf,
    alongOf: alongOf,
    placesOf: placesOf,
    posesOf: posesOf,
    figuresOf: figuresOf,
    reachOf: reachOf,
    drawnOf: drawnOf,
    highOf: highOf,
    constants: { PULL: PULL, AT_NOUGHT: AT_NOUGHT, PORT_OVER_DECK_M: PORT_OVER_DECK_M },
  };
});
