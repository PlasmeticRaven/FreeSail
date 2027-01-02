/* rooms.js: her captain's rooms, for the WebGL view alone (package 135, the trial of a richer view on
 * the 36-gun frigate, step 4; the owner's V-g85: "a cabin interior and view with the stern windows
 * and galleries"; docs/design/Plan-Package135-Frigate.md). Pure geometry, in her own metres (x
 * ahead, y to starboard, z up from her water), for a ship whose file gives them (the hull's
 * `cabin_m`).
 *
 * - `of(graph, skeleton, cleared)`: what of them is seen from without, and always drawn: {key,
 *   shell (faces {pts, n, cls, what}: her quarter galleries with their lights, her skylight and the bars
 *   of every window), holes (what is cut of her stern, her sides and her deck: `ShipGL.cutOut`'s), panes (the glass,
 *   each {pts, n}, and the blinds behind her open ports, drawn while the rooms are not), undrawn (the
 *   plain view's marks and boxes these stand in place of), lit (a port with a room behind it)}.
 *   `cleared`: she is cleared for action, her bulkheads down and her cabin's furniture struck below.
 * - `within(rooms)`: the rooms themselves, made when first looked into: {faces, each of its corners
 *   with the day's light and the lamp's that reach it (`light`: [day, lamp, 1 on the lamp itself and -1
 *   close under the deck over]), lamp (where it hangs)}.
 * A ship of the line has besides her wardroom (the hull's `wardroom_m`), the officers' mess under her
 * captain's rooms with the lower row of her windows: one room, `rooms.under`, alike in all this to
 * them (`mess`), with guns in it, a long table, and the pantries built about the mizen. The guns that stand
 * in such a ship's rooms have nothing put where they are, and her coach, where her file gives no
 * partition, is the whole breadth of her.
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
  if (typeof module === "object" && module.exports) module.exports = factory(require("./projection.js"), require("./galleries.js"));
  else root.Rooms = factory(root.Projection, root.Galleries);
})(typeof self !== "undefined" ? self : this, function (Projection, Galleries) {
  "use strict";
  // her timbers as `inside.js` has them, and the thickness of her side and her stern to the lining
  // (judgement)
  var PLANK_M = 0.08, BEAM_DEEP_M = 0.2, BEAM_WIDE_M = 0.22, BEAM_APART_M = 1.3, LINING_M = 0.14;
  // how many panes a window is across and up, and how deep the glass stands within her planking
  var PANES = Galleries.PANES, GLASS_IN_M = 0.05;
  // doors: their height; the lockers under the stern lights: their height, and how far the seat runs
  // in over the deck; the rail round the walls and its height (judgement, all)
  var DOOR_M = 1.84, LOCKER_M = 0.46, RAIL_AT_M = 0.84, RAIL_M = 0.06;
  // how far one surface is carried behind another that it meets, so that no light shows between
  var LAP_M = 0.03;
  // a person's glass at a window: how far within the pane it is put, and by how much of the window's
  // breadth and height he may look past its frame and still be taken to look out of it (judgement)
  var TUBE_IN_M = 0.03, TUBE_BY = 0.12;
  // how high a low gallery's ceiling goes up into its roof at her side (`Galleries`' own, less its boards)
  var VAULT_M = 0.33;
  var ROUND_M = 0.35; // how much of a finishing's fore end comes round into her side
  // a skylight: the thickness of its coaming, how steeply its two lids slope up to the ridge, the breadth
  // of a pane, and how far the day in the well of it falls short of the open sky's (judgement, all)
  var COAMING_M = 0.06, LID_RISES = 0.55, LID_PANE_M = 0.24, WELL_DAY = 0.5;
  // in a cabin with no stern windows, how deep the lockers are to the bulkhead abaft them
  var SEAT_M = 0.5;
  // how far under the deck over a person's eye is at the highest
  var STOOP_M = 0.1;
  // the longest piece the light is reckoned over
  var PIECE_M = 0.4;
  // how far abaft or outside of her windows the eye is when it looks in by them
  var OUT_M = 0.1;
  // what a room gives back of its own light, by the room: the cabin, a gallery, the rooms before it
  var BACK = { cabin: 0.46, gallery: 0.5, fore: 0.26, gun_deck: 0.18 };
  // how far apart the balusters of a stern gallery stand (judgement)
  var BALUSTER_M = 0.24;
  // what of a room a gun takes, run in and secured: to each side of its port, and in from her side
  // (judgement)
  var GUN_M = [0.5, 2.9];
  // the wardroom's table: its breadth and its height, and how far apart men sit at it (judgement)
  var MESS_M = [1.0, 0.76], SEAT_M = 0.72;
  // the lamp: lit by night, the height it hangs at, and the distance at which its light is halved
  var LAMP_HALF_M = 2.6;
  // a lower mast's radius for its length, as `inside.js` has it
  var MAST_RADIUS = 1 / 72;
  var EYE_M = Projection.EYE_ABOVE_DECK_M || 1.65, BODY_M = 0.28;

  var WHAT = {
    panel: "the cabin's side", dado: "the cabin's side", rail: "the cabin's side", head: "the deck over, from beneath", beam: "a deck beam",
    boards: "the deck", light_square: "a painted floor cloth", dark_square: "a painted floor cloth", door: "a door", locker: "a locker under the stern windows",
    seat: "a locker under the stern windows", wood: "furniture", leather: "furniture", chart: "a chart", lamp: "a lamp", cover: "the cover of the rudder's head", skylight: "her skylight",
    linen: "the captain's cot", walk: "her stern gallery", breast: "her stern gallery's rail", pantry: "the officers' pantry", captains_pantry: "the captain's pantry", mess: "the wardroom's table", mast: "the mizzen mast", sash: "a window's bars", gallery: "her quarter gallery", finishing: "the finishing under her quarter gallery", board: "her stern", rails: "a rail of hers",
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

  /** The deck of `decks` that is next over the one named `on` at `x`; null for none. */
  function deckOver(decks, on, x) {
    var z = at(decks[on], x), best = null;
    Object.keys(decks).forEach(function (w) {
      var D = decks[w], h = at(D, x);
      if (w !== on && D[0][0] <= x && D[D.length - 1][0] >= x && h > z + 1 && (!best || h < at(best, x))) best = D;
    });
    return best;
  }

  /** The figures every part of this is made by, from her file and her drawn side. The rooms are on the
   *  deck her file names (`cabin_m`'s `deck`; her upper deck where it names none), under the one next
   *  over it, and have that row of her stern's windows and that tier of her galleries whose height is
   *  between the two; or, under a flush deck, a skylight in it (`cabin_m`'s `skylight`: its after end and
   *  its fore end, its half breadth, and its coaming's height over the deck), or both. */
  function shapeOf(graph, skeleton, C, mess) {
    var hull = graph.hull, P = hull.profile, side = Projection.drawnSideAt(hull), stern = P.form.stern;
    var on = (C.deck || ["upper"])[0], decks = P.decks_m || {}, low = decks[on], walls = (hull.bulkheads_m || {})[on] || [];
    var over = low && deckOver(decks, on, C.wall[0]);
    if (!low || !over || !walls.length) return null;
    var between = function (z) { return z > at(low, C.wall[0]) + 0.3 && z < at(over, C.wall[0]); };
    var band = -1, Q = Galleries.tiers(hull).filter(function (T) { return between((T.lights[0][2] + T.lights[0][3]) / 2); })[0] || null;
    (stern.lights_m || []).forEach(function (b, k) { if (between((b[0] + b[1]) / 2)) band = k; });
    if (band < 0 && !C.skylight) return null;
    var line = P.stern_m.map(function (p) { return [p[1], p[0]]; }).filter(function (p, i, all) { return !i || p[0] > all[i - 1][0]; });
    var end = C.lockers ? C.lockers[0] : low[0][0];
    var S = {
      wall: C.wall[0], fore: Math.min.apply(null, walls), partition: C.partition ? C.partition[0] : null, doors: C.doors, cover: C.rudder_head || null, on: on, band: band,
      mess: !!mess, pantries: C.pantries || null,
      end: end, // where the lockers begin: the deck's after end, or as her file has it
      deck: function (x) { return at(low, x); },
      head: function (x) { return at(over, x) - PLANK_M; },
      over: over[over.length - 1][0], // the fore end of the deck over, where the waist is open
      side: side,
      // the stern's line at a height, its outside and the lining; with no windows in it, a bulkhead
      // abaft the lockers
      // (or the bulkhead before her open stern gallery, which has the windows)
      stern: function (z) { return C.stern_gallery ? C.stern_gallery[0] : band < 0 ? Math.max(at(line, z), end - SEAT_M - LINING_M) : at(line, z); },
      // where the lining of her side stands: within the side, and aft where the stern closes it; a little
      // deeper on a deck above her upper, whose side the view lays in large pieces at her quarter, up to
      // 14.3 cm within its own line (the razee's); and a wardroom's deeper again, where one looks along
      // her side and a shut port's outline, drawn 12 cm nearer, would show through it
      lined: function (x, z) { return Math.max(side(x, z) - LINING_M - (mess ? 0.1 : on === "upper" ? 0 : 0.03), 0); },
      // her quarter galleries' shape (`Galleries`), their ends along her and their widest half breadth
      gallery: Q && { form: Q, x: Q.ends, out: Q.most },
    };
    // the mast that comes down through them, which the view draws from the quarterdeck up
    S.mast = mastIn(skeleton, S.wall, S.fore, S.head);
    // a ship of the line's guns, where they stand in these rooms: [x0, x1, y0, y1]
    S.guns = !hull.wardroom_m ? [] : [].concat.apply([], (graph.ports || []).filter(function (p) { return p.deck === on && p.x_m < S.fore; }).map(function (p) {
      return [1, -1].filter(function (sign) { return p.guns && (p.guns[sign > 0 ? "starboard" : "larboard"] || p.guns.both); }).map(function (sign) {
        var y = side(p.x_m, p.sill_m);
        return [p.x_m - GUN_M[0], p.x_m + GUN_M[0], sign > 0 ? y - GUN_M[1] : -y, sign > 0 ? y : GUN_M[1] - y];
      });
    }));
    // where a person's eye is right aft, and the height of the deck over there
    S.eye = tenth(S.deck(S.end) + 1.6);
    S.high = tenth(S.head(S.end));
    S.sternLights = band < 0 ? [] : Galleries.sternLights(stern.lights_m[band]);
    S.walk = C.stern_gallery ? { rail: C.stern_gallery[1], stern: function (z) { return at(line, z); } } : null;
    S.sky = C.skylight ? skyOf(C.skylight, function (x) { return at(over, x); }) : null;
    S.galleryLights = Q ? Q.lights : [];
    // a door's height, where the deck over leaves it that
    S.door = Math.min(DOOR_M, cm(Math.min(S.head(S.wall) - S.deck(S.wall), S.head(S.fore) - S.deck(S.fore)) - 0.1));
    if (!Q) return S;
    // the door into each gallery, in her side, where there is a floor beyond it
    var fore = Math.min(Q.ring(0, 1).x[1], Q.x(Q.edge(Q.top - 0.15), Q.top - 0.15)) - 0.12;
    // a wardroom's deck lies as low as the gallery's finishing, which has come round into her side at its
    // fore end: the door's foot stands abaft of that
    if (mess) fore = Math.min(fore, Q.ring(0, 1).x[1] - ROUND_M);
    S.way = [fore - 0.7, fore, S.deck(fore - 0.35) + 0.02, S.deck(fore - 0.35) + S.door + 0.04];
    // one that lies low for her deck, its ceiling under the door's head: it is open up into its roof, the
    // door is as low as that leaves it, and one steps down to its own floor (the razee's)
    if (S.way[3] > Q.high(fore, Q.top - 0.06) + 0.2) {
      S.low = Q.ring(0, 0.96).v;
      // and it stands abaft where the roof has come round into her side, at the door's own height
      fore = Math.min(fore, Q.x(Q.edge(Q.top), Q.top + VAULT_M) - 0.12);
      S.way = [fore - 0.7, fore, S.deck(fore - 0.35) + 0.02, Math.min(S.way[3], cm(Q.high(fore, Q.top + VAULT_M - 0.06) - 0.04))];
    }
    return S;
  }

  /** Her skylight's figures, from her file's `c`: its ends along her, its half breadth, the height its
   *  coaming rises to and its ridge's, and its two lids, each with the glass's `place` by (x, how far up
   *  the slope) and the way it faces. */
  function skyOf(c, deck) {
    var high = cm(Math.max(deck(c[0]), deck(c[1])) + c[3]), rise = c[2] * LID_RISES, slope = Math.hypot(c[2], rise);
    return {
      x: [c[0], c[1]], half: c[2], deck: deck, high: high, ridge: high + rise, slope: slope,
      panes: [Math.max(1, Math.round((c[1] - c[0]) / LID_PANE_M)), Math.max(1, Math.round(slope / 0.35))],
      lids: [1, -1].map(function (sign) {
        return { n: [0, (sign * rise) / slope, c[2] / slope], place: function (x, v) { return [x, sign * c[2] * (1 - v / slope), high + (rise * v) / slope]; } };
      }),
    };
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

  function bars(faces, w, place, n, panes) { Galleries.bars(faces, w, place, n, panes, WHAT.sash); }

  var KEPT = typeof WeakMap === "function" ? new WeakMap() : null; // once a hull, cleared or not

  function of(graph, skeleton, cleared) {
    var hull = graph.hull;
    if (!hull.cabin_m || !hull.profile || !hull.profile.form || !hull.profile.form.stern) return null;
    var kept = (KEPT && KEPT.get(hull)) || {}, key = cleared ? "cleared" : "rooms";
    if (kept[key]) return kept[key];
    var S = shapeOf(graph, skeleton, hull.cabin_m), W = S && hull.wardroom_m ? shapeOf(graph, skeleton, hull.wardroom_m, true) : null;
    if (!S) return null;
    var all = [S].concat(W || []), shell = [];
    // her bulkheads come down where they stand on a deck with guns (`cleared`), and no other's
    var down = function (s) { return !!cleared && ((hull.profile.ports_m || {})[s.on] || []).length > 0; };
    // her galleries and her stern from without, all but the windows these rooms have
    Galleries.outsides(shell, hull, { tiers: all.map(function (s) { return s.gallery ? s.gallery.form.index : -1; }), bands: all.map(function (s) { return s.band; }) }, WHAT);
    kept[key] = roomsOf(graph, S, key, down(S), shell);
    if (W) {
      kept[key].under = roomsOf(graph, W, "wardroom " + key, down(W), []);
      kept[key].under.mess = true;
    }
    if (KEPT) KEPT.set(hull, kept);
    return kept[key];
  }

  /** The rooms of the shape `S` as they are seen from without, their faces put to `shell`. */
  function roomsOf(graph, S, key, cleared, shell) {
    var holes = [], panes = [], Q = S.gallery && S.gallery.form;
    // the stern lights: cut from her stern, their glass a little within it, their bars
    var first = S.sternLights[0] || [0, 0, 0, 1], foot = first[2], top = first[3];
    var inward = unit([top - foot, 0, S.stern(foot) - S.stern(top)]); // forward, and up, for the stern leans out
    S.sternLights.forEach(function (w) {
      holes.push({ across: true, quad: [[w[0], w[2]], [w[1], w[2]], [w[1], w[3]], [w[0], w[3]]] });
      var place = function (y, z) { return [S.stern(z) + GLASS_IN_M, y, z]; };
      bars(shell, w, place, [-inward[0], 0, -inward[2]], PANES);
      panes.push({ pts: [place(w[0], w[2]), place(w[1], w[2]), place(w[1], w[3]), place(w[0], w[3])], n: [-inward[0], 0, -inward[2]] });
      // the sides of the opening, from her planking to the lining
      reveal(shell, [[w[0], w[2]], [w[1], w[2]], [w[1], w[3]], [w[0], w[3]]], function (y, z) { return [S.stern(z), y, z]; }, function (y, z) { return [S.stern(z) + LINING_M, y, z]; }, [[0, 0, 1], [0, -1, 0], [0, 0, -1], [0, 1, 0]]);
    });
    if (Q) [1, -1].forEach(function (sign) {
      Q.lights.forEach(function (w) {
        var glass = Galleries.lightOf(Q, sign, w, GLASS_IN_M * 0.6), quad = [[w[0], w[2]], [w[1], w[2]], [w[1], w[3]], [w[0], w[3]]];
        bars(shell, w, glass.place, glass.n, [2, PANES[1]]);
        panes.push({ pts: quad.map(function (p) { return glass.place(p[0], p[1]); }), n: glass.n });
        reveal(shell, quad, function (u, v) { return Q.point(sign, u, v); }, function (u, v) { return Q.point(sign, u, v, Galleries.THICK_M); }, [[0, 0, 1], [-1, 0, 0], [0, 0, -1], [1, 0, 0]]);
      });
      // and the way in from the cabin, through her side
      holes.push({ sign: sign, quad: [[S.way[0], S.way[2]], [S.way[1], S.way[2]], [S.way[1], S.way[3]], [S.way[0], S.way[3]]] });
    });
    if (S.sky) skylight(shell, holes, panes, S.sky);
    if (S.walk) sternGallery(shell, holes, S);
    // the doors of the fore bulkhead as they are seen from the gun deck, shut
    if (!cleared) [-1, 1].forEach(function (sign) {
      var g = [sign * S.doors[0] - S.doors[1] / 2, sign * S.doors[0] + S.doors[1] / 2], z0 = S.deck(S.fore) + 0.01;
      leaves(shell, S.fore + 0.025, g, z0, 1, S.door);
      [[g[0] - 0.07, g[0], z0, z0 + S.door + 0.07], [g[1], g[1] + 0.07, z0, z0 + S.door + 0.07], [g[0], g[1], z0 + S.door, z0 + S.door + 0.07]].forEach(function (f) {
        box(shell, [S.fore, S.fore + 0.045], [f[0], f[1]], [f[2], f[3]], "beam", WHAT.door, "-x");
      });
    });
    // the captain's pantry, built out from the wardroom's wall about the mizen
    if (S.pantries && !cleared) box(shell, [S.fore, S.pantries[1]], [-S.pantries[2], S.pantries[2]], [S.deck(S.pantries[1]) - 0.05, S.head(S.fore)], "panel", WHAT.captains_pantry, "-x-z+z");
    return { key: key, shape: S, cleared: !!cleared, shell: shell, holes: holes, panes: panes, windows: windowsOf(S), made: null, graph: graph };
  }

  /** Her open stern gallery from without: her stern cut away from its floor to the deck over, as broad as her
   *  row of windows and a little more; the bulkhead before it, with the cabin's windows in it; its floor, its
   *  ends and what is over it; and the rail with its balusters along her stern (the *Elephant*'s quarterdeck,
   *  ZAZ1247's reverse, and ZAZ1359, for the gallery and the rail's height; the balusters are judgement). */
  function sternGallery(shell, holes, S) {
    var W = S.walk, x = S.stern(0), wide = S.sternLights[S.sternLights.length - 1][1] + 0.22, z0 = S.deck(S.end) + 0.04, z1 = S.head(S.end) - 0.04, k;
    holes.push({ across: true, quad: [[-wide, z0], [wide, z0], [wide, z1], [-wide, z1]] });
    sheet(shell, [-wide, wide], [z0, z1], S.sternLights, function (y, z) { return [x, y, z]; }, [-1, 0, 0], "panel", WHAT.walk, 0.8);
    [[z0, 1, "boards"], [z1, -1, "deckhead"]].forEach(function (e) {
      sheet(shell, [0, 1], [-wide, wide], [], function (t, y) { return [lerp(W.stern(e[0]), x, t), y, e[0]]; }, [0, 0, e[1]], e[2], WHAT.walk, 0.8);
    });
    [1, -1].forEach(function (s) {
      sheet(shell, [0, 1], [z0, z1], [], function (t, z) { return [lerp(W.stern(z), x, t), s * wide, z]; }, [0, -s, 0], "panel", WHAT.walk, 0.8);
    });
    // the rail, and the balusters under it, as they stand on her stern's own slope
    var at = function (z) { return W.stern(z) + 0.02; }, many = Math.round((2 * wide) / BALUSTER_M);
    box(shell, [at(W.rail), at(W.rail) + 0.12], [-wide, wide], [W.rail - 0.07, W.rail], "moulding", WHAT.breast, "-y+y");
    box(shell, [at(z0), at(z0) + 0.1], [-wide, wide], [z0, z0 + 0.05], "moulding", WHAT.breast, "-y+y-z");
    for (k = 1; k < many; k++) {
      var y = -wide + (2 * wide * k) / many, a = at(z0 + 0.05), b = at(W.rail - 0.07), h = 0.022;
      [[-h, -1, 0], [h, 1, 0]].forEach(function (e) {
        shell.push({ pts: [[a, y + e[0], z0 + 0.05], [a + 0.05, y + e[0], z0 + 0.05], [b + 0.05, y + e[0], W.rail - 0.07], [b, y + e[0], W.rail - 0.07]], n: [0, e[1], 0], cls: "moulding", what: WHAT.breast });
      });
      [[0, -1], [0.05, 1]].forEach(function (e) {
        shell.push({ pts: [[a + e[0], y - h, z0 + 0.05], [a + e[0], y + h, z0 + 0.05], [b + e[0], y + h, W.rail - 0.07], [b + e[0], y - h, W.rail - 0.07]], n: [e[1], 0, 0], cls: "moulding", what: WHAT.breast });
      });
    }
  }

  /** Her skylight `K` from without: its coaming and its two gables, the bars of its lids and their glass,
   *  and the hole it stands over in her deck. */
  function skylight(shell, holes, panes, K) {
    var x = K.x, h = K.half, c = COAMING_M, out = [x[0] - c, x[1] + c], low = Math.min(K.deck(x[0]), K.deck(x[1])) - 0.01;
    holes.push({ down: true, z: (K.deck(x[0]) + K.deck(x[1])) / 2, quad: [[x[0], -h], [x[1], -h], [x[1], h], [x[0], h]] });
    box(shell, out, [-h - c, h + c], [low, K.high], "gallery", WHAT.skylight, "-z+z");
    sheet(shell, out, [-h - c, h + c], [[x[0], x[1], -h, h]], function (a, b) { return [a, b, K.high]; }, [0, 0, 1], "gallery", WHAT.skylight, 9);
    [[x[0], -1], [x[1], 1]].forEach(function (e) {
      [1, -1].forEach(function (way) {
        var X = e[0] + (e[1] * way > 0 ? e[1] * c * 0.5 : 0);
        [-1, 1].forEach(function (s) { shell.push({ pts: [[X, 0, K.high], [X, s * h, K.high], [X, 0, K.ridge], [X, 0, K.ridge]], n: [e[1] * way, 0, 0], cls: "gallery", what: WHAT.skylight }); });
      });
    });
    K.lids.forEach(function (L) {
      var w = [x[0], x[1], 0, K.slope];
      bars(shell, w, L.place, L.n, K.panes);
      panes.push({ pts: [L.place(w[0], 0), L.place(w[1], 0), L.place(w[1], w[3]), L.place(w[0], w[3])], n: L.n, up: true });
    });
    box(shell, out, [-0.04, 0.04], [K.ridge - 0.02, K.ridge + 0.04], "gallery", WHAT.skylight);
  }

  /** A pair of doors shut in the gap `g` ([y0, y1]) of a wall across her, seen from the side `way`. */
  function leaves(faces, x, g, z0, way, high) {
    high = high || DOOR_M;
    var mid = (g[0] + g[1]) / 2;
    [[g[0], mid], [mid, g[1]]].forEach(function (l) {
      sheet(faces, [l[0] + 0.01, l[1] - 0.01], [z0, z0 + high], [], function (y, z) { return [x, y, z]; }, [way, 0, 0], "door", null, 0.5);
      [[0.06, 0.42], [0.5, 0.94]].forEach(function (s) {
        sheet(faces, [l[0] + 0.1, l[1] - 0.1], [z0 + high * s[0], z0 + high * s[1]], [], function (y, z) { return [x + way * 0.012, y, z]; }, [way, 0, 0], "panel", WHAT.door, 0.5);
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

  /** What gives the rooms their day: each window's middle, its size, the way it looks in, and which
   *  room it is in. */
  function windowsOf(S) {
    var out = [], Q = S.gallery && S.gallery.form;
    S.sternLights.forEach(function (w) {
      // in four, so that the light near them is even
      [0.25, 0.75].forEach(function (a) {
        [0.25, 0.75].forEach(function (b) {
          var z = w[2] + (w[3] - w[2]) * b;
          out.push({ at: [S.stern(z) + LINING_M, w[0] + (w[1] - w[0]) * a, z], n: [1, 0, 0], area: ((w[1] - w[0]) * (w[3] - w[2])) / 4 });
        });
      });
    });
    if (S.sky) {
      // in four too, each looking down from where her deck's underside is
      var K = S.sky, long = K.x[1] - K.x[0];
      [0.25, 0.75].forEach(function (a) {
        [-0.5, 0.5].forEach(function (b) {
          var x = K.x[0] + long * a;
          out.push({ at: [x, K.half * b, S.head(x)], n: [0, 0, -1], area: (long * K.half) / 2 });
        });
      });
    }
    if (Q) [1, -1].forEach(function (sign) {
      Q.lights.forEach(function (w) {
        var n = Galleries.lightOf(Q, sign, w, 0).n;
        out.push({ at: Q.point(sign, (w[0] + w[1]) / 2, (w[2] + w[3]) / 2, 0.08), n: [-n[0], -n[1], -n[2]], area: (w[1] - w[0]) * (w[3] - w[2]), gallery: sign });
      });
    });
    return out;
  }

  // -- the rooms from within ------------------------------------------------------------------

  /** Whether the open port `h` is one of these rooms', on their own deck: those of the deck over stand over
   *  them, at the same places along her. */
  function opensIn(rooms, h) {
    return h.deck === rooms.shape.on && h.quad[0][0] < rooms.shape.fore;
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
    var S = rooms.shape, faces = [], Q = S.gallery && S.gallery.form, ports = portsIn(rooms, open), tables = [], stands = [], deckAt = function (x) { return S.deck(Math.max(x, S.end)); };
    var ends = S.mess ? [S.fore] : [S.wall, S.fore], put = joiner(faces, tables, stands, deckAt, S.head);
    S.guns.forEach(function (g) { stands.push(g); });

    /** The lining of her side from `x0` to `x1`, each side, its rail and what is under it. */
    function lining(x0, x1, zone) {
      [1, -1].forEach(function (sign) {
        var here = ports.filter(function (p) { return p.sign === sign && p.rect[0] > x0 && p.rect[1] < x1; }), way = zone === "cabin" && S.way;
        var cut = (way ? [[way[0], way[1], 0, 1]] : []).concat(here.map(function (p) { return [p.rect[0], p.rect[1], 0, 1]; }));
        // in the height's own share, from the deck to the deck over, so that its edges follow both
        var place = function (x, t) { var z = deckAt(x) + (S.head(x) - deckAt(x)) * t; return [x, sign * S.lined(x, z), z]; };
        var share = function (x, z) { return (z - deckAt(x)) / (S.head(x) - deckAt(x)); };
        var holes = (way ? [[way[0], way[1], -0.01, share((way[0] + way[1]) / 2, way[3])]] : []).concat(here.map(function (p) {
          var m = (p.rect[0] + p.rect[1]) / 2;
          return [p.rect[0], p.rect[1], share(m, p.rect[2]), share(m, p.rect[3])];
        }));
        var r = RAIL_AT_M / (S.head(x0) - deckAt(x0));
        var n = unit([(S.side(x1, 3) - S.side(x0, 3)) / (x0 - x1 || 1) * -1 * 0, -sign, 0]);
        var first = faces.length;
        sheet(faces, [x0, x1], [0, r], holes, place, n, "dado");
        sheet(faces, [x0, x1], [r, 1], holes, place, n, "panel");
        faces.slice(first).forEach(function (f) { f.lining = true; }); // never seen from behind (`ShipGL`)
        var clear = steps(x0, x1, [].concat.apply([], cut.map(function (c) { return [c[0], c[1]]; })), S.mess ? PIECE_M : 9), i; // a wardroom's as long as her side curves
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
    var aftTop = S.stern(S.high) + LINING_M, long = [aftTop, S.fore];
    var K = S.sky, edge = function (x, z) { return S.lined(Math.max(x, S.stern(z) + 0.05), z) + LAP_M; };
    (K ? [[long[0], K.x[0]], [K.x[1], long[1]]] : [long]).forEach(function (run) {
      sheet(faces, run, [-1, 1], [], function (x, t) { var z = S.head(x); return [x, t * edge(x, z), z]; }, [0, 0, -1], "head");
    });
    if (K) {
      // her deck's underside at each side of the skylight, and the well of it up to the glass
      [1, -1].forEach(function (sign) {
        sheet(faces, K.x, [0, 1], [], function (x, t) { var z = S.head(x); return [x, sign * lerp(K.half, edge(x, z), t), z]; }, [0, 0, -1], "head");
      });
      var well = faces.length, low = Math.min(S.head(K.x[0]), S.head(K.x[1])) - BEAM_DEEP_M;
      [1, -1].forEach(function (sign) {
        sheet(faces, K.x, [0, 1], [], function (x, t) { return [x, sign * K.half, lerp(low, K.high, t)]; }, [0, -sign, 0], "rail", WHAT.skylight);
      });
      K.x.forEach(function (x, i) {
        sheet(faces, [-K.half, K.half], [low, K.high], [], function (y, z) { return [x, y, z]; }, [i ? -1 : 1, 0, 0], "rail", WHAT.skylight);
      });
      faces.slice(well).forEach(function (f) { f.well = true; });
      // and the timbers about it under her deck, as deep as her beams, their tops within its planks
      var c = COAMING_M + 0.01, h = K.half, top = function (x) { return S.head(x) + 0.03; };
      box(faces, [K.x[0] - c, K.x[0]], [-h - c, h + c], [low, top(K.x[0])], "head", WHAT.beam, "+x+z");
      box(faces, [K.x[1], K.x[1] + c], [-h - c, h + c], [low, top(K.x[1])], "head", WHAT.beam, "-x+z");
      [1, -1].forEach(function (sign) {
        sheet(faces, K.x, [0, 1], [], function (x, t) { return [x, sign * (h + c), lerp(low, top(x), t)]; }, [0, sign, 0], "head", WHAT.beam);
        sheet(faces, K.x, [0, 1], [], function (x, t) { return [x, sign * (h + c * t), low]; }, [0, 0, -1], "head", WHAT.beam);
      });
    }
    for (var b = S.fore - 0.65; b > aftTop + 0.5; b -= BEAM_APART_M) {
      // one that would come down in an end of the skylight's well stands against it
      var end = K && K.x.filter(function (x) { return Math.abs(x - b) < BEAM_WIDE_M / 2; })[0];
      beam(!end ? b : end + (end === K.x[0] ? -1 : 1) * (BEAM_WIDE_M / 2));
    }
    function beam(x) {
      var z = S.head(x), y = S.lined(x, z - 0.1), d = z - BEAM_DEEP_M, a = x - BEAM_WIDE_M / 2, c = x + BEAM_WIDE_M / 2, paint = x < S.wall ? "head" : "beam";
      // in two where the skylight's well comes down through it
      (K && c > K.x[0] + 0.01 && a < K.x[1] - 0.01 ? [[-y, -K.half], [K.half, y]] : [[-y, y]]).forEach(function (r) {
        sheet(faces, r, [0, 1], [], function (u, t) { return [a + (c - a) * t, u, d]; }, [0, 0, -1], paint, WHAT.beam);
        sheet(faces, r, [d, z], [], function (u, v) { return [a, u, v]; }, [-1, 0, 0], paint, WHAT.beam);
        sheet(faces, r, [d, z], [], function (u, v) { return [c, u, v]; }, [1, 0, 0], paint, WHAT.beam);
      });
    }

    // the cabin: its painted floor cloth in squares, its sides, and right aft the lockers and the
    // panels under and about the stern lights
    var square = 0.55, cloth = function (x, t) { return [x, clampTo(t, S.lined(x, deckAt(x) + 0.05) + LAP_M), deckAt(x) + 0.012]; };
    var wide = S.lined(S.wall, cm(S.deck(S.wall) + 0.13)) + LAP_M;
    sheet(faces, [S.end, S.wall], [-wide, wide], [], cloth, [0, 0, 1], rooms.cleared || S.mess ? "boards" : function (x, y) {
      return (Math.floor((x - S.wall) / square + 100) + Math.floor(y / square + 100)) % 2 ? "light_square" : "dark_square";
    }, null, square / 2);
    lining(S.end - 0.03, S.wall, "cabin");
    sternWithin();
    function clampTo(v, most) { return Math.max(-most, Math.min(most, v)); }

    function sternWithin() {
      var z0 = S.deck(S.end), zs = z0 + LOCKER_M, half = function (x, z) { return S.lined(Math.max(x, S.stern(z) + 0.02), z); };
      var xs = S.stern(zs) + LINING_M, sill = S.sternLights.length ? S.sternLights[0][2] : zs + 0.45, head = S.head(S.end - 1.7);
      // the lockers: their fronts, parted by the cover of the rudder's head, and the seat over them
      var front = half(S.end, z0), flares = half(S.end, zs) > front + 0.05;
      if (flares) front = half(S.end, zs);
      sheet(faces, [-front, front], [z0, zs], [], function (y, z) { return [S.end, flares ? clampTo(y, half(S.end, z) + LAP_M) : y, z]; }, [1, 0, 0], "locker", null, 0.5);
      var posts = Math.floor((half(S.end, z0) - 0.3) / 1.05);
      for (var k = -posts; k <= posts; k++) box(faces, [S.end, S.end + 0.02], [k * 1.05 - 0.03, k * 1.05 + 0.03], [z0, zs], "rail", WHAT.locker, "-x-z+z");
      sheet(faces, [xs, S.end + 0.04], [-1, 1], [], function (x, t) { return [x, t * half(x, zs), zs]; }, [0, 0, 1], "seat");
      sheet(faces, [-half(S.end, zs), half(S.end, zs)], [zs - 0.05, zs], [], function (y, z) { return [S.end + 0.04, y, z]; }, [1, 0, 0], "seat");
      // above the seat the lining follows her stern, with the lights cut from it
      var on = function (y, z) { z = Math.min(z, S.head(S.stern(z) + LINING_M)); return [S.stern(z) + LINING_M, clampTo(y, half(S.stern(z) + LINING_M, z) + LAP_M), z]; };
      var w = Math.max(half(xs, zs), half(xs, head)) + LAP_M; // she falls home over the seat, or flares
      sheet(faces, [-w, w], [zs, sill - 0.05], [], on, unit([0.8, 0, 0.35]), "dado");
      sheet(faces, [-w, w], [sill - 0.05, head], S.sternLights, on, [1, 0, 0], "panel");
      // a shelf at the sill, and her sides from the deck's end to the stern
      sheet(faces, [-w, w], [0, 1], [], function (y, t) { var p = on(y, sill - 0.05); return [p[0] + 0.07 * t, p[1], sill - 0.03]; }, [0, 0, 1], "rail");
      sheet(faces, [-w, w], [0, 1], [], function (y, t) { var p = on(y, sill - 0.05); return [p[0] + 0.07, p[1], sill - 0.03 - 0.05 * t]; }, [1, 0, 0], "rail");
      [1, -1].forEach(function (sign) {
        sheet(faces, [0, 1], [zs, head], [], function (t, z) { var x = S.stern(z) + LINING_M; x += (S.end - x) * t; z = Math.min(z, S.head(x)); return [x, sign * half(x, z), z]; }, [0, -sign, 0], function (t, z) { return z < z0 + RAIL_AT_M ? "dado" : "panel"; });
      });
      if (!S.cover) return;
      // the cover of the rudder's head, eight-sided
      var C = S.cover, r = C[1] / 2 / Math.cos(Math.PI / 8), ring = [], i, out = C[0] - r > S.end, stood = out ? deckAt(C[0]) : zs - 0.02;
      if (out) stands.push([C[0] - r, C[0] + r, -r, r]); // clear of the lockers, and a thing to walk round
      for (i = 0; i < 8; i++) ring.push([C[0] + r * Math.cos(((i + 0.5) * Math.PI) / 4), r * Math.sin(((i + 0.5) * Math.PI) / 4)]);
      for (i = 0; i < 8; i++) {
        var p = ring[i], q = ring[(i + 1) % 8], m = ((i + 1) * Math.PI) / 4;
        faces.push({ pts: [[p[0], p[1], stood], [q[0], q[1], stood], [q[0], q[1], C[2]], [p[0], p[1], C[2]]], n: [Math.cos(m), Math.sin(m), 0], cls: "cover", what: WHAT.cover });
      }
      faces.push({ pts: ring.map(function (p) { return [p[0], p[1], C[2]]; }), n: [0, 0, 1], cls: "wood", what: WHAT.cover });
    }

    // the galleries, each with its lights, the finishing's floor and sides, and a seat right aft
    if (Q) [1, -1].forEach(function (sign) {
      var T = Galleries.THICK_M, hi = Q.top - 0.06, lo = Q.base, low = Q.ring(0, 0.96), ua = Q.aft + 0.3;
      // a wardroom's, whose lights come right up to where its fore end comes round: clear of that
      var clear = S.mess ? 0.25 : 0, uf = Math.min(Q.round, Q.fore - clear);
      var inner = function (x, z) { return sign * (Q.side(x, z) + 0.03); };
      var face = function (u, v) { return Q.point(sign, u, v, T); }, by = function (t) { return [lerp(ua, uf, t), lo]; };
      // what is under the lights, in to the finishing's own floor
      var foot = function (t) { var x = lerp(Math.max(low.x[0], Q.ends[0] + 0.9), low.x[1] - 0.08 - clear, t), s = (x - low.x[0]) / (low.x[1] - low.x[0]); return Q.on(sign, low, s, T); };
      var floor = foot(0.5)[2], edge = function (t, v) { var a = foot(t), b = face.apply(null, by(t)); return [0, 1, 2].map(function (i) { return lerp(a[i], b[i], v); }); };
      sheet(faces, [ua, uf], [lo, hi], Q.lights, face, [0, -sign, 0], "panel", WHAT.gallery);
      sheet(faces, [0, 1], [0, 1], [], edge, unit([0, -sign, 0.5]), "dado", WHAT.gallery);
      sheet(faces, [0, 1], [0, 1], [], function (t, w) { var p = foot(t); return [p[0], lerp(inner(p[0], p[2]), p[1], w), p[2]]; }, [0, 0, 1], "boards", WHAT.gallery);
      if (S.low === undefined) sheet(faces, [ua, uf], [0, 1], [], function (u, w) { var p = face(u, hi); return [p[0], lerp(inner(p[0], p[2]), p[1], w), p[2]]; }, [0, 0, -1], "head", WHAT.gallery);
      else {
        // up into the roof, by its curve, and its two ends
        var vault = function (u, a) {
          var v = hi + VAULT_M * Math.sin(a), X = Q.x(u, v), Z = Q.z(u, v), y = inner(X, Z);
          return [X, lerp(y, face(u, hi)[1], Math.cos(a)), Z];
        };
        for (var q = 0; q < 4; q++) {
          var a0 = (Math.PI / 8) * q, a1 = a0 + Math.PI / 8, am = (a0 + a1) / 2;
          sheet(faces, [ua, uf], [a0, a1], [], vault, [0, -sign * Math.cos(am), -Math.sin(am)], "head", WHAT.gallery);
        }
        [[ua, 1], [uf, -1]].forEach(function (e) {
          sheet(faces, [0, 1], [0, Math.PI / 2], [], function (w, a) { var p = vault(e[0], a); return [p[0], lerp(inner(p[0], p[2]), p[1], w), p[2]]; }, [e[1], 0, 0], "panel", WHAT.gallery);
        });
      }
      [[ua, 0, 1], [uf, 1, -1]].forEach(function (e) {
        sheet(faces, [0, 1], [lo, hi], [], function (w, v) { var p = face(e[0], v); return [p[0], lerp(inner(p[0], p[2]), p[1], w), p[2]]; }, [e[2], 0, 0], "panel", WHAT.gallery);
        sheet(faces, [0, 1], [0, 1], [], function (w, v) { var p = edge(e[1], v); return [p[0], lerp(inner(p[0], p[2]), p[1], w), p[2]]; }, unit([e[2], 0, 0.3]), "dado", WHAT.gallery);
      });
      // her own side, seen from in the gallery, and the jambs of the way in
      var ends = function (k, z) {
        var p = edge(k, 1);
        if (z >= p[2]) return Q.x(k ? uf : ua, lo) - Q.rake * (z - p[2]);
        return lerp(foot(k)[0], p[0], Math.max(0, z - foot(k)[2]) / (p[2] - foot(k)[2]));
      };
      sheet(faces, [Q.x(ua, hi), Q.x(uf, lo)], [floor - 0.06, hi + (S.low === undefined ? 0 : VAULT_M)], [[S.way[0], S.way[1], S.low === undefined ? floor - 1 : S.way[2], S.way[3]]], function (x, z) {
        x = Math.min(Math.max(x, ends(0, z)), ends(1, z)); // within its ends, as they lean and draw in
        z = Math.max(z, foot((x - foot(0)[0]) / (foot(1)[0] - foot(0)[0]))[2]);
        if (S.low !== undefined) z = Math.min(z, Q.high(x, hi + VAULT_M)); // under the roof as it falls forward
        return [x, inner(x, z), z];
      }, [0, sign, 0], "panel", WHAT.gallery);
      var jamb = function (x) { return function (u, z) { return [x, sign * lerp(S.lined(x, z) - 0.02, S.side(x, z) + 0.04, u), z]; }; };
      sheet(faces, [0, 1], [S.way[2] - 0.02, S.way[3]], [], jamb(S.way[0]), [1, 0, 0], "rail", WHAT.door);
      sheet(faces, [0, 1], [S.way[2] - 0.02, S.way[3]], [], jamb(S.way[1]), [-1, 0, 0], "rail", WHAT.door);
      sheet(faces, [S.way[0], S.way[1]], [0, 1], [], function (x, u) { return [x, sign * lerp(S.lined(x, S.way[3]) - 0.02, S.side(x, S.way[3]) + 0.04, u), S.way[3]]; }, [0, 0, -1], "rail", WHAT.door);
      // the step up into it, and the seat of it, across its after end
      var wm = (S.way[0] + S.way[1]) / 2, step = [sign * (S.lined(wm, floor) - 0.03), inner(wm, floor) + sign * 0.03];
      if (S.low === undefined) box(faces, [S.way[0], S.way[1]], [Math.min(step[0], step[1]), Math.max(step[0], step[1])], [S.way[2] - 0.02, floor + 0.01], "rail", WHAT.door, "-x+x-z");
      else sheet(faces, [S.way[0], S.way[1]], [0, 1], [], function (x, u) { return [x, sign * lerp(S.lined(x, S.way[2]) - 0.02, S.side(x, S.way[2]) + 0.04, u), S.way[2]]; }, [0, 0, 1], "rail", WHAT.door);
      var sx = foot(0)[0] + 0.5, sy = [inner(sx, floor), foot(0.05)[1]];
      box(faces, [foot(0)[0] + 0.05, sx], [Math.min(sy[0], sy[1]), Math.max(sy[0], sy[1])], [foot(0)[2], floor + 0.4], "wood", WHAT.gallery, "-x-z");
      // the door itself, folded back against the cabin's side
      if (!rooms.cleared) leafAt([S.way[1] + 0.02, S.way[1] + 0.68], function (x) { return sign * (S.lined(x, S.way[3]) - 0.03); }, S.way[2], Math.min(S.door, S.way[3] - S.way[2]) - 0.02, [0, -sign, 0]);
    });
    /** A door's leaf along x at the y `y(x)` gives, seen from the cabin. */
    function leafAt(X, y, z0, high, n) {
      sheet(faces, X, [z0, z0 + high], [], function (x, z) { return [x, y(x), z]; }, n, "door", null, 0.5);
      [[0.06, 0.42], [0.5, 0.94]].forEach(function (s) {
        sheet(faces, [X[0] + 0.1, X[1] - 0.1], [z0 + high * s[0], z0 + high * s[1]], [], function (x, z) { return [x, y(x) + n[1] * 0.012, z]; }, n, "panel", WHAT.door, 0.5);
      });
    }

    if (S.mast) {
      var foot = tenth(S.deck(S.mast.x(S.deck(S.wall)))), breast = S.mast.x(tenth(foot + 0.7));
      round(faces, S.mast.x, 0, S.mast.r, S.deck(S.mast.x(foot)), S.head(S.mast.x(tenth(S.head(S.wall)))) + 0.02, "timber", WHAT.mast);
      stands.push([breast - S.mast.r, breast + S.mast.r, -S.mast.r, S.mast.r]);
    }

    if (!rooms.cleared) furnish();
    else if (!S.mess) {
      // cleared for action: the boards bare from her stern to the fore bulkhead's place
      sheet(faces, [S.wall - LAP_M, S.fore], [-1, 1], [], function (x, t) { return [x, t * (S.lined(x, deckAt(x) + 0.05) + LAP_M), deckAt(x) + 0.01]; }, [0, 0, 1], "boards");
      lining(S.wall, S.fore, "fore");
    }

    function furnish() {
      var D = S.doors, gaps = [[-D[0] - D[1] / 2, -D[0] + D[1] / 2], [D[0] - D[1] / 2, D[0] + D[1] / 2]];
      // the two walls across her, with a pair of doors a side in each; the fore one's shut
      ends.forEach(function (x) {
        var i = x === S.fore;
        [1, -1].forEach(function (way) {
          if (i && way > 0) return; // its fore face is the gun deck's, and is there already (`Inside`)
          var z0 = S.deck(x), h = S.head(x), half = S.lined(x, z0), X = x + way * 0.03, holes = i ? [] : gaps.map(function (g) { return [g[0], g[1], z0 - 1, z0 + S.door]; });
          var on = function (y, z) { return [X, clampTo(y, S.lined(x, z)), z]; };
          sheet(faces, [-half, half], [z0, z0 + RAIL_AT_M], holes, on, [way, 0, 0], "dado");
          sheet(faces, [-half, half], [z0 + RAIL_AT_M, h], holes, on, [way, 0, 0], "panel");
          var short = Math.min(half, S.side(x, z0 + RAIL_AT_M)); // no farther than her side, where she falls home
          [[-short, gaps[0][0]], [gaps[0][1], gaps[1][0]], [gaps[1][1], short]].forEach(function (g) {
            box(faces, way > 0 ? [X, X + 0.035] : [X - 0.035, X], g, [z0 + RAIL_AT_M - RAIL_M / 2, z0 + RAIL_AT_M + RAIL_M / 2], "rail", WHAT.rail, way > 0 ? "-x-y+y" : "+x-y+y");
          });
          gaps.forEach(function (g) {
            // the doors' frames, and the fore wall's own leaves, which are shut
            [[g[0] - 0.07, g[0], z0, z0 + S.door + 0.07], [g[1], g[1] + 0.07, z0, z0 + S.door + 0.07], [g[0], g[1], z0 + S.door, z0 + S.door + 0.07]].forEach(function (f) {
              box(faces, way > 0 ? [X, X + 0.045] : [X - 0.045, X], [f[0], f[1]], [f[2], f[3]], "rail", WHAT.door, way > 0 ? "-x" : "+x");
            });
            if (i) leaves(faces, X + way * 0.012, g, z0, way, S.door);
          });
        });
      });
      if (S.mess) return mess();
      // the great cabin's doors, swung aft into it as her plan has them and standing open
      gaps.forEach(function (g) {
        [[g[0], 1], [g[1], -1]].forEach(function (e) {
          var z0 = S.deck(S.wall), X = [S.wall - 0.04 - D[1] / 2, S.wall - 0.04];
          [[0.02, 1], [-0.02, -1]].forEach(function (q) { glazed(X, e[0] + e[1] * 0.03 + q[0], z0, [0, q[1], 0]); });
        });
      });
      // the wall fore and aft between the coach and the bed place
      if (S.partition !== null) [[1, 0.03], [-1, -0.03]].forEach(function (q) {
        var place = function (x, t) { return [x, S.partition + q[1], lerp(S.deck(x), S.head(x), t)]; }, r = RAIL_AT_M / 2;
        sheet(faces, [S.wall, S.fore], [0, r], [], place, [0, q[0], 0], "dado");
        sheet(faces, [S.wall, S.fore], [r, 1], [], place, [0, q[0], 0], "panel");
      });
      sheet(faces, [S.wall - LAP_M, S.fore], [-1, 1], [], function (x, t) { return [x, t * (S.lined(x, deckAt(x) + 0.05) + LAP_M), deckAt(x) + 0.01]; }, [0, 0, 1], "boards");
      lining(S.wall, S.fore, "fore");

      // plain things, few and large (judgement, all of them), each placed by the wall, the lockers, the
      // side or the partition it stands by, and left out where there is no room for it. The cabin: its
      // table under its lamp, before the lockers, with a chart on it, and three chairs
      var W = S.wall, P = S.partition, cabin = [S.end, W, null], coach = [W, S.fore, -1], berth = [W, S.fore, 1];
      var T = tableAt(), tx = function (d) { return cm(T + d); };
      if (T !== null) {
        put.table([T, 0.0], [0.95, 1.7], 0.76, "wood");
        var t0 = deckAt(T) + 0.762;
        faces.push({ pts: [[tx(-0.35), -0.62, t0], [tx(0.3), -0.5, t0], [tx(0.17), 0.36, t0], [tx(-0.48), 0.24, t0]], n: [0, 0, 1], cls: "chart", what: WHAT.chart });
        [[0.18, 0.5], [0.42, 0.25], [0.66, 0.62]].forEach(function (l, i) {
          var a = [lerp(tx(-0.33), tx(0.23), l[0]), lerp(-0.55, 0.28, 0.08)], c = [lerp(tx(-0.43), tx(0.13), l[1]), lerp(-0.55, 0.28, 0.95)], w = 0.006 + 0.002 * i;
          faces.push({ pts: [[a[0] - w, a[1], t0 + 0.003], [a[0] + w, a[1], t0 + 0.003], [c[0] + w, c[1], t0 + 0.003], [c[0] - w, c[1], t0 + 0.003]], n: [0, 0, 1], cls: "ink", what: WHAT.chart });
        });
        seat(cabin, [tx(0.65), 0.4], [-1, 0]);
        seat(cabin, [tx(0.65), -0.45], [-1, 0]);
        seat(cabin, [tx(-0.65), 0.0], [1, 0]);
      }
      // a desk by her larboard side, with its chair; a sideboard between the doors
      var desk = [cm(W - 0.62), -cm(S.lined(cm(W - 0.62), deckAt(W) + 0.78) - 0.85)];
      if (room(cabin, desk, [0.62, 1.15]) && free(desk, [0.62, 1.15])) {
        put.table(desk, [0.62, 1.15], 0.78, "wood", true);
        var dz = deckAt(cm(desk[0] + 0.02));
        box(faces, [cm(desk[0] - 0.26), cm(desk[0] + 0.12)], [cm(desk[1] - 0.55), cm(desk[1] - 0.37)], [dz + 0.78, dz + 1.06], "wood", WHAT.wood, "-z");
        seat(cabin, [cm(desk[0] - 0.63), cm(desk[1] + 0.1)], [1, 0]);
      }
      var board = cm(D[0] - D[1] / 2 - 0.115);
      if (S.guns.length) board = Math.min(board, 0.8); // between the guns there
      if (board > 0.4) put.solid([cm(W - 0.44), cm(W - 0.04)], [-board, board], [0, 0.92], "wood", WHAT.wood);
      if (S.partition === null) return openCoach();
      // the coach: a longer table for company; the bed place: a cot slung from the beams, and a chest
      var C = [cm(W + 1.5), cm(P - 2.39)], B = [cm(W + 1.8), cm(P + 1.71)];
      if (room(coach, C, [1.9, 0.9]) && free(C, [1.9, 0.9])) {
        put.table(C, [1.9, 0.9], 0.74, "wood");
        [[-0.3, 0.8], [0.4, 0.8], [-0.3, -0.8], [0.4, -0.8]].forEach(function (c) { seat(coach, [cm(C[0] + c[0]), cm(C[1] + c[1])], [0, c[1] < 0 ? 1 : -1]); });
      }
      if (room(berth, B, [1.9, 0.76]) && free(B, [1.9, 0.76])) put.cot(B);
      var chest = cm(S.lined(W + 0.875, deckAt(W) + 0.23) - 0.69);
      if (room(berth, [W + 0.875, chest - 0.275], [0.95, 0.55]) && free([W + 0.875, chest - 0.275], [0.95, 0.55])) put.solid([cm(W + 0.4), cm(W + 1.35)], [cm(chest - 0.55), chest], [0, 0.55], "wood", WHAT.wood);
    }
    /** The coach of a ship of the line, all her breadth and a gun to a side in it: a table for company
     *  athwart it between the cabin's doors, and the captain's cot along her starboard side abaft the gun. */
    function openCoach() {
      var W = S.wall, C = [cm(W + 1.15), 0], all = [W, S.fore, null], wide = Math.min(1.9, 2 * (S.doors[0] - S.doors[1] / 2) - 0.3);
      if (room(all, C, [0.9, wide]) && free(C, [0.9, wide])) {
        put.table(C, [0.9, wide], 0.74, "wood");
        [[0.72, 0.4], [0.72, -0.4], [-0.72, 0.4], [-0.72, -0.4]].forEach(function (c) { if (free([C[0] + c[0], c[1]], [0.46, 0.46])) seat(all, [cm(C[0] + c[0]), c[1]], [c[0] < 0 ? 1 : -1, 0]); });
      }
      var gun = S.guns.filter(function (g) { return g[2] > 0 && g[1] > W; }).sort(function (a, b) { return a[0] - b[0]; })[0];
      var long = Math.min(1.9, (gun ? gun[0] : S.fore) - W - 0.12), B = [cm(W + 0.06 + long / 2), cm(S.lined(W + long, deckAt(W) + 0.8) - 0.5)];
      if (long > 1.6 && room(all, B, [long - 0.1, 0.76])) put.cot(B, long);
    }

    /** The wardroom: the officers' long table down the middle of it with a chair to each place, and the
     *  pantry that stands out from its wall about the mizen (the *Elephant*'s, ZAZ1247's reverse, for the
     *  pantries; the table and the chairs are judgement: the *Ardent*'s plan, ZAZ1284, has written on it "a mess
     *  table ... 20 foot long and 4 foot broad", for the troopship she became). */
    function mess() {
      var P = S.pantries, fore = P ? P[0] : S.fore, t = longTable();
      if (P) {
        box(faces, [P[0], S.fore], [-P[2], P[2]], [deckAt(P[0]) - 0.02, S.head(S.fore) + 0.02], "panel", WHAT.pantry, "+x-z+z");
        // its door, on her larboard side
        sheet(faces, [P[0] + 0.25, P[0] + 0.9], [deckAt(P[0]), deckAt(P[0]) + S.door - 0.06], [], function (x, z) { return [x, -P[2] - 0.02, z]; }, [0, -1, 0], "door", null, 0.5);
        stands.push([P[0], S.fore, -P[2], P[2]]);
      }
      if (!t) return;
      var c = [cm((t[0] + t[1]) / 2), 0], size = [cm(t[1] - t[0]), MESS_M[0]], many = Math.floor(size[0] / SEAT_M);
      put.table(c, size, MESS_M[1], "wood");
      for (var k = 0; k < many; k++) [1, -1].forEach(function (sign) {
        var at = [cm(t[0] + (size[0] * (k + 0.5)) / many), sign * cm(MESS_M[0] / 2 + 0.3)];
        if (free(at, [0.46, 0.46])) put.chair(at, [0, -sign]);
      });
    }
    /** The ends of the wardroom's table along her: from clear of the lockers and the rudder's head to clear
     *  of the pantry; null where that leaves no length for one. */
    function longTable() {
      var aft = Math.max(S.end, S.cover ? S.cover[0] + S.cover[1] / 2 : -Infinity) + 0.95, fore = (S.pantries ? S.pantries[0] : S.fore) - 1.0;
      return fore - aft > 1.6 ? [cm(aft), cm(fore)] : null;
    }

    /** Where the middle of the cabin's table is along her, before the lockers; null where the cabin is too
     *  short or too narrow for it. */
    function tableAt() {
      var at = [cm(S.end + 1.57), 0];
      return room([S.end, S.wall, null], at, [1.15, 2.1]) ? at[0] : null;
    }
    /** Whether a thing `size` ([along her, across]) has room at `c` in `of` ([its after end, its fore end,
     *  the side of the partition it is on, or null]): within its walls, her side and the partition. */
    function room(of, c, size) {
      var x = [c[0] - size[0] / 2, c[0] + size[0] / 2], y = [c[1] - size[1] / 2, c[1] + size[1] / 2];
      if (x[0] < of[0] + 0.25 || x[1] > of[1] - 0.02) return false;
      if (of[2] && S.partition !== null && (of[2] > 0 ? y[0] < S.partition + 0.1 : y[1] > S.partition - 0.1)) return false;
      return x.every(function (a) { var half = S.lined(a, deckAt(a) + 0.4); return -half < y[0] && y[1] < half; });
    }
    /** Whether it is clear of all that stands there already. */
    function free(c, size) {
      return !stands.some(function (q) { return c[0] + size[0] / 2 > q[0] + 0.05 && c[0] - size[0] / 2 < q[1] - 0.05 && c[1] + size[1] / 2 > q[2] + 0.05 && c[1] - size[1] / 2 < q[3] - 0.05; });
    }
    function seat(of, c, to) {
      if (room(of, c, [0.46, 0.46])) put.chair(c, to);
    }
    /** A leaf along x, its upper half in six lights. */
    function glazed(X, y, z0, n) {
      var w = X[1] - X[0], lights = [], i, j, u = (w - 0.2 - 0.04) / 2, v = (S.door * 0.46 - 0.08) / 3, zl = z0 + S.door * 0.47;
      for (i = 0; i < 2; i++) for (j = 0; j < 3; j++) lights.push([X[0] + 0.1 + i * (u + 0.04), X[0] + 0.1 + i * (u + 0.04) + u, zl + j * (v + 0.04), zl + j * (v + 0.04) + v]);
      sheet(faces, X, [z0 + 0.01, z0 + S.door], lights, function (x, z) { return [x, y, z]; }, n, "door", null, 0.5);
      sheet(faces, [X[0] + 0.1, X[1] - 0.1], [z0 + 0.1, z0 + S.door * 0.4], [], function (x, z) { return [x, y + n[1] * 0.012, z]; }, n, "panel", WHAT.door, 0.5);
    }
    // the lamp, slung from a beam over the table, or over the middle of the cabin
    var t9 = S.mess && longTable(), slung = S.mess ? (t9 ? cm((t9[0] + t9[1]) / 2) : null) : tableAt(), lamp = put.lantern(slung === null ? cm((S.end + S.wall) / 2) : slung, 0, 0.52);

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
  // to the centimetre, as a thing is put down, and to the tenth of a metre
  function cm(v) { return Math.round(v * 100) / 100; }
  function tenth(v) { return Math.round(v * 10) / 10; }

  // -- the light ------------------------------------------------------------------------------

  /** The day and the lamp at every corner of `faces` (`light`, above). */
  function lit(faces, rooms, ports, tables, lamp) {
    var S = rooms.shape, D = S.doors, sources = rooms.windows.slice(), lintel = S.deck(S.wall) + S.door;
    ports.forEach(function (p) {
      var r = p.rect, x = (r[0] + r[1]) / 2, z = (r[2] + r[3]) / 2;
      sources.push({ at: [x, p.sign * S.lined(x, z), z], n: [0, -p.sign, 0], area: (r[1] - r[0]) * (r[3] - r[2]) * 0.6 });
    });
    /** How far outside her side `p` is, abreast of a gallery; less than nothing within her. */
    function outOf(p) { return !S.gallery || p[0] > S.gallery.x[1] + 0.2 ? -1 : Math.abs(p[1]) - S.gallery.form.side(p[0], p[2]); }
    // (the corner being lit is asked of for every window, and each window for every corner: her side is
    // worked once for each)
    var last = null, lastOut = 0, known = new Map();
    sources.forEach(function (w) { known.set(w.at, outOf(w.at)); });
    known.set(lamp, outOf(lamp));
    function without(p) {
      var at = known.get(p);
      if (at !== undefined) return at;
      if (p !== last) { last = p; lastOut = outOf(p); }
      return lastOut;
    }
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
          if (S.partition !== null && (a[1] - S.partition) * (b[1] - S.partition) < 0) {
            x = a[0] + d[0] * ((S.partition - a[1]) / d[1]);
            if (x > S.wall) return 0;
          }
        }
      }
      // her side, between a gallery and the cabin: where the way crosses it
      var ao = without(a), bo = without(b);
      if (ao > 0 !== bo > 0) {
        t = ao / (ao - bo);
        x = a[0] + d[0] * t;
        z = a[2] + d[2] * t;
        if (x < S.way[0] || x > S.way[1] || z > S.way[3]) return 0;
      } else if (ao > 0 && a[1] * b[1] < 0) return 0;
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
        var out = without(m) > 0;
        // her walls down, the cabin's own light is lost by degrees in the gun deck
        var far = rooms.cleared ? Math.min(1, Math.max(0, S.mess ? 1 - (S.fore - m[0]) / 4 : (m[0] - S.wall) / (S.fore - S.wall))) : 0;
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
        if (f.well) return [WELL_DAY, 0.3, 0]; // under the glass of a skylight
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
    if (eye[2] < S.deck(eye[0]) - 0.1 || eye[2] > S.head(Math.max(eye[0], S.stern(S.head(S.wall)) + 0.1)) + 0.05) return false;
    if (eye[0] > S.fore - 0.02 || eye[0] < S.stern(eye[2])) return false;
    if (Math.abs(eye[1]) < S.side(eye[0], eye[2])) return true;
    return !!G && Math.abs(eye[1]) < G.form.face(eye[0], eye[2]) && eye[0] < G.x[1];
  }

  /** Which quarter gallery `at` is in: 1 the starboard, -1 the larboard, 0 neither. */
  function galleryOf(S, at) {
    return S.gallery && Math.abs(at[1]) > S.side(Math.max(at[0], S.stern(S.eye) + 0.1), S.eye) ? Math.sign(at[1]) : 0;
  }

  function S0(rooms) { return (rooms && rooms.shape) || {}; }
  /** Where the eye `at` is in them, in words. */
  function named(rooms, at) {
    var side = rooms && at ? galleryOf(rooms.shape, at) : 0;
    if (S0(rooms).mess && !side) return "in her wardroom";
    if (side) return "in her " + (side > 0 ? "starboard" : "larboard") + " quarter gallery";
    if (!rooms || !at || rooms.cleared) return "in her great cabin";
    return at[0] < rooms.shape.wall ? "in her great cabin" : rooms.shape.partition === null || at[1] < rooms.shape.partition ? "in her coach" : "in her captain's bed place";
  }

  /** Whether the eye at `eye` sees into them: from within, or from without on the side a window looks
   *  to, at whatever range (the owner's V-g93: nothing seen goes out). */
  function sees(rooms, eye) {
    if (holds(rooms, eye)) return true;
    var S = rooms.shape, G = S.gallery;
    if (rooms.cleared && eye[0] > S.fore - 0.1 && eye[0] < S.over + 4.44 && eye[2] > S.deck(eye[0]) && eye[2] < S.head(Math.min(eye[0], S.over - 0.56)) + 0.3) return true;
    // down by her skylight, from her deck or from aloft
    if (S.sky && eye[2] > S.sky.high) return true;
    return (S.sternLights.length > 0 && eye[0] < S.stern(S.eye - 0.4) - OUT_M) || (!!G && Math.abs(eye[1]) > G.out + OUT_M);
  }

  /** Where a person's glass is put to look from `eye` along `way` (a unit vector, her axes): to the
   *  pane of the window he looks at, between its bars, as he would put it; null where he looks at no
   *  window of the room he is in. What is hidden from it then is what the hull hides. */
  function toPane(rooms, eye, way) {
    var S = rooms.shape, side = galleryOf(S, eye), best = null;
    rooms.panes.forEach(function (p) {
      if (p.up) return; // a skylight's: nothing is looked at through it but the sky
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
    var S = rooms.shape, a = S.stern(S.eye), b = S.fore, za = S.head(a) + PLANK_M, up = (S.head(b) + PLANK_M - za) / (b - a);
    // within her side from end to end: it is a curve that bows out from the line between its ends
    var half = function (x) { return Math.min(S.side(x, S.eye - 0.7), S.side(x, S.eye + 0.3)) - 0.1; }, end = Math.max(a, S.end), grows = (half(b) - half(end)) / (b - end);
    return [a, b, za - up * a, half(b) - grows * (b - a), up, grows];
  }

  /** Where a person stands as they come in: abaft the doors, by the table, the windows before them. */
  function start(rooms) {
    // where a gun stands by the cabin's door, before the sideboard between the two of them
    if (!rooms.shape.mess && rooms.shape.guns.some(function (g) { return g[0] < rooms.shape.wall; })) return stand(rooms, cm(rooms.shape.wall - 1.5), 0.3);
    var P = rooms.shape.pantries; // clear of the pantry, by the table's end
    if (P) return stand(rooms, cm(P[0] - 0.65), cm(P[2] + 0.35));
    return stand(rooms, cm(rooms.shape.wall - 0.85), cm(rooms.shape.doors[0] - 0.43));
  }
  function stand(rooms, x, y) {
    var S = rooms.shape, z = S.deck(Math.max(x, S.end)), least = Math.min(S.head(S.end), S.head(S.wall), S.head(S.fore)) - S.deck(S.wall);
    if (S.low !== undefined) {
      // down through the door to the gallery's own floor
      var t = (Math.abs(y) - S.side(Math.max(x, S.stern(S.eye) + 0.1), S.eye) + 0.3) / 0.4;
      z = lerp(z, S.gallery.form.high(x, S.low), Math.min(1, Math.max(0, t)));
    }
    return [x, y, z + Math.min(EYE_M, least - STOOP_M)]; // he stoops where the deck over is low
  }

  /** Whether a person may be at (x, y): on a deck of theirs, clear of its walls and of what stands on
   *  it, or leaning over the lockers to the glass. */
  function may(rooms, x, y) {
    var S = rooms.shape, G = S.gallery, D = S.doors, a = Math.abs(y), B = BODY_M;
    if (!rooms.cleared && (rooms.stands || []).some(function (t) { return x > t[0] - 0.1 && x < t[1] + 0.1 && y > t[2] - 0.1 && y < t[3] + 0.1; })) return false;
    var side = S.side(Math.max(x, S.stern(S.eye) + 0.3), S.eye) - LINING_M - B;
    // in a gallery, or in its door
    if (a > side) {
      if (!G) return false;
      var door = x > S.way[0] + 0.12 && x < S.way[1] - 0.12;
      return a < G.form.face(x, S.eye) - 0.2 && (door || (a > S.side(Math.max(x, S.stern(S.eye) + 0.1), S.eye) + 0.12 && x > G.x[0] + 0.5 && x < G.x[1] - 0.3));
    }
    if (x < S.stern(S.eye) + LINING_M + 0.22 || x > S.fore - B) return false;
    if (rooms.cleared) return true;
    var inDoor = Math.abs(a - D[0]) < D[1] / 2 - 0.15;
    if (Math.abs(x - S.wall) < B) return inDoor;
    return x < S.wall || S.partition === null || Math.abs(y - S.partition) > B;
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
