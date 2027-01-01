/* water.js: where she meets the water, for the WebGL view's own sea alone (package 135, the trial of
 * a richer view on the 36-gun frigate, step 3; docs/design/Plan-Package135-Frigate.md): the road
 * she has come through the water, her waterline, and the heights she raises on it. The shapes are
 * reckoned here; `ShipGL` draws them into its maps of the water about her and wets her side.
 *
 * All of it comes of what the page has already: her heading, her way through the water (the served
 * sea's `way`, or her speed and her leeway) and her heel. The road is kept in metres about herself,
 * from wherever the page began to look: no place is asked for, kept or told.
 *
 * - `track()`, `follow(track, t, heading, way)`: her road, carried on by the game's clock; begun, and
 *   begun again after a leap of the clock, as if she had come straight on by the way she has now.
 * - `road(track, heading, way, ahead)`: that road in her own axes (x forward, y to starboard), from
 *   `ahead` metres before her middle to its end: each [x, y, metres astern of her middle, metres a
 *   second she made there, seconds since her middle was there, the metres she had run by then, which
 *   are the water's own and do not change as she goes on].
 * - `lineOf(hull)`: her waterline: its two ends, its half-breadths between them, its greatest.
 * - `about(track, graph, snap, t, sea)`: all that `ShipGL` is given of it for one picture.
 * - `bowWave(speed)`: the height of her bow wave; `waveM(speed)`: the length of the waves that keep
 *   her company.
 * The waves are those of the deep water, as the seaway's are: one that keeps pace with a ship at v
 * is 2 pi v^2 / g long. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("./projection.js"));
  else root.Water = factory(root.Projection);
})(typeof self !== "undefined" ? self : this, function (Projection) {
  "use strict";
  var G_MS2 = 9.81;
  // the road kept astern, a point every so many metres of it; and a leap of the game's clock past
  // which the road between is not known, and is begun again, as it is where the clock goes back by
  // more than the page's own easing of it (judgement, all four)
  var ROAD_M = 340, POINT_M = 5, LEAP_S = 60, BACK_S = 2;
  // the metres of her run over which the patterns laid along the road come round
  var RUN_M = 512;
  // the half-breadths of her waterline told to the card, from end to end
  var BREADTHS = 33;
  // how high her bow wave stands, as a share of v^2 / 2g, the height water is thrown to by the
  // whole of her way: a frigate's full bow (judgement), and the most it is drawn
  var BOW_SHARE = 0.95, BOW_MOST_M = 1.8;
  // the least way that raises anything worth drawing, m/s
  var LEAST_MS = 0.25;

  /** Her way through the water, metres a second north and east: the sea's own word of it, or by her
   *  heading, her speed (served in metres a second) and her leeway. */
  function wayOf(snap) {
    var ship = (snap && snap.ship) || {}, h = ship.heading;
    if (typeof h !== "number") return [0, 0];
    var way = snap.seaway && snap.seaway.way;
    if (way) return [way[0], way[1]];
    var v = ship.speed_through_water || 0, to = h + (ship.leeway || 0);
    return [v * Math.cos(to), v * Math.sin(to)];
  }

  var tracks = 0; // each road a number of its own
  function track() {
    return { id: ++tracks, t: null, at: [0, 0], run: 0, points: [] };
  }

  /** Her road as it would be had she come straight on by `way`. */
  function begun(tr, t, way) {
    var v = Math.hypot(way[0], way[1]);
    tr.t = t;
    tr.at = [0, 0];
    tr.run = 0;
    tr.points = [];
    if (v < LEAST_MS) return tr;
    for (var s = POINT_M; s <= ROAD_M; s += POINT_M) tr.points.push([(-way[0] / v) * s, (-way[1] / v) * s, v, t - s / v, -s]);
    return tr;
  }

  function follow(tr, t, way) {
    if (tr.t === null || t < tr.t - BACK_S || t - tr.t > LEAP_S) return begun(tr, t, way);
    if (t <= tr.t) return tr;
    var dt = t - tr.t, v = Math.hypot(way[0], way[1]), from = tr.at;
    tr.t = t;
    if (v * dt < 1e-6) return tr;
    tr.at = [from[0] + way[0] * dt, from[1] + way[1] * dt];
    tr.run += v * dt;
    var last = tr.points[0] || from, gone = Math.hypot(tr.at[0] - last[0], tr.at[1] - last[1]);
    if (!tr.points.length) tr.points.unshift([from[0], from[1], v, t - dt, tr.run - v * dt]);
    if (gone >= POINT_M) {
      // the clock may run many metres between two pictures: a point for every few of them
      var n = Math.floor(gone / POINT_M);
      for (var i = 1; i <= n; i++) {
        var f = (i * POINT_M) / gone;
        tr.points.unshift([last[0] + (tr.at[0] - last[0]) * f, last[1] + (tr.at[1] - last[1]) * f, v, t - (1 - f) * Math.min(dt, gone / v), tr.run - (1 - f) * gone]);
      }
    }
    for (var k = 0, s = 0, p = tr.at; k < tr.points.length; k++) {
      s += Math.hypot(tr.points[k][0] - p[0], tr.points[k][1] - p[1]);
      p = tr.points[k];
      if (s > ROAD_M) {
        tr.points.length = k + 1;
        break;
      }
    }
    return tr;
  }

  function road(tr, heading, way, ahead) {
    var c = Math.cos(heading), s = Math.sin(heading), v = Math.hypot(way[0], way[1]), out = [];
    // told from the last whole RUN_M of them, over which the card's patterns come round
    var base = Math.floor(tr.run / RUN_M) * RUN_M;
    function put(p, astern, speed, age, run) {
      var n = p[0] - tr.at[0], e = p[1] - tr.at[1];
      out.push([n * c + e * s, -n * s + e * c, astern, speed, age, run - base]);
    }
    var on = v > 1e-6 ? [way[0] / v, way[1] / v] : [c, s];
    put([tr.at[0] + on[0] * ahead, tr.at[1] + on[1] * ahead], -ahead, v, v > 1e-6 ? -ahead / v : 0, tr.run + ahead);
    put(tr.at, 0, v, 0, tr.run);
    var astern = 0, last = tr.at;
    tr.points.forEach(function (p) {
      var d = Math.hypot(p[0] - last[0], p[1] - last[1]);
      if (d < 0.5) return;
      astern += d;
      put(p, astern, p[2], tr.t - p[3], p[4]);
      last = p;
    });
    return out;
  }

  var LINES = typeof WeakMap === "function" ? new WeakMap() : null; // once a hull
  function lineOf(hull) {
    var kept = LINES && LINES.get(hull);
    if (kept) return kept;
    var at = Projection.drawnSideAt(hull), rail = hull.profile.rail_m, a = rail[0][0], b = rail[rail.length - 1][0];
    function wide(x) {
      var hb = at(x, 0);
      return hb > 0 ? hb : 0;
    }
    // from her middle out to where her side leaves the water
    function end(to) {
      var lo = (a + b) / 2, hi = to;
      if (wide(hi) > 0.05) return hi;
      for (var i = 0; i < 40; i++) {
        var m = (lo + hi) / 2;
        if (wide(m) > 0.05) lo = m;
        else hi = m;
      }
      return lo;
    }
    var aft = end(a), fore = end(b), hb = [], most = 0;
    for (var i = 0; i < BREADTHS; i++) {
      hb.push(wide(aft + ((fore - aft) * i) / (BREADTHS - 1)));
      most = Math.max(most, hb[i]);
    }
    kept = { aft: aft, fore: fore, breadths: hb, half: most };
    if (LINES) LINES.set(hull, kept);
    return kept;
  }

  /** Her half-breadths where the water meets her as she goes, heeled by `heel` with her bow wave
   *  `bow` metres high up her flare, `wave` its length and `lean` the side it stands higher on: from
   *  her after end to her fore end, her starboard side's and then her larboard's. */
  function breadthsAt(hull, line, heel, bow, wave, lean) {
    var at = Projection.drawnSideAt(hull), c = Math.cos(heel), s = Math.sin(heel), out = [];
    [1, -1].forEach(function (side) {
      line.breadths.forEach(function (hb, i) {
        var x = line.aft + ((line.fore - line.aft) * i) / (BREADTHS - 1);
        var up = 1.2 * bow * (1 + side * lean) * Math.exp(-(line.fore - x) / Math.max(0.5 * wave, 2)), y = hb, z = 0;
        for (var k = 0; k < 3; k++) {
          z = (up + side * y * s) / c;
          y = Math.max(at(Math.min(x, line.fore - 0.05), z) || 0, 0);
        }
        out.push(Math.max(y * c + side * z * s, 0));
      });
    });
    return out;
  }

  function bowWave(v) {
    return v < LEAST_MS ? 0 : Math.min((BOW_SHARE * v * v) / (2 * G_MS2), BOW_MOST_M);
  }
  function waveM(v) {
    return (2 * Math.PI * v * v) / G_MS2;
  }

  // how much higher the water stands on the side she presses on: by her heel and by her leeway
  // (judgement), and the most of it
  var LEAN_BY_HEEL = 1.5, LEAN_BY_LEEWAY = 2, LEAN_MOST = 0.65;
  // her wet side above the water as it lies: always wet, and by the sea's height and her roll's reach
  // (judgement)
  var WET_M = 0.22, WET_BY_SEA = 0.55, WET_MOST_M = 2.4;

  /** What `ShipGL` draws of the water about her at `t`: {key, road, line, heading, at (metres north
   *  and east of where the page began to look, so that the foam lies still in the water as she goes
   *  by), v, bow, wave, lean (to starboard more than nought), wet}. `sea`: `ShipGL.seawayAt`'s. */
  function about(tr, graph, snap, t, sea) {
    var way = wayOf(snap), heading = snap.ship.heading, v = Math.hypot(way[0], way[1]), line = lineOf(graph.hull);
    follow(tr, t, way);
    var across = -way[0] * Math.sin(heading) + way[1] * Math.cos(heading);
    var lean = LEAN_BY_HEEL * Math.sin(snap.ship.heel || 0) + (v > LEAST_MS ? (LEAN_BY_LEEWAY * across) / v : 0);
    lean = Math.max(-LEAN_MOST, Math.min(LEAN_MOST, lean));
    var roll = ((((snap.seaway || {}).motion || {}).roll_deg || 0) * Math.PI) / 180;
    var heel = snap.ship.heel || 0, bow = bowWave(v), wave = waveM(v);
    return {
      key: [tr.id, Math.round(t * 5), heading.toFixed(3), v.toFixed(2), lean.toFixed(2), heel.toFixed(2)].join("|"),
      road: road(tr, heading, way, line.fore + 12),
      line: line,
      breadths: breadthsAt(graph.hull, line, heel, bow, wave, lean),
      heading: heading,
      at: tr.at,
      v: v,
      bow: bow,
      share: BOW_SHARE / (2 * G_MS2),
      most: BOW_MOST_M,
      wave: wave,
      lean: lean,
      wet: Math.min(WET_M + (sea && sea.waves ? WET_BY_SEA * sea.waves.high : 0) + line.half * Math.sin(Math.abs(roll)), WET_MOST_M),
    };
  }

  return { about: about, wayOf: wayOf, track: track, follow: follow, road: road, lineOf: lineOf, breadthsAt: breadthsAt, bowWave: bowWave, waveM: waveM, constants: { ROAD_M: ROAD_M, POINT_M: POINT_M, LEAP_S: LEAP_S, BREADTHS: BREADTHS, LEAST_MS: LEAST_MS } };
});
