/* rigging.js: her standing rigging and her tops, for the WebGL view alone (package 135, the trial
 * of a richer view on the 36-gun frigate; the owner's V-g50). Pure geometry, in her own metres
 * (x ahead, y to starboard, z up from her water), laid from her spars as `Projection.buildSkeleton`
 * has them and from her channels as her file has them (`hull.profile.channels`); a ship whose file
 * gives none is drawn as she was.
 *
 * `of(graph, skeleton)` gives {key, skeleton, faces, ropes}, or null:
 * - `skeleton`: hers with its figures in the same number and order, but each lower mast stood abaft
 *   its topmast's heel, each topmast and the jib boom carried to its own heel (the doublings), and
 *   the old boards of her tops left out (`undrawn`), since `faces` has them whole;
 * - `faces`: convex plane faces {pts, n, cls}: her channels, deadeyes, tops, trestle-trees,
 *   cross-trees and caps;
 * - `ropes`: round things {a, b, r, cls}: shrouds, ratlines, lanyards, chains, futtock shrouds,
 *   catharpins, backstays, stays, bobstays and a top's stanchions.
 *
 * The rules are Steel's (The Elements and Practice of Rigging and Seamanship, 1794, vol. I, the
 * tops, pp. 37-38, and the progressive method of rigging ships, pp. 198-200): the futtock staves as
 * far below the trestle-trees as the cap is above them; the ratlines thirteen inches asunder, the
 * foremost and aftermost shroud left out of the first six and the last six; four pair of topmast
 * shrouds, their plates between the timbers of the top's sides, rattled throughout; the top's rim,
 * its square hole and the rail on its after side. Her own draught gives the channels' places and
 * the number of deadeyes (docs/design/ships-design/pages-zaz2587.md §5.7). What neither gives is
 * judgement, said beside it.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory(require("./projection.js"));
  else root.Rigging = factory(root.Projection);
})(typeof self !== "undefined" ? self : this, function (Projection) {
  "use strict";
  var INCH = 0.0254;
  /** A rope's radius from its girth in inches, as the trade measures it. */
  function girth(inches) { return (inches * INCH) / (2 * Math.PI); }

  var MAST_RADIUS = 1 / 72; // of a stick's whole length: an inch across for each yard of it
  var RATLINE_M = 13 * INCH, RATLINE_R = girth(1.5), LEFT_OUT = 6;
  var TOPMAST_SHROUDS = 4, TOPGALLANT_SHROUDS = 3;
  var TOP_HOLE = [0.2, 0.7], TOP_HOLE_SHARE = 0.4; // the lubber's hole along the top from its after side, and across it
  var RAIL_HIGH_M = 0.95, RIM_M = 0.19, BOARD_M = 0.07;
  var CHANNEL_THICK_M = 0.1, CHANNEL_LEAST_M = 0.55, CLEAR_OF_RAIL_M = 0.12;

  function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function mul(a, k) { return [a[0] * k, a[1] * k, a[2] * k]; }
  function lerp(a, b, t) { return add(a, mul(sub(b, a), t)); }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function len(a) { return Math.hypot(a[0], a[1], a[2]); }
  function unit(a) { var l = len(a) || 1; return mul(a, 1 / l); }
  /** The point of the line a-b at height z. */
  function atZ(a, b, z) { return lerp(a, b, (z - a[2]) / (b[2] - a[2])); }
  function along(points, x, k) {
    if (x <= points[0][0]) return points[0][k];
    for (var i = 1; i < points.length; i++) {
      if (x <= points[i][0]) {
        var p = points[i - 1], q = points[i];
        return p[k] + ((q[k] - p[k]) * (x - p[0])) / (q[0] - p[0] || 1);
      }
    }
    return points[points.length - 1][k];
  }

  function Works() {
    this.faces = [];
    this.ropes = [];
  }
  Works.prototype.face = function (pts, n, cls) { this.faces.push({ pts: pts, n: n, cls: cls }); };
  Works.prototype.rope = function (a, b, r, cls) { this.ropes.push({ a: a, b: b, r: r, cls: cls || "standing" }); };
  /** A block about `c`: its three half-sides as vectors. */
  Works.prototype.block = function (c, hx, hy, hz, cls) {
    var me = this;
    [[hx, hy, hz], [hy, hz, hx], [hz, hx, hy]].forEach(function (q) {
      [1, -1].forEach(function (s) {
        var o = add(c, mul(q[0], s));
        me.face([sub(sub(o, q[1]), q[2]), sub(add(o, q[1]), q[2]), add(add(o, q[1]), q[2]), add(sub(o, q[1]), q[2])], unit(mul(q[0], s)), cls);
      });
    });
  };
  /** A round flat thing (a deadeye) about `c`, its flat side to `n`, `up` across it. */
  Works.prototype.disc = function (c, n, up, r, half, cls) {
    var side = unit(cross(n, up)), v = unit(cross(side, n)), ring = [], N = 10, me = this;
    for (var i = 0; i < N; i++) {
      var a = (2 * Math.PI * i) / N;
      ring.push(add(mul(side, r * Math.cos(a)), mul(v, r * Math.sin(a))));
    }
    [1, -1].forEach(function (s) {
      me.face(ring.map(function (q) { return add(add(c, q), mul(n, s * half)); }), mul(n, s), cls);
    });
    ring.forEach(function (q, k) {
      var p = ring[(k + 1) % N];
      me.face([add(add(c, q), mul(n, half)), add(add(c, p), mul(n, half)), add(add(c, p), mul(n, -half)), add(add(c, q), mul(n, -half))], unit(add(p, q)), cls);
    });
  };
  /** A rope set up by two deadeyes and their lanyard at `foot`, toward `head`: where the rope
   *  begins, over the upper deadeye. */
  Works.prototype.setUp = function (foot, head, r, out) {
    var d = unit(sub(head, foot)), lower = add(foot, mul(d, r)), upper = add(foot, mul(d, 6.2 * r));
    var n = unit(sub(out, mul(d, out[0] * d[0] + out[1] * d[1] + out[2] * d[2]))), side = unit(cross(d, n));
    this.disc(lower, n, d, r, 0.3 * r, "deadeye");
    this.disc(upper, n, d, r, 0.3 * r, "deadeye");
    for (var i = -1; i <= 1; i++) this.rope(add(lower, mul(side, 0.55 * r * i)), add(upper, mul(side, 0.55 * r * i)), 0.09 * r, "lanyard");
    return add(upper, mul(d, r));
  };

  var SOUND = { sound: 1, sprung: 1, fished: 1, strained: 1 };
  /** Whether a spar stands, and all it stands on. */
  function stands(spar) {
    for (var s = spar; s; s = s.parent) if (!SOUND[s.state] || s.housed) return false;
    return !!spar;
  }

  /** The sticks of one mast by class, each with its foot, its head and its radius. */
  function sticksOf(sk, name) {
    var out = {};
    ["mast", "topmast", "topgallant_mast", "royal_mast"].forEach(function (cls) {
      var s = sk.spars[name + "." + cls];
      if (s && stands(s)) out[cls] = { a: s.a, b: s.b, spar: s };
    });
    return out;
  }

  /** Her deadeyes' places along a channel, from its fore end aft, kept clear of her ports: a chain
   *  that would cross a port is moved to its nearer edge. */
  function deadeyesAt(row, n, ports, size, slope, r) {
    var out = [], gap = (row.x_m[1] - row.x_m[0] - 0.3) / (n - 1);
    for (var i = 0; i < n; i++) {
      var x = row.x_m[1] - 0.15 - gap * i;
      (ports || []).forEach(function (p) {
        var down = row.z_m - (p[1] + size[1] / 2), at = x + slope(x) * down, half = size[0] / 2 + 0.12;
        if (Math.abs(at - p[0]) < half) x += (at >= p[0] ? 1 : -1) * (half - Math.abs(at - p[0]));
      });
      out.push(x);
    }
    // no two nearer than their own breadth: those too near shared apart, the crowd's middle kept
    out.sort(function (p, q) { return q - p; });
    for (var pass = 0; pass < 20; pass++) {
      for (i = 1; i < out.length; i++) {
        var short = 2.15 * r - (out[i - 1] - out[i]);
        if (short > 1e-6) { out[i - 1] += short / 2; out[i] -= short / 2; }
      }
    }
    return out;
  }

  function key(graph, sk) {
    var standing = { stay: 1, shroud: 1, backstay: 1 };
    return graph.spars.map(function (s) {
      var r = sk.spars[s.id];
      return r && /mast|bowsprit|boom/.test(s.class) && !/studding/.test(s.class) ? [r.state, r.housed ? 1 : 0].concat((r.head || r.b || []).map(function (q) { return Math.round(q * 1000); })).join(",") : "";
    }).concat(graph.lines.filter(function (l) { return standing[l["class"]]; }).map(function (l) { return (sk.standingStates || {})[l.id] || l.state; })).join(";");
  }

  function rigged(graph, sk) {
    var hull = graph.hull, profile = hull.profile, rows = profile && profile.channels;
    if (!rows || !rows.length) return sk;
    var w = new Works(), moved = {}, sideAt = Projection.drawnSideAt(hull), railAt = Projection.drawnRailAt(hull);
    rows.forEach(function (row) { oneMast(graph, sk, row, w, moved, sideAt, railAt); });
    stays(graph, sk, rows, w, moved);
    headRig(sk, profile, sideAt, w, moved);
    var figures = sk.figures.map(function (f) {
      if (f.kind === "top" && moved[f.id.replace(/\.top$/, "")]) return Object.assign({}, f, { undrawn: true });
      var m = f.kind === "spar" ? moved[f.id] : null;
      return m ? Object.assign({}, f, { pts: m(f.pts, f) }) : f;
    });
    return Object.assign({}, sk, { figures: figures, standing: { key: key(graph, sk), faces: w.faces, ropes: w.ropes } });
  }

  function oneMast(graph, sk, row, w, moved, sideAt, railAt) {
    var name = row.mast, st = sticksOf(sk, name), spec = graph.spars.filter(function (s) { return s.id === name + ".mast"; })[0];
    if (!st.mast || !spec || !spec.top) return;
    var deck = graph.hull.deck_height_m, zTop = deck + spec.top.height_m;
    var low = st.mast, cap = low.b[2], rLow = (cap - low.a[2]) * MAST_RADIUS, rHead = 0.8 * rLow;
    var tm = st.topmast, rTm = tm ? (tm.b[2] - zTop) * MAST_RADIUS : 0.5 * rLow;
    // the lower mast abaft the topmast's heel, which stands before its head, both through the cap
    var back = [-(rHead + 1.1 * rTm), 0, 0];
    moved[name + ".mast"] = function (pts) { return pts.map(function (p) { return add(p, back); }); };
    function axis(z) { return add(atZ(low.a, low.b, z), back); }
    function topmastAt(z) { return tm ? atZ(tm.a, tm.b, z) : atZ(low.a, low.b, z); }
    if (tm) moved[name + ".topmast"] = function (pts) { return pts[0][2] < pts[1][2] ? [topmastAt(zTop - 0.35), pts[1]] : pts; };

    top(w, spec, axis, zTop, rHead);
    // the cap: a block over the two, the lower mast's head let into it and the topmast through it
    var c = lerp(axis(cap), topmastAt(cap), 0.5), long = (len(back) + 2.2 * rHead + 1.3 * rTm) / 2;
    w.block(add(c, [0, 0, -0.55 * rTm]), [long, 0, 0], [0, 1.25 * rHead, 0], [0, 0, 0.75 * rTm], "timber");

    // the lower shrouds and, in the channel's after end, the backstays
    var n = row.shrouds + row.backstays, r = row.deadeye_m / 2, zHead = zTop + 0.3;
    var slope = function (x) { return (x - axis(zHead)[0]) / (zHead - row.z_m); };
    var xs = deadeyesAt(row, n, (graph.hull.profile.ports_m || {}).upper, (graph.hull.profile.port_size_m || {}).upper || [0.9, 0.8], slope, r);
    function outerAt(x) {
      var rail = railAt(x), need = (rHead + (rail.hb + CLEAR_OF_RAIL_M - rHead) * (zHead - row.z_m) / (zHead - rail.z));
      return Math.max(sideAt(x, row.z_m) + CHANNEL_LEAST_M, rail.z > row.z_m ? need : 0);
    }
    var wale = graph.hull.profile.wales_m, wide = 0;
    for (var q = 0; q <= 6; q++) wide = Math.max(wide, outerAt(row.x_m[0] + ((row.x_m[1] - row.x_m[0]) * q) / 6) - sideAt(row.x_m[0] + ((row.x_m[1] - row.x_m[0]) * q) / 6, row.z_m));
    [1, -1].forEach(function (s) {
      function outer(x) { return sideAt(x, row.z_m) + wide; }
      channel(w, row, sideAt, outer, s);
      var shrouds = [];
      xs.forEach(function (x, i) {
        var foot = [x, s * (outer(x) - 0.06), row.z_m + CHANNEL_THICK_M / 2];
        var isShroud = i < row.shrouds, head;
        if (isShroud) {
          head = axis(zHead + 0.03 * i);
          head = [head[0] - 0.02 * i, s * rHead, head[2]];
        } else {
          var k = i - row.shrouds, tg = st.topgallant_mast, last = k === row.backstays - 1 && row.backstays > 3;
          if (!tm || (last && !tg)) return;
          head = last ? add(tg.b, [-0.05, s * 0.06, -0.7]) : add(topmastAt(tg ? tg.a[2] + 0.25 : tm.b[2] - 0.6), [-0.05, s * rTm * 0.8, 0.03 * k]);
        }
        var start = w.setUp(foot, head, isShroud ? r : 0.75 * r, [0, s, 0]);
        w.rope(start, head, girth(isShroud ? row.shroud_in : row.backstay_in));
        // the chain, in the shroud's own line, to its bolt at the upper edge of her wale
        var d = unit(sub(head, foot)), zb = wale ? along(wale, x, 2) + 0.06 : row.z_m - 1.5;
        var bx = foot[0] - (d[0] / d[2]) * (foot[2] - zb), bolt = [bx, s * (sideAt(bx, zb) + 0.04), zb];
        w.rope(foot, bolt, 0.022, "iron");
        if (isShroud) shrouds.push([start, head]);
      });
      if (shrouds.length < 3) return;
      // the futtock stave, as far below the trestle-trees as the cap is above them
      var zf = zTop - (cap - zTop), staff = shrouds.map(function (q) { return atZ(q[0], q[1], zf); });
      strung(w, staff, 0.035);
      rattle(w, shrouds, zf, true);
      for (var c2 = 1; c2 < staff.length - 1 && s > 0; c2 += 2) {
        if (Math.abs(staff[c2][0] - axis(zf)[0]) > rLow) w.rope(staff[c2], [staff[c2][0], -staff[c2][1], staff[c2][2]], girth(3));
      }
      if (tm) topmastRigging(w, spec, st, s, { axis: axis, zTop: zTop, at: topmastAt, r: rTm, staff: staff, row: row });
    });
    if (tm) crossTrees(w, st, topmastAt, rTm);
  }

  function strung(w, pts, r, cls) {
    for (var i = 1; i < pts.length; i++) w.rope(pts[i - 1], pts[i], r, cls);
  }

  /** The ratlines across a gang of shrouds from `zf` down; `leave` the first and last shroud out of
   *  the first six and the last six. */
  function rattle(w, shrouds, zf, leave) {
    var foot = Math.max.apply(null, shrouds.map(function (q) { return q[0][2]; })), rows = Math.floor((zf - foot) / RATLINE_M);
    for (var j = 1; j < rows; j++) {
      var z = zf - j * RATLINE_M, ends = leave && (j <= LEFT_OUT || rows - j <= LEFT_OUT) ? 1 : 0;
      var pts = shrouds.slice(ends, shrouds.length - ends).map(function (q) { return atZ(q[0], q[1], z); });
      strung(w, pts, RATLINE_R, "ratline");
    }
  }

  /** A channel: a plank on edge out from her side, its outer edge her side's own sweep. */
  function channel(w, row, sideAt, outer, s) {
    var N = Math.max(3, Math.round((row.x_m[1] - row.x_m[0]) / 1.2)), t = CHANNEL_THICK_M / 2, pts = [];
    for (var i = 0; i <= N; i++) {
      var x = row.x_m[0] + ((row.x_m[1] - row.x_m[0]) * i) / N;
      pts.push([[x, s * (sideAt(x, row.z_m) - 0.03), row.z_m], [x, s * outer(x), row.z_m]]);
    }
    function up(p, k) { return [p[0], p[1], p[2] + k * t]; }
    for (i = 0; i < N; i++) {
      var a = pts[i], b = pts[i + 1];
      w.face([up(a[0], 1), up(b[0], 1), up(b[1], 1), up(a[1], 1)], [0, 0, 1], "channel");
      w.face([up(a[0], -1), up(b[0], -1), up(b[1], -1), up(a[1], -1)], [0, 0, -1], "channel");
      w.face([up(a[1], 1), up(b[1], 1), up(b[1], -1), up(a[1], -1)], unit([0, s, 0]), "channel");
    }
    [0, N].forEach(function (e) {
      w.face([up(pts[e][0], 1), up(pts[e][1], 1), up(pts[e][1], -1), up(pts[e][0], -1)], [e ? 1 : -1, 0, 0], "channel");
    });
  }

  /** A lower mast's top: its boards about the square hole, its rim, its timbers, the trestle-trees
   *  and cross-trees under it, the mast's cheeks, and the rail on its after side. */
  function top(w, spec, axis, zTop, rHead) {
    var t = spec.top, at = axis(zTop), L = t.length_m, B = t.breadth_m, out = Projection.topOutline(t);
    var x0 = out[0][0], hx = [x0 + TOP_HOLE[0] * L, x0 + TOP_HOLE[1] * L], hy = TOP_HOLE_SHARE * B / 2;
    var half = function (x) { // her half breadth at x along the top's outline
      var side = out.slice(1).filter(function (p) { return p[1] >= -1e-9; });
      for (var i = 1; i < side.length; i++) if (x <= side[i][0]) return side[i - 1][1] + ((side[i][1] - side[i - 1][1]) * (x - side[i - 1][0])) / (side[i][0] - side[i - 1][0] || 1);
      return 0;
    };
    function p(x, y, dz) { return [at[0] + x, y, zTop + dz]; }
    var xs = [x0, hx[0], hx[1]].concat(out.slice(2).map(function (q) { return q[0]; }).filter(function (x) { return x > hx[0]; })).sort(function (a, b) { return a - b; });
    [[0, 1], [-BOARD_M, -1]].forEach(function (lay) {
      for (var i = 1; i < xs.length; i++) {
        var a = xs[i - 1], b = xs[i];
        if (b - a < 1e-6) continue;
        var inHole = a >= hx[0] - 1e-9 && b <= hx[1] + 1e-9;
        [1, -1].forEach(function (s) {
          var y0 = inHole ? hy : 0;
          w.face([p(a, s * y0, lay[0]), p(b, s * y0, lay[0]), p(b, s * half(b), lay[0]), p(a, s * half(a), lay[0])], [0, 0, lay[1]], "boards");
        });
      }
    });
    // the hole's edges, and the rim round all, a board on edge
    [1, -1].forEach(function (s) {
      w.face([p(hx[0], s * hy, 0), p(hx[1], s * hy, 0), p(hx[1], s * hy, -BOARD_M), p(hx[0], s * hy, -BOARD_M)], [0, -s, 0], "timber");
      w.face([p(hx[s > 0 ? 1 : 0], -hy, 0), p(hx[s > 0 ? 1 : 0], hy, 0), p(hx[s > 0 ? 1 : 0], hy, -BOARD_M), p(hx[s > 0 ? 1 : 0], -hy, -BOARD_M)], [-s, 0, 0], "timber");
    });
    out.forEach(function (q, i) {
      var r = out[(i + 1) % out.length], n = unit([r[1] - q[1], -(r[0] - q[0]), 0]);
      if (n[0] * (q[0] + r[0] - 2 * (x0 + L / 2)) + n[1] * (q[1] + r[1]) < 0) n = mul(n, -1);
      w.face([p(q[0], q[1], 0.06), p(r[0], r[1], 0.06), p(r[0], r[1], 0.06 - RIM_M), p(q[0], q[1], 0.06 - RIM_M)], n, "timber");
    });
    // the trestle-trees fore and aft, the cross-trees athwart, and the cheeks that bear them
    var d = 0.55 * 2 * rHead, xm = (hx[0] + hx[1]) / 2;
    [1, -1].forEach(function (s) {
      w.block(p(xm, s * (rHead + 0.3 * d), -BOARD_M - d / 2), [0.42 * L, 0, 0], [0, 0.3 * d, 0], [0, 0, d / 2], "timber");
      w.block(add(axis(zTop - d - 1.1), [0.12, s * rHead * 1.05, 0]), [1.15 * rHead, 0, 0], [0, 0.1, 0], [0, 0, 1.1], "timber");
    });
    [hx[0] - 0.05, hx[1] + 0.05].forEach(function (x) {
      w.block(p(x, 0, -BOARD_M - 0.1), [0.3 * d, 0, 0], [0, 0.46 * B, 0], [0, 0, 0.1], "timber");
    });
    // the rail on the after side: four stanchions and a rail its whole breadth
    for (var k = 0; k < 4; k++) {
      var y = (-0.5 + (k + 0.15) / 3.3) * B;
      w.rope(p(x0 + 0.08, y, 0), p(x0 + 0.08, y, RAIL_HIGH_M), 0.032, "timber");
    }
    w.block(p(x0 + 0.08, 0, RAIL_HIGH_M), [0.045, 0, 0], [0, 0.49 * B, 0], [0, 0, 0.055], "timber");
  }

  /** On side `s`: the topmast's shrouds from her top's edge to the topmast's head, rattled, and the
   *  futtock shrouds from their plates to the stave; and the topgallant's through the cross-trees. */
  function topmastRigging(w, spec, st, s, o) {
    var t = spec.top, at = o.axis(o.zTop), x0 = Projection.topOutline(t)[0][0], r = 0.72 * (o.row.deadeye_m / 2);
    var tg = st.topgallant_mast, zHead = tg ? tg.a[2] + 0.15 : st.topmast.b[2] - 0.6, gang = [];
    for (var i = 0; i < TOPMAST_SHROUDS; i++) {
      var x = at[0] + x0 + t.length_m * (0.62 - (0.5 * i) / (TOPMAST_SHROUDS - 1)), y = s * (t.breadth_m / 2 - 4.5 * INCH);
      var head = add(o.at(zHead + 0.025 * i), [0, s * 0.85 * o.r, 0]), foot = [x, y, o.zTop + 0.06];
      var start = w.setUp(foot, head, r, [0, s, 0]);
      w.rope(start, head, girth(o.row.topmast_shroud_in));
      gang.push([start, head]);
      var to = o.staff[Math.round(((i + 0.5) * (o.staff.length - 1)) / TOPMAST_SHROUDS)];
      w.rope([x, y, o.zTop - 0.1], to, girth(o.row.topmast_shroud_in));
    }
    var zs = zHead - (st.topmast.b[2] - zHead) - 0.6, staff = gang.map(function (q) { return atZ(q[0], q[1], zs); });
    strung(w, staff, 0.025);
    rattle(w, gang, zs, false);
    if (!tg) return;
    for (i = 0; i < TOPGALLANT_SHROUDS; i++) {
      var arm = crossTreeEnd(st, o.at, i, s), up = add(tg.b, [0, s * 0.07, -0.75 + 0.02 * i]);
      w.rope(arm, up, girth(3));
      w.rope(arm, staff[Math.min(i, staff.length - 1)], girth(3));
    }
  }

  // the topmast's cross-trees (judgement): three, as long as the topgallant shrouds want to spread
  function crossTreeEnd(st, at, i, s) {
    var tg = st.topgallant_mast, c = at(tg.a[2]), reach = 0.075 * (st.topmast.b[2] - st.topmast.a[2]);
    return [c[0] + 0.55 - 0.55 * i, s * (reach + 0.12 * i), tg.a[2]];
  }
  function crossTrees(w, st, at, r) {
    var tg = st.topgallant_mast;
    if (!tg) return;
    for (var i = 0; i < TOPGALLANT_SHROUDS; i++) {
      var e = crossTreeEnd(st, at, i, 1);
      w.block([e[0], 0, e[2]], [0.05, 0, 0], [0, e[1], 0], [0, 0, 0.05], "timber");
    }
    var c = at(tg.a[2] - 0.12);
    [1, -1].forEach(function (s) { w.block([c[0], s * (r + 0.04), c[2]], [0.75, 0, 0], [0, 0.05, 0], [0, 0, 0.09], "timber"); });
    var b = st.topmast.b;
    w.block([b[0] - 0.02, 0, b[2] - 0.1], [2 * r, 0, 0], [0, 1.1 * r, 0], [0, 0, 0.11], "timber");
    if (st.royal_mast) w.block([tg.b[0], 0, tg.b[2] - 0.05], [0.16, 0, 0], [0, 0.1, 0], [0, 0, 0.06], "timber");
  }

  /** Her stays, each on the line its own sail is hanked to (`skeleton.stays`); of two on one line
   *  the one that carries none goes from the eyes of the shrouds, beside the mast ahead. */
  var STAY_R = { mast: girth(15), topmast: girth(7.5), topgallant_mast: girth(3.5), royal_mast: girth(2.5) };
  function stays(graph, sk, rows, w) {
    var carries = {}, seen = {};
    graph.sails.forEach(function (s) { if (s.roles && s.roles.stay) carries[s.roles.stay] = true; });
    graph.lines.filter(function (l) { return l["class"] === "stay" && sk.stays[l.id]; })
      .sort(function (p, q) { return (carries[q.id] ? 1 : 0) - (carries[p.id] ? 1 : 0); })
      .forEach(function (l) {
        var spar = sk.spars[l.of], line = sk.stays[l.id];
        if (!spar || !stands(spar) || l.state === "parted") return;
        var k = line.head.concat(line.foot).map(function (q) { return q.toFixed(2); }).join(",");
        var head = line.head, foot = line.foot;
        if (seen[k]) {
          head = add(head, [0, 0, spar.cls === "mast" ? -3.2 : -0.5]);
          foot = add(foot, spar.cls === "mast" ? [0.6, 0.45, 0.9] : [0, 0.25, 0]);
        }
        seen[k] = true;
        w.rope(foot, head, carries[l.id] && spar.cls === "mast" ? girth(9) : STAY_R[spar.cls] || girth(4));
      });
  }

  /** Her head: the jib boom's heel upon the bowsprit and through its cap, the bobstays, and the
   *  bowsprit's shrouds. */
  function headRig(sk, profile, sideAt, w, moved) {
    var bow = sk.spars.bowsprit, jib = sk.spars.jib_boom;
    if (!bow || !SOUND[bow.state]) return;
    var d = unit(sub(bow.b, bow.a)), up = unit(cross(d, [0, 1, 0])), rb = len(sub(bow.b, bow.a)) * MAST_RADIUS;
    if (up[2] < 0) up = mul(up, -1);
    if (jib && SOUND[jib.state]) {
      var e = sub(jib.b, jib.a), rj = len(e) * 1.5 * MAST_RADIUS;
      var heel = add(add(bow.b, mul(d, -0.5 * len(e))), mul(up, rb + rj));
      moved.jib_boom = function (pts) { return [heel, pts[1]]; };
      w.block(add(bow.b, mul(up, (rb + rj) / 2)), mul(d, 0.12), [0, 1.3 * rb, 0], mul(up, 1.5 * rb + rj), "timber");
    }
    var stem = (profile.head_m && profile.head_m.length ? profile.head_m : profile.stem_m || []).filter(function (p) { return p[1] > 0.2; });
    if (!stem.length) return;
    function stemAt(z) {
      return stem.reduce(function (m, p) { return Math.abs(p[1] - z) < Math.abs(m[1] - z) ? p : m; }, stem[0]);
    }
    [[0.7, 0.7], [0.93, 1.3]].forEach(function (b) {
      var q = stemAt(b[1]);
      w.rope(add(lerp(bow.a, bow.b, b[0]), mul(up, -rb)), [q[0], 0, q[1]], girth(8));
    });
    [1, -1].forEach(function (s) {
      var x = bow.a[0] - 1.8;
      w.rope(add(lerp(bow.a, bow.b, 0.9), [0, s * rb, 0]), [x, s * (sideAt(x, 2.9) + 0.03), 2.9], girth(6));
    });
  }

  return { rigged: rigged };
});
