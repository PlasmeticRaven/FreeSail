/* galleries.js: a ship's quarter galleries, for the WebGL view alone (package 135; the owner's asking of
 * 2 January 2027, and V-g106: part of what every ship that has them is to be drawn with).
 *
 * One tier, as it is seen from outside and built from within, both from one shape. What it is made from
 * is the ship's own: the tier's ends and heights (`galleries_m`), the line of her stern (`stern_m`), her
 * sheer (`rail_m`), her drawn side; and, where her file has them, the lights and the foot of the
 * finishing. The proportions between are the frigate's draught, ZAZ2587 (Greenwich), read for shape,
 * and for what stands out from her side the *Aigle*'s stern, ZAZ2596 (judgement on both). No carving.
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
  // how far it stands out from her side at its widest, how much of that where it meets the stern, and
  // how much less at its top than at its foot
  var PROUD_M = 0.72, AT_STERN = 0.7, LEANS_IN = 0.1;
  // the rise of its rails for the rise of her sheer there
  var RISES = 1.65;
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
  // length; the first follows the stern), and what it still stands out by (of PROUD_M)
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
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function unit(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }

  /** The shape of the tier `tier` ([after end, fore end, low, high]) of the hull `hull`. `lights`: [after
   *  end, fore end, the foot aft, the foot forward, the top, how many]; `foot`, the finishing's. */
  function shape(hull, tier, lights, foot) {
    var P = hull.profile, side = Projection.drawnSideAt(hull);
    var line = P.stern_m.map(function (p) { return [p[1], p[0]]; }).filter(function (p, i, all) { return !i || p[0] > all[i - 1][0]; });
    var stern = function (z) { return at(line, z); };
    var sheer = (at(P.rail_m, tier[1] - 0.5) - at(P.rail_m, tier[0] + 1)) / (tier[1] - tier[0] - 1.5); // less than nothing: it rises aft
    var R = RISES * sheer, top = lights[4], sill = (lights[2] + lights[3]) / 2, zm = (top + sill) / 2;
    // her stern's rake over the lights, from above the knuckle that may be at their foot
    var k = (stern(lerp(sill, top, 0.3)) - stern(lerp(sill, top, 1.7))) / (1.4 * (top - sill));
    var half = (k * (top - sill)) / 2, u0 = lights[0] + half, u1 = lights[1] - half, um = (u0 + u1) / 2;
    // (x, z) of (u, v), and back
    var z = function (u, v) { return v + R * (u - um); }, x = function (u, v) { return u - k * (z(u, v) - zm); };
    var Q = { rake: k, rise: R, x: x, z: z, u: function (x, z) { return x + k * (z - zm); }, v: function (x, zz) { return zz - R * (x + k * (zz - zm) - um); } };
    Q.high = function (X, v) { return (v + R * (X - k * zm - um)) / (1 - R * k); }; // the height of the line `v` at X along her
    Q.stern = stern;
    Q.corner = function (v) { var X = stern(v); X = stern(Q.high(X, v)); return [X, Q.high(X, v)]; }; // where the line `v` meets her stern
    Q.knuckles = line.map(function (p) { return p[0]; });
    // where her counters end: the knuckles her stern turns most at, under the gallery's lights
    Q.counters = line.slice(1, -1).map(function (p, i) {
      var a = line[i], b = line[i + 2];
      return [Math.abs(Math.atan2(p[1] - a[1], p[0] - a[0]) - Math.atan2(b[1] - p[1], b[0] - p[0])), p[0]];
    }).filter(function (q) { return q[1] > foot && q[1] < lights[3] - 0.15 && q[0] > 0.35; }).map(function (q) { return q[1]; });
    Q.side = function (x, z) { return side(Math.max(x, stern(z) + 0.1), z); };
    Q.base = sill - 0.09; // the base rail's top, close under the lights; and the top rail's
    Q.top = tier[3];
    Q.foot = foot;
    Q.aft = stern(zm) + 0.1;
    Q.round = u1 + PIER_M; // where the fore end begins to come round, and where it is in
    Q.fore = tier[1] + k * (Q.base - RAIL_M - zm);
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
      return PROUD_M * along * (1 - (LEANS_IN * (v - Q.base)) / (Q.top - Q.base)) + (s > 0 && !flush ? FORE_OUT_M * (1 - 2 * s) : 0);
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
      return { x: [aft, fore], out: PROUD_M * lerp(A[3] * into, T[3], hang), aft: n ? 0 : lerp(AT_STERN, 0.62, hang), round: n ? 0.34 : lerp(0.13, 0.24, hang), v: v };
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
    // the roof: a quarter round from the top rail in to her side
    var roof = function (a) {
      return us.map(function (u, i) {
        var v = Q.top + ROOF_M * Math.sin(a), w = along(i, Q.top), X = Q.x(w, v), Z = Q.z(w, v);
        return [X, sign * (Q.side(X, Z) - 0.04 + (Q.out(w, Q.top, true) + 0.04) * Math.cos(a)), Z];
      });
    };
    for (i = 1; i <= 6; i++) strip(faces, sign, roof((Math.PI / 12) * i), roof((Math.PI / 12) * (i - 1)), "gallery", what);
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
    piece(faces, Q, sign, what);
  }

  /** The rails that her draught has beside her gallery's: across her stern, two carried round from it and
   *  one at each knuckle under them and under the taffrail; and along her quarter, from the gallery to the
   *  break of her quarterdeck, one from its top rail and one under her own. */
  function rails(faces, Q, hull, what) {
    var P = hull.profile, top = P.rail_m, fore = at(P.decks_m.quarterdeck, 1e9) && P.decks_m.quarterdeck[P.decks_m.quarterdeck.length - 1][0] - 0.3;
    var across = function (z, out, deep) {
      var x = Q.stern(z), hb = Q.side(x, z) + out, line = [];
      for (var i = 0; i <= 8; i++) line.push([x, hb * (i / 4 - 1), z]);
      moulding(faces, 1, line, deep, RAIL_OUT_M, what);
    };
    [Q.base, Q.top].forEach(function (v) { across(Q.corner(v)[1], Q.out(Q.aft, v) + RAIL_OUT_M, RAIL_M); });
    Q.counters.forEach(function (z) { across(z, 0.02, MOULD_M); });
    [1, -1].forEach(function (sign) {
      var along = function (x0, x1, z, deep) {
        var line = [], n = Math.ceil((x1 - x0) / 0.8);
        for (var i = 0; i <= n; i++) { var x = lerp(x0, x1, i / n), h = z(x); line.push([x, sign * Q.side(x, h), h]); }
        moulding(faces, sign, line, deep, RAIL_OUT_M * 0.7, what);
      };
      var x0 = Q.x(Q.edge(Q.top), Q.top) + 0.02, z0 = Q.high(x0, Q.top);
      along(x0, fore, function (x) { return z0 + at(top, x) - at(top, x0); }, MOULD_M);
      along(Q.stern(Q.top + COMES_IN_M) + PIECE_M, fore, function (x) { return at(top, Math.max(x, Q.ends[0])) - 0.1; }, MOULD_M);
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

  /** The stern's quarter piece, which is the gallery's after end: from the counter up by its face, and in
   *  by a round to her side under the taffrail. */
  function piece(faces, Q, sign, what) {
    var rows = [], first = Q.ring(0, 1), rise = function (z) { return Q.v(Q.stern(z), z); };
    var outAt = function (z) {
      var v = rise(z), body = Q.out(Q.aft, Math.min(Q.top, Math.max(Q.base, v)));
      if (v > Q.top) { var t = Math.min(1, (v - Q.top) / COMES_IN_M); body = lerp(0.02, body, Math.sqrt(1 - t * t)); }
      if (v < Q.base) { var s = Math.min(1, (Q.base - v) / (Q.base - first.v)); body = lerp(body, first.out * first.aft, s); }
      return body + PIECE_OUT_M;
    };
    var low = Q.high(Q.ends[0] + 0.6, first.v) - 0.02, high = Q.top + COMES_IN_M + 0.55, n = 22, levels = [];
    for (var i = 0; i <= n; i++) levels.push(lerp(high, low, i / n));
    Q.knuckles.forEach(function (z) { if (z > low + 0.01 && z < high - 0.01) levels.push(z); }); // it follows her stern through each
    levels.sort(function (a, b) { return b - a; });
    n = levels.length - 1;
    for (i = 0; i <= n; i++) {
      var z = levels[i], x = Q.stern(z) - 0.03, side = Q.side(x, z), y = side + outAt(z);
      rows.push([[x, side - 0.12, z], [x, y - 0.05, z], [x + 0.05, y, z], [x + PIECE_M, y, z], [x + PIECE_M, side - 0.06, z]].map(function (p) { return [p[0], sign * p[1], p[2]]; }));
    }
    for (i = 1; i <= n; i++) strip(faces, sign, rows[i - 1], rows[i], "gallery", what);
    // her stern's row of lights goes on into it (the *Aigle*): a blind one, its glass painted
    var sill = Q.high(Q.aft, Q.lights[0][2]) + 0.02, head = Q.high(Q.aft, Q.lights[0][3]) - 0.02;
    // flat, as its frame is, and so clear of her stern about a knuckle that may be there
    var knee = lerp(sill, head, 0.25), lean = (Q.stern(head) - Q.stern(knee)) / (head - knee), clear = 0;
    for (i = 0; i <= 20; i++) { var h = lerp(sill, head, i / 20); clear = Math.max(clear, Q.stern(knee) + lean * (h - knee) - Q.stern(h)); }
    var place = function (s, t, off) {
      var z = lerp(sill, head, t), x = Q.stern(knee) + lean * (z - knee) - clear, side = Q.side(x, z);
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
    // closed at its foot
    var e = rows[n];
    faces.push({ pts: [e[0], e[1], e[3], e[4]], n: [0, 0, -1], cls: "finishing", what: what });
  }

  return { shape: shape, outside: outside, rails: rails, strip: strip, THICK_M: THICK_M, RAIL_M: RAIL_M };
});
