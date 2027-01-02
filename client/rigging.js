/* rigging.js: her standing rigging and her tops, for the WebGL view alone (package 135, the trial
 * of a richer view on the 36-gun frigate; the owner's V-g50). Pure geometry, in her own metres
 * (x ahead, y to starboard, z up from her water), laid from her spars as `Projection.buildSkeleton`
 * has them and from her channels as her file has them (a lower mast's `channel`, beside its `top`);
 * a ship whose file gives none is drawn as she was.
 *
 * `rigged(graph, snapshot, skeleton, fine)` gives her skeleton with its figures in the same number
 * and order, but each lower mast stood abaft its topmast's heel, each topmast and the jib boom
 * carried to its own heel (the doublings), and the old boards of her tops left out (`undrawn`);
 * and with `standing`, what is drawn whole beside them:
 * - `faces`: convex plane faces {pts, n, cls}: her channels, deadeyes, tops, trestle-trees,
 *   cross-trees and caps;
 * - `ropes`: round things {a, b, r, cls}: shrouds, ratlines, lanyards, chains, futtock shrouds,
 *   catharpins, backstays, stays, bobstays and a top's stanchions;
 * - `gangs`: each gang of shrouds and backstays {mast, aloft, side, lines} for the sails to lie
 *   over (`ShipGL`'s `draped`); `aloft` the topmast's;
 * - `key`: what all these stand on, so that they are laid again only when a mast or a line of them
 *   has changed. Without `fine`, her ratlines, lanyards and deadeyes are left out (a far ship's).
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

  var YARD_RADIUS = 1 / 96; // a yard's, of its length (`ShipGL`'s ROD_RADIUS)
  var MAST_RADIUS = 1 / 72; // of a stick's whole length: an inch across for each yard of it
  var RATLINE_M = 13 * INCH, RATLINE_R = girth(1.5), LEFT_OUT = 6;
  var TOPMAST_SHROUDS = 4, TOPGALLANT_SHROUDS = 3;
  var TOP_HOLE = [0.2, 0.7], TOP_HOLE_SHARE = 0.4; // the lubber's hole along the top from its after side, and across it
  // the topmast's plates along the top from its after side: "Between the middle timbers on the
  // 'thwartship sides are cut two mortises for the futtock-plates ... and one on each side them"
  // (Steel, p. 37), four timbers equally spaced between the after side and the sweep
  var PLATES = [0.5, 0.19];
  // where a shroud leaves the masthead it goes round, abaft the mast's middle and beside it, in
  // parts of the masthead's radius (judgement: the eyes lie over one another on the bolsters)
  var EYES_ABAFT = 0.9, EYES_ASIDE = 0.7;
  var RAIL_HIGH_M = 0.95, RIM_M = 0.19, BOARD_M = 0.07;
  // the top's timbers at the rim (Steel: "from four to two inches thick, according to the size of the
  // top, and moulded to the same depth"); the half breadth of a stay's heart, and how far up the stay
  // its collar holds it (judgement)
  var TIMBER_M = 3 * INCH, HEART_M = 0.17, COLLAR_M = 0.75;
  var SHORT_CHAIN_M = 0.5;
  // how far a deadeye's chain may come over a port's corner where her draught has the deadeye's place
  var ACROSS_M = 0.06;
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

  function Works(fine, parted) {
    this.faces = [];
    this.ropes = [];
    this.gangs = [];
    this.fine = fine;
    this.parted = parted; // her lines shot away or carried away, by their ids
    this.what = "her rigging"; // what is being laid, in the words under the pointer
  }
  Works.prototype.face = function (pts, n, cls) { this.faces.push({ pts: pts, n: n, cls: cls, what: this.what }); };
  Works.prototype.rope = function (a, b, r, cls) { this.ropes.push({ a: a, b: b, r: r, cls: cls || "standing", what: this.what }); };
  /** A gang of shrouds or backstays as it is led, for the sails to lie over: each rope's pieces,
   *  and whether each is its lowest and its highest. */
  Works.prototype.gang = function (mast, aloft, side, runs) {
    var lines = [];
    runs.forEach(function (run) { for (var i = 1; i < run.length; i++) lines.push([run[i - 1], run[i], i === 1, i === run.length - 1]); });
    if (lines.length) this.gangs.push({ mast: mast, aloft: aloft, side: side, lines: lines });
  };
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
    if (!this.fine) return foot;
    var d = unit(sub(head, foot)), lower = add(foot, mul(d, r)), upper = add(foot, mul(d, 6.2 * r));
    var n = unit(sub(out, mul(d, out[0] * d[0] + out[1] * d[1] + out[2] * d[2]))), side = unit(cross(d, n));
    this.disc(lower, n, d, r, 0.3 * r, "deadeye");
    this.disc(upper, n, d, r, 0.3 * r, "deadeye");
    for (var i = -1; i <= 1; i++) this.rope(add(lower, mul(side, 0.55 * r * i)), add(upper, mul(side, 0.55 * r * i)), 0.09 * r, "lanyard");
    return add(upper, mul(d, r));
  };

  /** A stay set up at `foot`, toward `head`: its collar, the heart in the collar's bight, the heart
   *  turned in the stay's end, and the first four turns of the laniard between them, which lie in
   *  scores; where the stay itself begins. */
  Works.prototype.hearts = function (foot, head) {
    var d = unit(sub(head, foot)), r = HEART_M;
    if (!this.fine || len(sub(head, foot)) < 12 * r) return foot;
    var lower = add(foot, mul(d, COLLAR_M)), upper = add(lower, mul(d, 4.6 * r)), side = unit(cross(d, [0, 1, 0])), n = unit(cross(side, d));
    this.rope(foot, lower, girth(8));
    this.disc(lower, n, d, r, 0.35 * r, "deadeye");
    this.disc(upper, n, d, r, 0.35 * r, "deadeye");
    for (var i = 0; i < 4; i++) {
      var o = mul(side, 0.36 * r * (i - 1.5));
      this.rope(add(lower, o), add(upper, o), 0.085 * r, "lanyard");
    }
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

  /** Her deadeyes' places along a channel, from its fore end aft: where her draught has them, and her
   *  file says so (`at_m`); else shared along it and kept clear of her ports: a chain that would cross
   *  a port is moved to its nearer edge. `slope(x, i)`: how the i-th leads there.
   *  `between`: her chains end between her tiers of ports, and none is left across a port's corner. */
  function deadeyesAt(row, n, ports, size, slope, r, between) {
    if (row.at_m) return row.at_m.slice().sort(function (p, q) { return q - p; });
    var out = [], gap = (row.x_m[1] - row.x_m[0] - 0.3) / (n - 1), i, pass;
    /** `x` moved to the nearer edge of a port its chain would cross, by `room` beyond it: where at
     *  one of the heights given (shares of the port's own) it is nearer that edge than `near`. */
    function clear(x, k, heights, near, room) {
      (ports || []).forEach(function (p) {
        var half = size[0] / 2, off = function (h) { return x + slope(x, k) * (row.z_m - (p[1] + size[1] * h)) - p[0]; };
        var way = off(0.5) >= 0 ? 1 : -1, least = Math.min.apply(null, heights.map(function (h) { return way * off(h); }));
        if (least < half + near) x += way * (half + room - least);
      });
      return x;
    }
    for (i = 0; i < n; i++) out.push(clear(row.x_m[1] - 0.15 - gap * i, i, [0.5], 0.12, 0.12));
    // no two nearer than their own breadth: those too near shared apart, the crowd's middle kept;
    // and where that puts a chain back across a port, out of it again
    out.sort(function (p, q) { return q - p; });
    for (var turn = 0; turn < (between ? 12 : 1); turn++) {
      for (pass = 0; pass < 20; pass++) {
        for (i = 1; i < out.length; i++) {
          var short = 2.15 * r - (out[i - 1] - out[i]);
          if (short > 1e-6) { out[i - 1] += short / 2; out[i] -= short / 2; }
        }
      }
      var were = out.slice();
      if (between) out = out.map(function (x, k) { return clear(x, k, [0, 1], 0.01, 0.04); });
      if (out.every(function (x, k) { return x === were[k]; })) break;
    }
    return out;
  }

  // the last rigging laid of each ship's drawing, kept while its key is the same
  var KEPT = typeof WeakMap === "function" ? new WeakMap() : null;
  var STANDING = { stay: 1, shroud: 1, backstay: 1 };

  /** Her lines of the standing rigging that are parted now, by their ids. */
  function partedNow(graph, snap) {
    var out = {}, now = {};
    ((snap && snap.lines) || []).forEach(function (l) { now[l.id] = l.state; });
    graph.lines.forEach(function (l) {
      if (STANDING[l["class"]] && (now[l.id] || l.state) === "parted") out[l.id] = true;
    });
    return out;
  }

  /** What her rigging stands on: each stick's state and place, and the lines parted. */
  function keyOf(graph, sk, parted, fine) {
    return graph.spars.filter(function (s) {
      return /mast|bowsprit|jib_boom/.test(s["class"]) || s["class"] === "yard";
    }).map(function (s) {
      var r = sk.spars[s.id];
      return r ? [r.state, r.housed ? 1 : 0].concat((r.a || []).concat(r.b || []).map(function (q) { return Math.round(q * 50); })).join(",") : "";
    }).concat(Object.keys(parted).sort(), fine ? "fine" : "far").join(";");
  }

  function rigged(graph, snap, sk, fine) {
    var hull = graph.hull, profile = hull.profile;
    var masts = graph.spars.filter(function (s) { return s.channel && s.top; });
    if (!profile || !masts.length) return sk;
    var parted = partedNow(graph, snap), key = keyOf(graph, sk, parted, fine), laid = KEPT && KEPT.get(graph);
    if (!laid || laid.key !== key) {
      var w = new Works(!!fine, parted), moved = {}, sideAt = Projection.drawnSideAt(hull), railAt = Projection.drawnRailAt(hull);
      masts.forEach(function (spec) { oneMast(graph, sk, spec, w, moved, sideAt, railAt); });
      stays(graph, sk, w);
      headRig(sk, profile, sideAt, w, moved);
      laid = { key: key, moved: moved, standing: { key: key, faces: w.faces, ropes: w.ropes, gangs: w.gangs } };
      if (KEPT) KEPT.set(graph, laid);
    }
    var figures = sk.figures.map(function (f) {
      if (f.kind === "top" && laid.moved[f.id.replace(/\.top$/, "")]) return Object.assign({}, f, { undrawn: true });
      var m = f.kind === "spar" ? laid.moved[f.id] : null;
      return m ? Object.assign({}, f, { pts: m(f.pts, f) }) : f;
    });
    return Object.assign({}, sk, { figures: figures, standing: laid.standing });
  }

  /** The wale her chains are bolted to: the channel wale, in a ship whose channel stands well over one
   *  (a two-decker's, between her tiers of ports; the razee's mizen's: ZAZ2371); or the main wale. */
  function waleUnder(profile, row) {
    var upper = profile.channel_wales_m, mid = (row.x_m[0] + row.x_m[1]) / 2;
    return upper && upper.length && row.z_m - along(upper, mid, 2) > SHORT_CHAIN_M ? upper : profile.wales_m;
  }

  function oneMast(graph, sk, spec, w, moved, sideAt, railAt) {
    var name = spec.id.split(".")[0], st = sticksOf(sk, name);
    if (!st.mast) { // her mast gone by the board: her channel stands on her side still
      var bare = spec.channel, z = graph.hull.deck_height_m + bare.height_m;
      [1, -1].forEach(function (s) {
        w.what = name + " channel (" + (s > 0 ? "starboard" : "larboard") + " side)";
        channel(w, { x_m: [bare.aft_m, bare.fore_m], z_m: z }, sideAt, function (x) { return sideAt(x, z) + CHANNEL_LEAST_M; }, s);
      });
      return;
    }
    var deck = graph.hull.deck_height_m, zTop = deck + spec.top.height_m;
    var low = st.mast, cap = low.b[2], rLow = (cap - low.a[2]) * MAST_RADIUS, rHead = 0.8 * rLow;
    var tm = st.topmast, rTm = tm ? (tm.b[2] - zTop) * MAST_RADIUS : 0.5 * rLow;
    // the lower mast abaft the topmast's heel, which stands before its head, both through the cap
    var back = [-(rHead + 1.1 * rTm), 0, 0];
    // her channel lies to the mast as it is drawn; but one whose deadeyes her draught places lies to her
    // side, as they do between her ports
    var ch = spec.channel, aft = ch.at_m ? 0 : back[0], row = Object.assign({}, ch, { x_m: [ch.aft_m + aft, ch.fore_m + aft], z_m: deck + ch.height_m, deadeye_m: ch.deadeye_in * INCH });
    moved[name + ".mast"] = function (pts) { return pts.map(function (p) { return add(p, back); }); };
    function axis(z) { return add(atZ(low.a, low.b, z), back); }
    function topmastAt(z) { return tm ? atZ(tm.a, tm.b, z) : atZ(low.a, low.b, z); }
    if (tm) moved[name + ".topmast"] = function (pts) { return pts[0][2] < pts[1][2] ? [topmastAt(zTop - 0.35), pts[1]] : pts; };

    w.what = name + " top";
    top(w, spec, axis, zTop, rHead);
    w.what = name + " cap";
    // the cap: a block over the two, the lower mast's head let into it and the topmast through it
    var c = lerp(axis(cap), topmastAt(cap), 0.5), long = (len(back) + 2.2 * rHead + 1.3 * rTm) / 2;
    w.block(add(c, [0, 0, -0.55 * rTm]), [long, 0, 0], [0, 1.25 * rHead, 0], [0, 0, 0.75 * rTm], "timber");

    // the lower shrouds and, in the channel's after end, the backstays
    var n = row.shrouds + row.backstays, r = row.deadeye_m / 2, zHead = zTop + 0.3;
    var wale = waleUnder(graph.hull.profile, row), between = wale !== graph.hull.profile.wales_m;
    var zBack = tm && between ? (st.topgallant_mast ? st.topgallant_mast.a[2] + 0.25 : tm.b[2] - 0.6) : 0;
    var slope = function (x, i) {
      if (zBack && i >= row.shrouds) return (x - topmastAt(zBack)[0]) / (zBack - row.z_m);
      return (x - axis(zHead)[0]) / (zHead - row.z_m);
    };
    var tier = (graph.hull.profile.ports_m || {}).upper || [], tierSize = (graph.hull.profile.port_size_m || {}).upper || [0.9, 0.8];
    var xs = deadeyesAt(row, n, tier, tierSize, slope, r, between);
    function outerAt(x) {
      var rail = railAt(x), need = (rHead + (rail.hb + CLEAR_OF_RAIL_M - rHead) * (zHead - row.z_m) / (zHead - rail.z));
      return Math.max(sideAt(x, row.z_m) + CHANNEL_LEAST_M, rail.z > row.z_m ? need : 0);
    }
    var wide = 0;
    for (var q = 0; q <= 6; q++) wide = Math.max(wide, outerAt(row.x_m[0] + ((row.x_m[1] - row.x_m[0]) * q) / 6) - sideAt(row.x_m[0] + ((row.x_m[1] - row.x_m[0]) * q) / 6, row.z_m));
    [1, -1].forEach(function (s) {
      function outer(x) { return sideAt(x, row.z_m) + wide; }
      var onSide = " (" + (s > 0 ? "starboard" : "larboard") + " side)";
      w.what = name + " channel" + onSide;
      channel(w, row, sideAt, outer, s);
      var yards = [".topgallant.yard", ".topsail.yard", ".yard"].map(function (y) { return sk.spars[name + y]; });
      var shrouds = [], backs = [], word = s > 0 ? "starboard" : "larboard";
      var gone = w.parted[name + ".shrouds." + word], backGone = w.parted[name + ".topmast.backstay." + word];
      xs.forEach(function (x, i) {
        var foot = [x, s * (outer(x) - 0.06), row.z_m + CHANNEL_THICK_M / 2];
        var isShroud = i < row.shrouds, head;
        if (isShroud) {
          head = axis(zHead + 0.03 * i);
          head = [head[0] - EYES_ABAFT * rHead, s * EYES_ASIDE * rHead, head[2]];
        } else {
          var k = i - row.shrouds, tg = st.topgallant_mast, last = k === row.backstays - 1 && row.backstays > 3;
          if (!tm || (last && !tg)) return;
          head = last ? add(tg.b, [-0.05, s * 0.06, -0.7]) : add(topmastAt(tg ? tg.a[2] + 0.25 : tm.b[2] - 0.6), [-1.3 * rTm, s * 0.5 * rTm, 0.03 * k]);
        }
        w.what = name + (isShroud ? " shrouds" : " backstays") + onSide + ((isShroud ? gone : backGone) ? ", parted" : "");
        if (isShroud ? gone : backGone) return cutAway(w, foot, head, girth(isShroud ? row.shroud_in : row.backstay_in), s, i);
        var start = w.setUp(foot, head, isShroud ? r : 0.75 * r, [0, s, 0]);
        var run = led(w, start, head, yards, s, girth(isShroud ? row.shroud_in : row.backstay_in));
        (isShroud ? shrouds : backs).push(run);
        head = run[1];
        // the chain, in the shroud's own line, to its bolt at the upper edge of the wale
        var d = unit(sub(head, foot)), zb = wale ? along(wale, x, 2) + 0.06 : row.z_m - 1.5;
        // or, where her draught has a deadeye right over a port, a short one to its bolt over that
        if (between && row.at_m) tier.forEach(function (p) {
          var at = function (z) { return foot[0] - (d[0] / d[2]) * (foot[2] - z) - p[0]; }, top = p[1] + tierSize[1];
          if (Math.min(Math.abs(at(top)), Math.abs(at(p[1]))) < tierSize[0] / 2 - ACROSS_M) zb = Math.max(zb, top + 0.1);
        });
        var bx = foot[0] - (d[0] / d[2]) * (foot[2] - zb), bolt = [bx, s * (sideAt(bx, zb) + 0.04), zb];
        w.rope(foot, bolt, 0.022, "iron");
      });
      w.gang(name, false, s, shrouds);
      w.gang(name, true, s, backs);
      if (shrouds.length < 3) return;
      // the futtock stave, as far below the trestle-trees as the cap is above them
      var zf = zTop - (cap - zTop), staff = shrouds.map(function (q) { return atHeight(q, zf); });
      w.what = name + " shrouds" + onSide;
      strung(w, staff, 0.035);
      rattle(w, shrouds, zf, true);
      w.what = name + " topmast shrouds" + onSide;
      for (var c2 = 1; c2 < staff.length - 1 && s > 0; c2 += 2) {
        if (Math.abs(staff[c2][0] - axis(zf)[0]) > rLow) w.rope(staff[c2], [staff[c2][0], -staff[c2][1], staff[c2][2]], girth(3));
      }
      if (tm) topmastRigging(w, spec, st, s, { axis: axis, zTop: zTop, at: topmastAt, r: rTm, staff: staff, row: row, yards: yards });
    });
    w.what = name + " topmast cross-trees";
    if (tm) crossTrees(w, st, topmastAt, rTm);
  }

  /** A rope led from `start` up to `head` on side `s`, round any yard that bears on it: its points
   *  from below up, as drawn. */
  function led(w, start, head, yards, s, r) {
    var run = [start].concat(roundYards(start, head, yards, s).reverse(), [head]);
    strung(w, run, r);
    return run;
  }
  /** The point of a rope so led at height z (past its ends, on its end pieces' lines). */
  function atHeight(run, z) {
    var i = 1;
    while (i < run.length - 1 && z > run[i][2]) i++;
    return atZ(run[i - 1], run[i], z);
  }

  /** Where a shroud or a backstay from `head` down to `start` on side `s` goes round the yards (`yards`, the
   *  highest first) that are braced farther aft than it on that side: for each, the point of the
   *  yard at which a tight rope would bear, just abaft it. In life the yard's whole swing was had so,
   *  the lee rigging giving to it (the owner's V-g53: nothing that moves is stopped for a look). */
  function roundYards(start, head, yards, s) {
    var out = [], from = head;
    yards.forEach(function (y) {
      if (!y || !y.a || !y.b || !SOUND[y.state]) return;
      var z = y.a[2];
      if (z >= from[2] - 0.2 || z <= start[2] + 1 || Math.abs(y.b[1] - y.a[1]) < 0.5) return;
      var mid = lerp(y.a, y.b, 0.5), arm = (y.b[1] - mid[1]) * s > 0 ? y.b : y.a, r = len(sub(y.b, y.a)) * YARD_RADIUS;
      var at = atZ(start, from, z), t = (at[1] - mid[1]) / (arm[1] - mid[1]);
      if (t <= 0 || t >= 1 || lerp(mid, arm, t)[0] - r > at[0]) return;
      var lo = 0, hi = 1;
      function long(q) { var p = lerp(mid, arm, q); return len(sub(from, p)) + len(sub(p, start)); }
      for (var i = 0; i < 40; i++) {
        var a = lo + (hi - lo) / 3, b = hi - (hi - lo) / 3;
        if (long(a) < long(b)) hi = b; else lo = a;
      }
      from = add(lerp(mid, arm, (lo + hi) / 2), [-r - 0.03, 0, 0]);
      out.push(from);
    });
    return out;
  }

  /** A shroud or a backstay shot away: its two ends, the lower lying out over her side from its
   *  deadeye, the upper hanging from the masthead (judgement: a third of it, and a fifth). */
  function cutAway(w, foot, head, r, s, i) {
    var l = len(sub(head, foot)), low = add(foot, [-0.1 * (i % 3), 0.35 * s, 0.25]);
    w.rope(foot, low, r);
    w.rope(low, add(low, [-0.15 * (i % 4), 0.3 * s, -Math.min(0.12 * l, foot[2] - 0.2)]), r);
    w.rope(head, add(head, [-0.12 * (i % 3) - 0.1, 0.1 * s, -0.2 * l - 0.15 * (i % 4)]), r);
  }

  function strung(w, pts, r, cls) {
    for (var i = 1; i < pts.length; i++) w.rope(pts[i - 1], pts[i], r, cls);
  }

  /** The ratlines across a gang of shrouds from `zf` down; `leave` the first and last shroud out of
   *  the first six and the last six. */
  function rattle(w, shrouds, zf, leave) {
    if (!w.fine) return;
    var foot = Math.max.apply(null, shrouds.map(function (q) { return q[0][2]; })), rows = Math.floor((zf - foot) / RATLINE_M);
    for (var j = 1; j < rows; j++) {
      var z = zf - j * RATLINE_M, ends = leave && (j <= LEFT_OUT || rows - j <= LEFT_OUT) ? 1 : 0;
      var pts = shrouds.slice(ends, shrouds.length - ends).map(function (q) { return atHeight(q, z); });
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
    // her timbers, on the boards: from the rim, where they are TIMBER_M deep, to nothing at the square
    // hole, four on each side, seven round the fore part and one less on the after side (Steel, 1794,
    // vol. 1, of the tops of ships of war)
    var fore = out.slice(1).filter(function (q) { return q[1] >= -1e-9; }), broad = B / 2 - 1e-3, curve = fore.reduce(function (m, q) { return q[1] >= broad ? Math.max(m, q[0]) : m; }, x0), ribs = [];
    for (var j = 0; j < 4; j++) {
      var xs4 = x0 + ((j + 0.5) / 4) * (curve - x0);
      [1, -1].forEach(function (s) { ribs.push([[xs4, s * B / 2], [Math.min(Math.max(xs4, hx[0]), hx[1]), s * hy]]); });
    }
    for (j = 0; j < 7; j++) {
      var q7 = ((j + 0.5) / 7) * 2 - 1, x7 = curve + (x0 + L - curve) * Math.sqrt(Math.max(1 - q7 * q7, 0));
      ribs.push([[x7, half(x7) * Math.sign(q7)], [hx[1], q7 * hy]]);
    }
    for (j = 0; j < 6; j++) ribs.push([[x0, (((j + 0.5) / 6) * 2 - 1) * B / 2], [hx[0], (((j + 0.5) / 6) * 2 - 1) * hy]]);
    ribs.forEach(function (rib) {
      var a = rib[0], b = rib[1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l, e = TIMBER_M * 0.6;
      function at4(q, k, z) { return p(q[0] + nx * e * k, q[1] + ny * e * k, z); }
      w.face([at4(a, 1, TIMBER_M), at4(a, -1, TIMBER_M), at4(b, -1, 0.004), at4(b, 1, 0.004)], unit([0, 0, 1]), "timber");
      [1, -1].forEach(function (k) { w.face([at4(a, k, 0), at4(a, k, TIMBER_M), at4(b, k, 0.004)], [nx * k, ny * k, 0], "timber"); });
      w.face([at4(a, 1, 0), at4(a, -1, 0), at4(a, -1, TIMBER_M), at4(a, 1, TIMBER_M)], unit([a[0] - b[0], a[1] - b[1], 0]), "timber");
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
    // the rim as the topsail's foot lies before it
    var rim = [];
    out.slice(1).forEach(function (q, i) {
      var r = out[(i + 2) % out.length];
      [0, 0.5].forEach(function (k) {
        var e = [q[0] + (r[0] - q[0]) * k, q[1] + (r[1] - q[1]) * k];
        rim.push([p(e[0], e[1], -0.6), p(e[0], e[1], 0.5), false, false]);
      });
    });
    w.gangs.push({ mast: spec.id.split(".")[0], aloft: true, rim: true, side: 0, lines: rim });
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
      var x = at[0] + x0 + t.length_m * (PLATES[0] - ((PLATES[0] - PLATES[1]) * i) / (TOPMAST_SHROUDS - 1)), y = s * (t.breadth_m / 2 - 4.5 * INCH);
      var head = add(o.at(zHead + 0.025 * i), [-EYES_ABAFT * o.r, s * EYES_ASIDE * o.r, 0]), foot = [x, y, o.zTop + 0.06];
      var start = w.setUp(foot, head, r, [0, s, 0]);
      gang.push(led(w, start, head, o.yards, s, girth(o.row.topmast_shroud_in)));
      var to = o.staff[Math.round(((i + 0.5) * (o.staff.length - 1)) / TOPMAST_SHROUDS)];
      if (!swungPast(o.yards[2], x, y)) w.rope([x, y, o.zTop - 0.1], to, girth(o.row.topmast_shroud_in));
    }
    var zs = zHead - (st.topmast.b[2] - zHead) - 0.6, staff = gang.map(function (q) { return atHeight(q, zs); });
    strung(w, staff, 0.025);
    rattle(w, gang, zs, false);
    w.gang(spec.id.split(".")[0], true, s, gang);
    if (!tg) return;
    for (i = 0; i < TOPGALLANT_SHROUDS; i++) {
      var arm = crossTreeEnd(st, o.at, i, s), up = add(tg.b, [0, s * 0.07, -0.75 + 0.02 * i]);
      w.rope(arm, up, girth(3));
      w.rope(arm, staff[Math.min(i, staff.length - 1)], girth(3));
    }
  }

  /** Whether the lower yard is braced farther aft than the point x, y beside it. Her file slings
   *  it close under the top (the frigate's main yard 0.65 m, where a yard hung lower in life), so
   *  that braced sharp it stands where the lee futtock shrouds are: those it has swung past are
   *  left out, and not drawn through the course. */
  function swungPast(yard, x, y) {
    if (!yard || !yard.a || Math.abs(yard.b[1] - yard.a[1]) < 0.5) return false;
    return yard.a[0] + ((yard.b[0] - yard.a[0]) * (y - yard.a[1])) / (yard.b[1] - yard.a[1]) < x;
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
  /** Where a stay that the view leads to the foot of the mast ahead comes to the highest deck it
   *  meets on its way down (the mizzen's to her quarterdeck, which the main mast's foot lies under):
   *  it is made fast there, and is not seen under that deck. */
  function onDeck(decks, foot, head) {
    var at = foot;
    Object.keys(decks || {}).forEach(function (word) {
      var d = decks[word], lo = 0, hi = 1;
      function over(t) { var p = lerp(foot, head, t); return p[2] - along(d, p[0], 1); }
      if (!(over(0) < -0.05 && over(1) > 0)) return;
      for (var i = 0; i < 30; i++) { var m = (lo + hi) / 2; if (over(m) > 0) hi = m; else lo = m; }
      var p = lerp(foot, head, hi);
      if (p[0] >= d[0][0] && p[0] <= d[d.length - 1][0] && p[2] > at[2]) at = p;
    });
    return at;
  }

  function stays(graph, sk, w) {
    var carries = {}, seen = {};
    graph.sails.forEach(function (s) { if (s.roles && s.roles.stay) carries[s.roles.stay] = true; });
    graph.lines.filter(function (l) { return l["class"] === "stay" && sk.stays[l.id]; })
      .sort(function (p, q) { return (carries[q.id] ? 1 : 0) - (carries[p.id] ? 1 : 0); })
      .forEach(function (l) {
        var spar = sk.spars[l.of], line = sk.stays[l.id];
        if (!spar || !stands(spar) || w.parted[l.id]) return;
        var k = line.head.concat(line.foot).map(function (q) { return q.toFixed(2); }).join(",");
        var head = line.head, foot = line.foot;
        if (seen[k]) {
          head = add(head, [0, 0, spar.cls === "mast" ? -3.2 : -0.5]);
          // a preventer beside its fellow: the fore one's on the bowsprit, the others' at the deck
          foot = add(foot, spar.cls === "mast" ? [0.6, 0.45, l.of === "fore.mast" ? 0.9 : 0] : [0, 0.25, 0]);
        }
        seen[k] = true;
        foot = onDeck(graph.hull.profile.decks_m, foot, head);
        w.what = l.id.replace(/\./g, " ");
        // the fore and the main stay are set up with hearts; the mizzen's goes through a thimble on the
        // main mast and has none (Steel, 1794, vol. 1, on the fore, main and mizen stays)
        if (spar.cls === "mast" && l.of !== "mizzen.mast") foot = w.hearts(foot, head);
        w.rope(foot, head, carries[l.id] && spar.cls === "mast" ? girth(9) : STAY_R[spar.cls] || girth(4));
      });
  }

  /** Her head: the jib boom's heel upon the bowsprit and through its cap, the bobstays, and the
   *  bowsprit's shrouds. */
  function headRig(sk, profile, sideAt, w, moved) {
    var bow = sk.spars.bowsprit, jib = sk.spars.jib_boom;
    if (!bow || !SOUND[bow.state]) return;
    w.what = "bowsprit cap";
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
    w.what = "bobstays";
    [[0.7, 0.7], [0.93, 1.3]].forEach(function (b) {
      var q = stemAt(b[1]);
      w.rope(add(lerp(bow.a, bow.b, b[0]), mul(up, -rb)), [q[0], 0, q[1]], girth(8));
    });
    [1, -1].forEach(function (s) {
      var x = bow.a[0] - 1.8;
      w.what = "bowsprit shrouds (" + (s > 0 ? "starboard" : "larboard") + " side)";
      w.rope(add(lerp(bow.a, bow.b, 0.9), [0, s * rb, 0]), [x, s * (sideAt(x, 2.9) + 0.03), 2.9], girth(6));
    });
  }

  return { rigged: rigged };
});
