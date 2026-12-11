/* shipgl.js: the ship drawn through WebGL2 (package 135, steps 1 and 1b), from the client's own
 * model, beside the SVG view behind a switch (`?view=webgl`, and there the key g, in app.js),
 * never the default; the SVG view (shipview.js) is still drawn where WebGL2 is missing or its
 * context is lost.
 *
 * What it reuses: `Projection.buildSkeleton`'s figures, in the ship's own metres, and its
 * orthographic view (her heel, then the facing), done here in the vertex shader. What it
 * replaces is the last step only: the painter's order (`project`) and the SVG elements, by
 * triangles drawn against a depth buffer.
 * - A sail of three or four edges is the Coons patch of its curved edges (GRID by GRID cells);
 *   any other outline is ear-clipped flat in its own plane. A sail cut at its mast for the
 *   painter is drawn whole, once (`piece.whole`).
 * - A sail held by her masts (`pressed`, step 1b): where a sail's belly would carry its cloth
 *   through a mast (a square sail aback; the bowsprit and jib boom alike), the cloth is stopped at
 *   the mast's face and lies against it, falling away behind it beside the mast, the rest of the
 *   belly as it was. A sail aback takes the plain canvas, its shape and light showing it aback.
 * - Her side, its wales and its bands are laid as freesail/ship/form.py lays the side: at each
 *   height straight from one station to the next (`ruledTriangles`), their normals averaged
 *   where the strips meet. Every other hull figure is ear-clipped in its own plane. A figure
 *   `project` shows from one face only (`outward`) is culled by the same test; one below the
 *   water (`sea`) is cut at the water.
 * - Spars, lines and outlines are strokes a set number of pixels wide, one instance a segment,
 *   dashed as the stylesheet dashes them.
 * - The colours, widths, opacities and dashes are the stylesheet's, read from a probe element of
 *   the class `ShipView.render` gives (`styleOf`); the view box is `ShipView.render`'s.
 * - The words under the pointer are `ShipView.render`'s titles (`wordsOf`), found through a pass
 *   that draws each figure's number (`figureAt`).
 * - The sun's light and her shadows on herself (`lightOf`, `shadowOf`), from a sun the page
 *   works out (app.js: from her reckoning, a stand-in until the engine serves the sun).
 * - Her hull's vertices are kept on the card while her hull's figures are the same objects
 *   (`meshOf`'s `prev`); a lost context is let go and made again when the browser gives it back.
 * A figure flush on another (a wale, a port on the side; an outline on its fill) is drawn a
 * little nearer (LAYER_M a step), where SVG had the painter's order put it on top.
 * Not drawn here: the guns' flashes and smoke, which stay the SVG's, under the canvas.
 */
