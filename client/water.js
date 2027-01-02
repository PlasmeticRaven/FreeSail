/* water.js: where she meets the water, for the WebGL view's own sea alone (package 135, the trial of
 * a richer view on the 36-gun frigate, step 3; docs/design/Plan-Package135-Frigate.md): the road
 * she has come through the water, her waterline, and the heights she raises on it. The shapes are
 * reckoned here; `ShipGL` draws them into its maps of the water about her and wets her side.
 *
 * All of it comes of her snapshot: her heading, her way through the water (the served sea's `way`,
 * or her speed and her leeway), her heel, and the way she has come, which the game keeps by the
 * second and serves (`wake`; freesail/physics/her_wake.py). Nothing is kept here from one picture
 * to the next: a page that has watched her for an hour, one opened this moment and a model's
 * picture draw one wake. It is metres about herself; no place is asked for, kept or told.
 *
 * - `roadOf(snap, t, way)`: her road at `t`, {at, run, points}: her middle's own figures, by which
 *   the patterns of the foam lie still in the water (metres north and east, and the metres she has
 *   run), and the road astern of it, the nearest first, each {at: metres north and east of her
 *   middle, v: metres a second she made there, age: seconds since}. Past what is served, or where
 *   nothing is (a game just loaded), it lies straight on astern as far as SURE_M and no farther.
 * - `road(road, heading, way, ahead)`: that road in her own axes (x forward, y to starboard), from
 *   `ahead` metres before her middle to its end: each [x, y, metres astern of her middle, metres a
 *   second she made there, seconds since her middle was there, the metres she had run by then, which
 *   are the water's own and do not change as she goes on].
 * - `lineOf(hull)`: her waterline: its two ends, its half-breadths between them, its greatest.
 * - `about(graph, snap, t, sea)`: all that `ShipGL` is given of it for one picture.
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
  // the road drawn astern; a point every so many metres of what is laid here; and how far astern of
  // her middle a straight line is sure of where the way she came is not known, a little past a
  // frigate's stern: in her wear and in her tack it is there within half her breadth of her road
  // (measured: tests/test_her_wake.py)
  var ROAD_M = 340, POINT_M = 5, SURE_M = 26;
  // the metres of her run over which the patterns laid along the road come round (and the game's)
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

  function roadOf(snap, t, way) {
    var v = Math.hypot(way[0], way[1]), wake = snap.wake || null, points = [], i;
    // since the snapshot: she goes on by the way she has in it
    var on = typeof snap.tick === "number" ? t - snap.tick : 0, at = [way[0] * on, way[1] * on], run = v * on;
    var was = [{ at: [0, 0], v: v, age: 0 }].concat(((wake && wake.road) || []).map(function (p) {
      return { at: [p[1], p[2]], v: p[3], age: p[0] };
    }));
    if (on < 0) {
      // or before it (the page's clock runs a little behind): where she was then, on her road
      for (i = 1; i < was.length && was[i].age <= -on; i++);
      if (i < was.length) {
        var a = was[i - 1], b = was[i], f = (-on - a.age) / Math.max(b.age - a.age, 1e-6);
        at = [a.at[0] + (b.at[0] - a.at[0]) * f, a.at[1] + (b.at[1] - a.at[1]) * f];
        run = -Math.hypot(at[0] - a.at[0], at[1] - a.at[1]);
        for (var k = 1; k < i; k++) run -= Math.hypot(was[k].at[0] - was[k - 1].at[0], was[k].at[1] - was[k - 1].at[1]);
        was = was.slice(i);
      } else was = [];
    }
    var gone = 0, last = [0, 0];
    was.forEach(function (p) {
      var q = { at: [p.at[0] - at[0], p.at[1] - at[1]], v: p.v, age: p.age + on }, d = Math.hypot(q.at[0] - last[0], q.at[1] - last[1]);
      if (d < 0.5) return;
      points.push(q);
      gone += d;
      last = q.at;
    });
    // and past what is known, straight on, by the last leg of it or by the way she has
    if (v >= LEAST_MS && gone < SURE_M) {
      var n = points.length, from = n ? points[n - 1] : { at: [0, 0], v: v, age: 0 }, prev = n > 1 ? points[n - 2].at : [0, 0];
      var leg = n ? [from.at[0] - prev[0], from.at[1] - prev[1]] : [-way[0], -way[1]], l = Math.hypot(leg[0], leg[1]), u = Math.max(from.v, LEAST_MS);
      for (var s = 0, more = SURE_M - gone; s < more; ) {
        s = Math.min(s + POINT_M, more);
        points.push({ at: [from.at[0] + (leg[0] / l) * s, from.at[1] + (leg[1] / l) * s], v: from.v, age: from.age + s / u });
      }
    }
    return { at: [((wake && wake.at) || [0, 0])[0] + at[0], ((wake && wake.at) || [0, 0])[1] + at[1]], run: ((wake && wake.run) || 0) + run, points: points };
  }

  function road(come, heading, way, ahead) {
    var c = Math.cos(heading), s = Math.sin(heading), v = Math.hypot(way[0], way[1]), out = [];
    // told from the last whole RUN_M of them, over which the card's patterns come round
    var base = Math.floor(come.run / RUN_M) * RUN_M;
    function put(p, astern, speed, age) {
      out.push([p[0] * c + p[1] * s, -p[0] * s + p[1] * c, astern, speed, age, come.run - astern - base]);
    }
    var on = v > 1e-6 ? [way[0] / v, way[1] / v] : [c, s];
    put([on[0] * ahead, on[1] * ahead], -ahead, v, v > 1e-6 ? -ahead / v : 0);
    put([0, 0], 0, v, 0);
    var astern = 0, last = [0, 0];
    come.points.forEach(function (p) {
      astern += Math.hypot(p.at[0] - last[0], p.at[1] - last[1]);
      put(p.at, astern, p.v, p.age);
      last = p.at;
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

  /** What `ShipGL` draws of the water about her at `t`: {key, road, end (the metres astern at which
   *  the road is drawn no more), line, heading, at (metres north and east since the game began to
   *  keep her road, so that the foam lies still in the water as she goes by), v, bow, wave, wind (its
   *  mean, metres a second, whose own sea goes over the waves that follow her), lean (to starboard
   *  more than nought), wet}. `sea`: `ShipGL.seawayAt`'s. */
  function about(graph, snap, t, sea) {
    var way = wayOf(snap), heading = snap.ship.heading, v = Math.hypot(way[0], way[1]), line = lineOf(graph.hull);
    var served = (snap.wake || {}).road || [], come = roadOf(snap, t, way), laid = road(come, heading, way, line.fore + 12);
    var across = -way[0] * Math.sin(heading) + way[1] * Math.cos(heading);
    var lean = LEAN_BY_HEEL * Math.sin(snap.ship.heel || 0) + (v > LEAST_MS ? (LEAN_BY_LEEWAY * across) / v : 0);
    lean = Math.max(-LEAN_MOST, Math.min(LEAN_MOST, lean));
    var roll = ((((snap.seaway || {}).motion || {}).roll_deg || 0) * Math.PI) / 180;
    var heel = snap.ship.heel || 0, bow = bowWave(v), wave = waveM(v), wind = (snap.wind && snap.wind.mean_speed) || 0;
    return {
      // what its maps are kept by: the clock to a fifth of a second, the road served, and she
      key: [snap.tick, Math.round(t * 5), (snap.wake || {}).run, served.length, served[served.length - 1], line.half.toFixed(2), heading.toFixed(3), v.toFixed(2), lean.toFixed(2), heel.toFixed(2), wind.toFixed(1)].join("|"),
      road: laid,
      end: Math.min(laid[laid.length - 1][2], ROAD_M),
      line: line,
      breadths: breadthsAt(graph.hull, line, heel, bow, wave, lean),
      heading: heading,
      at: come.at,
      v: v,
      bow: bow,
      share: BOW_SHARE / (2 * G_MS2),
      most: BOW_MOST_M,
      wave: wave,
      wind: wind,
      lean: lean,
      wet: Math.min(WET_M + (sea && sea.waves ? WET_BY_SEA * sea.waves.high : 0) + line.half * Math.sin(Math.abs(roll)), WET_MOST_M),
    };
  }

  return { about: about, wayOf: wayOf, roadOf: roadOf, road: road, lineOf: lineOf, breadthsAt: breadthsAt, bowWave: bowWave, waveM: waveM, constants: { ROAD_M: ROAD_M, POINT_M: POINT_M, SURE_M: SURE_M, RUN_M: RUN_M, BREADTHS: BREADTHS, LEAST_MS: LEAST_MS } };
});
