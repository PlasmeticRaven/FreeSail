/* The WebGL pilot (package 90, the owner's V-g and V-o): the ship drawn through WebGL2 from the
 * client's own model, beside the SVG view behind a switch, never the default.
 *
 * What it reuses: `Projection.buildSkeleton`'s figures, in the ship's own metres (the sails as
 * their paths of curved edges, the hull's strips and pieces, the spars, the lines, the guns, the
 * flags and a boat in tow), its frame, and its orthographic projector (`makeProjector`: the heel,
 * then the facing), done here in the vertex shader. What it replaces: the last step only, the
 * painter's order (`project`, `sortFigures`) and the SVG elements (`ShipView.render`), by
 * triangles drawn against a depth buffer.
 * - A sail of three or four edges is drawn as the Coons patch of its curved edges (GRID by GRID
 *   cells); any other outline (a piece cut at its mast past four edges, a furled lens) is ear-
 *   clipped flat in its own plane.
 * - A hull figure is ear-clipped in its own plane. A figure `project` shows from one face only
 *   (`outward`) is culled in the shader by the same test; one below the water (`sea`) is cut at
 *   the water there, as the view's default (hidden) has it.
 * - Spars, lines and every outline are quads a set number of pixels wide, at their own depth.
 * - The colours and the widths are the stylesheet's, read from a probe element of the same class
 *   as `ShipView.render` gives (`styleOf`), so the look follows style.css.
 * - The view box is `ShipView.render`'s, from the same bounds as `project` notes (`boundsOf`),
 *   fitted to the canvas as SVG's "xMidYMid meet" fits it.
 * A figure flush on another (a wale, a port or a hole on the side; an outline on its fill) is
 * drawn a little nearer (LAYER_M a step), where SVG had the painter's order put it on top.
 *
 * The pilot draws no effects (smoke, flash), no dashes and no titles; those stay the SVG view's.
 * Built for the pilot's measures; nothing of it is read by the SVG view.
 *
 * The experiments, on the pilot's branch only, each behind its own switch and none on by default:
 * - the light (`opts.light`, a sun): the cloth, the hull and the sea shaded by it, the outlines
 *   kept (`lightOf`, `sunAt`); and her lanterns (`opts.lanterns`, `lanternsOf`), each a glow that
 *   lights what is near it and the sea below.
 * - the scene: other ships (`opts.others`) seen in perspective (`opts.eye`), the sea drawn across
 *   the whole view, and the haze of the air with the distance beyond her (`opts.haze`).
 * - the coast: a piece of land from a heightmap (`opts.coast`, `coastMeshOf`), laid at its place
 *   from hers, sunk by the earth's curve.
 * - the orbit (`opts.orbit`, `orbitOf`): a free camera in perspective about her, at the view's
 *   bearing, tilted above the water and nearer or farther; the sea a plane to the horizon.
 * - the guns' flashes as lights (`opts.flashes`): each lights her faces, her sails and the water
 *   near it, and glows at the muzzle, by day or night.
 * - the smoke as particles (`opts.smoke`: {rounds, t, drift}, `smokeOf`): each round's smoke a
 *   cloud of puffs let go along the barrel, rising, growing, taking up the apparent wind and
 *   thinning, lit by the sun, her lanterns and the flashes; drawn after her solid parts, the
 *   farthest first, read against the depth and written to none.
 */
