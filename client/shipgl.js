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
 * - the night signals (`nightShow`, `signalLampsOf`, `signalFlashesOf`, `signalSmokeOf`): what
 *   the words of a night or fog signal show, on its own clock; its lanterns in their figure at
 *   their place (`opts.signalLamps`, glowing and lighting as her lanterns do), its rockets'
 *   trails and bursts and its false fires (flashes of their own colour), the fires' smoke.
 * - the smoke as particles (`opts.smoke`: {rounds, t, drift}, `smokeOf`): each round's smoke a
 *   cloud of puffs let go along the barrel, rising, growing, taking up the apparent wind and
 *   thinning, lit by the sun, her lanterns and the flashes; drawn after her solid parts, the
 *   farthest first, read against the depth and written to none.
 * - the flags as cloth (`opts.cloth`: {t, wall, angle, speed}, `clothOf`): each flag a grid of
 *   particles held at its luff, moved in the apparent wind by position-based dynamics, its own
 *   parts and outlines laid on it each frame; the flags' figures left out of her mesh.
 * - a sail held by her masts (`opts.aback`, `pressed`): where a sail's belly would carry its cloth
 *   through a mast (a square sail aback; the bowsprit and jib boom alike), the cloth is stopped at
 *   the mast's face and lies against it, falling away behind it beside the mast, the rest of the
 *   belly as it was. A backed sail then takes the plain canvas, its shape and light showing it
 *   backed; without the press it keeps its darker tint.
 * - the sun's shadows (`opts.shadow`, with the light; `shadowOf`): a map of the depths of her
 *   faces as the sun sees them, drawn before all; a face, a sail from behind, a puff of smoke and
 *   the orbit's sea take the sun's light by the share of it no nearer face of hers stops. Her
 *   spars are round things of their true widths there (`sparRadii`): each casts as a quad about
 *   its axis turned to the sun (`rodQuads`), and is drawn over its own stroke lit across its
 *   width, taking the shadow at its face (`ROD_VS`).
 */
