/* The marks and the dangers in sight (package 155), laid for the WebGL view from the solids the
 * game serves with the coast (`marks` in `GET /api/coast`, `freesail/api/viewer_marks.py`): each
 * thing a place in metres north and east of her, a turn, and plain solids about that place, their
 * heights in metres above the water. No name comes with them, and this file knows none: what a
 * thing is, the eye tells by its shape.
 *
 * `lay` puts them into the coast's own mesh (`coastMeshOf`, shipgl.js), so that they are turned,
 * carried, lit, hazed and curved with the land they stand on, in its one draw. `glowsOf` gives the
 * lights burning by night as glows for the view's flashes, each on the game's clock.
 *
 * The solids (x north and y east of the thing's place, before its turn):
 *   turned  a profile [[radius, z], ...] about an upright axis, in `n` sides
 *   block   `size` [along x, along y] and `z` [foot, top], turned by `turn`
 *   gable   a pitched roof over `size`, `z` [eaves, ridge], its ridge along x; `hip` its ends sloped
 *   prism   a plan `pts` between `z` [foot, top], its foot spread by `batter` metres
 *   wall    a wall along `pts` (`closed` or not), `thick`, `teeth` its merlons
 *   bar     a square bar from `a` to `b`, `w` across
 *   crag    a rock of `size` [half length, half breadth], `form` and `seed`, dark to `wet`; `even`
 *           where a building stands on it
 *   hill    ground raised about a thing: `level` so far each way, falling over `run`, ending at `shore`
 *   surf    broken water about `size`
 */
