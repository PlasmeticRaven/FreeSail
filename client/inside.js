/* inside.js: what is under her raised decks, for the WebGL view alone (package 135, the trial of a
 * richer view on the 36-gun frigate; the owner's V-g78: "some parts of the ship have bulkheads where
 * there would be none, which blocks some of the nice open lower decks/overhangs"). Pure geometry, in
 * her own metres (x ahead, y to starboard, z up from her water).
 *
 * `opened(graph, skeleton)` (the skeleton rigged already, if it is to be: `Rigging.rigged`) gives any
 * ship with a hull drawn from her lines two words: `lit`, the sky's own light falls in her shadows, and
 * `stirs`, the water is moved by her (`client/water.js`; `freesail/physics/her_wake.py` has the same
 * rule). An open boat has neither. And it gives a ship whose file says what walls she has across her
 * (the hull's `bulkheads_m`) her skeleton with the made-up walls at her decks' ends left out (the figures
 * `closes`, kept in their places and not drawn), and with `inside`, what is there in life:
 * {key, faces}, each face {pts, n, cls}:
 * - over each deck that runs on under a higher one, that one's underside (`deckhead`) from side to
 *   side, and its beams (`beam`), as far as she is open;
 * - the breast beam along the higher deck's open end;
 * - her own walls (`wall`), from the deck they stand on to the one above;
 * - the sill, the top, the cheeks and the frame of each open port, which is a hole in her side
 *   (`holes`, cut by `ShipGL`) wherever there is something true behind it (V-g79).
 * Where her file gives her captain's rooms (`cabin_m`), they are `rooms` (`client/rooms.js`), her stern
 * lights and her galleries' are windows and no longer marks, and the ports with a room behind them
 * are holes too. `cleared`: she is cleared for action, and her walls are down. Every space of hers that
 * can be stood in is in `spaces` (`client/below.js`); what is under her forecastle, where her file says
 * what stands there, is that space's own to draw, and is left out of `inside`.
 * Any ship with quarter galleries has them and her stern's windows from her own shape
 * (`client/galleries.js`), blind where no room is behind them. What else there is of a ship whose file
 * says nothing of her walls is as it was. The plain view keeps the made-up walls: its painter's order has
 * no place for what is within her, and its eye, level with the sea, sees little of it.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("./projection.js"), require("./rooms.js"), require("./below.js"), require("./galleries.js"));
  else root.Inside = factory(root.Projection, root.Rooms, root.Below, root.Galleries);
})(typeof self !== "undefined" ? self : this, function (Projection, Rooms, Below, Galleries) {
  "use strict";
  // the deck's planks and its beams (Steel's for a 36-gun frigate are of this order; judgement), her
  // plan's beams on the upper deck 1.3 m apart (ZAZ2564, drawn in red); her side's own thickness, in
  // which they end
  var PLANK_M = 0.08, BEAM_DEEP_M = 0.2, BEAM_WIDE_M = 0.22, BEAM_APART_M = 1.3, WITHIN_M = 0.12;

  // each in the words under the pointer
  var WHAT = { deckhead: "the deck over, from beneath", beam: "a deck beam", wall: "a bulkhead", apron: "the stem's apron", boards: "hull deck", coat: "a mast's coat", reveal: "a gun port's side", frame: "a gun port's frame" };

  // half the breadth of her stem's apron (judgement)
  var APRON_M = 0.42;
  // a deck that ends within this of the rail's ends is shut in by her bows
  var SHUT_M = 4;
  // a mast that comes up through a deck close by its open end (the main mast through the quarterdeck,
  // her profile, ZAZ2561): so near its end, the deck is carried past the mast by this; and the coat of
  // tarred canvas round a mast where it passes a deck, its height and its breadth at the foot
  // (judgement)
  var CLEAR_M = 0.2; // what lies on deck is kept this far from a wall
  var NEAR_END_M = 0.7, PAST_MAST_M = 0.35, COAT_HIGH_M = 0.3, COAT_WIDE_M = 0.13, MAST_RADIUS = 1 / 72;

  /** Her lower masts as they are drawn: each {x(z), r, low, high}. */
  function mastsOf(sk) {
    var by = {};
    sk.figures.forEach(function (f) {
      if (f.kind !== "spar" || f.cls !== "mast" || !f.pts) return;
      (by[f.id] = by[f.id] || []).push(f.pts[0], f.pts[1]);
    });
    return Object.keys(by).map(function (id) {
      var p = by[id].sort(function (q, w) { return q[2] - w[2]; }), a = p[0], b = p[p.length - 1];
      return { r: (b[2] - a[2]) * MAST_RADIUS, low: a[2], high: b[2], x: function (z) { return a[0] + ((b[0] - a[0]) * (z - a[2])) / (b[2] - a[2] || 1); } };
    });
  }

  function at(points, x) {
    if (x <= points[0][0]) return points[0][1];
    for (var i = 1; i < points.length; i++) {
      var p = points[i - 1], q = points[i];
      if (x <= q[0]) return p[1] + ((q[1] - p[1]) * (x - p[0])) / (q[0] - p[0] || 1);
    }
    return points[points.length - 1][1];
  }

  /** Whether her lower deck is a gun deck: a two-decker's, which has ports. */
  function gunDeckBelow(hull) { return !!((hull.profile.ports_m || {}).lower || []).length; }

  /** The stretches of the deck `low` that lie under the deck `high` and are open: [aft, fore] each,
   *  from wall to wall, and to the high deck's own ends where the low one goes on beyond them, but for her
   *  bows, at `bows` (a ship of the line's forecastle ends short of the deck under it); those shut in at both ends by her walls or by her bow or stern are her rooms, and are left dark until they are
   *  drawn. */
  function openUnder(low, high, walls, bows) {
    var a = Math.max(low[0][0], high[0][0]), b = Math.min(low[low.length - 1][0], high[high.length - 1][0]);
    var cuts = [a].concat(walls.filter(function (x) { return x > a && x < b; }), [b]), out = [];
    for (var i = 1; i < cuts.length; i++) {
      var aft = i === 1 && high[0][0] > low[0][0] + 0.5, fore = i === cuts.length - 1 && high[high.length - 1][0] < low[low.length - 1][0] - 0.5 && b < bows - SHUT_M;
      if (aft || fore) out.push([cuts[i - 1], cuts[i], aft, fore]);
    }
    return out;
  }

  /** Whether any of her deck `word` is open to the sky, so that it, and what of it is under the deck over
   *  it, is seen from without. */
  function seen(decks, word) {
    var L = decks[word], runs = [[L[0][0], L[L.length - 1][0]]];
    Object.keys(decks).forEach(function (w) {
      var H = decks[w], a = H[0][0] - 0.5, b = H[H.length - 1][0] + 0.5, mid = (Math.max(a, L[0][0]) + Math.min(b, L[L.length - 1][0])) / 2;
      if (w === word || !(at(H, mid) > at(L, mid) + 1)) return;
      runs = [].concat.apply([], runs.map(function (r) { return [[r[0], Math.min(r[1], a)], [Math.max(r[0], b), r[1]]]; })).filter(function (r) { return r[1] > r[0]; });
    });
    return runs.length > 0;
  }

  function laid(hull, masts) {
    var decks = hull.profile.decks_m || {}, words = Object.keys(decks), side = Projection.drawnSideAt(hull), faces = [];
    var rail = hull.profile.rail_m, ends = [rail[0][0], rail[rail.length - 1][0]];
    function wide(x, z) { return Math.max(side(x, z) - WITHIN_M, 0.05); }
    function face(pts, n, cls) { faces.push({ pts: pts, n: n, cls: cls, what: WHAT[cls] }); }
    /** A beam athwart her at `x`, its top at `z`. */
    function beam(x, z, deep, half) {
      var y = wide(x, z - deep / 2), x0 = x - half, x1 = x + half, d = z - deep;
      face([[x0, -y, d], [x1, -y, d], [x1, y, d], [x0, y, d]], [0, 0, -1], "beam");
      face([[x0, -y, z], [x0, y, z], [x0, y, d], [x0, -y, d]], [-1, 0, 0], "beam");
      face([[x1, -y, z], [x1, y, z], [x1, y, d], [x1, -y, d]], [1, 0, 0], "beam");
    }
    words.forEach(function (low) {
      var walls = (hull.bulkheads_m || {})[low] || [];
      // the next deck over this one, wherever there is one
      words.forEach(function (high) {
        if (high === low) return;
        var L = decks[low], H = decks[high];
        // one that stands nowhere over it is not the deck over it: a poop, and the forecastle
        if (!(Math.max(L[0][0], H[0][0]) < Math.min(L[L.length - 1][0], H[H.length - 1][0]))) return;
        var mid = (Math.max(L[0][0], H[0][0]) + Math.min(L[L.length - 1][0], H[H.length - 1][0])) / 2;
        if (!(at(H, mid) > at(L, mid) + 1) || words.some(function (w) { return w !== low && w !== high && decks[w][0][0] < mid && decks[w][decks[w].length - 1][0] > mid && at(decks[w], mid) > at(L, mid) + 0.5 && at(decks[w], mid) < at(H, mid) - 0.5; })) return;
        // a deck all covered is not seen from without, but for one with gun ports, by them and from end
        // to end of it: a two-decker's lower gun deck
        var runs = seen(decks, low) ? openUnder(L, H, walls, ends[1]) : gunDeckBelow(hull) && low === "lower" && high === "upper" ? [[Math.max(L[0][0], H[0][0]), Math.min(L[L.length - 1][0], H[H.length - 1][0]), false, false]] : [];
        runs.forEach(function (run) {
          var first = faces.length;
          // the open end carried past a mast that comes up through it there; one that stands before its
          // end is clear of it (the razee's mizen, before her roundhouse: ZAZ2371's note)
          [[2, 0, -1], [3, 1, 1]].forEach(function (e) {
            if (!run[e[0]]) return;
            var x = run[e[1]], z = at(H, x), near = masts.filter(function (m) { return m.high > z && m.low < z && e[2] * (x - m.x(z)) >= 0 && Math.abs(m.x(z) - x) < m.r + NEAR_END_M; })[0];
            var past = near ? near.x(z) + e[2] * (near.r + PAST_MAST_M) : x;
            if (!near || e[2] * (past - x) <= 0) return;
            var a = Math.min(x, past), b = Math.max(x, past), ya = wide(a, z), yb = wide(b, z);
            face([[a, -ya, z], [b, -yb, z], [b, yb, z], [a, ya, z]], [0, 0, 1], "boards");
            run[e[1]] = past;
          });
          var n = Math.max(1, Math.round((run[1] - run[0]) / BEAM_APART_M)), step = (run[1] - run[0]) / n;
          for (var i = 0; i < n; i++) {
            var a = run[0] + i * step, b = a + step, za = at(H, a) - PLANK_M, zb = at(H, b) - PLANK_M, ya = wide(a, za), yb = wide(b, zb);
            face([[a, -ya, za], [b, -yb, zb], [b, yb, zb], [a, ya, za]], [0, 0, -1], "deckhead");
            if (i || !run[2]) beam(a + (i ? 0 : BEAM_WIDE_M / 2), za, BEAM_DEEP_M, BEAM_WIDE_M / 2);
          }
          // the breast beam along an open end, up to the deck's own top
          [[run[2], run[0], 1], [run[3], run[1], -1]].forEach(function (e) {
            if (!e[0]) return;
            var from = faces.length;
            beam(e[1] + (e[2] * BEAM_WIDE_M) / 2, at(H, e[1]) + 0.02, PLANK_M + BEAM_DEEP_M * 1.3, BEAM_WIDE_M / 2);
            faces.slice(from).forEach(function (f) { f.breast = true; });
          });
          // where her bows shut the run in, her stem's apron, the broad timber that stands across the
          // angle of her sides there
          if (!run[3] && walls.indexOf(run[1]) < 0 && run[1] > ends[1] - SHUT_M) {
            var zm = (at(L, run[1]) + at(H, run[1])) / 2, xa = run[1];
            while (xa > run[0] && !(side(xa, zm) > APRON_M)) xa -= 0.05;
            var lo = at(L, xa), hi = at(H, xa) - PLANK_M;
            face([[xa, -APRON_M, lo], [xa, APRON_M, lo], [xa, APRON_M, hi], [xa, -APRON_M, hi]], [-1, 0, 0], "apron");
          }
          [run[0], run[1]].forEach(function (x) {
            if (walls.indexOf(x) < 0) return;
            var z0 = at(L, x), z1 = at(H, x) - PLANK_M, left = [], right = [];
            for (var k = 0; k <= 4; k++) {
              var z = z0 + ((z1 - z0) * k) / 4, y = wide(x, z);
              right.push([x, y, z]);
              left.unshift([x, -y, z]);
            }
            face(right.concat(left), [x === run[0] ? 1 : -1, 0, 0], "wall");
          });
          // what a room there would draw of it in its own light: all but the breast beam; where her
          // galley has a wall before it, that wall alone, with the doorway in it
          var shut = walls.some(function (x) { return x > H[0][0]; });
          if (high === "forecastle") faces.slice(first).forEach(function (f) { f.forward = shut ? f.cls === "wall" : f.cls !== "boards" && !f.breast; });
        });
      });
    });
    // each mast's coat on every deck it passes
    masts.forEach(function (m) {
      words.forEach(function (w) {
        var D = decks[w], x = m.x(at(D, m.x(0))), z = at(D, x);
        if (!seen(decks, w) || z < m.low - 0.3 || z > m.high || x < D[0][0] || x > D[D.length - 1][0]) return;
        for (var i = 0; i < 10; i++) {
          var p = (Math.PI * i) / 5, q = (Math.PI * (i + 1)) / 5, n = (p + q) / 2, foot = m.r + COAT_WIDE_M, top = m.r + 0.015, hx = m.x(z + COAT_HIGH_M);
          face([[x + foot * Math.cos(p), foot * Math.sin(p), z], [x + foot * Math.cos(q), foot * Math.sin(q), z], [hx + top * Math.cos(q), top * Math.sin(q), z + COAT_HIGH_M], [hx + top * Math.cos(p), top * Math.sin(p), z + COAT_HIGH_M]], [0.92 * Math.cos(n), 0.92 * Math.sin(n), 0.39], "coat");
        }
      });
    });
    return { faces: faces };
  }

  // the side's own thickness at a port (judgement: a frigate's topside, frame and planking), and the
  // width of the port's frame as it is seen from within
  var THROUGH_M = 0.25, FRAME_M = 0.07;

  /** Whether there is something true behind a port of the deck `word` at `x`: the open air, where no
   *  deck is over that one there, or a deck drawn within (`openUnder`); else it stays dark. */
  function trueBehind(hull, word, x, rooms) {
    if (rooms && [rooms].concat(rooms.under || []).some(function (r) { return word === r.shape.on && x < r.shape.fore; })) return true;
    if (word === "lower") return gunDeckBelow(hull);
    var decks = hull.profile.decks_m;
    if (hull.galley_m && word === "upper" && decks.forecastle && x > decks.forecastle[0][0]) return true; // her galley (`client/below.js`)
    var L = decks[word], rail = hull.profile.rail_m, over = [];
    if (!L) return false;
    Object.keys(decks).forEach(function (w) {
      var H = decks[w];
      if (w !== word && H[0][0] <= x && H[H.length - 1][0] >= x && at(H, x) > at(L, x) + 1) over.push(H);
    });
    return over.every(function (H) {
      return seen(decks, word) && openUnder(L, H, (hull.bulkheads_m || {})[word] || [], rail[rail.length - 1][0]).some(function (r) { return r[0] < x && x < r[1]; });
    });
  }

  /** Her open ports as holes (the owner's V-g79: "make the gun ports see-through when open onto an
   *  actual deck or open space"): {figures, holes, faces, key}. Each open port with something true
   *  behind it is a hole {sign, quad ([x, z] of its corners, the sill's two first)}, for `ShipGL` to
   *  cut out of the side it is in, its own dark face left out; and its sill, its top, its two cheeks
   *  and its frame within. A port shut, or one with nothing drawn behind it, is as it was. */
  function portsOf(graph, sk, rooms) {
    var holes = [], faces = [], ports = graph.ports || [];
    var sideAt = Projection.drawnSideAt(graph.hull);
    var figures = sk.figures.map(function (f) {
      // a lower studding-sail boom swings at the fore channels, on her side: what the view draws of
      // it from her middle line to her side is not there
      // (or, where it is longer than what stands out from her, from her other side)
      var lower = f.kind === "spar" && f.cls === "studdingsail_boom" && f.pts.length === 2, across = lower && /\.lower\./.test(f.id) && f.pts[0][1] * f.pts[1][1] < 0;
      if (lower && (across || Math.abs(f.pts[0][1]) < 0.5)) {
        var a = f.pts[0], b = f.pts[1], hb = sideAt(a[0], a[2]);
        if (!(hb > 0.5 && Math.abs(b[1]) > hb)) return f;
        var from = across ? -Math.abs(a[1]) : Math.abs(a[1]), t = (hb - from) / (Math.abs(b[1]) - from);
        return Object.assign({}, f, { pts: [[a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t], b] });
      }
      if (f.kind !== "hull" || f.part !== "port" || f.cls !== "open") return f;
      var mid = (f.pts[0][0] + f.pts[1][0]) / 2, port = ports.filter(function (p) { return Math.abs(p.x_m - mid) < 0.05 && Math.abs(p.sill_m - f.pts[0][2]) < 0.3; })[0];
      if (!port || !trueBehind(graph.hull, port.deck, mid, rooms)) return f;
      var sign = f.side === "starboard" ? 1 : -1, p = f.pts, inner = p.map(function (q) { return [q[0], q[1] - sign * THROUGH_M, q[2]]; });
      holes.push({ sign: sign, port: true, deck: port.deck, quad: p.map(function (q) { return [q[0], q[2]]; }) });
      var ways = [[0, 0, 1], [-1, 0, 0], [0, 0, -1], [1, 0, 0]];
      for (var i = 0; i < 4; i++) {
        var j = (i + 1) % 4, n = ways[i];
        faces.push({ pts: [p[i], p[j], inner[j], inner[i]], n: n, cls: "reveal", what: WHAT.reveal });
        // the frame within, a board's edge round the hole
        var wide = function (q) { return [q[0] - n[0] * FRAME_M, q[1], q[2] - n[2] * FRAME_M]; };
        faces.push({ pts: [inner[i], inner[j], wide(inner[j]), wide(inner[i])], n: [0, -sign, 0], cls: "frame", what: WHAT.frame });
      }
      return Object.assign({}, f, { undrawn: true });
    });
    return { figures: figures, holes: holes, faces: faces, key: holes.map(function (h) { return h.sign * Math.round(h.quad[0][0] * 100) + "/" + Math.round(h.quad[0][1] * 100); }).join() };
  }

  /** A yard sent down on deck with its sail, which the plain view lays by its mast, clear of a wall
   *  that would stand across it there: moved along her to the side its middle is of (the razee's mizen
   *  royal yard, before her captain's coach). */
  function clearOfWalls(hull, figures) {
    var walls = [];
    Object.keys(hull.bulkheads_m).forEach(function (w) {
      hull.bulkheads_m[w].forEach(function (x) { walls.push([x, at(hull.profile.decks_m[w], x)]); });
    });
    if (!walls.length) return figures;
    return figures.map(function (f) {
      if (f.kind !== "spar" || f.state !== "sent_down_flying" || f.pts.length !== 2) return f;
      var a = Math.min(f.pts[0][0], f.pts[1][0]), b = Math.max(f.pts[0][0], f.pts[1][0]), z = f.pts[0][2];
      var wall = walls.filter(function (w) { return a < w[0] && w[0] < b && z > w[1] && z < w[1] + 2; })[0];
      if (!wall) return f;
      var by = (a + b) / 2 > wall[0] ? wall[0] + CLEAR_M - a : wall[0] - CLEAR_M - b;
      return Object.assign({}, f, { pts: f.pts.map(function (p) { return [p[0] + by, p[1], p[2]]; }) });
    });
  }

  var KEPT = typeof WeakMap === "function" ? new WeakMap() : null; // once a hull
  // a figure left out, the same one from snapshot to snapshot, so that her hull's mesh is kept
  var LEFT = typeof WeakMap === "function" ? new WeakMap() : null;
  function leftOut(f) {
    var g = LEFT && LEFT.get(f);
    if (!g) {
      g = Object.assign({}, f, { undrawn: true });
      if (LEFT) LEFT.set(f, g);
    }
    return g;
  }

  function opened(graph, sk, cleared) {
    var hull = graph.hull;
    if (!hull.profile || hull.open) return sk;
    sk = Object.assign({}, sk, { lit: true, stirs: true });
    if (!hull.bulkheads_m || !hull.profile.decks_m) {
      var outer = outsideOf(hull);
      return outer ? Object.assign(sk, { figures: marked(sk.figures), inside: outer }) : sk;
    }
    var masts = mastsOf(sk), key = JSON.stringify([hull.bulkheads_m, masts.map(function (m) { return [Math.round(m.x(0) * 100), Math.round(m.high * 100)]; })]);
    var inside = KEPT && KEPT.get(hull);
    if (!inside || inside.key !== key) {
      inside = Object.assign(laid(hull, masts), { key: key });
      if (KEPT) KEPT.set(hull, inside);
    }
    var rooms = Rooms ? Rooms.of(graph, sk, cleared) : null, ports = portsOf(graph, sk, rooms);
    ports.figures = clearOfWalls(hull, ports.figures);
    var out = Object.assign({}, sk, {
      figures: ports.figures,
      opened: true,
      holes: ports.holes,
      holesKey: ports.key,
      inside: { key: inside.key + ports.key, faces: inside.faces.concat(ports.faces), ropes: [] },
    });
    var without = rooms ? null : outsideOf(hull);
    if (rooms) {
      fitted(out, inside, ports, rooms);
      out.rooms = rooms;
    } else if (without) {
      out.figures = marked(ports.figures);
      out.inside.key += "|" + without.key;
      out.inside.faces = out.inside.faces.concat(without.faces);
    }
    var spaces = Below ? Below.spaces(graph, sk, !!cleared, rooms, ports.holes) : [];
    if (!spaces.length) return out;
    out.spaces = spaces;
    var forward = spaces.some(function (s) { return s.id === "forecastle"; });
    if (forward) out.inside.faces = out.inside.faces.filter(function (f) { return !f.forward; });
    spaces.forEach(function (s) { out.inside.faces = out.inside.faces.concat(s.shell); });
    return out;
  }

  /** `figures` without the plain marks of her stern's lights and the boxes of her galleries, which are drawn
   *  from her own shape (`Galleries`). */
  function marked(figures) {
    return figures.map(function (f) { return f.kind === "hull" && (f.part === "light" || f.part === "gallery") ? leftOut(f) : f; });
  }

  var OUTER = typeof WeakMap === "function" ? new WeakMap() : null; // once a hull
  /** Her galleries and her stern as they are seen from without, for a ship with no room of hers behind any
   *  of their windows: {key, faces}; null for a ship with no gallery. */
  function outsideOf(hull) {
    if (!Galleries || !Galleries.tiers(hull).length) return null;
    var kept = OUTER && OUTER.get(hull);
    if (!kept) {
      kept = { key: "without " + JSON.stringify([hull.profile.form.stern.galleries_m, hull.profile.rail_m[0]]), faces: [], ropes: [] };
      Galleries.outsides(kept.faces, hull, { tiers: [], bands: [] }, { gallery: "her quarter gallery", sash: "a window's bars", rails: "a rail of hers" });
      if (OUTER) OUTER.set(hull, kept);
    }
    return kept;
  }

  /** Her captain's rooms, and her wardroom where she has one (`rooms.under`), taken into her skeleton
   *  `out`: their windows, and her walls up or down. */
  function fitted(out, inside, ports, rooms) {
    var shells = [];
    out.figures = marked(ports.figures);
    out.holes = ports.holes;
    [rooms].concat(rooms.under || []).forEach(function (r) {
      r.open = ports.holes.filter(function (h) { return Rooms.opensIn(r, h); });
      out.holes = out.holes.concat(r.holes);
      out.holesKey += "|" + r.key;
      out.inside.key += "|" + r.key;
      shells = shells.concat(r.shell);
    });
    // her walls down, where she is cleared; else the doors in the one that is seen from the gun deck
    out.inside.faces = (rooms.cleared ? inside.faces.filter(function (f) { return f.cls !== "wall"; }) : inside.faces).concat(ports.faces, shells);
  }

  return { opened: opened };
});
