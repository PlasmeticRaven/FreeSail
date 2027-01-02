/* galleries.js: a ship's quarter galleries, for the WebGL view alone (package 135; the owner's asking of
 * 2 January 2027, and V-g106: part of what every ship that has them is to be drawn with).
 *
 * As they are seen from outside and built from within, both from one shape. What it is made from is the
 * ship's own: each tier's ends and heights (`galleries_m`), the line of her stern (`stern_m`), her
 * sheer (`rail_m`), her drawn side; and, where her file has them (`quarters_m`, or the cabin's own
 * `gallery_lights` and `gallery_foot`), each tier's lights, the foot of the finishing, and whether her
 * sheet shows the rails that go with them. The proportions between are the frigate's draught, ZAZ2587
 * (Greenwich), read for shape, and for what stands out from her side the *Aigle*'s stern, ZAZ2596
 * (judgement on both). No carving.
 *
 * Of more than one tier each has its lights and its rails and stands over the one below, no farther
 * forward than that one's fore end as it leans; the roof is the highest's, the finishing the lowest's, and
 * the quarter piece is one for them all. A tier with no room behind it that a person can be in has its
 * windows blind, and so has such a band of her stern's.
 *
 * - **The lights lean aft** as her stern does, and every rail of it rises aft with her sheer.
 * - **Its after end is the stern's own quarter piece,** which runs up into the taffrail's corner and down
 *   to the counter, flush with her stern. There is no wall of its own there.
 * - **Its fore end comes round** into her side by a quarter-piece.
 * - **Its roof falls in** to her side by a curve; **under it** the finishing comes down in three tiers,
 *   each smaller than the last and with its moulding, to a drop.
 *
 * A place on its face is told by (u, v): `v`, the height of it at the middle of the lights, whence the
 * rails rise aft; `u`, how far along her it is at the middle height, whence the lights lean. So a light
 * is a rectangle in them, and a rail is one `v`.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("./projection.js"));
  else root.Galleries = factory(root.Projection);
})(typeof self !== "undefined" ? self : this, function (Projection) {
  "use strict";
  // how far it stands out from her side at its widest, for her half breadth there (the frigate's 0.72 m),
  // how much of that where it meets the stern, and how much less at its top than at its foot
  var PROUD = 0.183, AT_STERN = 0.7, LEANS_IN = 0.1;
  // how much wider her side may be at a rail's foot than at its top before the rail stands out by it
  var STEEP_M = 0.012;
  // and how far it may swell past a rail's straight run
  var SWELL_M = 0.015;
  // and how far a window in her quarter piece may stand clear of her stern
  var PROUD_MOST_M = 0.1;
  // what her side may be hollow by before the gallery spans it
  var HOLLOW_M = 0.1;
  // the rise of its rails for the rise of her sheer there, which is never made steeper than this, nor
  // her own rail's where that is
  var RISES = 1.65, STEEPEST = 0.1;
  // from the last light to the fore quarter-piece, and how far that is proud of the face; its edge, as an
  // S: by the share of the tier's height, how far forward of its line (m)
  var PIER_M = 0.07, FORE_OUT_M = 0.03, SCROLL = [[0, -0.02], [0.1, 0.06], [0.35, -0.01], [0.55, -0.08], [0.75, -0.13], [1, -0.08]];
  // a rail's height and how far it stands out; the roof's height; the thickness of it all to the lining
  var RAIL_M = 0.1, RAIL_OUT_M = 0.06, ROOF_M = 0.36, THICK_M = 0.07;
  // the quarter piece: its breadth along her, how far it is proud of the face, how high over the top
  // rail it comes in to her side
  var PIECE_M = 0.27, PIECE_OUT_M = 0.035, COMES_IN_M = 0.8;
  // the finishing under it, tier by tier: where each ends below the base rail (1, the foot's drop), how
  // far forward of its after end and aft of its fore end it begins and ends there (of the gallery's
  // length; the first follows the stern), and what it still stands out by (of all it does)
  var TIERS = [[0.43, 0, 0.08, 0.6], [0.71, 0.54, 0.15, 0.36], [0.83, 0.58, 0.18, 0.2]], MOULD_M = 0.07, DROP_M = 0.085;

  function at(points, x) {
    if (x <= points[0][0]) return points[0][1];
    for (var i = 1; i < points.length; i++) {
      var p = points[i - 1], q = points[i];
      if (x <= q[0]) return p[1] + ((q[1] - p[1]) * (x - p[0])) / (q[0] - p[0] || 1);
    }
    return points[points.length - 1][1];
  }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function cm(v) { return Math.round(v * 100) / 100; }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function unit(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }

  /** The line of her stern, by height: [z, x] each. */
  function sternLine(P) {
    return P.stern_m.map(function (p) { return [p[1], p[0]]; }).filter(function (p, i, all) { return !i || p[0] > all[i - 1][0]; });
  }

  /** The shape of the tier `tier` ([after end, fore end, low, high]) of the hull `hull`. `lights`: [after
   *  end, fore end, the foot aft, the foot forward, the top, how many]; `foot`, the finishing's; `feet`,
   *  whether her rails rise as the lights' feet do, which are then her own sheet's. */
  function shape(hull, tier, lights, foot, feet) {
    var P = hull.profile, side = Projection.drawnSideAt(hull), proud;
    var line = sternLine(P);
    var stern = function (z) { return at(line, z); };
    var sheer = (at(P.rail_m, tier[1] - 0.5) - at(P.rail_m, tier[0] + 1)) / (tier[1] - tier[0] - 1.5); // less than nothing: it rises aft
    // or her decks' before it, where her own rail runs level there, as round a poop
    Object.keys(P.decks_m || {}).forEach(function (w) {
      var D = P.decks_m[w], a = tier[1] + 0.5, b = a + 5;
      if (D[0][0] <= a && D[D.length - 1][0] >= b) sheer = Math.min(sheer, (at(D, b) - at(D, a)) / 5);
    });
    var R = Math.max(RISES * sheer, Math.min(sheer, -STEEPEST)), top = lights[4], sill = (lights[2] + lights[3]) / 2, zm = (top + sill) / 2;
    if (feet && lights[2] > lights[3]) R = (lights[3] - lights[2]) / (lights[1] - lights[0]);
    // her stern's rake over the lights, from above the knuckle that may be at their foot
    var k = (stern(lerp(sill, top, 0.3)) - stern(lerp(sill, top, 1.7))) / (1.4 * (top - sill));
    var half = (k * (top - sill)) / 2, u0 = lights[0] + half, u1 = lights[1] - half, um = (u0 + u1) / 2;
    // (x, z) of (u, v), and back
    var z = function (u, v) { return v + R * (u - um); }, x = function (u, v) { return u - k * (z(u, v) - zm); };
    var Q = { rake: k, rise: R, x: x, z: z, u: function (x, z) { return x + k * (z - zm); }, v: function (x, zz) { return zz - R * (x + k * (zz - zm) - um); } };
    Q.high = function (X, v) { return (v + R * (X - k * zm - um)) / (1 - R * k); }; // the height of the line `v` at X along her
    Q.stern = stern;
    Q.middle = zm;
    Q.corner = function (v) { var X = stern(v); X = stern(Q.high(X, v)); return [X, Q.high(X, v)]; }; // where the line `v` meets her stern
    Q.knuckles = line.map(function (p) { return p[0]; });
    Q.crown = line[line.length - 1][0]; // her taffrail's top
    // where her counters end: the knuckles her stern turns most at, under the gallery's lights
    Q.counters = line.slice(1, -1).map(function (p, i) {
      var a = line[i], b = line[i + 2];
      return [Math.abs(Math.atan2(p[1] - a[1], p[0] - a[0]) - Math.atan2(b[1] - p[1], b[0] - p[0])), p[0]];
    }).filter(function (q) { return q[1] > foot && q[1] < lights[3] - 0.15 && q[0] > 0.35; }).map(function (q) { return q[1]; });
    // her side there, and where it is drawn hollow abreast of the gallery the line across the hollow
    Q.side = function (x, z) {
      var aft = stern(z) + 0.1, fore = tier[1] + 0.3, y = side(Math.max(x, aft), z);
      if (x >= fore || fore <= aft) return y;
      return Math.max(y, lerp(side(aft, z), side(fore, z), (Math.max(x, aft) - aft) / (fore - aft)) - HOLLOW_M);
    };
    Q.base = sill - 0.09; // the base rail's top, close under the lights; and the top rail's
    Q.top = tier[3];
    Q.foot = foot;
    Q.aft = stern(zm) + 0.1;
    Q.proud = proud = cm(PROUD * Q.side(um, Q.base));
    Q.fore = tier[1] + k * (Q.base - RAIL_M - zm);
    // where the fore end begins to come round, and where it is in; with the lights right up to it, no
    // farther than leaves it room to
    Q.round = Math.min(u1 + PIER_M, Q.fore - 0.1);
    Q.lights = [];
    for (var i = 0, bay = (u1 - u0) / lights[5]; i < lights[5]; i++) {
      // from one end of the lights to the other, and a pier between each and the next
      var wide = bay * 0.79, step = (u1 - u0 - wide) / Math.max(1, lights[5] - 1);
      Q.lights.push([u0 + step * i, u0 + step * i + wide, sill, top]);
    }
    // what it stands out by at (u, v) of its face: most from the middle on, and nothing at the fore end
    Q.edge = function (v) { return Q.fore + at(SCROLL, (v - Q.base) / (Q.top - Q.base)); };
    Q.out = function (u, v, flush) {
      var fore = Q.edge(v), t = Math.min(1, Math.max(0, (u - Q.aft) / ((Q.round - Q.aft) * 0.62))), s = (u - Q.round) / (fore - Q.round);
      var along = AT_STERN + (1 - AT_STERN) * Math.sin((Math.PI / 2) * t);
      if (s > 0) along *= Math.sqrt(Math.max(0, 1 - s * s));
      return proud * along * (1 - (LEANS_IN * (v - Q.base)) / (Q.top - Q.base)) + (s > 0 && !flush ? FORE_OUT_M * (1 - 2 * s) : 0);
    };
    /** The place on its face at (u, v) on the side `sign`, `inset` within it. */
    Q.point = function (sign, u, v, inset) {
      var X = x(u, v), Z = z(u, v);
      return [X, sign * (Q.side(X, Z) + Q.out(u, v) - (inset || 0)), Z];
    };
    /** Its half breadth, to its outer face, at a place `X` along her at the height `Z`: no less than
     *  her side's. */
    Q.face = function (X, Z) {
      var v = Math.min(Q.top, Math.max(Q.base, Q.v(X, Z)));
      return Q.side(X, Z) + Q.out(Q.u(X, Z), v);
    };
    Q.most = Math.max.apply(null, [0.3, 0.5, 0.7, 0.9].map(function (t) { var u = lerp(Q.aft, Q.round, t); return Math.abs(Q.point(1, u, Q.base)[1]); }));
    Q.ends = [stern(Q.base), tier[1]];
    /** The finishing's outline at `t` of its tier `n` (0, its top; 1, its moulding): {x: its ends, out,
     *  aft: what of `out` its after end has, round: how much of it comes round forward, v}. */
    Q.ring = function (n, t) {
      var long = Q.ends[1] - Q.ends[0], high = Q.base - RAIL_M - foot, T = TIERS[n], A = n ? TIERS[n - 1] : [0, 0, 0.0, 1];
      var v = Q.base - RAIL_M - high * lerp(A[0], T[0], t);
      // under each moulding the next tier begins a little within it
      var into = n ? 0.93 : 1, hang = Math.pow(t, n ? 1 : 1.25);
      var fore = lerp(Q.ends[1] - 0.14 - long * A[2], Q.ends[1] - 0.14 - long * T[2], hang), aft0 = n > 1 ? Q.ends[0] + long * A[1] : null;
      var follow = stern(Q.high(Q.ends[0] + 0.5, v) + 0.06) + 0.1;
      var aft = n === 0 ? follow : lerp(n > 1 ? aft0 : Math.max(follow, Q.ends[0] + long * 0.2), Q.ends[0] + long * T[1], hang);
      return { x: [aft, fore], out: proud * lerp(A[3] * into, T[3], hang), aft: n ? 0 : lerp(AT_STERN, 0.62, hang), round: n ? 0.34 : lerp(0.13, 0.24, hang), v: v };
    };
    /** A place on the outline `r` at `s` of its length, from aft. */
    Q.on = function (sign, r, s, inset) {
      var X = lerp(r.x[0], r.x[1], s), Z = Q.high(X, r.v), f = (s - 1 + r.round) / r.round, a = 1 - s / 0.42;
      var out = a > 0 ? (r.aft ? lerp(1, r.aft, 1 - Math.cos((Math.PI / 2) * a)) : Math.sqrt(1 - a * a)) : 1;
      if (f > 0) out *= Math.sqrt(Math.max(0, 1 - f * f));
      return [X, sign * (Q.side(X, Z) + r.out * out - (inset || 0)), Z];
    };
    return Q;
  }

  // what a tier whose lights her file does not give has them by, for the frigate's: how far the first is
  // from the stern and the last from the fore end (of the tier's length), a light's bay, and how her
  // stern's lights stand to them
  var FIRST = 0.295, LAST = 0.127, BAY_M = 0.84, UNDER_M = 0.12, SHORT_M = 0.1;
  // the finishing's height for its tier's, and her counters' share of the height to the taffrail that the
  // quarter piece has to come in by
  var HANGS = 0.876, LEFT = 0.75;
  var KEPT = typeof WeakMap === "function" ? new WeakMap() : null; // once a hull

  /** Her tiers, the lowest first, each a `shape` with its `index`, the tier `above` it, and `band`, which
   *  of her stern's rows of lights is at its height (-1, none). None for a ship with no gallery. */
  function tiers(hull) {
    var P = hull.profile, form = P && P.form && P.form.stern, list = form && form.galleries_m;
    if (!list || !list.length || !P.stern_m || !P.rail_m) return [];
    var kept = KEPT && KEPT.get(hull);
    if (kept) return kept;
    var said = hull.quarters_m || {}, cabin = hull.cabin_m || {}, bands = form.lights_m || [], out = [];
    list.slice().sort(function (a, b) { return a[2] - b[2]; }).forEach(function (tier, i) {
      var band = -1, below = out[i - 1];
      bands.forEach(function (b, k) { if ((b[0] + b[1]) / 2 > tier[2] && (b[0] + b[1]) / 2 < tier[3] + 0.2) band = k; });
      var hers = cabin.gallery_lights, lights = (said.lights || [])[i] || (hers && hers[4] > tier[2] && hers[4] < tier[3] + 0.1 ? hers : null);
      var fore = tier[1], sill = band < 0 ? lerp(tier[2], tier[3], 0.28) : bands[band][0] - UNDER_M, top = band < 0 ? tier[3] - 0.09 : bands[band][1] - SHORT_M;
      // over the one below it goes on as that one leans, and no farther forward
      if (below) fore = Math.min(fore, cm(below.fore - below.rake * (sill - 0.09 - below.middle)));
      if (!lights) {
        var long = fore - tier[0], x0 = at(sternLine(P), top) + FIRST * long, x1 = fore - LAST * long;
        lights = [x0, x1, sill, sill, top, Math.max(1, Math.round((x1 - x0) / BAY_M))];
      }
      var high = Math.max(tier[3], lights[4] + 0.09), foot = i ? null : (said.foot || cabin.gallery_foot || [])[0];
      var base = (lights[2] + lights[3]) / 2 - 0.09;
      if (foot === undefined) foot = base - RAIL_M - HANGS * (high - base);
      // a tier over another has no finishing, and what a room within it has for a floor (`ring` 0, at its
      // foot) is between the top of the one below and its own lights, where the deck comes out to it
      if (below) foot = base - RAIL_M - (base - RAIL_M - lerp(below.top + 0.05, base, 0.4)) / TIERS[0][0];
      var Q = shape(hull, [tier[0], fore, tier[2], high], lights, foot, !!(said.lights || [])[i]);
      if (below) Q.foot = null; // no finishing of its own
      Q.index = i;
      Q.band = band;
      Q.above = null;
      if (below) below.above = Q;
      out.push(Q);
    });
    if (KEPT) KEPT.set(hull, out);
    return out;
  }

  /** The faces between two lines of places, one over the other, each turned out of her. */
  function strip(faces, sign, over, under, cls, what, skip) {
    for (var i = 1; i < over.length; i++) {
      if (skip && skip(i)) continue;
      var a = over[i - 1], b = over[i], c = under[i], d = under[i - 1], n = cross(sub(b, d), sub(c, a)); // by its diagonals
      if (Math.hypot(n[0], n[1], n[2]) < 1e-7) continue;
      n = unit(n);
      faces.push({ pts: [a, b, c, d], n: [n[0] * sign, n[1] * sign, n[2] * sign], cls: cls, what: what });
    }
  }

  /** A moulding along the line `line` of places on a face, its top at them: `deep` and `out` of it. */
  function moulding(faces, sign, line, deep, out, what) {
    var away = line.map(function (p, i) {
      var a = line[Math.max(0, i - 1)], b = line[Math.min(line.length - 1, i + 1)], d = [b[0] - a[0], b[1] - a[1]], l = Math.hypot(d[0], d[1]) || 1;
      return [(-sign * d[1]) / l, (sign * d[0]) / l];
    });
    var at = function (o, down) { return line.map(function (p, i) { return [p[0] + away[i][0] * o, p[1] + away[i][1] * o, p[2] - down]; }); };
    // a fillet over a hollow, so that the light finds two edges in it
    var rows = [at(-0.04, 0), at(out, 0), at(out, deep * 0.45), at(out * 0.45, deep), at(-0.04, deep)];
    for (var i = 1; i < rows.length; i++) strip(faces, sign, rows[i - 1], rows[i], "moulding", what);
  }

  function ends(a, b, piece) {
    var n = Math.max(1, Math.ceil((b - a) / piece - 1e-6)), out = [];
    for (var i = 0; i < n; i++) out.push(lerp(a, b, i / n));
    return out;
  }

  /** What of the tier `Q` (`shape`) is seen from outside on the side `sign`, with its lights left open. */
  function outside(faces, Q, sign, what) {
    var cuts = [Q.aft].concat([].concat.apply([], Q.lights.map(function (w) { return [w[0], w[1]]; })), [Q.round]), us = [], i;
    for (i = 1; i < cuts.length; i++) us = us.concat(ends(cuts[i - 1], cuts[i], 0.3));
    var straight = us.push(Q.round); // and then round, as shares of the way to its edge, which is no straight line
    for (i = 0; i <= 8; i++) us.push([Math.sin((Math.PI / 2) * (i / 8)) + 1e-4]);
    var along = function (i, v) { return i < straight ? us[i] : lerp(Q.round, Q.edge(v), us[i][0]); };
    var row = function (v) { return us.map(function (u, i) { return Q.point(sign, along(i, v), v); }); };
    var inLight = function (i) { var m = (us[i] + us[i - 1]) / 2; return i < straight && Q.lights.some(function (w) { return m > w[0] && m < w[1]; }); };
    var sill = Q.lights[0][2], top = Q.lights[0][3], under = Q.base - RAIL_M, levels = [Q.top, top, lerp(sill, top, 0.8), lerp(sill, top, 0.6), lerp(sill, top, 0.4), lerp(sill, top, 0.2), sill, under];
    for (i = 1; i < levels.length; i++) strip(faces, sign, row(levels[i - 1]), row(levels[i]), "gallery", what, i > 1 && i < levels.length - 1 ? inLight : null);
    // its rails, as far aft as a rail across her stern would stand
    [Q.top, Q.base].forEach(function (v) { moulding(faces, sign, [Q.point(sign, Q.u(Q.corner(v)[0] - RAIL_OUT_M, Q.corner(v)[1]), v)].concat(row(v)), RAIL_M, RAIL_OUT_M, what); });
    if (Q.above) {
      // up to the tier over it
      strip(faces, sign, across(Q.above, sign, Q.above.base - RAIL_M), across(Q, sign, Q.top), "gallery", what);
      if (Q.index) return;
    }
    // the roof: a quarter round from the top rail in to her side
    var roof = function (a) {
      return us.map(function (u, i) {
        var v = Q.top + ROOF_M * Math.sin(a), w = along(i, Q.top), X = Q.x(w, v), Z = Q.z(w, v);
        return [X, sign * (Q.side(X, Z) - 0.04 + (Q.out(w, Q.top, true) + 0.04) * Math.cos(a)), Z];
      });
    };
    for (i = 1; i <= 6 && !Q.above; i++) strip(faces, sign, roof((Math.PI / 12) * i), roof((Math.PI / 12) * (i - 1)), "gallery", what);
    if (Q.index) return;
    // the finishing under it, tier by tier, each with its moulding
    var ss = ends(0, 0.42, 0.06).concat(ends(0.42, 0.66, 0.12), [0, 1, 2, 3, 4, 5, 6, 7, 8].map(function (j) { return lerp(0.66, 1, Math.sin((Math.PI / 2) * (j / 8))); }));
    // the first from the gallery's own line, a little within it
    var line = us.map(function (u, i) { return Q.point(sign, along(i, under), under, 0.02); });
    TIERS.forEach(function (T, n) {
      var by = n ? ss : line.map(function (p) { return (p[0] - line[0][0]) / (line[line.length - 1][0] - line[0][0]); }), parts = n ? 2 : 4;
      var ring = function (t) { var r = Q.ring(n, t); return n || t ? by.map(function (s) { return Q.on(sign, r, s); }) : line; };
      for (var j = 1; j <= parts; j++) strip(faces, sign, ring((j - 1) / parts), ring(j / parts), "finishing", what);
      var end = ring(1), her = end.map(function (p) { return [p[0], sign * (Q.side(p[0], p[2]) - 0.05), p[2]]; });
      if (n < TIERS.length - 1) moulding(faces, sign, end, MOULD_M, RAIL_OUT_M * 0.8, what);
      strip(faces, sign, end.map(function (p) { return [p[0], p[1], p[2] - (n < TIERS.length - 1 ? MOULD_M * 0.9 : 0)]; }), her, "finishing", what);
    });
    drop(faces, Q, sign, what);
  }

  /** A line of places round the whole of a tier at the height `v`, the same number for every tier. */
  function across(Q, sign, v) {
    var out = [], i;
    for (i = 0; i < 14; i++) out.push(Q.point(sign, lerp(Q.aft, Q.round, i / 13), v));
    for (i = 1; i <= 8; i++) out.push(Q.point(sign, lerp(Q.round, Q.edge(v), Math.sin((Math.PI / 2) * (i / 8))), v));
    return out;
  }

  /** A light `w` of a gallery: a place on its glass, `inset` within the gallery's face, and the way it
   *  looks out. */
  function lightOf(Q, sign, w, inset) {
    var place = function (u, v) { return Q.point(sign, u, v, inset); };
    var a = sub(place(w[1], w[3]), place(w[0], w[2])), b = sub(place(w[0], w[3]), place(w[1], w[2])), n = cross(a, b);
    return { place: place, n: unit([-sign * n[0], -sign * n[1], -sign * n[2]]) };
  }

  // a window's bar
  var BAR_M = 0.035;
  /** A window's bars, both faces of each, over [u0, u1, v0, v1]. */
  function bars(faces, w, place, n, panes, what) {
    var back = [-n[0], -n[1], -n[2]], list = [], i;
    for (i = 0; i <= panes[0]; i++) {
      var u = w[0] + ((w[1] - w[0]) * i) / panes[0], half = (i % panes[0] ? 1 : 1.6) * (BAR_M / 2);
      list.push([Math.max(u - half, w[0]), Math.min(u + half, w[1]), w[2], w[3]]);
    }
    for (i = 0; i <= panes[1]; i++) {
      var v = w[2] + ((w[3] - w[2]) * i) / panes[1], h = (i % panes[1] ? 1 : 1.6) * (BAR_M / 2);
      list.push([w[0], w[1], Math.max(v - h, w[2]), Math.min(v + h, w[3])]);
    }
    list.forEach(function (b) {
      [[0.015, n], [-0.015, back]].forEach(function (q) {
        faces.push({ pts: [[b[0], b[2]], [b[1], b[2]], [b[1], b[3]], [b[0], b[3]]].map(function (p) {
          var at = place(p[0], p[1]);
          return [at[0] + n[0] * q[0], at[1] + n[1] * q[0], at[2] + n[2] * q[0]];
        }), n: q[1], cls: "sash", what: what });
      });
    });
  }

  /** Blind glass over [u0, u1, v0, v1] of a window: what stands where no room is drawn behind it. */
  function blind(faces, w, place, n, what) {
    for (var i = 0; i < 4; i++) {
      var a = lerp(w[2], w[3], i / 4), b = lerp(w[2], w[3], (i + 1) / 4);
      faces.push({ pts: [place(w[0], a), place(w[1], a), place(w[1], b), place(w[0], b)], n: n, cls: "blind", what: what });
    }
  }

  // a stern light's share of its bay (judgement: no sheet of hers shows the frigate's stern from astern),
  // and how many panes each is across and up; a gallery's light is two across
  var LIGHT_SHARE = 0.78, PANES = [3, 3];
  /** The lights of a row `band` ([low, high, number, half breadth]) across her stern: [y0, y1, z0, z1]. */
  function sternLights(band) {
    var out = [], bay = (2 * band[3]) / band[2];
    for (var i = 0; i < band[2]; i++) {
      var y = -band[3] + bay * (i + 0.5);
      out.push([y - (LIGHT_SHARE * bay) / 2, y + (LIGHT_SHARE * bay) / 2, band[0], band[1]]);
    }
    return out;
  }

  /** All that is seen of her galleries, her stern's windows and her rails from without. `open`: {tiers, bands}
   *  that rooms of hers have behind them, whose windows are those rooms' to draw; the others are blind.
   *  `what`: the words of a gallery, a window and a rail. */
  function outsides(faces, hull, open, what) {
    var all = tiers(hull), line = sternLine(hull.profile);
    if (all.length) [1, -1].forEach(function (sign) {
      all.forEach(function (Q) {
        outside(faces, Q, sign, what.gallery);
        if (open.tiers.indexOf(Q.index) < 0) Q.lights.forEach(function (w) {
          var glass = lightOf(Q, sign, w, 0.03), back = lightOf(Q, sign, w, 0.045);
          blind(faces, w, back.place, back.n, what.sash);
          bars(faces, w, glass.place, glass.n, [2, PANES[1]], what.sash);
        });
      });
      piece(faces, all, sign, what.gallery);
    });
    (hull.profile.form.stern.lights_m || []).forEach(function (band, k) {
      if (open.bands.indexOf(k) >= 0) return;
      var stern = function (z) { return at(line, z); }, foot = band[0], top = band[1], n = unit([foot - top, 0, stern(top) - stern(foot)]), clear = 0;
      // flat, each, and clear of her stern about a knuckle that may be there
      var on = function (z) { return lerp(stern(foot), stern(top), (z - foot) / (top - foot)); };
      for (var i = 0; i <= 20; i++) clear = Math.max(clear, on(lerp(foot, top, i / 20)) - stern(lerp(foot, top, i / 20)));
      sternLights(band).forEach(function (w) {
        blind(faces, w, function (y, z) { return [on(z) - clear - 0.01, y, z]; }, n, what.sash);
        bars(faces, w, function (y, z) { return [on(z) - clear - 0.02, y, z]; }, n, PANES, what.sash);
      });
    });
    if (all.length && (!hull.quarters_m || !hull.quarters_m.rails || hull.quarters_m.rails[0])) rails(faces, all, hull, what.rails);
  }

  /** The rails that her draught has beside her gallery's: across her stern, two carried round from it and
   *  one at each knuckle under them and under the taffrail; and along her quarter, from the gallery to the
   *  break of her quarterdeck, one from the top rail of each tier, level with the deck over that or, from
   *  the highest, with her own rail, and one under that. */
  function rails(faces, all, hull, what) {
    var P = hull.profile, top = P.rail_m, deck = P.decks_m.quarterdeck || P.decks_m.upper, Q = all[0], last = all[all.length - 1];
    var fore = deck[deck.length - 1][0] - 0.3;
    // and no farther than the first step of her own rail
    for (var k = 1; k < top.length; k++) if (top[k][0] > Q.ends[1] && Math.abs(top[k][1] - top[k - 1][1]) > 0.2 && top[k][0] - top[k - 1][0] < 0.6) { fore = Math.min(fore, top[k - 1][0] - 0.05); break; }
    var over = function (z, out, deep) {
      var x = Q.stern(z), hb = Q.side(x, z) + out, line = [];
      for (var i = 0; i <= 8; i++) line.push([x, hb * (i / 4 - 1), z]);
      moulding(faces, 1, line, deep, RAIL_OUT_M, what);
    };
    all.forEach(function (T) { [T.base, T.top].forEach(function (v) { over(T.corner(v)[1], T.out(T.aft, v) + RAIL_OUT_M, RAIL_M); }); });
    Q.counters.forEach(function (z) { over(z, 0.02, MOULD_M); });
    [1, -1].forEach(function (sign) {
      var along = function (x0, x1, z, deep) {
        var line = [], n = Math.ceil((x1 - x0) / 0.8);
        // on the widest of her side that it covers, where she falls home steeply
        var on = function (x) {
          var h = z(x), y = Q.side(x, h), low = Q.side(x, h - deep);
          return [x, sign * (low - y > STEEP_M ? low : y), h];
        };
        // and a point between two wherever her side swells past the straight line from one to the other
        var fill = function (a, b, deeper) {
          var m = on((a[0] + b[0]) / 2);
          if (deeper && sign * (m[1] - (a[1] + b[1]) / 2) > SWELL_M) { fill(a, m, deeper - 1); line.push(m); fill(m, b, deeper - 1); }
        };
        for (var i = 0; i <= n; i++) {
          var p = on(lerp(x0, x1, i / n));
          if (i) fill(line[line.length - 1], p, 4);
          line.push(p);
        }
        moulding(faces, sign, line, deep, RAIL_OUT_M * 0.7, what);
      };
      all.forEach(function (T) {
        var x0 = T.x(T.edge(T.top), T.top) + 0.02, z0 = T.high(x0, T.top);
        var by = T === last ? top : Object.keys(P.decks_m).map(function (w) { return P.decks_m[w]; }).reduce(function (best, D) {
          return Math.abs(at(D, x0) - z0) < Math.abs(at(best, x0) - z0) ? D : best;
        });
        along(x0, fore, function (x) { return z0 + at(by, x) - at(by, x0); }, MOULD_M);
      });
      along(last.stern(last.top + COMES_IN_M) + PIECE_M, fore, function (x) { return at(top, Math.max(x, Q.ends[0])) - 0.1; }, MOULD_M);
    });
  }

  /** The drop at the finishing's foot: a turned end of eight sides. */
  function drop(faces, Q, sign, what) {
    var r = Q.ring(TIERS.length - 1, 1), m = Q.on(sign, r, 0.5, r.out * 0.45), low = Q.foot - r.v, turned = [[0, 0.5], [0.12, 1], [0.55, 1.05], [0.85, 0.7], [1, 0]];
    var rows = turned.map(function (q) {
      var ring = [];
      for (var i = 0; i <= 8; i++) ring.push([m[0] + DROP_M * q[1] * Math.cos((Math.PI / 4) * i) * sign, m[1] - DROP_M * q[1] * Math.sin((Math.PI / 4) * i), m[2] + low * q[0]]);
      return ring;
    });
    for (var j = 1; j < rows.length; j++) strip(faces, 1, rows[j - 1], rows[j], "finishing", what);
  }

  /** The window of the tier `Q` in the quarter piece, which goes on from her stern's row: its foot and its
   *  head, where its plane is by height, the rail under it, and how far it stands clear of her stern. Flat,
   *  as its frame is, and so clear of her stern about a knuckle that may be there. */
  function windowOn(Q) {
    var sill = Q.high(Q.aft, Q.lights[0][2]) + 0.02, head = Q.high(Q.aft, Q.lights[0][3]) - 0.02;
    var knee = lerp(sill, head, 0.25), lean = (Q.stern(head) - Q.stern(knee)) / (head - knee), clear = 0, proud = 0, i, h;
    for (i = 0; i <= 20; i++) { h = lerp(sill, head, i / 20); clear = Math.max(clear, Q.stern(knee) + lean * (h - knee) - Q.stern(h)); }
    var at = function (z) { return Q.stern(knee) + lean * (z - knee) - clear; };
    for (i = 0; i <= 20; i++) { h = lerp(sill, head, i / 20); proud = Math.max(proud, Q.stern(h) - at(h)); }
    return { sill: sill, head: head, at: at, rail: Q.corner(Q.base)[1], proud: proud };
  }

  /** The stern's quarter piece, which is the gallery's after end: from the counter up by its face, and in
   *  by a round to her side under the taffrail. */
  function piece(faces, all, sign, what) {
    var windows = all.map(windowOn);
    // built out to a window that would stand clear of her stern by more than a hand, and down to the rail
    // under it
    var aft = function (z) {
      var x = all[0].stern(z);
      windows.forEach(function (w) {
        if (w.proud > PROUD_MOST_M && z < w.head && z > w.rail) x = Math.min(x, lerp(x, w.at(z), Math.min(1, (z - w.rail) / (w.sill - w.rail))));
      });
      return x;
    };
    var Q = all[0], last = all[all.length - 1], rows = [], first = Q.ring(0, 1), crown = Q.crown;
    var comes = Math.min(COMES_IN_M, cm(LEFT * (crown - last.corner(last.top)[1])));
    var outAt = function (z) {
      var body = null, x = Q.stern(z), i;
      for (i = 0; i < all.length && body === null; i++) {
        var T = all[i], v = T.v(x, z);
        if (v < T.base) {
          if (!i) { var s = Math.min(1, (Q.base - v) / (Q.base - first.v)); body = lerp(Q.out(Q.aft, Q.base), first.out * first.aft, s); }
          else {
            // between two tiers
            var B = all[i - 1], a = B.corner(B.top)[1], b = T.corner(T.base)[1];
            body = lerp(B.out(B.aft, B.top), T.out(T.aft, T.base), Math.min(1, Math.max(0, (z - a) / (b - a))));
          }
        } else if (v <= T.top) body = T.out(T.aft, v);
      }
      if (body === null) { var t = Math.min(1, (last.v(x, z) - last.top) / comes); body = lerp(0.02, last.out(last.aft, last.top), Math.sqrt(1 - t * t)); }
      return body + PIECE_OUT_M;
    };
    var low = Q.high(Q.ends[0] + 0.6, first.v) - 0.02, high = Math.min(last.top + comes + 0.55, crown - 0.3), n = 22 * all.length, levels = [];
    for (var i = 0; i <= n; i++) levels.push(lerp(high, low, i / n));
    Q.knuckles.forEach(function (z) { if (z > low + 0.01 && z < high - 0.01) levels.push(z); }); // it follows her stern through each
    levels.sort(function (a, b) { return b - a; });
    n = levels.length - 1;
    for (i = 0; i <= n; i++) {
      var z = levels[i], x = aft(z) - 0.03, side = Q.side(x, z), y = side + outAt(z);
      rows.push([[x, side - 0.12, z], [x, y - 0.05, z], [x + 0.05, y, z], [x + PIECE_M, y, z], [x + PIECE_M, side - 0.06, z]].map(function (p) { return [p[0], sign * p[1], p[2]]; }));
    }
    for (i = 1; i <= n; i++) strip(faces, sign, rows[i - 1], rows[i], "gallery", what);
    // her stern's rows of lights go on into it (the *Aigle*): a blind one each, its glass painted
    all.forEach(function (Q) {
      var w = windows[Q.index], sill = w.sill, head = w.head;
      var place = function (s, t, off) {
        var z = lerp(sill, head, t), x = w.at(z), side = Q.side(x, z);
        return [x - 0.03 - off, sign * lerp(side + 0.05, side + outAt(z) - 0.14, s), z];
      };
      var quad = function (s0, s1, t0, t1, off, cls) {
        strip(faces, sign, [place(s0, t1, off), place(s1, t1, off)], [place(s0, t0, off), place(s1, t0, off)], cls, what);
      };
      for (i = 0; i < 12; i++) quad(0, 1, i / 12, (i + 1) / 12, 0.006, "blind");
      strip(faces, sign, [place(0, 0, 0.014), place(1, 0, 0.014)], [place(0, 0, -0.16), place(1, 0, -0.16)], "gallery", what);
      [0, 1].forEach(function (s) {
        var a = [0, 0.15, 0.3].map(function (t) { return place(s, t, 0.014); }), b = [0, 0.15, 0.3].map(function (t) { return place(s, t, -0.16); });
        strip(faces, s ? sign : -sign, a, b, "gallery", what);
      });
      [[0, 0.1], [0.46, 0.54], [0.9, 1]].forEach(function (s) { for (i = 0; i < 12; i++) quad(s[0], s[1], i / 12, (i + 1) / 12, 0.014, "sash"); });
      [[0, 0.04], [0.32, 0.35], [0.65, 0.68], [0.96, 1]].forEach(function (t) { quad(0, 1, t[0], t[1], 0.014, "sash"); });
    });
    // closed at its foot
    var e = rows[n];
    faces.push({ pts: [e[0], e[1], e[3], e[4]], n: [0, 0, -1], cls: "finishing", what: what });
  }

  return { tiers: tiers, outsides: outsides, lightOf: lightOf, sternLights: sternLights, bars: bars, THICK_M: THICK_M, PANES: PANES };
});