(function (root) {
  "use strict";

  // the colours of things by daylight (judgement, beside the coast's own LAND_COLOUR)
  var COLOURS = {
    granite: [0.6, 0.58, 0.55], limestone: [0.78, 0.74, 0.64], ochre: [0.76, 0.64, 0.47], white: [0.93, 0.92, 0.87],
    marble: [0.9, 0.88, 0.83], brick: [0.62, 0.37, 0.29], tile: [0.65, 0.38, 0.27], slate: [0.35, 0.38, 0.42],
    lead: [0.5, 0.53, 0.56], copper: [0.4, 0.56, 0.5], iron: [0.2, 0.2, 0.21], wood: [0.42, 0.34, 0.26],
    glass: [0.3, 0.37, 0.42], dark: [0.14, 0.13, 0.13], gilt: [0.82, 0.65, 0.28], red: [0.62, 0.2, 0.15],
    canvas: [0.86, 0.82, 0.71], grass: [0.47, 0.5, 0.33], black: [0.25, 0.245, 0.24], rock: [0.45, 0.42, 0.38],
    redrock: [0.56, 0.4, 0.32], chalk: [0.92, 0.91, 0.86], sand: [0.78, 0.7, 0.53], weed: [0.21, 0.2, 0.14],
    foam: [0.93, 0.95, 0.96], land: [0.66, 0.65, 0.6], earth: [0.6, 0.56, 0.44],
  };
  var TAU = 2 * Math.PI;

  /** A run of numbers from 0 to 1, the same for the same seed. */
  function run(seed) {
    var a = (seed * 2654435761 + 1013904223) >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function shade(c, k) {
    return [Math.min(c[0] * k, 1), Math.min(c[1] * k, 1), Math.min(c[2] * k, 1)];
  }

  /** What lays one thing: its solids' faces, turned by its turn and set at its place, each vertex
   *  as the coast's (FILL_LAYOUT, shipgl.js) pushed into `fill`. */
  function layer(mark, fill, how) {
    var ct = Math.cos(mark.turn || 0), st = Math.sin(mark.turn || 0), at = mark.at;
    // the ground's own faces are lit by the way they look, as the coast's are (SOLID, shipgl.js), and
    // not turned to the viewer's side
    var out = { top: 0, tris: 0 }, ground = false;

    function point(p, n, c) {
      if (p[2] > out.top) out.top = p[2];
      fill.push([
        p[0] * ct - p[1] * st + at[0], p[0] * st + p[1] * ct + at[1], p[2], c[0], c[1], c[2], 1, 0, 0, 0, 2, 0, 0, 0,
        n[0] * ct - n[1] * st, n[0] * st + n[1] * ct, n[2], ground ? 0 : how,
      ]);
    }
    function tri(a, b, c, col, na, nb, nc) {
      if (na && ground && same(a, b, c)) return; // the rings drawn together at a shore
      if (!na) {
        var u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
        na = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
        if (na[0] * na[0] + na[1] * na[1] + na[2] * na[2] < 1e-12) return; // no face at all
      }
      point(a, na, col);
      point(b, nb || na, col);
      point(c, nc || na, col);
      out.tris++;
    }
    function same(a, b, c) {
      var near = function (p, q) { return Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) + Math.abs(p[2] - q[2]) < 1e-3; };
      return near(a, b) || near(b, c) || near(a, c);
    }
    function quad(a, b, c, d, col) {
      tri(a, b, c, col);
      tri(a, c, d, col);
    }

    /** A solid's own place and turn: a point of it to the thing's. */
    function placed(s) {
      var c = Math.cos(s.turn || 0), n = Math.sin(s.turn || 0), o = s.at || [0, 0];
      return function (x, y, z) {
        return [x * c - y * n + o[0], x * n + y * c + o[1], z];
      };
    }

    var LAY = {
      turned: function (s, col) {
        var P = placed(s), n = s.n || 16, round = n > 8, prof = s.profile;
        for (var k = 0; k + 1 < prof.length; k++) {
          var a = prof[k], b = prof[k + 1], dr = b[0] - a[0], dz = b[1] - a[1];
          for (var i = 0; i < n; i++) {
            var t0 = (i / n) * TAU, t1 = ((i + 1) / n) * TAU;
            var p = function (r, t, z) { return P(r * Math.cos(t), r * Math.sin(t), z); };
            var o = P(0, 0, 0);
            // across a round face the light runs on unbroken
            var nn = function (t) {
              var q = P(dz * Math.cos(t), dz * Math.sin(t), -dr);
              return [q[0] - o[0], q[1] - o[1], -dr];
            };
            var n0 = round ? nn(t0) : null, n1 = round ? nn(t1) : null;
            if (a[0] > 0) tri(p(a[0], t0, a[1]), p(a[0], t1, a[1]), p(b[0], t1, b[1]), col, n0, n1, n1);
            if (b[0] > 0) tri(p(a[0], t0, a[1]), p(b[0], t1, b[1]), p(b[0], t0, b[1]), col, n0, n1, n0);
          }
        }
      },
      block: function (s, col) {
        var P = placed(s), x = s.size[0] / 2, y = s.size[1] / 2, lo = s.z[0], hi = s.z[1];
        var c = [[-x, -y], [x, -y], [x, y], [-x, y]];
        for (var i = 0; i < 4; i++) {
          var a = c[i], b = c[(i + 1) % 4];
          quad(P(a[0], a[1], lo), P(b[0], b[1], lo), P(b[0], b[1], hi), P(a[0], a[1], hi), col);
        }
        quad(P(-x, -y, hi), P(x, -y, hi), P(x, y, hi), P(-x, y, hi), col);
      },
      gable: function (s, col) {
        var P = placed(s), x = s.size[0] / 2, y = s.size[1] / 2, lo = s.z[0], hi = s.z[1];
        var rx = s.hip ? Math.max(x - y, 0) : x, ends = s.hip ? col : COLOURS[s.ends] || col;
        quad(P(-x, -y, lo), P(x, -y, lo), P(rx, 0, hi), P(-rx, 0, hi), col);
        quad(P(x, y, lo), P(-x, y, lo), P(-rx, 0, hi), P(rx, 0, hi), col);
        tri(P(x, -y, lo), P(x, y, lo), P(rx, 0, hi), ends);
        tri(P(-x, y, lo), P(-x, -y, lo), P(-rx, 0, hi), ends);
      },
      prism: function (s, col) {
        var P = placed(s), lo = s.z[0], hi = s.z[1], m = s.batter || 0, n = s.pts.length, top = COLOURS[s.top] || col;
        var foot = s.pts.map(function (p) {
          var r = Math.hypot(p[0], p[1]) || 1;
          return [p[0] * (1 + m / r), p[1] * (1 + m / r)];
        });
        for (var i = 0; i < n; i++) {
          var j = (i + 1) % n, a = s.pts[i], b = s.pts[j];
          quad(P(foot[i][0], foot[i][1], lo), P(foot[j][0], foot[j][1], lo), P(b[0], b[1], hi), P(a[0], a[1], hi), col);
          tri(P(0, 0, hi), P(a[0], a[1], hi), P(b[0], b[1], hi), top);
        }
      },
      wall: function (s, col) {
        var n = s.pts.length, last = s.closed ? n : n - 1, w = s.thick || 1;
        for (var i = 0; i < last; i++) {
          var a = s.pts[i], b = s.pts[(i + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy);
          if (len < 0.01) continue;
          var turn = Math.atan2(dy, dx), mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
          LAY.block({ at: mid, size: [len + w * 0.9, w], z: s.z, turn: turn }, col);
          if (!s.teeth) continue;
          // the merlons, half the wall's run, no wider than a man and a half
          var count = Math.max(2, Math.round(len / (2 * s.teeth)));
          for (var k = 0; k < count; k++) {
            var f = (k + 0.5) / count;
            LAY.block({ at: [a[0] + dx * f, a[1] + dy * f], size: [len / count / 2, w], z: [s.z[1], s.z[1] + 0.8 * s.teeth], turn: turn }, col);
          }
        }
      },
      bar: function (s, col) {
        var a = s.a, b = s.b, w = s.w / 2, d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(d[0], d[1], d[2]) || 1;
        d = [d[0] / l, d[1] / l, d[2] / l];
        var u = Math.abs(d[2]) > 0.9 ? [1, 0, 0] : [0, 0, 1];
        var r = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]], rl = Math.hypot(r[0], r[1], r[2]);
        r = [r[0] / rl, r[1] / rl, r[2] / rl];
        var q = [r[1] * d[2] - r[2] * d[1], r[2] * d[0] - r[0] * d[2], r[0] * d[1] - r[1] * d[0]];
        var c = [[-w, -w], [w, -w], [w, w], [-w, w]];
        var p = function (e, k) {
          return [0, 1, 2].map(function (i) { return e[i] + r[i] * c[k][0] + q[i] * c[k][1]; });
        };
        for (var i = 0; i < 4; i++) quad(p(a, i), p(a, (i + 1) % 4), p(b, (i + 1) % 4), p(b, i), col);
        quad(p(b, 0), p(b, 1), p(b, 2), p(b, 3), col);
      },
      crag: crag,
      hill: hill,
      surf: surf,
    };

    // how much of its foot's breadth a rock keeps at the share `t` of its height: [along, across]
    var FORMS = {
      stack: function (t) { var r = 1 - 0.34 * t - 2.2 * Math.max(t - 0.86, 0); return [r, r]; },
      cone: function (t) { var r = 1 - 0.93 * Math.pow(t, 0.85); return [r, r]; },
      dome: function (t) { var r = Math.sqrt(1 - 0.96 * t * t); return [r, r]; },
      table: function (t) { var r = 1 - 0.2 * t; return [r, r]; },
      ridge: function (t) { return [1 - 0.5 * t, 1 - 0.88 * Math.pow(t, 0.8)]; },
      low: function (t) { var r = 1 - 0.62 * t * t - 0.12 * t; return [r, r]; },
    };

    /** A rock: rings of points up its height, each thrown a little off its form, its beds stepped,
     *  every face flat; its summit at the height served and no point above it. */
    function crag(s, col) {
      var P = placed(s), rnd = run(s.seed || 1), a = s.size[0], b = s.size[1], lo = s.z[0], hi = s.z[1], tall = hi - lo;
      var n = s.n || 16, m = Math.max(3, Math.min(12, Math.round(n / 3))), form = FORMS[s.form] || FORMS.stack, wet = s.wet || 0;
      // one that a building stands on (`even`) keeps near its size to its top, and is thrown the less
      var rough = s.even ? 0.35 : 1;
      if (s.even) form = function (t) { return [1 - 0.1 * t, 1 - 0.1 * t]; };
      var p1 = rnd() * TAU, p2 = rnd() * TAU, lean = [(rnd() - 0.5) * 0.25 * a * rough, (rnd() - 0.5) * 0.25 * b * rough];
      var col0 = [], rings = [], i, k;
      for (i = 0; i < n; i++) {
        var t = (i / n) * TAU;
        col0.push(1 + rough * (0.14 * Math.sin(2 * t + p1) + 0.1 * Math.sin(3 * t + p2) + 0.22 * (rnd() - 0.5)));
      }
      for (k = 0; k < m; k++) {
        var up = k / m, f = form(up), ring = [], bed = 1 + 0.1 * rough * (rnd() - 0.5);
        for (i = 0; i < n; i++) {
          var th = ((i + 0.3 * (rnd() - 0.5)) / n) * TAU, r = col0[i] * bed * (1 + 0.16 * rough * (rnd() - 0.5));
          var z = k ? lo + tall * Math.min(up + (0.7 * (rnd() - 0.5)) / m, 0.97) : lo;
          ring.push(P(a * f[0] * r * Math.cos(th) + lean[0] * up, b * f[1] * r * Math.sin(th) + lean[1] * up, z));
        }
        rings.push(ring);
      }
      var weed = COLOURS.weed, beds = [0, 1, 2, 3, 4, 5, 6, 7].map(function (j) { return 0.86 + 0.03 * j + 0.14 * (rnd() - 0.5); });
      function stone(q, w, e) {
        var z = (q[2] + w[2] + e[2]) / 3;
        // weed below the tide's line; above it the stone, bed upon bed a little paler or darker
        return z < wet ? shade(weed, 0.85 + 0.4 * rnd()) : shade(col, beds[Math.max(0, Math.min(7, Math.floor((8 * (z - lo)) / tall)))] * (0.88 + 0.22 * rnd()));
      }
      function face(q, w, e) { tri(q, w, e, stone(q, w, e)); }
      for (k = 0; k + 1 < m; k++) {
        for (i = 0; i < n; i++) {
          var j = (i + 1) % n, A = rings[k][i], B = rings[k][j], C = rings[k + 1][j], D = rings[k + 1][i];
          if (rnd() < 0.5) {
            face(A, B, C);
            face(A, C, D);
          } else {
            face(A, B, D);
            face(B, C, D);
          }
        }
      }
      var summit = P(lean[0] + 0.2 * (rnd() - 0.5) * a * form(1)[0], lean[1] + 0.2 * (rnd() - 0.5) * b * form(1)[1], hi);
      for (i = 0; i < n; i++) face(rings[m - 1][i], rings[m - 1][(i + 1) % n], summit);
    }

    /** Ground raised under a thing: level each way as far as `level` says, its brow uneven beyond
     *  that, then falling by spurs and hollows over `run` metres to the land about it; and where the
     *  land ends first (`shore`, each way), ending there in a cliff. Lit across its slopes unbroken,
     *  as the coast's mesh is, its cliffs each by its own face; in the stand-in's colour flat, as
     *  the stand-in is. */
    function hill(s, col) {
      var P = placed(s), rnd = run((s.seed || 1) + 331), n = s.level.length, m = 8, lo = s.z[0], rise = s.z[1] - lo;
      var flat = s.c === "land", ph = [rnd() * TAU, rnd() * TAU, rnd() * TAU, rnd() * TAU], grid = [], cut = [], k, i;
      for (k = 0; k <= m + 1; k++) grid.push([]);
      for (i = 0; i < n; i++) {
        var t = (i / n) * TAU, end = s.shore ? s.shore[i] : Infinity;
        // a spur runs out farther and stands fuller than the hollow beside it
        var spur = 0.5 * Math.sin(2 * t + ph[0]) + 0.3 * Math.sin(3 * t + ph[1]) + 0.2 * Math.sin(5 * t + ph[2]);
        var brow = s.level[i] * (1 + 0.1 * (1 + Math.sin(3 * t + ph[3]) * Math.cos(2 * t + ph[1])));
        var out = s.run * (1 + 0.34 * spur);
        cut.push(end < brow + out);
        for (k = 0; k <= m + 1; k++) {
          // the brow, the slope's rings, and last the foot, under the slope's end or the cliff's
          var r = Math.min(brow + out * Math.min(k / m, 1), end), u = Math.max(r - brow, 0) / out;
          var down = Math.pow(u, 1.15 + 0.35 * spur), rough = 0.07 * Math.sin(4 * t + 5 * u + ph[3]) * Math.sin(Math.PI * u);
          var z = k > m ? lo : lo + rise * Math.min(1, Math.max(0, 0.5 + 0.5 * Math.cos(Math.PI * down) + rough));
          grid[k].push(P(r * Math.cos(t), r * Math.sin(t), z));
        }
      }
      function normal(a, b) {
        if (flat) return [0, 0, 1];
        var q = grid[Math.min(a + 1, m)][b], w = grid[Math.max(a - 1, 0)][b], e = grid[a][(b + 1) % n], f = grid[a][(b + n - 1) % n];
        var x = cross([q[0] - w[0], q[1] - w[1], q[2] - w[2]], [e[0] - f[0], e[1] - f[1], e[2] - f[2]]);
        var l = Math.hypot(x[0], x[1], x[2]);
        if (l < 1e-6) return [0, 0, 1]; // the rings drawn together at a shore
        return x[2] < 0 ? [-x[0] / l, -x[1] / l, -x[2] / l] : [x[0] / l, x[1] / l, x[2] / l]; // the side toward the sky
      }
      function cross(u, v) {
        return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      }
      var top = P(0, 0, s.z[1]);
      ground = true;
      for (i = 0; i < n; i++) {
        var j = (i + 1) % n;
        tri(top, grid[0][i], grid[0][j], col, [0, 0, 1]);
        for (k = 0; k < m; k++) {
          var na = normal(k, i), nb = normal(k, j), nc = normal(k + 1, j), nd = normal(k + 1, i);
          tri(grid[k][i], grid[k][j], grid[k + 1][j], col, na, nb, nc);
          tri(grid[k][i], grid[k + 1][j], grid[k + 1][i], col, na, nc, nd);
        }
        if (!cut[i] && !cut[j]) continue;
        // the cliff, its face to the sea
        var A = grid[m][i], B = grid[m][j], C = grid[m + 1][j], D = grid[m + 1][i], o = P(0, 0, 0);
        var face = flat ? [0, 0, 1] : [B[1] - A[1], A[0] - B[0], 0];
        if (!flat && face[0] * (A[0] - o[0]) + face[1] * (A[1] - o[1]) < 0) face = [-face[0], -face[1], 0];
        tri(A, B, C, col, face);
        tri(A, C, D, col, face);
      }
      ground = false;
    }

    /** Broken water about a rock: short crests, here and not there, the higher the more
     *  sea; lit from above whichever way they face, as foam is. */
    function surf(s, col) {
      var P = placed(s), rnd = run((s.seed || 1) + 977), a = s.size[0], b = s.size[1], high = s.high, n = s.n || 18;
      for (var i = 0; i < n; i++) {
        if (rnd() > 0.75) continue;
        var t0 = ((i + 0.3 * rnd()) / n) * TAU, t1 = t0 + ((0.8 + 0.7 * rnd()) / n) * TAU;
        var r0 = 0.94 + 0.1 * rnd(), wide = (0.6 + 1.3 * rnd()) * (0.7 + high), h = high * (0.35 + 0.65 * rnd());
        var p = function (t, out, z) { return P((a * r0 + out) * Math.cos(t), (b * r0 + out) * Math.sin(t), z); };
        var up = [0, 0, 1], tm = (t0 + t1) / 2, c = shade(col, 0.9 + 0.12 * rnd());
        tri(p(t0, 0, 0.03), p(tm, wide * 0.45, h), p(tm, wide * -0.3, 0.03), c, up);
        tri(p(tm, wide * -0.3, 0.03), p(tm, wide * 0.45, h), p(t1, 0, 0.03), c, up);
        tri(p(t0, 0, 0.03), p(tm, wide, 0.03), p(tm, wide * 0.45, h), c, up);
        tri(p(tm, wide, 0.03), p(t1, 0, 0.03), p(tm, wide * 0.45, h), c, up);
      }
    }

    (mark.solids || []).forEach(function (s) {
      var lays = LAY[s.t];
      if (lays) lays(s, COLOURS[s.c] || COLOURS.granite);
    });
    return out;
  }

  /** The things served with the coast (`served.marks`) laid into its mesh's faces (`fill`), `how`
   *  the way a solid face is lit: {top, reach, tris}, the highest of them, the farthest from where
   *  they were read, and their faces' count; null where none is served. */
  function lay(served, fill, how) {
    if (!served || !served.marks || !served.marks.length) return null;
    var out = { top: 0, reach: 0, tris: 0 };
    served.marks.forEach(function (mark) {
      var got = layer(mark, fill, how);
      (mark.lights || []).forEach(function (q) { got.top = Math.max(got.top, q.at[2]); });
      out.top = Math.max(out.top, got.top);
      out.reach = Math.max(out.reach, Math.hypot(mark.at[0], mark.at[1]) + 200);
      out.tris += got.tris;
    });
    return out;
  }

  // The lights by night. A light far off is a point to the eye, its flame far under what the eye
  // tells apart: it is drawn as wide an angle whatever its distance, LIGHT_RAD across its heart
  // and wider the brighter it is from here (`bright`, as served: 0 at its range's end)
  // (judgement: a light at the end of its range is a spark, one close to a small star).
  var LIGHT_RAD = [0.0013, 0.0038], LIGHT_LEAST = 0.45;
  var LAMP = [1.0, 0.82, 0.5], FIRE = [1.0, 0.58, 0.24];

  /** How bright a light of this show is at the game's time `t`, 0 to 1: steady; a fire's, never
   *  quite still; or a turning light's (`every` seconds from flash to flash), which swells,
   *  fades and is gone for a while. */
  function shownAt(q, t) {
    if (q.every) return Math.pow(Math.max(-Math.cos(TAU * ((t / q.every) % 1)), 0), 2);
    if (q.fire) return 0.82 + 0.1 * Math.sin(1.9 * t) + 0.08 * Math.sin(5.3 * t + 1);
    return 1;
  }

  /** The glows of the lights in sight for this draw (`opts`: `render`'s, shipgl.js), as its
   *  flashes are given: in her own axes, glowing alone. */
  function glowsOf(opts, heel) {
    var coast = opts.coast, out = [];
    if (!coast || !coast.served || !coast.served.marks) return out;
    var t = opts.cloth && typeof opts.cloth.t === "number" ? opts.cloth.t : coast.served.tick;
    // the glass spreads two lights apart and brings them nearer, and a flame stays all but a point
    var glass = opts.deck && opts.deck.glass ? Math.pow(root.ShipGL.GLASS_POWERS[opts.deck.glass - 1], -0.75) : 1;
    var frame = { heading: coast.turn, at: [coast.at[0], coast.at[1], -(opts.heave || 0)] };
    coast.served.marks.forEach(function (mark) {
      (mark.lights || []).forEach(function (q) {
        var shown = shownAt(q, t);
        if (shown < 0.01) return;
        var c = Math.cos(mark.turn || 0), s = Math.sin(mark.turn || 0);
        var p = [q.at[0] * c - q.at[1] * s + mark.at[0], q.at[0] * s + q.at[1] * c + mark.at[1], q.at[2]];
        var far = Math.max(Math.hypot(p[0] + coast.at[0], p[1] + coast.at[1]), 1);
        // before its own lantern's glass, on her side of it
        var near = Math.min(4, far / 4) / far;
        p = [p[0] * (1 - near), p[1] * (1 - near), p[2]];
        var close = q.bright || 0;
        out.push({
          at: root.ShipGL.intoHers(p, frame, heel),
          radius: glass * far * (LIGHT_RAD[0] + (LIGHT_RAD[1] - LIGHT_RAD[0]) * close * close),
          strength: shown * (LIGHT_LEAST + (1 - LIGHT_LEAST) * Math.sqrt(close)),
          colour: q.fire ? FIRE : LAMP,
          glowOnly: true,
        });
      });
    });
    return out;
  }

  root.ShipMarks = { lay: lay, glowsOf: glowsOf, shownAt: shownAt, COLOURS: COLOURS };
})(window);