(function (root) {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var GRID = 8; // a sail's Coons patch, GRID by GRID cells
  // a sail held by her masts (`pressed`): a mast's radius a share of its whole run on the stick,
  // an inch across for each yard of it (the bowsprit and jib boom alike); how near a mast's way
  // must lie to a sail's surface for the sail's belly to carry its cloth through it (the sine of
  // the angle between them, 30 degrees); how far before a sail's corners a mast must lie, in its
  // belly's pocket, to hold it (m: the mast a sail's luff is laced to, or its tack or head made
  // fast at, lies within a hundredth of a metre of them; a mast before a square sail 0.13 m or
  // more); how far the cloth may lie behind a mast's face for each metre it lies beside the mast,
  // past its radius; how many times the cloth pressed is looked at again for the masts it meets;
  // how far a column of the cloth may be moved to run down a mast's place (a share of a cell)
  var SPAR_RADIUS = 1 / 72, ABACK_ALONG = 0.5, ABACK_CLEAR = 0.05, ABACK_DRAPE = 0.5, ABACK_PASSES = 3;
  var ABACK_SHIFT = 0.45;
  var MAST_RUNS = { mast: 1, topmast: 1, topgallant_mast: 1, royal_mast: 1, bowsprit: 1, jib_boom: 1 };
  // the masts and spars in the sun's shadows (V-g22): each a round spar of its true width, a mast
  // by the press's rule (SPAR_RADIUS) and every other spar (a yard, a gaff, a boom, a sprit, a
  // flying jib boom, a studding sail boom) three-quarters of an inch across for each yard of its
  // own length (judgement: the ship files give no spar's diameter); drawn over its own stroke a
  // share of a layer nearer (ROD_NUDGE), lit round across its width
  var ROD_RADIUS = 1 / 96, ROD_NUDGE = 0.1;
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
  // by LAMP_K at its foot falling to half at LAMP_HALF_M; at most SHIP_LAMPS a ship, MAX_LAMPS in
  // all with the ships in sight (experiment (e)), hers first
  var LANTERN_ABOVE_RAIL_M = 0.9, TOP_LIGHT_ABAFT_M = 1.5, TOP_LIGHT_ABOVE_M = 1.0, NETS_LANTERN_M = 4.0;
  var LAMP_K = 0.9, LAMP_HALF_M = 4.0, SHIP_LAMPS = 4, MAX_LAMPS = 16;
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
  // the flags as cloth (experiment (c), judgement): each flag a grid of particles, a cell a
  // CLOTH_CELLS-th of its hoist and never shorter than a CLOTH_MAX_ALONG-th of its fly, its luff
  // held on its halyard, moved by position-based dynamics (Verlet, CLOTH_STEP_S a step,
  // CLOTH_ITER passes over its lengths, CLOTH_SHEAR and CLOTH_BEND the stiffness of its shear's
  // and bending's, its own lengths' 1; CLOTH_DAMP of its motion taken off a step) under its
  // weight (bunting, CLOTH_KG_M2 a square metre) and the apparent wind's pressure on each
  // half-cell (the air AIR_KG_M3, across the cloth by CLOTH_CN and along it by CLOTH_CF, a
  // fluttering flag's drag); the wind there varied by CLOTH_GUST of its speed and
  // turned by CLOTH_VEER, in waves of CLOTH_WAVES metres travelling with it, so that the cloth
  // flutters; a new flag let settle CLOTH_SETTLE_S. It runs on the game's clock: still while
  // the clock is held, and as the clock runs, but never more than CLOTH_MAX_RATE times as fast as
  // the page's own time, nor a frame of the page's taken as longer than CLOTH_MAX_FRAME_S; past
  // that its wind and its motion run together on its own time, slower than the game's
  var CLOTH_CELLS = 6, CLOTH_MAX_ALONG = 24, CLOTH_STEP_S = 1 / 120, CLOTH_ITER = 6, CLOTH_SHEAR = 0.003, CLOTH_BEND = 0.02, CLOTH_DAMP = 0.01;
  var CLOTH_KG_M2 = 0.2, AIR_KG_M3 = 1.2, CLOTH_CN = 1.2, CLOTH_CF = 0.12, CLOTH_GUST = 0.15, CLOTH_VEER = 0.3;
  var CLOTH_WAVES = [7, 2.9, 1.3], CLOTH_SETTLE_S = 2, CLOTH_MAX_FRAME_S = 0.05, CLOTH_MAX_RATE = 2;
  // the sun's shadows (experiment (d), judgement): a map of SHADOW_PX by SHADOW_PX depths seen
  // from the sun, a square about her frame as the sun sees it with SHADOW_MARGIN_M to spare; a
  // point takes the sun by the share of a square of nine samples, SHADOW_SOFT_M apart about it,
  // that no nearer face stops, the point first lifted SHADOW_LIFT texels off its face toward the
  // sun; in her shadow, the sea's own colour (what the water gives up from beneath, lit by the
  // sun) takes SEA_SHADE less, and the sun's glitter on it none
  var SHADOW_PX = 2048, SHADOW_MARGIN_M = 2, SHADOW_SOFT_M = 0.05, SHADOW_LIFT = 1.5, SEA_SHADE = 0.4;
  var SHADOW_UNIT = 1; // the texture unit the map is read from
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
  var FILL_FLOATS = 18, STROKE_FLOATS = 20, ROD_FLOATS = 21;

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
   *    to ABACK_PASSES times, the masts the pressed cloth now crosses hold it too. */
  function pressed(g, path, stops, S) {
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
    if (!near.length) return false;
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
    // column on it already (a yard square) is left, and a column is moved for one mast only
    var claimed = [];
    function runDown(sp) {
      var us = [], sum = 0, cnt = 0, j2, x;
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
        }
      }
      if (!cnt) return;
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
    var moved = false, held = [];
    for (pass = 0; pass < ABACK_PASSES; pass++) {
      var fronts = [];
      for (n = 0; n < near.length; n++) {
        if (held.indexOf(near[n]) >= 0) continue;
        var front = across(near[n]);
        if (front) fronts.push([near[n], front]);
      }
      if (!fronts.length) break;
      if (pass === 0) {
        for (n = 0; n < fronts.length; n++) runDown(fronts[n][0]);
        if (claimed.length) moved = true;
      }
      for (n = 0; n < fronts.length; n++) {
        var st = fronts[n][0], f = fronts[n][1];
        // the sail's own frame: the corners' surface's normal, turned to the side the cloth keeps
        var nn = dot(plane, f) < 0 ? [-plane[0] / pn, -plane[1] / pn, -plane[2] / pn] : [plane[0] / pn, plane[1] / pn, plane[2] / pn];
        held.push(st);
        for (i = 0; i <= GRID; i++) {
          for (j = 0; j <= GRID; j++) {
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
    }
    return moved;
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

  /** The skeleton as triangles: {fill, stroke, clear} where `clear` holds the strokes drawn
   *  through (their opacity under one), and `names` each figure's by its number. `opts.noLines`
   *  leaves the lines out, as the depth checker does. */
  function meshOf(skeleton, opts) {
    var fill = new Grow(FILL_FLOATS), stroke = new Grow(STROKE_FLOATS), clear = new Grow(STROKE_FLOATS);
    var rods = new Grow(ROD_FLOATS), rodList = [], radii = sparRadii(skeleton);
    var names = [], wholes = [];
    var stops = opts && opts.aback ? sparStops(skeleton) : null;
    skeleton.figures.forEach(function (f, fi) {
      var c = classOf(f);
      if (!c || (opts && opts.noLines && f.kind === "line")) return;
      // the flags as cloth are drawn apart (`clothOf`)
      if (opts && (opts.noFlags || opts.cloth) && f.kind === "flag") return;
      // a backed sail with the sails held (V-g22): its shape on her mast and its light show
      // it backed, and it takes the plain canvas; without the press it keeps its tint
      var st = styleOf(c[0], opts && opts.aback && f.kind === "sail" && f.backed ? c[1].replace(" backed", "") : c[1]);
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
        if (f.kind === "spar" && into === stroke && radii[fi] > 0) {
          // the spar as a round thing (V-g22), for the sun's shadows: its stroke again, with its
          // radius, and its axis for the map
          var ro = [];
          seg(f.pts[0], f.pts[1], 0, 1, st.stroke, st.width || 1, SPAR_LAYER + ROD_NUDGE, { push: function (v) { ro.push(v); } });
          ro.forEach(function (v) { rods.push(v.concat([radii[fi]])); });
          rodList.push({ a: f.pts[0], b: f.pts[1], r: radii[fi], ua: uprightAt(f, 0), ub: uprightAt(f, 1), sea: sea, num: num });
        }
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
          if (stops && pressed(g, path, stops, S)) ring = rim(g, edgesOf(path).length);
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
    return { fill: fill, stroke: stroke, clear: clear, names: names, rods: rods, rodList: rodList };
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

  // the sun's shadows (experiment (d)): the share of the sun's light that reaches `p` past her
  // faces, from the map of their depths as the sun sees them (`uShadowMap`; `uSh0`, `uSh1` and
  // `uSh2` take a point to the map's two coordinates and its depth there), the point lifted off
  // its face along `n` (turned to the sun) by SHADOW_LIFT texels (`uShStep.x`, metres), nine
  // samples `uShStep.y` apart; all of it off the map, or with the switch off (`uShadow`)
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

  // a spar as a round thing (V-g22), drawn over its own stroke with the sun's shadows: the same
  // quad, a share of a layer nearer (the layer in its flags), its pixels across it read as the
  // spar's round face, from the side to the viewer's right of its way on the canvas (`vSide`)
  // through the face toward the viewer (`vFront`) to the other side
  var ROD_VS = [
    "#version 300 es",
    "in vec3 aA; in vec3 aB; in vec2 aEnd; in float aWidth; in vec4 aCol; in vec3 aOut; in vec4 aFlags; in float aRad;",
    COMMON,
    "out vec4 vCol; out float vH; out float vZ; out float vSea; out float vCull; flat out float vNum;",
    "out vec3 vNrm; flat out float vHow; out vec3 vW;",
    "out float vAcross; out vec3 vSide; out vec3 vFront; flat out float vRad;",
    "vec2 onCanvas(vec3 w) { vec3 q = w - uFrom; float d = dot(q, uToShip); float k = uEye > 0.0 ? (d + uEye) / uEye : 1.0;",
    "  return vec2(dot(q, uRight) * uNdc.x + uNdc.y * k, -dot(q, uUp) * uNdc.z + uNdc.w * k) / k * uPx; }",
    "void main() {",
    "  vHow = " + SOLID.toFixed(1) + ";",
    "  vec4 a = place(aA, aFlags.x, aFlags.z); vec4 b = place(aB, aFlags.x, aFlags.z);",
    "  vec2 sa = a.xy / a.w; vec2 sb = b.xy / b.w;",
    "  vec2 dir = (sb - sa) * uPx; float len = length(dir);",
    "  dir = len > 1e-6 ? dir / len : vec2(1.0, 0.0); vec2 nrm = vec2(-dir.y, dir.x);",
    "  vec4 at = aEnd.x > 0.5 ? b : a; vec2 s = aEnd.x > 0.5 ? sb : sa;",
    "  float half_w = 0.5 * aWidth * uPxRatio / (uEye > 0.0 ? at.w : 1.0);",
    "  vec2 off = nrm * aEnd.y * half_w + dir * (aEnd.x > 0.5 ? half_w : -half_w);",
    "  gl_Position = vec4((s + off / uPx) * at.w, at.z, at.w);",
    "  vec3 q = world(aEnd.x > 0.5 ? aB : aA, aFlags.x); vW = q; vH = q.z; vZ = dot(q, uToShip); vSea = aFlags.y;",
    "  vCol = aCol; vCull = 0.0; vNum = aFlags.w;",
    "  vec3 wa = world(aA, aFlags.x); vec3 wb = world(aB, aFlags.x); vec3 d = wb - wa; float dl = length(d);",
    "  d = dl > 1e-6 ? d / dl : vec3(0.0, 0.0, 1.0); vec3 mid = 0.5 * (wa + wb);",
    "  vec3 tv = uEye > 0.0 ? normalize(uFrom - uEye * uToShip - mid) : uToViewer;",
    "  vec3 f = tv - d * dot(tv, d); float fl = length(f); f = fl > 1e-4 ? f / fl : tv;",
    "  vec3 side = cross(d, f); if (dot(onCanvas(mid + side) - onCanvas(mid), nrm) < 0.0) side = -side;",
    "  vAcross = aEnd.y; vSide = side; vFront = f; vNrm = f; vRad = aRad; }",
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
    "#ifdef ROD",
    "in float vAcross; in vec3 vSide; in vec3 vFront; flat in float vRad;",
    "#endif",
    "uniform int uMode; uniform vec2 uDepth; out vec4 outColour;",
    "uniform float uLight; uniform vec3 uSun; uniform vec3 uAmb; uniform vec3 uSunCol; uniform vec3 uLines;",
    "uniform vec3 uToViewer; uniform vec3 uLamps[" + MAX_LAMPS + "]; uniform int uLampN; uniform vec3 uLampCol;",
    "uniform vec3 uHaze; uniform float uHazeM; uniform float uOrbit; uniform vec3 uEyeW;",
    "uniform vec4 uFlashes[" + MAX_FLASHES + "]; uniform int uFlashN; uniform vec3 uFlashCol;",
    SHADOWED,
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
    "      if (vHow > 0.5 && dot(n, tv) < 0.0) n = -n; vec3 at = vW;",
    // a spar's round face (V-g22): its normal across its width, the sun's shadow read at its face
    "#ifdef ROD",
    "      n = normalize(vAcross * vSide + sqrt(max(1.0 - vAcross * vAcross, 0.0)) * vFront); at = vW + n * vRad;",
    "#endif",
    "      float s = dot(n, uSun); bool cloth = vHow > " + (CLOTH - 0.5).toFixed(1) + ";",
    "      float lit = cloth && s < 0.0 ? -s * " + TRANSMIT.toFixed(2) + " : max(s, 0.0);",
    // the sun's shadows: the sun on the face, or through a sail from behind, by the share of it
    // that reaches the face past her nearer faces
    "      if (lit > 0.0) lit *= sunlit(at, s < 0.0 ? -n : n);",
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

  // -- the seaway (experiment (h), the owner's V-g27 and V-g29) ------------------------------
  // The sea drawn from the game's own (`physics`'s reduced sea, served by the pilot's server as
  // `own.sea`): each train a sum of regular deep-water waves, from what the server carries of
  // it for the game (`trains`), so that every page and the model's picture draw the same sea at
  // the same tick.
  // - The wind sea: SEA_N waves from SEA_BAND[0] to SEA_BAND[1] of its peak frequency, their
  //   heights by Pierson and Moskowitz's spectrum about the served period, their bearings spread
  //   SEA_SPREAD either side of the wind's; the swell: SWELL_N waves, narrow about its own period
  //   and bearing (SWELL_BAND, SWELL_SPREAD). Their heights so that the drawn significant height
  //   (four times the root of the variance) is the served; their bearings within the spread and
  //   their phases by numbers of the game's seed. A swell within five points of the wind sea is
  //   the same water, as the engine counts it: the greater of the two drawn alone (the server's
  //   rule, so that it is eased).
  // - Carried, never counted from the start (the owner's V-g36): the server eases each train's
  //   height, period and bearing toward the served, and sums its frequency over the game's time
  //   and its square along her way over the ground; the page carries each train on between
  //   askings by the server's own rule (`trainsAt`; `pilot_ships.train_carried`), so that each
  //   asking takes up where the page had come to. Each wave's phase at her middle is had from
  //   those sums, its height, length and bearing from the train's as eased. A change of the sea
  //   moves the waves a little at a time, never at once.
  // - Her roll is the waves' slope across her through her natural roll as a driven oscillator
  //   (her roll period served, ROLL_DAMPING the engine's), each wave at the frequency she meets
  //   it; her heave the water's height under her middle, each wave by the engine's length rule
  //   (PITCH_WAVE_LENGTHS). Both scaled so that their heavier swings (MOTION_GAIN times their
  //   significant) are the engine's served roll and heave: the log and the picture agree in size.
  // - The ships in sight ride the same water at their places, by their own roll periods, at her
  //   scale.
  // Judgement throughout, the engine holding no more than a height, a period and a bearing a train.
  var SEA_N = 10, SEA_BAND = [0.75, 2.5], SEA_SPREAD = (35 * Math.PI) / 180;
  var SWELL_N = 4, SWELL_BAND = [0.88, 1.15], SWELL_SPREAD = (8 * Math.PI) / 180;
  var MAX_WAVES = 16, G_MS2 = 9.81;
  // the five points of Gauss and Legendre over which a train's run is summed: the server's own
  // (`pilot_ships.SEA_NODES`, `SEA_WEIGHTS`), which these must match
  var SEA_NODES = [-0.906179845938664, -0.5384693101056831, 0, 0.5384693101056831, 0.906179845938664];
  var SEA_WEIGHTS = [0.2369268850561891, 0.4786286704993665, 0.5688888888888889, 0.4786286704993665, 0.2369268850561891];
  var ROLL_DAMPING = 0.2, MOTION_GAIN = 1.27, PITCH_WAVE_LENGTHS = 2.0;
  // a roll named for the guns (V-g29) is a swing past level that goes on to this share of her
  // significant roll (judgement: the shorter sea's wavering about level is no roll to a gun
  // captain)
  var ROLL_NAMED_SHARE = 0.3;
  // the sea's march: the steps a ray takes from the flat water toward the waves' height (two: a
  // third moved under 1% of the orbit's pixels by more than 8 levels in 255 and cost a sixth
  // more); the whitecaps from WHITECAP_MS of wind (a moderate breeze's, where they begin), full
  // at WHITECAP_FULL_MS, on the crests above WHITECAP_ABOVE of the drawn sea's highest
  var SEA_MARCH = 2, WHITECAP_MS = 5.5, WHITECAP_FULL_MS = 14, WHITECAP_ABOVE = 0.55;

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
    // the seaway (experiment (h)): each wave's [dx, dy, k, a] in her axes and its phase at her
    // middle, how many, the pixel's angle, the waves' summed heights, the whitecaps' share by the
    // wind, and the water's depth written (uClipS the orbit's near and far) for her waterline
    "uniform vec4 uWave[" + MAX_WAVES + "]; uniform float uWavePh[" + MAX_WAVES + "]; uniform int uWaveN;",
    "uniform float uPxAng; uniform float uWaveHigh; uniform float uFoam; uniform vec2 uClipS;",
    SHADOWED,
    // the water's height at `p` and its slopes, the waves shorter than a few of the pixel's
    // footprint there (`fp`, metres) let go, the longest first
    "vec3 waveAt(vec2 p, float fp) { vec3 r = vec3(0.0);",
    "  for (int i = 0; i < " + MAX_WAVES + "; i++) { if (i >= uWaveN) break; vec4 w = uWave[i];",
    "    float f = smoothstep(2.0 * fp, 6.0 * fp, 6.2832 / w.z); if (f <= 0.0) break;",
    "    float th = w.z * dot(w.xy, p) + uWavePh[i]; float a = w.w * f;",
    "    r.x += a * cos(th); r.yz -= a * w.z * sin(th) * w.xy; }",
    "  return r; }",
    // its height alone, for the march (half the work: no slopes)
    "float heightAt(vec2 p, float fp) { float h = 0.0;",
    "  for (int i = 0; i < " + MAX_WAVES + "; i++) { if (i >= uWaveN) break; vec4 w = uWave[i];",
    "    float f = smoothstep(2.0 * fp, 6.0 * fp, 6.2832 / w.z); if (f <= 0.0) break;",
    "    h += w.w * f * cos(w.z * dot(w.xy, p) + uWavePh[i]); }",
    "  return h; }",
    // the light a lit point (along L) sends off the waves to the eye (along -dir): the share of
    // the facets tilted to mirror it, by their slopes' spread (uSlope2) about the water's normal
    // `n`, their reflectance, and the share of them the waves nearer the eye hide when it looks
    // along the sea (Smith's)
    "float glint(vec3 L, vec3 dir, float c, vec3 n) { vec3 h = normalize(L - dir); float hz = max(dot(h, n), 0.05);",
    "  float t2 = (1.0 - hz * hz) / (hz * hz), f = 0.02 + 0.98 * pow(1.0 - max(dot(-dir, h), 0.0), 5.0);",
    "  float v = c / (max(sqrt(1.0 - c * c), 1e-4) * sqrt(2.0 * uSlope2));",
    "  float seen = v < 1.6 ? (3.535 * v + 2.181 * v * v) / (1.0 + 2.276 * v + 2.577 * v * v) : 1.0;",
    "  return seen * f * exp(-t2 / uSlope2) / (4.0 * uSlope2 * hz * hz * hz * hz * max(c, 0.02)); }",
    "void main() { vec3 dir = normalize(uF + vP.x * uTan.x * uR + vP.y * uTan.y * uU);",
    "  if (dir.z > -1e-5) { vec3 sky = uSky;",
    // the sky: its colour, and with the light the sun's disc and its aureole while it is up
    "    if (uLit > 0.5 && uSun.z > -0.01) { float g = dot(dir, uSun);",
    "      sky += uSunCol * (0.25 * pow(max(g, 0.0), 300.0) + smoothstep(uSunDisc.x, uSunDisc.y, g)); }",
    "    outColour = vec4(min(sky, vec3(1.0)), 1.0); gl_FragDepth = 0.99999; return; }",
    "  float t = -uEyeW.z / dir.z; vec3 at = uEyeW + t * dir; vec3 n = vec3(0.0, 0.0, 1.0); float foam = 0.0;",
    // the seaway (experiment (h)): from the flat water, SEA_MARCH steps along the ray toward where
    // it meets the waves' height; the water's normal there, and its whitecaps on the crests
    "  if (uWaveN > 0) { float fp = 0.0;",
    "    for (int j = 0; j < " + SEA_MARCH + "; j++) { fp = t * uPxAng / max(-dir.z, 0.05);",
    "      t = max((uEyeW.z - heightAt((uEyeW + t * dir).xy, fp)) / -dir.z, 0.0); }",
    "    at = uEyeW + t * dir; vec3 hw = waveAt(at.xy, t * uPxAng / max(-dir.z, 0.05));",
    "    n = normalize(vec3(-hw.y, -hw.z, 1.0));",
    "    foam = uFoam * smoothstep(" + WHITECAP_ABOVE.toFixed(2) + " * uWaveHigh, uWaveHigh, hw.x); }",
    "  float c = max(dot(-dir, n), 0.0);",
    // in her shadow (experiment (d)), the water's own colour lit by less, and no glitter
    "  float sl = uLit > 0.5 && uSun.z > 0.0 ? sunlit(at, n) : 1.0;",
    "  vec3 col = mix(uSea * (1.0 - " + SEA_SHADE.toFixed(2) + " * (1.0 - sl)), uSky, 0.02 + 0.98 * pow(1.0 - c, 5.0));",
    "  col = mix(col, uSky * 1.15 + 0.1, foam);",
    // the glitter on a soft shoulder to white, not cut off at it
    "  if (uLit > 0.5) { col += uSunCol * (1.0 - exp(-0.12 * glint(uSun, dir, c, n))) * step(0.0, uSun.z) * sl;",
    "    for (int i = 0; i < " + MAX_LAMPS + "; i++) { if (i >= uLampN) break;",
    "      vec3 L = uLamps[i] - at; col += uLampSea * (1.0 - exp(-240.0 * glint(normalize(L), dir, c, n) / dot(L, L))); } }",
    // the guns' flashes on the water, by day or night
    "  for (int i = 0; i < " + MAX_FLASHES + "; i++) { if (i >= uFlashN) break;",
    "    vec3 L = uFlashes[i].xyz - at; col += uFlashCol * 0.5 * (1.0 - exp(-40.0 * uFlashes[i].w * glint(normalize(L), dir, c, n) / dot(L, L))); }",
    "  col = mix(col, uSky, 1.0 - exp(-t / uHazeM));",
    // the water's depth, as the ships' (`onEye`), so that a crest hides what lies below it
    "  float m = max(dot(at - uEyeW, uF), 1e-4);",
    "  gl_FragDepth = uWaveN > 0 ? 0.5 + 0.5 * (uClipS.y + uClipS.x - 2.0 * uClipS.x * uClipS.y / m) / (uClipS.y - uClipS.x) : gl_FragCoord.z;",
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
    "out vec2 vUV; out float vAlpha; out float vSeed; out vec3 vW; out float vZ; out vec3 vS;",
    "void main() { vec2 k = aC * 2.0 - 1.0; vec4 c = place(aCentre, 1.0, 0.0);",
    "  gl_Position = c + vec4(k.x * aSize * uNdc.x, -k.y * aSize * uNdc.z, 0.0, 0.0);",
    "  vUV = k; vAlpha = aAlpha; vSeed = aSeed; vW = world(aCentre, 1.0); vZ = dot(vW, uToShip);",
    "  vS = vW + aSize * (k.x * uRight + k.y * uUp); }",
  ].join("\n");
  var SMOKE_FS = [
    "#version 300 es",
    "precision highp float;",
    "in vec2 vUV; in float vAlpha; in float vSeed; in vec3 vW; in float vZ; in vec3 vS; out vec4 outColour;",
    "uniform vec3 uSmoke; uniform float uLight; uniform vec3 uSun; uniform vec3 uAmb; uniform vec3 uSunCol;",
    "uniform vec3 uRight; uniform vec3 uUp; uniform vec3 uToViewer; uniform float uOrbit; uniform vec3 uEyeW;",
    "uniform vec3 uLamps[" + MAX_LAMPS + "]; uniform int uLampN; uniform vec3 uLampCol;",
    "uniform vec4 uFlashes[" + MAX_FLASHES + "]; uniform int uFlashN; uniform vec3 uFlashCol;",
    "uniform vec3 uHaze; uniform float uHazeM;",
    SHADOWED,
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
    "    rgb *= uAmb + uSunCol * (0.35 + 0.65 * max(dot(n, uSun), 0.0)) * sunlit(vS, vec3(0.0)) + lamps + glow; }",
    "  else rgb *= 1.0 + glow;",
    "  rgb = min(rgb, vec3(1.0));",
    "  if (uHazeM > 0.0) rgb = mix(rgb, uHaze, 1.0 - exp(-max(vZ, 0.0) / uHazeM));",
    "  outColour = vec4(rgb * a, a); }",
  ].join("\n");

  // the sun's shadows (experiment (d)): her faces' depths as the sun sees them, into the map;
  // what lies below the water casts none
  var SHADOW_VS = [
    "#version 300 es",
    "in vec3 aPos; in vec4 aFlags;",
    COMMON,
    "uniform vec4 uSh0; uniform vec4 uSh1; uniform vec4 uSh2; out float vH; out float vSea;",
    "void main() { vec3 q = world(aPos, aFlags.x); vH = q.z; vSea = aFlags.y;",
    "  gl_Position = vec4(dot(uSh0.xyz, q) + uSh0.w, dot(uSh1.xyz, q) + uSh1.w, dot(uSh2.xyz, q) + uSh2.w, 1.0) * 2.0 - 1.0; }",
  ].join("\n");
  var SHADOW_FS = [
    "#version 300 es",
    "precision highp float;",
    "in float vH; in float vSea;",
    "void main() { if (vSea > 0.5 && vH < 0.0) discard; }",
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

  // -- the flags as cloth (experiment (c)) ---------------------------------------------------

  /** Each flag of the skeleton laid out as cloth: its luff's head (`head`, her own axes), its
   *  fly's way as the figures lay it (`flyDir`: to leeward of `angle`, the apparent wind's,
   *  drooped as `project` droops it), its fly and hoist (metres), its grid (nx along the fly, ny
   *  down the hoist, da by db), and its parts and outlines cut along the grid's cells in its own
   *  metres (a along the fly, b down from the head), with their colours, layers and numbers;
   *  kept on the skeleton. */
  function clothTemplate(skeleton, angle) {
    if (skeleton.__cloth && skeleton.__cloth.angle === angle) return skeleton.__cloth;
    var w = P().windVector(angle || 0), wl = Math.hypot(w[0], w[1]) || 1, lee = [w[0] / wl, w[1] / wl];
    var droop = (P().constants.FLAG_DROOP_DEG * Math.PI) / 180, cd = Math.cos(droop), sd = Math.sin(droop);
    var groups = {}, order = [];
    skeleton.figures.forEach(function (f, fi) {
      if (f.kind !== "flag") return;
      if (!groups[f.of]) {
        groups[f.of] = [];
        order.push(f.of);
      }
      groups[f.of].push({ f: f, num: fi + 1 });
    });
    var flags = order.map(function (of) {
      var figs = groups[of], s0 = Infinity, head = null;
      figs.forEach(function (g) {
        g.f.pts.forEach(function (p) {
          s0 = Math.min(s0, p[0] * lee[0] + p[1] * lee[1]);
        });
      });
      // its luff: its points least far to leeward; its head the highest of them
      figs.forEach(function (g) {
        g.f.pts.forEach(function (p) {
          if (p[0] * lee[0] + p[1] * lee[1] - s0 < 1e-6 && (!head || p[2] > head[2])) head = p;
        });
      });
      var fly = 0, hoist = 0;
      figs.forEach(function (g) {
        g.ab = g.f.pts.map(function (p) {
          var a = ((p[0] - head[0]) * lee[0] + (p[1] - head[1]) * lee[1]) / cd;
          return [a, head[2] - p[2] - a * sd];
        });
        g.ab.forEach(function (q) {
          fly = Math.max(fly, q[0]);
          hoist = Math.max(hoist, q[1]);
        });
      });
      var cell = Math.max(hoist / CLOTH_CELLS, fly / CLOTH_MAX_ALONG);
      var nx = Math.max(2, Math.round(fly / cell)) + 1, ny = Math.max(1, Math.round(hoist / cell)) + 1;
      var da = fly / (nx - 1), db = hoist / (ny - 1);
      var tris = [], segs = [];
      figs.forEach(function (g) {
        var cls = classOf(g.f), st = styleOf(cls[0], cls[1]);
        var layer = FLAG_LAYER * (Number(String(g.f.id).slice(String(g.f.of).length + 1)) || 0);
        var lo = [Infinity, Infinity], hi = [-Infinity, -Infinity];
        g.ab.forEach(function (q) {
          lo = [Math.min(lo[0], q[0]), Math.min(lo[1], q[1])];
          hi = [Math.max(hi[0], q[0]), Math.max(hi[1], q[1])];
        });
        if (st.fill) {
          var col = [st.fill[0], st.fill[1], st.fill[2], st.fill[3] * st.opacity];
          for (var i = Math.max(0, Math.floor(lo[0] / da) - 1); i < Math.min(nx - 1, Math.ceil(hi[0] / da) + 1); i++) {
            for (var j = Math.max(0, Math.floor(lo[1] / db) - 1); j < Math.min(ny - 1, Math.ceil(hi[1] / db) + 1); j++) {
              var piece = clipToCell(g.ab, i * da, (i + 1) * da, j * db, (j + 1) * db);
              if (piece.length < 3) continue;
              var flat = piece.map(function (q) { return [q[0], q[1], 0]; });
              earClip(flat).forEach(function (t) {
                tris.push({ i: i, j: j, pts: [piece[t[0]], piece[t[1]], piece[t[2]]], col: col, layer: layer, num: g.num });
              });
            }
          }
        }
        if (st.stroke && st.width > 0) {
          var sc = [st.stroke[0], st.stroke[1], st.stroke[2], st.stroke[3] * st.opacity];
          var see = st.opacity < 1 || st.stroke[3] < 1;
          for (var e = 0; e < g.ab.length; e++) {
            splitAtCells(g.ab[e], g.ab[(e + 1) % g.ab.length], da, db, nx, ny).forEach(function (s) {
              segs.push({ i: s.i, j: s.j, a: s.a, b: s.b, col: sc, width: st.width, layer: layer + FLAG_LAYER / 2, num: g.num, clear: see });
            });
          }
        }
      });
      return { id: of + "|" + fly.toFixed(3) + "|" + hoist.toFixed(3), head: head, fly: fly, hoist: hoist, nx: nx, ny: ny, da: da, db: db, flyDir: [lee[0] * cd, lee[1] * cd, -sd], tris: tris, segs: segs };
    });
    skeleton.__cloth = { angle: angle, flags: flags, fill: laidFill(flags), stroke: laidStroke(flags, false), clear: laidStroke(flags, true) };
    return skeleton.__cloth;
  }

  // The flags' fills as the fill layout's floats, all but their places and normals set once:
  // each vertex's flag, its cell's first particle (x3), and where it lies in the cell
  function laidFill(flags) {
    var n = 0;
    flags.forEach(function (F) {
      n += 3 * F.tris.length;
    });
    var a = new Float32Array(n * FILL_FLOATS), ref = new Int32Array(2 * n), at = new Float32Array(2 * n), v = 0;
    flags.forEach(function (F, fi) {
      F.tris.forEach(function (tr) {
        tr.pts.forEach(function (q) {
          a.set([0, 0, 0, tr.col[0], tr.col[1], tr.col[2], tr.col[3], 0, 0, 0, 0, 0, tr.layer, tr.num, 0, 0, 1, CLOTH], v * FILL_FLOATS);
          ref[2 * v] = fi;
          ref[2 * v + 1] = 3 * (tr.j * F.nx + tr.i);
          at[2 * v] = q[0] / F.da - tr.i;
          at[2 * v + 1] = q[1] / F.db - tr.j;
          v++;
        });
      });
    });
    return { a: a, n: a.length, ref: ref, at: at, count: n };
  }

  // The flags' outlines (the see-through ones, or the rest) as the stroke layout's floats, six
  // vertices a piece, all but their ends set once: each piece's flag, and each end's cell's first
  // particle and where it lies in the cell
  function laidStroke(flags, see) {
    var n = 0;
    flags.forEach(function (F) {
      F.segs.forEach(function (sg) {
        if (sg.clear === see) n++;
      });
    });
    var a = new Float32Array(6 * n * STROKE_FLOATS), ref = new Int32Array(3 * n), at = new Float32Array(4 * n), g = 0;
    var corners = [[0, -1], [0, 1], [1, 1], [0, -1], [1, 1], [1, -1]];
    flags.forEach(function (F, fi) {
      F.segs.forEach(function (sg) {
        if (sg.clear !== see) return;
        corners.forEach(function (k, m) {
          a.set([0, 0, 0, 0, 0, 0, k[0], k[1], sg.width, sg.col[0], sg.col[1], sg.col[2], sg.col[3], 0, 0, 0, 0, 0, sg.layer, sg.num], (6 * g + m) * STROKE_FLOATS);
        });
        ref[3 * g] = fi;
        ref[3 * g + 1] = 3 * (sg.j * F.nx + sg.i);
        ref[3 * g + 2] = 3 * (sg.j * F.nx + sg.i);
        at[4 * g] = sg.a[0] / F.da - sg.i;
        at[4 * g + 1] = sg.a[1] / F.db - sg.j;
        at[4 * g + 2] = sg.b[0] / F.da - sg.i;
        at[4 * g + 3] = sg.b[1] / F.db - sg.j;
        g++;
      });
    });
    return { a: a, n: a.length, ref: ref, at: at, count: n };
  }

  // a point of a flag's cloth, where it lies in the cell whose first particle is k (x3), from
  // `arr` (its particles, or their normals) into `out` at `o`
  function onCloth(arr, nx, k, s, t, out, o) {
    var k10 = k + 3, k01 = k + 3 * nx, k11 = k01 + 3;
    for (var m = 0; m < 3; m++) out[o + m] = (arr[k + m] * (1 - s) + arr[k10 + m] * s) * (1 - t) + (arr[k01 + m] * (1 - s) + arr[k11 + m] * s) * t;
  }

  // a polygon ([a, b] points) clipped to the cell [a0, a1] by [b0, b1] (Sutherland and Hodgman)
  function clipToCell(poly, a0, a1, b0, b1) {
    var out = poly;
    [[0, a0, 1], [0, a1, -1], [1, b0, 1], [1, b1, -1]].forEach(function (h) {
      var k = h[0], at = h[1], sgn = h[2], inp = out;
      out = [];
      for (var n = 0; n < inp.length; n++) {
        var p = inp[n], q = inp[(n + 1) % inp.length];
        var pin = (p[k] - at) * sgn >= -1e-12, qin = (q[k] - at) * sgn >= -1e-12;
        if (pin) out.push(p);
        if (pin !== qin) {
          var t = (at - p[k]) / (q[k] - p[k]);
          out.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]);
        }
      }
    });
    return out;
  }

  // a segment cut where it crosses the grid's lines, each piece with its cell
  function splitAtCells(p, q, da, db, nx, ny) {
    var ts = [0, 1];
    [[0, da, nx], [1, db, ny]].forEach(function (h) {
      var k = h[0], step = h[1], lo = Math.min(p[k], q[k]), hi = Math.max(p[k], q[k]);
      if (hi - lo < 1e-12) return;
      for (var m = Math.ceil(lo / step); m * step < hi; m++) {
        var t = (m * step - p[k]) / (q[k] - p[k]);
        if (t > 1e-9 && t < 1 - 1e-9) ts.push(t);
      }
    });
    ts.sort(function (x, y) { return x - y; });
    var out = [];
    for (var n = 0; n + 1 < ts.length; n++) {
      if (ts[n + 1] - ts[n] < 1e-9) continue;
      var a = [p[0] + (q[0] - p[0]) * ts[n], p[1] + (q[1] - p[1]) * ts[n]];
      var b = [p[0] + (q[0] - p[0]) * ts[n + 1], p[1] + (q[1] - p[1]) * ts[n + 1]];
      var mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      out.push({ i: Math.min(nx - 2, Math.max(0, Math.floor(mid[0] / da))), j: Math.min(ny - 2, Math.max(0, Math.floor(mid[1] / db))), a: a, b: b });
    }
    return out;
  }

  /** A flag's cloth at rest as the figures lay it: its particles (x, and xp a step before), its
   *  lengths to keep (structure, shear and bending, each with its stiffness), each particle's
   *  mass. */
  function clothNew(T) {
    var nx = T.nx, ny = T.ny, n = nx * ny, x = new Float64Array(3 * n);
    for (var j = 0; j < ny; j++) for (var i = 0; i < nx; i++) {
      var k = 3 * (j * nx + i);
      x[k] = T.head[0] + T.flyDir[0] * i * T.da;
      x[k + 1] = T.head[1] + T.flyDir[1] * i * T.da;
      x[k + 2] = T.head[2] + T.flyDir[2] * i * T.da - j * T.db;
    }
    // each length: its two particles, its rest, and each end's share of the mending, the luff's
    // none, since it is held
    var cons = [];
    function link(i1, j1, i2, j2, stiff) {
      if (i2 >= nx || j2 >= ny || i2 < 0 || j2 < 0 || (i1 === 0 && i2 === 0)) return;
      var a = j1 * nx + i1, b = j2 * nx + i2, wa = i1 === 0 ? 0 : 1, wb = i2 === 0 ? 0 : 1;
      var d = Math.hypot(x[3 * a] - x[3 * b], x[3 * a + 1] - x[3 * b + 1], x[3 * a + 2] - x[3 * b + 2]);
      cons.push(3 * a, 3 * b, d, (stiff * wa) / (wa + wb), (stiff * wb) / (wa + wb));
    }
    for (var jj = 0; jj < ny; jj++) for (var ii = 0; ii < nx; ii++) {
      link(ii, jj, ii + 1, jj, 1);
      link(ii, jj, ii, jj + 1, 1);
      link(ii, jj, ii + 1, jj + 1, CLOTH_SHEAR);
      link(ii + 1, jj, ii, jj + 1, CLOTH_SHEAR);
      link(ii, jj, ii + 2, jj, CLOTH_BEND);
      link(ii, jj, ii, jj + 2, CLOTH_BEND);
    }
    return { x: x, xp: new Float64Array(x), f: new Float64Array(3 * n), cons: new Float64Array(cons), mass: (CLOTH_KG_M2 * T.fly * T.hoist) / n, head: T.head.slice(), t: null, wall: null, time: 0, acc: 0, nx: nx, ny: ny };
  }

  /** One step of a flag's cloth: the air's pressure on each half-cell, across the cloth and
   *  along it, by the wind there and the cloth's own motion; its weight; Verlet; the luff held;
   *  its lengths kept. `air` is the way the air moves (unit, her own axes), `speed` its speed,
   *  `time` the clock (s). */
  function clothStep(S, T, air, speed, time, dt) {
    var x = S.x, xp = S.xp, f = S.f, nx = T.nx, ny = T.ny, n = nx * ny;
    f.fill(0);
    var sx = -air[1], sy = air[0];
    var k1 = (2 * Math.PI) / CLOTH_WAVES[0], k2 = (2 * Math.PI) / CLOTH_WAVES[1], k3 = (2 * Math.PI) / CLOTH_WAVES[2];
    var half = 0.5 * AIR_KG_M3, inv = 1 / (3 * dt);
    function tri(a, b, c) {
      var a3 = 3 * a, b3 = 3 * b, c3 = 3 * c;
      var ax = x[a3], ay = x[a3 + 1], az = x[a3 + 2];
      var e1x = x[b3] - ax, e1y = x[b3 + 1] - ay, e1z = x[b3 + 2] - az;
      var e2x = x[c3] - ax, e2y = x[c3 + 1] - ay, e2z = x[c3 + 2] - az;
      var nnx = e1y * e2z - e1z * e2y, nny = e1z * e2x - e1x * e2z, nnz = e1x * e2y - e1y * e2x;
      var a2 = Math.sqrt(nnx * nnx + nny * nny + nnz * nnz);
      if (a2 < 1e-12) return;
      var hx = nnx / a2, hy = nny / a2, hz = nnz / a2, area = a2 / 2;
      var cx = (ax + x[b3] + x[c3]) / 3, cy = (ay + x[b3 + 1] + x[c3 + 1]) / 3, cz = (az + x[b3 + 2] + x[c3 + 2]) / 3;
      // the wind at the half-cell, varied along its way in waves that travel with it
      var along = cx * air[0] + cy * air[1] - speed * time;
      var u = speed * (1 + CLOTH_GUST * Math.sin(k1 * along));
      var veer = speed * CLOTH_VEER * Math.sin(k2 * along + 1.3), lift = speed * CLOTH_VEER * 0.6 * Math.sin(k3 * along + 0.7 + cz);
      var vx = air[0] * u + sx * veer - (x[a3] - xp[a3] + x[b3] - xp[b3] + x[c3] - xp[c3]) * inv;
      var vy = air[1] * u + sy * veer - (x[a3 + 1] - xp[a3 + 1] + x[b3 + 1] - xp[b3 + 1] + x[c3 + 1] - xp[c3 + 1]) * inv;
      var vz = lift - (x[a3 + 2] - xp[a3 + 2] + x[b3 + 2] - xp[b3 + 2] + x[c3 + 2] - xp[c3 + 2]) * inv;
      var vn = vx * hx + vy * hy + vz * hz;
      var tx = vx - vn * hx, ty = vy - vn * hy, tz = vz - vn * hz, tl = Math.sqrt(tx * tx + ty * ty + tz * tz);
      var pn = (half * CLOTH_CN * vn * Math.abs(vn) * area) / 3, pt = (half * CLOTH_CF * tl * area) / 3;
      var fx = hx * pn + tx * pt, fy = hy * pn + ty * pt, fz = hz * pn + tz * pt;
      f[a3] += fx; f[a3 + 1] += fy; f[a3 + 2] += fz;
      f[b3] += fx; f[b3 + 1] += fy; f[b3 + 2] += fz;
      f[c3] += fx; f[c3 + 1] += fy; f[c3 + 2] += fz;
    }
    for (var j = 0; j + 1 < ny; j++) for (var i = 0; i + 1 < nx; i++) {
      var k00 = j * nx + i, k10 = k00 + 1, k01 = k00 + nx, k11 = k01 + 1;
      tri(k00, k10, k11);
      tri(k00, k11, k01);
    }
    var dt2 = dt * dt, keep = 1 - CLOTH_DAMP;
    for (var k = 0; k < n; k++) {
      if (k % nx === 0) continue;
      for (var r = 0; r < 3; r++) {
        var p = x[3 * k + r], acc = f[3 * k + r] / S.mass - (r === 2 ? 9.81 : 0);
        x[3 * k + r] = p + (p - xp[3 * k + r]) * keep + acc * dt2;
        xp[3 * k + r] = p;
      }
    }
    // the luff held on its halyard, straight down from the head
    for (var jj = 0; jj < ny; jj++) {
      var kk = 3 * jj * nx;
      x[kk] = xp[kk] = T.head[0];
      x[kk + 1] = xp[kk + 1] = T.head[1];
      x[kk + 2] = xp[kk + 2] = T.head[2] - jj * T.db;
    }
    var cons = S.cons, nc = cons.length;
    for (var it = 0; it < CLOTH_ITER; it++) {
      for (var cn = 0; cn < nc; cn += 5) {
        var a = cons[cn], b = cons[cn + 1];
        var dx = x[b] - x[a], dy = x[b + 1] - x[a + 1], dz = x[b + 2] - x[a + 2];
        var d = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (d < 1e-12) continue;
        var r = (d - cons[cn + 2]) / d, ra = r * cons[cn + 3], rb = r * cons[cn + 4];
        x[a] += dx * ra;
        x[a + 1] += dy * ra;
        x[a + 2] += dz * ra;
        x[b] -= dx * rb;
        x[b + 1] -= dy * rb;
        x[b + 2] -= dz * rb;
      }
    }
  }

  /** The flags as cloth now (`o`: {t, the game's clock in seconds; wall, the page's own; angle
   *  and speed, the apparent wind's}): each flag's cloth carried on from the last frame on the
   *  canvas's context by the game's time since (none while the clock is held), its steps capped
   *  by the page's time (CLOTH_MAX_RATE, CLOTH_MAX_FRAME_S), or let settle CLOTH_SETTLE_S when
   *  new; and its parts and outlines laid on it: {fill, stroke, clear} (each {a, n}, the
   *  layouts' floats), `ms`, the cloth's work, and `steps`, the steps taken. */
  function clothOf(c, skeleton, o, key) {
    var t0 = now();
    var T = clothTemplate(skeleton, o.angle || 0);
    // another ship's flags (experiment (e)) kept apart by her key
    var states = key ? (c.clothsOf || (c.clothsOf = {}))[key] || (c.clothsOf[key] = {}) : c.cloths || (c.cloths = {}), seen = {};
    var w = P().windVector(o.angle || 0), wl = Math.hypot(w[0], w[1]) || 1, air = [w[0] / wl, w[1] / wl, 0];
    var speed = Math.max(o.speed || 0, 0), steps = 0, moved = false;
    var live = T.flags.map(function (F) {
      seen[F.id] = true;
      var S = states[F.id];
      if (!S || S.nx !== F.nx || S.ny !== F.ny) {
        S = states[F.id] = clothNew(F);
        S.t = o.t;
        S.wall = o.wall;
        for (var s = 0; s < CLOTH_SETTLE_S / CLOTH_STEP_S; s++) clothStep(S, F, air, speed, s * CLOTH_STEP_S, CLOTH_STEP_S);
        S.time = CLOTH_SETTLE_S;
        moved = true;
      }
      // the game's time since the last frame, no more than the page's own allows
      var most = CLOTH_MAX_RATE * Math.min(Math.max(o.wall - S.wall, 0), CLOTH_MAX_FRAME_S);
      S.acc += Math.min(Math.max(o.t - S.t, 0), most);
      S.t = o.t;
      S.wall = o.wall;
      while (S.acc >= CLOTH_STEP_S) {
        S.time += CLOTH_STEP_S;
        clothStep(S, F, air, speed, S.time, CLOTH_STEP_S);
        S.acc -= CLOTH_STEP_S;
        steps++;
      }
      // each particle's normal, across its neighbours
      var x = S.x, nx = F.nx, ny = F.ny, nm = S.nm || (S.nm = new Float64Array(3 * nx * ny));
      for (var j = 0; j < ny; j++) for (var i = 0; i < nx; i++) {
        var a = 3 * (j * nx + Math.min(i + 1, nx - 1)), b = 3 * (j * nx + Math.max(i - 1, 0));
        var cc = 3 * (Math.min(j + 1, ny - 1) * nx + i), d = 3 * (Math.max(j - 1, 0) * nx + i);
        var ux = x[a] - x[b], uy = x[a + 1] - x[b + 1], uz = x[a + 2] - x[b + 2];
        var vx = x[cc] - x[d], vy = x[cc + 1] - x[d + 1], vz = x[cc + 2] - x[d + 2];
        var k = 3 * (j * nx + i);
        nm[k] = uy * vz - uz * vy;
        nm[k + 1] = uz * vx - ux * vz;
        nm[k + 2] = ux * vy - uy * vx;
      }
      return S;
    });
    // the parts and outlines laid on the cloth, in place
    var L = T.fill;
    for (var v = 0; v < L.count; v++) {
      var F = T.flags[L.ref[2 * v]], S = live[L.ref[2 * v]], k = L.ref[2 * v + 1], s = L.at[2 * v], t = L.at[2 * v + 1];
      onCloth(S.x, F.nx, k, s, t, L.a, v * FILL_FLOATS);
      onCloth(S.nm, F.nx, k, s, t, L.a, v * FILL_FLOATS + 14);
    }
    [T.stroke, T.clear].forEach(function (G) {
      for (var g = 0; g < G.count; g++) {
        var F = T.flags[G.ref[3 * g]], S = live[G.ref[3 * g]], o0 = 6 * g * STROKE_FLOATS;
        onCloth(S.x, F.nx, G.ref[3 * g + 1], G.at[4 * g], G.at[4 * g + 1], G.a, o0);
        onCloth(S.x, F.nx, G.ref[3 * g + 2], G.at[4 * g + 2], G.at[4 * g + 3], G.a, o0 + 3);
        for (var m = 1; m < 6; m++) G.a.copyWithin(o0 + m * STROKE_FLOATS, o0, o0 + 6);
      }
    });
    Object.keys(states).forEach(function (id) {
      if (!seen[id]) delete states[id];
    });
    // how many times the cloth has moved on this context (the sun's shadows draw it anew then)
    if ((steps || moved) && !key) c.clothMoves = (c.clothMoves || 0) + 1;
    return { fill: T.fill, stroke: T.stroke, clear: T.clear, flags: T.flags.length, ms: now() - t0, steps: steps };
  }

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

  var LAYOUT = {
    fill: [["aPos", 3], ["aCol", 4], ["aOut", 3], ["aFlags", 4], ["aNrm", 3], ["aHow", 1]],
    stroke: [["aA", 3], ["aB", 3], ["aEnd", 2], ["aWidth", 1], ["aCol", 4], ["aOut", 3], ["aFlags", 4]],
    rod: [["aA", 3], ["aB", 3], ["aEnd", 2], ["aWidth", 1], ["aCol", 4], ["aOut", 3], ["aFlags", 4], ["aRad", 1]],
  };

  /** A context on `canvas` with its programs, kept on the canvas. */
  function contextOf(canvas, opts) {
    if (canvas.__shipgl) return canvas.__shipgl;
    var gl = canvas.getContext("webgl2", { antialias: !(opts && opts.noAntialias), premultipliedAlpha: true, alpha: true, preserveDrawingBuffer: !!(opts && opts.preserve) });
    if (!gl) return null;
    var c = { gl: gl, fill: compile(gl, FILL_VS, FS), stroke: compile(gl, STROKE_VS, FS), sea: compile(gl, SEA_VS, SEA_FS), lamp: compile(gl, LAMP_VS, LAMP_FS), orbitSea: compile(gl, ORBIT_SEA_VS, ORBIT_SEA_FS), smoke: compile(gl, SMOKE_VS, SMOKE_FS) };
    // the sun's shadows: the map's program, drawn from her faces' vertex arrays, and a map of one
    // texel for the shaders while there is none
    c.shadowProg = compile(gl, SHADOW_VS, SHADOW_FS, { aPos: gl.getAttribLocation(c.fill, "aPos"), aFlags: gl.getAttribLocation(c.fill, "aFlags") });
    c.noShadow = depthTexture(gl, 1);
    // the spars as round things (V-g22): their program, and their quads turned to the sun for the
    // map, drawn by the map's program from a vertex array of the faces' layout
    c.rod = compile(gl, ROD_VS, FS.replace("#version 300 es", "#version 300 es\n#define ROD"));
    c.rodShadow = bind(c, c.fill, LAYOUT.fill, null);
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
    // the flags as cloth: their fills, outlines and see-through outlines, laid anew each frame
    c.clothParts = [bind(c, c.fill, LAYOUT.fill, null), bind(c, c.stroke, LAYOUT.stroke, null), bind(c, c.stroke, LAYOUT.stroke, null)];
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

  function bind(c, prog, layout, data) {
    var gl = c.gl;
    var key = layout === LAYOUT.fill ? "fill" : layout === LAYOUT.rod ? "rod" : "stroke";
    var vao = gl.createVertexArray();
    gl.bindVertexArray(vao);
    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    if (data) gl.bufferData(gl.ARRAY_BUFFER, data.a.subarray(0, data.n), gl.STATIC_DRAW);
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
    return { vao: vao, buf: buf, count: data ? data.n / stride : 0, key: key };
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
    if (mesh.rods) parts.push(bind(c, c.rod, LAYOUT.rod, mesh.rods)); // the spars as round things (V-g22)
    parts.forEach(function (p) {
      p.gl = c.gl;
    });
    parts.gl = c.gl;
    parts.rodList = mesh.rodList || [];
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
    var sh = view.shadow, cl = view.cloth, clothUp = false;
    gl.activeTexture(gl.TEXTURE0 + SHADOW_UNIT);
    gl.bindTexture(gl.TEXTURE_2D, null);
    gl.activeTexture(gl.TEXTURE0);
    if (sh) clothUp = shadowPass(c, ships[0], view);
    gl.activeTexture(gl.TEXTURE0 + SHADOW_UNIT);
    gl.bindTexture(gl.TEXTURE_2D, sh ? c.shadowTex : c.noShadow);
    gl.activeTexture(gl.TEXTURE0);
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
    // the strongest MAX_FLASHES light the faces and the sea, a rocket's none; every one glows
    // (experiment (g))
    var flashAt = [].concat.apply([], flashes.filter(function (f) { return !f.glowOnly; }).slice(0, MAX_FLASHES).map(function (f) { return [f.at[0], f.at[1], f.at[2], f.strength]; }));
    var lampsLit = view.light ? view.light.lamps.slice(0, MAX_LAMPS) : [];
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
        // her lanterns light her alone, another ship's faces taking none of them; with the ships
        // in sight as themselves (experiment (e)), every lantern lights every ship
        gl.uniform1i(gl.getUniformLocation(prog, "uLampN"), ship === ships[0] || view.lightOthers ? lampsLit.length : 0);
        if (lampsLit.length) {
          gl.uniform3fv(gl.getUniformLocation(prog, "uLamps"), [].concat.apply([], lampsLit.map(function (q) { return heeled(q, Math.cos(ships[0].heel || 0), Math.sin(ships[0].heel || 0), 0); })));
          gl.uniform3fv(gl.getUniformLocation(prog, "uLampCol"), scale3(LAMP_COLOUR, LAMP_K * L.night));
        }
      }
      shadowUniforms(gl, prog, sh);
      // the guns' flashes light her alone, as her lanterns do; every ship, with the ships in sight
      var nf = ship === ships[0] || view.lightOthers ? flashAt.length / 4 : 0;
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
      var os = c.orbitSea, L0 = view.light, lamps = lampsLit;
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
      shadowUniforms(gl, os, sh);
      // the seaway (experiment (h)): its waves, and the water's depth written for her waterline
      var wv = view.waves;
      gl.uniform1i(gl.getUniformLocation(os, "uWaveN"), wv ? wv.n : 0);
      if (wv) {
        gl.uniform4fv(gl.getUniformLocation(os, "uWave"), wv.w);
        gl.uniform1fv(gl.getUniformLocation(os, "uWavePh"), wv.ph);
        gl.uniform1f(gl.getUniformLocation(os, "uPxAng"), (2 * Math.tan(ORBIT_FOV / 2)) / H);
        gl.uniform1f(gl.getUniformLocation(os, "uWaveHigh"), wv.high);
        gl.uniform1f(gl.getUniformLocation(os, "uFoam"), smooth(WHITECAP_MS, WHITECAP_FULL_MS, view.wind));
        gl.uniform2f(gl.getUniformLocation(os, "uClipS"), o.clip[0], o.clip[1]);
      }
      gl.uniform1i(gl.getUniformLocation(os, "uFlashN"), flashAt.length / 4);
      if (flashAt.length) {
        gl.uniform4fv(gl.getUniformLocation(os, "uFlashes"), flashAt);
        gl.uniform3fv(gl.getUniformLocation(os, "uFlashCol"), FLASH_COLOUR);
      }
      gl.uniform1i(gl.getUniformLocation(os, "uLampN"), lamps.length);
      if (lamps.length) {
        gl.uniform3fv(gl.getUniformLocation(os, "uLamps"), [].concat.apply([], lamps.map(function (q) { return heeled(q, Math.cos(ships[0].heel || 0), Math.sin(ships[0].heel || 0), 0); })));
        gl.uniform3fv(gl.getUniformLocation(os, "uLampSea"), scale3(LAMP_COLOUR, 0.45 * L0.night));
      }
      gl.depthMask(!!wv);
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
      var hl = lampsLit.map(function (q) {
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
    if (sh && !view.mode) {
      // the spars as round things (V-g22), each over its own stroke, lit across its width
      ships.forEach(function (ship) {
        var p = ship.parts[3];
        if (!p || !p.count) return;
        uniforms(c.rod, ship);
        gl.bindVertexArray(p.vao);
        gl.drawArrays(gl.TRIANGLES, 0, p.count);
      });
    }
    // the flags as cloth, on her and on every ship drawn as herself (their fills sent to the card
    // once a frame: already, where the sun's shadows took them)
    function clothPass(i, prog) {
      var part = c.clothParts[i], data = [cl.fill, cl.stroke, cl.clear][i];
      if (!data.n) return;
      gl.bindBuffer(gl.ARRAY_BUFFER, part.buf);
      if (i || !clothUp) gl.bufferData(gl.ARRAY_BUFFER, data.a.subarray(0, data.n), gl.DYNAMIC_DRAW);
      ships.forEach(function (ship) {
        if (ship.parts !== ships[0].parts) return;
        uniforms(prog, ship);
        gl.bindVertexArray(part.vao);
        gl.drawArrays(gl.TRIANGLES, 0, data.n / (i ? STROKE_FLOATS : FILL_FLOATS));
      });
    }
    if (cl) {
      clothPass(0, c.fill);
      clothPass(1, c.stroke);
    }
    // another ship's flags as cloth (experiment (e)), each on her own
    function otherCloth(i, prog) {
      (view.otherCloths || []).forEach(function (oc) {
        var part = c.clothParts[i], data = [oc.cl.fill, oc.cl.stroke, oc.cl.clear][i];
        if (!data.n) return;
        gl.bindBuffer(gl.ARRAY_BUFFER, part.buf);
        gl.bufferData(gl.ARRAY_BUFFER, data.a.subarray(0, data.n), gl.DYNAMIC_DRAW);
        uniforms(prog, ships[oc.ship]);
        gl.bindVertexArray(part.vao);
        gl.drawArrays(gl.TRIANGLES, 0, data.n / (i ? STROKE_FLOATS : FILL_FLOATS));
      });
    }
    otherCloth(0, c.fill);
    otherCloth(1, c.stroke);
    if (!view.mode) {
      // the see-through strokes (the faint lines), left out of the measures
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      pass(2);
      if (cl) clothPass(2, c.stroke);
      otherCloth(2, c.stroke);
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
          gl.uniform3fv(gl.getUniformLocation(c.lamp, "uLampCol"), scale3(f.colour || FLASH_COLOUR, Math.min(1, f.strength / FLASH_K)));
          gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(f.at), gl.DYNAMIC_DRAW);
          gl.drawArrays(gl.POINTS, 0, 1);
        });
      }
    }
    gl.bindVertexArray(null);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
  }

  /** The sun's shadows (experiment (d)): the map drawn anew for `ship` (the ship followed: her
   *  faces, and her flags as cloth) where `view.shadow.key` differs from the last drawn; true
   *  where the cloth's fills were sent to the card for it. */
  function shadowPass(c, ship, view) {
    var gl = c.gl, sh = view.shadow, cl = view.cloth;
    if (!c.shadowTex || c.shadowPx !== sh.px) {
      // a map of the size asked (the model's picture may ask a finer one: experiment (f))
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
    if (c.shadowKey === sh.key) return false;
    var sent = false, sp = c.shadowProg;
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
    gl.uniform2f(gl.getUniformLocation(sp, "uHeel"), Math.cos(ship.heel || 0), Math.sin(ship.heel || 0));
    gl.uniform2f(gl.getUniformLocation(sp, "uTurn"), Math.cos(ship.turn || 0), Math.sin(ship.turn || 0));
    gl.uniform3f(gl.getUniformLocation(sp, "uAt"), ship.at[0], ship.at[1], ship.at[2]);
    gl.uniform1f(gl.getUniformLocation(sp, "uCurve"), view.curve || 0);
    ["uSh0", "uSh1", "uSh2"].forEach(function (name, i) {
      gl.uniform4fv(gl.getUniformLocation(sp, name), sh.rows[i]);
    });
    var faces = ship.parts[0];
    if (faces.count) {
      gl.bindVertexArray(faces.vao);
      gl.drawArrays(gl.TRIANGLES, 0, faces.count);
    }
    var rq = rodQuads(ship.parts.rodList, ship.heel, view.light.sun);
    if (rq.length) {
      // the spars (V-g22): each a quad of its true width about its axis, turned to the sun
      gl.bindBuffer(gl.ARRAY_BUFFER, c.rodShadow.buf);
      gl.bufferData(gl.ARRAY_BUFFER, rq, gl.DYNAMIC_DRAW);
      gl.bindVertexArray(c.rodShadow.vao);
      gl.drawArrays(gl.TRIANGLES, 0, rq.length / FILL_FLOATS);
    }
    if (cl && cl.fill.n) {
      var part = c.clothParts[0];
      gl.bindBuffer(gl.ARRAY_BUFFER, part.buf);
      gl.bufferData(gl.ARRAY_BUFFER, cl.fill.a.subarray(0, cl.fill.n), gl.DYNAMIC_DRAW);
      gl.bindVertexArray(part.vao);
      gl.drawArrays(gl.TRIANGLES, 0, cl.fill.n / FILL_FLOATS);
      sent = true;
    }
    gl.bindVertexArray(null);
    gl.disable(gl.POLYGON_OFFSET_FILL);
    gl.depthFunc(gl.LEQUAL);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    c.shadowKey = sh.key;
    return sent;
  }

  /** The spars' quads for the sun's map (V-g22): each spar (`rodList`) as the sun sees a round
   *  spar, a quad about its axis its diameter across, square to the sun and to the axis; laid
   *  heeled, in the faces' layout, its points marked upright so that the map's program takes
   *  them as they are. */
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
  function coastPlace(mesh, here, heading, from) {
    // its middle by her reckoned place (`here`), or as served from her truth (`from`: metres
    // north and east, V-g17)
    var n = from ? from[0] : 0, e = from ? from[1] : 0;
    if (!from) {
      var kx = M_PER_DEG * Math.cos((here.lat * Math.PI) / 180);
      n = (mesh.origin.lat - here.lat) * M_PER_DEG;
      e = (mesh.origin.lon - here.lon) * kx;
    }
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
    return out.slice(0, SHIP_LAMPS);
  }

  // The night signals (experiment (g), the owner's V-g21), drawn from the words of what is shown
  // or fired (`Entry.show`, `Entry.fire`, the private table's), on the game's clock from the
  // hoist's breaking out; judgement where the books give no times. In the words' order, one after
  // another: a gun every SIGNAL_GUN_S (QUICK_GUN_S quick, SLOW_GUN_S slow), "a minute after" from
  // the last gun before; a rocket ROCKET_GAP_S after what went before; a false fire burning
  // FALSE_FIRE_S; lanterns shown from where their words come until the signal is hauled down;
  // guns "at intervals" or "repeated" every INTERVAL_GUN_S, "every half hour" every 1800 s
  var SIGNAL_GUN_S = 5, QUICK_GUN_S = 2, SLOW_GUN_S = 15, INTERVAL_GUN_S = 120, ROCKET_GAP_S = 4;
  var FALSE_FIRE_S = 60;
  var NUMBER_WORDS = { a: 1, an: 1, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8 };
  var NW = "\\b(a|an|one|two|three|four|five|six|seven|eight)";
  var SIGNAL_PLACES = "(mizen peak|ensign staff|main topmast head|fore topmast head|mizen topmast head|masthead)";
  // how they are drawn (judgement, the books giving no figures): a signal's lanterns SIGNAL_GAP_M
  // apart, hung below their place, or, fore and aft with no place, at her mastheads and her
  // ensign staff; a rocket let go from her lee quarter, rising to ROCKET_ABOVE_M above her
  // highest masthead (far less than a signal rocket rose, so that its burst is seen within the
  // view about her, which frames her with little above her trucks) in ROCKET_RISE_S with ROCKET_TRAIL sparks behind it, then bursting into ROCKET_STARS stars thrown
  // at ROCKET_STAR_MS and slowed by the air in ROCKET_STAR_DRAG_S, sinking as they fade to
  // ROCKET_STAR_SINK_MS (reached in about ROCKET_STAR_SINK_S), burning ROCKET_BURST_S (the owner's
  // V-g31: longer, and falling farther, than the 1.6 s and 5 m first drawn); a false fire held FALSE_FIRE_OUT_M out
  // beyond her quarter and FALSE_FIRE_UP_M above her rail, burning at about FALSE_FIRE_K with a
  // flicker, its smoke let go every FALSE_FIRE_SMOKE_S; at most MAX_GLOWS glows in all, the
  // lanterns and the flashes lighting her faces the first MAX_LAMPS and MAX_FLASHES of them
  var SIGNAL_GAP_M = 1.5, ROCKET_ABOVE_M = 6, ROCKET_RISE_S = 2.5, ROCKET_TRAIL = 4, ROCKET_STARS = 10;
  var ROCKET_STAR_MS = 12, ROCKET_STAR_DRAG_S = 0.8, ROCKET_STAR_SINK_MS = 4.5, ROCKET_STAR_SINK_S = 0.45;
  var ROCKET_BURST_S = 4.0, FALSE_FIRE_OUT_M = 1.0, FALSE_FIRE_UP_M = 1.5;
  var FALSE_FIRE_K = 1.5, FALSE_FIRE_SMOKE_S = 4, MAX_GLOWS = 48;
  var ROCKET_COLOUR = [1.0, 0.9, 0.7], STAR_COLOUR = [1.0, 0.97, 0.9], FALSE_FIRE_COLOUR = [0.8, 0.88, 1.0];

  /** What the words of a night or fog signal show, on its own clock from its breaking out:
   *  {lights: [{t, figure, n, low, place, digits}], guns: [t], rockets: [t], fires: [{t, side}],
   *  every (s, the guns repeated so, else 0), unread: [the words drawn as nothing]}. */
  function nightShow(words) {
    var w = String(words || "").toLowerCase().replace(/^at anchor,\s*/, "").replace(/guns, \w+ quick and \w+ slow/, "guns");
    var show = { lights: [], guns: [], rockets: [], fires: [], every: 0, unread: [] };
    var found = [];
    function scan(re, fn) {
      var m;
      re.lastIndex = 0;
      while ((m = re.exec(w))) found.push({ at: m.index, end: m.index + m[0].length, m: m, fn: fn });
    }
    var n = function (word) { return NUMBER_WORDS[word] || 1; };
    // lanterns and lights
    scan(/lanterns in the figures of no\. (\d+)/g, function (m, c) { show.lights.push({ t: c.t, figure: "column", n: m[1].length, digits: m[1] }); });
    scan(/the night signal no\. (\d+) by lanterns/g, function (m, c) { show.lights.push({ t: c.t, figure: "column", n: m[1].length, digits: m[1] }); });
    scan(/lights at every masthead/g, function (m, c) { show.lights.push({ t: c.t, figure: "mastheads", n: 0 }); });
    scan(new RegExp(NW + " lanterns? high and " + NW + " lanterns? low", "g"), function (m, c) { show.lights.push({ t: c.t, figure: "high and low", n: n(m[1]), low: n(m[2]) }); });
    scan(new RegExp(NW + " lanterns? in one place", "g"), function (m, c) { show.lights.push({ t: c.t, figure: "one place", n: n(m[1]) }); });
    scan(new RegExp(NW + " lights?(?:,? (abreast|horizontal|one over the other|in a triangle|in a square))?(?: at the " + SIGNAL_PLACES + ")?", "g"), function (m, c) {
      var fig = { abreast: "row", horizontal: "row", "one over the other": "column", "in a triangle": "triangle", "in a square": "square" }[m[2]] || "fore and aft";
      show.lights.push({ t: c.t, figure: fig, n: n(m[1]), place: m[3] });
    });
    // rockets and false fires ("a rocket or false fire", "a rocket or the stern lanterns lit": a
    // rocket, the maker's choice taken)
    scan(new RegExp(NW + " rockets?(?: or (?:a )?false fire| or the stern lanterns (?:left )?lit)?", "g"), function (m, c) {
      for (var i = 0; i < n(m[1]); i++) {
        show.rockets.push(c.t);
        c.t += ROCKET_GAP_S;
      }
    });
    scan(new RegExp(NW + " false fires?(, one after another)?|a bengal light", "g"), function (m, c) {
      var k = m[1] ? n(m[1]) : 1;
      for (var i = 0; i < k; i++) {
        show.fires.push({ t: c.t, side: i % 2 ? -1 : 1 });
        if (m[2]) c.t += FALSE_FIRE_S;
      }
      if (!m[2]) c.t += ROCKET_GAP_S;
    });
    // guns: "N guns [quick|slow|preparatory]", "(a minute|...) after N guns", "N quick", "one for
    // each point altered" (one drawn), "at half a minute's interval"; repeated
    scan(new RegExp("(?:(a full minute|a minute|half a minute|two minutes|half an hour) after )?\\b(" + NW.slice(3, -1) + "|guns)(?: guns?)?(?: (quick|slow|preparatory))?(?: at half a minute's interval)?(?= |,|$)", "g"), function (m, c) {
      var word = m[2], isGun = !!m[1] || /guns?\b/.test(m[0]) || m[3] === "quick" || m[3] === "slow" || /for each point/.test(w.slice(c.end, c.end + 22));
      if (!isGun) return false;
      var k = word === "guns" ? 1 : n(word);
      var gap = m[3] === "quick" ? QUICK_GUN_S : m[3] === "slow" ? SLOW_GUN_S : /half a minute's interval/.test(m[0]) ? 30 : SIGNAL_GUN_S;
      var after = { "a full minute": 60, "a minute": 60, "half a minute": 30, "two minutes": 120, "half an hour": 1800 }[m[1]];
      var t = after !== undefined ? c.lastGun + after : c.t;
      for (var i = 0; i < k; i++) {
        show.guns.push(t + i * gap);
        c.lastGun = t + i * gap;
      }
      c.t = c.lastGun + SIGNAL_GUN_S;
    });
    if (/every half hour/.test(w)) show.every = 1800;
    else if (/every hour/.test(w)) show.every = 3600;
    else if (/each quarter of an hour/.test(w)) show.every = 900;
    else if (/at intervals|repeated/.test(w)) show.every = INTERVAL_GUN_S;
    // in the words' order, the earliest and longest first, none overlapping another
    found.sort(function (a, b) { return a.at - b.at || b.end - a.end; });
    var c = { t: 0, lastGun: 0, end: 0 }, upTo = 0;
    found.forEach(function (f) {
      if (f.at < upTo) return;
      c.end = f.end;
      if (f.fn(f.m, c) === false) return;
      upTo = f.end;
    });
    ["the private signal's lights", "muskets", "musketry", "drum", "bell", "horns", "conchs", "swivel"].forEach(function (k) {
      if (w.indexOf(k) >= 0) show.unread.push(k);
    });
    return show;
  }

  /** Her masts as drawn, foremost first: each {foot, head, top (the topmast's head, else the
   *  mast's), peak (the outer end of a gaff on it, if any)}; and her stern lantern's place. */
  function rigOf(skeleton) {
    if (skeleton.__rig) return skeleton.__rig;
    var sticks = {};
    skeleton.figures.forEach(function (f) {
      if (f.kind !== "spar" || !f.pts) return;
      var stick = String(f.id).split(".")[0];
      var m = sticks[stick] || (sticks[stick] = { foot: null, head: null, top: null, peak: null, high: null });
      f.pts.forEach(function (p) {
        if (f.cls === "mast") {
          if (!m.foot || p[2] < m.foot[2]) m.foot = p;
          if (!m.head || p[2] > m.head[2]) m.head = p;
        } else if (f.cls === "topmast" && (!m.top || p[2] > m.top[2])) m.top = p;
        else if (f.cls === "gaff" && (!m.peak || p[2] > m.peak[2])) m.peak = p;
        if (/mast$/.test(f.cls) && (!m.high || p[2] > m.high[2])) m.high = p;
      });
    });
    var masts = Object.keys(sticks)
      .map(function (k) { return sticks[k]; })
      .filter(function (m) { return m.foot && m.head; })
      .sort(function (a, b) { return b.foot[0] - a.foot[0]; });
    masts.forEach(function (m) {
      m.top = m.top || m.head;
      m.high = m.high || m.top;
    });
    var stern = lanternsOf(skeleton, "stern lantern")[0] || [0, 0, 5];
    var hull = [];
    skeleton.figures.forEach(function (f) {
      if (f.kind === "hull" && f.pts) hull.push.apply(hull, f.pts);
    });
    var half = hull.reduce(function (a, p) { return Math.max(a, Math.abs(p[1])); }, 2);
    return (skeleton.__rig = { masts: masts, stern: stern, half: half });
  }

  /** A signal place's point on her, in her own metres ("mizen peak": the aftermost gaff's outer
   *  end, else the aftermost mast's head; "X topmast head": that mast's topmast head, the mizen
   *  her aftermost, the fore her foremost; "ensign staff": above her stern lantern; "masthead"
   *  and none: her main's highest point, a ship of one mast her only one's). */
  function signalPlaceOf(skeleton, place) {
    var rig = rigOf(skeleton), ms = rig.masts;
    if (!ms.length) return [rig.stern[0], 0, rig.stern[2] + 6];
    var fore = ms[0], aft = ms[ms.length - 1], main = ms.length > 2 ? ms[1] : ms.length > 1 ? (ms[0].high[2] >= ms[1].high[2] ? ms[0] : ms[1]) : ms[0];
    if (place === "mizen peak") return (aft.peak || aft.head).slice();
    if (place === "ensign staff") return [rig.stern[0] - 0.5, 0, rig.stern[2] + 2.6];
    if (place === "fore topmast head") return fore.top.slice();
    if (place === "main topmast head") return main.top.slice();
    if (place === "mizen topmast head") return aft.top.slice();
    return main.high.slice();
  }

  /** The lanterns a night signal shows `s` seconds after it breaks out, in her own metres. */
  function signalLampsOf(skeleton, show, s) {
    var out = [], rig = rigOf(skeleton), g = SIGNAL_GAP_M;
    show.lights.forEach(function (L) {
      if (s < L.t) return;
      var i, p;
      if (L.figure === "mastheads") {
        rig.masts.forEach(function (m) { out.push([m.high[0], 0, m.high[2] + 0.4]); });
        return;
      }
      if (L.figure === "fore and aft" && !L.place && L.n > 1 && rig.masts.length) {
        // fore and aft along her: at her mastheads, foremost first, and her ensign staff,
        // spread over them; more than they hold hung below them in turn
        var at = rig.masts.map(function (m) { return [m.high[0], 0, m.high[2] + 0.4]; });
        at.push(signalPlaceOf(skeleton, "ensign staff"));
        for (i = 0; i < L.n; i++) {
          var j = L.n <= at.length ? Math.round((i * (at.length - 1)) / (L.n - 1)) : i % at.length;
          var q = at[j];
          out.push([q[0], 0, q[2] - g * Math.floor(i / at.length)]);
        }
        return;
      }
      if (L.figure === "high and low") {
        var hi = signalPlaceOf(skeleton, "main topmast head"), lo = rig.masts.length ? rig.masts[Math.min(1, rig.masts.length - 1)].foot : rig.stern;
        for (i = 0; i < L.n; i++) out.push([hi[0] - 0.8, (i - (L.n - 1) / 2) * g, hi[2] - 0.6]);
        for (i = 0; i < L.low; i++) out.push([lo[0] - 1.5, (i - (L.low - 1) / 2) * g, lo[2] + 3]);
        return;
      }
      p = signalPlaceOf(skeleton, L.place);
      var below = L.place === "ensign staff" ? 0 : 0.6;
      for (i = 0; i < L.n; i++) {
        var dy = 0, dz = 0;
        if (L.figure === "row") dy = (i - (L.n - 1) / 2) * g;
        else if (L.figure === "column" || L.figure === "fore and aft") dz = -i * g;
        else if (L.figure === "triangle") { dy = [0, -0.5, 0.5][i % 3] * g; dz = [0, -0.9, -0.9][i % 3] * g; }
        else if (L.figure === "square") { dy = [-0.5, 0.5, -0.5, 0.5][i % 4] * g; dz = [0, 0, -1, -1][i % 4] * g; }
        else if (L.figure === "one place") { dy = [0, 0.3, -0.3, 0, 0.3, -0.3][i % 6]; dz = -0.3 * Math.floor(i / 3); }
        out.push([p[0] - 0.4, dy, p[2] - below + dz]);
      }
    });
    return out;
  }

  /** Her quarter on side `side` (1 starboard, -1 larboard) at her rail, in her own metres. */
  function quarterOf(skeleton, side) {
    var rig = rigOf(skeleton);
    return [rig.stern[0] + 3, side * 0.85 * rig.half, rig.stern[2] - 0.9];
  }

  function hashOf(key, i, k) {
    var x = Math.sin((key % 9973) * 12.9898 + i * 78.233 + k * 37.719) * 43758.5453;
    return x - Math.floor(x);
  }

  /** A night signal's rockets and false fires `s` seconds after it breaks out, as flashes in her
   *  own metres ([{at, radius, strength, colour, glowOnly}], strength 1 for a 6 lb gun's flash
   *  at its first instant); `side` her lee (1 starboard, -1 larboard), `key` a number of the
   *  signal's own, so that the same signal bursts alike in every frame and every view. A
   *  rocket's are `glowOnly`: they glow, and light no face and no sea, being far above her (a
   *  flash's light falls to half in FLASH_HALF_M). */
  function signalFlashesOf(skeleton, show, s, side, key) {
    var out = [];
    show.rockets.forEach(function (t0, r) {
      var u = s - t0;
      if (u < 0 || u > ROCKET_RISE_S + ROCKET_BURST_S) return;
      var q = quarterOf(skeleton, side), rig = rigOf(skeleton);
      var high = rig.masts.reduce(function (a, m) { return Math.max(a, m.high[2]); }, q[2] + 10);
      var up = high + ROCKET_ABOVE_M - q[2];
      var rise = function (v) {
        var f = Math.min(Math.max(v / ROCKET_RISE_S, 0), 1);
        return [q[0] - 0.05 * up * f, q[1] + side * 0.05 * up * f, q[2] + up * (1 - (1 - f) * (1 - f))];
      };
      if (u < ROCKET_RISE_S) {
        out.push({ at: rise(u), radius: 0.3, strength: 1.2, colour: ROCKET_COLOUR, glowOnly: true });
        for (var k = 1; k <= ROCKET_TRAIL; k++) {
          if (u - 0.08 * k > 0) out.push({ at: rise(u - 0.08 * k), radius: 0.18, strength: 0.6 * (1 - k / (ROCKET_TRAIL + 1)), colour: ROCKET_COLOUR, glowOnly: true });
        }
        return;
      }
      var b = u - ROCKET_RISE_S, top = rise(ROCKET_RISE_S), left = 1 - b / ROCKET_BURST_S;
      if (b < 0.2) out.push({ at: top, radius: 2, strength: 3 * (1 - b / 0.2), colour: STAR_COLOUR, glowOnly: true });
      for (var i = 0; i < ROCKET_STARS; i++) {
        var th = (2 * Math.PI * (i + hashOf(key + r, i, 1))) / ROCKET_STARS, el = -0.3 + 1.1 * hashOf(key + r, i, 2);
        var go = ROCKET_STAR_MS * ROCKET_STAR_DRAG_S * (1 - Math.exp(-b / ROCKET_STAR_DRAG_S));
        var sink = ROCKET_STAR_SINK_MS * (b - ROCKET_STAR_SINK_S * (1 - Math.exp(-b / ROCKET_STAR_SINK_S)));
        out.push({ at: [top[0] + go * Math.cos(th) * Math.cos(el), top[1] + go * Math.sin(th) * Math.cos(el), top[2] + go * Math.sin(el) - sink], radius: 0.25 + 0.15 * left, strength: 1.5 * (1 - (1 - left) * (1 - left)), colour: STAR_COLOUR, glowOnly: true });
      }
    });
    show.fires.forEach(function (f) {
      var u = s - f.t;
      if (u < 0 || u > FALSE_FIRE_S) return;
      var q = quarterOf(skeleton, side * f.side);
      var up = Math.min(1, u / 2) * Math.min(1, (FALSE_FIRE_S - u) / 3);
      var flicker = 0.85 + 0.15 * Math.sin(31 * u + key) * Math.sin(17.3 * u + 1);
      out.push({ at: [q[0], q[1] + side * f.side * FALSE_FIRE_OUT_M, q[2] + FALSE_FIRE_UP_M], radius: 0.6, strength: FALSE_FIRE_K * up * flicker, colour: FALSE_FIRE_COLOUR });
    });
    return out;
  }

  /** A night signal's false fires' smoke, as the smoke's rounds ({dt: seconds after it breaks
   *  out, muzzle, dir, scale, seed}), in her own metres. */
  function signalSmokeOf(skeleton, show, side, key) {
    var out = [];
    show.fires.forEach(function (f, j) {
      var q = quarterOf(skeleton, side * f.side);
      for (var u = 0; u < FALSE_FIRE_S; u += FALSE_FIRE_SMOKE_S) {
        out.push({ dt: f.t + u, muzzle: [q[0], q[1] + side * f.side * FALSE_FIRE_OUT_M, q[2] + FALSE_FIRE_UP_M + 0.5], dir: [0, 0, 1], scale: 0.45, seed: (key * 7 + j * 31 + u) % 997 });
      }
    });
    return out;
  }

  /** A point of another ship drawn with her (`o`: {heel, heading, at}, as `render`'s `others`)
   *  in her own unheeled axes, for her heel `heel`: where the shaders put the point heeled and
   *  placed, taken back through her heel; `dir` true for a way, not a place. */
  function intoHers(p, o, heel, dir) {
    var q = heeled(p, Math.cos(o.heel || 0), Math.sin(o.heel || 0), 0);
    var ct = Math.cos(o.heading || 0), st = Math.sin(o.heading || 0);
    var w = [q[0] * ct - q[1] * st, q[0] * st + q[1] * ct, q[2]];
    if (!dir) w = [w[0] + o.at[0], w[1] + o.at[1], w[2] + (o.at[2] || 0)];
    return heeled(w, Math.cos(heel || 0), -Math.sin(heel || 0), 0);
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
   *  light her as her lanterns do and glow; the strongest MAX_FLASHES light her, and up to
   *  MAX_GLOWS glow, each in its own `colour` where it has one (a rocket's, a false fire's).
   *
   *  The night signals (experiment (g)): `opts.signalLamps`, the lanterns of the signals shown,
   *  in her own axes as upright, glow with hers; the first MAX_LAMPS of hers, theirs and the
   *  ships' in sight light the faces and the sea. */
  var shadowSerial = 0;

  // -- the seaway (experiment (h)): its waves and the ships' motion on them (see its constants)

  /** The waves of the served sea in the water, from the trains the server carries (`sea.trains`):
   *  [{to: [north, east] it runs toward, k, w, a, ph, train, c, d, a1}], the longest first, as
   *  at the asking; each wave's `c` its frequency over its train's peak, `d` its bearing off the
   *  train's, and `a1` its height for a train one metre high, for the wave as the train is
   *  carried on (`stateAt`). A train is drawn while its target is above 2 cm, or its height,
   *  easing away, above 2 mm (where it is a few thousandths of the other's at most). None
   *  without the trains. */
  function wavesOf(sea) {
    var out = [], seed = Math.abs(Math.round(sea.seed || 0)), trains = sea.trains || {};
    function train(name, n, band, spread, tag) {
      var tr = trains[name];
      if (!tr || !((tr.m_to === undefined ? tr.m : tr.m_to) > 0.02 || tr.m > 0.002) || !(tr.period_s > 0)) return;
      var wp = (2 * Math.PI) / tr.period_s, step = Math.log(band[1] / band[0]) / n, s = [], tot = 0, i;
      for (i = 0; i < n; i++) {
        var c = band[0] * Math.exp(step * (i + 0.5)), w = wp * c;
        var e = Math.pow(w, -5) * Math.exp(-1.25 * Math.pow(wp / w, 4)) * w * step;
        s.push([w, e, c]);
        tot += e;
      }
      s.forEach(function (x, j) {
        var d = spread * (2 * hashOf(seed + tag, j, 1) - 1), b = tr.from + Math.PI + d;
        var a1 = Math.sqrt((2 * x[1]) / tot) / 4;
        out.push({ to: [Math.cos(b), Math.sin(b)], k: (x[0] * x[0]) / G_MS2, w: x[0], a: a1 * tr.m, a1: a1, ph: 2 * Math.PI * hashOf(seed + tag, j, 2), train: name, c: x[2], d: d });
      });
    }
    train("sea", SEA_N, SEA_BAND, SEA_SPREAD, 101);
    train("swell", SWELL_N, SWELL_BAND, SWELL_SPREAD, 202);
    out.sort(function (a, b) {
      return a.k - b.k;
    });
    return out.slice(0, MAX_WAVES);
  }

  /** A body's response to each of the waves `waves` (as `stateAt` makes them: `a1`, `k`, `w`,
   *  `dh` in the followed ship's axes, `train`) at her place `body.at` (metres in the followed
   *  ship's axes) and turn `body.turn` (her heading less the followed ship's), by her roll
   *  period `body.rollS`, length `body.lengthM` and speed `body.speed` (m/s): per wave, its
   *  slope across her to her roll (gain and lag) and its height to her heave, for its train one
   *  metre high; and each train's share of her roll's and her heave's variance at that height. */
  function responseOf(waves, body) {
    var wn = (2 * Math.PI) / Math.max(body.rollS || 8, 1), turn = body.turn || 0, out = [], vr = {}, vh = {};
    waves.forEach(function (wv) {
      var dx = wv.dh[0], dy = wv.dh[1];
      var across = -dx * Math.sin(turn) + dy * Math.cos(turn), ahead = dx * Math.cos(turn) + dy * Math.sin(turn);
      var we = wv.w - wv.k * (body.speed || 0) * ahead, r = Math.abs(we) / wn;
      var gain = 1 / Math.sqrt((1 - r * r) * (1 - r * r) + 4 * ROLL_DAMPING * ROLL_DAMPING * r * r);
      var lag = (we < 0 ? -1 : 1) * Math.atan2(2 * ROLL_DAMPING * r, 1 - r * r);
      var share = Math.min(1, (2 * Math.PI) / wv.k / (PITCH_WAVE_LENGTHS * (body.lengthM || 40)));
      var roll = wv.a1 * wv.k * across * gain, heave = wv.a1 * share;
      vr[wv.train] = (vr[wv.train] || 0) + (roll * roll) / 2;
      vh[wv.train] = (vh[wv.train] || 0) + (heave * heave) / 2;
      out.push({ roll: roll, lag: lag, heave: heave });
    });
    return { waves: out, vr: vr, vh: vh };
  }

  /** Significant roll and heave by the response `rs` at the trains' heights `trains`. */
  function sigOf(rs, trains) {
    var vr = 0, vh = 0;
    Object.keys(rs.vr).forEach(function (name) {
      var m = trains[name] ? trains[name].m : 0;
      vr += m * m * rs.vr[name];
      vh += m * m * rs.vh[name];
    });
    return { roll: 2 * Math.sqrt(vr), heave: 2 * Math.sqrt(vh) };
  }

  /** The seaway for the served sea (`sea`, the pilot's server's `own.sea`, asked at `tick`) about
   *  her on `heading` (radians true) at `speed` (m/s), or null with no sea to draw: the waves
   *  in her axes as at the asking, her way, and her length. */
  function seawayOf(sea, tick, heading, speed) {
    if (!sea) return null;
    var waves = wavesOf(sea);
    if (!waves.length) return null;
    waves.forEach(function (wv) {
      var rel = Math.atan2(wv.to[1], wv.to[0]) - heading;
      wv.dh = [Math.cos(rel), Math.sin(rel)];
    });
    // her way over the ground as served, as the server carries the trains by it
    var way = sea.run_ms || [0, 0];
    var motion = sea.motion || { roll_deg: sea.roll_deg || 0, heave_m: sea.heave_m || 0, roll_period_s: sea.roll_period_s || 8 };
    return { sea: sea, waves: waves, tick: tick, heading: heading, speed: speed || 0, way: way, motion: motion, rollS: motion.roll_period_s || 8, lengthM: sea.length_m };
  }

  /** Each train of the seaway `sw` carried on from its asking to game time `t` (s), by the
   *  server's own rule (`pilot_ships.train_carried`): its height (`m`), period and bearing
   *  (`from`) eased toward their targets by e = exp(-(t - asking) / ease_s); its peak frequency
   *  summed over the time (`omega`), in closed form; and its square summed along her way over the
   *  ground, along the train's bearing and across it (`p`, `q`), over the five points. */
  function trainsAt(sw, t) {
    var tau = t - sw.tick, vn = sw.way[0], ve = sw.way[1], out = {};
    Object.keys(sw.sea.trains || {}).forEach(function (name) {
      var tr = sw.sea.trains[name], E = tr.ease_s || 1, e = Math.exp(-tau / E);
      var T = tr.period_to || tr.period_s, D = tr.period_s - T;
      var toward = tr.from_to === undefined ? tr.from : tr.from_to, turn = Math.atan2(Math.sin(toward - tr.from), Math.cos(toward - tr.from));
      var omega = tr.omega + ((2 * Math.PI) / T) * (tau + E * Math.log((T + D * e) / (T + D)));
      var p = tr.p, q = tr.q;
      for (var j = 0; j < SEA_NODES.length; j++) {
        var x = (tau * (1 + SEA_NODES[j])) / 2, es = Math.exp(-x / E), wp = (2 * Math.PI) / (T + D * es), f = tr.from + turn * (1 - es);
        var k = ((SEA_WEIGHTS[j] * tau) / 2) * wp * wp;
        p += k * (Math.cos(f) * vn + Math.sin(f) * ve);
        q += k * (Math.cos(f) * ve - Math.sin(f) * vn);
      }
      var mTo = tr.m_to === undefined ? tr.m : tr.m_to;
      out[name] = { m: mTo + (tr.m - mTo) * e, period_s: T + D * e, from: tr.from + turn * (1 - e), omega: omega, p: p, q: q };
    });
    return out;
  }

  /** Her motion's served values (`motion`: her heavier roll in degrees, her heave, her roll
   *  period) carried on from the asking to game time `t`, by the same rule as the trains. */
  function motionServedAt(sw, t) {
    var M = sw.motion, e = Math.exp(-(t - sw.tick) / (M.ease_s || 1)), out = {};
    ["roll_deg", "heave_m", "roll_period_s"].forEach(function (name) {
      var to = M[name + "_to"] === undefined ? M[name] : M[name + "_to"];
      out[name] = to + ((M[name] || 0) - to) * e;
    });
    return out;
  }

  /** The seaway `sw` at game time `t`: its trains carried on (`trainsAt`) and each wave as they
   *  make it: its height `a`, number `k`, frequency `w`, bearing in her axes (`dh`, against her
   *  heading at the asking), and phase at her middle `ph`. A wave of frequency c times its
   *  train's peak (wp), bearing d off the train's (from), has its phase less c times the summed
   *  peak frequency (its time), and less c squared over g times its sums along and across the
   *  train's bearing (its run). With her response to them and the scales of her motion, so that
   *  her heavier roll and heave are the engine's (her motion's served values carried on). The
   *  last asked is kept on the seaway. */
  function stateAt(sw, t) {
    if (sw.state && sw.state.t === t) return sw.state;
    var trains = trainsAt(sw, t), served = motionServedAt(sw, t);
    var waves = sw.waves.map(function (wv) {
      var tr = trains[wv.train], wp = (2 * Math.PI) / tr.period_s, w = wv.c * wp;
      var rel = tr.from + Math.PI + wv.d - sw.heading;
      var ph = (wv.ph - ((wv.c * wv.c) / G_MS2) * (Math.cos(wv.d) * tr.p + Math.sin(wv.d) * tr.q) - wv.c * tr.omega) % (2 * Math.PI);
      return { a: wv.a1 * tr.m, a1: wv.a1, train: wv.train, k: (w * w) / G_MS2, w: w, dh: [Math.cos(rel), Math.sin(rel)], ph: ph < 0 ? ph + 2 * Math.PI : ph };
    });
    var rollS = served.roll_period_s || 8;
    var her = responseOf(waves, { at: [0, 0], turn: 0, rollS: rollS, lengthM: sw.lengthM, speed: sw.speed });
    var sig = sigOf(her, trains), rollRad = (served.roll_deg * Math.PI) / 180;
    sw.state = { t: t, trains: trains, waves: waves, her: her, rollS: rollS, rollRad: rollRad };
    sw.state.rollScale = sig.roll > 1e-9 ? rollRad / (MOTION_GAIN * sig.roll) : 0;
    sw.state.heaveScale = sig.heave > 1e-9 ? served.heave_m / (MOTION_GAIN * sig.heave) : 0;
    return sw.state;
  }

  /** A body's roll (radians, to starboard) and heave (m) in the seaway `sw` as it is at `st`
   *  (`stateAt`), by her response `rs` (`responseOf`) at her place `at` (metres in the followed
   *  ship's axes), and her roll's rate (radians a second); at the followed ship's scale. */
  function motionAt(sw, rs, at, st) {
    var roll = 0, heave = 0, rate = 0;
    rs.waves.forEach(function (x, i) {
      var wv = st.waves[i], m = st.trains[wv.train].m;
      var th = wv.ph + wv.k * (wv.dh[0] * at[0] + wv.dh[1] * at[1]);
      var we = wv.w - wv.k * sw.speed * wv.dh[0];
      roll += m * x.roll * Math.sin(th + x.lag);
      rate -= m * x.roll * Math.cos(th + x.lag) * we;
      heave += m * x.heave * Math.cos(th);
    });
    return { roll: roll * st.rollScale, heave: heave * st.heaveScale, rate: rate * st.rollScale };
  }

  /** Her own roll and heave and the roll's rate at game time `t`. */
  function herAt(sw, t) {
    var st = stateAt(sw, t);
    return motionAt(sw, st.her, [0, 0], st);
  }

  /** The seaway at game time `t`: the waves for the orbit's sea ([dx, dy, k, a] in her axes and
   *  each one's phase at her middle), and her roll, its rate and her heave. */
  function seawayAt(sw, t) {
    var st = stateAt(sw, t), m = motionAt(sw, st.her, [0, 0], st);
    var waves = [], phases = [], high = 0;
    st.waves.forEach(function (wv) {
      waves.push(wv.dh[0], wv.dh[1], wv.k, wv.a);
      phases.push(wv.ph);
      high += wv.a;
    });
    m.waves = { n: st.waves.length, w: waves, ph: phases, high: high };
    return m;
  }

  /** A ship in sight's roll and heave on the same water at game time `t`: `o` with `at`, `heading`
   *  (hers less the followed ship's), and her `rollS`, `lengthM` and `speed`; at the followed
   *  ship's scale. */
  function ridingAt(sw, o, t) {
    var st = stateAt(sw, t);
    var rs = responseOf(st.waves, { turn: o.heading || 0, rollS: o.rollS, lengthM: o.lengthM, speed: o.speed });
    return motionAt(sw, rs, o.at, st);
  }

  /** The next named roll after `t0` (V-g29): the moment her `side` (1 starboard, -1 larboard)
   *  passes level going down ("down") or up ("up"), the swing about her mean heel, in a roll:
   *  a swing that goes on to ROLL_NAMED_SHARE of her significant roll at least, the shorter
   *  sea's wavering about level passed over; within one and a half of her roll periods, or
   *  null. */
  function nextRoll(sw, t0, side, which) {
    var sign = which === "up" ? -1 : 1, step = 0.05, st0 = stateAt(sw, t0), rollS = st0.rollS, end = t0 + 1.5 * rollS;
    var least = (ROLL_NAMED_SHARE * st0.rollRad) / MOTION_GAIN, at = null, most = 0;
    var prev = side * herAt(sw, t0).roll;
    for (var t = t0 + step; t <= end + rollS / 2; t += step) {
      var r = side * herAt(sw, t).roll;
      if (at !== null) {
        // the swing after the crossing, to the next: a roll if it goes far enough
        if (sign * r <= 0) at = null;
        else if ((most = Math.max(most, sign * r)) >= least) return at;
      }
      if (at === null && t <= end && sign * prev <= 0 && sign * r > 0) {
        at = t - step + (step * -prev) / (r - prev || 1e-9);
        most = sign * r;
        if (most >= least) return at;
      }
      prev = r;
    }
    return null;
  }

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
    var ships = [{ parts: uploaded(c, mesh), heel: heel, turn: 0, at: [0, 0, opts.heave || 0] }];
    var bv = boundsOf(skeleton, facing, heel);
    var near = bv.near, far = bv.far;
    var others = (opts.others || []).map(function (o) {
      return (o.mesh = o.mesh || meshOf(o.skeleton, opts));
    });
    var cm = opts.coast && (opts.coast.here || opts.coast.from) ? (opts.coast.mesh = opts.coast.mesh || coastMeshOf(opts.coast.data)) : null;
    if (cm) others.push(cm);
    (c.others || []).forEach(function (m) {
      if (others.indexOf(m) < 0 && m !== mesh) {
        release(m.__parts);
        m.__parts = null;
      }
    });
    c.others = others;
    var otherCloths = [];
    (opts.others || []).forEach(function (o, i) {
      var at = [o.at[0], o.at[1], o.at[2] || 0];
      // her flags as cloth (experiment (e)), her own apparent wind on them, kept by her key
      if (opts.cloth && o.cloth && !opts.mode) otherCloths.push({ ship: ships.length, cl: clothOf(c, o.skeleton, o.cloth, o.key || "o" + i) });
      ships.push({ parts: uploaded(c, o.mesh), heel: o.heel || 0, turn: o.heading || 0, at: at });
      var sp = spanOf(o.skeleton, facing, o.heel, o.heading, at);
      near = Math.min(near, sp[0] - 1);
      far = Math.max(far, sp[1] + 1);
    });
    var curve = 0;
    if (cm) {
      var place = coastPlace(cm, opts.coast.here, opts.coast.heading || 0, opts.coast.from);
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
    if (light && opts.signalLamps) light.lamps = light.lamps.concat(opts.signalLamps);
    if (light) {
      // the lanterns of the ships in sight (experiment (e)), in her own axes, after hers
      (opts.others || []).forEach(function (o) {
        if (!o.lanterns) return;
        lanternsOf(o.skeleton, o.lanterns).forEach(function (q) {
          light.lamps.push(intoHers(q, o, heel));
        });
      });
      // the night signals' lanterns (experiment (g)) glow, all of them up to MAX_GLOWS; the
      // first MAX_LAMPS light the faces and the sea
      light.lamps = light.lamps.slice(0, MAX_GLOWS);
    }
    var hc = Math.cos(heel || 0), hs = Math.sin(heel || 0);
    var flashes = opts.mode ? [] : (opts.flashes || [])
      .slice()
      .sort(function (a, b) { return b.strength - a.strength; })
      .slice(0, MAX_GLOWS)
      .map(function (f) { return { at: heeled(f.at, hc, hs, 0), radius: f.radius, strength: FLASH_K * f.strength, colour: f.colour, glowOnly: !!f.glowOnly }; });
    var plain = function (cls, dflt) { return (styleOf("rect", cls).fill || dflt).slice(0, 3); };
    var sea = opts.mode ? null : light ? { colour: light.sea, glint: light.glint } : opts.eye || orbit ? { colour: plain("sea", [0.3, 0.45, 0.55]), glint: [0, 0, 0] } : null;
    if (sea && orbit) {
      sea.sky = light ? light.skyRgb : plain("sky", [0.85, 0.9, 0.95]);
      sea.slope2 = SLOPE2[0] + SLOPE2[1] * Math.max(opts.wind || 0, 0);
    }
    var haze = opts.haze && !opts.mode ? { colour: light ? light.skyRgb : plain("sky", [0.85, 0.9, 0.95]), metres: opts.haze } : null;
    var smoke = puffs.length ? packed(puffs, orbit ? orbit.F : along) : null;
    var cloth = opts.cloth && !opts.mode ? clothOf(c, skeleton, opts.cloth) : null;
    if (smoke) smoke.colour = (styleOf("polygon", "effect plume").fill || [0.86, 0.85, 0.82]).slice(0, 3);
    // the sun's shadows (experiment (d)), with the light: the map kept while her mesh, her heel,
    // the sun and her flags' cloth are as they were, so that a turn of the view draws no new one
    var shadow = light && opts.shadow ? shadowOf(skeleton, heel, light.sun, opts.shadowPx) : null;
    if (shadow) {
      mesh.__shadowId = mesh.__shadowId || ++shadowSerial;
      shadow.key = [mesh.__shadowId, heel, light.sun.join(","), curve, cloth ? c.clothMoves || 0 : -1, shadow.px].join("|");
    }
    draw(c, ships, { facing: facing, box: box, span: [near, far], mode: opts.mode || 0, pxRatio: opts.pxRatio || 1, eye: opts.eye || 0, light: light, sea: sea, haze: haze, curve: curve, orbit: orbit, flashes: flashes, smoke: smoke, cloth: cloth, shadow: shadow, otherCloths: otherCloths, lightOthers: !!opts.lightOthers, waves: orbit && !opts.mode ? opts.waves || null : null, wind: opts.wind || 0 });
    if (opts.finish) c.gl.finish();
    var t3 = now();
    return { bounds: bv.bounds, box: box, near: near, far: far, mesh: mesh, light: light, orbit: orbit ? { tilt: orbit.tilt, zoom: orbit.zoom } : null, ms: { mesh: t1 - t0, upload: t2 - t1, draw: t3 - t2, cloth: cloth ? cloth.ms : 0, clothSteps: cloth ? cloth.steps : 0 }, flags: cloth ? cloth.flags : 0, shadow: !!shadow };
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
    nightShow: nightShow,
    wavesOf: wavesOf,
    seawayOf: seawayOf,
    seawayAt: seawayAt,
    ridingAt: ridingAt,
    nextRoll: nextRoll,
    trainsAt: trainsAt,
    stateAt: stateAt,
    motionServedAt: motionServedAt,
    ROCKET_S: ROCKET_RISE_S + ROCKET_BURST_S,
    FALSE_FIRE_S: FALSE_FIRE_S,
    signalLampsOf: signalLampsOf,
    signalFlashesOf: signalFlashesOf,
    signalSmokeOf: signalSmokeOf,
    coastMeshOf: coastMeshOf,
    intoHers: intoHers,
  };
})(window);
