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

  /** Triangles [i, j, k] of a 3D outline by ear clipping in its own plane (Newell's normal). */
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
    var idx = [];
    for (var k = 0; k < n; k++) idx.push(k);
    if (s < 0) idx.reverse();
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
      if (best < 0) break;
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
  // layer, figure's number). A stroke vertex: its segment's ends a (3) and b (3), which end and
  // which side (2), its width in pixels (1), colour (4), outward (3), flags (4).
  var FILL_FLOATS = 14, STROKE_FLOATS = 20;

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
      var sea = f.sea ? 1 : 0;
      var layer = f.kind === "hull" ? HULL_LAYER[f.part] || 0 : 0;
      if (f.kind === "flag") layer = FLAG_LAYER * (Number(String(f.id).slice(String(f.of).length + 1)) || 0);
      function fv(p, i, col) {
        fill.push([p[0], p[1], p[2], col[0], col[1], col[2], col[3] * st.opacity, out[0], out[1], out[2], uprightAt(f, i), sea, layer, num]);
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
        if (st.fill && S) {
          var g = [];
          for (var i = 0; i <= GRID; i++) {
            g.push([]);
            for (var j = 0; j <= GRID; j++) g[i].push(S(i / GRID, j / GRID));
          }
          for (var a = 0; a < GRID; a++) for (var b = 0; b < GRID; b++) {
            var p00 = g[a][b], p10 = g[a + 1][b], p11 = g[a + 1][b + 1], p01 = g[a][b + 1];
            fv(p00, 0, st.fill); fv(p10, 0, st.fill); fv(p11, 0, st.fill);
            fv(p00, 0, st.fill); fv(p11, 0, st.fill); fv(p01, 0, st.fill);
          }
        }
        var ring = sampled(path, GRID);
        if (st.fill && !S) {
          earClip(ring).forEach(function (t) {
            fv(ring[t[0]], 0, st.fill); fv(ring[t[1]], 0, st.fill); fv(ring[t[2]], 0, st.fill);
          });
        }
        outline(ring, false, OUTLINE_LAYER);
        return;
      }
      var pts = f.pts;
      if (!pts || pts.length < 2) return;
      var closed = c[0] === "polygon";
      if (st.fill && closed && pts.length >= 3) {
        trianglesOf(pts).forEach(function (t) {
          fv(pts[t[0]], t[0], st.fill); fv(pts[t[1]], t[1], st.fill); fv(pts[t[2]], t[2], st.fill);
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
    "uniform vec2 uTurn; uniform vec3 uAt; uniform float uEye;",
    "vec3 heelP(vec3 p, float up) { float c = up > 0.5 ? 1.0 : uHeel.x; float s = up > 0.5 ? 0.0 : uHeel.y;",
    "  return vec3(p.x, p.y * c + p.z * s, -p.y * s + p.z * c); }",
    "vec3 turned(vec3 q) { return vec3(q.x * uTurn.x - q.y * uTurn.y, q.x * uTurn.y + q.y * uTurn.x, q.z); }",
    "vec3 world(vec3 p, float up) { return turned(heelP(p, up)) + uAt; }",
    "vec4 place(vec3 p, float up, float layer) { vec3 q = world(p, up); float d = dot(q, uToShip);",
    "  float w = uEye > 0.0 ? (d + uEye) / uEye : 1.0;",
    "  float z = (d - uDepth.x) / (uDepth.y - uDepth.x) * 2.0 - 1.0 - layer * uLayer;",
    "  return vec4(dot(q, uRight) * uNdc.x + uNdc.y * w, -q.z * uNdc.z + uNdc.w * w, z * w, w); }",
    "float culled(vec3 o, float up) { if (dot(o, o) == 0.0) return 0.0;",
    "  return dot(normalize(turned(heelP(o, up > 1.5 ? 1.0 : 0.0))), uToViewer) <= 1e-9 ? 1.0 : 0.0; }",
  ].join("\n");

  var FILL_VS = [
    "#version 300 es",
    "in vec3 aPos; in vec4 aCol; in vec3 aOut; in vec4 aFlags;",
    COMMON,
    "out vec4 vCol; out float vH; out float vZ; out float vSea; out float vCull; flat out float vNum;",
    "void main() { vec3 q = world(aPos, aFlags.x);",
    "  gl_Position = place(aPos, aFlags.x, aFlags.z); vCol = aCol; vH = q.z; vZ = dot(q, uToShip);",
    "  vSea = aFlags.y; vCull = culled(aOut, aFlags.x); vNum = aFlags.w; }",
  ].join("\n");

  // a stroke's quad is laid in the canvas's pixels about its segment as seen, so that its width
  // is the stylesheet's whatever the view's scale (SVG's non-scaling stroke); in perspective,
  // narrower with the distance
  var STROKE_VS = [
    "#version 300 es",
    "in vec3 aA; in vec3 aB; in vec2 aEnd; in float aWidth; in vec4 aCol; in vec3 aOut; in vec4 aFlags;",
    COMMON,
    "out vec4 vCol; out float vH; out float vZ; out float vSea; out float vCull; flat out float vNum;",
    "void main() {",
    "  vec4 a = place(aA, aFlags.x, aFlags.z); vec4 b = place(aB, aFlags.x, aFlags.z);",
    "  vec2 sa = a.xy / a.w; vec2 sb = b.xy / b.w;",
    "  vec2 dir = (sb - sa) * uPx; float len = length(dir);",
    "  dir = len > 1e-6 ? dir / len : vec2(1.0, 0.0); vec2 nrm = vec2(-dir.y, dir.x);",
    "  vec4 at = aEnd.x > 0.5 ? b : a; vec2 s = aEnd.x > 0.5 ? sb : sa;",
    "  float half_w = 0.5 * aWidth * uPxRatio / (uEye > 0.0 ? at.w : 1.0);",
    "  vec2 off = nrm * aEnd.y * half_w + dir * (aEnd.x > 0.5 ? half_w : -half_w);",
    "  gl_Position = vec4((s + off / uPx) * at.w, at.z, at.w);",
    "  vec3 q = world(aEnd.x > 0.5 ? aB : aA, aFlags.x); vH = q.z; vZ = dot(q, uToShip); vSea = aFlags.y;",
    "  vCol = aCol; vCull = culled(aOut, aFlags.x); vNum = aFlags.w; }",
  ].join("\n");

  // the look (colour), each figure by its number (ids) and its depth in metres along the view,
  // between the near and far planes, packed in 24 bits and taken before any layer's nudge (depth):
  // the last two for the pilot's measures against the depth checker
  var FS = [
    "#version 300 es",
    "precision highp float;",
    "in vec4 vCol; in float vH; in float vZ; in float vSea; in float vCull; flat in float vNum;",
    "uniform int uMode; uniform vec2 uDepth; out vec4 outColour;",
    "void main() { if (vCull > 0.5) discard; if (vSea > 0.5 && vH < 0.0) discard;",
    "  if (uMode == 1) { float n = vNum; outColour = vec4(mod(n, 256.0), mod(floor(n / 256.0), 256.0),",
    "    floor(n / 65536.0), 255.0) / 255.0; return; }",
    "  if (uMode == 2) { float z = floor(clamp((vZ - uDepth.x) / (uDepth.y - uDepth.x), 0.0, 1.0) * 16777215.0);",
    "    outColour = vec4(mod(z, 256.0),",
    "    mod(floor(z / 256.0), 256.0), floor(z / 65536.0), 255.0) / 255.0; return; }",
    "  outColour = vec4(vCol.rgb * vCol.a, vCol.a); }",
  ].join("\n");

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
    fill: [["aPos", 3], ["aCol", 4], ["aOut", 3], ["aFlags", 4]],
    stroke: [["aA", 3], ["aB", 3], ["aEnd", 2], ["aWidth", 1], ["aCol", 4], ["aOut", 3], ["aFlags", 4]],
  };

  /** A context on `canvas` with its programs, kept on the canvas. */
  function contextOf(canvas, opts) {
    if (canvas.__shipgl) return canvas.__shipgl;
    var gl = canvas.getContext("webgl2", { antialias: !(opts && opts.noAntialias), premultipliedAlpha: true, alpha: true, preserveDrawingBuffer: !!(opts && opts.preserve) });
    if (!gl) return null;
    var c = { gl: gl, fill: compile(gl, FILL_VS, FS), stroke: compile(gl, STROKE_VS, FS) };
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
    gl.clearColor(0, 0, 0, 0);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.disable(gl.CULL_FACE);
    var k = Math.min(W / box[2], H / box[3]);
    var ox = (W - box[2] * k) / 2, oy = (H - box[3] * k) / 2;
    // screen x, y (metres) to normalised device coordinates
    var ndc = [(2 * k) / W, (2 * (ox - box[0] * k)) / W - 1, (2 * k) / H, 1 - (2 * (oy - box[1] * k)) / H];
    function uniforms(prog, ship) {
      gl.useProgram(prog);
      gl.uniform3f(gl.getUniformLocation(prog, "uRight"), Math.sin(facing), -Math.cos(facing), 0);
      gl.uniform3f(gl.getUniformLocation(prog, "uToShip"), -Math.cos(facing), -Math.sin(facing), 0);
      gl.uniform3f(gl.getUniformLocation(prog, "uToViewer"), Math.cos(facing), Math.sin(facing), 0);
      gl.uniform2f(gl.getUniformLocation(prog, "uHeel"), Math.cos(ship.heel || 0), Math.sin(ship.heel || 0));
      gl.uniform2f(gl.getUniformLocation(prog, "uTurn"), Math.cos(ship.turn || 0), Math.sin(ship.turn || 0));
      gl.uniform3f(gl.getUniformLocation(prog, "uAt"), ship.at[0], ship.at[1], ship.at[2]);
      gl.uniform1f(gl.getUniformLocation(prog, "uEye"), view.eye || 0);
      gl.uniform4f(gl.getUniformLocation(prog, "uNdc"), ndc[0], ndc[1], -ndc[2], ndc[3]);
      gl.uniform2f(gl.getUniformLocation(prog, "uDepth"), span[0], span[1]);
      gl.uniform1f(gl.getUniformLocation(prog, "uLayer"), (2 * LAYER_M) / (span[1] - span[0]));
      gl.uniform2f(gl.getUniformLocation(prog, "uPx"), W / 2, H / 2);
      gl.uniform1f(gl.getUniformLocation(prog, "uPxRatio"), view.pxRatio || 1);
      gl.uniform1i(gl.getUniformLocation(prog, "uMode"), view.mode || 0);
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
    gl.depthMask(true);
    pass(0);
    pass(1);
    if (!view.mode) {
      // the see-through strokes (the faint lines), left out of the measures
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      pass(2);
    }
    gl.bindVertexArray(null);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
  }

  function now() {
    return root.performance ? root.performance.now() : Date.now();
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
   *  perspective (0: none, the game's view). The view box stays this ship's. */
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
    if (opts.eye) near = Math.max(near, 1 - opts.eye);
    var t2 = now();
    var box = viewBox(bv.bounds);
    draw(c, ships, { facing: facing, box: box, span: [near, far], mode: opts.mode || 0, pxRatio: opts.pxRatio || 1, eye: opts.eye || 0 });
    if (opts.finish) c.gl.finish();
    var t3 = now();
    return { bounds: bv.bounds, box: box, near: near, far: far, mesh: mesh, ms: { mesh: t1 - t0, upload: t2 - t1, draw: t3 - t2 } };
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
  };
})(window);
