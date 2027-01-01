/* inside.js: what is under her raised decks, for the WebGL view alone (package 135, the trial of a
 * richer view on the 36-gun frigate; the owner's V-g78: "some parts of the ship have bulkheads where
 * there would be none, which blocks some of the nice open lower decks/overhangs"). Pure geometry, in
 * her own metres (x ahead, y to starboard, z up from her water).
 *
 * `opened(graph, skeleton)` gives a ship whose file says what walls she has across her (the hull's
 * `bulkheads_m`) her skeleton with the made-up walls at her decks' ends left out (the figures
 * `closes`, kept in their places and not drawn), and with `inside`, what is there in life:
 * {key, faces}, each face {pts, n, cls}:
 * - over each deck that runs on under a higher one, that one's underside (`deckhead`) from side to
 *   side, and its beams (`beam`), as far as she is open;
 * - the breast beam along the higher deck's open end;
 * - her own walls (`wall`), from the deck they stand on to the one above.
 * Any other ship's skeleton as it was. The plain view keeps the made-up walls: its painter's order has
 * no place for what is within her, and its eye, level with the sea, sees little of it.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("./projection.js"));
  else root.Inside = factory(root.Projection);
})(typeof self !== "undefined" ? self : this, function (Projection) {
  "use strict";
  // the deck's planks and its beams (Steel's for a 36-gun frigate are of this order; judgement), her
  // plan's beams on the upper deck 1.3 m apart (ZAZ2564, drawn in red); her side's own thickness, in
  // which they end
  var PLANK_M = 0.08, BEAM_DEEP_M = 0.2, BEAM_WIDE_M = 0.22, BEAM_APART_M = 1.3, WITHIN_M = 0.12;

  function at(points, x) {
    if (x <= points[0][0]) return points[0][1];
    for (var i = 1; i < points.length; i++) {
      var p = points[i - 1], q = points[i];
      if (x <= q[0]) return p[1] + ((q[1] - p[1]) * (x - p[0])) / (q[0] - p[0] || 1);
    }
    return points[points.length - 1][1];
  }

  /** The stretches of the deck `low` that lie under the deck `high` and are open: [aft, fore] each,
   *  from wall to wall, and to the high deck's own ends; those shut in at both ends by her walls or by
   *  her bow or stern are her rooms, and are left dark until they are drawn. */
  function openUnder(low, high, walls, ends) {
    var a = Math.max(low[0][0], high[0][0]), b = Math.min(low[low.length - 1][0], high[high.length - 1][0]);
    var cuts = [a].concat(walls.filter(function (x) { return x > a && x < b; }), [b]), out = [];
    for (var i = 1; i < cuts.length; i++) {
      var aft = i === 1 && a > ends[0] + 2, fore = i === cuts.length - 1 && b < ends[1] - 2;
      if (aft || fore) out.push([cuts[i - 1], cuts[i], aft, fore]);
    }
    return out;
  }

  function laid(hull) {
    var decks = hull.profile.decks_m || {}, words = Object.keys(decks), side = Projection.drawnSideAt(hull), faces = [];
    var rail = hull.profile.rail_m, ends = [rail[0][0], rail[rail.length - 1][0]];
    function wide(x, z) { return Math.max(side(x, z) - WITHIN_M, 0.05); }
    function face(pts, n, cls) { faces.push({ pts: pts, n: n, cls: cls }); }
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
        var L = decks[low], H = decks[high], mid = (Math.max(L[0][0], H[0][0]) + Math.min(L[L.length - 1][0], H[H.length - 1][0])) / 2;
        if (!(at(H, mid) > at(L, mid) + 1) || words.some(function (w) { return w !== low && w !== high && decks[w][0][0] < mid && decks[w][decks[w].length - 1][0] > mid && at(decks[w], mid) > at(L, mid) + 0.5 && at(decks[w], mid) < at(H, mid) - 0.5; })) return;
        openUnder(L, H, walls, ends).forEach(function (run) {
          if (low !== "upper") return; // her lower deck is not seen: its hatches are for the rooms' step
          var n = Math.max(1, Math.round((run[1] - run[0]) / BEAM_APART_M)), step = (run[1] - run[0]) / n;
          for (var i = 0; i < n; i++) {
            var a = run[0] + i * step, b = a + step, za = at(H, a) - PLANK_M, zb = at(H, b) - PLANK_M, ya = wide(a, za), yb = wide(b, zb);
            face([[a, -ya, za], [b, -yb, zb], [b, yb, zb], [a, ya, za]], [0, 0, -1], "deckhead");
            if (i || !run[2]) beam(a + (i ? 0 : BEAM_WIDE_M / 2), za, BEAM_DEEP_M, BEAM_WIDE_M / 2);
          }
          // the breast beam along an open end, up to the deck's own top
          [[run[2], run[0], 1], [run[3], run[1], -1]].forEach(function (e) {
            if (e[0]) beam(e[1] + (e[2] * BEAM_WIDE_M) / 2, at(H, e[1]) + 0.02, PLANK_M + BEAM_DEEP_M * 1.3, BEAM_WIDE_M / 2);
          });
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
        });
      });
    });
    return { key: words.join() + JSON.stringify(hull.bulkheads_m), faces: faces, ropes: [] };
  }

  var KEPT = typeof WeakMap === "function" ? new WeakMap() : null; // once a hull
  function opened(graph, sk) {
    var hull = graph.hull;
    if (!hull.bulkheads_m || !hull.profile || !hull.profile.decks_m) return sk;
    var inside = KEPT && KEPT.get(hull);
    if (!inside) {
      inside = laid(hull);
      if (KEPT) KEPT.set(hull, inside);
    }
    return Object.assign({}, sk, { opened: true, inside: inside });
  }

  return { opened: opened };
});