(function (root) {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var GRID = 8; // a sail's Coons patch, GRID by GRID cells
  // a spar as a round thing for the sun's shadows: a mast's, the bowsprit's and the jib boom's
  // radius a share of the whole run of its stick (SPAR_RADIUS: an inch across for each yard of
  // it), every other spar's of its own length (ROD_RADIUS: three-quarters of an inch a yard);
  // judgement, the ship files giving no spar's diameter. Drawn over its own stroke a share of a
  // layer nearer (ROD_NUDGE), lit round across its width
  var SPAR_RADIUS = 1 / 72, ROD_RADIUS = 1 / 96, ROD_NUDGE = 0.1;
  var MAST_RUNS = { mast: 1, topmast: 1, topgallant_mast: 1, royal_mast: 1, bowsprit: 1, jib_boom: 1 };
  // a sail held by her masts (`pressed`, step 1b; the pilot's `opts.aback`), a mast's radius
  // SPAR_RADIUS of its whole run (the bowsprit and jib boom alike): how near a mast's way must lie
  // to a sail's surface for the sail's belly to carry its cloth through it (the sine of the angle
  // between them, 30 degrees); how far before a sail's corners a mast must lie, in its belly's
  // pocket, to hold it (m: the mast a sail's luff is laced to, or its tack or head made fast at,
  // lies within a hundredth of a metre of them; a mast before a square sail 0.13 m or more); how
  // far the cloth may lie behind a mast's face for each metre it lies beside the mast, past its
  // radius; how many times the cloth pressed is looked at again for the masts it meets; how far a
  // column of the cloth may be moved to run down a mast's place (a share of a cell). The pilot's,
  // as the owner played it
  var ABACK_ALONG = 0.5, ABACK_CLEAR = 0.05, ABACK_DRAPE = 0.5, ABACK_PASSES = 3, ABACK_SHIFT = 0.45;
  // how far the pilot's press may leave its cloth within a mast's round and be kept (m, step 1b)
  var ABACK_WITHIN = 0.005;
  var LAYER_M = 0.03; // metres nearer for each layer of a figure flush on another
  var HULL_LAYER = { wale: 1, band: 1, light: 2, port: 2, lid: 2, hole: 3 };
  var OUTLINE_LAYER = 0.5; // an outline over its own fill
  var SPAR_LAYER = 1; // a spar over the edge of the sail bent to it
  var FLAG_LAYER = 0.2; // a flag's parts lie in one plane, each laid over the last in its drawing's order
  // how a face takes the light: SOLID shown from its outward side only (the hull's); TWO_SIDED
  // from either (a deck, a strip of the side); CLOTH a sail or a flag, lit through from behind by
  // TRANSMIT of the sun; LINE an outline, a spar or a line, dimmed with the sky and never shaded
  var SOLID = 0, TWO_SIDED = 1, CLOTH = 2, LINE = 3;
  var TRANSMIT = 0.6;
  // her shadows (judgement): a map of SHADOW_PX by SHADOW_PX depths seen from the sun, a square
  // about her frame as the sun sees it with SHADOW_MARGIN_M to spare; a point takes the sun by the
  // share of a square of nine samples, SHADOW_SOFT_M apart about it, that no nearer face stops,
  // the point first lifted SHADOW_LIFT texels off its face toward the sun
  var SHADOW_PX = 2048, SHADOW_MARGIN_M = 2, SHADOW_SOFT_M = 0.05, SHADOW_LIFT = 1.5;
  var SHADOW_UNIT = 1; // the texture unit the map is read from
  // a stroke's six corners, as two triangles: which end (0 at a, 1 at b) and which side
  var CORNERS = [0, -1, 0, 1, 1, 1, 0, -1, 1, 1, 1, -1];

  function P() {
    return root.Projection;
  }

  // -- the stylesheet's colours, widths and dashes --------------------------------------------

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
   *  stroke ([r, g, b, a] or null), its stroke's width in pixels, its opacity, and its dash
   *  ([on, off] in pixels, or null). */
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
    var dash = String(cs.strokeDasharray || "none")
      .split(/[\s,]+/)
      .map(parseFloat)
      .filter(function (n) {
        return n >= 0;
      });
    var s = {
      fill: parseColour(cs.fill),
      stroke: parseColour(cs.stroke),
      width: parseFloat(cs.strokeWidth) || 0,
      opacity: cs.opacity === "" ? 1 : parseFloat(cs.opacity),
      // a pattern of an odd count is said twice over, as SVG reads it; only its first pair is drawn
      dash: dash.length && dash[0] > 0 ? [dash[0], dash.length > 1 ? dash[1] : dash[0]] : null,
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

  // `ShipView.render`'s titles, word for word (a test holds the two together, figure by figure)
  var HULL_WORDS = { gallery: "quarter gallery", light: "stern light" };

  /** The words `ShipView.render` gives a figure in its title: what the pointer says over it. */
  function wordsOf(f) {
    if (f.kind === "hull") {
      var what = HULL_WORDS[f.part] || f.part;
      if (f.part === "head" && f.cls && f.cls.indexOf("strip") < 0) what = "the " + f.cls + " on the head";
      if (f.part === "wale" && f.cls && f.cls.indexOf("channel") >= 0) what = "channel wale";
      if (f.part === "transom" && f.cls && f.cls.indexOf("tuck") >= 0) what = "tuck";
      if (f.words) return f.words + (f.under ? ", below the water" : "");
      return "hull " + what + (f.side ? " (" + f.side + " side)" : "") + (f.under ? ", below the water" : "");
    }
    if (f.kind === "boat") return f.words || "a boat in tow";
    if (f.kind === "gun") return f.words || f.id;
    if (f.kind === "flag") return f.words || "a flag";
    if (f.kind === "spar") {
      var hoist = f.hoist === 0 ? ", lowered" : f.hoist > 0 && f.hoist < 1 ? ", hoisting or settling" : "";
      var deg = f.brace != null ? Math.round((Math.abs(f.brace) * 180) / Math.PI) : null;
      var braced = deg === null ? "" : deg === 0 ? ", square" : ", braced " + deg + "° from square";
      return f.id.replace(/\./g, " ") + " (" + f.cls.replace(/_/g, " ") + ", " + f.state.replace(/_/g, " ") + hoist + braced + ")";
    }
    if (f.kind === "sail") {
      var words = f.state.replace(/_/g, " ");
      if (f.reefs) words += ", " + f.reefs + (f.reefs > 1 ? " reefs" : " reef");
      if (f.backed) words += ", aback";
      return f.id.replace(/\./g, " ") + " (" + words + ")";
    }
    if (f.kind === "line") return f.id.replace(/\./g, " ") + " (" + f.state + ")";
    return "";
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

  // -- her side from her stations ------------------------------------------------------------

  /** A strip of her side, a wale or a band on it, laid as form.py lays the side: at each height
   *  straight from the station abaft to the station before. Its outline (her stations' points,
   *  the low line's, or the band's ends, which follow the side through every height those
   *  stations have a point at) is cut at every height a point of it stands at; between two such
   *  heights each piece is a trapezium whose corners lie on the outline at those heights, laid
   *  as two triangles. {pts, tris}, or null where the outline seen square from abeam is not a
   *  plain one (a strip carried round the quarter to the middle line), for the ear-clip. */
  function ruledTriangles(pts) {
    var n = pts.length;
    if (n > 3 && Math.abs(pts[0][0] - pts[n - 1][0]) + Math.abs(pts[0][1] - pts[n - 1][1]) + Math.abs(pts[0][2] - pts[n - 1][2]) < 1e-9) n -= 1;
    if (n < 3) return null;
    var flat = [];
    for (var i = 0; i < n; i++) flat.push([pts[i][0], pts[i][2]]);
    if (!simple(flat)) return null;
    var levels = flat
      .map(function (p) {
        return p[1];
      })
      .sort(function (a, b) {
        return a - b;
      })
      .filter(function (z, k, all) {
        return k === 0 || z - all[k - 1] > 1e-6;
      });
    var out = [], tris = [], kept = {};
    // the outline's edge `e` at height level `k`, once
    function at(e, k) {
      var key = e + ":" + k;
      if (kept[key] !== undefined) return kept[key];
      var a = pts[e], b = pts[(e + 1) % n], z = levels[k];
      var t = Math.abs(b[2] - a[2]) > 1e-12 ? (z - a[2]) / (b[2] - a[2]) : 0;
      t = Math.max(0, Math.min(1, t));
      out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]);
      kept[key] = out.length - 1;
      return kept[key];
    }
    function area(i, j, k) {
      var u = sub(out[j], out[i]), w = sub(out[k], out[i]), c = cross(u, w);
      return dot(c, c);
    }
    for (var k = 0; k + 1 < levels.length; k++) {
      var zm = (levels[k] + levels[k + 1]) / 2, crossing = [];
      for (var e = 0; e < n; e++) {
        var za = flat[e][1], zb = flat[(e + 1) % n][1];
        if ((za - zm) * (zb - zm) >= 0) continue;
        var xa = flat[e][0], xb = flat[(e + 1) % n][0];
        crossing.push({ e: e, x: xa + ((xb - xa) * (zm - za)) / (zb - za) });
      }
      crossing.sort(function (p, q) {
        return p.x - q.x;
      });
      for (var c = 0; c + 1 < crossing.length; c += 2) {
        var a0 = at(crossing[c].e, k), b0 = at(crossing[c + 1].e, k);
        var a1 = at(crossing[c].e, k + 1), b1 = at(crossing[c + 1].e, k + 1);
        if (area(a0, b0, b1) > 1e-16) tris.push([a0, b0, b1]);
        if (area(a0, b1, a1) > 1e-16) tris.push([a0, b1, a1]);
      }
    }
    return tris.length ? { pts: out, tris: tris } : null;
  }

  // a figure laid by `ruledTriangles`: her side's strips, and the wales and bands on them
  function ruled(f) {
    return f.kind === "hull" && (f.part === "side" || f.part === "wale" || f.part === "band") && (f.cls || "").indexOf("strip") >= 0;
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

  // the ruled triangles of a figure's points, kept while its points are
  var ruledKept = typeof WeakMap === "function" ? new WeakMap() : null;
  function ruledOf(pts) {
    var got = ruledKept && ruledKept.get(pts);
    if (got === undefined) {
      got = ruledTriangles(pts);
      if (ruledKept) ruledKept.set(pts, got);
    }
    return got;
  }

  // A fill vertex: position (3), colour (4), outward (3), flags (4: upright, cut at the water,
  // layer, figure's number), its face's normal (3) and how it takes the light (1). A stroke's
  // segment, one instance: its ends a (3) and b (3), its width in pixels (1), colour (4), outward
  // (3), each end upright (2), cut at the water (1), layer (1), figure's number (1), and its dash
  // (3: on and off in pixels, none at 0, and how far along its figure it starts, in metres). A
  // spar as a round thing: its stroke's instance and its radius in metres (1).
  var FILL_FLOATS = 18, SEG_FLOATS = 22, ROD_FLOATS = 23;
  var FILL_LAYOUT = [["aPos", 3], ["aCol", 4], ["aOut", 3], ["aFlags", 4], ["aNrm", 3], ["aHow", 1]];
  var SEG_LAYOUT = [["aA", 3], ["aB", 3], ["aWidth", 1], ["aCol", 4], ["aOut", 3], ["aUp", 2], ["aSea", 1], ["aLayer", 1], ["aNum", 1], ["aDash", 3]];
  var ROD_LAYOUT = SEG_LAYOUT.concat([["aRad", 1]]);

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

  /** Her masts, bowsprit and jib boom as the sails meet them (`pressed`): each piece's foot, its
   *  way (a unit), its length, its radius (SPAR_RADIUS, by its whole run on the stick) and its
   *  box. */
  function sparStops(skeleton) {
    var runs = {}, out = [];
    function len(f) {
      var d = sub(f.pts[1], f.pts[0]);
      return Math.sqrt(dot(d, d));
    }
    skeleton.figures.forEach(function (f) {
      if (f.kind !== "spar" || !f.pts || f.pts.length < 2 || !MAST_RUNS[f.cls]) return;
      var k = String(f.id).split(".")[0] + "|" + f.cls;
      runs[k] = (runs[k] || 0) + len(f);
    });
    skeleton.figures.forEach(function (f) {
      if (f.kind !== "spar" || !f.pts || f.pts.length < 2 || !MAST_RUNS[f.cls]) return;
      var l = len(f);
      if (!(l > 1e-6)) return;
      var d = sub(f.pts[1], f.pts[0]);
      var run = runs[String(f.id).split(".")[0] + "|" + f.cls];
      var a = f.pts[0], z = f.pts[1];
      var lo = [Math.min(a[0], z[0]), Math.min(a[1], z[1]), Math.min(a[2], z[2])];
      var hi = [Math.max(a[0], z[0]), Math.max(a[1], z[1]), Math.max(a[2], z[2])];
      out.push({ a: a, d: [d[0] / l, d[1] / l, d[2] / l], len: l, r: run * SPAR_RADIUS, lo: lo, hi: hi });
    });
    return out;
  }

  /** Each spar figure's radius in metres by its number in `skeleton.figures` (V-g22): a mast's,
   *  the bowsprit's and the jib boom's by their stick's whole run of their class (`sparStops`'s
   *  rule), every other spar's by the run of its own pieces (ROD_RADIUS). */
  function sparRadii(skeleton) {
    var runs = {}, out = {};
    function key(f) {
      return MAST_RUNS[f.cls] ? String(f.id).split(".")[0] + "|" + f.cls : "=" + f.id;
    }
    function len(f) {
      var d = sub(f.pts[1], f.pts[0]);
      return Math.sqrt(dot(d, d));
    }
    skeleton.figures.forEach(function (f) {
      if (f.kind !== "spar" || !f.pts || f.pts.length < 2) return;
      runs[key(f)] = (runs[key(f)] || 0) + len(f);
    });
    skeleton.figures.forEach(function (f, i) {
      if (f.kind !== "spar" || !f.pts || f.pts.length < 2) return;
      out[i] = runs[key(f)] * (MAST_RUNS[f.cls] ? SPAR_RADIUS : ROD_RADIUS);
    });
    return out;
  }

  /** A sail's patch (its grid `g`, GRID by GRID cells, of its path) held by her masts, in place:
   *  true if any point moved. Its belly at a point is the way from the surface of its corners (the
   *  bilinear patch through them: its straight edges, no belly) to the point.
   *  - A mast (`sparStops`: the bowsprit and jib boom alike) holds the cloth where the belly has
   *    carried the cloth across it. Either its axis passes through the drawn cloth more than its
   *    radius within the sail's outline, or it stands in the belly's pocket: a point's belly, two
   *    cells or more from the sail's corners, passes within its radius of the axis where the axis
   *    lies before the corners' surface by ABACK_CLEAR or more (the lower mast rising into a
   *    topsail's belly through its foot). It lies along the sail (its way within ABACK_ALONG of
   *    the corners' surface), not through it: one that runs through a sail's corners themselves
   *    (the jib boom through a sprit topsail) is where the rig is laid, not where the belly
   *    carries the cloth, and is left. The mast a sail is laced or made fast to lies at its edges
   *    and in its corners' surface, and holds nothing.
   *  - The cloth is held on the side of the mast its head lies, on its yard (the patch's first
   *    edge's middle, square to the mast; aback, the side its belly comes from, which is taken
   *    where the head lies on the mast's axis). In the sail's own frame (the corners' surface's
   *    normal turned to that side, and across it), at each point's own place on that surface:
   *    no nearer the mast's axis, level with the point, than its radius, and beside the mast no
   *    farther behind that than ABACK_DRAPE of its distance across the sail from the mast past
   *    its radius. Cloth behind that is brought forward to it along the normal; the rest is as it
   *    was; the straight edges (its head on the yard) stay where they are. So a yard braced round
   *    holds its cloth as one square does, and the cloth lies against the mast's face even where
   *    her mast rakes before the corners of a sail hung plumb (a course's foot, aback or
   *    drawing).
   *  - Before anything is pressed, a column of the cloth is run down each holding mast's place
   *    (`runDown`), so that a point lies on it to be held where a yard braced round has carried
   *    the mast's place off the middle column.
   *  - Cloth so pressed may meet another mast (the lower masthead below a topsail's topmast); up
   *    to ABACK_PASSES times, the masts the pressed cloth now crosses hold it too.
   *  So far the pilot's press, as it stood (`opts.aback`): it is tried first, and kept where it
   *  holds the cloth (`pressedShort`). Where it leaves a holding mast through the cloth or the
   *  cloth within a mast, the press is laid again widened (`wide`, step 1b): a lateen's yard,
   *  whose mast crosses the sail from its yard to its clew at the mast's foot, and a mast raked
   *  across the corners of a sail hung plumb (the hermaphrodite brig's fore mast, before her
   *  course's foot by 1.45 m). Widened, a mast's place crossing more than a cell's breadth of the
   *  columns is run down row by row (`runDown`); each point is held square to the mast (`hold`);
   *  and where a holding mast's axis still passes through a cell, the cell's points are held at
   *  its face (`clear`). */
  function pressed(g, path, stops, S) {
    var kept = g.map(function (row) {
      return row.map(function (p) {
        return p.slice();
      });
    });
    var got = pressedBy(g, path, stops, S, false);
    if (!got.moved || !pressedShort(g, path, got.holds)) return got.moved;
    for (var i = 0; i <= GRID; i++) {
      for (var j = 0; j <= GRID; j++) g[i][j] = kept[i][j];
    }
    return pressedBy(g, path, stops, S, true).moved;
  }

  /** Whether a press (`pressedBy`'s holds: each mast that held the cloth, and its side) left a
   *  holding mast's axis through the cloth more than its radius within its outline, or a point
   *  within the outline nearer the axis, along the mast's stretch, than its radius less
   *  ABACK_WITHIN. */
  function pressedShort(g, path, holds) {
    var edge = rim(g, edgesOf(path).length);
    for (var h = 0; h < holds.length; h++) {
      var st = holds[h][0], a, b, w;
      for (a = 0; a < GRID; a++) {
        for (b = 0; b < GRID; b++) {
          var cells = [[g[a][b], g[a + 1][b], g[a + 1][b + 1]], [g[a][b], g[a + 1][b + 1], g[a][b + 1]]];
          for (w = 0; w < 2; w++) {
            var at = segmentHit(st.a, st.d, st.len, cells[w][0], cells[w][1], cells[w][2]);
            if (at && edgeDistance(at, edge) > st.r) return true;
          }
        }
      }
      for (a = 1; a < GRID; a++) {
        for (b = 1; b < GRID; b++) {
          var q = sub(g[a][b], st.a), t = dot(q, st.d);
          if (t < 0 || t > st.len) continue;
          var off = [q[0] - t * st.d[0], q[1] - t * st.d[1], q[2] - t * st.d[2]];
          if (Math.sqrt(dot(off, off)) < st.r - ABACK_WITHIN) return true;
        }
      }
    }
    return false;
  }

  /** The press (`pressed`): the pilot's (`wide` false) or widened (step 1b). {moved, holds}:
   *  whether any point moved, and each mast that held the cloth with the side it kept. */
  function pressedBy(g, path, stops, S, wide) {
    var es = edgesOf(path), edges = es.length;
    var P0 = es[0][0], P1 = es[1][0], P2 = es[2][0], P3 = edges === 4 ? es[3][0] : P0;
    var c = [], lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
    var i, j, k, n, pass;
    for (i = 0; i <= GRID; i++) {
      c.push([]);
      for (j = 0; j <= GRID; j++) {
        var u = i / GRID, v = j / GRID, q = [0, 0, 0];
        for (k = 0; k < 3; k++) {
          q[k] = (1 - u) * (1 - v) * P0[k] + u * (1 - v) * P1[k] + u * v * P2[k] + (1 - u) * v * P3[k];
          lo[k] = Math.min(lo[k], q[k], g[i][j][k]);
          hi[k] = Math.max(hi[k], q[k], g[i][j][k]);
        }
        c[i].push(q);
      }
    }
    var plane = newell([P0, P1, P2, P3]), pn = Math.sqrt(dot(plane, plane));
    var near = [];
    for (n = 0; n < stops.length; n++) {
      var sp = stops[n], b = sp.lo, e = sp.hi;
      if (b[0] > hi[0] + sp.r || b[1] > hi[1] + sp.r || b[2] > hi[2] + sp.r || e[0] < lo[0] - sp.r || e[1] < lo[1] - sp.r || e[2] < lo[2] - sp.r) continue;
      if (Math.abs(dot(sp.d, plane)) / pn > ABACK_ALONG) continue; // through the sail, not along it
      near.push(sp);
    }
    if (!near.length) return { moved: false, holds: [] }; // one shape (nudge 215, item 5)
    // the belly's way at a point, square to the mast, added into `way`
    function bellyInto(way, sp, i0, j0) {
      var D = sub(g[i0][j0], c[i0][j0]), Dd = dot(D, sp.d);
      for (var x = 0; x < 3; x++) way[x] += D[x] - Dd * sp.d[x];
    }
    // where the belly has carried the cloth across a mast: the side of it the cloth must keep, or
    // null
    function across(sp) {
      var ring = rim(g, edges), way = [0, 0, 0], found = false, a, bb, x;
      for (a = 0; a < GRID; a++) {
        for (bb = 0; bb < GRID; bb++) {
          var tris = [[[a, bb], [a + 1, bb], [a + 1, bb + 1]], [[a, bb], [a + 1, bb + 1], [a, bb + 1]]];
          for (var w = 0; w < 2; w++) {
            var T = tris[w];
            var at = segmentHit(sp.a, sp.d, sp.len, g[T[0][0]][T[0][1]], g[T[1][0]][T[1][1]], g[T[2][0]][T[2][1]]);
            if (!at || edgeDistance(at, ring) <= sp.r) continue;
            for (x = 0; x < 3; x++) bellyInto(way, sp, T[x][0], T[x][1]);
            found = true;
          }
        }
      }
      for (a = 0; a <= GRID; a++) {
        for (bb = 0; bb <= GRID; bb++) {
          if ((a < 2 || a > GRID - 2) && (bb < 2 || bb > GRID - 2)) continue; // near a corner
          var p = g[a][bb], t = dot(sub(p, sp.a), sp.d);
          if (t < 0 || t > sp.len) continue; // the mast's own stretch
          var D = sub(p, c[a][bb]), ca = sub(c[a][bb], sp.a), Dd = dot(D, sp.d), cd = dot(ca, sp.d);
          var Dp = [D[0] - Dd * sp.d[0], D[1] - Dd * sp.d[1], D[2] - Dd * sp.d[2]];
          var cp = [ca[0] - cd * sp.d[0], ca[1] - cd * sp.d[1], ca[2] - cd * sp.d[2]];
          var m = Math.sqrt(dot(Dp, Dp));
          if (!(m > 1e-6)) continue;
          var ahead = -dot(cp, Dp) / m; // how far before the corners' surface the axis lies
          if (ahead < ABACK_CLEAR || ahead >= m) continue;
          var y0 = cp[0] + Dp[0] * ahead / m, y1 = cp[1] + Dp[1] * ahead / m, y2 = cp[2] + Dp[2] * ahead / m;
          if (y0 * y0 + y1 * y1 + y2 * y2 >= sp.r * sp.r) continue;
          bellyInto(way, sp, a, bb);
          found = true;
        }
      }
      if (!found) return null;
      // the side of the mast its head lies, on its yard; the belly's, reversed, where the head
      // lies on the mast's axis
      var hd = sub(g[GRID / 2][0], sp.a), hdd = dot(hd, sp.d);
      var hp = [hd[0] - hdd * sp.d[0], hd[1] - hdd * sp.d[1], hd[2] - hdd * sp.d[2]];
      var hm = Math.sqrt(dot(hp, hp)), mm = Math.sqrt(dot(way, way));
      if (hm > 1e-3) return [hp[0] / hm, hp[1] / hm, hp[2] / hm];
      return mm > 1e-9 ? [-way[0] / mm, -way[1] / mm, -way[2] / mm] : null;
    }
    // a column of the cloth run down a mast's place across the sail, before anything is pressed:
    // a yard braced round, its slings before the mast, has the mast's place off its middle column,
    // between two columns of points, where no point lies on it to be held. The column nearest the
    // mast's place along its stretch is drawn anew at it, row by row (at the corners' surface's
    // point nearest the axis, square to it), within ABACK_SHIFT of a cell of its own place; a
    // column on it already (a yard square) is left, and a column is moved for one mast only.
    // Widened (step 1b), a mast whose place crosses more than a cell's breadth of the columns
    // along its stretch (a lateen's, from its slings on the yard to its clew at the mast's foot)
    // has it run down row by row instead: in each row of its stretch the point nearest its place is drawn
    // anew at it, within ABACK_SHIFT of a cell, a point moved for one mast only
    var claimed = [], claimedAt = {};
    function runDown(sp) {
      var us = [], sum = 0, cnt = 0, lo = Infinity, hi = -Infinity, rows = [], j2, x;
      for (j2 = 0; j2 <= GRID; j2++) {
        var v2 = j2 / GRID, A = [0, 0, 0], AB = [0, 0, 0];
        for (x = 0; x < 3; x++) {
          A[x] = (1 - v2) * P0[x] + v2 * P3[x];
          AB[x] = (1 - v2) * P1[x] + v2 * P2[x] - A[x];
        }
        var Aa = sub(A, sp.a), Ad = dot(Aa, sp.d), Bd = dot(AB, sp.d);
        var Ap = [Aa[0] - Ad * sp.d[0], Aa[1] - Ad * sp.d[1], Aa[2] - Ad * sp.d[2]];
        var Bp = [AB[0] - Bd * sp.d[0], AB[1] - Bd * sp.d[1], AB[2] - Bd * sp.d[2]];
        var l = dot(Bp, Bp), u2 = l > 1e-9 ? -dot(Ap, Bp) / l : 0.5;
        us.push(u2);
        var t3 = Ad + u2 * Bd;
        if (t3 >= 0 && t3 <= sp.len) {
          sum += u2;
          cnt++;
          lo = Math.min(lo, u2);
          hi = Math.max(hi, u2);
          rows.push(j2);
        }
      }
      if (!cnt) return;
      if (wide && (hi - lo) * GRID > 1) {
        rows.forEach(function (jr) {
          var ir = Math.round(us[jr] * GRID), at = ir + "," + jr;
          if (ir < 1 || ir > GRID - 1 || claimedAt[at] || claimed.indexOf(ir) >= 0) return;
          claimedAt[at] = true;
          claimed.push(-1); // a point moved (`moved`), not a column
          if (Math.abs(us[jr] - ir / GRID) < 1e-3) return;
          var ur = Math.max((ir - ABACK_SHIFT) / GRID, Math.min((ir + ABACK_SHIFT) / GRID, us[jr])), vr = jr / GRID;
          g[ir][jr] = S(ur, vr);
          for (var y = 0; y < 3; y++) {
            c[ir][jr][y] = (1 - ur) * (1 - vr) * P0[y] + ur * (1 - vr) * P1[y] + ur * vr * P2[y] + (1 - ur) * vr * P3[y];
          }
        });
        return;
      }
      var col = Math.round(sum / cnt * GRID);
      if (col < 1 || col > GRID - 1 || claimed.indexOf(col) >= 0) return;
      claimed.push(col);
      if (Math.abs(sum / cnt - col / GRID) < 1e-3) return;
      for (j2 = 0; j2 <= GRID; j2++) {
        var u3 = Math.max((col - ABACK_SHIFT) / GRID, Math.min((col + ABACK_SHIFT) / GRID, us[j2])), v3 = j2 / GRID;
        g[col][j2] = S(u3, v3);
        for (x = 0; x < 3; x++) {
          c[col][j2][x] = (1 - u3) * (1 - v3) * P0[x] + u3 * (1 - v3) * P1[x] + u3 * v3 * P2[x] + (1 - u3) * v3 * P3[x];
        }
      }
    }
    // a point of the cloth held off the mast `st` on the side `nn`: true if it moved. Square to
    // the mast: how far the point stands before its axis, the sail's normal made square to it,
    // and how far beside it, across the sail. On a mast upright to the sail's corners this is the
    // pilot's measure; on one raked to them (the brig's fore mast, before her course's foot by
    // 1.45 m) the pilot's way to the axis, square to the mast from the point far behind it, rose
    // or fell along the rake and was taken as the cloth's distance beside the mast, and the
    // course's lower cloth was left at the axis (step 1b). A point beyond the mast's stretch is
    // left, or with `ends` held off the axis at its nearer end, its straight edges and corners
    // too (a cell the stretch crosses, its points above or below it)
    function hold(i0, j0, st, nn, drape, ends) {
      var p2 = g[i0][j0], q = sub(p2, st.a), t2 = dot(q, st.d);
      if (t2 < 0 || t2 > st.len) {
        if (!ends) return false; // the mast's own stretch
        t2 = Math.max(0, Math.min(st.len, t2));
      }
      var D2 = sub(p2, c[i0][j0]);
      if (!ends && dot(D2, D2) < 1e-6) return false; // on a straight edge: its head on the yard
      var nd = dot(nn, st.d), sq = [nn[0] - nd * st.d[0], nn[1] - nd * st.d[1], nn[2] - nd * st.d[2]];
      var sl = Math.sqrt(dot(sq, sq));
      if (!(sl > 1e-6)) return false;
      sq = [sq[0] / sl, sq[1] / sl, sq[2] / sl];
      var e = cross(st.d, sq), perp = [q[0] - t2 * st.d[0], q[1] - t2 * st.d[1], q[2] - t2 * st.d[2]];
      var front = dot(perp, sq), beside = Math.abs(dot(perp, e));
      var least = st.r - drape * Math.max(0, beside - st.r);
      if (front >= least) return false;
      var k = (least - front) / sl; // along the sail's normal, as the pilot moved it
      g[i0][j0] = [p2[0] + k * nn[0], p2[1] + k * nn[1], p2[2] + k * nn[2]];
      return true;
    }
    // a triangle a holding mast's axis still passes through, more than its radius within the
    // outline (step 1b): where the mast's place crosses a cell that no point of the cloth lies on,
    // so that the cell joins cloth beside the mast on either hand of it (a lateen's near its clew,
    // its mast's place crossing two columns between the patch's last two rows). Its points are
    // held at the mast's face with no drape; true if any moved. A square sail's run-down column
    // leaves none
    function clear() {
      var still = false, edge = rim(g, edges);
      for (var h = 0; h < holds.length; h++) {
        var sh = holds[h][0], sn = holds[h][1];
        for (var a = 0; a < GRID; a++) {
          for (var b = 0; b < GRID; b++) {
            var cells = [[[a, b], [a + 1, b], [a + 1, b + 1]], [[a, b], [a + 1, b + 1], [a, b + 1]]];
            for (var w = 0; w < 2; w++) {
              var T = cells[w];
              var at = segmentHit(sh.a, sh.d, sh.len, g[T[0][0]][T[0][1]], g[T[1][0]][T[1][1]], g[T[2][0]][T[2][1]]);
              if (!at || edgeDistance(at, edge) <= sh.r) continue;
              for (var q = 0; q < 3; q++) {
                if (hold(T[q][0], T[q][1], sh, sn, 0, true)) still = true;
              }
            }
          }
        }
      }
      return still;
    }
    var moved = false, held = [], holds = [];
    for (pass = 0; pass < ABACK_PASSES; pass++) {
      var fronts = [];
      for (n = 0; n < near.length; n++) {
        if (held.indexOf(near[n]) >= 0) continue;
        var front = across(near[n]);
        if (front) fronts.push([near[n], front]);
      }
      if (!wide && !fronts.length) break;
      if (pass === 0) {
        for (n = 0; n < fronts.length; n++) runDown(fronts[n][0]);
        if (claimed.length) moved = true;
      }
      for (n = 0; n < fronts.length; n++) {
        var st = fronts[n][0], f = fronts[n][1];
        // the sail's own frame: the corners' surface's normal, turned to the side the cloth keeps
        var nn = dot(plane, f) < 0 ? [-plane[0] / pn, -plane[1] / pn, -plane[2] / pn] : [plane[0] / pn, plane[1] / pn, plane[2] / pn];
        held.push(st);
        holds.push([st, nn]);
        for (i = 0; i <= GRID; i++) {
          for (j = 0; j <= GRID; j++) {
            if (wide) {
              if (hold(i, j, st, nn, ABACK_DRAPE)) moved = true;
              continue;
            }
            var p2 = g[i][j], t2 = dot(sub(p2, st.a), st.d);
            if (t2 < 0 || t2 > st.len) continue; // the mast's own stretch
            var c2 = c[i][j], D2 = sub(p2, c2);
            if (dot(D2, D2) < 1e-6) continue; // on a straight edge: its head on the yard
            // the mast's axis level with the point: how far before the corners' surface it lies
            // (at the point's place on it), and how far across the sail from the point itself
            var al = [st.a[0] + st.d[0] * t2, st.a[1] + st.d[1] * t2, st.a[2] + st.d[2] * t2];
            var before = dot(sub(al, c2), nn), ap = sub(al, p2), off = dot(ap, nn);
            var across2 = [ap[0] - off * nn[0], ap[1] - off * nn[1], ap[2] - off * nn[2]];
            var beside = Math.sqrt(dot(across2, across2));
            var least = before + st.r - ABACK_DRAPE * Math.max(0, beside - st.r), w2 = dot(D2, nn);
            if (w2 >= least) continue;
            g[i][j] = [p2[0] + (least - w2) * nn[0], p2[1] + (least - w2) * nn[1], p2[2] + (least - w2) * nn[2]];
            moved = true;
          }
        }
      }
      if (!wide) continue;
      // cloth so pressed may meet another mast (the mizen's lower piece below the cloth cleared
      // off its upper one), held on the next pass
      var cleared = holds.length > 0 && clear();
      if (cleared) moved = true;
      if (!fronts.length && !cleared) break;
    }
    return { moved: moved, holds: holds };
  }

  // where a spar (its foot `a`, unit way `d`, length `len`) passes through a triangle: the point,
  // or null
  function segmentHit(a, d, len, A, B, C) {
    var e1 = sub(B, A), e2 = sub(C, A), pv = cross(d, e2), det = dot(e1, pv);
    if (Math.abs(det) < 1e-12) return null;
    var tv = sub(a, A), u = dot(tv, pv) / det;
    if (u < 0 || u > 1) return null;
    var qv = cross(tv, e1), w = dot(d, qv) / det;
    if (w < 0 || u + w > 1) return null;
    var t = dot(e2, qv) / det;
    return t >= 0 && t <= len ? [a[0] + d[0] * t, a[1] + d[1] * t, a[2] + d[2] * t] : null;
  }

  // a point's distance from an outline (its points in order)
  function edgeDistance(p, ring) {
    var best = Infinity;
    for (var i = 0; i + 1 < ring.length; i++) {
      var a = ring[i], ab = sub(ring[i + 1], a), l = dot(ab, ab);
      var t = l > 0 ? Math.max(0, Math.min(1, dot(sub(p, a), ab) / l)) : 0;
      var q = sub(p, [a[0] + ab[0] * t, a[1] + ab[1] * t, a[2] + ab[2] * t]);
      best = Math.min(best, Math.sqrt(dot(q, q)));
    }
    return best;
  }

  /** A patch's outline, from its grid, in its path's order (`sampled`'s): a three-edged sail's
   *  fourth edge, folded to its first corner, left out. */
  function rim(g, edges) {
    var pts = [], i, j;
    for (i = 0; i <= GRID; i++) pts.push(g[i][0]);
    for (j = 1; j <= GRID; j++) pts.push(g[GRID][j]);
    for (i = GRID - 1; i >= 0; i--) pts.push(g[i][GRID]);
    if (edges === 4) for (j = GRID - 1; j >= 0; j--) pts.push(g[0][j]);
    return pts;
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

  /** Each vertex of her ruled figures (`ruled`) given the normal of the faces about it, by
   *  family (the side, or the wales and bands on it) and side, area-weighted and turned outboard:
   *  the strips meet at her stations, and light runs on across them unbroken. */
  function ruledNormals(figs, idx) {
    var sums = {};
    function key(f, p) {
      return (f.part === "side" ? "s" : "b") + (f.side || "") + "|" + Math.round(p[0] * 1000) + "|" + Math.round(p[1] * 1000) + "|" + Math.round(p[2] * 1000);
    }
    idx.forEach(function (fi) {
      var f = figs[fi];
      if (!ruled(f) || !f.pts) return;
      var r = ruledOf(f.pts);
      if (!r) return;
      var sign = f.side === "larboard" ? -1 : 1;
      r.tris.forEach(function (t) {
        var nrm = cross(sub(r.pts[t[1]], r.pts[t[0]]), sub(r.pts[t[2]], r.pts[t[0]]));
        if (nrm[1] * sign < 0) nrm = [-nrm[0], -nrm[1], -nrm[2]];
        t.forEach(function (i) {
          var k = key(f, r.pts[i]), s = sums[k] || (sums[k] = [0, 0, 0]);
          s[0] += nrm[0];
          s[1] += nrm[1];
          s[2] += nrm[2];
        });
      });
    });
    return function (f, p) {
      var s = sums[key(f, p)];
      return s && dot(s, s) > 1e-24 ? s : null;
    };
  }

  /** A sail's cloth as it is laid, from its path (a sail cut at its mast for the painter: its
   *  whole): of three or four edges, the Coons patch of its curved edges (`grid`, GRID by GRID
   *  cells) held by her masts (`stops`, `pressed`: `held` true where the press moved it), and its
   *  outline (`ring`: the patch's rim where held, else its path's curves sampled); of any other,
   *  its outline alone (`grid` null). `plane`: its path's own plane, the light's way where the
   *  patch folds to a point. */
  function sailPatchOf(path, stops) {
    var S = coons(path), ring = sampled(path, GRID), plane = newell(ring), g = null, held = false;
    if (S) {
      g = [];
      for (var i = 0; i <= GRID; i++) {
        g.push([]);
        for (var j = 0; j <= GRID; j++) g[i].push(S(i / GRID, j / GRID));
      }
      held = pressed(g, path, stops, S);
      if (held) ring = rim(g, edgesOf(path).length);
    }
    return { grid: g, ring: ring, plane: plane, held: held };
  }

  /** The sails her masts hold (`sailPatchOf`'s `held`), for the depth checker
   *  (tests/test_ship_gl_depth.py), which judges them on the surface laid: each sail figure's
   *  number in `skeleton.figures` (every piece of a sail cut at its mast) to its patch's grid and
   *  outline, in her own axes. */
  function pressedOf(skeleton) {
    var stops = sparStops(skeleton), out = {}, wholes = [], held = [];
    skeleton.figures.forEach(function (f, i) {
      if (f.kind !== "sail" || !f.path) return;
      var path = f.whole || f.path, k = wholes.indexOf(path);
      if (k < 0) {
        var cl = sailPatchOf(path, stops);
        wholes.push(path);
        held.push(cl.held ? { grid: cl.grid, ring: cl.ring } : null);
        k = wholes.length - 1;
      }
      if (held[k]) out[i] = held[k];
    });
    return out;
  }

  /** The figures numbered `idx` of `skeleton` as triangles and segments: {fill, stroke, clear,
   *  rods, rodList}, where `clear` holds the strokes drawn through (their opacity under one) and
   *  `rods` each spar as a round thing for the sun. `opts.noLines` leaves the lines out. */
  function laid(skeleton, idx, opts) {
    var figs = skeleton.figures;
    var fill = new Grow(FILL_FLOATS), stroke = new Grow(SEG_FLOATS), clear = new Grow(SEG_FLOATS);
    var rods = new Grow(ROD_FLOATS), rodList = [], radii = sparRadii(skeleton), wholes = [];
    var stops = null; // her masts as the sails meet them (`sparStops`), when a sail is laid
    var normalAt = ruledNormals(figs, idx);
    idx.forEach(function (fi) {
      var f = figs[fi];
      var c = classOf(f);
      if (!c || (opts.noLines && f.kind === "line")) return;
      // a sail aback: its shape on her mast and its light show it aback, and it takes the plain
      // canvas (the pilot's, with its sails held)
      var st = styleOf(c[0], f.kind === "sail" && f.backed ? c[1].replace(" backed", "") : c[1]);
      var num = fi + 1;
      var out = f.outward || [0, 0, 0];
      var solid = out[0] !== 0 || out[1] !== 0 || out[2] !== 0;
      var sea = f.sea ? 1 : 0;
      var layer = f.kind === "hull" ? HULL_LAYER[f.part] || 0 : 0;
      if (f.kind === "flag") layer = FLAG_LAYER * (Number(String(f.id).slice(String(f.of).length + 1)) || 0);
      var dash = st.dash || [0, 0];
      function fv(p, i, n, how) {
        fill.push([p[0], p[1], p[2], st.fill[0], st.fill[1], st.fill[2], st.fill[3] * st.opacity, out[0], out[1], out[2], uprightAt(f, i), sea, layer, num, n[0], n[1], n[2], how]);
      }
      function seg(a, b, ia, ib, width, lay, along, into, extra) {
        var v = [a[0], a[1], a[2], b[0], b[1], b[2], width, st.stroke[0], st.stroke[1], st.stroke[2], st.stroke[3] * st.opacity, out[0], out[1], out[2], uprightAt(f, ia), uprightAt(f, ib), sea, lay, num, dash[0], dash[1], along];
        into.push(extra === undefined ? v : v.concat([extra]));
      }
      function outline(pts, closed, lay, fromPath) {
        if (!st.stroke || !(st.width > 0)) return;
        var into = st.opacity < 1 || st.stroke[3] < 1 ? clear : stroke;
        var last = closed ? pts.length : pts.length - 1, along = 0;
        for (var i = 0; i < last; i++) {
          var j = (i + 1) % pts.length, d = sub(pts[j], pts[i]);
          seg(pts[i], pts[j], fromPath ? 0 : i, fromPath ? 0 : j, st.width, lay, along, into);
          along += Math.sqrt(dot(d, d));
        }
      }
      if (f.kind === "spar" || f.kind === "line") {
        if (!st.stroke) return;
        var into = st.opacity < 1 || st.stroke[3] < 1 ? clear : stroke;
        seg(f.pts[0], f.pts[1], 0, 1, st.width || 1, f.kind === "spar" ? SPAR_LAYER : 0, 0, into);
        if (f.kind === "spar" && into === stroke && !st.dash && radii[fi] > 0) {
          // the spar as a round thing, for the sun's shadows: its stroke again with its radius,
          // and its axis for the sun's map
          seg(f.pts[0], f.pts[1], 0, 1, st.width || 1, SPAR_LAYER + ROD_NUDGE, 0, rods, radii[fi]);
          rodList.push({ a: f.pts[0], b: f.pts[1], r: radii[fi], ua: uprightAt(f, 0), ub: uprightAt(f, 1), sea: sea, num: num });
        }
        return;
      }
      if (f.kind === "sail" && f.path) {
        // a sail cut at a mast for the painter (`piecesAtMast`) is drawn whole, once: the depth
        // buffer sorts it against the mast pixel by pixel, on its own curved surface; and a whole
        // sail whose outline crosses itself as seen (the bouffette's figure eight) is a fold of
        // that surface, which the depth buffer draws
        var path = f.whole || f.path;
        if (f.whole) {
          if (wholes.indexOf(f.whole) >= 0) return;
          wholes.push(f.whole);
        }
        stops = stops || sparStops(skeleton);
        var cl = sailPatchOf(path, stops), g = cl.grid, ring = cl.ring, plane = cl.plane;
        if (st.fill && g) {
          var nm = [];
          for (var i2 = 0; i2 <= GRID; i2++) {
            nm.push([]);
            for (var j2 = 0; j2 <= GRID; j2++) nm[i2].push(gridNormal(g, i2, j2, plane));
          }
          for (var a = 0; a < GRID; a++) {
            for (var b = 0; b < GRID; b++) {
              fv(g[a][b], 0, nm[a][b], CLOTH);
              fv(g[a + 1][b], 0, nm[a + 1][b], CLOTH);
              fv(g[a + 1][b + 1], 0, nm[a + 1][b + 1], CLOTH);
              fv(g[a][b], 0, nm[a][b], CLOTH);
              fv(g[a + 1][b + 1], 0, nm[a + 1][b + 1], CLOTH);
              fv(g[a][b + 1], 0, nm[a][b + 1], CLOTH);
            }
          }
        }
        if (st.fill && !g) {
          earClip(ring).forEach(function (t) {
            fv(ring[t[0]], 0, plane, CLOTH);
            fv(ring[t[1]], 0, plane, CLOTH);
            fv(ring[t[2]], 0, plane, CLOTH);
          });
        }
        outline(ring, false, OUTLINE_LAYER, true);
        return;
      }
      var pts = f.pts;
      if (!pts || pts.length < 2) return;
      var closed = c[0] === "polygon";
      if (st.fill && closed && pts.length >= 3) {
        var how = f.kind === "flag" ? CLOTH : solid ? SOLID : TWO_SIDED;
        var r = ruled(f) ? ruledOf(pts) : null;
        if (r) {
          // her side as form.py lays it, each point lit by the faces about it
          r.tris.forEach(function (t) {
            t.forEach(function (k) {
              var p = r.pts[k];
              fv(p, 0, normalAt(f, p) || (solid ? out : newell(pts)), how);
            });
          });
        } else {
          var n = how === SOLID ? out : newell(pts);
          trianglesOf(pts).forEach(function (t) {
            fv(pts[t[0]], t[0], n, how);
            fv(pts[t[1]], t[1], n, how);
            fv(pts[t[2]], t[2], n, how);
          });
        }
      }
      // a strip's stroke is its own fill's, there to close SVG's seams, which triangles do not open
      if ((f.cls || "").indexOf("strip") < 0) outline(pts, closed, layer + (f.kind === "flag" ? FLAG_LAYER / 2 : OUTLINE_LAYER), false);
    });
    // `base`: the first figure's number as laid, so that a part kept for a later skeleton, where
    // its figures stand further on, is drawn under their numbers there (`viewOf`'s `shifts`)
    return { fill: fill, stroke: stroke, clear: clear, rods: rods, rodList: rodList, base: idx.length ? idx[0] : 0 };
  }

  /** The skeleton as a mesh: her lasting hull's figures (`hull`) and the rest (`rest`), each as
   *  `laid` gives them, and every figure by its number (`names`, the number less one). Her lasting
   *  hull is the figures of her hull that the last snapshot's skeleton gave too, the very same
   *  objects: `buildSkeleton` gives her hull drawn from her stations again from snapshot to
   *  snapshot (`formHullFigures`), and her ports' lids, her shot holes and the rest of the
   *  action anew each time (`actionFigures`), which go with the rest; with no last, every figure
   *  of her hull. With `prev` (the last snapshot's mesh), her hull's part is kept, and its
   *  vertices on the card, while it is laid from the same figures in the same order, however far
   *  on they stand behind a rig whose figures come and go as sails are set and taken in: so from
   *  her third snapshot on. */
  function meshOf(skeleton, opts, prev) {
    opts = opts || {};
    var figs = skeleton.figures, hullIdx = [], restIdx = [];
    var before = prev && prev.names && typeof Set === "function" ? new Set(prev.names) : null;
    figs.forEach(function (f, i) {
      (f.kind === "hull" && (!before || before.has(f)) ? hullIdx : restIdx).push(i);
    });
    var hullFigs = hullIdx.map(function (i) {
      return figs[i];
    });
    var same =
      !!prev &&
      !!prev.hull &&
      prev.noLines === !!opts.noLines &&
      hullIdx.length > 0 &&
      prev.hullIdx.length === hullIdx.length &&
      hullIdx.every(function (i, k) {
        // the same figures in the same order and the same steps apart, wherever they begin
        return prev.hullFigs[k] === figs[i] && i - hullIdx[0] === prev.hullIdx[k] - prev.hullIdx[0];
      });
    return {
      hull: same ? prev.hull : laid(skeleton, hullIdx, opts),
      rest: laid(skeleton, restIdx, opts),
      hullIdx: hullIdx,
      hullFigs: hullFigs,
      names: figs,
      noLines: !!opts.noLines,
      kept: same,
    };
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

  // A point of hers (metres) to the view: her heel (none for a point that floats upright), then
  // the view's facing, seen from afar (every ship seen square, as `project` sees her). Its depth
  // is linear in metres between the near and far planes, nudged nearer by `layer`.
  var COMMON = [
    "uniform vec3 uRight; uniform vec3 uToShip; uniform vec3 uToViewer; uniform vec2 uHeel;",
    // a part's figures' numbers as laid, shifted to the skeleton's now (`meshOf`'s kept hull)
    "uniform float uNumShift;",
    "uniform vec4 uNdc; uniform vec2 uDepth; uniform float uLayer; uniform vec2 uPx; uniform float uPxRatio;",
    "uniform float uPxPerM;",
    "vec3 heelP(vec3 p, float up) { float c = up > 0.5 ? 1.0 : uHeel.x; float s = up > 0.5 ? 0.0 : uHeel.y;",
    "  return vec3(p.x, p.y * c + p.z * s, -p.y * s + p.z * c); }",
    "vec4 place(vec3 p, float up, float layer) { vec3 q = heelP(p, up); float d = dot(q, uToShip);",
    "  float z = (d - uDepth.x) / (uDepth.y - uDepth.x) * 2.0 - 1.0 - layer * uLayer;",
    "  return vec4(dot(q, uRight) * uNdc.x + uNdc.y, q.z * uNdc.z + uNdc.w, z, 1.0); }",
    "float culled(vec3 o, float up) { if (dot(o, o) == 0.0) return 0.0;",
    "  return dot(normalize(heelP(o, up > 1.5 ? 1.0 : 0.0)), uToViewer) <= 1e-9 ? 1.0 : 0.0; }",
  ].join("\n");

  // her shadows: the share of the sun's light that reaches `p` past her faces, from the map of
  // their depths as the sun sees them (`uShadowMap`; `uSh0`, `uSh1` and `uSh2` take a point to
  // the map's two coordinates and its depth there), the point lifted off its face along `n`
  // (turned to the sun) by SHADOW_LIFT texels (`uShStep.x`, metres), nine samples `uShStep.y`
  // apart; all of it off the map, or with no shadows drawn (`uShadow`)
  var SHADOWED = [
    "uniform float uShadow; uniform highp sampler2DShadow uShadowMap; uniform vec4 uSh0; uniform vec4 uSh1; uniform vec4 uSh2;",
    "uniform vec2 uShStep;",
    "float sunlit(vec3 p, vec3 n) { if (uShadow < 0.5) return 1.0;",
    "  vec3 q = p + n * uShStep.x * " + SHADOW_LIFT.toFixed(2) + ";",
    "  vec3 m = vec3(dot(uSh0.xyz, q) + uSh0.w, dot(uSh1.xyz, q) + uSh1.w, min(dot(uSh2.xyz, q) + uSh2.w, 1.0));",
    "  if (m.x < 0.0 || m.x > 1.0 || m.y < 0.0 || m.y > 1.0) return 1.0;",
    "  float k = 0.0;",
    "  for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++)",
    "    k += texture(uShadowMap, vec3(m.xy + vec2(float(i), float(j)) * uShStep.y, m.z));",
    "  return k / 9.0; }",
  ].join("\n");

  var VARYINGS = [
    "out vec4 vCol; out float vH; out float vZ; out float vSea; out float vCull; flat out float vNum;",
    "out vec3 vNrm; flat out float vHow; out vec3 vW; out float vAlong; flat out vec2 vDash;",
  ].join("\n");

  var FILL_VS = [
    "#version 300 es",
    "in vec3 aPos; in vec4 aCol; in vec3 aOut; in vec4 aFlags; in vec3 aNrm; in float aHow;",
    COMMON,
    VARYINGS,
    "void main() { vec3 q = heelP(aPos, aFlags.x); vW = q;",
    "  gl_Position = place(aPos, aFlags.x, aFlags.z); vCol = aCol; vH = q.z; vZ = dot(q, uToShip);",
    "  vSea = aFlags.y; vCull = culled(aOut, aFlags.x); vNum = aFlags.w + uNumShift;",
    "  vNrm = heelP(aNrm, aFlags.x); vHow = aHow; vAlong = 0.0; vDash = vec2(0.0); }",
  ].join("\n");

  // a stroke's segment, one instance of six corners (`aEnd`), laid in the canvas's pixels about
  // its segment as seen, so that its width is the stylesheet's whatever the view's scale (SVG's
  // non-scaling stroke); its dash measured in pixels from its start along its figure
  var SEG_IN = "in vec2 aEnd; in vec3 aA; in vec3 aB; in float aWidth; in vec4 aCol; in vec3 aOut; in vec2 aUp; in float aSea; in float aLayer; in float aNum; in vec3 aDash;";
  var SEG_BODY = [
    "  vec4 a = place(aA, aUp.x, aLayer); vec4 b = place(aB, aUp.y, aLayer);",
    "  vec2 dir = (b.xy - a.xy) * uPx; float len = length(dir);",
    "  dir = len > 1e-6 ? dir / len : vec2(1.0, 0.0); vec2 nrm = vec2(-dir.y, dir.x);",
    "  bool atB = aEnd.x > 0.5; vec4 at = atB ? b : a; float up = atB ? aUp.y : aUp.x;",
    "  float half_w = 0.5 * aWidth * uPxRatio;",
    "  vec2 off = nrm * aEnd.y * half_w + dir * (atB ? half_w : -half_w);",
    "  gl_Position = vec4(at.xy + off / uPx, at.z, 1.0);",
    "  vec3 q = heelP(atB ? aB : aA, up); vW = q; vH = q.z; vZ = dot(q, uToShip); vSea = aSea;",
    "  vCol = aCol; vCull = culled(aOut, up); vNum = aNum + uNumShift;",
    "  vAlong = aDash.z * uPxPerM + (atB ? len + half_w : -half_w); vDash = aDash.xy * uPxRatio;",
  ].join("\n");

  var STROKE_VS = [
    "#version 300 es",
    SEG_IN,
    COMMON,
    VARYINGS,
    "void main() {",
    "  vNrm = vec3(0.0, 0.0, 1.0); vHow = " + LINE.toFixed(1) + ";",
    SEG_BODY,
    "}",
  ].join("\n");

  // a spar as a round thing, drawn over its own stroke with the sun's shadows: the same quad, a
  // share of a layer nearer, its pixels across it read as the spar's round face, from the side to
  // the viewer's right of its way on the canvas (`vSide`) through the face toward the viewer
  // (`vFront`) to the other side
  var ROD_VS = [
    "#version 300 es",
    SEG_IN,
    "in float aRad;",
    COMMON,
    VARYINGS,
    "out float vAcross; out vec3 vSide; out vec3 vFront; flat out float vRad;",
    "void main() {",
    "  vHow = " + SOLID.toFixed(1) + ";",
    SEG_BODY,
    "  vCull = 0.0;",
    "  vec3 wa = heelP(aA, aUp.x); vec3 wb = heelP(aB, aUp.y); vec3 d = wb - wa; float dl = length(d);",
    "  d = dl > 1e-6 ? d / dl : vec3(0.0, 0.0, 1.0);",
    "  vec3 f = uToViewer - d * dot(uToViewer, d); float fl = length(f); f = fl > 1e-4 ? f / fl : uToViewer;",
    "  vec3 side = cross(d, f); if (dot(vec2(dot(side, uRight), side.z), nrm) < 0.0) side = -side;",
    "  vAcross = aEnd.y; vSide = side; vFront = f; vNrm = f; vRad = aRad; }",
  ].join("\n");

  // the look (colour), each figure by its number (`uMode` 1) and its depth in metres along the
  // view between the near and far planes packed in 24 bits, taken before any layer's nudge
  // (`uMode` 2): the last two for the words under the pointer and the depth checker. With the
  // light (`uLight`), a face's colour is the stylesheet's under the sky's light (`uAmb`) and the
  // sun's (`uSunCol`, along `uSun`) by its normal turned to the viewer's side, a sail's taking
  // TRANSMIT of the sun through it from behind, and the sun's share past her nearer faces; an
  // outline's is dimmed with the sky (`uLines`)
  var FS = [
    "#version 300 es",
    "precision highp float;",
    "in vec4 vCol; in float vH; in float vZ; in float vSea; in float vCull; flat in float vNum;",
    "in vec3 vNrm; flat in float vHow; in vec3 vW; in float vAlong; flat in vec2 vDash;",
    "#ifdef ROD",
    "in float vAcross; in vec3 vSide; in vec3 vFront; flat in float vRad;",
    "#endif",
    "uniform int uMode; uniform vec2 uDepth; out vec4 outColour;",
    "uniform float uLight; uniform vec3 uSun; uniform vec3 uAmb; uniform vec3 uSunCol; uniform vec3 uLines;",
    "uniform vec3 uToViewer;",
    SHADOWED,
    "void main() { if (vCull > 0.5) discard; if (vSea > 0.5 && vH < 0.0) discard;",
    "  if (vDash.x > 0.0 && mod(max(vAlong, 0.0), vDash.x + vDash.y) >= vDash.x) discard;",
    "  if (uMode == 1) { float n = vNum; outColour = vec4(mod(n, 256.0), mod(floor(n / 256.0), 256.0),",
    "    floor(n / 65536.0), 255.0) / 255.0; return; }",
    "  if (uMode == 2) { float z = floor(clamp((vZ - uDepth.x) / (uDepth.y - uDepth.x), 0.0, 1.0) * 16777215.0);",
    "    outColour = vec4(mod(z, 256.0), mod(floor(z / 256.0), 256.0), floor(z / 65536.0), 255.0) / 255.0; return; }",
    "  vec3 rgb = vCol.rgb;",
    "  if (uLight > 0.5) {",
    "    if (vHow > " + (LINE - 0.5).toFixed(1) + ") rgb *= uLines;",
    "    else { vec3 n = normalize(vNrm);",
    "      if (vHow > 0.5 && dot(n, uToViewer) < 0.0) n = -n; vec3 at = vW;",
    "#ifdef ROD",
    "      n = normalize(vAcross * vSide + sqrt(max(1.0 - vAcross * vAcross, 0.0)) * vFront); at = vW + n * vRad;",
    "#endif",
    "      float s = dot(n, uSun); bool cloth = vHow > " + (CLOTH - 0.5).toFixed(1) + ";",
    "      float lit = cloth && s < 0.0 ? -s * " + TRANSMIT.toFixed(2) + " : max(s, 0.0);",
    "      if (lit > 0.0) lit *= sunlit(at, s < 0.0 ? -n : n);",
    "      rgb *= uAmb + uSunCol * lit; }",
    "    rgb = min(rgb, vec3(1.0)); }",
    "  outColour = vec4(rgb * vCol.a, vCol.a); }",
  ].join("\n");

  // the sea under the light: the view box's band below the water (`uRect`: its left, right, top
  // and bottom in device coordinates), its colour by the sky's light, and the sun's glint on it,
  // brightest at the water's edge, when the view looks toward a low sun
  var SEA_VS = [
    "#version 300 es",
    "in vec2 aC; uniform vec4 uRect; out float vDown;",
    "void main() { gl_Position = vec4(mix(uRect.x, uRect.y, aC.x), mix(uRect.z, uRect.w, aC.y), 0.999, 1.0); vDown = aC.y; }",
  ].join("\n");
  var SEA_FS = [
    "#version 300 es",
    "precision highp float;",
    "in float vDown; uniform vec3 uSea; uniform vec3 uGlint; out vec4 outColour;",
    "void main() { outColour = vec4(min(uSea + uGlint * exp(-4.0 * vDown), vec3(1.0)), 1.0); }",
  ].join("\n");

  // the sun's map: her faces' depths as the sun sees them
  var SHADOW_VS = [
    "#version 300 es",
    "in vec3 aPos; in vec4 aFlags;",
    COMMON,
    "uniform vec4 uSh0; uniform vec4 uSh1; uniform vec4 uSh2; out float vH; out float vSea;",
    "void main() { vec3 q = heelP(aPos, aFlags.x); vH = q.z; vSea = aFlags.y;",
    "  gl_Position = vec4(dot(uSh0.xyz, q) + uSh0.w, dot(uSh1.xyz, q) + uSh1.w, dot(uSh2.xyz, q) + uSh2.w, 1.0) * 2.0 - 1.0; }",
  ].join("\n");
  var SHADOW_FS = [
    "#version 300 es",
    "precision highp float;",
    "in float vH; in float vSea;",
    "void main() { if (vSea > 0.5 && vH < 0.0) discard; }",
  ].join("\n");

  function compile(gl, vs, fs, places) {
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
    // a program drawn from another's vertex arrays takes its attributes at the same places
    Object.keys(places || {}).forEach(function (name) {
      gl.bindAttribLocation(p, places[name], name);
    });
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    return p;
  }

  var contexts = 0; // each context made a number of its own, so that a mesh knows a new one

  /** A context on `canvas` with its programs, kept on the canvas; null where WebGL2 is not given
   *  or the context is lost. A lost context is let go (the browser may give it back only where
   *  its loss is refused, `preventDefault`) and made anew once it is back: every program and every
   *  mesh's vertices on the card again. */
  function contextOf(canvas, opts) {
    var c = canvas.__shipgl;
    if (c && !c.lost) return c;
    if (c && c.gl.isContextLost()) return null;
    if (!canvas.__shipglWatched) {
      canvas.__shipglWatched = true;
      canvas.addEventListener("webglcontextlost", function (ev) {
        ev.preventDefault();
        if (canvas.__shipgl) canvas.__shipgl.lost = true;
      });
    }
    var gl = c ? c.gl : canvas.getContext("webgl2", { antialias: true, premultipliedAlpha: true, alpha: true, preserveDrawingBuffer: !!(opts && opts.preserve) });
    if (!gl || gl.isContextLost()) return null;
    c = { gl: gl, serial: ++contexts, drawn: 0 };
    c.fill = compile(gl, FILL_VS, FS);
    c.stroke = compile(gl, STROKE_VS, FS);
    c.rod = compile(gl, ROD_VS, FS.replace("#version 300 es", "#version 300 es\n#define ROD"));
    c.sea = compile(gl, SEA_VS, SEA_FS);
    // the sun's map: its program drawn from her faces' vertex arrays, and a map of one texel for
    // the shaders while there is none
    c.shadowProg = compile(gl, SHADOW_VS, SHADOW_FS, { aPos: gl.getAttribLocation(c.fill, "aPos"), aFlags: gl.getAttribLocation(c.fill, "aFlags") });
    c.noShadow = depthTexture(gl, 1);
    // the spars as the sun sees them: quads in the faces' layout, laid anew for each sun
    c.rodShadow = bind(c, c.fill, FILL_LAYOUT, null, false);
    // a stroke's six corners, and the sea's quad
    c.corners = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, c.corners);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(CORNERS), gl.STATIC_DRAW);
    var quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1]), gl.STATIC_DRAW);
    c.seaVao = gl.createVertexArray();
    gl.bindVertexArray(c.seaVao);
    var loc = gl.getAttribLocation(c.sea, "aC");
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 8, 0);
    gl.bindVertexArray(null);
    canvas.__shipgl = c;
    return c;
  }

  /** A map of depths, `size` texels square, read by comparison and filtered between texels. */
  function depthTexture(gl, size) {
    var t = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, size, size);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
    gl.bindTexture(gl.TEXTURE_2D, null);
    return t;
  }

  /** A vertex array of `layout` for `prog` over `data` (a `Grow`, or none yet): one vertex a row,
   *  or, `instanced`, one segment a row over the six corners. */
  function bind(c, prog, layout, data, instanced) {
    var gl = c.gl;
    var vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    if (instanced) {
      gl.bindBuffer(gl.ARRAY_BUFFER, c.corners);
      var e = gl.getAttribLocation(prog, "aEnd");
      gl.enableVertexAttribArray(e);
      gl.vertexAttribPointer(e, 2, gl.FLOAT, false, 8, 0);
    }
    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    if (data) gl.bufferData(gl.ARRAY_BUFFER, data.a.subarray(0, data.n), gl.STATIC_DRAW);
    var stride = layout.reduce(function (s, l) {
      return s + l[1];
    }, 0);
    var off = 0;
    layout.forEach(function (l) {
      var loc = gl.getAttribLocation(prog, l[0]);
      if (loc >= 0) {
        gl.enableVertexAttribArray(loc);
        gl.vertexAttribPointer(loc, l[1], gl.FLOAT, false, stride * 4, off * 4);
        if (instanced) gl.vertexAttribDivisor(loc, 1);
      }
      off += l[1];
    });
    gl.bindVertexArray(null);
    return { vao: vao, buf: buf, count: data ? data.n / stride : 0, gl: gl, instanced: !!instanced };
  }

  function release(parts) {
    (parts || []).forEach(function (p) {
      p.gl.deleteVertexArray(p.vao);
      p.gl.deleteBuffer(p.buf);
    });
  }

  /** A part of a mesh (`laid`) on the card of the canvas's context: its fills, strokes, strokes
   *  drawn through and round spars, kept on the part for that context. */
  function uploaded(c, part) {
    if (part.__on && part.__on.serial === c.serial) return part.__on;
    var on = {
      serial: c.serial,
      gl: c.gl,
      fill: bind(c, c.fill, FILL_LAYOUT, part.fill, false),
      stroke: bind(c, c.stroke, SEG_LAYOUT, part.stroke, true),
      clear: bind(c, c.stroke, SEG_LAYOUT, part.clear, true),
      rod: bind(c, c.rod, ROD_LAYOUT, part.rods, true),
      rodList: part.rodList,
    };
    on.list = [on.fill, on.stroke, on.clear, on.rod];
    part.__on = on;
    return on;
  }

  /** Draw her parts (`uploaded`, each with her heel) at `view.facing`, the view box `view.box`
   *  fitted to the target's pixels as SVG fits it ("xMidYMid meet"). `view.mode` 0 the look, 1
   *  the figures' numbers, 2 the depth (the last two with no blending, no strokes drawn through,
   *  no sea and no round spars). A stroke's width is the stylesheet's in CSS pixels,
   *  `view.pxRatio` buffer pixels each. Her solid parts first, then her strokes drawn through
   *  over them, read against the depth but not written to it. `view.fbo`: a framebuffer of
   *  `view.size` to draw into in the canvas's stead. */
  function draw(c, parts, view) {
    var gl = c.gl, facing = view.facing, box = view.box, span = view.span, heel = view.heel || 0;
    var W = view.fbo ? view.size[0] : gl.drawingBufferWidth, H = view.fbo ? view.size[1] : gl.drawingBufferHeight;
    var sh = view.mode ? null : view.shadow;
    gl.activeTexture(gl.TEXTURE0 + SHADOW_UNIT);
    gl.bindTexture(gl.TEXTURE_2D, null);
    gl.activeTexture(gl.TEXTURE0);
    if (sh) shadowPass(c, parts, view);
    gl.activeTexture(gl.TEXTURE0 + SHADOW_UNIT);
    gl.bindTexture(gl.TEXTURE_2D, sh ? c.shadowTex : c.noShadow);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindFramebuffer(gl.FRAMEBUFFER, view.fbo || null);
    gl.viewport(0, 0, W, H);
    gl.clearColor(0, 0, 0, 0);
    gl.clearDepth(1);
    gl.depthMask(true);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.disable(gl.CULL_FACE);
    var k = Math.min(W / box[2], H / box[3]);
    var ox = (W - box[2] * k) / 2, oy = (H - box[3] * k) / 2;
    // the view's x and height (metres) to normalised device coordinates
    var ndc = [(2 * k) / W, (2 * (ox - box[0] * k)) / W - 1, (2 * k) / H, 1 - (2 * (oy - box[1] * k)) / H];
    var right = [Math.sin(facing), -Math.cos(facing), 0], toShip = [-Math.cos(facing), -Math.sin(facing), 0];
    var toViewer = [Math.cos(facing), Math.sin(facing), 0];
    var L = view.mode ? null : view.light;
    function uniforms(prog) {
      gl.useProgram(prog);
      gl.uniform3fv(gl.getUniformLocation(prog, "uRight"), right);
      gl.uniform3fv(gl.getUniformLocation(prog, "uToShip"), toShip);
      gl.uniform3fv(gl.getUniformLocation(prog, "uToViewer"), toViewer);
      gl.uniform2f(gl.getUniformLocation(prog, "uHeel"), Math.cos(heel), Math.sin(heel));
      gl.uniform4f(gl.getUniformLocation(prog, "uNdc"), ndc[0], ndc[1], ndc[2], ndc[3]);
      gl.uniform2f(gl.getUniformLocation(prog, "uDepth"), span[0], span[1]);
      gl.uniform1f(gl.getUniformLocation(prog, "uLayer"), (2 * LAYER_M) / (span[1] - span[0]));
      gl.uniform2f(gl.getUniformLocation(prog, "uPx"), W / 2, H / 2);
      gl.uniform1f(gl.getUniformLocation(prog, "uPxRatio"), view.pxRatio || 1);
      gl.uniform1f(gl.getUniformLocation(prog, "uPxPerM"), k);
      gl.uniform1i(gl.getUniformLocation(prog, "uMode"), view.mode || 0);
      gl.uniform1f(gl.getUniformLocation(prog, "uLight"), L ? 1 : 0);
      if (L) {
        gl.uniform3fv(gl.getUniformLocation(prog, "uSun"), L.sun);
        gl.uniform3fv(gl.getUniformLocation(prog, "uAmb"), L.amb);
        gl.uniform3fv(gl.getUniformLocation(prog, "uSunCol"), L.sunCol);
        gl.uniform3fv(gl.getUniformLocation(prog, "uLines"), L.lines);
      }
      shadowUniforms(gl, prog, sh);
    }
    function pass(which, prog) {
      uniforms(prog);
      var shift = gl.getUniformLocation(prog, "uNumShift");
      parts.forEach(function (p, k) {
        var b = p[which];
        if (!b.count) return;
        gl.uniform1f(shift, (view.shifts && view.shifts[k]) || 0);
        gl.bindVertexArray(b.vao);
        if (b.instanced) gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, b.count);
        else gl.drawArrays(gl.TRIANGLES, 0, b.count);
      });
    }
    gl.disable(gl.BLEND);
    if (L && view.sea) {
      // the sea's band under the light, under everything and written to no depth
      gl.useProgram(c.sea);
      var yb = -(box[1] + box[3]) * ndc[2] + ndc[3];
      gl.uniform4f(gl.getUniformLocation(c.sea, "uRect"), box[0] * ndc[0] + ndc[1], (box[0] + box[2]) * ndc[0] + ndc[1], ndc[3], yb);
      gl.uniform3fv(gl.getUniformLocation(c.sea, "uSea"), L.sea);
      gl.uniform3fv(gl.getUniformLocation(c.sea, "uGlint"), L.glint);
      gl.depthMask(false);
      gl.bindVertexArray(c.seaVao);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
      gl.depthMask(true);
    }
    pass("fill", c.fill);
    pass("stroke", c.stroke);
    if (sh) pass("rod", c.rod); // the spars as round things, each over its own stroke
    if (!view.mode) {
      // the strokes drawn through (the faint lines), left out of the passes
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      pass("clear", c.stroke);
    }
    gl.bindVertexArray(null);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }

  /** Her shadows: the sun's map drawn anew where `view.shadow.key` differs from the last drawn. */
  function shadowPass(c, parts, view) {
    var gl = c.gl, sh = view.shadow, heel = view.heel || 0;
    if (!c.shadowTex || c.shadowPx !== sh.px) {
      if (c.shadowTex) gl.deleteTexture(c.shadowTex);
      if (c.shadowFbo) gl.deleteFramebuffer(c.shadowFbo);
      c.shadowTex = depthTexture(gl, sh.px);
      c.shadowPx = sh.px;
      c.shadowKey = null;
      c.shadowFbo = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, c.shadowFbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, c.shadowTex, 0);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    }
    if (c.shadowKey === sh.key) return;
    var sp = c.shadowProg;
    gl.bindFramebuffer(gl.FRAMEBUFFER, c.shadowFbo);
    gl.viewport(0, 0, sh.px, sh.px);
    gl.depthMask(true);
    gl.clearDepth(1);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LESS);
    gl.disable(gl.BLEND);
    gl.disable(gl.CULL_FACE);
    // each face's depth pushed a little away from the sun by its slope, against its own shadow
    gl.enable(gl.POLYGON_OFFSET_FILL);
    gl.polygonOffset(1.5, 2);
    gl.useProgram(sp);
    gl.uniform2f(gl.getUniformLocation(sp, "uHeel"), Math.cos(heel), Math.sin(heel));
    ["uSh0", "uSh1", "uSh2"].forEach(function (name, i) {
      gl.uniform4fv(gl.getUniformLocation(sp, name), sh.rows[i]);
    });
    parts.forEach(function (p) {
      if (!p.fill.count) return;
      gl.bindVertexArray(p.fill.vao);
      gl.drawArrays(gl.TRIANGLES, 0, p.fill.count);
    });
    var rq = rodQuads(
      [].concat.apply(
        [],
        parts.map(function (p) {
          return p.rodList;
        })
      ),
      heel,
      view.light.sun
    );
    if (rq.length) {
      // the spars: each a quad of its true width about its axis, turned to the sun
      gl.bindBuffer(gl.ARRAY_BUFFER, c.rodShadow.buf);
      gl.bufferData(gl.ARRAY_BUFFER, rq, gl.DYNAMIC_DRAW);
      gl.bindVertexArray(c.rodShadow.vao);
      gl.drawArrays(gl.TRIANGLES, 0, rq.length / FILL_FLOATS);
    }
    gl.bindVertexArray(null);
    gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.depthFunc(gl.LEQUAL);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    c.shadowKey = sh.key;
  }

  /** The spars' quads for the sun's map: each spar (`rodList`) as the sun sees a round spar, a
   *  quad about its axis its diameter across, square to the sun and to the axis; laid heeled, in
   *  the faces' layout, its points marked upright so that the map's program takes them as they
   *  are. */
  function rodQuads(rodList, heel, sun) {
    var hc = Math.cos(heel || 0), hs = Math.sin(heel || 0);
    var out = new Float32Array((rodList || []).length * 6 * FILL_FLOATS), n = 0;
    (rodList || []).forEach(function (r) {
      var a = heeled(r.a, hc, hs, r.ua), b = heeled(r.b, hc, hs, r.ub);
      var w = cross(sub(b, a), sun), wl = Math.sqrt(dot(w, w));
      if (!(wl > 1e-9)) return;
      w = scale3(w, r.r / wl);
      var q = [sub(a, w), [a[0] + w[0], a[1] + w[1], a[2] + w[2]], [b[0] + w[0], b[1] + w[1], b[2] + w[2]], sub(b, w)];
      [0, 1, 2, 0, 2, 3].forEach(function (k) {
        out.set([q[k][0], q[k][1], q[k][2], 0, 0, 0, 0, 0, 0, 0, 1, r.sea, 0, r.num, 0, 0, 0, 0], n);
        n += FILL_FLOATS;
      });
    });
    return out.subarray(0, n);
  }

  /** The map's uniforms for a program that reads it (`SHADOWED`), or none where `sh` is null. */
  function shadowUniforms(gl, prog, sh) {
    gl.uniform1i(gl.getUniformLocation(prog, "uShadowMap"), SHADOW_UNIT);
    gl.uniform1f(gl.getUniformLocation(prog, "uShadow"), sh ? 1 : 0);
    if (!sh) return;
    gl.uniform4fv(gl.getUniformLocation(prog, "uSh0"), sh.rows[0]);
    gl.uniform4fv(gl.getUniformLocation(prog, "uSh1"), sh.rows[1]);
    gl.uniform4fv(gl.getUniformLocation(prog, "uSh2"), sh.rows[2]);
    gl.uniform2f(gl.getUniformLocation(prog, "uShStep"), sh.texel, sh.soft);
  }

  /** The sun's map about her (`skeleton` at `heel`) for the sun along `sun` (a unit vector, z up):
   *  the rows that take a point (metres, her own axes, heeled) to the map's two coordinates and its
   *  depth there (0 nearest the sun, 1 at the far side of her frame and beyond), each 0 to 1; the
   *  texel in metres; and the samples' spacing in the map's coordinates. Null with the sun below
   *  the horizon. */
  function shadowOf(skeleton, heel, sun, px) {
    px = px || SHADOW_PX;
    if (!(sun[2] > 0)) return null;
    var ref = Math.abs(sun[2]) < 0.99 ? [0, 0, 1] : [1, 0, 0];
    var lx = cross(ref, sun), ll = Math.sqrt(dot(lx, lx));
    lx = scale3(lx, 1 / ll);
    var ly = cross(sun, lx);
    var c = Math.cos(heel || 0), s = Math.sin(heel || 0);
    var lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
    (skeleton.frame || []).forEach(function (p) {
      var q = heeled(p, c, s, 0), v = [dot(q, lx), dot(q, ly), dot(q, sun)];
      for (var i = 0; i < 3; i++) {
        lo[i] = Math.min(lo[i], v[i]);
        hi[i] = Math.max(hi[i], v[i]);
      }
    });
    if (!(hi[0] >= lo[0])) return null;
    var ext = Math.max(hi[0] - lo[0], hi[1] - lo[1]) + 2 * SHADOW_MARGIN_M;
    var x0 = (lo[0] + hi[0] - ext) / 2, y0 = (lo[1] + hi[1] - ext) / 2;
    var top = hi[2] + SHADOW_MARGIN_M, deep = hi[2] - lo[2] + 2 * SHADOW_MARGIN_M;
    return {
      rows: [
        [lx[0] / ext, lx[1] / ext, lx[2] / ext, -x0 / ext],
        [ly[0] / ext, ly[1] / ext, ly[2] / ext, -y0 / ext],
        [-sun[0] / deep, -sun[1] / deep, -sun[2] / deep, top / deep],
      ],
      texel: ext / px,
      px: px,
      soft: SHADOW_SOFT_M / ext,
    };
  }

  function now() {
    return root.performance ? root.performance.now() : Date.now();
  }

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

  // -- the sun and its light -------------------------------------------------------------------

  /** The sun's place by the ship's clock (`iso`, the snapshot's `ship_time`) at `latDeg`, for a
   *  ship `eastDeg` east of the clock's meridian: {elevation, azimuth} in radians, the azimuth from
   *  north to the east; `freesail.core.sun`'s working (Spencer's series as NOAA gives them), with
   *  the azimuth that module does not need. The page gives it her reckoning's latitude, a stand-in
   *  for the true sun (app.js, `sunStandIn`). */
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

  /** The light for a sun along `sun` (a unit vector in her own axes, z up), seen at `facing`: the
   *  sky's light on every face (`amb`), the sun's on a face turned to it (`sunCol`), the outlines'
   *  dimming (`lines`), the sea's colour and the sun's glint on it, and the sky's colour for the
   *  SVG behind (`sky`, CSS). All by the sun's height: full day from 3°, the sun's own light from
   *  the horizon, warmer below 25°, the sky warmer below 15° and the sea taking its colour, the
   *  sky's light gone at 7° below (past civil twilight's end; no moon). */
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

  // -- drawing -------------------------------------------------------------------------------

  var shadowSerial = 0;

  /** The view of her for a draw: her parts on the card, her heel, the facing, the view box and
   *  the depths' span, from `boundsOf` as `project` notes them. */
  function viewOf(c, skeleton, mesh, facing, heel) {
    var bv = boundsOf(skeleton, facing, heel);
    // her hull's numbers moved on by as many as the figures before it have grown by since it was
    // laid (a kept hull), the rest's as laid
    var shifts = [mesh.hullIdx.length ? mesh.hullIdx[0] - mesh.hull.base : 0, 0];
    return { parts: [uploaded(c, mesh.hull), uploaded(c, mesh.rest)], shifts: shifts, facing: facing, heel: heel || 0, box: viewBox(bv.bounds), span: [bv.near, bv.far], bounds: bv.bounds };
  }

  /**
   * Draw `skeleton` on `canvas` at `facing` and `heel`. `opts`: `mesh` (this skeleton's, kept
   * between draws while the snapshot is the same), `prev` (the last snapshot's mesh, whose hull
   * is kept: `meshOf`), `pxRatio`, `light` (the sun as a unit vector in her own axes, or none for
   * the stylesheet's flat colours) with her shadows unless `shadow` is false, `noLines`, `mode`
   * (1 the figures' numbers, 2 the depths). The record of what was drawn: {bounds, box, near,
   * far, mesh, light, shadow, ms}; null where the canvas gives no WebGL2 context.
   */
  function render(canvas, skeleton, facing, heel, opts) {
    opts = opts || {};
    var t0 = now();
    var mesh = opts.mesh || meshOf(skeleton, opts, opts.prev);
    var t1 = now();
    var c = contextOf(canvas, opts);
    if (!c) return null;
    if (c.mesh && c.mesh !== mesh) {
      // the last mesh's parts let go from the card, but her hull's where this one keeps it
      [c.mesh.hull, c.mesh.rest].forEach(function (p) {
        if (p === mesh.hull || p === mesh.rest || !p.__on || p.__on.serial !== c.serial) return;
        release(p.__on.list);
        p.__on = null;
      });
    }
    if (!opts.mode) c.mesh = mesh;
    var v = viewOf(c, skeleton, mesh, facing, heel);
    var t2 = now();
    var light = opts.light && !opts.mode ? lightOf(opts.light, facing) : null;
    var shadow = light && opts.shadow !== false ? shadowOf(skeleton, heel, light.sun, opts.shadowPx) : null;
    if (shadow) {
      // the map kept while her mesh, her heel and the sun are as they were: a turn of the view
      // draws no new one
      mesh.__shadowId = mesh.__shadowId || ++shadowSerial;
      shadow.key = [mesh.__shadowId, heel, light.sun.join(","), shadow.px].join("|");
    }
    v.mode = opts.mode || 0;
    v.pxRatio = opts.pxRatio || 1;
    v.light = light;
    v.shadow = shadow;
    v.sea = !!light;
    draw(c, v.parts, v);
    if (opts.finish) c.gl.finish();
    var t3 = now();
    c.last = { skeleton: skeleton, view: v, drawn: ++c.drawn };
    return { bounds: v.bounds, box: v.box, near: v.span[0], far: v.span[1], mesh: mesh, light: light, shadow: !!shadow, ms: { mesh: t1 - t0, upload: t2 - t1, draw: t3 - t2 } };
  }

  /** A framebuffer of `w` by `h` with a colour and a depth of its own, kept on the context by
   *  `key` while its size is the same; no smoothing, so that a pixel holds one figure's number. */
  function target(c, key, w, h) {
    var gl = c.gl, t = c[key];
    if (t && t.w === w && t.h === h) return t;
    if (t) {
      gl.deleteFramebuffer(t.fbo);
      gl.deleteRenderbuffer(t.colour);
      gl.deleteRenderbuffer(t.depth);
    }
    t = { w: w, h: h, fbo: gl.createFramebuffer(), colour: gl.createRenderbuffer(), depth: gl.createRenderbuffer() };
    gl.bindRenderbuffer(gl.RENDERBUFFER, t.colour);
    gl.renderbufferStorage(gl.RENDERBUFFER, gl.RGBA8, w, h);
    gl.bindRenderbuffer(gl.RENDERBUFFER, t.depth);
    gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h);
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.fbo);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, t.colour);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, t.depth);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.bindRenderbuffer(gl.RENDERBUFFER, null);
    c[key] = t;
    return t;
  }

  /** One of the last draw's passes (1 the figures' numbers, 2 the depths) into its framebuffer at
   *  the canvas's size: the framebuffer, bound for reading. */
  function lastPass(c, mode) {
    var gl = c.gl, v = c.last.view, w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
    var t = target(c, "pass" + mode, w, h);
    if (t.drawn !== c.last.drawn) {
      draw(c, v.parts, { facing: v.facing, heel: v.heel, box: v.box, span: v.span, shifts: v.shifts, mode: mode, pxRatio: v.pxRatio, fbo: t.fbo, size: [w, h] });
      t.drawn = c.last.drawn;
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.fbo);
    return t;
  }

  /** The figure under the point `x`, `y` (CSS pixels from the canvas's top left) in the last draw
   *  on `canvas`, from the pass of the figures' numbers: {figure, words}, or null over none. */
  function figureAt(canvas, x, y) {
    var c = canvas.__shipgl;
    if (!c || c.lost || !c.last) return null;
    var gl = c.gl, r = canvas.getBoundingClientRect();
    var px = Math.floor((x * gl.drawingBufferWidth) / Math.max(r.width, 1));
    var py = gl.drawingBufferHeight - 1 - Math.floor((y * gl.drawingBufferHeight) / Math.max(r.height, 1));
    if (px < 0 || py < 0 || px >= gl.drawingBufferWidth || py >= gl.drawingBufferHeight) return null;
    lastPass(c, 1);
    var got = new Uint8Array(4);
    gl.readPixels(px, py, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, got);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    var num = got[0] + 256 * got[1] + 65536 * got[2];
    var f = num > 0 ? c.last.skeleton.figures[num - 1] : null;
    return f ? { figure: f, words: wordsOf(f) } : null;
  }

  /** The hook the depth checker reads: the last draw on `canvas` again as its two passes, each
   *  figure's number and its depth, at the canvas's size: {width, height, ids, depths} (rows
   *  from the bottom, four bytes a pixel: the number, or the depth between `near` and `far` in
   *  24 bits), with the view box and the depths' span. Null with no draw. */
  function passes(canvas) {
    var c = canvas.__shipgl;
    if (!c || c.lost || !c.last) return null;
    var gl = c.gl, w = gl.drawingBufferWidth, h = gl.drawingBufferHeight, out = {};
    [[1, "ids"], [2, "depths"]].forEach(function (m) {
      lastPass(c, m[0]);
      out[m[1]] = new Uint8Array(w * h * 4);
      gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, out[m[1]]);
    });
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    var v = c.last.view;
    out.width = w;
    out.height = h;
    out.box = v.box;
    out.near = v.span[0];
    out.far = v.span[1];
    return out;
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
    pressedOf: pressedOf,
    figureAt: figureAt,
    passes: passes,
    wordsOf: wordsOf,
    boundsOf: boundsOf,
    viewBox: viewBox,
    available: available,
    styleOf: styleOf,
    sunAt: sunAt,
    lightOf: lightOf,
    ruledTriangles: ruledTriangles,
  };
})(window);
