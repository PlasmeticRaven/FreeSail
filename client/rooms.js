/* rooms.js: her captain's rooms, for the WebGL view alone (package 135, the trial of a richer view on
 * the 36-gun frigate, step 4; the owner's V-g85: "a cabin interior and view with the stern windows
 * and galleries"; docs/design/Plan-Package135-Frigate.md). Pure geometry, in her own metres (x
 * ahead, y to starboard, z up from her water), for a ship whose file gives them (the hull's
 * `cabin_m`).
 *
 * - `of(graph, skeleton, cleared)`: what of them is seen from without, and always drawn: {key,
 *   shell (faces {pts, n, cls, what}: her quarter galleries with their lights and the bars of every
 *   window), holes (what is cut of her stern and her sides: `ShipGL.cutOut`'s), panes (the glass,
 *   each {pts, n}, and the blinds behind her open ports, drawn while the rooms are not), undrawn (the
 *   plain view's marks and boxes these stand in place of), lit (a port with a room behind it)}.
 *   `cleared`: she is cleared for action, her bulkheads down and her cabin's furniture struck below.
 * - `within(rooms)`: the rooms themselves, made when first looked into: {faces, each of its corners
 *   with the day's light and the lamp's that reach it (`light`: [day, lamp, 1 on the lamp itself and -1
 *   close under the deck over]), lamp (where it hangs)}.
 * - `sees(rooms, eye)`: whether an eye (in her own axes) sees into them: in them, or outside on the
 *   side a window looks to; `start(rooms)`, `walk(rooms, at, dx, dy)`: where a person stands in them at first,
 *   and where a step takes them, past no wall and through no table.
 *
 * The day's light is reckoned once, for every corner: from each window and open port by how much of
 * the sky a corner sees through it (its size, its distance and the two angles), cut off by the walls,
 * the doors and the tables between, with a part for what the room gives back of it itself
 * (judgement). The sun's own light is the view's map of her shadows, in which the windows' bars stand.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("./projection.js"));
  else root.Rooms = factory(root.Projection);
})(typeof self !== "undefined" ? self : this, function (Projection) {
  "use strict";
  // her timbers as `inside.js` has them, and the thickness of her side and her stern to the lining
  // (judgement)
  var PLANK_M = 0.08, BEAM_DEEP_M = 0.2, BEAM_WIDE_M = 0.22, BEAM_APART_M = 1.3, LINING_M = 0.14;
  // a stern light's share of its bay and a gallery light's, and how many panes each is across and up
  // (judgement: no sheet of hers shows her stern from astern), a bar's breadth, and how deep the
  // glass stands within her planking
  var LIGHT_SHARE = 0.78, PANES = [3, 3], BAR_M = 0.035, GLASS_IN_M = 0.05;
  // doors: their height; the lockers under the stern lights: their height, and how far the seat runs
  // in over the deck; the rail round the walls and its height (judgement, all)
  var DOOR_M = 1.84, LOCKER_M = 0.46, RAIL_AT_M = 0.84, RAIL_M = 0.06;
  // how far one surface is carried behind another that it meets, so that no light shows between
  // a gallery's finishing let this far into her side, in so many strakes by its height
  var FAY_M = 0.05, FAYED = 6;
  var LAP_M = 0.03;
  // a person's glass at a window: how far within the pane it is put, and by how much of the window's
  // breadth and height he may look past its frame and still be taken to look out of it (judgement)
  var TUBE_IN_M = 0.03, TUBE_BY = 0.12;
  // the longest piece the light is reckoned over
  var PIECE_M = 0.4;
  // how far abaft or outside of her windows the eye is when it looks in by them
  var OUT_M = 0.1;
  // what a room gives back of its own light, by the room: the cabin, a gallery, the rooms before it
  var BACK = { cabin: 0.46, gallery: 0.5, fore: 0.26, gun_deck: 0.18 };
  // the lamp: lit by night, the height it hangs at, and the distance at which its light is halved
  var LAMP_HALF_M = 2.6;
  // a lower mast's radius for its length, as `inside.js` has it
  var MAST_RADIUS = 1 / 72;
  var EYE_M = Projection.EYE_ABOVE_DECK_M || 1.65, BODY_M = 0.28;

  var WHAT = {
    panel: "the cabin's side", dado: "the cabin's side", rail: "the cabin's side", head: "the deck over, from beneath", beam: "a deck beam",
    boards: "the deck", light_square: "a painted floor cloth", dark_square: "a painted floor cloth", door: "a door", locker: "a locker under the stern windows",
    seat: "a locker under the stern windows", wood: "furniture", leather: "furniture", chart: "a chart", lamp: "a lamp", cover: "the cover of the rudder's head",
    linen: "the captain's cot", mast: "the mizzen mast", sash: "a window's bars", gallery: "her quarter gallery", finishing: "the finishing under her quarter gallery", board: "her stern",
  };

  function at(points, x) {
    if (x <= points[0][0]) return points[0][1];
    for (var i = 1; i < points.length; i++) {
      var p = points[i - 1], q = points[i];
      if (x <= q[0]) return p[1] + ((q[1] - p[1]) * (x - p[0])) / (q[0] - p[0] || 1);
    }
    return points[points.length - 1][1];
  }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function unit(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function steps(a, b, cuts, piece) {
    var ends = [a, b].concat(cuts.filter(function (c) { return c > a + 1e-6 && c < b - 1e-6; })).sort(function (p, q) { return p - q; }), out = [a];
    for (var i = 1; i < ends.length; i++) {
      var n = Math.max(1, Math.ceil((ends[i] - ends[i - 1]) / piece - 1e-6));
      for (var k = 1; k <= n; k++) out.push(ends[i - 1] + ((ends[i] - ends[i - 1]) * k) / n);
    }
    return out.filter(function (v, j) { return !j || v - out[j - 1] > 1e-6; });
  }

  /** A surface over (u, v) in pieces no longer than `piece`, with `holes` ([u0, u1, v0, v1] each) left
   *  out of it: `put` its corners (`place`), which way it is turned (`n`), its class. */
  function sheet(faces, u, v, holes, place, n, cls, what, piece) {
    var us = steps(u[0], u[1], [].concat.apply([], holes.map(function (h) { return [h[0], h[1]]; })), piece || PIECE_M);
    var vs = steps(v[0], v[1], [].concat.apply([], holes.map(function (h) { return [h[2], h[3]]; })), piece || PIECE_M);
    for (var i = 1; i < us.length; i++) {
      for (var j = 1; j < vs.length; j++) {
        var um = (us[i] + us[i - 1]) / 2, vm = (vs[j] + vs[j - 1]) / 2;
        if (holes.some(function (h) { return um > h[0] && um < h[1] && vm > h[2] && vm < h[3]; })) continue;
        var c = typeof cls === "function" ? cls(um, vm) : cls;
        faces.push({ pts: [place(us[i - 1], vs[j - 1]), place(us[i], vs[j - 1]), place(us[i], vs[j]), place(us[i - 1], vs[j])], n: n, cls: c, what: what || WHAT[c] });
      }
    }
  }

  /** A box, its faces outward but those named in `but` ("-x", "+z", ...). */
  function box(faces, x, y, z, cls, what, but) {
    but = but || "";
    function side(name, u, v, place, n) {
      if (but.indexOf(name) < 0) sheet(faces, u, v, [], place, n, cls, what, 0.6);
    }
    side("-x", y, z, function (a, b) { return [x[0], a, b]; }, [-1, 0, 0]);
    side("+x", y, z, function (a, b) { return [x[1], a, b]; }, [1, 0, 0]);
    side("-y", x, z, function (a, b) { return [a, y[0], b]; }, [0, -1, 0]);
    side("+y", x, z, function (a, b) { return [a, y[1], b]; }, [0, 1, 0]);
    side("-z", x, y, function (a, b) { return [a, b, z[0]]; }, [0, 0, -1]);
    side("+z", x, y, function (a, b) { return [a, b, z[1]]; }, [0, 0, 1]);
  }

  // -- her shape there ------------------------------------------------------------------------

  /** The figures every part of this is made by, from her file and her drawn side. */
  function shapeOf(graph, skeleton) {
    var hull = graph.hull, C = hull.cabin_m, P = hull.profile, side = Projection.drawnSideAt(hull), stern = P.form.stern;
    var band = (stern.lights_m || [])[0], tier = (stern.galleries_m || [])[0];
    if (!band || !tier) return null;
    // the gallery's box as the plain view draws it: its outer face's own corners
    var box = skeleton.figures.filter(function (f) { return f.part === "gallery" && f.side === "starboard"; })[0];
    if (!box) return null;
    var xs = box.pts.map(function (p) { return p[0]; }), walls = P.decks_m.upper && hull.bulkheads_m ? hull.bulkheads_m.upper || [] : [];
    var upper = P.decks_m.upper, over = P.decks_m.quarterdeck;
    if (!upper || !over || !walls.length) return null;
    var L = C.gallery_lights, bay = (L[1] - L[0]) / L[5], sbay = (2 * band[3]) / band[2];
    var S = {
      wall: C.wall[0], fore: Math.min.apply(null, walls), partition: C.partition[0], doors: C.doors, cover: C.rudder_head,
      end: upper[0][0], // the deck's after end, where the lockers begin
      deck: function (x) { return at(upper, x); },
      head: function (x) { return at(over, x) - PLANK_M; },
      side: side,
      // the stern's line at a height, its outside and the lining
      stern: function (z) { return at(P.stern_m.map(function (p) { return [p[1], p[0]]; }).filter(function (p, i, all) { return !i || p[0] > all[i - 1][0]; }), z); },
      // where the lining of her side stands: within the side, and aft where the stern closes it
      lined: function (x, z) { return Math.max(side(x, z) - LINING_M, 0); },
      gallery: { x: [Math.min.apply(null, xs), Math.max.apply(null, xs)], out: box.pts[0][1], z: [tier[2], tier[3]], foot: C.gallery_foot[0], top: L[4] },
    };
    // the mast that comes down through them, which the view draws from the quarterdeck up
    S.mast = mastIn(skeleton, S.wall, S.fore, S.head);
    S.sternLights = [];
    for (var i = 0; i < band[2]; i++) {
      var y = -band[3] + sbay * (i + 0.5);
      S.sternLights.push([y - (LIGHT_SHARE * sbay) / 2, y + (LIGHT_SHARE * sbay) / 2, band[0], band[1]]);
    }
    S.galleryLights = [];
    for (var k = 0; k < L[5]; k++) {
      var x = L[0] + bay * (k + 0.5), foot = L[2] + ((L[3] - L[2]) * (k + 0.5)) / L[5];
      S.galleryLights.push([x - (LIGHT_SHARE * bay) / 2, x + (LIGHT_SHARE * bay) / 2, foot, L[4]]);
    }
    // the door into each gallery, in her side
    S.way = [-21.75, -21.05, S.deck(-21.4) + 0.02, S.deck(-21.4) + DOOR_M + 0.04];
    return S;
  }

  /** The lower mast that stands between `x0` and `x1` where it comes up through the deck over
   *  (`head`, by x), as her spars have it from its foot as drawn to its cap: {low, x (by height), r};
   *  null for none. */
  function mastIn(skeleton, x0, x1, head) {
    var by = {}, found = null;
    skeleton.figures.forEach(function (f) {
      if (f.kind === "spar" && f.cls === "mast" && f.pts) (by[f.id] = by[f.id] || []).push(f.pts[0], f.pts[1]);
    });
    Object.keys(by).forEach(function (id) {
      var p = by[id].sort(function (q, w) { return q[2] - w[2]; }), a = p[0], b = p[p.length - 1], up = (b[0] - a[0]) / (b[2] - a[2] || 1);
      var x = a[0] + up * (head(a[0]) - a[2]);
      if (x > x0 && x < x1) found = { low: a[2], x: function (z) { return a[0] + up * (z - a[2]); }, r: (b[2] - a[2]) * MAST_RADIUS };
    });
    return found;
  }

  /** A window's bars, both faces of each, over [u0, u1, v0, v1]. */
  function bars(faces, w, place, n, panes) {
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
        }), n: q[1], cls: "sash", what: WHAT.sash });
      });
    });
  }

  var KEPT = typeof WeakMap === "function" ? new WeakMap() : null; // once a hull, cleared or not

  function of(graph, skeleton, cleared) {
    var hull = graph.hull;
    if (!hull.cabin_m || !hull.profile || !hull.profile.form || !hull.profile.form.stern) return null;
    var kept = (KEPT && KEPT.get(hull)) || {}, key = cleared ? "cleared" : "rooms";
    if (kept[key]) return kept[key];
    var S = shapeOf(graph, skeleton);
    if (!S) return null;
    var shell = [], holes = [], panes = [], G = S.gallery;
    // the stern lights: cut from her stern, their glass a little within it, their bars
    var foot = S.sternLights[0][2], top = S.sternLights[0][3];
    var inward = unit([top - foot, 0, S.stern(foot) - S.stern(top)]); // forward, and up, for the stern leans out
    S.sternLights.forEach(function (w) {
      holes.push({ across: true, quad: [[w[0], w[2]], [w[1], w[2]], [w[1], w[3]], [w[0], w[3]]] });
      var place = function (y, z) { return [S.stern(z) + GLASS_IN_M, y, z]; };
      bars(shell, w, place, [-inward[0], 0, -inward[2]], PANES);
      panes.push({ pts: [place(w[0], w[2]), place(w[1], w[2]), place(w[1], w[3]), place(w[0], w[3])], n: [-inward[0], 0, -inward[2]] });
      // the sides of the opening, from her planking to the lining
      reveal(shell, [[w[0], w[2]], [w[1], w[2]], [w[1], w[3]], [w[0], w[3]]], function (y, z) { return [S.stern(z), y, z]; }, function (y, z) { return [S.stern(z) + LINING_M, y, z]; }, [[0, 0, 1], [0, -1, 0], [0, 0, -1], [0, 1, 0]]);
    });
    [1, -1].forEach(function (sign) {
      var y = sign * G.out, face = function (x, z) { return [x, y, z]; }, n = [0, sign, 0];
      var inner = function (x, z) { var hb = S.side(x, z); return sign * (hb > 0 ? hb - 0.02 : S.side(Math.max(x, S.stern(z) + 0.02), z) || 3.6); };
      sheet(shell, G.x, G.z, S.galleryLights, face, n, "gallery");
      S.galleryLights.forEach(function (w) {
        var place = function (x, z) { return [x, y - sign * GLASS_IN_M * 0.6, z]; };
        bars(shell, w, place, n, [2, PANES[1]]);
        panes.push({ pts: [place(w[0], w[2]), place(w[1], w[2]), place(w[1], w[3]), place(w[0], w[3])], n: n });
      });
      // its after and its fore side, its roof, drawn as it was, and the rails at its top and its foot
      [[G.x[0], -1], [G.x[1], 1]].forEach(function (e) {
        var x = e[0];
        shell.push({ pts: [[x, inner(x, G.z[0]), G.z[0]], [x, y, G.z[0]], [x, y, G.z[1]], [x, inner(x, G.z[1]), G.z[1]]], n: [e[1], 0, 0], cls: "gallery", what: WHAT.gallery });
      });
      shell.push({ pts: [[G.x[0], inner(G.x[0], G.z[1]), G.z[1]], [G.x[1], inner(G.x[1], G.z[1]), G.z[1]], [G.x[1], y, G.z[1]], [G.x[0], y, G.z[1]]], n: [0, 0, 1], cls: "gallery", what: WHAT.gallery });
      [G.z[0], G.z[1] - 0.09].forEach(function (z) {
        box(shell, [G.x[0] - 0.04, G.x[1] + 0.04], sign > 0 ? [y - 0.02, y + 0.05] : [y - 0.05, y + 0.02], [z, z + 0.09], "moulding", WHAT.gallery);
      });
      // the lower finishing: drawn in from the gallery's foot to its own (judgement on how far)
      var f = finishing(S, sign);
      // but for the side against her, where the way in is; its ends are fayed to her side's curve
      var out = function (end, z) { return [f.x(z)[end], f.y(z), z]; };
      var fay = function (end, z) { var x = f.x(z)[end]; return [x, sign * (S.side(Math.max(x, S.stern(z) + 0.03), z) - FAY_M), z]; };
      for (var i = 0; i < FAYED; i++) {
        var za = G.z[0] + ((G.foot - G.z[0]) * i) / FAYED, zb = G.z[0] + ((G.foot - G.z[0]) * (i + 1)) / FAYED;
        [[out(0, za), out(1, za), out(1, zb), out(0, zb)], [out(1, za), fay(1, za), fay(1, zb), out(1, zb)], [out(0, za), fay(0, za), fay(0, zb), out(0, zb)]].forEach(function (pts, k) {
          shell.push({ pts: pts, n: f.n[k], cls: "finishing", what: WHAT.finishing });
        });
      }
      shell.push({ pts: f.foot, n: [0, 0, -1], cls: "finishing", what: WHAT.finishing });
      // and the way in from the cabin, through her side
      holes.push({ sign: sign, quad: [[S.way[0], S.way[2]], [S.way[1], S.way[2]], [S.way[1], S.way[3]], [S.way[0], S.way[3]]] });
    });
    // the doors of the fore bulkhead as they are seen from the gun deck, shut
    if (!cleared) [-1, 1].forEach(function (sign) {
      var g = [sign * S.doors[0] - S.doors[1] / 2, sign * S.doors[0] + S.doors[1] / 2], z0 = S.deck(S.fore) + 0.01;
      leaves(shell, S.fore + 0.025, g, z0, 1);
      [[g[0] - 0.07, g[0], z0, z0 + DOOR_M + 0.07], [g[1], g[1] + 0.07, z0, z0 + DOOR_M + 0.07], [g[0], g[1], z0 + DOOR_M, z0 + DOOR_M + 0.07]].forEach(function (f) {
        box(shell, [S.fore, S.fore + 0.045], [f[0], f[1]], [f[2], f[3]], "beam", WHAT.door, "-x");
      });
    });
    kept[key] = { key: key, shape: S, cleared: !!cleared, shell: shell, holes: holes, panes: panes, windows: windowsOf(S), made: null, graph: graph };
    if (KEPT) KEPT.set(hull, kept);
    return kept[key];
  }

  /** A pair of doors shut in the gap `g` ([y0, y1]) of a wall across her, seen from the side `way`. */
  function leaves(faces, x, g, z0, way) {
    var mid = (g[0] + g[1]) / 2;
    [[g[0], mid], [mid, g[1]]].forEach(function (l) {
      sheet(faces, [l[0] + 0.01, l[1] - 0.01], [z0, z0 + DOOR_M], [], function (y, z) { return [x, y, z]; }, [way, 0, 0], "door", null, 0.5);
      [[0.06, 0.42], [0.5, 0.94]].forEach(function (s) {
        sheet(faces, [l[0] + 0.1, l[1] - 0.1], [z0 + DOOR_M * s[0], z0 + DOOR_M * s[1]], [], function (y, z) { return [x + way * 0.012, y, z]; }, [way, 0, 0], "panel", WHAT.door, 0.5);
      });
    });
  }

  /** The sides of an opening, `quad`'s corners taken from `from` to `to`. */
  function reveal(faces, quad, from, to, ways) {
    quad.forEach(function (p, i) {
      var q = quad[(i + 1) % quad.length];
      faces.push({ pts: [from(p[0], p[1]), from(q[0], q[1]), to(q[0], q[1]), to(p[0], p[1])], n: ways[i], cls: "sash", what: WHAT.board });
    });
  }

  /** The finishing under a gallery: at a height, where its after and its fore end are (`x`; the after
   *  one never abaft her stern) and its outer side (`y`); its foot's corners; and how its outer, its
   *  fore and its after side are turned. */
  function finishing(S, sign) {
    var G = S.gallery, z0 = G.foot, in0 = function (x, z) { return sign * (S.side(Math.max(x, S.stern(z) + 0.03), z) - 0.02); };
    var xa = Math.max(G.x[0] + 1.25, S.stern(z0) + 0.25), xb = G.x[1] - 0.25, yo = sign * (Math.abs(in0(xa, z0)) + 0.22);
    var at = function (a, b) { return function (z) { return a + ((b - a) * (G.z[0] - z)) / (G.z[0] - z0); }; };
    var aft = at(G.x[0], xa), fore = at(G.x[1], xb);
    return {
      x: function (z) { return [Math.max(aft(z), S.stern(z) + Math.min(FAY_M, (G.z[0] - z) / 2)), fore(z)]; },
      y: at(sign * G.out, yo),
      foot: [[xa, yo, z0], [xb, yo, z0], [xb, in0(xb, z0), z0], [xa, in0(xa, z0), z0]],
      n: [unit([0, sign * 0.88, -0.5]), unit([0.9, 0, -0.35]), unit([-0.6, 0, -0.8])],
    };
  }

  /** What gives the rooms their day: each window's middle, its size, the way it looks in, and which
   *  room it is in. */
  function windowsOf(S) {
    var out = [], G = S.gallery;
    S.sternLights.forEach(function (w) {
      // in four, so that the light near them is even
      [0.25, 0.75].forEach(function (a) {
        [0.25, 0.75].forEach(function (b) {
          var z = w[2] + (w[3] - w[2]) * b;
          out.push({ at: [S.stern(z) + LINING_M, w[0] + (w[1] - w[0]) * a, z], n: [1, 0, 0], area: ((w[1] - w[0]) * (w[3] - w[2])) / 4 });
        });
      });
    });
    [1, -1].forEach(function (sign) {
      S.galleryLights.forEach(function (w) {
        out.push({ at: [(w[0] + w[1]) / 2, sign * (G.out - 0.08), (w[2] + w[3]) / 2], n: [0, -sign, 0], area: (w[1] - w[0]) * (w[3] - w[2]), gallery: sign });
      });
    });
    return out;
  }

  // -- the rooms from within ------------------------------------------------------------------

  /** Whether the open port `h` is one of these rooms', on their own deck: the quarterdeck's stand over
   *  them, at the same places along her. */
  function opensIn(rooms, h) {
    return h.deck === "upper" && h.quad[0][0] < rooms.shape.fore;
  }

  /** The open ports of the coach and the bed place, as her snapshot has them: [x0, x1, z0, z1]. */
  function portsIn(rooms, open) {
    return open.map(function (h) { return { sign: h.sign, rect: [h.quad[0][0], h.quad[1][0], h.quad[0][1], h.quad[2][1]] }; });
  }

  /** What is in them, for the ports `open` ({sign, quad}) as they stand. */
  function within(rooms, open) {
    open = (open || []).filter(function (h) { return opensIn(rooms, h); });
    var key = open.map(function (h) { return h.sign * Math.round(h.quad[0][0] * 100); }).join();
    if (rooms.made && rooms.made.key === key) return rooms.made;
    var S = rooms.shape, faces = [], G = S.gallery, ports = portsIn(rooms, open), tables = [], stands = [], deckAt = function (x) { return S.deck(Math.max(x, S.end)); };
    var ends = [S.wall, S.fore], put = joiner(faces, tables, stands, deckAt, S.head);

    /** The lining of her side from `x0` to `x1`, each side, its rail and what is under it. */
    function lining(x0, x1, zone) {
      [1, -1].forEach(function (sign) {
        var cut = zone === "cabin" ? [[S.way[0], S.way[1], 0, 1]] : ports.filter(function (p) { return p.sign === sign; }).map(function (p) { return [p.rect[0], p.rect[1], 0, 1]; });
        // in the height's own share, from the deck to the deck over, so that its edges follow both
        var place = function (x, t) { var z = deckAt(x) + (S.head(x) - deckAt(x)) * t; return [x, sign * S.lined(x, z), z]; };
        var share = function (x, z) { return (z - deckAt(x)) / (S.head(x) - deckAt(x)); };
        var holes = zone === "cabin" ? [[S.way[0], S.way[1], -0.01, share(-21.4, S.way[3])]] : ports.filter(function (p) { return p.sign === sign; }).map(function (p) {
          var m = (p.rect[0] + p.rect[1]) / 2;
          return [p.rect[0], p.rect[1], share(m, p.rect[2]), share(m, p.rect[3])];
        });
        var r = RAIL_AT_M / (S.head(x0) - deckAt(x0));
        var n = unit([(S.side(x1, 3) - S.side(x0, 3)) / (x0 - x1 || 1) * -1 * 0, -sign, 0]);
        var first = faces.length;
        sheet(faces, [x0, x1], [0, r], holes, place, n, "dado");
        sheet(faces, [x0, x1], [r, 1], holes, place, n, "panel");
        faces.slice(first).forEach(function (f) { f.lining = true; }); // never seen from behind (`ShipGL`)
        var clear = steps(x0, x1, [].concat.apply([], cut.map(function (c) { return [c[0], c[1]]; })), 9), i;
        for (i = 1; i < clear.length; i++) {
          var m = (clear[i] + clear[i - 1]) / 2;
          if (holes.some(function (h) { return m > h[0] && m < h[1] && h[2] < r && h[3] > r; })) continue;
          railAlong(clear[i - 1], clear[i], sign, r, place);
        }
      });
    }
    function railAlong(a, b, sign, t, place) {
      var p = place(a, t), q = place(b, t), d = -sign * 0.035, h = RAIL_M / 2;
      [[[p[0], p[1] + d, p[2] - h], [q[0], q[1] + d, q[2] - h], [q[0], q[1] + d, q[2] + h], [p[0], p[1] + d, p[2] + h], [0, -sign, 0]],
        [[p[0], p[1] + d, p[2] + h], [q[0], q[1] + d, q[2] + h], [q[0], q[1], q[2] + h], [p[0], p[1], p[2] + h], [0, 0, 1]]].forEach(function (f) {
        faces.push({ pts: f.slice(0, 4), n: f[4], cls: "rail", what: WHAT.rail });
      });
    }

    // the deck over, and its beams, from her stern to the fore bulkhead
    var aftTop = S.stern(4.1) + LINING_M, long = [aftTop, S.fore];
    sheet(faces, long, [-1, 1], [], function (x, t) { var z = S.head(x); return [x, t * (S.lined(Math.max(x, S.stern(z) + 0.05), z) + LAP_M), z]; }, [0, 0, -1], "head");
    for (var b = S.fore - 0.65; b > aftTop + 0.5; b -= BEAM_APART_M) beam(b);
    function beam(x) {
      var z = S.head(x), y = S.lined(x, z - 0.1), d = z - BEAM_DEEP_M, a = x - BEAM_WIDE_M / 2, c = x + BEAM_WIDE_M / 2, paint = x < S.wall ? "head" : "beam";
      sheet(faces, [-y, y], [0, 1], [], function (u, t) { return [a + (c - a) * t, u, d]; }, [0, 0, -1], paint, WHAT.beam);
      sheet(faces, [-y, y], [d, z], [], function (u, v) { return [a, u, v]; }, [-1, 0, 0], paint, WHAT.beam);
      sheet(faces, [-y, y], [d, z], [], function (u, v) { return [c, u, v]; }, [1, 0, 0], paint, WHAT.beam);
    }

    // the cabin: its painted floor cloth in squares, its sides, and right aft the lockers and the
    // panels under and about the stern lights
    var square = 0.55, cloth = function (x, t) { return [x, clampTo(t, S.lined(x, deckAt(x) + 0.05) + LAP_M), deckAt(x) + 0.012]; };
    var wide = S.lined(S.wall, 2.1) + LAP_M;
    sheet(faces, [S.end, S.wall], [-wide, wide], [], cloth, [0, 0, 1], rooms.cleared ? "boards" : function (x, y) {
      return (Math.floor((x - S.wall) / square + 100) + Math.floor(y / square + 100)) % 2 ? "light_square" : "dark_square";
    }, null, square / 2);
    lining(S.end - 0.03, S.wall, "cabin");
    sternWithin();
    function clampTo(v, most) { return Math.max(-most, Math.min(most, v)); }

    function sternWithin() {
      var z0 = S.deck(S.end), zs = z0 + LOCKER_M, half = function (x, z) { return S.lined(Math.max(x, S.stern(z) + 0.02), z); };
      var xs = S.stern(zs) + LINING_M, sill = S.sternLights[0][2], top = S.sternLights[0][3], head = S.head(S.end - 1.7);
      // the lockers: their fronts, parted by the cover of the rudder's head, and the seat over them
      sheet(faces, [-half(S.end, z0), half(S.end, z0)], [z0, zs], [], function (y, z) { return [S.end, y, z]; }, [1, 0, 0], "locker", null, 0.5);
      for (var k = -3; k <= 3; k++) box(faces, [S.end, S.end + 0.02], [k * 1.05 - 0.03, k * 1.05 + 0.03], [z0, zs], "rail", WHAT.locker, "-x-z+z");
      sheet(faces, [xs, S.end + 0.04], [-1, 1], [], function (x, t) { return [x, t * half(x, zs), zs]; }, [0, 0, 1], "seat");
      sheet(faces, [-half(S.end, zs), half(S.end, zs)], [zs - 0.05, zs], [], function (y, z) { return [S.end + 0.04, y, z]; }, [1, 0, 0], "seat");
      // above the seat the lining follows her stern, with the lights cut from it
      var on = function (y, z) { z = Math.min(z, S.head(S.stern(z) + LINING_M)); return [S.stern(z) + LINING_M, clampTo(y, half(S.stern(z) + LINING_M, z) + LAP_M), z]; };
      var w = half(xs, zs) + LAP_M;
      sheet(faces, [-w, w], [zs, sill - 0.05], [], on, unit([0.8, 0, 0.35]), "dado");
      sheet(faces, [-w, w], [sill - 0.05, head], S.sternLights, on, [1, 0, 0], "panel");
      // a shelf at the sill, and her sides from the deck's end to the stern
      sheet(faces, [-w, w], [0, 1], [], function (y, t) { var p = on(y, sill - 0.05); return [p[0] + 0.07 * t, p[1], sill - 0.03]; }, [0, 0, 1], "rail");
      sheet(faces, [-w, w], [0, 1], [], function (y, t) { var p = on(y, sill - 0.05); return [p[0] + 0.07, p[1], sill - 0.03 - 0.05 * t]; }, [1, 0, 0], "rail");
      [1, -1].forEach(function (sign) {
        sheet(faces, [0, 1], [zs, head], [], function (t, z) { var x = S.stern(z) + LINING_M; x += (S.end - x) * t; z = Math.min(z, S.head(x)); return [x, sign * half(x, z), z]; }, [0, -sign, 0], function (t, z) { return z < z0 + RAIL_AT_M ? "dado" : "panel"; });
      });
      // the cover of the rudder's head, eight-sided
      var C = S.cover, r = C[1] / 2 / Math.cos(Math.PI / 8), ring = [], i;
      for (i = 0; i < 8; i++) ring.push([C[0] + r * Math.cos(((i + 0.5) * Math.PI) / 4), r * Math.sin(((i + 0.5) * Math.PI) / 4)]);
      for (i = 0; i < 8; i++) {
        var p = ring[i], q = ring[(i + 1) % 8], m = ((i + 1) * Math.PI) / 4;
        faces.push({ pts: [[p[0], p[1], zs - 0.02], [q[0], q[1], zs - 0.02], [q[0], q[1], C[2]], [p[0], p[1], C[2]]], n: [Math.cos(m), Math.sin(m), 0], cls: "cover", what: WHAT.cover });
      }
      faces.push({ pts: ring.map(function (p) { return [p[0], p[1], C[2]]; }), n: [0, 0, 1], cls: "wood", what: WHAT.cover });
    }

    // the galleries, each with its lights, the finishing's floor and sides, and a seat right aft
    [1, -1].forEach(function (sign) {
      var y = sign * (G.out - 0.07), floor = deckAt(-21.4) + 0.05, f = finishing(S, sign), n = [0, -sign, 0], X = [G.x[0] + 0.06, G.x[1] - 0.06], hi = G.z[1] - 0.06;
      var inner = function (x, z) { var xx = Math.max(x, S.stern(z) + 0.02); return sign * (S.side(xx, z) + 0.03); };
      var yf = f.y(floor) - sign * 0.06, xf = [f.x(floor)[0] + 0.06, f.x(floor)[1] - 0.06];
      // the finishing within, from the floor up to the gallery's foot: where its ends are at a height
      var end = function (k, z) { return z >= G.z[0] ? X[k] : f.x(z)[k] + (k ? -0.06 : 0.06); };
      sheet(faces, X, [G.z[0], hi], S.galleryLights, function (x, z) { return [x, y, z]; }, n, "panel", WHAT.gallery);
      sheet(faces, [0, 1], [0, 1], [], function (u, v) { var z = lerp(floor, G.z[0], v); return [lerp(end(0, z), end(1, z), u), lerp(yf, y, v), z]; }, unit([0, -sign, 0.5]), "dado", WHAT.gallery);
      sheet(faces, [0, 1], [0, 1], [], function (u, v) { var x = lerp(xf[0], xf[1], u); return [x, lerp(inner(x, floor), yf, v), floor]; }, [0, 0, 1], "boards", WHAT.gallery);
      sheet(faces, X, [0, 1], [], function (x, v) { return [x, lerp(inner(x, hi), y, v), hi]; }, [0, 0, -1], "head", WHAT.gallery);
      [[X[0], 0, 1], [X[1], 1, -1]].forEach(function (e) {
        sheet(faces, [0, 1], [G.z[0], hi], [], function (u, z) { return [e[0], lerp(inner(e[0], z), y, u), z]; }, [e[2], 0, 0], "panel", WHAT.gallery);
        sheet(faces, [0, 1], [0, 1], [], function (u, v) { var z = lerp(floor, G.z[0], v), x = end(e[1], z); return [x, lerp(inner(x, z), lerp(yf, y, v), u), z]; }, unit([e[2], 0, 0.3]), "dado", WHAT.gallery);
      });
      // her own side, seen from in the gallery, and the jambs of the way in
      sheet(faces, X, [floor, hi], [[S.way[0], S.way[1], floor - 1, S.way[3]]], function (x, z) {
        x = Math.min(Math.max(x, end(0, z)), end(1, z)); // within the finishing's slope at its ends
        return [x, inner(x, z), z];
      }, [0, sign, 0], "panel", WHAT.gallery);
      var jamb = function (x) { return function (u, z) { return [x, sign * lerp(S.lined(x, z) - 0.02, S.side(x, z) + 0.04, u), z]; }; };
      sheet(faces, [0, 1], [S.way[2] - 0.02, S.way[3]], [], jamb(S.way[0]), [1, 0, 0], "rail", WHAT.door);
      sheet(faces, [0, 1], [S.way[2] - 0.02, S.way[3]], [], jamb(S.way[1]), [-1, 0, 0], "rail", WHAT.door);
      sheet(faces, [S.way[0], S.way[1]], [0, 1], [], function (x, u) { return [x, sign * lerp(S.lined(x, S.way[3]) - 0.02, S.side(x, S.way[3]) + 0.04, u), S.way[3]]; }, [0, 0, -1], "rail", WHAT.door);
      box(faces, [S.way[0], S.way[1]], [Math.min(sign * (S.lined(-21.4, floor) - 0.03), inner(-21.4, floor) + sign * 0.03), Math.max(sign * (S.lined(-21.4, floor) - 0.03), inner(-21.4, floor) + sign * 0.03)], [floor - 0.06, floor + 0.01], "rail", WHAT.door, "-x+x-z");
      // the seat of it, across its after end
      var sx = xf[0] + 0.62;
      box(faces, [xf[0] + 0.02, sx], sign > 0 ? [inner(sx, 2.5), yf] : [yf, inner(sx, 2.5)], [floor, floor + 0.44], "wood", WHAT.gallery, "-x-z");
      // the door itself, folded back against the cabin's side
      if (!rooms.cleared) leafAt([S.way[1] + 0.02, S.way[1] + 0.68], function (x) { return sign * (S.lined(x, S.way[3]) - 0.03); }, S.way[2], DOOR_M - 0.02, [0, -sign, 0]);
    });
    /** A door's leaf along x at the y `y(x)` gives, seen from the cabin. */
    function leafAt(X, y, z0, high, n) {
      sheet(faces, X, [z0, z0 + high], [], function (x, z) { return [x, y(x), z]; }, n, "door", null, 0.5);
      [[0.06, 0.42], [0.5, 0.94]].forEach(function (s) {
        sheet(faces, [X[0] + 0.1, X[1] - 0.1], [z0 + high * s[0], z0 + high * s[1]], [], function (x, z) { return [x, y(x) + n[1] * 0.012, z]; }, n, "panel", WHAT.door, 0.5);
      });
    }

    if (S.mast) {
      round(faces, S.mast.x, 0, S.mast.r, S.deck(S.mast.x(1.8)), S.head(S.mast.x(4)) + 0.02, "timber", WHAT.mast);
      stands.push([S.mast.x(2.5) - S.mast.r, S.mast.x(2.5) + S.mast.r, -S.mast.r, S.mast.r]);
    }

    if (!rooms.cleared) furnish();
    else {
      // cleared for action: the boards bare from her stern to the fore bulkhead's place
      sheet(faces, [S.wall - LAP_M, S.fore], [-1, 1], [], function (x, t) { return [x, t * (S.lined(x, deckAt(x) + 0.05) + LAP_M), deckAt(x) + 0.01]; }, [0, 0, 1], "boards");
      lining(S.wall, S.fore, "fore");
    }

    function furnish() {
      var D = S.doors, gaps = [[-D[0] - D[1] / 2, -D[0] + D[1] / 2], [D[0] - D[1] / 2, D[0] + D[1] / 2]];
      // the two walls across her, with a pair of doors a side in each; the fore one's shut
      ends.forEach(function (x, i) {
        [1, -1].forEach(function (way) {
          if (i && way > 0) return; // its fore face is the gun deck's, and is there already (`Inside`)
          var z0 = S.deck(x), h = S.head(x), half = S.lined(x, z0), X = x + way * 0.03, holes = i ? [] : gaps.map(function (g) { return [g[0], g[1], z0 - 1, z0 + DOOR_M]; });
          var on = function (y, z) { return [X, clampTo(y, S.lined(x, z)), z]; };
          sheet(faces, [-half, half], [z0, z0 + RAIL_AT_M], holes, on, [way, 0, 0], "dado");
          sheet(faces, [-half, half], [z0 + RAIL_AT_M, h], holes, on, [way, 0, 0], "panel");
          [[-half, gaps[0][0]], [gaps[0][1], gaps[1][0]], [gaps[1][1], half]].forEach(function (g) {
            box(faces, way > 0 ? [X, X + 0.035] : [X - 0.035, X], g, [z0 + RAIL_AT_M - RAIL_M / 2, z0 + RAIL_AT_M + RAIL_M / 2], "rail", WHAT.rail, way > 0 ? "-x-y+y" : "+x-y+y");
          });
          gaps.forEach(function (g) {
            // the doors' frames, and the fore wall's own leaves, which are shut
            [[g[0] - 0.07, g[0], z0, z0 + DOOR_M + 0.07], [g[1], g[1] + 0.07, z0, z0 + DOOR_M + 0.07], [g[0], g[1], z0 + DOOR_M, z0 + DOOR_M + 0.07]].forEach(function (f) {
              box(faces, way > 0 ? [X, X + 0.045] : [X - 0.045, X], [f[0], f[1]], [f[2], f[3]], "rail", WHAT.door, way > 0 ? "-x" : "+x");
            });
            if (i) leaves(faces, X + way * 0.012, g, z0, way);
          });
        });
      });
      // the great cabin's doors, swung aft into it as her plan has them and standing open
      gaps.forEach(function (g) {
        [[g[0], 1], [g[1], -1]].forEach(function (e) {
          var z0 = S.deck(S.wall), X = [S.wall - 0.04 - D[1] / 2, S.wall - 0.04];
          [[0.02, 1], [-0.02, -1]].forEach(function (q) { glazed(X, e[0] + e[1] * 0.03 + q[0], z0, [0, q[1], 0]); });
        });
      });
      // the wall fore and aft between the coach and the bed place
      [[1, 0.03], [-1, -0.03]].forEach(function (q) {
        var place = function (x, t) { return [x, S.partition + q[1], lerp(S.deck(x), S.head(x), t)]; }, r = RAIL_AT_M / 2;
        sheet(faces, [S.wall, S.fore], [0, r], [], place, [0, q[0], 0], "dado");
        sheet(faces, [S.wall, S.fore], [r, 1], [], place, [0, q[0], 0], "panel");
      });
      sheet(faces, [S.wall - LAP_M, S.fore], [-1, 1], [], function (x, t) { return [x, t * (S.lined(x, deckAt(x) + 0.05) + LAP_M), deckAt(x) + 0.01]; }, [0, 0, 1], "boards");
      lining(S.wall, S.fore, "fore");

      // plain things, few and large (judgement, all of them): the cabin's table under its lamp, with
      // a chart on it, and three chairs; a desk by her larboard side; a sideboard between the doors
      put.table([-20.95, 0.0], [0.95, 1.7], 0.76, "wood");
      var t0 = deckAt(-20.95) + 0.762;
      faces.push({ pts: [[-21.3, -0.62, t0], [-20.65, -0.5, t0], [-20.78, 0.36, t0], [-21.43, 0.24, t0]], n: [0, 0, 1], cls: "chart", what: WHAT.chart });
      [[0.18, 0.5], [0.42, 0.25], [0.66, 0.62]].forEach(function (l, i) {
        var a = [lerp(-21.28, -20.72, l[0]), lerp(-0.55, 0.28, 0.08)], c = [lerp(-21.38, -20.82, l[1]), lerp(-0.55, 0.28, 0.95)], w = 0.006 + 0.002 * i;
        faces.push({ pts: [[a[0] - w, a[1], t0 + 0.003], [a[0] + w, a[1], t0 + 0.003], [c[0] + w, c[1], t0 + 0.003], [c[0] - w, c[1], t0 + 0.003]], n: [0, 0, 1], cls: "ink", what: WHAT.chart });
      });
      put.chair([-20.3, 0.4], [-1, 0]);
      put.chair([-20.3, -0.45], [-1, 0]);
      put.chair([-21.6, 0.0], [1, 0]);
      put.table([-19.72, -3.35], [0.62, 1.15], 0.78, "wood", true);
      box(faces, [-19.98, -19.6], [-3.9, -3.72], [deckAt(-19.7) + 0.78, deckAt(-19.7) + 1.06], "wood", WHAT.wood, "-z");
      put.chair([-20.35, -3.25], [1, 0]);
      put.solid([-19.54, -19.14], [-0.78, 0.78], [0, 0.92], "wood", WHAT.wood);
      // the coach: a longer table for company; the bed place: a cot slung from the beams, and a chest
      put.table([-17.6, -2.0], [1.9, 0.9], 0.74, "wood");
      [[-17.9, -1.2], [-17.2, -1.2], [-17.9, -2.8], [-17.2, -2.8]].forEach(function (c) { put.chair(c, [0, c[1] < -2 ? 1 : -1]); });
      put.cot([-17.3, 2.1]);
      put.solid([-18.7, -17.75], [3.25, 3.8], [0, 0.55], "wood", WHAT.wood);
    }
    /** A leaf along x, its upper half in six lights. */
    function glazed(X, y, z0, n) {
      var w = X[1] - X[0], lights = [], i, j, u = (w - 0.2 - 0.04) / 2, v = (DOOR_M * 0.46 - 0.08) / 3, zl = z0 + DOOR_M * 0.47;
      for (i = 0; i < 2; i++) for (j = 0; j < 3; j++) lights.push([X[0] + 0.1 + i * (u + 0.04), X[0] + 0.1 + i * (u + 0.04) + u, zl + j * (v + 0.04), zl + j * (v + 0.04) + v]);
      sheet(faces, X, [z0 + 0.01, z0 + DOOR_M], lights, function (x, z) { return [x, y, z]; }, n, "door", null, 0.5);
      sheet(faces, [X[0] + 0.1, X[1] - 0.1], [z0 + 0.1, z0 + DOOR_M * 0.4], [], function (x, z) { return [x, y + n[1] * 0.012, z]; }, n, "panel", WHAT.door, 0.5);
    }
    // the lamp, slung from a beam over the table
    var lamp = put.lantern(-20.95, 0, 0.52);

    lit(faces, rooms, ports, tables, lamp);
    rooms.stands = stands;
    rooms.made = { key: key, faces: faces, lamp: lamp };
    return rooms.made;
  }

  /** What stands in a room, put there by plain names: each adds its faces to `faces`, what it shades
   *  to `tables` ([x0, x1, y0, y1, its top]) and where nobody can walk for it to `stands`. `deckAt` and
   *  `headAt`: the deck and the deck over, by x. */
  function joiner(faces, tables, stands, deckAt, headAt) {
    function solid(x, y, h, cls, what) {
      var z = deckAt((x[0] + x[1]) / 2);
      box(faces, x, y, [z + h[0], z + h[1]], cls, what, "-z");
      tables.push([x[0], x[1], y[0], y[1], z + h[1]]);
      stands.push([x[0], x[1], y[0], y[1]]);
    }
    function table(c, size, high, cls, closed) {
      var z = deckAt(c[0]), x = [c[0] - size[0] / 2, c[0] + size[0] / 2], y = [c[1] - size[1] / 2, c[1] + size[1] / 2];
      box(faces, x, y, [z + high - 0.05, z + high], cls, WHAT.wood);
      box(faces, [x[0] + 0.05, x[1] - 0.05], [y[0] + 0.05, y[1] - 0.05], [z + high - 0.17, z + high - 0.05], cls, WHAT.wood, "-z+z");
      if (closed) [[y[0] + 0.03, y[0] + 0.38], [y[1] - 0.38, y[1] - 0.03]].forEach(function (q) { box(faces, [x[0] + 0.04, x[1] - 0.04], q, [z, z + high - 0.1], cls, WHAT.wood, "-z+z"); });
      else [x[0] + 0.1, x[1] - 0.1].forEach(function (a) { [y[0] + 0.1, y[1] - 0.1].forEach(function (b) { box(faces, [a - 0.035, a + 0.035], [b - 0.035, b + 0.035], [z, z + high - 0.1], cls, WHAT.wood, "-z+z"); }); });
      tables.push([x[0], x[1], y[0], y[1], z + high]);
      stands.push([x[0], x[1], y[0], y[1]]);
    }
    /** A chair at `c`, its back away from `to`. */
    function chair(c, to) {
      var z = deckAt(c[0]), s = 0.23, back = [c[0] - to[0] * s, c[1] - to[1] * s];
      box(faces, [c[0] - s, c[0] + s], [c[1] - s, c[1] + s], [z + 0.41, z + 0.47], "leather", WHAT.wood);
      [-1, 1].forEach(function (a) { [-1, 1].forEach(function (b) { box(faces, [c[0] + a * s - (a > 0 ? 0.045 : 0), c[0] + a * s + (a > 0 ? 0 : 0.045)], [c[1] + b * s - (b > 0 ? 0.045 : 0), c[1] + b * s + (b > 0 ? 0 : 0.045)], [z, z + 0.41], "wood", WHAT.wood, "-z+z"); }); });
      var across = to[0] ? [[back[0] - 0.02, back[0] + 0.02], [c[1] - s, c[1] + s]] : [[c[0] - s, c[0] + s], [back[1] - 0.02, back[1] + 0.02]];
      box(faces, across[0], across[1], [z + 0.62, z + 0.92], "wood", WHAT.wood);
      [-1, 1].forEach(function (a) {
        var p = to[0] ? [[back[0] - 0.02, back[0] + 0.02], [c[1] + a * (s - 0.03) - 0.02, c[1] + a * (s - 0.03) + 0.02]] : [[c[0] + a * (s - 0.03) - 0.02, c[0] + a * (s - 0.03) + 0.02], [back[1] - 0.02, back[1] + 0.02]];
        box(faces, p[0], p[1], [z + 0.47, z + 0.62], "wood", WHAT.wood, "-z+z");
      });
      stands.push([c[0] - s, c[0] + s, c[1] - s, c[1] + s]);
    }
    /** A cot slung fore and aft at `c`, 1.9 m long and 0.76 broad unless told; `cover`, the class of
     *  a blanket on a shallower one. */
    function cot(c, long, half, cover) {
      long = (long || 1.9) / 2;
      half = half || 0.38;
      var what = cover ? "a cot" : WHAT.linen, z = deckAt(c[0]), x = [c[0] - long, c[0] + long], y = [c[1] - half, c[1] + half];
      box(faces, x, y, [z + (cover ? 0.74 : 0.62), z + 0.98], "linen", what);
      if (cover) box(faces, [x[0] + 0.5, x[1] - 0.03], [y[0] - 0.012, y[1] + 0.012], [z + 0.84, z + 1.0], cover, what, "-z");
      box(faces, [x[0] + 0.05, x[0] + 0.5], [y[0] + 0.07, y[1] - 0.07], [z + 0.98, z + 1.06], "linen", what, "-z");
      [x[0], x[1]].forEach(function (a) {
        [0.04 - half, 0, half - 0.04].forEach(function (d) {
          var p = [a, c[1] + d, z + 0.98], q = [a, c[1], headAt(a) - 0.1];
          faces.push({ pts: [[p[0], p[1] - 0.008, p[2]], [p[0], p[1] + 0.008, p[2]], [q[0], q[1] + 0.008, q[2]], [q[0], q[1] - 0.008, q[2]]], n: [a < c[0] ? -1 : 1, 0, 0], cls: "cord", what: what });
        });
      });
      tables.push([x[0], x[1], y[0], y[1], z + 0.98]);
      stands.push([x[0], x[1], y[0], y[1]]);
    }
    /** A lantern slung from the deck over at (x, y), its middle `down` under it: where it is. */
    function lantern(x, y, down) {
      var at = [x, y, headAt(x) - down];
      box(faces, [x - 0.08, x + 0.08], [y - 0.08, y + 0.08], [at[2] - 0.1, at[2] + 0.1], "lamp", WHAT.lamp);
      box(faces, [x - 0.1, x + 0.1], [y - 0.1, y + 0.1], [at[2] + 0.1, at[2] + 0.14], "iron", WHAT.lamp);
      box(faces, [x - 0.1, x + 0.1], [y - 0.1, y + 0.1], [at[2] - 0.13, at[2] - 0.1], "iron", WHAT.lamp);
      box(faces, [x - 0.006, x + 0.006], [y - 0.006, y + 0.006], [at[2] + 0.14, headAt(x) - 0.02], "iron", WHAT.lamp, "-z+z");
      return at;
    }
    return { solid: solid, table: table, chair: chair, cot: cot, lantern: lantern };
  }

  /** A mast, or any round timber that stands: its middle by height `x(z)`, off the middle line by `y`. */
  function round(faces, x, y, r, z0, z1, cls, what) {
    for (var k = 0; k < 10; k++) face((Math.PI * k) / 5, (Math.PI * (k + 1)) / 5);
    function face(p, q) {
      var m = (p + q) / 2;
      sheet(faces, [0, 1], [z0, z1], [], function (u, z) { var w = lerp(p, q, u); return [x(z) + r * Math.cos(w), y + r * Math.sin(w), z]; }, [Math.cos(m), Math.sin(m), 0], cls, what);
    }
  }
  function lerp(a, b, t) { return a + (b - a) * t; }

  // -- the light ------------------------------------------------------------------------------

  /** The day and the lamp at every corner of `faces` (`light`, above). */
  function lit(faces, rooms, ports, tables, lamp) {
    var S = rooms.shape, D = S.doors, sources = rooms.windows.slice(), half = S.side(-21.4, 3), lintel = S.deck(S.wall) + DOOR_M;
    ports.forEach(function (p) {
      var r = p.rect, x = (r[0] + r[1]) / 2, z = (r[2] + r[3]) / 2;
      sources.push({ at: [x, p.sign * S.lined(x, z), z], n: [0, -p.sign, 0], area: (r[1] - r[0]) * (r[3] - r[2]) * 0.6 });
    });
    /** Whether the way from `a` to `b` is clear of the walls, past the doors, and of the tables. */
    function clear(a, b, soft) {
      var d = sub(b, a), t, y, z, x;
      if (!rooms.cleared) {
        if ((a[0] - S.wall) * (b[0] - S.wall) < 0) {
          t = (S.wall - a[0]) / d[0];
          y = a[1] + d[1] * t;
          z = a[2] + d[2] * t;
          if (Math.abs(Math.abs(y) - D[0]) > D[1] / 2 || z > lintel) return 0;
        }
        if (a[0] > S.wall !== b[0] > S.wall || (a[0] > S.wall && b[0] > S.wall)) {
          if ((a[1] - S.partition) * (b[1] - S.partition) < 0) {
            x = a[0] + d[0] * ((S.partition - a[1]) / d[1]);
            if (x > S.wall) return 0;
          }
        }
      }
      // her side, between a gallery and the cabin
      var ao = Math.abs(a[1]) > half && a[0] < -20, bo = Math.abs(b[1]) > half && b[0] < -20;
      if (ao !== bo) {
        var s = (ao ? a[1] : b[1]) > 0 ? 1 : -1;
        t = (s * half - a[1]) / (d[1] || 1e-9);
        x = a[0] + d[0] * t;
        z = a[2] + d[2] * t;
        if (x < S.way[0] || x > S.way[1] || z > S.way[3]) return 0;
      } else if (ao && a[1] * b[1] < 0) return 0;
      if (soft) {
        for (var i = 0; i < tables.length; i++) {
          var T = tables[i];
          if ((a[2] - T[4]) * (b[2] - T[4]) >= 0) continue;
          t = (T[4] - a[2]) / d[2];
          x = a[0] + d[0] * t;
          y = a[1] + d[1] * t;
          if (x > T[0] && x < T[1] && y > T[2] && y < T[3]) return 0;
        }
      }
      return 1;
    }
    reckon(faces, {
      sources: sources, lamps: [lamp], tables: tables, clear: clear,
      room: function (m) {
        var out = Math.abs(m[1]) > half && m[0] < -20.5;
        // her walls down, the cabin's own light is lost by degrees in the gun deck
        var far = rooms.cleared ? Math.min(1, Math.max(0, (m[0] - S.wall) / (S.fore - S.wall))) : 0;
        return { back: out ? BACK.gallery : m[0] < S.wall || rooms.cleared ? lerp(BACK.cabin, BACK.gun_deck, far) : BACK.fore, lamp: m[0] < S.wall && !out ? 0.1 : 0.02 };
      },
      near: function (q) { return q[2] > S.head(Math.max(q[0], S.end)) - 0.3; },
    });
  }

  /** The day and the lamps at every corner of `faces` (`light`, at the head of this file). `o`:
   *  {sources (each window: its middle, the way it looks in, its area), lamps (each where it hangs, and
   *  4th its strength for 1), tables, clear (how much of the way between two places is open, past walls,
   *  and with its third argument past tables), room (by a face's middle: what the room gives back of its
   *  day, `back`, and of its lamps, `lamp`), near (whether a corner is close under the deck over)}. */
  function reckon(faces, o) {
    var tables = o.tables;
    faces.forEach(function (f) {
      var m = f.pts.reduce(function (a, p) { return [a[0] + p[0] / f.pts.length, a[1] + p[1] / f.pts.length, a[2] + p[2] / f.pts.length]; }, [0, 0, 0]);
      var here = o.room(m), back = here.back;
      f.light = f.pts.map(function (q) {
        if (f.glows) return [0.5, 1, 0]; // a fire's own light
        // a corner taken a little in from its own edge and off its face, so that it is in its own room
        var p = [q[0] + (m[0] - q[0]) * 0.1 + f.n[0] * 0.03, q[1] + (m[1] - q[1]) * 0.1 + f.n[1] * 0.03, q[2] + (m[2] - q[2]) * 0.1 + f.n[2] * 0.03], sum = 0;
        o.sources.forEach(function (w) {
          var d = sub(w.at, p), r2 = dot(d, d), r = Math.sqrt(r2), a = dot(d, f.n) / r, b = -dot(d, w.n) / r;
          // past the edge of its own face a little of the light still comes, given back from near by
          a = Math.max(a, 0) + 0.12 * Math.max(0, 1 - Math.abs(a));
          var open = a <= 0 || b <= 0 ? 0 : o.clear(p, w.at, true);
          if (!open) return;
          // the sky through the upper part of it, the sea through the lower
          sum += ((w.area * a * b) / (Math.PI * Math.max(r2, 0.25))) * (d[2] > 0 ? 1 : 0.7) * open;
        });
        // and under a table less of what the room gives back
        var under = tables.some(function (T) { return p[2] < T[4] - 0.02 && p[0] > T[0] - 0.05 && p[0] < T[1] + 0.05 && p[1] > T[2] - 0.05 && p[1] < T[3] + 0.05; }) ? 0.62 : 1;
        var by = 0;
        o.lamps.forEach(function (lamp) {
          var l = sub(lamp, p), ll = Math.sqrt(dot(l, l)), k = Math.max(dot(l, f.n) / (ll || 1), 0);
          by += o.clear(p, lamp, true) * (k * 0.85 + 0.15) / (1 + (ll * ll) / (LAMP_HALF_M * LAMP_HALF_M)) * (lamp.length > 3 ? lamp[3] : 1);
        });
        return [back * under + (1.12 - back) * (1 - Math.exp(-3.6 * sum)), by + here.lamp, f.cls === "lamp" ? 1 : o.near(q) ? -1 : 0];
      });
    });
  }

  // -- a person in them -----------------------------------------------------------------------

  /** Whether `eye` ([x, y, z] in her own axes) is within her captain's rooms. */
  function holds(rooms, eye) {
    var S = rooms.shape, G = S.gallery;
    if (eye[2] < S.deck(eye[0]) - 0.1 || eye[2] > S.head(Math.max(eye[0], S.stern(4) + 0.1)) + 0.05) return false;
    if (eye[0] > S.fore - 0.02 || eye[0] < S.stern(eye[2])) return false;
    if (Math.abs(eye[1]) < S.side(eye[0], eye[2])) return true;
    return Math.abs(eye[1]) < G.out && eye[0] > G.x[0] && eye[0] < G.x[1];
  }

  /** Which quarter gallery `at` is in: 1 the starboard, -1 the larboard, 0 neither. */
  function galleryOf(S, at) {
    return Math.abs(at[1]) > S.side(Math.max(at[0], S.stern(3.7) + 0.1), 3.7) ? Math.sign(at[1]) : 0;
  }

  /** Where the eye `at` is in them, in words. */
  function named(rooms, at) {
    var side = rooms && at ? galleryOf(rooms.shape, at) : 0;
    if (side) return "in her " + (side > 0 ? "starboard" : "larboard") + " quarter gallery";
    if (!rooms || !at || rooms.cleared) return "in her great cabin";
    return at[0] < rooms.shape.wall ? "in her great cabin" : at[1] < rooms.shape.partition ? "in her coach" : "in her captain's bed place";
  }

  /** Whether the eye at `eye` sees into them: from within, or from without on the side a window looks
   *  to, at whatever range (the owner's V-g93: nothing seen goes out). */
  function sees(rooms, eye) {
    if (holds(rooms, eye)) return true;
    var S = rooms.shape, G = S.gallery;
    if (rooms.cleared && eye[0] > S.fore - 0.1 && eye[0] < 2 && eye[2] > S.deck(eye[0]) && eye[2] < S.head(Math.min(eye[0], -3)) + 0.3) return true;
    return eye[0] < S.stern(3.3) - OUT_M || Math.abs(eye[1]) > G.out + OUT_M;
  }

  /** Where a person's glass is put to look from `eye` along `way` (a unit vector, her axes): to the
   *  pane of the window he looks at, between its bars, as he would put it; null where he looks at no
   *  window of the room he is in. What is hidden from it then is what the hull hides. */
  function toPane(rooms, eye, way) {
    var S = rooms.shape, side = galleryOf(S, eye), best = null;
    rooms.panes.forEach(function (p) {
      var across = p.n[0] < -0.5, o = p.pts[0], a = sub(p.pts[1], o), b = sub(p.pts[3], o), to = dot(way, p.n);
      // the stern's from the cabin, a gallery's own from that gallery
      if (across ? side || (eye[0] > S.wall && !rooms.cleared) : side !== Math.sign(p.n[1])) return;
      var t = dot(sub(o, eye), p.n) / to;
      if (to < 0.05 || t < 0 || (best && t > best.t)) return;
      var q = [eye[0] + way[0] * t - o[0], eye[1] + way[1] * t - o[1], eye[2] + way[2] * t - o[2]];
      var u = dot(q, a) / dot(a, a), v = dot(q, b) / dot(b, b);
      if (u < -TUBE_BY || u > 1 + TUBE_BY || v < -TUBE_BY || v > 1 + TUBE_BY) return;
      u = between(u, across ? PANES[0] : 2);
      v = between(v, PANES[1]);
      best = { t: t, at: [0, 1, 2].map(function (i) { return o[i] + a[i] * u + b[i] * v - p.n[i] * TUBE_IN_M; }) };
    });
    return best && best.at;
  }
  /** `u` of a window's breadth or height, kept clear of its `n` panes' bars. */
  function between(u, n) {
    var i = Math.min(n - 1, Math.max(0, Math.floor(u * n)));
    return Math.min((i + 0.7) / n, Math.max((i + 0.3) / n, u));
  }

  /** What of her is over these rooms, as `ShipGL` has it to keep her cloth out of them: [their after
   *  end, their fore, the quarterdeck's height at x 0, their half breadth at their after end, how that
   *  deck rises with x, how their half breadth grows with it]. */
  function under(rooms) {
    var S = rooms.shape, a = S.stern(3.7), b = S.fore, za = S.head(a) + PLANK_M, up = (S.head(b) + PLANK_M - za) / (b - a);
    // within her side from end to end: it is a curve that bows out from the line between its ends
    var half = function (x) { return Math.min(S.side(x, 3), S.side(x, 4)) - 0.1; }, end = Math.max(a, S.end), grows = (half(b) - half(end)) / (b - end);
    return [a, b, za - up * a, half(b) - grows * (b - a), up, grows];
  }

  /** Where a person stands as they come in: abaft the doors, by the table, the windows before them. */
  function start(rooms) {
    return stand(rooms, -19.95, 1.15);
  }
  function stand(rooms, x, y) {
    var S = rooms.shape;
    return [x, y, S.deck(Math.max(x, S.end)) + EYE_M];
  }

  /** Whether a person may be at (x, y): on a deck of theirs, clear of its walls and of what stands on
   *  it, or leaning over the lockers to the glass. */
  function may(rooms, x, y) {
    var S = rooms.shape, G = S.gallery, D = S.doors, a = Math.abs(y), B = BODY_M;
    if (!rooms.cleared && (rooms.stands || []).some(function (t) { return x > t[0] - 0.1 && x < t[1] + 0.1 && y > t[2] - 0.1 && y < t[3] + 0.1; })) return false;
    var side = S.side(Math.max(x, S.stern(3.7) + 0.3), 3.7) - LINING_M - B;
    // in a gallery, or in its door
    if (a > side) {
      var door = x > S.way[0] + 0.12 && x < S.way[1] - 0.12;
      return a < G.out - 0.2 && (door || (a > S.side(Math.max(x, S.stern(3.7) + 0.1), 3.7) + 0.12 && x > G.x[0] + 0.5 && x < G.x[1] - 0.3));
    }
    if (x < S.stern(3.7) + LINING_M + 0.22 || x > S.fore - B) return false;
    if (rooms.cleared) return true;
    var inDoor = Math.abs(a - D[0]) < D[1] / 2 - 0.15;
    if (Math.abs(x - S.wall) < B) return inDoor;
    return x < S.wall || Math.abs(y - S.partition) > B;
  }

  /** A step of (dx, dy) from `from` ([x, y, z]), along what stops it: where it ends. */
  function walk(rooms, from, dx, dy) {
    within(rooms, rooms.open || []);
    var n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / 0.05)), x = from[0], y = from[1];
    for (var i = 0; i < n; i++) {
      var u = x + dx / n, v = y + dy / n;
      if (may(rooms, u, v)) { x = u; y = v; }
      else if (may(rooms, u, y)) x = u;
      else if (may(rooms, x, v)) y = v;
      else break;
    }
    return stand(rooms, x, y);
  }

  // what the rooms below her cabin are made with too (`client/below.js`)
  var make = { at: at, sub: sub, dot: dot, unit: unit, steps: steps, lerp: lerp, sheet: sheet, box: box, leaves: leaves, round: round, mastIn: mastIn, joiner: joiner, reckon: reckon, PLANK_M: PLANK_M, BEAM_DEEP_M: BEAM_DEEP_M, BEAM_WIDE_M: BEAM_WIDE_M, BEAM_APART_M: BEAM_APART_M, LINING_M: LINING_M, LAP_M: LAP_M, EYE_M: EYE_M, BODY_M: BODY_M, DOOR_M: DOOR_M };

  return { make: make, of: of, within: within, holds: holds, named: named, sees: sees, under: under, start: start, walk: walk, may: may, toPane: toPane, opensIn: opensIn };
});
