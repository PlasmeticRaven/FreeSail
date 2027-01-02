/* below.js: the rooms of a ship besides her captain's, for the WebGL view alone (package 135, the trial
 * of a richer view on the 36-gun frigate, step 4, part B; docs/design/Plan-Package135-Frigate.md): her
 * gunroom with the officers' cabins on her lower deck (the hull's `gunroom_m`), and under her forecastle
 * the galley and the sick berth (`galley_m`). Pure geometry, in her own metres, made with what her
 * cabin is made with (`Rooms.make`).
 *
 * `spaces(graph, skeleton, cleared, rooms, holes)` gives every space of hers that can be stood in, her
 * captain's rooms (`rooms`, `Rooms.of`'s, or null) among them, each alike to the page and the view:
 * - `id` ("cabin", "wardroom", "gunroom", "forecastle"); `places`, the page's names for where a person is who
 *   stands in it; `open`, whether it is open to her deck, and so in every view of it; `closed`, whether nothing outside it is seen from it; `glass`, whether a person's
 *   glass is of any use there;
 * - `sees(eye)`, `holds(eye)`: whether an eye (in her own axes) sees into it, and is in it;
 * - `made()`: what is in it, kept until a port of it is opened or shut: {key, faces (each corner with
 *   its light, as `Rooms` has it), lamps (each where it hangs)}; `lit`, how bright its lamps are by day
 *   and by night, of 1; `day`, how bright its day is drawn beside her cabin's, for a space seen in one
 *   look with the deck outside it;
 * - `start(place)`: {at, turn, rise}, where he stands in it at first and how he looks;
 *   `walk(from, dx, dy)`, where a step takes him; `named(at)`, where that is in words;
 * - `edge()`: for one open to her deck, where the two meet: {x, way (1 where the space lies forward of
 *   it, -1 abaft), wide (over how many metres its light becomes its own), over ([the deck over it at
 *   x 0, its rise with x], its underside)}; and `made().spill`, what of its lamps and its fire goes out
 *   over her deck, each [x, y, z, its strength, less than nothing for one that burns forward alone];
 * - `toPane(eye, way)`: where his glass is put to look that way, or null for where he stands;
 * - `window(turn, place)`: the place at a window or an open port of it by which one looks that way
 *   (radians from her bow), for one who cannot step to it, or null;
 * - `shell`, what of it is always drawn and lit as her deck is.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("./projection.js"), require("./rooms.js"));
  else root.Below = factory(root.Projection, root.Rooms);
})(typeof self !== "undefined" ? self : this, function (Projection, Rooms) {
  "use strict";
  var M = Rooms.make, at = M.at, unit = M.unit, lerp = M.lerp, sheet = M.sheet, box = M.box;
  var RAD = Math.PI / 180;
  // a wall's half thickness; a door's height on the lower deck, under the beams, and its breadth, and
  // how far from its cabin's after end it begins (the sheet's, near enough for all); how high the
  // bread bins stand (judgement, but where the sheet is named)
  var WALL_M = 0.02, LOW_DOOR_M = 1.56, CABIN_DOOR_M = [0.82, 0.72], BIN_M = 1.15;
  // the tiller: how far its middle is under the deck over, close under the beams, and its half
  // thickness at either end
  var TILLER_UNDER_M = 0.4, TILLER_M = [0.13, 0.08];
  // a person below stoops under the beams: his eye this far beneath them
  var STOOP_M = 0.1, NEAR_M = 0.26;
  var PORT_IN_M = 0.1; // a glass put to an open port is this far within its corner, clear of the gun
  // what each gives back of its own light; how much of a light comes through the sick berth's canvas
  var BACK = { gunroom: 0.14, cabins: 0.16, forecastle: 0.2 }, CANVAS = 0.4, GLOW = 0.5;
  // a ship of the line's galley (the *Elephant*'s, ZAZ1247's reverse): the middle of the wall before it
  // stands, where her file says so, some way abaft the rest of it (`recess`), over so much to a side, sloped
  // to it, with a door to a side in it; each door's two edges from the middle line, and its height (judgement)
  var RECESS_HALF_M = [1.32, 1.77], GALLEY_DOOR_M = [0.1, 1.2], GALLEY_DOOR_HIGH_M = 1.62;
  // her sheet bitts' posts: half their thickness (judgement)
  var SHEET_BITT_M = 0.14;
  // the bitts' height and their cross-pieces' foot and head (ZAZ2561), the manger's boards (judgement)
  var BITTS_M = [1.38, 0.36, 0.7], MANGER_M = 0.72;

  var WHAT = {
    bulk: "a bulkhead of the gunroom", cabin: "an officer's cabin", door: "an officer's cabin door", boards: "the deck", head: "the deck over, from beneath", beam: "a deck beam",
    side: "her side, from within", bin: "a bread bin", hatch: "the hatch to the fish room", ladder: "the ladder to the gun deck", pantry: "the captain's pantry", tiller: "the tiller", sweep: "the tiller's sweep",
    rope: "the tiller ropes", trunk: "the case about the rudder's head", step: "the mizzen's step", mizzen: "the mizzen mast", chest: "a sea chest", stove: "the galley stove", fire: "the galley fire", funnel: "the galley's funnel",
    bitts: "the riding bitts", bowsprit: "the bowsprit's heel", foremast: "the fore mast", manger: "the manger", canvas: "the sick berth's canvas", tub: "a tub", port: "a gun port, shut", apron: "the stem's apron", medicine: "the surgeon's medicine chest",
    galley_wall: "the bulkhead before the galley", boatswain: "the boatswain's cabin", carpenter: "the carpenter's cabin", sheet_bitts: "the topsail-sheet bitts", beakhead: "the beakhead bulkhead",
  };

  // -- walls ----------------------------------------------------------------------------------

  /** The walls of a space seen from above, each {a, b (its ends, [x, y]), gaps ([from, to, top] along
   *  it: a door, and how high it is), top (its own height, where it is less than the deck over), pass
   *  (how much light comes through it)}: what of a light they let by, and how near a person may be. */
  function plan() {
    var walls = [];
    function add(a, b, o) {
      var l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      var w = Object.assign({ a: a, b: b, l: l, d: [(b[0] - a[0]) / l, (b[1] - a[1]) / l], gaps: [] }, o || {});
      walls.push(w);
      return w;
    }
    function clear(p, q) {
      var open = 1, ex = q[0] - p[0], ey = q[1] - p[1];
      for (var i = 0; i < walls.length; i++) {
        var w = walls[i], den = ex * w.d[1] - ey * w.d[0];
        if (Math.abs(den) < 1e-9) continue;
        var fx = w.a[0] - p[0], fy = w.a[1] - p[1], t = (fx * w.d[1] - fy * w.d[0]) / den, s = (fx * ey - fy * ex) / den;
        if (t <= 0 || t >= 1 || s <= 0 || s >= w.l) continue;
        var z = p[2] + (q[2] - p[2]) * t;
        if (w.top !== undefined && z > w.top) continue;
        if (w.gaps.some(function (g) { return s > g[0] && s < g[1] && z < g[2]; })) continue;
        if (!w.pass) return 0;
        open *= w.pass;
      }
      return open;
    }
    function free(x, y) {
      return walls.every(function (w) {
        var s = (x - w.a[0]) * w.d[0] + (y - w.a[1]) * w.d[1], off = Math.abs((x - w.a[0]) * w.d[1] - (y - w.a[1]) * w.d[0]);
        if (w.gaps.some(function (g) { return s > g[0] + 0.14 && s < g[1] - 0.14; })) return true;
        return Math.hypot(off, Math.max(-s, 0, s - w.l)) > NEAR_M;
      });
    }
    return { walls: walls, add: add, clear: clear, free: free };
  }

  /** A wall standing along `w` (a plan's), both its faces, from the deck `lo(x)` to `hi(x)`. */
  function standing(faces, w, lo, hi, cls, what, half) {
    var n = [w.d[1], -w.d[0], 0], h = half || WALL_M;
    [1, -1].forEach(function (way) {
      var holes = w.gaps.map(function (g) { var x = w.a[0] + (w.d[0] * (g[0] + g[1])) / 2; return [g[0], g[1], -1, (g[2] - lo(x)) / (hi(x) - lo(x))]; });
      sheet(faces, [0, w.l], [0, 1], holes, function (s, t) {
        var x = w.a[0] + w.d[0] * s + n[0] * h * way, y = w.a[1] + w.d[1] * s + n[1] * h * way;
        return [x, y, lerp(lo(x), hi(x), t)];
      }, [n[0] * way, n[1] * way, 0], typeof cls === "string" ? cls : way > 0 ? cls[0] : cls[1], what, 0.5);
    });
  }

  /** A wall athwart her at `x`, both its faces, from `y` off her middle line out to her side `sign`,
   *  whose slope its outer edge follows. */
  function outToHerSide(faces, S, x, y, sign, cls, what) {
    [1, -1].forEach(function (way) {
      sheet(faces, [0, 1], [0, 1], [], function (u, v) {
        var z = lerp(S.deck(x), S.head(x), v);
        return [x + WALL_M * way, sign * lerp(y, S.lined(x, z) + M.LAP_M, u), z];
      }, [way, 0, 0], cls, what, 0.5);
    });
  }

  /** A board along `w` from `s0` to `s1`, standing off it from `o0` to `o1` (to the side its normal
   *  points to), between the heights `z0` and `z1` over the deck there. */
  function board(faces, w, s, o, z, lo, cls, what) {
    var n = [w.d[1], -w.d[0]], base = lo(w.a[0] + (w.d[0] * (s[0] + s[1])) / 2);
    var p = function (a, b, c) { return [w.a[0] + w.d[0] * a + n[0] * b, w.a[1] + w.d[1] * a + n[1] * b, base + c]; };
    var out = o[1] > o[0] ? 1 : -1;
    [[[s[0], o[1]], [s[1], o[1]], [n[0] * out, n[1] * out, 0]], [[s[0], o[0]], [s[0], o[1]], [-w.d[0], -w.d[1], 0]], [[s[1], o[1]], [s[1], o[0]], [w.d[0], w.d[1], 0]]].forEach(function (f) {
      faces.push({ pts: [p(f[0][0], f[0][1], z[0]), p(f[1][0], f[1][1], z[0]), p(f[1][0], f[1][1], z[1]), p(f[0][0], f[0][1], z[1])], n: f[2], cls: cls, what: what });
    });
    [[z[1], 1], [z[0], -1]].forEach(function (q) {
      faces.push({ pts: [p(s[0], o[0], q[0]), p(s[1], o[0], q[0]), p(s[1], o[1], q[0]), p(s[0], o[1], q[0])], n: [0, 0, q[1]], cls: cls, what: what });
    });
  }

  /** The frame of a door in `w` and its leaf, laid back against the wall abaft it. */
  function doorway(faces, w, g, high, lo, way, open) {
    [[g[0] - 0.06, g[0], 0, high + 0.06], [g[1], g[1] + 0.06, 0, high + 0.06], [g[0], g[1], high, high + 0.06]].forEach(function (f) {
      board(faces, w, [f[0], f[1]], [way * WALL_M, way * (WALL_M + 0.03)], [f[2], f[3]], lo, "rail", WHAT.door);
    });
    var wide = g[1] - g[0], s = open ? [g[0] - 0.07 - wide, g[0] - 0.07] : g, o = way * (WALL_M + 0.01);
    board(faces, w, s, [o, o + way * 0.035], [0.03, high - 0.01], lo, "door", WHAT.door);
    [[0.08, 0.42], [0.5, 0.92]].forEach(function (q) {
      board(faces, w, [s[0] + 0.1, s[1] - 0.1], [o + way * 0.035, o + way * 0.045], [high * q[0], high * q[1]], lo, "panel", WHAT.door);
    });
  }

  /** The deck, the deck over with its beams, and her side's lining, from `x0` to `x1`. `S`: {deck,
   *  head, lined}; `colours`: by class; `beams`: where each is. */
  function hullWithin(faces, S, x0, x1, colours, beams, ports) {
    var wide = function (x, z) { return S.lined(x, z); };
    sheet(faces, [x0, x1], [-1, 1], [], function (x, t) { return [x, t * (wide(x, S.deck(x)) + M.LAP_M), S.deck(x) + 0.012]; }, [0, 0, 1], colours.boards, WHAT.boards);
    sheet(faces, [x0, x1], [-1, 1], S.hatchOver || [], function (x, t) { return [x, t * (wide(x, S.head(x)) + M.LAP_M), S.head(x)]; }, [0, 0, -1], colours.head, WHAT.head);
    beams.forEach(function (x) {
      var z = S.head(x), d = z - M.BEAM_DEEP_M, a = x - M.BEAM_WIDE_M / 2, c = x + M.BEAM_WIDE_M / 2, y = Math.min(wide(a, d), wide(c, d), wide(a, z), wide(c, z)) + M.LAP_M;
      [[[0, 0, -1], [0, 1], function (u, t) { return [lerp(a, c, t), u, d]; }], [[-1, 0, 0], [d, z], function (u, v) { return [a, u, v]; }], [[1, 0, 0], [d, z], function (u, v) { return [c, u, v]; }]].forEach(function (f) {
        sheet(faces, [-y, y], f[1], [], f[2], f[0], colours.beam, WHAT.beam, 0.55);
      });
    });
    [1, -1].forEach(function (sign) {
      var mine = (ports || []).filter(function (p) { return p.sign === sign; });
      var share = function (x, z) { return (z - S.deck(x)) / (S.head(x) - S.deck(x)); };
      var place = function (x, t) { var z = lerp(S.deck(x), S.head(x), t); return [x, sign * wide(x, z), z]; };
      var holes = mine.map(function (p) { var m = (p.rect[0] + p.rect[1]) / 2; return [p.rect[0], p.rect[1], share(m, p.rect[2]), share(m, p.rect[3])]; });
      var m = S.side((x0 + x1) / 2 + 1, 2.5) - S.side((x0 + x1) / 2 - 1, 2.5);
      var first = faces.length;
      sheet(faces, [x0, x1], [0, 1], holes, place, unit([m / 2, -sign, 0]), colours.side, WHAT.side);
      // a port that is shut: its lid, in the thickness of her side
      mine.filter(function (p) { return !p.open; }).forEach(function (p) {
        sheet(faces, [p.rect[0], p.rect[1]], [p.rect[2], p.rect[3]], [], function (x, z) { return [x, sign * (wide(x, z) + 0.05), z]; }, [0, -sign, 0], "lid", WHAT.port);
      });
      faces.slice(first).forEach(function (f) { f.lining = true; }); // never seen from behind (`ShipGL`)
    });
  }

  /** The height `of(x)` from `a` to `b` as a line: [at x 0, its rise with x]. */
  function lineOf(of, a, b) { var up = (of(b) - of(a)) / (b - a); return [of(a) - up * a, up]; }

  function onDeck(S, x, y, eye) { return [x, y, S.deck(x) + eye]; }

  /** A step of (dx, dy) from `from`, along what stops it. */
  function stepped(may, from, dx, dy) {
    var n = Math.max(1, Math.ceil(Math.hypot(dx, dy) / 0.05)), x = from[0], y = from[1];
    for (var i = 0; i < n; i++) {
      var u = x + dx / n, v = y + dy / n;
      if (may(u, v)) { x = u; y = v; }
      else if (may(u, y)) x = u;
      else if (may(x, v)) y = v;
      else break;
    }
    return [x, y];
  }
  function inside(t, x, y) { return x > t[0] - 0.12 && x < t[1] + 0.12 && y > t[2] - 0.12 && y < t[3] + 0.12; }

  // -- the gunroom ----------------------------------------------------------------------------

  function gunroomOf(graph, skeleton) {
    var hull = graph.hull, G = hull.gunroom_m, decks = hull.profile && hull.profile.decks_m;
    if (!G || !decks || !decks.lower || !decks.upper) return null;
    var side = Projection.drawnSideAt(hull), low = decks.lower, up = decks.upper;
    var S = {
      aft: low[0][0] + 0.02, wall: G.wall[0], side: side,
      deck: function (x) { return at(low, x); },
      head: function (x) { return at(up, x) - M.PLANK_M; },
      lined: function (x, z) { return Math.max(side(x, z) - M.LINING_M, 0.05); },
    };
    S.mast = M.mastIn(skeleton, S.aft, S.wall, S.head);
    var H = G.hatch;
    // the ladderway over the hatch, in the deck over: [x0, x1, t0, t1] of it, t a share of her breadth
    var half = S.lined((H[0] + H[1]) / 2, S.head(H[0])) + M.LAP_M;
    S.hatchOver = [[H[0], H[1], -H[2] / half, H[2] / half]];
    var kept = null;

    /** How far off the middle line the cabins' inner wall is at `x`. */
    function inner(run, x) { return run[2] + ((run[3] - run[2]) * (x - run[0])) / (run[1] - run[0]); }
    var runs = [G.cabins_aft, G.cabins_fore];

    function made() {
      if (kept) return kept;
      var faces = [], tables = [], stands = [], P = plan(), put = M.joiner(faces, tables, stands, S.deck, S.head);
      var lo = S.deck, hi = S.head, beams = [], x;
      for (x = S.wall - 0.55; x > S.aft + 0.4; x -= M.BEAM_APART_M) if (x + 0.15 < H[0] || x - 0.15 > H[1]) beams.push(x);
      hullWithin(faces, S, S.aft, S.wall, { boards: "boards", head: "deckhead", beam: "beam", side: "bulk" }, beams, []);
      // her stern closes it, or a wall of her own abaft which is her bread room; and where the tiller is
      // over this deck, the case about the rudder's head
      sheet(faces, [-1, 1], [0, 1], [], function (t, v) { var z = lerp(lo(S.aft), hi(S.aft), v); return [S.aft + 0.01, t * (S.lined(S.aft, z) + M.LAP_M), z]; }, [1, 0, 0], "bulk", WHAT.side);
      [-1, 1].forEach(function (s) { box(faces, [S.aft, S.aft + 0.22], [s * 1.15 - 0.11, s * 1.15 + 0.11], [lo(S.aft), hi(S.aft)], "beam", WHAT.side, "-x-z+z"); });
      if (G.tiller) {
        box(faces, [S.aft, S.aft + 0.5], [-0.36, 0.36], [lo(S.aft), hi(S.aft)], "door", WHAT.trunk, "-x-z+z");
        stands.push([S.aft, S.aft + 0.5, -0.36, 0.36]);
      }

      [1, -1].forEach(function (sign) {
        // the cabins, run by run: the wall before them with its doors, and the walls between
        runs.forEach(function (run, r) {
          var long = (run[1] - run[0]) / run[4], a = [run[0], sign * run[2]], b = [run[1], sign * run[3]], i;
          var way = sign; // the wall's normal is to larboard of a wall that runs forward: into the gunroom for the starboard cabins
          var l = Math.hypot(b[0] - a[0], b[1] - a[1]), k = l / (run[1] - run[0]), w = P.add(a, b);
          for (i = 0; i < run[4]; i++) {
            var s0 = (i * long + CABIN_DOOR_M[0]) * k;
            w.gaps.push([s0, s0 + CABIN_DOOR_M[1], lo(run[0] + i * long + 0.8) + LOW_DOOR_M]);
          }
          standing(faces, w, lo, hi, way > 0 ? ["bulk", "panel"] : ["panel", "bulk"], WHAT.bulk);
          w.gaps.forEach(function (g) { doorway(faces, w, g, LOW_DOOR_M, lo, way, true); });
          for (i = r; i <= run[4]; i++) {
            if (r && i === run[4]) break; // the gunroom's own wall closes the last of them
            // between two runs, where the fore one's wall stands farther out, the corner is taken up
            var xa = run[0] + i * long, last = !r && i === run[4], yi = inner(run, xa), outer = S.lined(xa - (i || r ? 0 : 0.6), lo(xa) + 0.9);
            partition(xa, i || r ? xa : xa - 0.6, yi, outer, last);
          }
          for (i = 0; i < run[4]; i++) cabin(run[0] + i * long, run[0] + (i + 1) * long, run, i + 3 * r);
        });
        /** A wall from the cabins' inner wall at (xa, yi) out to her side at `xb`. */
        function partition(xa, xb, yi, outer) {
          var w = P.add([xa, sign * yi], [xb, sign * (outer + 0.1)]), n = [w.d[1], -w.d[0], 0];
          [1, -1].forEach(function (way) {
            sheet(faces, [0, 1], [0, 1], [], function (u, v) {
              var x = lerp(xa, xb, u), z = lerp(lo(x), hi(x), v);
              return [x + n[0] * WALL_M * way, sign * lerp(yi, S.lined(x, z) + M.LAP_M, u) + n[1] * WALL_M * way, z];
            }, [n[0] * way, n[1] * way, 0], "panel", WHAT.cabin, 0.5);
          });
        }
        /** What an officer has in his cabin from `x0` to `x1`: his cot along her side, a desk by the
         *  fore wall or the after one, his chest by the other (judgement). */
        function cabin(x0, x1, run, i) {
          var m = (x0 + x1) / 2, ys = S.lined(m, lo(m) + 0.8), yi = inner(run, m), by = (i + (sign > 0 ? 1 : 0)) % 2 ? [x1 - 0.5, x1 - 0.05] : [x0 + 0.05, x0 + 0.42];
          put.cot([m, sign * (ys - 0.42)], Math.min(1.72, x1 - x0 - 0.12), 0.33, i % 2 ? "blanket" : "blanket_grey");
          var d = [yi + 1.0, yi + 1.62];
          if (d[1] > ys - 0.85) d = [ys - 1.5, ys - 0.88];
          put.solid(by, sign > 0 ? d : [-d[1], -d[0]], [0, 0.76], "wood", WHAT.cabin);
          var c = by[0] > m ? [x0 + 0.05, x0 + 0.38] : [x1 - 0.38, x1 - 0.05], e = [yi + 0.14, yi + 0.78];
          if (by[0] < m) put.solid(c, sign > 0 ? e : [-e[1], -e[0]], [0, 0.4], "locker", WHAT.chest);
        }

        // the bread bins right aft, as high as a man's chest
        if (!G.bins) return;
        var B = G.bins, top = lo(B[0]) + BIN_M, xs = B[0];
        while (xs > S.aft && S.lined(xs - 0.05, lo(xs) + 0.05) > B[2]) xs -= 0.05; // as far aft as her side leaves them room
        var along = P.add([xs, sign * B[2]], [B[1], sign * B[2]], { top: top }), athwart = P.add([B[1], sign * B[2]], [B[1], sign * S.lined(B[1], lo(B[1]) + 0.5)], { top: top });
        sheet(faces, [xs, B[1]], [0, 1], [], function (u, v) { return [u, sign * B[2], lerp(lo(u), top, v)]; }, [0, -sign, 0], "bulk", WHAT.bin, 0.5);
        sheet(faces, [0, 1], [0, 1], [], function (u, v) { var z = lerp(lo(B[1]), top, v); return [B[1], sign * lerp(B[2], S.lined(B[1], z) + M.LAP_M, u), z]; }, [1, 0, 0], "bulk", WHAT.bin, 0.5);
        sheet(faces, [xs, B[1]], [0, 1], [], function (u, v) { return [u, sign * lerp(B[2], Math.max(S.lined(u, top) + M.LAP_M, B[2]), v), top]; }, [0, 0, 1], "door", WHAT.bin, 0.5);
        [along, athwart].forEach(function (w) { board(faces, w, [0, w.l], [0, sign * 0.03], [BIN_M - 0.07, BIN_M], lo, "rail", WHAT.bin); });
        for (x = B[0]; x < B[1] - 0.3; x += 0.95) box(faces, [x, x + 0.07], sign > 0 ? [B[2] - 0.025, B[2]] : [-B[2], -B[2] + 0.025], [lo(x), top - 0.05], "rail", WHAT.bin, sign > 0 ? "+y-z+z" : "-y-z+z");
      });

      // the wall across its fore end, a door a side in it, shut, and the captain's pantry amidships
      var fore = P.add([S.wall, -S.lined(S.wall, 1)], [S.wall, S.lined(S.wall, 1)]), y0 = S.lined(S.wall, 1), T = G.pantry;
      sheet(faces, [-1, 1], [0, 1], [], function (t, v) { var z = lerp(lo(S.wall), hi(S.wall), v); return [S.wall - WALL_M, t * (S.lined(S.wall, z) + M.LAP_M), z]; }, [-1, 0, 0], "bulk", WHAT.bulk, 0.5);
      [-1, 1].forEach(function (s) {
        var m = y0 + s * (T[1] + (G.cabins_fore[3] - T[1]) / 2);
        doorway(faces, fore, [m - 0.38, m + 0.38], LOW_DOOR_M, lo, -1, false);
      });
      var cut = 0.18, corners = [[S.wall, -T[1]], [T[0] + cut, -T[1]], [T[0], -T[1] + cut], [T[0], T[1] - cut], [T[0] + cut, T[1]], [S.wall, T[1]]];
      for (var q = 1; q < corners.length; q++) standing(faces, P.add(corners[q - 1], corners[q]), lo, hi, "panel", WHAT.pantry);

      // the hatch to the fish room (or the ladderway's, which goes on down), a grating over it, and the
      // ladder up from beside it to the gun deck through the ladderway, with that deck's own deck over
      // seen through it; and a second hatch before it, where she has one
      var zh = lo(H[0]), ring = 0.1;
      [H].concat(G.fore_hatch ? [G.fore_hatch] : []).forEach(function (H) {
        var zh = lo(H[0]), Z = [zh, zh + 0.14];
        [[[H[0] - ring, H[1] + ring], [-H[2] - ring, -H[2]]], [[H[0] - ring, H[1] + ring], [H[2], H[2] + ring]], [[H[0] - ring, H[0]], [-H[2], H[2]]], [[H[1], H[1] + ring], [-H[2], H[2]]]].forEach(function (c) { box(faces, c[0], c[1], Z, "beam", WHAT.hatch, "-z"); });
        sheet(faces, [H[0], H[1]], [-H[2], H[2]], [], function (u, v) { return [u, v, zh + 0.06]; }, [0, 0, 1], "dark", WHAT.hatch);
        for (var x = H[0] + 0.07; x < H[1] - 0.04; x += 0.16) box(faces, [x, x + 0.06], [-H[2], H[2]], [zh + 0.07, zh + 0.11], "beam", WHAT.hatch, "-z-y+y");
        for (x = -H[2] + 0.07; x < H[2] - 0.04; x += 0.16) box(faces, [H[0], H[1]], [x, x + 0.06], [zh + 0.07, zh + 0.105], "beam", WHAT.hatch, "-z-x+x");
      });
      var h0 = hi(H[0]), h1 = h0 + M.PLANK_M + 0.14, over = { x: [H[0] - 0.9, H[1] + 0.9], y: [-1.5, 1.5], z: h0 + 1.95 };
      [[[H[0], H[1]], [-H[2] - 0.05, -H[2]], "-y"], [[H[0], H[1]], [H[2], H[2] + 0.05], "+y"], [[H[0] - 0.05, H[0]], [-H[2], H[2]], "-x"], [[H[1], H[1] + 0.05], [-H[2], H[2]], "+x"]].forEach(function (c) { box(faces, c[0], c[1], [h0 - M.BEAM_DEEP_M, h1], "beam", WHAT.hatch, c[2]); });
      sheet(faces, over.x, over.y, [], function (u, v) { return [u, v, over.z]; }, [0, 0, -1], "deckhead", "the deck over the gun deck", 0.6);
      [[over.x[0], 1], [over.x[1], -1]].forEach(function (e) { sheet(faces, over.y, [h1, over.z], [], function (u, v) { return [e[0], u, v]; }, [e[1], 0, 0], "bulk", "the gun deck", 0.7); });
      [[over.y[0], 1], [over.y[1], -1]].forEach(function (e) { sheet(faces, over.x, [h1, over.z], [], function (u, v) { return [u, e[0], v]; }, [0, e[1], 0], "bulk", "the gun deck", 0.7); });
      var foot = [H[2] + 0.34, zh], head = [-H[2] + 0.12, h1 - 0.04], LX = [H[0] + 0.1, H[1] - 0.1], run9 = 7, st = unit([0, head[1] - foot[1], foot[0] - head[0]]);
      for (var k = 1; k < run9; k++) {
        var f9 = k / run9, ty = lerp(foot[0], head[0], f9), tz = lerp(foot[1], head[1], f9);
        box(faces, LX, [ty - 0.1, ty + 0.1], [tz - 0.035, tz], "boards", WHAT.ladder, "-x+x");
      }
      LX.forEach(function (lx, j) {
        [[lx - 0.025, -1], [lx + 0.025, 1]].forEach(function (e) {
          faces.push({ pts: [[e[0], foot[0] - 0.13, foot[1]], [e[0], foot[0] + 0.13, foot[1]], [e[0], head[0] + 0.13, head[1]], [e[0], head[0] - 0.13, head[1]]], n: [e[1], 0, 0], cls: "beam", what: WHAT.ladder });
        });
        [[0.13, 1], [-0.13, -1]].forEach(function (e) {
          faces.push({ pts: [[lx - 0.025, foot[0] + e[0], foot[1]], [lx + 0.025, foot[0] + e[0], foot[1]], [lx + 0.025, head[0] + e[0], head[1]], [lx - 0.025, head[0] + e[0], head[1]]], n: [0, st[1] * e[1], st[2] * e[1]], cls: "beam", what: WHAT.ladder });
        });
      });
      stands.push([H[0] - ring, H[1] + ring, -H[2] - ring, H[2] + 0.4]);

      // the mizzen, stepped on this deck, and the tiller that sweeps under the beams abaft it, with
      // the sweep it runs on and the ropes that lead from it to her sides and so up to the wheel
      var end = G.tiller ? G.tiller[0] : -Infinity; // none: nothing for him to stoop under
      if (S.mast) {
        var mx = S.mast.x(1), r0 = S.mast.r;
        M.round(faces, S.mast.x, 0, r0, lo(mx), hi(mx) + 0.02, "timber", WHAT.mizzen);
        box(faces, [mx - 0.8, mx + 0.8], [-0.34, 0.34], [lo(mx), lo(mx) + 0.16], "beam", WHAT.step, "-z");
        stands.push([mx - 0.7, mx + 0.7, -0.3, 0.3]);
        end = Math.min(end, S.mast.x(1.5) - r0 - 0.35);
      }
      if (G.tiller) {
        var tz0 = function (tx) { return S.head(tx) + M.PLANK_M - TILLER_UNDER_M; }, from = S.aft + 0.4;
        [[1, 0, "+y"], [-1, 0, "-y"], [0, 1, "+z"], [0, -1, "-z"]].forEach(function (e) {
          sheet(faces, [from, end], [-1, 1], [], function (tx, v) {
            var t = lerp(TILLER_M[0], TILLER_M[1], (tx - from) / (end - from));
            return e[0] ? [tx, e[0] * t, tz0(tx) + v * t] : [tx, v * t, tz0(tx) + e[1] * t];
          }, [0, e[0], e[1]], "wood", WHAT.tiller, 0.6);
        });
        faces.push({ pts: [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(function (c) { return [end, c[0] * TILLER_M[1], tz0(end) + c[1] * TILLER_M[1]]; }), n: [1, 0, 0], cls: "iron", what: WHAT.tiller });
        var pin = hull.cabin_m && hull.cabin_m.rudder_head ? hull.cabin_m.rudder_head[0] : S.aft - 1.4, R = end - 0.18 - pin, most = Math.asin(Math.min(0.9, (G.cabins_aft[2] - 0.15) / R)), parts = 10;
        for (k = 0; k < parts; k++) {
          var w0 = lerp(-most, most, k / parts), w1 = lerp(-most, most, (k + 1) / parts), wm = (w0 + w1) / 2;
          var arc = function (w, rr) { return [pin + rr * Math.cos(w), rr * Math.sin(w)]; };
          [[R + 0.05, 1], [R - 0.05, -1]].forEach(function (e) {
            var A = arc(w0, e[0]), B9 = arc(w1, e[0]), za = tz0(A[0]) + 0.1;
            faces.push({ pts: [[A[0], A[1], za], [B9[0], B9[1], za], [B9[0], B9[1], za + 0.1], [A[0], A[1], za + 0.1]], n: [Math.cos(wm) * e[1], Math.sin(wm) * e[1], 0], cls: "beam", what: WHAT.sweep });
          });
          var C = [arc(w0, R - 0.05), arc(w1, R - 0.05), arc(w1, R + 0.05), arc(w0, R + 0.05)];
          faces.push({ pts: C.map(function (c) { return [c[0], c[1], tz0(c[0]) + 0.1]; }), n: [0, 0, -1], cls: "beam", what: WHAT.sweep });
          var D0 = arc(w0, R + 0.08), D1 = arc(w1, R + 0.08), zr = tz0(D0[0]) + 0.05;
          faces.push({ pts: [[D0[0], D0[1], zr], [D1[0], D1[1], zr], [D1[0], D1[1], zr + 0.035], [D0[0], D0[1], zr + 0.035]], n: [Math.cos(wm), Math.sin(wm), 0], cls: "cord", what: WHAT.rope });
        }
      }

      // the officers' table between the mast and the hatch, their chairs (none at its fore end, which is the way across), and the chart and the log
      // that the gunroom keeps (judgement); a bench by the bins
      var tx0 = (S.mast ? S.mast.x(1) : G.cabins_aft[0]) + 1.45, tx1 = H[0] - 0.75, tm = (tx0 + tx1) / 2, tl = tx1 - tx0, tt = lo(tm) + 0.742;
      put.table([tm, 0], [tl, 1.05], 0.74, "wood");
      for (k = 0; k < 4; k++) [-1, 1].forEach(function (s) { if (s > 0 || k !== 2) put.chair([tx0 + (tl * (k + 0.5)) / 4, s * (0.72 + (k % 2 ? 0.06 : 0))], [0, -s]); });
      faces.push({ pts: [[tm + 0.45, -0.38, tt], [tm + 1.2, -0.3, tt], [tm + 1.15, 0.22, tt], [tm + 0.4, 0.14, tt]], n: [0, 0, 1], cls: "chart", what: "the gunroom's chart" });
      [[0.25, 0.7], [0.6, 0.35]].forEach(function (l) { faces.push({ pts: [[tm + 0.5, lerp(-0.34, 0.1, l[0]), tt + 0.003], [tm + 1.1, lerp(-0.26, 0.18, l[1]), tt + 0.003], [tm + 1.1, lerp(-0.26, 0.18, l[1]) + 0.014, tt + 0.003], [tm + 0.5, lerp(-0.34, 0.1, l[0]) + 0.014, tt + 0.003]], n: [0, 0, 1], cls: "ink", what: "the gunroom's chart" }); });
      box(faces, [tm - 0.75, tm - 0.5], [-0.3, 0.06], [tt, tt + 0.05], "leather", "the gunroom's log book", "-z");

      var lamps = [put.lantern(tm - 0.25, 0, 0.4), G.bins ? put.lantern(G.cabins_aft[0] - 1.15, 1.35, 0.42) : put.lantern(S.aft + 0.9, 0, 0.42)];
      // and one beside the pantry, where the room runs on before the ladder
      if (S.wall - H[1] > 3) lamps.push(put.lantern(S.wall - 1.7, (G.pantry[1] + inner(G.cabins_fore, S.wall - 1.7)) / 2, 0.42));
      M.reckon(faces, {
        // the day comes down the ladderway alone, and that from under the quarterdeck (judgement)
        sources: [-0.35, 0.35].map(function (v) { return { at: [(H[0] + H[1]) / 2, v, h0 + 0.05], n: [0, 0, -1], area: (H[1] - H[0]) * H[2] * 0.9 }; }),
        lamps: lamps.map(function (l, j) { return l.concat(j ? 0.6 : 1); }), tables: tables,
        clear: function (p, q, soft) { return soft && shaded(tables, p, q) ? 0 : P.clear(p, q); },
        room: function (m) {
          var run = m[0] > G.cabins_aft[1] ? G.cabins_fore : G.cabins_aft, cab = m[0] > G.cabins_aft[0] - 0.1 && Math.abs(m[1]) > inner(run, m[0]) + 0.01;
          if (m[2] > h1 - 0.02) return { back: 0.55, lamp: 0.25 };
          return { back: cab ? BACK.cabins : BACK.gunroom, lamp: cab ? 0.36 : 0.13 };
        },
        near: function () { return false; },
      });
      kept = { key: "gunroom", faces: faces, lamps: lamps, stands: stands, plan: P, tiller: end };
      return kept;
    }

    function may(x, y) {
      var m = made();
      if (x < S.aft + 0.75 || x > S.wall - NEAR_M || Math.abs(y) > S.lined(x, S.deck(x) + 1.3) - NEAR_M) return false;
      return !m.stands.some(function (t) { return inside(t, x, y); }) && m.plan.free(x, y);
    }
    function eyeAt(x, y) {
      // stooping under the beams, and lower where the tiller is over him
      var high = Math.min(M.EYE_M, S.head(x) - M.BEAM_DEEP_M - S.deck(x) - STOOP_M), t = made().tiller;
      var under = S.head(x) + M.PLANK_M - TILLER_UNDER_M - TILLER_M[0] - 0.14 - S.deck(x);
      var near = Math.max(0, Math.min(1, (0.75 - Math.max(Math.abs(y) - 0.13, x - t, 0)) / 0.5));
      return lerp(high, Math.min(high, under), near * near * (3 - 2 * near));
    }
    return {
      id: "gunroom", places: ["gunroom"], closed: true, glass: false, lit: [0.85, 1], shape: S, shell: [],
      made: made, may: may,
      holds: function (e) { return e[0] > S.aft && e[0] < S.wall && e[2] > S.deck(e[0]) && e[2] < S.head(e[0]) && Math.abs(e[1]) < S.side(e[0], e[2]); },
      sees: function (e) { return this.holds(e); },
      start: function () { var x = G.hatch[0] - 0.1, y = 1.75; return { at: onDeck(S, x, y, eyeAt(x, y)), turn: 192 * RAD, rise: -9 * RAD }; },
      walk: function (from, dx, dy) { var p = stepped(may, from, dx, dy); return onDeck(S, p[0], p[1], eyeAt(p[0], p[1])); },
      named: function (p) {
        var run = p && runs.filter(function (q) { return p[0] > q[0] && p[0] < q[1] && Math.abs(p[1]) > inner(q, p[0]); })[0];
        if (!run) return "in her gunroom";
        var n = Math.min(run[4] - 1, Math.floor(((p[0] - run[0]) / (run[1] - run[0])) * run[4])) + (run === runs[1] ? runs[0][4] : 0);
        return "in " + ((G.berths || BERTHS)[p[1] > 0 ? 1 : 0][n] || "an officer's") + " cabin";
      },
      toPane: function () { return null; },
      window: function () { return null; },
    };
  }
  // whose each cabin is, from aft, larboard and then starboard, where her file says nothing of it: the
  // frigate's (ZAZ2563, which names them)
  var BERTHS = [["the purser's", "her third lieutenant's", "the master's", "her lieutenant of marines'"], ["the surgeon's", "her first lieutenant's", "her second lieutenant's", "her captain of marines'"]];

  /** Whether a table stands in the way from `a` to `b`. */
  function shaded(tables, a, b) {
    for (var i = 0; i < tables.length; i++) {
      var T = tables[i];
      if ((a[2] - T[4]) * (b[2] - T[4]) >= 0) continue;
      var t = (T[4] - a[2]) / (b[2] - a[2]), x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t;
      if (x > T[0] && x < T[1] && y > T[2] && y < T[3]) return true;
    }
    return false;
  }

  // -- under the forecastle -------------------------------------------------------------------

  function forecastleOf(graph, skeleton, cleared, holes) {
    var hull = graph.hull, G = hull.galley_m, decks = hull.profile && hull.profile.decks_m;
    if (!G || !decks || !decks.upper || !decks.forecastle) return null;
    var side = Projection.drawnSideAt(hull), low = decks.upper, up = decks.forecastle;
    var S = {
      aft: up[0][0], fore: Math.min(low[low.length - 1][0], up[up.length - 1][0]), side: side,
      deck: function (x) { return at(low, x); },
      head: function (x) { return at(up, x) - M.PLANK_M; },
      lined: function (x, z) { return Math.max(side(x, z) - M.LINING_M + 0.02, 0); },
    };
    // a ship of the line's has a wall before it, and begins at it
    var wall = ((hull.bulkheads_m || {}).upper || []).filter(function (x) { return x > S.aft && x < S.fore; })[0], walled = wall !== undefined;
    // and ends at her beakhead's, as far forward as her side stands up to the forecastle
    if (walled) { S.aft = wall; S.fore = Math.min(S.fore, hull.profile.rail_m[hull.profile.rail_m.length - 1][0] - 0.05); }
    var back = walled ? S.aft - (G.recess ? G.recess[0] : 0) : S.aft, C = G.cabins;
    // as far forward as her sides leave room for her stem's apron
    while (S.fore > S.aft && !(S.lined(S.fore, (S.deck(S.fore) + S.head(S.fore)) / 2) > 0.42)) S.fore -= 0.05;
    S.mast = M.mastIn(skeleton, S.aft, S.fore, S.head);
    var open = (holes || []).filter(function (h) { return h.port && h.deck === "upper" && h.quad[0][0] > S.aft; });
    var ports = (graph.ports || []).filter(function (p) { return p.deck === "upper" && p.x_m > S.aft; }).reduce(function (all, p) {
      return all.concat([1, -1].map(function (sign) {
        var h = open.filter(function (q) { return q.sign === sign && Math.abs((q.quad[0][0] + q.quad[1][0]) / 2 - p.x_m) < 0.1; })[0];
        return { sign: sign, open: !!h, rect: h ? [h.quad[0][0], h.quad[1][0], h.quad[0][1], h.quad[2][1]] : [p.x_m - p.width_m / 2, p.x_m + p.width_m / 2, p.sill_m, p.top_m] };
      }));
    }, []);
    var key = (cleared ? "cleared" : "") + ports.map(function (p) { return p.open ? 1 : 0; }).join("");
    var bow = bowspritOf(skeleton), B = G.sick_berth, V = G.stove, kept = null, cotsAbaft = false;
    var guns = ports.map(function (p) { var m = (p.rect[0] + p.rect[1]) / 2, y = side(m, p.rect[2]); return p.sign > 0 ? [m - 0.45, m + 0.45, y - 3.0, y] : [m - 0.45, m + 0.45, -y, -y + 3.0]; });

    function made() {
      if (kept) return kept;
      var faces = [], tables = [], stands = guns.slice(), P = plan(), put = M.joiner(faces, tables, stands, S.deck, S.head), lo = S.deck, hi = S.head, x, k;
      var beams = [], n = Math.max(1, Math.round((S.fore - S.aft) / M.BEAM_APART_M)), step = (S.fore - S.aft) / n;
      for (k = 1; k < n; k++) beams.push(S.aft + k * step);
      hullWithin(faces, S, S.aft, S.fore, { boards: "boards", head: "deckhead", beam: "beam", side: "side_within" }, beams, ports);
      var shellOf = faces.length;
      sheet(faces, [-1, 1], [0, 1], [], function (t, v) { var za = lerp(lo(S.fore), hi(S.fore), v); return [S.fore - 0.02, t * (S.lined(S.fore, za) + M.LAP_M), za]; }, [-1, 0, 0], walled ? "side_within" : "apron", walled ? WHAT.beakhead : WHAT.apron);

      if (S.mast) {
        var mx = S.mast.x(lo(G.stove[1]) + 1);
        M.round(faces, S.mast.x, 0, S.mast.r, lo(mx), hi(mx) + 0.02, "timber", WHAT.foremast);
        stands.push([mx - S.mast.r, mx + S.mast.r, -S.mast.r, S.mast.r]);
      }
      var F = G.bitts_fore;
      if (F) {
        bitts(faces, S, F, lo, hi);
        stands.push([F[0], F[0] + 0.5, -F[2], F[2]], [F[0], F[1] + 0.9, -F[3] - 0.18, -F[3] + 0.18], [F[0], F[1] + 0.9, F[3] - 0.18, F[3] + 0.18]);
      }
      // from the bitts, where they stand under her forecastle
      if (G.bitts_aft) standards(faces, G.bitts_aft, Math.max(S.aft + 0.05, G.bitts_aft[1]), V[1] + 0.6, lo);
      if (G.sheet_bitts) ofTheLine(G.sheet_bitts);
      if (walled) bulkhead().forEach(function (b) { P.add(b.a, b.b, { gaps: b.gaps }); });
      /** What a ship of the line has there besides: the posts of her topsail-sheet bitts about the fore
       *  mast, up through the deck over, and the boatswain's cabin and the carpenter's, shut. */
      function ofTheLine(T) {
        [[T[0], T[1]], [T[2], T[3]]].forEach(function (t) {
          [-1, 1].forEach(function (sgn) {
            var y = sgn * t[1], h9 = SHEET_BITT_M;
            box(faces, [t[0] - h9, t[0] + h9], [y - h9, y + h9], [lo(t[0]), hi(t[0]) + 0.02], "oak", WHAT.sheet_bitts, "-z+z");
            stands.push([t[0] - h9, t[0] + h9, y - h9, y + h9]);
          });
        });
        if (C) [-1, 1].forEach(function (sgn) {
          var cut = 0.18, ys = S.lined(C[1], lo(C[1]) + 1) + 0.05, name = sgn > 0 ? WHAT.carpenter : WHAT.boatswain;
          var line = [[C[0], sgn * C[2]], [C[1] - cut, sgn * C[2]], [C[1], sgn * (C[2] + cut)], [C[1], sgn * ys]];
          for (var q = 1; q < line.length; q++) {
            var w9 = P.add(line[q - 1], line[q]);
            if (q === 3) outToHerSide(faces, S, C[1], C[2] + cut, sgn, "panel", name);
            else standing(faces, w9, lo, hi, "panel", name);
            if (q === 1) doorway(faces, w9, [0.5, 1.15], LOW_DOOR_M, lo, -sgn, false);
          }
        });
      }

      // the stove on its hearth: the coppers in its after part, the open fire in the fore part under
      // a hood that draws to the funnel (ZAZ2564's plan of it; its irons are judgement)
      var z = lo((V[0] + V[1]) / 2), split = V[1] - 0.64, H = z + V[3], y0 = V[2], fz = z + 0.42;
      box(faces, [V[0] - 0.2, V[1] + 0.3], [-y0 - 0.05, y0 + 0.05], [z, z + 0.1], "brick", WHAT.stove, "-z");
      box(faces, [V[0], split], [-y0, y0], [z + 0.1, H - 0.2], "stove", WHAT.stove, "-z");
      box(faces, [V[0] - 0.03, split], [-y0 - 0.03, y0 + 0.03], [H - 0.2, H - 0.14], "iron", WHAT.stove);
      [-0.36, 0.36].forEach(function (c) { // the coppers' lids
        var cx = (V[0] + split) / 2, ring = [];
        for (k = 0; k < 10; k++) ring.push([cx + 0.27 * Math.cos((k * Math.PI) / 5), c + 0.27 * Math.sin((k * Math.PI) / 5)]);
        faces.push({ pts: ring.map(function (p) { return [p[0], p[1], H - 0.06]; }), n: [0, 0, 1], cls: "copper", what: WHAT.stove });
        ring.forEach(function (p, j) { var q = ring[(j + 1) % 10], m = ((j + 0.5) * Math.PI) / 5; faces.push({ pts: [[p[0], p[1], H - 0.14], [q[0], q[1], H - 0.14], [q[0], q[1], H - 0.06], [p[0], p[1], H - 0.06]], n: [Math.cos(m), Math.sin(m), 0], cls: "copper", what: WHAT.stove }); });
      });
      [-0.4, 0.4].forEach(function (c) { box(faces, [V[0] - 0.02, V[0]], [c - 0.24, c + 0.24], [z + 0.3, z + 0.72], "iron", WHAT.stove, "+x"); });
      // the open hearth: its back, its cheeks, the grate with the fire on it, the bars before it
      sheet(faces, [-y0, y0], [z + 0.1, H], [], function (u, v) { return [split + 0.005, u, v]; }, [1, 0, 0], "stove", WHAT.stove);
      [-1, 1].forEach(function (s) {
        box(faces, [split, V[1]], s > 0 ? [y0 - 0.05, y0] : [-y0, -y0 + 0.05], [z + 0.1, H - 0.32], "stove", WHAT.stove, "-z");
      });
      box(faces, [split, V[1] - 0.1], [-y0 + 0.05, y0 - 0.05], [fz - 0.06, fz], "iron", WHAT.stove, "-x");
      if (!cleared) {
        var at0 = faces.length, hx = (split + V[1] - 0.1) / 2;
        for (k = 0; k < 8; k++) {
          // the coals, and out of them the flames, each a tongue of four sides
          var ey = lerp(-0.56, 0.56, k / 7), tall = 0.13 + 0.15 * (((k * 5) % 8) / 7), fw = 0.075, lean = 0.03 * ((k % 3) - 1);
          box(faces, [split + 0.05 + 0.04 * (k % 3), V[1] - 0.17 - 0.04 * ((k + 1) % 3)], [ey - 0.085, ey + 0.085], [fz, fz + 0.05 + 0.02 * (k % 2)], "ember", WHAT.fire, "-z");
          [[1, 0], [0, 1], [-1, 0], [0, -1]].forEach(function (d) {
            faces.push({ pts: [[hx + (d[0] - d[1]) * fw, ey + (d[0] + d[1]) * fw, fz + 0.04], [hx + (d[0] + d[1]) * fw, ey + (d[1] - d[0]) * fw, fz + 0.04], [hx + lean, ey + lean, fz + tall]], n: [d[0], d[1], 0], cls: "flame", what: WHAT.fire });
          });
        }
        faces.slice(at0).forEach(function (f) { f.glows = true; });
      }
      for (k = 0; k < 4; k++) box(faces, [V[1] - 0.12, V[1] - 0.09], [-y0 + 0.05, y0 - 0.05], [fz + 0.02 + 0.07 * k, fz + 0.045 + 0.07 * k], "iron", WHAT.stove, "-y+y");
      // the hood, from over the hearth to the funnel, and the funnel to the deck over
      var fx = G.funnel[0], lower = [[split - 0.02, -y0], [V[1] + 0.05, -y0], [V[1] + 0.05, y0], [split - 0.02, y0]], neck = [[fx - 0.16, -0.16], [fx + 0.16, -0.16], [fx + 0.16, 0.16], [fx - 0.16, 0.16]], zn = H + 0.14;
      for (k = 0; k < 4; k++) {
        var a = lower[k], b = lower[(k + 1) % 4], c = neck[(k + 1) % 4], d = neck[k], m9 = [(a[0] + b[0]) / 2 - (neck[0][0] + neck[1][0]) / 2, (a[1] + b[1]) / 2];
        var nn = k % 2 ? unit([Math.sign(m9[0]) * 0.45, 0, 0.9]) : unit([0, Math.sign(m9[1]) * 0.45, 0.9]);
        faces.push({ pts: [[a[0], a[1], H - 0.3], [b[0], b[1], H - 0.3], [b[0], b[1], H - 0.24], [a[0], a[1], H - 0.24]], n: k % 2 ? [k === 1 ? 1 : -1, 0, 0] : [0, k ? 1 : -1, 0], cls: "iron", what: WHAT.stove });
        faces.push({ pts: [[a[0], a[1], H - 0.24], [b[0], b[1], H - 0.24], [c[0], c[1], zn], [d[0], d[1], zn]], n: nn, cls: "stove", what: WHAT.stove });
        faces.push({ pts: [[a[0], a[1], H - 0.3], [b[0], b[1], H - 0.3], [c[0], c[1], zn - 0.05], [d[0], d[1], zn - 0.05]], n: [-nn[0], -nn[1], -nn[2]], cls: "stove", what: WHAT.stove });
      }
      box(faces, [fx - 0.16, fx + 0.16], [-0.16, 0.16], [zn, hi(fx) + 0.02], "stove", WHAT.funnel, "-z+z");
      stands.push([V[0] - 0.2, V[1] + 0.3, -y0 - 0.1, y0 + 0.1]);
      [[[V[0], -y0], [V[1], -y0]], [[V[0], y0], [V[1], y0]], [[split, -y0], [split, y0]]].forEach(function (w) { P.add(w[0], w[1], { top: H - 0.1 }); });

      // the bowsprit's heel between its own bitts, on the line it has outside her
      // (in a two-decker it is a deck below, and here under the planks)
      if (bow && G.bowsprit_heel) {
        var e = Math.max(G.bowsprit_heel[0], S.aft), bz = function (q) { return bow.z(q); };
        for (k = 0; k < 10; k++) {
          (function (p, q) {
            var m = (p + q) / 2, u = unit([-bow.up, 0, 1]);
            sheet(faces, [e, S.fore], [0, 1], [], function (q9, v) { var w = lerp(p, q, v); return [q9 + u[0] * bow.r * Math.sin(w), bow.r * Math.cos(w), Math.min(bz(q9) + u[2] * bow.r * Math.sin(w), hi(q9) + 0.03)]; }, [u[0] * Math.sin(m), Math.cos(m), u[2] * Math.sin(m)], "timber", WHAT.bowsprit, 0.7);
          })((Math.PI * k) / 5, (Math.PI * (k + 1)) / 5);
        }
        var disc = [];
        for (k = 0; k < 10; k++) disc.push([e, bow.r * Math.cos((k * Math.PI) / 5), bz(e) + bow.r * Math.sin((k * Math.PI) / 5)]);
        faces.push({ pts: disc, n: [-1, 0, 0], cls: "beam", what: WHAT.bowsprit });
        [-1, 1].forEach(function (s) { box(faces, [e - 0.05, e + 0.27], s > 0 ? [bow.r, bow.r + 0.26] : [-bow.r - 0.26, -bow.r], [lo(e), hi(e)], "oak", WHAT.bowsprit, "-z+z"); });
        box(faces, [e + 0.02, e + 0.2], [-bow.r, bow.r], [bz(e) - bow.r - 0.26, bz(e) - bow.r - 0.02], "oak", WHAT.bowsprit, "-y+y");
        stands.push([e - 0.05, e + 0.27, -bow.r - 0.26, bow.r + 0.26]);
      }
      // the manger's boards across her bows
      var N = G.manger, yn = N && S.lined(N[1], lo(N[1]) + 0.1), line = N && [[N[1], -yn], [N[0], -0.65], [N[0], 0.65], [N[1], yn]];
      for (k = 1; N && k < 4; k++) {
        var w = P.add(line[k - 1], line[k], { top: lo(N[0]) + MANGER_M });
        standing(faces, w, lo, function (q) { return lo(q) + MANGER_M; }, "beam", WHAT.manger, 0.035);
        board(faces, w, [0, w.l], [0.05, -0.05], [MANGER_M - 0.03, MANGER_M + 0.03], lo, "oak", WHAT.manger);
      }

      // the cook's table to larboard between two guns, and two tubs by it (judgement)
      var gap = between(-1, C ? C[1] + 0.9 : V[0] - 0.4), gx = (gap[0] + gap[1]) / 2, gy = S.lined(gx, lo(gx) + 0.8);
      put.table([gx, -gy + 0.95], [Math.min(0.8, gap[1] - gap[0] - 0.2), 1.5], 0.78, "boards");
      tub([gx + 0.05, -gy + 2.1], 0.27, 0.46);
      tub([V[1] + 2.35, -2.55], 0.3, 0.5);
      function tub(c, r, high) {
        var zt = lo(c[0]);
        M.round(faces, function () { return c[0]; }, c[1], r, zt, zt + high, "wood", WHAT.tub);
        var ring = [];
        for (k = 0; k < 10; k++) ring.push([c[0] + r * Math.cos((k * Math.PI) / 5), c[1] + r * Math.sin((k * Math.PI) / 5), zt + high - 0.07]);
        faces.push({ pts: ring, n: [0, 0, 1], cls: "dark", what: WHAT.tub });
        stands.push([c[0] - r, c[0] + r, c[1] - r, c[1] + r]);
      }

      var lamps = [put.lantern(gx - 0.1, -gy + 1.95, 0.4)];
      if (!cleared) sick(put, P);
      function sick(put, P) {
        // the sick berth: canvas round it from the beams nearly to the deck, a way in by its after
        // corner; cots slung fore and aft in it where no gun is, and the surgeon's chest and table
        var end = (N ? N[0] : S.fore) - 0.2, ys = S.lined(B[0], lo(B[0]) + 1);
        canvas([B[0], ys], [B[0], B[2] + 0.72]);
        canvas([B[0], B[2]], [B[1], B[2]]);
        canvas([B[1], B[2]], [B[1] + 0.25, B[3]]);
        canvas([B[1] + 0.25, B[3]], [end, B[3]]);
        function canvas(a, b) {
          var w = P.add(a, b, { pass: CANVAS }), n = [w.d[1], -w.d[0]], folds = Math.max(2, Math.round(w.l / 0.32)), fold = function (i) { return i % 2 ? 0.035 : -0.035; };
          for (var i = 0; i < folds; i++) {
            (function (i) {
              var s0 = (w.l * i) / folds, s1 = (w.l * (i + 1)) / folds, turn = (fold(i + 1) - fold(i)) / (s1 - s0);
              [1, -1].forEach(function (way) {
                sheet(faces, [0, 1], [0, 1], [], function (u, v) {
                  var s = lerp(s0, s1, u), o = lerp(fold(i), fold(i + 1), u) + 0.004 * way, x = w.a[0] + w.d[0] * s + n[0] * o, y = w.a[1] + w.d[1] * s + n[1] * o;
                  var zc = lerp(lo(x) + 0.1, hi(x) - 0.16, v);
                  return [x, Math.min(y, S.lined(x, zc)), zc];
                }, unit([way * (n[0] - w.d[0] * turn), way * (n[1] - w.d[1] * turn), 0]), "canvas", WHAT.canvas, 0.6);
              });
            })(i);
          }
        }
        if (walled) return wards(end);
        var room = ports.filter(function (p) { return p.sign > 0 && p.rect[1] > B[0]; }).map(function (p) { return (p.rect[0] + p.rect[1]) / 2 + 0.62; });
        var c0 = room.length ? Math.max.apply(null, room) : B[1];
        // forward of the last gun there, or where that leaves no man's length, abaft it
        var before = end - c0 - 0.1 > 1.5 || !room.length, c1 = before ? end : c0 - 1.24, y9 = before ? B[3] + 0.3 : B[2] + 0.82;
        cotsAbaft = !before;
        if (!before) c0 = B[0];
        var long = Math.min(1.8, c1 - c0 - 0.1), cx = c0 + 0.08 + long / 2, wide = S.lined(cx + long / 2, lo(cx) + 0.8) - y9 + 0.05, many = Math.max(1, Math.min(3, Math.floor(wide / 0.78)));
        for (var i = 0; i < many; i++) put.cot([cx, y9 + (wide / many) * (i + 0.5)], long, 0.31, "blanket_grey");
        var gap = before ? between(1, B[0]) : [c1 + 1.24, end], t0 = before ? Math.max(gap[0], B[0] + 0.1) : gap[0], tx = (t0 + gap[1]) / 2, ty = S.lined(tx, lo(tx) + 0.8);
        put.table([tx, ty - 0.55], [Math.min(0.7, before ? gap[1] - B[0] - 0.25 : gap[1] - gap[0] - 0.06), 0.95], 0.74, "boards");
        put.solid([tx - 0.26, tx + 0.26].map(function (x) { return Math.min(Math.max(x, t0 + 0.05), gap[1] - 0.05); }), [ty - 0.85, ty - 0.45], [0.74, 1.0], "wood", WHAT.medicine);
        lamps.push(put.lantern(end - 0.3, B[3] + 0.4, 0.4));
      }
      /** The sick berth of a ship of the line, as long as her bows and with guns in it: cots athwart
       *  each clear length of it between two guns, and the surgeon's table and chest right forward. */
      function wards(end) {
        var mine = guns.filter(function (g, i) { return ports[i].sign > 0 && g[1] > B[0]; }).sort(function (p, q) { return p[0] - q[0]; });
        var at0 = B[0] + 0.1, inner = function (x) { return x < B[1] ? B[2] : B[3]; };
        mine.concat([[end - 0.75, end]]).forEach(function (g) {
          var long = Math.min(1.8, g[0] - at0 - 0.2), cx = (at0 + g[0]) / 2, y0 = inner(cx) + 0.25, wide = S.lined(cx + long / 2, lo(cx) + 0.8) - y0 - 0.05, many = Math.min(3, Math.floor(wide / 0.78));
          for (var i = 0; long > 1.6 && i < many; i++) put.cot([cx, y0 + (wide / many) * (i + 0.5)], long, 0.31, "blanket_grey");
          at0 = g[1];
        });
        var tx = end - 0.4, ty = inner(tx) + 0.75;
        put.table([tx, ty], [0.6, 0.95], 0.74, "boards");
        put.solid([tx - 0.22, tx + 0.22], [ty - 0.2, ty + 0.2], [0.74, 1.0], "wood", WHAT.medicine);
        lamps.push(put.lantern(B[1] - 1.2, B[2] + 0.4, 0.4));
      }
      /** The clear deck on her side `sign` between the gun next abaft and the gun next before `x`. */
      function between(sign, x) {
        var mine = guns.filter(function (g, i) { return ports[i].sign === sign; }).sort(function (p, q) { return p[0] - q[0]; });
        for (var i = 1; i < mine.length; i++) if (mine[i][0] > x) return [mine[i - 1][1] + 0.1, mine[i][0] - 0.1];
        return [x, x + 1];
      }

      // the day: in by the whole open end from the waist, and by every open port
      var sources = [], wideA = S.lined(S.aft, lo(S.aft) + 1);
      // (through a wall, by its two doors alone)
      if (walled) [-1, 1].forEach(function (sgn) {
        sources.push({ at: [back - 0.05, (sgn * (GALLEY_DOOR_M[0] + GALLEY_DOOR_M[1])) / 2, lo(back) + 0.9], n: [1, 0, 0], area: (GALLEY_DOOR_M[1] - GALLEY_DOOR_M[0]) * GALLEY_DOOR_HIGH_M * 0.8 });
      });
      for (k = 0; !walled && k < 6; k++) [0.25, 0.75].forEach(function (v) {
        sources.push({ at: [S.aft - 0.1, wideA * (((k + 0.5) / 6) * 2 - 1), lerp(lo(S.aft), hi(S.aft) - 0.2, v)], n: [1, 0, 0], area: ((2 * wideA * (hi(S.aft) - lo(S.aft) - 0.2)) / 12) * 0.9 });
      });
      ports.filter(function (p) { return p.open; }).forEach(function (p) {
        var r = p.rect, px = (r[0] + r[1]) / 2, pz = (r[2] + r[3]) / 2;
        sources.push({ at: [px, p.sign * S.lined(px, pz), pz], n: [0, -p.sign, 0], area: (r[1] - r[0]) * (r[3] - r[2]) * 0.6 });
      });
      // the fire where it burns, and what of it the deck over and the hood give back
      var fire = cleared ? [] : [[V[1] + 0.02, 0, fz + 0.22, 1.5], [V[0] + 0.9, 0, hi(V[0]) - 0.12, GLOW]];
      M.reckon(faces, {
        sources: sources, tables: tables,
        // by day the fire alone is seen to burn, and by night the lanterns with it
        lamps: fire.concat(lamps.map(function (l) { return l.concat(0.8); })),
        clear: function (p, q, soft) { return soft && shaded(tables, p, q) ? 0 : P.clear(p, q); },
        room: function () { return { back: BACK.forecastle, lamp: 0.04 }; },
        near: function (q) { return q[2] > S.head(q[0]) - 0.3; },
      });
      // what stands there first, and the deck, the beams and her side after it: what is hidden by it is
      // then not lit for nothing
      faces = faces.slice(shellOf).concat(faces.slice(0, shellOf));
      kept = { key: "forecastle" + key, faces: faces, lamps: lamps, stands: stands, plan: P };
      // through its doorway a ship of the line's galley lights little of the deck before it
      if (walled) kept.spill = [[back - 0.1, 0, lo(back) + 1.1, cleared ? 0.2 : 0.45]];
      else kept.spill = fire.map(function (f, i) { return i ? f : [f[0], f[1], f[2], -f[3]]; }).concat(lamps.map(function (l, i) { return l.concat(i ? 0.8 * CANVAS : 0.8); }));
      return kept;
    }

    function may(x, y) {
      var m = made();
      if (x < back + 0.15 || x > (G.manger ? G.manger[1] : S.fore - 0.3) || Math.abs(y) > S.lined(x, S.deck(x) + 1.3) - NEAR_M) return false;
      return !m.stands.some(function (t) { return inside(t, x, y); }) && m.plan.free(x, y);
    }
    function eyeAt(x) { return Math.min(M.EYE_M, S.head(x) - M.BEAM_DEEP_M - S.deck(x) - STOOP_M / 2); }
    /** Whether (x, y) is within the sick berth's canvas. */
    function berthed(x, y) {
      if (cleared || x < B[0]) return false;
      return y > (x < B[1] ? B[2] : B[3]);
    }
    var shell = [];
    // the after bitts, in the open before the forecastle or under it, as hers are; their heads no higher
    // than the deck over them there
    if (G.bitts_aft) bitts(shell, S, G.bitts_aft, S.deck, null, G.bitts_aft[1] > S.aft ? S.head : null);
    if (walled) bulkhead().forEach(function (b, n) {
      var w = { a: b.a, b: b.b, d: b.d, l: b.l, gaps: b.gaps };
      if (n % 4 === 0) outToHerSide(shell, S, S.aft, RECESS_HALF_M[1], n ? 1 : -1, "wall", WHAT.galley_wall);
      else standing(shell, w, S.deck, S.head, "wall", WHAT.galley_wall);
      b.gaps.forEach(function (g, i) { // each door hung at its outer edge, open against the wall
        [[g[0] - 0.05, g[0]], [g[1], g[1] + 0.05]].forEach(function (f) { board(shell, w, f, [0.05, -0.05], [0, GALLEY_DOOR_HIGH_M + 0.05], S.deck, "rail", WHAT.galley_wall); });
        var y = b.a[1] + (i ? g[1] : g[0]), x1 = b.a[0] - 0.03, leaf = g[1] - g[0] - 0.02;
        box(shell, [x1 - leaf, x1], i ? [y, y + 0.04] : [y - 0.04, y], [S.deck(x1) + 0.03, S.deck(x1) + GALLEY_DOOR_HIGH_M], "door", "the galley's door");
      });
    });
    /** The wall before a ship of the line's galley, seen from above, from larboard to starboard: each
     *  piece with its doorways. */
    function bulkhead() {
      var ys = S.lined(S.aft, S.deck(S.aft) + 1) + 0.06, h = RECESS_HALF_M, D = GALLEY_DOOR_M, top = S.deck(back) + GALLEY_DOOR_HIGH_M;
      var line = [[S.aft, -ys], [S.aft, -h[1]], [back, -h[0]], [back, h[0]], [S.aft, h[1]], [S.aft, ys]], out = [];
      for (var i = 1; i < line.length; i++) {
        var a = line[i - 1], b = line[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
        out.push({ a: a, b: b, l: l, d: [(b[0] - a[0]) / l, (b[1] - a[1]) / l], gaps: i === 3 ? [[h[0] - D[1], h[0] - D[0], top], [h[0] + D[0], h[0] + D[1], top]] : [] });
      }
      return out;
    }
    var zf = at(up, G.funnel[0]), fx0 = G.funnel[0];
    box(shell, [fx0 - 0.15, fx0 + 0.15], [-0.15, 0.15], [zf, zf + 0.5], "iron", WHAT.funnel, "-z");
    box(shell, [fx0 - 0.19, fx0 + 0.19], [-0.19, 0.19], [zf + 0.5, zf + 0.56], "iron", WHAT.funnel);
    return {
      id: "forecastle", places: ["galley", "sick berth"], open: true, closed: false, glass: true, day: 0.72, lit: cleared ? [0, 1] : [0.6, 1], shape: S, shell: shell, key: key,
      made: made, may: may, ports: ports,
      edge: function () { return { x: S.aft, way: 1, wide: 3, over: lineOf(S.head, S.aft, S.fore) }; },
      holds: function (e) { return e[0] > S.aft && e[0] < S.fore && e[2] > S.deck(e[0]) && e[2] < S.head(e[0]) + 0.02 && Math.abs(e[1]) < side(e[0], e[2]); },
      // from everywhere but on the forecastle itself: it is open to the waist, and by its ports
      // one with a wall before it, from abaft that by its doorway, and from off her by a port open there
      sees: function (e) {
        if (walled && e[0] > S.aft && !(Math.abs(e[1]) < side(e[0], e[2])) && !ports.some(function (p) { return p.open && p.sign * e[1] > 0; })) return false;
        return !(e[0] > S.aft + 0.5 && e[0] < S.fore + 1 && e[2] > S.head(e[0]) && Math.abs(e[1]) < side(e[0], e[2]) - 0.3);
      },
      start: function (place) {
        var sickly = place === "sick berth", x = sickly ? B[1] + 0.5 : V[1] + 1.58, y = sickly ? B[3] + 0.5 : -1.75, turn = sickly ? 16 : 152;
        // in a ship of the line's by its after end, inboard of the gun there, with the length of it before him
        if (sickly && walled) { x = B[0] + 0.45; y = B[2] + 0.36; }
        // where the cots hang abaft the gun, at its other end, looking aft to them
        if (sickly && !walled && made() && cotsAbaft) { x = G.manger[0] - 0.55; turn = 122; }
        var p = may(x, y) ? [x, y] : stepped(function () { return true; }, [x, y], 0, 0);
        return { at: onDeck(S, p[0], p[1], eyeAt(p[0])), turn: turn * RAD, rise: -13 * RAD };
      },
      walk: function (from, dx, dy) { var p = stepped(may, from, dx, dy); return onDeck(S, p[0], p[1], eyeAt(p[0])); },
      named: function (p) { return p && berthed(p[0], p[1]) ? "in her sick berth" : "in her galley"; },
      // the open port nearest to where he stands in it, on the side he looks to: over the gun run
      // out in the middle of it, in the corner that is toward where he looks
      window: function (turn, place) {
        var s = Math.sin(turn) > 0 ? 1 : -1, x = this.start(place).at[0], mid = function (p) { return (p.rect[0] + p.rect[1]) / 2; };
        var p = ports.filter(function (q) { return q.open && q.sign === s; }).sort(function (a, b) { return Math.abs(mid(a) - x) - Math.abs(mid(b) - x); })[0];
        if (!p) return null;
        var x1 = Math.cos(turn) < 0 ? p.rect[0] + PORT_IN_M : p.rect[1] - PORT_IN_M, z1 = p.rect[3] - PORT_IN_M;
        return [x1, s * (side(x1, z1) - 0.02), z1];
      },
      // to an open port he looks out of, as far as her side's outer face
      toPane: function (eye, way) {
        var best = null;
        ports.forEach(function (p) {
          if (!p.open || way[1] * p.sign < 0.05) return;
          var px = (p.rect[0] + p.rect[1]) / 2, t = (p.sign * side(px, p.rect[2]) - eye[1]) / way[1], x = eye[0] + way[0] * t, z = eye[2] + way[2] * t;
          if (t < 0 || x < p.rect[0] - 0.1 || x > p.rect[1] + 0.1 || z < p.rect[2] - 0.1 || z > p.rect[3] + 0.1) return;
          best = [Math.min(p.rect[1] - 0.12, Math.max(p.rect[0] + 0.12, x)), p.sign * (side(px, p.rect[2]) - 0.02), Math.min(p.rect[3] - 0.1, Math.max(p.rect[2] + 0.1, z))];
        });
        return best;
      },
    };
  }

  /** A pair of riding bitts: two posts and the cross-piece abaft them, and with `hi` their
   *  standards forward of them; `over`, the deck over them where it is not `hi`. */
  function bitts(faces, S, B, lo, hi, over) {
    var z = lo(B[1]), post = [B[1] - 0.37, B[1]];
    [-1, 1].forEach(function (s) { box(faces, post, [s * B[3] - 0.18, s * B[3] + 0.18], [z, Math.min(z + BITTS_M[0], hi || over ? (hi || over)(B[1]) : Infinity)], "oak", WHAT.bitts, "-z"); });
    box(faces, [B[0], B[1] - 0.37], [-B[2], B[2]], [z + BITTS_M[1], z + BITTS_M[2]], "oak", WHAT.bitts);
    if (hi) standards(faces, B, B[1], B[1] + 1.5, lo);
  }

  /** The standards before a pair of bitts, a knee a side along the deck from `x0` to `x1`. */
  function standards(faces, B, x0, x1, lo) {
    [-1, 1].forEach(function (s) {
      var y = [s * B[3] - 0.12, s * B[3] + 0.12], line = [], x, i;
      for (i = 0; i <= 8; i++) { x = lerp(x0, x1, i / 8); line.push([x, lo(x) + 0.14 + 0.5 * Math.pow(Math.max(0, 1 - (x - B[1]) / 1.1), 2)]); }
      for (i = 1; i < line.length; i++) {
        var a = line[i - 1], b = line[i];
        y.forEach(function (q, j) { faces.push({ pts: [[a[0], q, lo(a[0])], [b[0], q, lo(b[0])], [b[0], q, b[1]], [a[0], q, a[1]]], n: [0, j ? 1 : -1, 0], cls: "oak", what: WHAT.bitts }); });
        faces.push({ pts: [[a[0], y[0], a[1]], [b[0], y[0], b[1]], [b[0], y[1], b[1]], [a[0], y[1], a[1]]], n: unit([a[1] - b[1], 0, b[0] - a[0]]), cls: "oak", what: WHAT.bitts });
      }
      faces.push({ pts: [[x1, y[0], lo(x1)], [x1, y[1], lo(x1)], [x1, y[1], line[8][1]], [x1, y[0], line[8][1]]], n: [1, 0, 0], cls: "oak", what: WHAT.bitts });
    });
  }

  /** The bowsprit's own line, carried in from where she draws it: {z (by x), up, r}; null for none. */
  function bowspritOf(skeleton) {
    var f = skeleton.figures.filter(function (q) { return q.kind === "spar" && q.cls === "bowsprit" && q.pts; })[0];
    if (!f) return null;
    var p = f.pts, a = p[0][0] < p[1][0] ? p[0] : p[1], b = a === p[0] ? p[1] : p[0], up = (b[2] - a[2]) / (b[0] - a[0] || 1);
    return { up: up, r: 0.29, z: function (x) { return a[2] + up * (x - a[0]); } };
  }

  // -- every space of hers --------------------------------------------------------------------

  /** Her captain's rooms (`Rooms.of`'s) as a space, or her wardroom. */
  function cabinOf(rooms) {
    return {
      id: rooms.mess ? "wardroom" : "cabin", places: [rooms.mess ? "wardroom" : "cabin"], closed: false, glass: true, lit: [0, 1], shape: rooms.shape, shell: [], rooms: rooms,
      made: function () {
        var m = Rooms.within(rooms, rooms.open || []);
        m.lamps = m.lamps || [m.lamp];
        m.spill = m.spill || [m.lamp.concat(1)];
        return m;
      },
      // her bulkheads down, the cabin is one with the gun deck
      edge: function () { var S = rooms.shape; return rooms.cleared ? { x: S.fore, way: -1, wide: rooms.mess ? 4 : S.fore - S.wall, over: lineOf(S.head, rooms.mess ? S.fore - 4 : S.wall, S.fore) } : null; },
      holds: function (e) { return Rooms.holds(rooms, e); },
      sees: function (e) { return Rooms.sees(rooms, e); },
      start: function () { return { at: Rooms.start(rooms), turn: Math.PI, rise: -6 * RAD }; },
      walk: function (from, dx, dy) { return Rooms.walk(rooms, from, dx, dy); },
      named: function (p) { return Rooms.named(rooms, p); },
      toPane: function (eye, way) { return Rooms.toPane(rooms, eye, way); },
      // of her stern windows the middle one, or the outermost on the side he looks to; and abeam,
      // her quarter gallery's light that is toward where he looks
      window: function (turn) {
        var astern = Math.cos(turn) < -0.49, hand = Math.sin(turn) > 0 ? 1 : -1;
        var across = rooms.panes.filter(function (p) { return astern ? p.n[0] < -0.5 : p.n[1] * hand > 0.5; }).map(function (p) {
          return p.pts.reduce(function (a, q) { return [a[0] + q[0] / 4, a[1] + q[1] / 4, a[2] + q[2] / 4]; }, [0, 0, 0]).map(function (v, i) { return v - 0.03 * p.n[i]; });
        });
        var s = Math.sin(turn), to = Math.abs(s) < 0.35 ? 0 : s > 0 ? 9 : -9;
        if (!astern && Math.abs(Math.sin(turn)) < 0.75) return null; // `stands.ABEAM_BY`, and a little over
        return across.sort(function (a, b) {
          return astern ? Math.abs(a[1] - to) - Math.abs(b[1] - to) : (b[0] - a[0]) * Math.cos(turn);
        })[0] || null;
      },
    };
  }

  var KEPT = typeof WeakMap === "function" ? new WeakMap() : null; // by hull, and by what changes in each

  function spaces(graph, skeleton, cleared, rooms, holes) {
    var kept = (KEPT && KEPT.get(graph.hull)) || {}, out = [];
    function keep(name, key, make) {
      if (!kept[name] || kept[name].key !== key) kept[name] = { key: key, space: make() };
      return kept[name].space;
    }
    if (rooms) out.push(keep("cabin" + rooms.key, "", function () { return cabinOf(rooms); }));
    if (rooms && rooms.under) out.push(keep("wardroom" + rooms.under.key, "", function () { return cabinOf(rooms.under); }));
    var mast = function (x0, x1) { var m = skeleton.figures.filter(function (f) { return f.kind === "spar" && f.cls === "mast" && f.pts && f.pts[0][0] > x0 && f.pts[0][0] < x1; }); return m.length; };
    out.push(keep("gunroom", String(mast(-30, 0)), function () { return gunroomOf(graph, skeleton); }));
    var ports = (holes || []).filter(function (h) { return h.port && h.deck === "upper"; }).map(function (h) { return h.sign * Math.round(h.quad[0][0] * 100); }).join();
    out.push(keep("forecastle", [!!cleared, mast(0, 30), ports].join("|"), function () { return forecastleOf(graph, skeleton, cleared, holes); }));
    if (KEPT) KEPT.set(graph.hull, kept);
    return out.filter(Boolean);
  }

  return { spaces: spaces };
});