(function (root) {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var GRID = 8; // a sail's Coons patch, GRID by GRID cells
  var LAYER_M = 0.03; // metres nearer for each layer of a figure flush on another
  var HULL_LAYER = { wale: 1, band: 1, light: 2, port: 2, lid: 2, hole: 3 };
  var OUTLINE_LAYER = 0.5; // an outline over its own fill
  var SPAR_LAYER = 1; // a spar over the edge of the sail bent to it
  var FLAG_LAYER = 0.2; // a flag's parts lie in one plane, each laid over the last in its drawing's order
  // the light experiment: how a face takes the light. SOLID a face shown from its outward side
  // only (the hull's); TWO_SIDED one shown from either (a deck, a boat's thwart); CLOTH a sail or
  // a flag, lit through from behind by TRANSMIT of the sun; LINE an outline, a spar or a line,
  // dimmed with the sky and never shaded
  var SOLID = 0, TWO_SIDED = 1, CLOTH = 2, LINE = 3;
  var TRANSMIT = 0.6;
  // her lanterns (judgement, the game giving no places): a stern lantern on its crane above the
  // taffrail; a top light in each lower mast's top, abaft the mast, above the topmast's heel; a
  // fishing vessel's lantern in her foremost rigging above the mast's foot. A lantern lights a face
  // by LAMP_K at its foot falling to half at LAMP_HALF_M; at most MAX_LAMPS are drawn
  var LANTERN_ABOVE_RAIL_M = 0.9, TOP_LIGHT_ABAFT_M = 1.5, TOP_LIGHT_ABOVE_M = 1.0, NETS_LANTERN_M = 4.0;
  var LAMP_K = 0.9, LAMP_HALF_M = 4.0, MAX_LAMPS = 4;
  var LAMP_COLOUR = [1.0, 0.76, 0.42];
  // the guns' flashes as lights (experiment (a), judgement): a flash lights a face by FLASH_K at
  // its foot, times its strength (its charge over 6 lb, fading as the square of its time left),
  // falling to half at FLASH_HALF_M; its glow drawn FLASH_GLOW times the flash's own radius; at
  // most MAX_FLASHES at once, the youngest
  var FLASH_K = 3.0, FLASH_HALF_M = 3.0, FLASH_GLOW = 3.0, MAX_FLASHES = 16;
  var FLASH_COLOUR = [1.0, 0.8, 0.52];
  // the smoke as particles (experiment (b), judgement, the plume's figures kept: its throw, its
  // growth, its life): SMOKE_PER_ROUND puffs a round, SMOKE_BLAST of them let go in the blast and
  // the rest over SMOKE_EMIT_S, thrown along the barrel to about the plume's throw over
  // SMOKE_TAU_S, taking up the apparent wind over SMOKE_TAKE_S, rising at SMOKE_RISE (m/s) and
  // by SMOKE_LIFT_M at first, wandering by SMOKE_WANDER (m a root second); each puff's radius
  // SMOKE_R0_M, swelling by SMOKE_SWELL_M over SMOKE_SWELL_S in the blast and growing by
  // SMOKE_GROW (m a root second); its opacity SMOKE_ALPHA thinning with the plume's life; at most
  // MAX_SMOKE puffs. The blast's smoke is there while the flash lives, for it to light. The
  // smoke takes a flash's light SMOKE_FLASH_K times as a face does, falling to half at
  // SMOKE_FLASH_HALF_M: smoke scatters the light through itself, so a cloud glows at the flash
  var SMOKE_PER_ROUND = 40, SMOKE_BLAST = 0.5, SMOKE_EMIT_S = 0.25, SMOKE_TAU_S = 0.1, SMOKE_TAKE_S = 1.5;
  var SMOKE_RISE = 0.12, SMOKE_LIFT_M = 0.8, SMOKE_WANDER = 0.35, SMOKE_R0_M = 0.3, SMOKE_GROW = 0.75;
  var SMOKE_SWELL_M = 1.0, SMOKE_SWELL_S = 0.04, SMOKE_FLASH_K = 2, SMOKE_FLASH_HALF_M = 6;
  var SMOKE_ALPHA = 0.45, SMOKE_THROW_M = 4, SMOKE_LIFE_S = 30, MAX_SMOKE = 4096;
  // the coast experiment: the land's colour and its line's (judgement), the earth's radius and the
  // refraction that lifts what lies low on the horizon (the navigator's 0.13 of the curve)
  var LAND_COLOUR = [0.6, 0.56, 0.44, 1], COAST_LINE = [0.3, 0.29, 0.25, 1];
  var EARTH_R_M = 6371000, REFRACTION = 0.13, M_PER_DEG = 111120;
  // The orbit: the lens's height of view; the nearest and farthest, as parts of the distance at
  // which she fills the view at any bearing; the eye's least height above the water, and its
  // greatest above her trucks as a part of her height; its steepest look down; the nearest the
  // near plane comes to the eye, and its part of the way to her nearest point
  var ORBIT_FOV = (40 * Math.PI) / 180, ORBIT_ZOOM = [0.15, 4];
  var ORBIT_LOW_M = 0.5, ORBIT_ABOVE = 0.25, ORBIT_STEEPEST = (85 * Math.PI) / 180;
  var ORBIT_NEAR_M = 0.05, ORBIT_NEAR_PART = 0.5;
  // the orbit's sea: the waves' slopes spread as the wind's speed (m/s), Cox and Munk's fit for a
  // clean sea (their mean square slope, 0.003 + 0.00512 U), which spreads the sun's glitter; and
  // the sun's half-width in the sky (radians), its disc's edge softened a quarter either way
  var SLOPE2 = [0.003, 0.00512], SUN_RADIUS = 0.0047;

  function P() {
    return root.Projection;
  }

  // -- the stylesheet's colours and widths ---------------------------------------------------

  var styleCache = {};
  var probe = null;

  function parseColour(text) {
    if (!text || text === "none") return null;
    var m = /rgba?\(([^)]+)\)/.exec(text);
    if (!m) return null;
    var p = m[1].split(",").map(function (s) {
      return parseFloat(s);
    });
    var a = p.length > 3 ? p[3] : 1;
    if (a === 0) return null;
    return [p[0] / 255, p[1] / 255, p[2] / 255, a];
  }

  /** The computed style of an SVG element `tag` of class `cls` in a `.ship-view`: its fill and
   *  stroke ([r, g, b, a] or null), its stroke's width in pixels and its opacity. */
  function styleOf(tag, cls) {
    var key = tag + "|" + cls;
    if (styleCache[key]) return styleCache[key];
    if (!probe) {
      probe = document.createElementNS(NS, "svg");
      probe.setAttribute("class", "ship-view");
      probe.setAttribute("width", "4");
      probe.setAttribute("height", "4");
      probe.style.position = "absolute";
      probe.style.left = "-10000px";
      document.body.appendChild(probe);
    }
    var node = document.createElementNS(NS, tag);
    node.setAttribute("class", cls);
    probe.appendChild(node);
    var cs = getComputedStyle(node);
    var s = {
      fill: parseColour(cs.fill),
      stroke: parseColour(cs.stroke),
      width: parseFloat(cs.strokeWidth) || 0,
      opacity: cs.opacity === "" ? 1 : parseFloat(cs.opacity),
    };
    probe.removeChild(node);
    styleCache[key] = s;
    return s;
  }

  /** The element and class `ShipView.render` gives a figure (its own words, kept in step). */
  function classOf(f) {
    if (f.kind === "hull") {
      return [f.part === "outline" ? "polyline" : "polygon", "hull " + f.part + (f.side ? " " + f.side : "") + (f.cls ? " " + f.cls : "") + (f.under ? " under" : "")];
    }
    if (f.kind === "boat") return [f.part === "gunwale" ? "polyline" : "polygon", "boat " + f.part + (f.side ? " " + f.side : "") + (f.cls ? " " + f.cls : "")];
    if (f.kind === "gun") return ["polygon", "gun " + f.part + " " + f.cls + " " + f.state + (f.piece ? " " + f.piece : "")];
    if (f.kind === "flag") return ["polygon", "flag " + f.cls];
    if (f.kind === "spar") return ["line", "spar " + f.cls + " " + f.state + (f.busy ? " busy" : "")];
    if (f.kind === "sail") return ["path", "sail " + f.cls + " " + f.state + (f.backed ? " backed" : "") + (f.reefs ? " reefed" : "") + (f.busy ? " busy" : "")];
    if (f.kind === "line") return ["line", "line " + f.cls + " " + f.state + (f.busy ? " busy" : "")];
    return null;
  }

  // -- geometry, in the ship's metres ---------------------------------------------------------

  function sub(a, b) {
    return [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  }
  function cross(a, b) {
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  }

  /** A path's edges [start, control or null, end] (`[[P], [C, P] or [P], ...]`, closed). */
  function edgesOf(path) {
    var out = [], prev = path[0][0];
    for (var i = 1; i < path.length; i++) {
      var s = path[i];
      if (s.length === 2) {
        out.push([prev, s[0], s[1]]);
        prev = s[1];
      } else {
        out.push([prev, null, s[0]]);
        prev = s[0];
      }
    }
    return out;
  }

  function onEdge(e, t) {
    var p = e[0], c = e[1], q = e[2];
    if (!c) return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t];
    var u = 1 - t;
    return [u * u * p[0] + 2 * u * t * c[0] + t * t * q[0], u * u * p[1] + 2 * u * t * c[1] + t * t * q[1], u * u * p[2] + 2 * u * t * c[2] + t * t * q[2]];
  }

  /** A path's outline sampled: each curved edge in `n` straight pieces. */
  function sampled(path, n) {
    var pts = [path[0][0]];
    edgesOf(path).forEach(function (e) {
      var k = e[1] ? n : 1;
      for (var t = 1; t <= k; t++) pts.push(onEdge(e, t / k));
    });
    return pts;
  }

  /** The Coons patch of a path of three or four edges, as a function (u, v) -> point; or null. */
  function coons(path) {
    var es = edgesOf(path);
    if (es.length === 3) es.push([es[0][0], null, es[0][0]]);
    if (es.length !== 4) return null;
    var P0 = es[0][0], P1 = es[1][0], P2 = es[2][0], P3 = es[3][0];
    return function (u, v) {
      var c0 = onEdge(es[0], u), d1 = onEdge(es[1], v), c1 = onEdge(es[2], 1 - u), d0 = onEdge(es[3], 1 - v);
      var out = [0, 0, 0];
      for (var k = 0; k < 3; k++) {
        out[k] = (1 - v) * c0[k] + v * c1[k] + (1 - u) * d0[k] + u * d1[k] -
          ((1 - u) * (1 - v) * P0[k] + u * (1 - v) * P1[k] + (1 - u) * v * P3[k] + u * v * P2[k]);
      }
      return out;
    };
  }

  /** Triangles [i, j, k] of a 3D outline by ear clipping in its own plane (Newell's normal), or,
   *  where the outline folds in that plane, in the nearest plane where it does not (`unfolded`). */
  function earClip(pts) {
    var n = pts.length;
    if (n > 1 && Math.abs(pts[0][0] - pts[n - 1][0]) + Math.abs(pts[0][1] - pts[n - 1][1]) + Math.abs(pts[0][2] - pts[n - 1][2]) < 1e-9) n -= 1;
    if (n < 3) return [];
    if (n === 3) return [[0, 1, 2]];
    var N = [0, 0, 0];
    for (var i = 0; i < n; i++) {
      var a = pts[i], b = pts[(i + 1) % n];
      N[0] += (a[1] - b[1]) * (a[2] + b[2]);
      N[1] += (a[2] - b[2]) * (a[0] + b[0]);
      N[2] += (a[0] - b[0]) * (a[1] + b[1]);
    }
    var ax = Math.abs(N[0]), ay = Math.abs(N[1]), az = Math.abs(N[2]);
    var X = 0, Y = 1, s = N[2];
    if (ax >= ay && ax >= az) { X = 1; Y = 2; s = N[0]; }
    else if (ay >= az) { X = 2; Y = 0; s = N[1]; }
    var q = [];
    for (var j = 0; j < n; j++) q.push([pts[j][X], pts[j][Y]]);
    var tris = clipFlat(pts, n, q, s < 0, false);
    if (tris) return tris;
    // No ear: the outline folds in its own plane, two of its points falling together there. A strip
    // of the side carried round the quarter to the stern's middle line, along the foot of the
    // transom, is one: seen square to her side, that foot is a point. A fan from one point, as
    // here before, laid long triangles across the stern, one of them in the transom's own plane,
    // and the two fought in depth: the stern's flicker under the light (V-g6). So the outline is
    // clipped in the planes nearest its own where it is simple, as the SVG view fills it from that
    // side, and of them the triangles of least area are kept: the surface spanning it with no
    // fold. Least area is a choice a strip and its fellow on the other side make alike.
    for (var step = 1; step <= 3; step++) {
      var planes = unfolded(N, step), least = Infinity, kept = null;
      for (var c = 0; c < planes.length; c++) {
        var u = planes[c][0], w = planes[c][1], r = [], turn = 0;
        for (var k = 0; k < n; k++) r.push([dot(pts[k], u), dot(pts[k], w)]);
        if (!simple(r)) continue;
        for (var e = 0; e < n; e++) turn += r[e][0] * r[(e + 1) % n][1] - r[(e + 1) % n][0] * r[e][1];
        tris = clipFlat(pts, n, r, turn < 0, false);
        var area = tris ? areaOf(pts, tris) : Infinity;
        if (area < least - 1e-9) {
          least = area;
          kept = tris;
        }
      }
      if (kept) return kept;
    }
    return clipFlat(pts, n, q, s < 0, true); // none: the shortest cuts, in the ship's metres
  }

  // the triangles' whole area, in the ship's square metres
  function areaOf(pts, tris) {
    var sum = 0;
    tris.forEach(function (t) {
      var a = pts[t[0]], b = pts[t[1]], c = pts[t[2]];
      var u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
      var x = u[1] * v[2] - u[2] * v[1], y = u[2] * v[0] - u[0] * v[2], z = u[0] * v[1] - u[1] * v[0];
      sum += Math.sqrt(x * x + y * y + z * z) / 2;
    });
    return sum;
  }

  function dot(a, b) {
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  }

  // planes near the one square to `N`, as [u, w] across each: `N` turned about her three axes
  // each way by `step` eighths of a right angle
  function unfolded(N, step) {
    var len = Math.sqrt(dot(N, N)), out = [];
    if (!(len > 0)) return out;
    var m = [N[0] / len, N[1] / len, N[2] / len];
    [0, 1, 2].forEach(function (axis) {
      [1, -1].forEach(function (sign) {
        var t = (sign * step * Math.PI) / 8, c = Math.cos(t), s = Math.sin(t);
        var a = (axis + 1) % 3, b = (axis + 2) % 3, M = m.slice();
        M[a] = c * m[a] - s * m[b];
        M[b] = s * m[a] + c * m[b];
        if (Math.abs(dot(M, m)) > 1 - 1e-9) return; // `N` along this axis: no turn
        var e = [0, 0, 0];
        e[Math.abs(M[0]) < Math.abs(M[1]) ? (Math.abs(M[0]) < Math.abs(M[2]) ? 0 : 2) : Math.abs(M[1]) < Math.abs(M[2]) ? 1 : 2] = 1;
        var u = [M[1] * e[2] - M[2] * e[1], M[2] * e[0] - M[0] * e[2], M[0] * e[1] - M[1] * e[0]];
        var ul = Math.sqrt(dot(u, u));
        u = [u[0] / ul, u[1] / ul, u[2] / ul];
        out.push([u, [M[1] * u[2] - M[2] * u[1], M[2] * u[0] - M[0] * u[2], M[0] * u[1] - M[1] * u[0]]]);
      });
    });
    return out;
  }

  // an outline flat in its plane with no two points together and no two edges crossing or touching
  // but at the point they share
  function simple(r) {
    var n = r.length, lo = [Infinity, Infinity], hi = [-Infinity, -Infinity];
    r.forEach(function (p) {
      lo = [Math.min(lo[0], p[0]), Math.min(lo[1], p[1])];
      hi = [Math.max(hi[0], p[0]), Math.max(hi[1], p[1])];
    });
    var eps = 1e-6 * Math.max(hi[0] - lo[0], hi[1] - lo[1], 1e-9);
    function cr(o, u, w) {
      return (u[0] - o[0]) * (w[1] - o[1]) - (u[1] - o[1]) * (w[0] - o[0]);
    }
    function meet(a, b, c, d) {
      var d1 = cr(c, d, a), d2 = cr(c, d, b), d3 = cr(a, b, c), d4 = cr(a, b, d);
      var tol = eps * Math.max(Math.abs(b[0] - a[0]) + Math.abs(b[1] - a[1]), Math.abs(d[0] - c[0]) + Math.abs(d[1] - c[1]));
      return d1 * d2 <= tol * tol && d3 * d4 <= tol * tol &&
        Math.max(a[0], b[0]) >= Math.min(c[0], d[0]) - eps && Math.max(c[0], d[0]) >= Math.min(a[0], b[0]) - eps &&
        Math.max(a[1], b[1]) >= Math.min(c[1], d[1]) - eps && Math.max(c[1], d[1]) >= Math.min(a[1], b[1]) - eps;
    }
    for (var i = 0; i < n; i++) {
      for (var j = i + 1; j < n; j++) {
        if (Math.abs(r[i][0] - r[j][0]) + Math.abs(r[i][1] - r[j][1]) < eps) return false;
        if (j === i + 1 || (i === 0 && j === n - 1)) continue;
        if (meet(r[i], r[(i + 1) % n], r[j], r[(j + 1) % n])) return false;
      }
    }
    return true;
  }

  /** Ear clipping of the outline `pts` (its first `n` points) flat as `q`, in its turn reversed or
   *  not; null where no ear is left before the end, unless `force`, which then cuts the shortest. */
  function clipFlat(pts, n, q, reversed, force) {
    var idx = [];
    for (var k = 0; k < n; k++) idx.push(k);
    if (reversed) idx.reverse();
    function cr(o, u, w) {
      return (u[0] - o[0]) * (w[1] - o[1]) - (u[1] - o[1]) * (w[0] - o[0]);
    }
    // of the ears, the one with the shortest cut (in the ship's metres) goes first: a strip of the
    // side between two stations is then laid rung by rung across it, its triangles on the curved
    // side's surface, where the first ear found would fan long chords inside the side or proud
    // of it, and a band or a port flush on the side would be lost behind them
    function far2(a, b) {
      var x = pts[a][0] - pts[b][0], y = pts[a][1] - pts[b][1], z = pts[a][2] - pts[b][2];
      return x * x + y * y + z * z;
    }
    // of the ears left with none clean, those not turned in first, and of them the shortest cut
    function shortestCut() {
      var m = idx.length, best = -1, bestIn = true, bestLen = Infinity;
      for (var e = 0; e < m; e++) {
        var i0 = idx[(e + m - 1) % m], i2 = idx[(e + 1) % m];
        var inward = cr(q[i0], q[idx[e]], q[i2]) < -1e-12, len = far2(i0, i2);
        if ((inward && !bestIn) || (inward === bestIn && len >= bestLen)) continue;
        best = e;
        bestIn = inward;
        bestLen = len;
      }
      return best;
    }
    var tris = [], guard = 0;
    while (idx.length > 3 && guard++ < 4 * n) {
      var m = idx.length, best = -1, bestLen = Infinity;
      for (var e = 0; e < m; e++) {
        var i0 = idx[(e + m - 1) % m], i1 = idx[e], i2 = idx[(e + 1) % m];
        var A = q[i0], B = q[i1], C = q[i2];
        if (cr(A, B, C) <= 1e-12) continue;
        var len = far2(i0, i2);
        if (len >= bestLen) continue;
        var inside = false;
        for (var t = 0; t < m && !inside; t++) {
          var it = idx[t];
          if (it === i0 || it === i1 || it === i2) continue;
          var Q = q[it];
          inside = cr(A, B, Q) >= 0 && cr(B, C, Q) >= 0 && cr(C, A, Q) >= 0;
        }
        if (inside) continue;
        best = e;
        bestLen = len;
      }
      if (best < 0) {
        if (!force) return null;
        best = shortestCut();
      }
      tris.push([idx[(best + m - 1) % m], idx[best], idx[(best + 1) % m]]);
      idx.splice(best, 1);
    }
    if (idx.length === 3) tris.push([idx[0], idx[1], idx[2]]);
    else if (idx.length > 3) for (var f2 = 1; f2 + 1 < idx.length; f2++) tris.push([idx[0], idx[f2], idx[f2 + 1]]);
    return tris;
  }

  // -- the mesh ------------------------------------------------------------------------------

  // An outline's triangles, kept while its points are: `buildSkeleton` gives most of the hull's
  // figures again from snapshot to snapshot with the same points, and their ear-clip is the
  // mesh's dearest part
  var clipped = typeof WeakMap === "function" ? new WeakMap() : null;
  function trianglesOf(pts) {
    var got = clipped && clipped.get(pts);
    if (!got) {
      got = earClip(pts);
      if (clipped) clipped.set(pts, got);
    }
    return got;
  }

  // A fill vertex: position (3), colour (4), outward (3), flags (4: upright, cut at the water,
  // layer, figure's number), its face's normal and how it takes the light (4, the light
  // experiment's). A stroke vertex: its segment's ends a (3) and b (3), which end and which side
  // (2), its width in pixels (1), colour (4), outward (3), flags (4).
  var FILL_FLOATS = 18, STROKE_FLOATS = 20;

  // an outline's plane's normal (Newell's), any length; straight up for an outline with no plane
  function newell(pts) {
    var n = [0, 0, 0];
    for (var i = 0; i < pts.length; i++) {
      var a = pts[i], b = pts[(i + 1) % pts.length];
      n[0] += (a[1] - b[1]) * (a[2] + b[2]);
      n[1] += (a[2] - b[2]) * (a[0] + b[0]);
      n[2] += (a[0] - b[0]) * (a[1] + b[1]);
    }
    return n[0] * n[0] + n[1] * n[1] + n[2] * n[2] > 1e-18 ? n : [0, 0, 1];
  }

  // a sail's normal at a point of its patch's grid, across its neighbours; its outline's plane's
  // where the patch folds to a point (a three-edged sail's corner)
  function gridNormal(g, i, j, plane) {
    var a = g[Math.min(i + 1, GRID)][j], b = g[Math.max(i - 1, 0)][j];
    var c = g[i][Math.min(j + 1, GRID)], d = g[i][Math.max(j - 1, 0)];
    var u = [a[0] - b[0], a[1] - b[1], a[2] - b[2]], v = [c[0] - d[0], c[1] - d[1], c[2] - d[2]];
    var n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    return n[0] * n[0] + n[1] * n[1] + n[2] * n[2] > 1e-18 ? n : plane;
  }

  function Grow(floats) {
    this.a = new Float32Array(floats * 1024);
    this.n = 0;
  }
  Grow.prototype.push = function (vals) {
    if (this.n + vals.length > this.a.length) {
      var b = new Float32Array(Math.max(this.a.length * 2, this.n + vals.length));
      b.set(this.a.subarray(0, this.n));
      this.a = b;
    }
    this.a.set(vals, this.n);
    this.n += vals.length;
  };

  // 0 heeled; 1 this point upright (a figure some of whose points float); 2 the whole figure
  // upright, its face's way unheeled too, as `project` culls it
  function uprightAt(f, i) {
    if (!f.upright) return 0;
    return f.upright === true ? 2 : f.upright[i] ? 1 : 0;
  }

  /** The skeleton as triangles: {fill, stroke, clear} where `clear` holds the strokes drawn
   *  through (their opacity under one), and `names` each figure's by its number. `opts.noLines`
   *  leaves the lines out, as the depth checker does. */
  function meshOf(skeleton, opts) {
    var fill = new Grow(FILL_FLOATS), stroke = new Grow(STROKE_FLOATS), clear = new Grow(STROKE_FLOATS);
    var names = [], wholes = [];
    skeleton.figures.forEach(function (f, fi) {
      var c = classOf(f);
      if (!c || (opts && opts.noLines && f.kind === "line")) return;
      var st = styleOf(c[0], c[1]);
      var num = fi + 1;
      names.push(f);
      var out = f.outward || [0, 0, 0];
      var solid = out[0] !== 0 || out[1] !== 0 || out[2] !== 0;
      var sea = f.sea ? 1 : 0;
      var layer = f.kind === "hull" ? HULL_LAYER[f.part] || 0 : 0;
      if (f.kind === "flag") layer = FLAG_LAYER * (Number(String(f.id).slice(String(f.of).length + 1)) || 0);
      function fv(p, i, col, n, how) {
        fill.push([p[0], p[1], p[2], col[0], col[1], col[2], col[3] * st.opacity, out[0], out[1], out[2], uprightAt(f, i), sea, layer, num, n[0], n[1], n[2], how]);
      }
      function seg(a, b, ia, ib, col, width, lay, into) {
        var o = col[3] * st.opacity;
        var corners = [[0, -1], [0, 1], [1, 1], [0, -1], [1, 1], [1, -1]];
        corners.forEach(function (k) {
          into.push([a[0], a[1], a[2], b[0], b[1], b[2], k[0], k[1], width, col[0], col[1], col[2], o, out[0], out[1], out[2], k[0] ? uprightAt(f, ib) : uprightAt(f, ia), sea, lay, num]);
        });
      }
      function outline(pts, closed, lay) {
        if (!st.stroke || !(st.width > 0)) return;
        var into = st.opacity < 1 || st.stroke[3] < 1 ? clear : stroke;
        var last = closed ? pts.length : pts.length - 1;
        for (var i = 0; i < last; i++) {
          var j = (i + 1) % pts.length;
          seg(pts[i], pts[j], f.path ? 0 : i, f.path ? 0 : j, st.stroke, st.width, lay, into);
        }
      }
      if (f.kind === "spar" || f.kind === "line") {
        if (!st.stroke) return;
        var into = st.opacity < 1 || st.stroke[3] < 1 ? clear : stroke;
        seg(f.pts[0], f.pts[1], 0, 1, st.stroke, st.width || 1, f.kind === "spar" ? SPAR_LAYER : 0, into);
        return;
      }
      if (f.kind === "sail" && f.path) {
        // a sail cut at a mast for the painter (`piecesAtMast`) is drawn whole, once: the depth
        // buffer sorts it against the mast pixel by pixel, on its own curved surface, where a
        // piece laid flat stood off it; and a whole sail whose outline crosses itself as seen
        // (the bouffette's figure eight) is a fold of that surface, which the depth buffer draws
        var path = f.whole || f.path;
        if (f.whole) {
          if (wholes.indexOf(f.whole) >= 0) return;
          wholes.push(f.whole);
        }
        var S = coons(path);
        var ring = sampled(path, GRID);
        var plane = newell(ring);
        if (st.fill && S) {
          var g = [], nm = [];
          for (var i = 0; i <= GRID; i++) {
            g.push([]);
            for (var j = 0; j <= GRID; j++) g[i].push(S(i / GRID, j / GRID));
          }
          for (var i2 = 0; i2 <= GRID; i2++) {
            nm.push([]);
            for (var j2 = 0; j2 <= GRID; j2++) nm[i2].push(gridNormal(g, i2, j2, plane));
          }
          for (var a = 0; a < GRID; a++) for (var b = 0; b < GRID; b++) {
            var p00 = g[a][b], p10 = g[a + 1][b], p11 = g[a + 1][b + 1], p01 = g[a][b + 1];
            var n00 = nm[a][b], n10 = nm[a + 1][b], n11 = nm[a + 1][b + 1], n01 = nm[a][b + 1];
            fv(p00, 0, st.fill, n00, CLOTH); fv(p10, 0, st.fill, n10, CLOTH); fv(p11, 0, st.fill, n11, CLOTH);
            fv(p00, 0, st.fill, n00, CLOTH); fv(p11, 0, st.fill, n11, CLOTH); fv(p01, 0, st.fill, n01, CLOTH);
          }
        }
        if (st.fill && !S) {
          earClip(ring).forEach(function (t) {
            fv(ring[t[0]], 0, st.fill, plane, CLOTH); fv(ring[t[1]], 0, st.fill, plane, CLOTH); fv(ring[t[2]], 0, st.fill, plane, CLOTH);
          });
        }
        outline(ring, false, OUTLINE_LAYER);
        return;
      }
      var pts = f.pts;
      if (!pts || pts.length < 2) return;
      var closed = c[0] === "polygon";
      if (st.fill && closed && pts.length >= 3) {
        var how = f.kind === "flag" ? CLOTH : solid ? SOLID : TWO_SIDED;
        var n = how === SOLID ? out : newell(pts);
        trianglesOf(pts).forEach(function (t) {
          fv(pts[t[0]], t[0], st.fill, n, how); fv(pts[t[1]], t[1], st.fill, n, how); fv(pts[t[2]], t[2], st.fill, n, how);
        });
      }
      // a strip's stroke is its own fill's, there to close SVG's seams, which triangles do not open
      if ((f.cls || "").indexOf("strip") < 0) outline(pts, closed, layer + (f.kind === "flag" ? FLAG_LAYER / 2 : OUTLINE_LAYER));
    });
    return { fill: fill, stroke: stroke, clear: clear, names: names };
  }

  // -- the view ------------------------------------------------------------------------------

  function heeled(p, c, s, upright) {
    return upright ? p : [p[0], p[1] * c + p[2] * s, -p[1] * s + p[2] * c];
  }

  /** `project`'s bounds for the view (every figure's points, a piece's sampled outline in its
   *  path's stead, and the frame), and the depths' span, without drawing anything. */
  function boundsOf(skeleton, facing, heel) {
    var c = Math.cos(heel || 0), s = Math.sin(heel || 0);
    var right = [Math.sin(facing), -Math.cos(facing), 0], d = [-Math.cos(facing), -Math.sin(facing), 0];
    var b = { minX: Infinity, maxX: -Infinity, minY: Infinity, maxY: -Infinity };
    var near = Infinity, far = -Infinity;
    function note(p, up) {
      var q = heeled(p, c, s, up);
      var x = q[0] * right[0] + q[1] * right[1], y = -q[2], z = q[0] * d[0] + q[1] * d[1];
      if (x < b.minX) b.minX = x;
      if (x > b.maxX) b.maxX = x;
      if (y < b.minY) b.minY = y;
      if (y > b.maxY) b.maxY = y;
      if (z < near) near = z;
      if (z > far) far = z;
    }
    skeleton.figures.forEach(function (f) {
      if (f.path) {
        if (f.sampled) f.sampled.forEach(function (p) { note(p, 0); });
        else f.path.forEach(function (seg) { seg.forEach(function (p) { note(p, 0); }); });
      } else f.pts.forEach(function (p, i) { note(p, uprightAt(f, i)); });
    });
    (skeleton.frame || []).forEach(function (p) {
      note(p, 0);
    });
    return { bounds: b, near: near - 1, far: far + 1 };
  }

  /** `ShipView.render`'s view box [x0, y0, w, h] for the bounds. */
  function viewBox(b) {
    var width = Math.max(b.maxX - b.minX, 10);
    var height = Math.max(-b.minY, 10);
    var margin = 0.08 * Math.max(width, height);
    var seaDepth = Math.max(0.16 * height, 4);
    return [b.minX - margin, b.minY - margin, width + 2 * margin, height + margin + seaDepth];
  }

  // -- WebGL ---------------------------------------------------------------------------------

  // A point of a ship's own (metres) to the view: her heel (none for a point that floats upright),
  // her turn and her place among the ships drawn (`uTurn`, `uAt`: none for the ship followed),
  // then the view's facing; seen from afar (`uEye` 0, the game's view, every ship seen square) or
  // in perspective (`uEye` metres from her middle toward the viewer: the scene's sketch, where the
  // near plane, a metre before the eye, clips what is behind it). Its depth is linear in metres
  // between the near and far planes, nudged nearer by `layer`.
  var COMMON = [
    "uniform vec3 uRight; uniform vec3 uToShip; uniform vec3 uToViewer; uniform vec2 uHeel;",
    "uniform vec4 uNdc; uniform vec2 uDepth; uniform float uLayer; uniform vec2 uPx; uniform float uPxRatio;",
    "uniform vec2 uTurn; uniform vec3 uAt; uniform float uEye; uniform float uCurve;",
    "uniform vec3 uUp; uniform vec3 uFrom; uniform float uOrbit; uniform vec2 uClip;",
    "vec3 heelP(vec3 p, float up) { float c = up > 0.5 ? 1.0 : uHeel.x; float s = up > 0.5 ? 0.0 : uHeel.y;",
    "  return vec3(p.x, p.y * c + p.z * s, -p.y * s + p.z * c); }",
    "vec3 turned(vec3 q) { return vec3(q.x * uTurn.x - q.y * uTurn.y, q.x * uTurn.y + q.y * uTurn.x, q.z); }",
    "vec3 world(vec3 p, float up) { vec3 w = turned(heelP(p, up)) + uAt; w.z -= dot(w.xy, w.xy) * uCurve; return w; }",
    "float onEye(float m) { m = max(m, 1e-4); return (uClip.y + uClip.x - 2.0 * uClip.x * uClip.y / m) / (uClip.y - uClip.x); }",
    "vec4 place(vec3 p, float up, float layer) { vec3 q = world(p, up) - uFrom; float d = dot(q, uToShip);",
    "  float w = uEye > 0.0 ? (d + uEye) / uEye : 1.0;",
    "  float z = uOrbit > 0.5 ? onEye(d + uEye - layer * " + LAYER_M.toFixed(2) + ")",
    "    : (d - uDepth.x) / (uDepth.y - uDepth.x) * 2.0 - 1.0 - layer * uLayer;",
    "  return vec4(dot(q, uRight) * uNdc.x + uNdc.y * w, -dot(q, uUp) * uNdc.z + uNdc.w * w, z * w, w); }",
    "float culled(vec3 o, float up, vec3 q) { if (dot(o, o) == 0.0) return 0.0;",
    "  vec3 v = uOrbit > 0.5 ? normalize(-uEye * uToShip - q) : uToViewer;",
    "  return dot(normalize(turned(heelP(o, up > 1.5 ? 1.0 : 0.0))), v) <= 1e-9 ? 1.0 : 0.0; }",
  ].join("\n");

  var FILL_VS = [
    "#version 300 es",
    "in vec3 aPos; in vec4 aCol; in vec3 aOut; in vec4 aFlags; in vec3 aNrm; in float aHow;",
    COMMON,
    "out vec4 vCol; out float vH; out float vZ; out float vSea; out float vCull; flat out float vNum;",
    "out vec3 vNrm; flat out float vHow; out vec3 vW;",
    "void main() { vec3 q = world(aPos, aFlags.x); vW = q;",
    "  gl_Position = place(aPos, aFlags.x, aFlags.z); vCol = aCol; vH = q.z; vZ = dot(q, uToShip);",
    "  vSea = aFlags.y; vCull = culled(aOut, aFlags.x, q - uFrom); vNum = aFlags.w;",
    "  vNrm = turned(heelP(aNrm, aFlags.x)); vHow = aHow; }",
  ].join("\n");

  // a stroke's quad is laid in the canvas's pixels about its segment as seen, so that its width
  // is the stylesheet's whatever the view's scale (SVG's non-scaling stroke); in perspective,
  // narrower with the distance
  var STROKE_VS = [
    "#version 300 es",
    "in vec3 aA; in vec3 aB; in vec2 aEnd; in float aWidth; in vec4 aCol; in vec3 aOut; in vec4 aFlags;",
    COMMON,
    "out vec4 vCol; out float vH; out float vZ; out float vSea; out float vCull; flat out float vNum;",
    "out vec3 vNrm; flat out float vHow; out vec3 vW;",
    "void main() {",
    "  vNrm = vec3(0.0, 0.0, 1.0); vHow = " + LINE.toFixed(1) + "; vW = vec3(0.0);",
    "  vec4 a = place(aA, aFlags.x, aFlags.z); vec4 b = place(aB, aFlags.x, aFlags.z);",
    "  vec2 sa = a.xy / a.w; vec2 sb = b.xy / b.w;",
    "  vec2 dir = (sb - sa) * uPx; float len = length(dir);",
    "  dir = len > 1e-6 ? dir / len : vec2(1.0, 0.0); vec2 nrm = vec2(-dir.y, dir.x);",
    "  vec4 at = aEnd.x > 0.5 ? b : a; vec2 s = aEnd.x > 0.5 ? sb : sa;",
    "  float half_w = 0.5 * aWidth * uPxRatio / (uEye > 0.0 ? at.w : 1.0);",
    "  vec2 off = nrm * aEnd.y * half_w + dir * (aEnd.x > 0.5 ? half_w : -half_w);",
    "  gl_Position = vec4((s + off / uPx) * at.w, at.z, at.w);",
    "  vec3 q = world(aEnd.x > 0.5 ? aB : aA, aFlags.x); vW = q; vH = q.z; vZ = dot(q, uToShip); vSea = aFlags.y;",
    "  vCol = aCol; vCull = culled(aOut, aFlags.x, q - uFrom); vNum = aFlags.w; }",
  ].join("\n");

  // the look (colour), each figure by its number (ids) and its depth in metres along the view,
  // between the near and far planes, packed in 24 bits and taken before any layer's nudge (depth):
  // the last two for the pilot's measures against the depth checker. With the light experiment on
  // (`uLight`), a face's colour is the stylesheet's under the sky's light (`uAmb`) and the sun's
  // (`uSunCol`, along `uSun`) by its normal turned to the viewer's side, a sail's taking TRANSMIT
  // of the sun through it from behind; an outline's is dimmed with the sky (`uLines`)
  var FS = [
    "#version 300 es",
    "precision highp float;",
    "in vec4 vCol; in float vH; in float vZ; in float vSea; in float vCull; flat in float vNum;",
    "in vec3 vNrm; flat in float vHow; in vec3 vW;",
    "uniform int uMode; uniform vec2 uDepth; out vec4 outColour;",
    "uniform float uLight; uniform vec3 uSun; uniform vec3 uAmb; uniform vec3 uSunCol; uniform vec3 uLines;",
    "uniform vec3 uToViewer; uniform vec3 uLamps[" + MAX_LAMPS + "]; uniform int uLampN; uniform vec3 uLampCol;",
    "uniform vec3 uHaze; uniform float uHazeM; uniform float uOrbit; uniform vec3 uEyeW;",
    "uniform vec4 uFlashes[" + MAX_FLASHES + "]; uniform int uFlashN; uniform vec3 uFlashCol;",
    "void main() { if (vCull > 0.5) discard; if (vSea > 0.5 && vH < 0.0) discard;",
    "  if (uMode == 1) { float n = vNum; outColour = vec4(mod(n, 256.0), mod(floor(n / 256.0), 256.0),",
    "    floor(n / 65536.0), 255.0) / 255.0; return; }",
    "  if (uMode == 2) { float z = floor(clamp((vZ - uDepth.x) / (uDepth.y - uDepth.x), 0.0, 1.0) * 16777215.0);",
    "    outColour = vec4(mod(z, 256.0),",
    "    mod(floor(z / 256.0), 256.0), floor(z / 65536.0), 255.0) / 255.0; return; }",
    "  vec3 rgb = vCol.rgb; vec3 flash = vec3(0.0);",
    // the guns' flashes, by day or night: a line takes half of each, a face its share by its
    // normal turned to the viewer's side, a sail's from behind through it
    "  if (uFlashN > 0) { bool line = vHow > " + (LINE - 0.5).toFixed(1) + ";",
    "    vec3 n = normalize(vNrm); vec3 tv = uOrbit > 0.5 ? normalize(uEyeW - vW) : uToViewer;",
    "    if (vHow > 0.5 && dot(n, tv) < 0.0) n = -n; bool cloth = vHow > " + (CLOTH - 0.5).toFixed(1) + ";",
    "    for (int i = 0; i < " + MAX_FLASHES + "; i++) { if (i >= uFlashN) break;",
    "      vec3 L = uFlashes[i].xyz - vW; float d = length(L); float c = dot(n, L / max(d, 1e-3));",
    "      float k = line ? 0.5 : cloth && c < 0.0 ? -c * " + TRANSMIT.toFixed(2) + " : max(c, 0.0);",
    "      flash += uFlashCol * uFlashes[i].w * k / (1.0 + d * d / " + (FLASH_HALF_M * FLASH_HALF_M).toFixed(1) + "); }",
    "    rgb *= uLight > 0.5 ? vec3(1.0) : 1.0 + flash; }",
    "  if (uLight > 0.5) {",
    "    if (vHow > " + (LINE - 0.5).toFixed(1) + ") rgb *= uLines + flash;",
    "    else { vec3 n = normalize(vNrm); vec3 tv = uOrbit > 0.5 ? normalize(uEyeW - vW) : uToViewer;",
    "      if (vHow > 0.5 && dot(n, tv) < 0.0) n = -n;",
    "      float s = dot(n, uSun); bool cloth = vHow > " + (CLOTH - 0.5).toFixed(1) + ";",
    "      float lit = cloth && s < 0.0 ? -s * " + TRANSMIT.toFixed(2) + " : max(s, 0.0);",
    "      vec3 lamps = vec3(0.0);",
    "      for (int i = 0; i < " + MAX_LAMPS + "; i++) { if (i >= uLampN) break;",
    "        vec3 L = uLamps[i] - vW; float d = length(L); float c = dot(n, L / max(d, 1e-3));",
    "        float k = cloth && c < 0.0 ? -c * " + TRANSMIT.toFixed(2) + " : max(c, 0.0);",
    "        lamps += uLampCol * k / (1.0 + d * d / " + (LAMP_HALF_M * LAMP_HALF_M).toFixed(1) + "); }",
    "      rgb *= uAmb + uSunCol * lit + lamps + flash; }",
    "    rgb = min(rgb, vec3(1.0)); }",
    "  else if (uFlashN > 0) rgb = min(rgb, vec3(1.0));",
    "  if (uHazeM > 0.0) rgb = mix(rgb, uHaze, 1.0 - exp(-max(vZ, 0.0) / uHazeM));",
    "  outColour = vec4(rgb * vCol.a, vCol.a); }",
  ].join("\n");

  // the light experiment's sea: the view's band below the water (`uRect`: its left, right, top and
  // bottom in device coordinates), its colour by the sky's light, and the sun's glint on it,
  // brightest at the water's edge, when the view looks toward a low sun
  // and each lantern's streak down the water below it (`uLampX`, its x in device coordinates)
  var SEA_VS = [
    "#version 300 es",
    "in vec2 aC; uniform vec4 uRect; out float vDown; out float vX;",
    "void main() { vX = mix(uRect.x, uRect.y, aC.x);",
    "  gl_Position = vec4(vX, mix(uRect.z, uRect.w, aC.y), 0.999, 1.0); vDown = aC.y; }",
  ].join("\n");
  var SEA_FS = [
    "#version 300 es",
    "precision highp float;",
    "in float vDown; in float vX; uniform vec3 uSea; uniform vec3 uGlint; out vec4 outColour;",
    "uniform vec3 uHaze; uniform float uHorizon;",
    "uniform float uLampX[" + MAX_LAMPS + "]; uniform int uLampN; uniform vec3 uLampSea; uniform float uPxW;",
    "void main() { vec3 c = uSea + uGlint * exp(-4.0 * vDown);",
    "  for (int i = 0; i < " + MAX_LAMPS + "; i++) { if (i >= uLampN) break;",
    "    float dx = (vX - uLampX[i]) * uPxW / (3.0 + 10.0 * vDown);",
    "    c += uLampSea * exp(-dx * dx) * exp(-2.5 * vDown); }",
    "  c = mix(c, uHaze, uHorizon * exp(-6.0 * vDown));",
    "  outColour = vec4(min(c, vec3(1.0)), 1.0); }",
  ].join("\n");

  // the orbit's sea: a plane at the water out to the horizon, each pixel's ray from the eye taken
  // to where it meets the water; the sky's colour taken into it by Fresnel's law (water's 2% seen
  // from above, all of it at the horizon), the sun's glitter and each lantern's on it, and the
  // haze toward the horizon. Nothing above the horizon, where the sky is
  var ORBIT_SEA_VS = [
    "#version 300 es",
    "in vec2 aC; out vec2 vP;",
    "void main() { vP = aC * 2.0 - 1.0; gl_Position = vec4(vP, 0.999, 1.0); }",
  ].join("\n");
  var ORBIT_SEA_FS = [
    "#version 300 es",
    "precision highp float;",
    "in vec2 vP; out vec4 outColour;",
    "uniform vec3 uEyeW; uniform vec3 uF; uniform vec3 uR; uniform vec3 uU; uniform vec2 uTan;",
    "uniform vec3 uSea; uniform vec3 uSky; uniform float uHazeM; uniform float uLit;",
    "uniform vec3 uSun; uniform vec3 uSunCol; uniform float uSlope2; uniform vec2 uSunDisc;",
    "uniform vec3 uLamps[" + MAX_LAMPS + "]; uniform int uLampN; uniform vec3 uLampSea;",
    "uniform vec4 uFlashes[" + MAX_FLASHES + "]; uniform int uFlashN; uniform vec3 uFlashCol;",
    // the light a lit point (along L) sends off the waves to the eye (along -dir): the share of
    // the facets tilted to mirror it, by their slopes' spread (uSlope2), their reflectance, and
    // the share of them the waves nearer the eye hide when it looks along the sea (Smith's)
    "float glint(vec3 L, vec3 dir, float c) { vec3 h = normalize(L - dir); float hz = max(h.z, 0.05);",
    "  float t2 = dot(h.xy, h.xy) / (hz * hz), f = 0.02 + 0.98 * pow(1.0 - max(dot(-dir, h), 0.0), 5.0);",
    "  float v = c / (max(sqrt(1.0 - c * c), 1e-4) * sqrt(2.0 * uSlope2));",
    "  float seen = v < 1.6 ? (3.535 * v + 2.181 * v * v) / (1.0 + 2.276 * v + 2.577 * v * v) : 1.0;",
    "  return seen * f * exp(-t2 / uSlope2) / (4.0 * uSlope2 * hz * hz * hz * hz * max(c, 0.02)); }",
    "void main() { vec3 dir = normalize(uF + vP.x * uTan.x * uR + vP.y * uTan.y * uU);",
    "  if (dir.z > -1e-5) { vec3 sky = uSky;",
    // the sky: its colour, and with the light the sun's disc and its aureole while it is up
    "    if (uLit > 0.5 && uSun.z > -0.01) { float g = dot(dir, uSun);",
    "      sky += uSunCol * (0.25 * pow(max(g, 0.0), 300.0) + smoothstep(uSunDisc.x, uSunDisc.y, g)); }",
    "    outColour = vec4(min(sky, vec3(1.0)), 1.0); return; }",
    "  float t = -uEyeW.z / dir.z; vec3 at = uEyeW + t * dir; float c = -dir.z;",
    "  vec3 col = mix(uSea, uSky, 0.02 + 0.98 * pow(1.0 - c, 5.0));",
    // the glitter on a soft shoulder to white, not cut off at it
    "  if (uLit > 0.5) { col += uSunCol * (1.0 - exp(-0.12 * glint(uSun, dir, c))) * step(0.0, uSun.z);",
    "    for (int i = 0; i < " + MAX_LAMPS + "; i++) { if (i >= uLampN) break;",
    "      vec3 L = uLamps[i] - at; col += uLampSea * (1.0 - exp(-240.0 * glint(normalize(L), dir, c) / dot(L, L))); } }",
    // the guns' flashes on the water, by day or night
    "  for (int i = 0; i < " + MAX_FLASHES + "; i++) { if (i >= uFlashN) break;",
    "    vec3 L = uFlashes[i].xyz - at; col += uFlashCol * 0.5 * (1.0 - exp(-40.0 * uFlashes[i].w * glint(normalize(L), dir, c) / dot(L, L))); }",
    "  col = mix(col, uSky, 1.0 - exp(-t / uHazeM));",
    "  outColour = vec4(min(col, vec3(1.0)), 1.0); }",
  ].join("\n");

  // a lantern's glow: its flame's core and its halo, a point of `uSize` pixels at its place, its
  // light added to what is behind it and hidden by what is nearer
  var LAMP_VS = [
    "#version 300 es",
    "in vec3 aPos;",
    COMMON,
    "uniform float uSize; uniform float uSizeM;",
    // a lantern's glow is `uSize` pixels; a flash's, `uSizeM` metres across where it stands
    "void main() { gl_Position = place(aPos, 1.0, 0.0);",
    "  gl_PointSize = uSizeM > 0.0 ? uSizeM * uNdc.x * uPx.x / gl_Position.w : uSize; }",
  ].join("\n");
  var LAMP_FS = [
    "#version 300 es",
    "precision highp float;",
    "uniform vec3 uLampCol; uniform float uHalo; uniform float uCore; out vec4 outColour;",
    "void main() { vec2 p = gl_PointCoord * 2.0 - 1.0; float r = length(p); if (r > 1.0) discard;",
    "  float core = 1.0 - smoothstep(uCore * 0.6, uCore, r);",
    "  float halo = uHalo * exp(-r * r * 6.0) * (1.0 - r);",
    "  vec3 c = mix(uLampCol, vec3(1.0, 0.97, 0.88), core) * max(core, halo);",
    "  outColour = vec4(c, max(core, halo)); }",
  ].join("\n");

  // the smoke's puffs (experiment (b)): each a quad facing the eye, `aC` its corner, at `aCentre`
  // (her own axes as upright: the smoke is in the air), `aSize` metres in radius, `aAlpha` its
  // opacity at its middle and `aSeed` its lumps; lit as a ball of smoke by the sun, the sky, her
  // lanterns and the guns' flashes, hazed as the ship is
  var SMOKE_VS = [
    "#version 300 es",
    "in vec2 aC; in vec3 aCentre; in float aSize; in float aAlpha; in float aSeed;",
    COMMON,
    "out vec2 vUV; out float vAlpha; out float vSeed; out vec3 vW; out float vZ;",
    "void main() { vec2 k = aC * 2.0 - 1.0; vec4 c = place(aCentre, 1.0, 0.0);",
    "  gl_Position = c + vec4(k.x * aSize * uNdc.x, -k.y * aSize * uNdc.z, 0.0, 0.0);",
    "  vUV = k; vAlpha = aAlpha; vSeed = aSeed; vW = world(aCentre, 1.0); vZ = dot(vW, uToShip); }",
  ].join("\n");
  var SMOKE_FS = [
    "#version 300 es",
    "precision highp float;",
    "in vec2 vUV; in float vAlpha; in float vSeed; in vec3 vW; in float vZ; out vec4 outColour;",
    "uniform vec3 uSmoke; uniform float uLight; uniform vec3 uSun; uniform vec3 uAmb; uniform vec3 uSunCol;",
    "uniform vec3 uRight; uniform vec3 uUp; uniform vec3 uToViewer; uniform float uOrbit; uniform vec3 uEyeW;",
    "uniform vec3 uLamps[" + MAX_LAMPS + "]; uniform int uLampN; uniform vec3 uLampCol;",
    "uniform vec4 uFlashes[" + MAX_FLASHES + "]; uniform int uFlashN; uniform vec3 uFlashCol;",
    "uniform vec3 uHaze; uniform float uHazeM;",
    "float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }",
    "float lumps(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);",
    "  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y); }",
    "void main() { float r2 = dot(vUV, vUV); if (r2 > 1.0) discard;",
    "  float a = vAlpha * (1.0 - r2) * (1.0 - r2) * (0.55 + 0.9 * lumps(vUV * 1.8 + vSeed * 37.0));",
    "  vec3 tv = uOrbit > 0.5 ? normalize(uEyeW - vW) : uToViewer;",
    "  vec3 n = normalize(vUV.x * uRight + vUV.y * uUp + sqrt(1.0 - r2) * tv);",
    "  vec3 glow = vec3(0.0);",
    "  for (int i = 0; i < " + MAX_FLASHES + "; i++) { if (i >= uFlashN) break;",
    "    vec3 L = uFlashes[i].xyz - vW; float d = length(L);",
    "    glow += uFlashCol * uFlashes[i].w * " + SMOKE_FLASH_K.toFixed(1) + " * (0.6 + 0.4 * dot(n, L / max(d, 1e-3))) / (1.0 + d * d / " + (SMOKE_FLASH_HALF_M * SMOKE_FLASH_HALF_M).toFixed(1) + "); }",
    "  vec3 rgb = uSmoke;",
    "  if (uLight > 0.5) { vec3 lamps = vec3(0.0);",
    "    for (int i = 0; i < " + MAX_LAMPS + "; i++) { if (i >= uLampN) break;",
    "      vec3 L = uLamps[i] - vW; float d = length(L);",
    "      lamps += uLampCol * (0.6 + 0.4 * dot(n, L / max(d, 1e-3))) / (1.0 + d * d / " + (LAMP_HALF_M * LAMP_HALF_M).toFixed(1) + "); }",
    "    rgb *= uAmb + uSunCol * (0.35 + 0.65 * max(dot(n, uSun), 0.0)) + lamps + glow; }",
    "  else rgb *= 1.0 + glow;",
    "  rgb = min(rgb, vec3(1.0));",
    "  if (uHazeM > 0.0) rgb = mix(rgb, uHaze, 1.0 - exp(-max(vZ, 0.0) / uHazeM));",
    "  outColour = vec4(rgb * a, a); }",
  ].join("\n");

  /** The smoke's puffs at time `t` (s, the action's clock) from the rounds fired
   *  ([{tick, muzzle, dir, scale, seed}]: the round's moment, its muzzle in her own axes as
   *  upright, the barrel's unit direction, the charge's (charge / 6 lb)^(1/3) and a number of its
   *  own), the muzzles heeled by `heel`, the air moving by `drift` (m/s, her own axes: the
   *  apparent wind): [x, y, z, radius, opacity, seed] a puff, in the air. */
  function smokeOf(rounds, t, heel, drift) {
    var hc = Math.cos(heel || 0), hs = Math.sin(heel || 0), puffs = [];
    function rnd(seed, j, k) {
      var x = Math.sin(seed * 12.9898 + j * 78.233 + k * 37.719) * 43758.5453;
      return x - Math.floor(x);
    }
    rounds.forEach(function (r) {
      var since = t - r.tick;
      if (since < 0 || since > SMOKE_LIFE_S) return;
      var m = heeled(r.muzzle, hc, hs, 0), dir = heeled(r.dir, hc, hs, 0);
      for (var j = 0; j < SMOKE_PER_ROUND && puffs.length < MAX_SMOKE; j++) {
        var blast = SMOKE_BLAST * SMOKE_PER_ROUND;
        var age = since - (j < blast ? 0 : (SMOKE_EMIT_S * (j - blast)) / (SMOKE_PER_ROUND - blast));
        if (age < 0) continue;
        var u = [0, 1, 2, 3, 4, 5, 6].map(function (k) { return rnd(r.seed, j, k); });
        // let go along the barrel, a little spread, at about the plume's throw
        var th = 2 * Math.PI * u[1], ph = Math.acos(2 * u[2] - 1);
        var sp = [Math.sin(ph) * Math.cos(th), Math.sin(ph) * Math.sin(th), Math.cos(ph)];
        var go = [dir[0] + 0.35 * sp[0], dir[1] + 0.35 * sp[1], dir[2] + 0.35 * sp[2]];
        var len = Math.sqrt(go[0] * go[0] + go[1] * go[1] + go[2] * go[2]) || 1;
        var out = (SMOKE_THROW_M * r.scale * (0.5 + u[0]) * (1 - Math.exp(-age / SMOKE_TAU_S))) / len;
        var took = age - SMOKE_TAKE_S * (1 - Math.exp(-age / SMOKE_TAKE_S));
        var th2 = 2 * Math.PI * u[3], ph2 = Math.acos(2 * u[4] - 1), wander = SMOKE_WANDER * Math.sqrt(age);
        var lift = SMOKE_LIFT_M * (1 - Math.exp(-age / 3)) + SMOKE_RISE * age;
        var swell = SMOKE_SWELL_M * (1 - Math.exp(-age / SMOKE_SWELL_S));
        var radius = r.scale * (SMOKE_R0_M + swell + SMOKE_GROW * Math.sqrt(age)) * (0.7 + 0.6 * u[5]);
        var p = [
          m[0] + go[0] * out + drift[0] * took + wander * Math.sin(ph2) * Math.cos(th2),
          m[1] + go[1] * out + drift[1] * took + wander * Math.sin(ph2) * Math.sin(th2),
          m[2] + go[2] * out + drift[2] * took + wander * Math.cos(ph2) + lift,
        ];
        // the smoke lies on the water, it does not sink into it
        p[2] = Math.max(p[2], radius * 0.5);
        var left = Math.max(0, 1 - since / SMOKE_LIFE_S);
        var alpha = (SMOKE_ALPHA * Math.pow(left, 1.2) * Math.min(1, age / 0.02)) / (1 + 0.15 * age);
        if (alpha > 0.002) puffs.push([p[0], p[1], p[2], radius, alpha, u[6]]);
      }
    });
    return puffs;
  }

  /** The puffs (`smokeOf`) for the GPU, the farthest from the eye first along `toShip`, so that
   *  each is laid over those behind it: {data (six floats a puff), n}. */
  function packed(puffs, toShip) {
    var keyed = puffs.map(function (p) {
      return { p: p, d: p[0] * toShip[0] + p[1] * toShip[1] + p[2] * toShip[2] };
    });
    keyed.sort(function (a, b) {
      return b.d - a.d;
    });
    var data = new Float32Array(puffs.length * 6);
    keyed.forEach(function (k, i) {
      data.set(k.p, i * 6);
    });
    return { data: data, n: puffs.length };
  }

  function compile(gl, vs, fs) {
    function sh(type, src) {
      var s = gl.createShader(type);
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      return s;
    }
    var p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, vs));
    gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    return p;
  }

  var LAYOUT = {
    fill: [["aPos", 3], ["aCol", 4], ["aOut", 3], ["aFlags", 4], ["aNrm", 3], ["aHow", 1]],
    stroke: [["aA", 3], ["aB", 3], ["aEnd", 2], ["aWidth", 1], ["aCol", 4], ["aOut", 3], ["aFlags", 4]],
  };

  /** A context on `canvas` with its programs, kept on the canvas. */
  function contextOf(canvas, opts) {
    if (canvas.__shipgl) return canvas.__shipgl;
    var gl = canvas.getContext("webgl2", { antialias: !(opts && opts.noAntialias), premultipliedAlpha: true, alpha: true, preserveDrawingBuffer: !!(opts && opts.preserve) });
    if (!gl) return null;
    var c = { gl: gl, fill: compile(gl, FILL_VS, FS), stroke: compile(gl, STROKE_VS, FS), sea: compile(gl, SEA_VS, SEA_FS), lamp: compile(gl, LAMP_VS, LAMP_FS), orbitSea: compile(gl, ORBIT_SEA_VS, ORBIT_SEA_FS), smoke: compile(gl, SMOKE_VS, SMOKE_FS) };
    var quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1]), gl.STATIC_DRAW);
    c.seaVao = gl.createVertexArray();
    gl.bindVertexArray(c.seaVao);
    var loc = gl.getAttribLocation(c.sea, "aC");
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 8, 0);
    c.orbitSeaVao = gl.createVertexArray();
    gl.bindVertexArray(c.orbitSeaVao);
    var oloc = gl.getAttribLocation(c.orbitSea, "aC");
    gl.enableVertexAttribArray(oloc);
    gl.vertexAttribPointer(oloc, 2, gl.FLOAT, false, 8, 0);
    // the smoke's puffs: the quad's corners for every puff, then each puff's own
    c.smokeVao = gl.createVertexArray();
    gl.bindVertexArray(c.smokeVao);
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    var sc = gl.getAttribLocation(c.smoke, "aC");
    gl.enableVertexAttribArray(sc);
    gl.vertexAttribPointer(sc, 2, gl.FLOAT, false, 8, 0);
    c.smokeBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, c.smokeBuf);
    [["aCentre", 3, 0], ["aSize", 1, 12], ["aAlpha", 1, 16], ["aSeed", 1, 20]].forEach(function (a) {
      var l = gl.getAttribLocation(c.smoke, a[0]);
      gl.enableVertexAttribArray(l);
      gl.vertexAttribPointer(l, a[1], gl.FLOAT, false, 24, a[2]);
      gl.vertexAttribDivisor(l, 1);
    });
    c.lampVao = gl.createVertexArray();
    gl.bindVertexArray(c.lampVao);
    c.lampBuf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, c.lampBuf);
    var lp = gl.getAttribLocation(c.lamp, "aPos");
    gl.enableVertexAttribArray(lp);
    gl.vertexAttribPointer(lp, 3, gl.FLOAT, false, 12, 0);
    gl.bindVertexArray(null);
    canvas.__shipgl = c;
    return c;
  }

  function bind(c, prog, layout, data) {
    var gl = c.gl;
    var key = layout === LAYOUT.fill ? "fill" : "stroke";
    var vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, data.a.subarray(0, data.n), gl.STATIC_DRAW);
    var stride = layout.reduce(function (s, l) { return s + l[1]; }, 0);
    var off = 0;
    layout.forEach(function (l) {
      var loc = gl.getAttribLocation(prog, l[0]);
      if (loc >= 0) {
        gl.enableVertexAttribArray(loc);
        gl.vertexAttribPointer(loc, l[1], gl.FLOAT, false, stride * 4, off * 4);
      }
      off += l[1];
    });
    gl.bindVertexArray(null);
    return { vao: vao, buf: buf, count: data.n / stride, key: key };
  }

  function release(parts) {
    (parts || []).forEach(function (p) {
      p.gl.deleteVertexArray(p.vao);
      p.gl.deleteBuffer(p.buf);
    });
  }

  /** A mesh (`meshOf`) uploaded to the canvas's context: its three parts, kept on the mesh. */
  function uploaded(c, mesh) {
    if (mesh.__parts && mesh.__parts.gl === c.gl) return mesh.__parts;
    var parts = [bind(c, c.fill, LAYOUT.fill, mesh.fill), bind(c, c.stroke, LAYOUT.stroke, mesh.stroke), bind(c, c.stroke, LAYOUT.stroke, mesh.clear)];
    parts.forEach(function (p) {
      p.gl = c.gl;
    });
    parts.gl = c.gl;
    mesh.__parts = parts;
    return parts;
  }

  /** Draw `ships` ([{parts, heel, turn, at}]: each ship's uploaded mesh, her heel, her heading
   *  less the followed ship's, and her place in metres in the followed ship's own axes) at
   *  `view.facing`, the view box `view.box` fitted to the canvas's pixels as SVG fits it
   *  ("xMidYMid meet"). `view.mode` 0 the look, 1 the figures' numbers, 2 the depth (the last two
   *  with no blending and no see-through strokes). A stroke's width is the stylesheet's in CSS
   *  pixels, `view.pxRatio` drawing-buffer pixels each. Every ship's solid parts first, then
   *  every ship's see-through strokes over them, read against the depth but not written to it. */
  function draw(c, ships, view) {
    var gl = c.gl, facing = view.facing, box = view.box, span = view.span;
    var W = gl.drawingBufferWidth, H = gl.drawingBufferHeight;
    gl.viewport(0, 0, W, H);
    // the orbit draws its own sky, the sky's colour behind all; else nothing behind the ship
    var sky = view.orbit && view.sea && !view.mode ? view.sea.sky : null;
    gl.clearColor(sky ? sky[0] : 0, sky ? sky[1] : 0, sky ? sky[2] : 0, sky ? 1 : 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.disable(gl.CULL_FACE);
    var k = Math.min(W / box[2], H / box[3]);
    var ox = (W - box[2] * k) / 2, oy = (H - box[3] * k) / 2;
    // screen x, y (metres) to normalised device coordinates
    var ndc = [(2 * k) / W, (2 * (ox - box[0] * k)) / W - 1, (2 * k) / H, 1 - (2 * (oy - box[1] * k)) / H];
    var right = [Math.sin(facing), -Math.cos(facing), 0], toShip = [-Math.cos(facing), -Math.sin(facing), 0];
    var toViewer = [Math.cos(facing), Math.sin(facing), 0], up = [0, 0, 1], from = [0, 0, 0];
    var o = view.orbit;
    var flashes = view.flashes || [];
    var flashAt = [].concat.apply([], flashes.map(function (f) { return [f.at[0], f.at[1], f.at[2], f.strength]; }));
    if (o) {
      // the orbit's lens: a metre across the view at the eye's distance from her middle
      var fy = 1 / Math.tan(ORBIT_FOV / 2), fx = (fy * H) / W;
      ndc = [fx / o.dist, 0, fy / o.dist, 0];
      right = o.R;
      toShip = o.F;
      toViewer = scale3(o.F, -1);
      up = o.U;
      from = o.at;
    }
    function uniforms(prog, ship) {
      gl.useProgram(prog);
      gl.uniform3fv(gl.getUniformLocation(prog, "uRight"), right);
      gl.uniform3fv(gl.getUniformLocation(prog, "uToShip"), toShip);
      gl.uniform3fv(gl.getUniformLocation(prog, "uToViewer"), toViewer);
      gl.uniform3fv(gl.getUniformLocation(prog, "uUp"), up);
      gl.uniform3fv(gl.getUniformLocation(prog, "uFrom"), from);
      gl.uniform1f(gl.getUniformLocation(prog, "uOrbit"), o ? 1 : 0);
      gl.uniform2f(gl.getUniformLocation(prog, "uClip"), o ? o.clip[0] : 0, o ? o.clip[1] : 1);
      gl.uniform3fv(gl.getUniformLocation(prog, "uEyeW"), o ? o.eye : [0, 0, 0]);
      gl.uniform2f(gl.getUniformLocation(prog, "uHeel"), Math.cos(ship.heel || 0), Math.sin(ship.heel || 0));
      gl.uniform2f(gl.getUniformLocation(prog, "uTurn"), Math.cos(ship.turn || 0), Math.sin(ship.turn || 0));
      gl.uniform3f(gl.getUniformLocation(prog, "uAt"), ship.at[0], ship.at[1], ship.at[2]);
      gl.uniform1f(gl.getUniformLocation(prog, "uEye"), o ? o.dist : view.eye || 0);
      gl.uniform1f(gl.getUniformLocation(prog, "uCurve"), view.curve || 0);
      gl.uniform4f(gl.getUniformLocation(prog, "uNdc"), ndc[0], ndc[1], -ndc[2], ndc[3]);
      gl.uniform2f(gl.getUniformLocation(prog, "uDepth"), span[0], span[1]);
      gl.uniform1f(gl.getUniformLocation(prog, "uLayer"), (2 * LAYER_M) / (span[1] - span[0]));
      gl.uniform2f(gl.getUniformLocation(prog, "uPx"), W / 2, H / 2);
      gl.uniform1f(gl.getUniformLocation(prog, "uPxRatio"), view.pxRatio || 1);
      gl.uniform1i(gl.getUniformLocation(prog, "uMode"), view.mode || 0);
      var L = view.light;
      gl.uniform1f(gl.getUniformLocation(prog, "uHazeM"), view.haze ? view.haze.metres : 0);
      if (view.haze) gl.uniform3fv(gl.getUniformLocation(prog, "uHaze"), view.haze.colour);
      gl.uniform1f(gl.getUniformLocation(prog, "uLight"), L ? 1 : 0);
      if (L) {
        gl.uniform3fv(gl.getUniformLocation(prog, "uSun"), L.sun);
        gl.uniform3fv(gl.getUniformLocation(prog, "uAmb"), L.amb);
        gl.uniform3fv(gl.getUniformLocation(prog, "uSunCol"), L.sunCol);
        gl.uniform3fv(gl.getUniformLocation(prog, "uLines"), L.lines);
        gl.uniform3fv(gl.getUniformLocation(prog, "uToViewer"), toViewer);
        // her lanterns light her alone: another ship's faces take none of them
        gl.uniform1i(gl.getUniformLocation(prog, "uLampN"), ship === ships[0] ? L.lamps.length : 0);
        if (L.lamps.length) {
          gl.uniform3fv(gl.getUniformLocation(prog, "uLamps"), [].concat.apply([], L.lamps.map(function (q) { return heeled(q, Math.cos(ship.heel || 0), Math.sin(ship.heel || 0), 0); })));
          gl.uniform3fv(gl.getUniformLocation(prog, "uLampCol"), scale3(LAMP_COLOUR, LAMP_K * L.night));
        }
      }
      // the guns' flashes light her alone, as her lanterns do
      var nf = ship === ships[0] ? flashes.length : 0;
      gl.uniform1i(gl.getUniformLocation(prog, "uFlashN"), nf);
      if (nf) {
        gl.uniform4fv(gl.getUniformLocation(prog, "uFlashes"), flashAt);
        gl.uniform3fv(gl.getUniformLocation(prog, "uFlashCol"), FLASH_COLOUR);
      }
    }
    function pass(i) {
      ships.forEach(function (ship) {
        var p = ship.parts[i];
        if (!p.count) return;
        uniforms(p.key === "fill" ? c.fill : c.stroke, ship);
        gl.bindVertexArray(p.vao);
        gl.drawArrays(gl.TRIANGLES, 0, p.count);
      });
    }
    gl.disable(gl.BLEND);
    if (o && view.sea && !view.mode) {
      // the orbit's sea, to the horizon, under everything and written to no depth
      var os = c.orbitSea, L0 = view.light, lamps = L0 ? L0.lamps : [];
      gl.useProgram(os);
      gl.uniform3fv(gl.getUniformLocation(os, "uEyeW"), o.eye);
      gl.uniform3fv(gl.getUniformLocation(os, "uF"), o.F);
      gl.uniform3fv(gl.getUniformLocation(os, "uR"), o.R);
      gl.uniform3fv(gl.getUniformLocation(os, "uU"), o.U);
      gl.uniform2f(gl.getUniformLocation(os, "uTan"), (Math.tan(ORBIT_FOV / 2) * W) / H, Math.tan(ORBIT_FOV / 2));
      gl.uniform3fv(gl.getUniformLocation(os, "uSea"), view.sea.colour);
      gl.uniform3fv(gl.getUniformLocation(os, "uSky"), view.sea.sky);
      gl.uniform1f(gl.getUniformLocation(os, "uHazeM"), view.haze ? view.haze.metres : 1e9);
      gl.uniform1f(gl.getUniformLocation(os, "uLit"), L0 ? 1 : 0);
      gl.uniform1f(gl.getUniformLocation(os, "uSlope2"), view.sea.slope2);
      gl.uniform2f(gl.getUniformLocation(os, "uSunDisc"), Math.cos(SUN_RADIUS * 1.25), Math.cos(SUN_RADIUS * 0.75));
      if (L0) {
        gl.uniform3fv(gl.getUniformLocation(os, "uSun"), L0.sun);
        gl.uniform3fv(gl.getUniformLocation(os, "uSunCol"), L0.sunCol);
      }
      gl.uniform1i(gl.getUniformLocation(os, "uFlashN"), flashes.length);
      if (flashes.length) {
        gl.uniform4fv(gl.getUniformLocation(os, "uFlashes"), flashAt);
        gl.uniform3fv(gl.getUniformLocation(os, "uFlashCol"), FLASH_COLOUR);
      }
      gl.uniform1i(gl.getUniformLocation(os, "uLampN"), lamps.length);
      if (lamps.length) {
        gl.uniform3fv(gl.getUniformLocation(os, "uLamps"), [].concat.apply([], lamps.map(function (q) { return heeled(q, Math.cos(ships[0].heel || 0), Math.sin(ships[0].heel || 0), 0); })));
        gl.uniform3fv(gl.getUniformLocation(os, "uLampSea"), scale3(LAMP_COLOUR, 0.45 * L0.night));
      }
      gl.depthMask(false);
      gl.bindVertexArray(c.orbitSeaVao);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
    } else if (view.sea && !view.mode) {
      // the sea's band, under everything, written to no depth: the view box's width, or the whole
      // view's in the scene, where other ships stand beyond the box
      gl.useProgram(c.sea);
      var yb = -(box[1] + box[3]) * ndc[2] + ndc[3];
      var x0 = view.eye ? -1 : box[0] * ndc[0] + ndc[1], x1 = view.eye ? 1 : (box[0] + box[2]) * ndc[0] + ndc[1];
      gl.uniform4f(gl.getUniformLocation(c.sea, "uRect"), x0, x1, ndc[3], view.eye ? -1 : yb);
      gl.uniform3fv(gl.getUniformLocation(c.sea, "uSea"), view.sea.colour);
      gl.uniform3fv(gl.getUniformLocation(c.sea, "uGlint"), view.sea.glint);
      gl.uniform3fv(gl.getUniformLocation(c.sea, "uHaze"), view.haze ? view.haze.colour : [0, 0, 0]);
      gl.uniform1f(gl.getUniformLocation(c.sea, "uHorizon"), view.haze ? 0.6 : 0);
      var hl = (view.light ? view.light.lamps : []).map(function (q) {
        var h = heeled(q, Math.cos(ships[0].heel || 0), Math.sin(ships[0].heel || 0), 0);
        var x = h[0] * Math.sin(facing) - h[1] * Math.cos(facing), d = -h[0] * Math.cos(facing) - h[1] * Math.sin(facing);
        var w = view.eye ? (d + view.eye) / view.eye : 1;
        return (x * ndc[0]) / w + ndc[1];
      });
      gl.uniform1i(gl.getUniformLocation(c.sea, "uLampN"), hl.length);
      if (hl.length) gl.uniform1fv(gl.getUniformLocation(c.sea, "uLampX"), hl);
      gl.uniform3fv(gl.getUniformLocation(c.sea, "uLampSea"), scale3(LAMP_COLOUR, view.light ? 0.45 * view.light.night : 0));
      gl.uniform1f(gl.getUniformLocation(c.sea, "uPxW"), W / 2);
      gl.depthMask(false);
      gl.bindVertexArray(c.seaVao);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
    }
    gl.depthMask(true);
    pass(0);
    pass(1);
    if (!view.mode) {
      // the see-through strokes (the faint lines), left out of the measures
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      pass(2);
      if (view.smoke && view.smoke.n) {
        // the smoke's puffs, the farthest first, each over those behind it: read against the
        // depth, so that her sails and hull before a puff hide it, and written to none
        uniforms(c.smoke, ships[0]);
        gl.uniform3fv(gl.getUniformLocation(c.smoke, "uSmoke"), view.smoke.colour);
        gl.bindVertexArray(c.smokeVao);
        gl.bindBuffer(gl.ARRAY_BUFFER, c.smokeBuf);
        gl.bufferData(gl.ARRAY_BUFFER, view.smoke.data, gl.DYNAMIC_DRAW);
        gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, view.smoke.n);
      }
      if (view.light && view.light.lamps.length) {
        // her lanterns' glows, over all, hidden where a nearer face is
        var pr = view.pxRatio || 1, night = view.light.night;
        uniforms(c.lamp, ships[0]);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uSize"), (8 + 40 * night) * pr);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uSizeM"), 0);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uCore"), 4 / (8 + 40 * night));
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uHalo"), 0.15 + 0.6 * night);
        gl.uniform3fv(gl.getUniformLocation(c.lamp, "uLampCol"), LAMP_COLOUR);
        gl.blendFunc(gl.ONE, gl.ONE);
        gl.bindVertexArray(c.lampVao);
        gl.bindBuffer(gl.ARRAY_BUFFER, c.lampBuf);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([].concat.apply([], view.light.lamps.map(function (q) { return heeled(q, Math.cos(ships[0].heel || 0), Math.sin(ships[0].heel || 0), 0); }))), gl.DYNAMIC_DRAW);
        gl.drawArrays(gl.POINTS, 0, view.light.lamps.length);
      }
      if (flashes.length) {
        // the flashes' glows: a core and a halo FLASH_GLOW times the flash across, over all,
        // hidden where a nearer face is
        uniforms(c.lamp, ships[0]);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uCore"), 1 / FLASH_GLOW);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uHalo"), 0.9);
        gl.blendFunc(gl.ONE, gl.ONE);
        gl.bindVertexArray(c.lampVao);
        gl.bindBuffer(gl.ARRAY_BUFFER, c.lampBuf);
        flashes.forEach(function (f) {
          gl.uniform1f(gl.getUniformLocation(c.lamp, "uSizeM"), 2 * f.radius * FLASH_GLOW);
          gl.uniform3fv(gl.getUniformLocation(c.lamp, "uLampCol"), scale3(FLASH_COLOUR, Math.min(1, f.strength / FLASH_K)));
          gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(f.at), gl.DYNAMIC_DRAW);
          gl.drawArrays(gl.POINTS, 0, 1);
        });
      }
    }
    gl.bindVertexArray(null);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
  }

  function now() {
    return root.performance ? root.performance.now() : Date.now();
  }

  // -- the light experiment -----------------------------------------------------------------

  function smooth(a, b, x) {
    var t = Math.min(1, Math.max(0, (x - a) / (b - a)));
    return t * t * (3 - 2 * t);
  }
  function mix3(a, b, t) {
    return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  }
  function scale3(a, k) {
    return [a[0] * k, a[1] * k, a[2] * k];
  }

  /** The sun's place by the ship's clock (`iso`, the snapshot's `ship_time`) at `latDeg`, for a
   *  ship `eastDeg` east of the clock's meridian: {elevation, azimuth} in radians, the azimuth from
   *  north to the east; `freesail.core.sun`'s working (Spencer's series as NOAA gives them), with
   *  the azimuth that module does not need. */
  function sunAt(iso, latDeg, eastDeg) {
    var m = /^(-?\d+)-(\d+)-(\d+)T(\d+):(\d+)(?::(\d+))?/.exec(String(iso || ""));
    if (!m) return null;
    var Y = +m[1], M = +m[2], D = +m[3];
    var hour = +m[4] + +m[5] / 60 + (+m[6] || 0) / 3600;
    var leap = (Y % 4 === 0 && Y % 100 !== 0) || Y % 400 === 0;
    var doy = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334][M - 1] + D + (leap && M > 2 ? 1 : 0);
    var gamma = ((2 * Math.PI) / (leap ? 366 : 365)) * (doy - 1 + (hour - 12) / 24);
    var eqtime = 229.18 * (0.000075 + 0.001868 * Math.cos(gamma) - 0.032077 * Math.sin(gamma) - 0.014615 * Math.cos(2 * gamma) - 0.040849 * Math.sin(2 * gamma));
    var decl = 0.006918 - 0.399912 * Math.cos(gamma) + 0.070257 * Math.sin(gamma) - 0.006758 * Math.cos(2 * gamma) + 0.000907 * Math.sin(2 * gamma) - 0.002697 * Math.cos(3 * gamma) + 0.00148 * Math.sin(3 * gamma);
    var trueSolar = hour * 60 + eqtime + 4 * (eastDeg || 0);
    var H = ((trueSolar / 4 - 180) * Math.PI) / 180;
    var lat = (latDeg * Math.PI) / 180;
    var sinE = Math.sin(lat) * Math.sin(decl) + Math.cos(lat) * Math.cos(decl) * Math.cos(H);
    var e = Math.asin(Math.max(-1, Math.min(1, sinE)));
    var az = Math.atan2(-Math.sin(H) * Math.cos(decl), Math.sin(decl) * Math.cos(lat) - Math.cos(decl) * Math.sin(lat) * Math.cos(H));
    return { elevation: e, azimuth: (az + 2 * Math.PI) % (2 * Math.PI) };
  }

  /** The light for a sun along `sun` (a unit vector in the followed ship's own axes, z up), seen
   *  at `facing`: the sky's light on every face (`amb`), the sun's on a face turned to it
   *  (`sunCol`), the outlines' dimming (`lines`), the sea's colour and the sun's glint on it, and
   *  the sky's colour for the SVG behind (`sky`, CSS). All by the sun's height: full day from 3°,
   *  the sun's own light from the horizon, warmer below 25°, the sky warmer below 15° and the sea
   *  taking its colour, the sky's light gone at 7° below (past civil twilight's end; no moon). */
  // -- the coast experiment -----------------------------------------------------------------

  /** A heightmap (`data`: `box` in degrees, `step_deg`, `rows` by `cols` of `heights` in metres,
   *  south row first, -1 the sea; `coast`, the chart's lines as [lat, lon]) as a mesh laid in
   *  metres north (x) and east (y) of the box's middle (`origin`): every cell with land at a
   *  corner, its sea corners at the water, each point's normal across its neighbours; and the
   *  chart's line at the water. Every point floats upright, the land heeling with no ship. */
  function coastMeshOf(data) {
    var fill = new Grow(FILL_FLOATS), stroke = new Grow(STROKE_FLOATS), clear = new Grow(STROKE_FLOATS);
    var b = data.box, step = data.step_deg, R = data.rows, C = data.cols, H = data.heights;
    var origin = { lat: (b.south + b.north) / 2, lon: (b.west + b.east) / 2 };
    var kx = M_PER_DEG * Math.cos((origin.lat * Math.PI) / 180);
    function at(lat, lon, z) {
      return [(lat - origin.lat) * M_PER_DEG, (lon - origin.lon) * kx, z];
    }
    function h(r, c) {
      r = Math.max(0, Math.min(R - 1, r));
      c = Math.max(0, Math.min(C - 1, c));
      return Math.max(H[r * C + c], 0);
    }
    var dn = step * M_PER_DEG, de = step * kx;
    function vertex(r, c) {
      var n = [-(h(r + 1, c) - h(r - 1, c)) / (2 * dn), -(h(r, c + 1) - h(r, c - 1)) / (2 * de), 1];
      var p = at(b.south + r * step, b.west + c * step, h(r, c));
      return p.concat(LAND_COLOUR, [0, 0, 0], [2, 0, 0, 0], n, [SOLID]);
    }
    var top = 0;
    for (var r = 0; r + 1 < R; r++) {
      for (var c = 0; c + 1 < C; c++) {
        if (H[r * C + c] < 0 && H[r * C + c + 1] < 0 && H[(r + 1) * C + c] < 0 && H[(r + 1) * C + c + 1] < 0) continue;
        var a = vertex(r, c), bb = vertex(r, c + 1), cc = vertex(r + 1, c + 1), d = vertex(r + 1, c);
        fill.push(a); fill.push(bb); fill.push(cc);
        fill.push(a); fill.push(cc); fill.push(d);
        top = Math.max(top, a[2], bb[2], cc[2], d[2]);
      }
    }
    (data.coast || []).forEach(function (line) {
      for (var i = 0; i + 1 < line.length; i++) {
        var p = at(line[i][0], line[i][1], 0.5), q = at(line[i + 1][0], line[i + 1][1], 0.5);
        [[0, -1], [0, 1], [1, 1], [0, -1], [1, 1], [1, -1]].forEach(function (k) {
          stroke.push(p.concat(q, k, [1], COAST_LINE, [0, 0, 0], [2, 0, 0, 0]));
        });
      }
    });
    var frame = [];
    [b.south, b.north].forEach(function (lat) {
      [b.west, b.east].forEach(function (lon) {
        frame.push(at(lat, lon, 0), at(lat, lon, top));
      });
    });
    return { fill: fill, stroke: stroke, clear: clear, names: [], origin: origin, frame: frame, top: top };
  }

  /** The coast's place in her own axes from her place (`here`, {lat, lon}) and heading (radians
   *  from north to the east): its turn and the box's middle in metres ahead and to starboard. */
  function coastPlace(mesh, here, heading) {
    var kx = M_PER_DEG * Math.cos((here.lat * Math.PI) / 180);
    var n = (mesh.origin.lat - here.lat) * M_PER_DEG, e = (mesh.origin.lon - here.lon) * kx;
    var ch = Math.cos(heading), sh = Math.sin(heading);
    return { turn: -heading, at: [n * ch + e * sh, -n * sh + e * ch, 0] };
  }

  /** Her lanterns' places, in her own metres, for `which` (the game's words for her lights: "stern
   *  lantern", "top lights", "a lantern at her nets"; anything else none), from the skeleton as
   *  drawn: the transom's top (else the hull's highest point at her stern) for the stern lantern,
   *  each lower mast and its topmast's heel for the top lights, the foremost mast's foot for the
   *  nets. */
  function lanternsOf(skeleton, which) {
    var figs = skeleton.figures, out = [];
    if (which === "stern lantern") {
      var pool = figs.filter(function (f) { return f.kind === "hull" && f.part === "transom" && f.pts; });
      var aft = !pool.length;
      if (aft) pool = figs.filter(function (f) { return f.kind === "hull" && f.pts; });
      var pts = [];
      pool.forEach(function (f) { pts.push.apply(pts, f.pts); });
      if (aft) {
        var minX = Math.min.apply(null, pts.map(function (p) { return p[0]; }));
        pts = pts.filter(function (p) { return p[0] < minX + 0.6; });
      }
      var top = pts.reduce(function (a, p) { return !a || p[2] > a[2] ? p : a; }, null);
      if (top) out.push([top[0], 0, top[2] + LANTERN_ABOVE_RAIL_M]);
      return out;
    }
    var masts = {};
    figs.forEach(function (f) {
      if (f.kind !== "spar" || !f.pts) return;
      var stick = String(f.id).split(".")[0];
      var m = masts[stick] || (masts[stick] = { foot: null, head: null, heel: null });
      f.pts.forEach(function (p) {
        if (f.cls === "mast") {
          if (!m.foot || p[2] < m.foot[2]) m.foot = p;
          if (!m.head || p[2] > m.head[2]) m.head = p;
        } else if (f.cls === "topmast" && (!m.heel || p[2] < m.heel[2])) m.heel = p;
      });
    });
    var list = Object.keys(masts).map(function (k) { return masts[k]; }).filter(function (m) { return m.head; });
    if (which === "top lights") {
      list.forEach(function (m) {
        var z = m.heel ? m.heel[2] : m.head[2] - TOP_LIGHT_ABOVE_M;
        out.push([m.head[0] - TOP_LIGHT_ABAFT_M, 0, z + TOP_LIGHT_ABOVE_M]);
      });
    } else if (which === "a lantern at her nets" && list.length) {
      var fore = list.reduce(function (a, m) { return m.foot[0] > a.foot[0] ? m : a; });
      out.push([fore.foot[0] - 0.3, 0, fore.foot[2] + NETS_LANTERN_M]);
    }
    return out.slice(0, MAX_LAMPS);
  }

  function lightOf(sun, facing) {
    var deg = (Math.asin(Math.max(-1, Math.min(1, sun[2]))) * 180) / Math.PI;
    var day = smooth(-7, 3, deg), up = smooth(-1, 4, deg), low = 1 - smooth(2, 25, deg);
    var warm = mix3([1, 1, 0.95], [1, 0.72, 0.48], low);
    var skyBase = (styleOf("rect", "sky").fill || [0.85, 0.9, 0.95]).slice(0, 3);
    var seaBase = (styleOf("rect", "sea").fill || [0.3, 0.45, 0.55]).slice(0, 3);
    var flat = Math.hypot(sun[0], sun[1]) || 1;
    var toward = Math.max(0, (-Math.cos(facing) * sun[0] - Math.sin(facing) * sun[1]) / flat);
    var sky = mix3([0.05, 0.07, 0.15], mix3(skyBase, [0.93, 0.66, 0.5], 0.55 * (1 - smooth(0, 15, deg))), day);
    var sea = mix3(mix3(scale3(seaBase, 0.25), seaBase, day), sky, 0.25 * low * day);
    return {
      deg: deg,
      night: 1 - 0.85 * day,
      lamps: [],
      sun: sun,
      amb: mix3([0.2, 0.23, 0.34], [0.55, 0.56, 0.6], day),
      sunCol: scale3(warm, 0.7 * up),
      lines: mix3([0.45, 0.48, 0.6], [1, 1, 1], day),
      sea: sea,
      glint: scale3(warm, 0.6 * Math.pow(toward, 3) * up * (1 - smooth(10, 50, deg))),
      sky: "rgb(" + sky.map(function (v) { return Math.round(v * 255); }).join(", ") + ")",
      skyRgb: sky,
    };
  }

  /** The depths along the view of a ship's frame, heeled, turned and placed: [near, far]. */
  function spanOf(skeleton, facing, heel, turn, at) {
    var c = Math.cos(heel || 0), s = Math.sin(heel || 0), ct = Math.cos(turn || 0), st = Math.sin(turn || 0);
    var d = [-Math.cos(facing), -Math.sin(facing)];
    var near = Infinity, far = -Infinity;
    (skeleton.frame || []).forEach(function (p) {
      var y = p[1] * c + p[2] * s;
      var x = p[0] * ct - y * st + at[0], yy = p[0] * st + y * ct + at[1];
      var z = x * d[0] + yy * d[1];
      if (z < near) near = z;
      if (z > far) far = z;
    });
    return [near, far];
  }

  /** The orbit's camera about the ship (`skeleton` at `heel`): the middle of her frame (`at`); the
   *  eye at the view's bearing `facing`, `o.tilt` above the water (radians; kept between the eye's
   *  least height, ORBIT_LOW_M, and ORBIT_ABOVE of her height above her trucks, and no steeper
   *  than ORBIT_STEEPEST), `o.zoom` times the distance at which she fills the view at any bearing
   *  (kept within ORBIT_ZOOM) from her middle; the view's axes, F to her, R to the right and U up;
   *  and the near and far planes in metres from the eye (`clip`), the far beyond `reach`, the
   *  farthest of anything else drawn from her middle. */
  function orbitOf(skeleton, facing, heel, o, reach) {
    var c = Math.cos(heel || 0), s = Math.sin(heel || 0), pts = [];
    var lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
    (skeleton.frame || []).forEach(function (p) {
      var q = heeled(p, c, s, 0);
      pts.push(q);
      for (var i = 0; i < 3; i++) {
        lo[i] = Math.min(lo[i], q[i]);
        hi[i] = Math.max(hi[i], q[i]);
      }
    });
    if (!pts.length) return null;
    var at = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, Math.max((lo[2] + hi[2]) / 2, 0)];
    var span = [hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]], radius = Math.sqrt(dot(span, span)) / 2;
    var zoom = Math.min(ORBIT_ZOOM[1], Math.max(ORBIT_ZOOM[0], o.zoom || 1));
    var dist = (zoom * radius) / Math.sin(ORBIT_FOV / 2);
    function angle(h) {
      return Math.asin(Math.min(1, Math.max(-1, (h - at[2]) / dist)));
    }
    var least = angle(ORBIT_LOW_M), most = Math.max(least, Math.min(ORBIT_STEEPEST, angle(hi[2] + ORBIT_ABOVE * Math.max(hi[2], 1))));
    var tilt = Math.min(most, Math.max(least, o.tilt || 0));
    var back = [Math.cos(facing) * Math.cos(tilt), Math.sin(facing) * Math.cos(tilt), Math.sin(tilt)];
    var eye = [at[0] + dist * back[0], at[1] + dist * back[1], at[2] + dist * back[2]];
    var F = scale3(back, -1), R = [Math.sin(facing), -Math.cos(facing), 0];
    var U = [F[1] * R[2] - F[2] * R[1], F[2] * R[0] - F[0] * R[2], F[0] * R[1] - F[1] * R[0]];
    // the near plane: ORBIT_NEAR_PART of the way to her nearest point, and never nearer the eye
    // than ORBIT_NEAR_M, so that a close view keeps what is close and a far one its depth's steps
    var nearest = Infinity;
    pts.forEach(function (q) {
      nearest = Math.min(nearest, dot([q[0] - eye[0], q[1] - eye[1], q[2] - eye[2]], F));
    });
    var near = Math.max(ORBIT_NEAR_M, ORBIT_NEAR_PART * nearest);
    return { at: at, dist: dist, tilt: tilt, zoom: zoom, eye: eye, F: F, R: R, U: U, clip: [near, dist + Math.max(radius, reach) + 10] };
  }

  /** The ship drawn through WebGL on `canvas` (its drawing buffer as sized, `opts.pxRatio` of
   *  its pixels to a CSS pixel), from `skeleton`, at `facing` and `heel`. Returns {bounds, box,
   *  near, far, mesh, ms: {mesh, upload, draw}} for the SVG backdrop and the measures, or null
   *  where the browser gives no WebGL2. `opts.mesh` reuses a mesh built for this skeleton (a turn
   *  of the view rebuilds nothing).
   *
   *  The scene's sketch (the pilot's fifth measure): `opts.others`, other ships
   *  ([{skeleton, mesh, heel, heading, at}]: `heading` hers less this ship's, radians; `at` her
   *  place in metres, in this ship's own axes, x ahead and y to starboard), drawn in the same
   *  depth buffer; and `opts.eye`, the eye's distance from this ship's middle for a view in
   *  perspective (0: none, the game's view). The view box stays this ship's.
   *
   *  The light experiment: `opts.light`, the sun along a unit vector in this ship's own axes (z
   *  up), shades the faces and draws the sea's band; the result's `light` gives the sky's colour
   *  for the SVG behind. Never in the measures' modes. With it, `opts.lanterns` (the game's words
   *  for her lights) hangs her lanterns, lit.
   *
   *  The scene experiment: with `opts.eye` the sea is drawn across the whole view; `opts.haze`, the
   *  metres in which the air takes 63% of a thing's colour toward the sky's, hazes what lies
   *  beyond her middle.
   *
   *  The coast experiment: `opts.coast` ({data, here: {lat, lon}, heading}: a heightmap, her place
   *  and her heading) lays the land at its place from hers, every point sunk by the earth's curve
   *  less the refraction; its mesh is kept on `opts.coast.mesh`.
   *
   *  The orbit: `opts.orbit` ({tilt, zoom}, as `orbitOf` takes them) draws all in perspective from
   *  a free eye about her, `opts.eye` aside, the sea a plane to the horizon, its waves' slopes
   *  spread by `opts.wind` (the wind's mean speed, m/s); the result's `orbit` gives the tilt and
   *  the zoom as kept within their limits.
   *
   *  The flashes: `opts.flashes` ([{at, radius, strength}]: the muzzle's flash in her own axes as
   *  upright, its radius in metres, and its strength, 1 for 6 lb of powder at its first instant)
   *  light her as her lanterns do and glow; the strongest MAX_FLASHES are drawn. */
  function render(canvas, skeleton, facing, heel, opts) {
    opts = opts || {};
    var t0 = now();
    var mesh = opts.mesh || meshOf(skeleton, opts);
    var t1 = now();
    var c = contextOf(canvas, opts);
    if (!c) return null;
    if (c.mesh && c.mesh !== mesh) {
      release(c.mesh.__parts);
      c.mesh.__parts = null;
    }
    c.mesh = mesh;
    var ships = [{ parts: uploaded(c, mesh), heel: heel, turn: 0, at: [0, 0, 0] }];
    var bv = boundsOf(skeleton, facing, heel);
    var near = bv.near, far = bv.far;
    var others = (opts.others || []).map(function (o) {
      return (o.mesh = o.mesh || meshOf(o.skeleton, opts));
    });
    var cm = opts.coast && opts.coast.here ? (opts.coast.mesh = opts.coast.mesh || coastMeshOf(opts.coast.data)) : null;
    if (cm) others.push(cm);
    (c.others || []).forEach(function (m) {
      if (others.indexOf(m) < 0 && m !== mesh) {
        release(m.__parts);
        m.__parts = null;
      }
    });
    c.others = others;
    (opts.others || []).forEach(function (o) {
      var at = [o.at[0], o.at[1], 0];
      ships.push({ parts: uploaded(c, o.mesh), heel: o.heel || 0, turn: o.heading || 0, at: at });
      var sp = spanOf(o.skeleton, facing, o.heel, o.heading, at);
      near = Math.min(near, sp[0] - 1);
      far = Math.max(far, sp[1] + 1);
    });
    var curve = 0;
    if (cm) {
      var place = coastPlace(cm, opts.coast.here, opts.coast.heading || 0);
      ships.push({ parts: uploaded(c, cm), heel: 0, turn: place.turn, at: place.at });
      var csp = spanOf({ frame: cm.frame }, facing, 0, place.turn, place.at);
      near = Math.min(near, csp[0] - 1);
      far = Math.max(far, csp[1] + 1);
      curve = (1 - REFRACTION) / (2 * EARTH_R_M);
    }
    // the smoke's puffs (experiment (b)), taken into the depth's span and the orbit's reach
    var puffs = opts.smoke && !opts.mode ? smokeOf(opts.smoke.rounds, opts.smoke.t, heel, opts.smoke.drift || [0, 0, 0]) : [];
    var along = [-Math.cos(facing), -Math.sin(facing), 0], reach = Math.max(Math.abs(near), Math.abs(far));
    puffs.forEach(function (p) {
      var d = p[0] * along[0] + p[1] * along[1];
      near = Math.min(near, d - p[3] - 1);
      far = Math.max(far, d + p[3] + 1);
      reach = Math.max(reach, Math.sqrt(p[0] * p[0] + p[1] * p[1] + p[2] * p[2]) + p[3]);
    });
    var orbit = opts.orbit ? orbitOf(skeleton, facing, heel, opts.orbit, reach) : null;
    if (opts.eye && !orbit) near = Math.max(near, 1 - opts.eye);
    var t2 = now();
    var box = viewBox(bv.bounds);
    var light = opts.light && !opts.mode ? lightOf(opts.light, facing) : null;
    if (light && opts.lanterns) light.lamps = lanternsOf(skeleton, opts.lanterns);
    var hc = Math.cos(heel || 0), hs = Math.sin(heel || 0);
    var flashes = opts.mode ? [] : (opts.flashes || [])
      .slice()
      .sort(function (a, b) { return b.strength - a.strength; })
      .slice(0, MAX_FLASHES)
      .map(function (f) { return { at: heeled(f.at, hc, hs, 0), radius: f.radius, strength: FLASH_K * f.strength }; });
    var plain = function (cls, dflt) { return (styleOf("rect", cls).fill || dflt).slice(0, 3); };
    var sea = opts.mode ? null : light ? { colour: light.sea, glint: light.glint } : opts.eye || orbit ? { colour: plain("sea", [0.3, 0.45, 0.55]), glint: [0, 0, 0] } : null;
    if (sea && orbit) {
      sea.sky = light ? light.skyRgb : plain("sky", [0.85, 0.9, 0.95]);
      sea.slope2 = SLOPE2[0] + SLOPE2[1] * Math.max(opts.wind || 0, 0);
    }
    var haze = opts.haze && !opts.mode ? { colour: light ? light.skyRgb : plain("sky", [0.85, 0.9, 0.95]), metres: opts.haze } : null;
    var smoke = puffs.length ? packed(puffs, orbit ? orbit.F : along) : null;
    if (smoke) smoke.colour = (styleOf("polygon", "effect plume").fill || [0.86, 0.85, 0.82]).slice(0, 3);
    draw(c, ships, { facing: facing, box: box, span: [near, far], mode: opts.mode || 0, pxRatio: opts.pxRatio || 1, eye: opts.eye || 0, light: light, sea: sea, haze: haze, curve: curve, orbit: orbit, flashes: flashes, smoke: smoke });
    if (opts.finish) c.gl.finish();
    var t3 = now();
    return { bounds: bv.bounds, box: box, near: near, far: far, mesh: mesh, light: light, orbit: orbit ? { tilt: orbit.tilt, zoom: orbit.zoom } : null, ms: { mesh: t1 - t0, upload: t2 - t1, draw: t3 - t2 } };
  }

  /** Whether this browser gives WebGL2. */
  function available() {
    try {
      var c = document.createElement("canvas");
      return !!c.getContext("webgl2");
    } catch (e) {
      return false;
    }
  }

  root.ShipGL = {
    render: render,
    meshOf: meshOf,
    boundsOf: boundsOf,
    viewBox: viewBox,
    available: available,
    styleOf: styleOf,
    coons: coons,
    earClip: earClip,
    sunAt: sunAt,
    lightOf: lightOf,
    lanternsOf: lanternsOf,
    coastMeshOf: coastMeshOf,
  };
})(window);
