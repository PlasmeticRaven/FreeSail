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
 *   height straight from one station to the next (`ruledTriangles`), their corners shared where
 *   the strips meet (`seamed`) and their normals averaged there. Every other hull figure is
 *   ear-clipped in its own plane. A figure `project` shows from one face only (`outward`) is
 *   culled by the same test; one below the water (`sea`) is cut at the water.
 * - Spars, lines and outlines are strokes a set number of pixels wide, one instance a segment,
 *   dashed as the stylesheet dashes them.
 * - The colours, widths, opacities and dashes are the stylesheet's, read from a probe element of
 *   the class `ShipView.render` gives (`styleOf`); the view box is `ShipView.render`'s.
 * - The words under the pointer are `ShipView.render`'s titles (`wordsOf`), found through a pass
 *   that draws each figure's number (`figureAt`).
 * - The sun's light and her shadows on herself (`lightOf`, `shadowOf`), from the sun the game
 *   serves (step 3; app.js eases it between the served minutes). Her hull is lit flat, each
 *   figure by its own normal as the pilot lit it, or smooth across her stations (`opts.hull`).
 * - Step 3, the pilot's frame: the orbit (`orbitOf`), a free eye in perspective about her, with
 *   the sea and the sky to the horizon (`ORBIT_SEA_FS`: the sky's reflection, the sun's glitter,
 *   its disc, her shadow on the water, the haze); her lanterns (`lanternsOf`), each lighting her
 *   faces and the water and glowing; the air's haze beyond her; in the fixed view, the sea's band
 *   across the whole panel.
 * - Her hull's vertices are kept on the card while her hull's figures are the same objects
 *   (`meshOf`'s `prev`); a lost context is let go and made again when the browser gives it back.
 * A figure flush on another (a wale, a port on the side; an outline on its fill) is drawn a
 * little nearer (LAYER_M a step), where SVG had the painter's order put it on top.
 * - Step 4, the pilot's rounds and night signals: the guns' flashes as lights (`opts.flashes`),
 *   each lighting her faces, her sails and the water near it and glowing at the muzzle; the
 *   smoke as particles (`opts.smoke`: {rounds, t, drift}, `smokeOf`), each round's a cloud of
 *   puffs let go along the barrel, rising, growing, drifting with the air and thinning, lit by
 *   the sun, her lanterns and the flashes, taking her shadow and casting none, drawn after her
 *   solid parts, the farthest first, read against the depth and written to none; the night
 *   signals from their words (`nightShow`, `signalLampsOf`, `signalFlashesOf`,
 *   `signalSmokeOf`): the lanterns in their figure, the rockets' trails and bursts and the false
 *   fires (flashes of their own colour), the fires' smoke. A signal's guns are the game's, fired
 *   and served as her rounds (app.js), and drawn as every other round.
 * - Step 5, the pilot's cloth: her flags as cloth (`opts.cloth`, `clothOf`), each a grid of
 *   particles held at its luff, moved by its weight and the apparent wind on the game's clock,
 *   casting its shadow and taking hers, its outlines one instance a segment as every stroke's;
 *   and a line made fast at a corner of a sail her masts hold (its sheet at its clew) led to that
 *   corner where it is held.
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
  // a line's end lies at a sail's corner within this (m), to be led to the corner held (step 5)
  var HELD_END_M = 0.001;
  // a strip's corner this near the edge its neighbour shares with it lies on it (`seamed`), metres
  var SEAM_M = 1e-6;
  var LAYER_M = 0.03; // metres nearer for each layer of a figure flush on another
  // a gun band over the wale that runs up under it, as the plain view paints them: the wale's
  // flat stands up to 2.3 cm proud of the band's (the razee's quarter), 3 cm along a slanting eye
  var HULL_LAYER = { wale: 1, band: 2.5, light: 2, port: 3.5, lid: 3.5, hole: 4.5 };
  var ROPE_SHADOW_M = 0.015; // a rope of her standing rigging this thick or more (its radius) casts its shadow
  var OUTLINE_LAYER = 0.5; // an outline over its own fill
  var SPAR_LAYER = 1; // a spar over the edge of the sail bent to it
  var FLAG_LAYER = 0.2; // a flag's parts lie in one plane, each laid over the last in its drawing's order
  // how a face takes the light: SOLID shown from its outward side only (the hull's); TWO_SIDED
  // from either (a deck, a strip of the side); CLOTH a sail or a flag, lit through from behind by
  // TRANSMIT of the sun; LINE an outline, a spar or a line, dimmed with the sky and never shaded
  var SOLID = 0, TWO_SIDED = 1, CLOTH = 2, LINE = 3;
  var TRANSMIT = 0.6;
  // her lanterns (step 3; judgement, the game giving no places): a stern lantern on its crane
  // above the taffrail; a top light in each lower mast's top, abaft the mast, above the topmast's
  // heel; a fishing vessel's lantern in her foremost rigging above the mast's foot. A lantern
  // lights a face by LAMP_K at its foot falling to half at LAMP_HALF_M; at most SHIP_LAMPS a ship,
  // MAX_LAMPS in all with the ships in sight, hers first. The pilot's
  var LANTERN_ABOVE_RAIL_M = 0.9, TOP_LIGHT_ABAFT_M = 1.5, TOP_LIGHT_ABOVE_M = 1.0, NETS_LANTERN_M = 4.0;
  var LAMP_K = 0.9, LAMP_HALF_M = 4.0, SHIP_LAMPS = 4, MAX_LAMPS = 16;
  // and a lamp in her rooms, as their own light is reckoned (`Rooms`)
  var ROOM_LAMP_HALF_M = 2.6;
  var LAMP_COLOUR = [1.0, 0.76, 0.42];
  // the guns' flashes as lights (step 4 serves them; the shaders read these from step 3): a flash
  // lights a face by FLASH_K at its foot, times its strength (its charge over 6 lb, fading as the
  // square of its time left), falling to half at FLASH_HALF_M; its glow drawn FLASH_GLOW times the
  // flash's own radius; at most MAX_FLASHES at once, the youngest. The pilot's
  var FLASH_K = 3.0, FLASH_HALF_M = 3.0, FLASH_GLOW = 3.0, MAX_FLASHES = 16;
  var FLASH_COLOUR = [1.0, 0.8, 0.52];
  // the smoke as particles (step 4, the pilot's judgement, the plume's figures kept: its throw,
  // its growth, its life): SMOKE_PER_ROUND puffs a round, SMOKE_BLAST of them let go in the blast
  // and the rest over SMOKE_EMIT_S after it, each thrown along the barrel to about SMOKE_THROW_M
  // over SMOKE_TAU_S, taking up the apparent wind over SMOKE_TAKE_S, rising at SMOKE_RISE (m/s)
  // and lifting SMOKE_LIFT_M at first, wandering SMOKE_WANDER (m a root second); a puff's radius
  // SMOKE_R0_M, swelling by SMOKE_SWELL_M over SMOKE_SWELL_S in the blast and growing by
  // SMOKE_GROW (m a root second); its opacity SMOKE_ALPHA thinning with the plume's life
  // (SMOKE_LIFE_S, the plume's own); at most MAX_SMOKE puffs. The blast's smoke is there while
  // the flash lives, for it to light. The smoke takes a flash's light SMOKE_FLASH_K times as a
  // face does, falling to half at SMOKE_FLASH_HALF_M: smoke scatters the light through itself,
  // so a cloud glows at the flash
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
  // a false fire's glow (step 4's), and at most MAX_GLOWS glows in all, the lanterns and the
  // flashes lighting her faces the first MAX_LAMPS and MAX_FLASHES of them. The pilot's
  var FALSE_FIRE_K = 1.5, FALSE_FIRE_SMOKE_S = 4, MAX_GLOWS = 48;
  // her shadows (judgement): a map of SHADOW_PX by SHADOW_PX depths seen from the sun, a square
  // about her frame as the sun sees it with SHADOW_MARGIN_M to spare; a point takes the sun by the
  // share of a square of nine samples, SHADOW_SOFT_M apart about it, that no nearer face stops,
  // the point first lifted off its face toward the sun, SHADOW_LIFT texels where the face is
  // square to the sun and more as it turns from it, over the cosine of the sun's angle from its
  // normal, to SHADOW_LIFT_MOST (step 3's mend of 1b's seams: the map's own error where her
  // strips meet at an angle, gone at 8 texels of a fixed lift; TuningNotes, package 135, step 3);
  // in her shadow, the sea's own colour (what the water gives up from beneath, lit by the sun)
  // takes SEA_SHADE less, and the sun's glitter on it none
  var SHADOW_PX = 2048, SHADOW_MARGIN_M = 2, SHADOW_SOFT_M = 0.05, SHADOW_LIFT = 1.5, SEA_SHADE = 0.4;
  var SHADOW_LIFT_MOST = 8;
  var SHADOW_UNIT = 1; // the texture unit the map is read from
  // where she meets the water (package 135, the trial's step 3; `opts.water`, `Water.about`'s): two
  // maps of the water about her, seen from over her, in her own axes: how high she raises it, metres,
  // how much foam is on it, 0 to 1, and how smooth she leaves it. The one about her hull is NEAR_PX texels for NEAR_M metres
  // past her ends and her sides; the other, FAR_PX, holds the whole of her road
  var NEAR_UNIT = 3, FAR_UNIT = 4, NEAR_PX = [640, 288], NEAR_M = [26, 14, 13], FAR_PX = [1024, 512];
  // the road's reach to each side: the arms of her wake spread from her bows and her stern by the
  // half angle of every ship's in deep water, whose sine is a third
  var ARM = Math.tan(Math.asin(1 / 3)), ARM_MOST_M = 100;
  // the sky's light by what of the sky a place can see (package 135, the trial's step 2; the owner's
  // V-g50: a face out of the sun takes one flat colour and loses its shape). Her shapes are drawn
  // into a map of SKY_TILE depths from each of SKY_FROM, the ways to six quarters of the sky in her
  // own axes (overhead, and five at 32 degrees of height), for the places about her hull and her
  // decks (SKY_BOX: past her ends, her sides and her rail, metres); a place aloft sees it all. A
  // face takes of `uAmb`: SKY_ABOVE of what it sees of the sky, each quarter by its slope to the face,
  // the half toward the sun SKY_BRIGHT brighter and the other as much darker; and SKY_BELOW from the
  // sea and the decks about it, less as it sees less of the sky it is turned to, to SKY_LEAST of it
  // under a deck, where what light there is comes in by the ports and the deck's open end, so that a
  // face turned to them has SKY_INWARD more of it. All judgement, by eye, held to the open deck's
  // light being what it was
  var SKY_UNIT = 2, SKY_TILE = [1024, 512], SKY_BOX = [1, 1, 3.5];
  var SKY_ABOVE = 0.2, SKY_BELOW = 0.6, SKY_LEAST = 0.82, SKY_INWARD = 0.35, SKY_BRIGHT = 0.3, SKY_SOFT_M = 0.18, SKY_LIFT_M = 0.11;
  // [the quarter's bearing from ahead, degrees, its height, degrees, its share]
  var SKY_FROM = [[0, 90, 1], [36, 32, 0.8], [-36, 32, 0.8], [108, 32, 0.8], [-108, 32, 0.8], [180, 32, 0.8]].map(function (q) {
    var a = (q[0] * Math.PI) / 180, h = (q[1] * Math.PI) / 180;
    return [Math.cos(h) * Math.cos(a), Math.cos(h) * Math.sin(a), Math.sin(h), q[2]];
  });
  // the orbit (step 3, the pilot's): the lens's height of view; the nearest and farthest, as parts
  // of the distance at which she fills the view at any bearing; the eye's least height above the
  // water, and its greatest above her trucks as a part of her height; its steepest look down; the
  // nearest the near plane comes to the eye, and its part of the way to her nearest point
  var ORBIT_FOV = (40 * Math.PI) / 180, ORBIT_ZOOM = [0.15, 4];
  var ORBIT_LOW_M = 0.5, ORBIT_ABOVE = 0.25, ORBIT_STEEPEST = (85 * Math.PI) / 180;
  var ORBIT_NEAR_M = 0.05, ORBIT_NEAR_PART = 0.5;
  // the view from her deck (a pilot): the naked eye's height of view, the glass's two powers
  // (judgement; a military telescope of the time magnified up to 30 times: Adye 1804, DIS p. 93), the distance at which a stroke has
  // the stylesheet's width (a pixel is a rope there), and the near plane by eye and by glass
  var DECK_FOV = (45 * Math.PI) / 180, GLASS_POWERS = [8, 20], DECK_LINES_M = 20, DECK_NEAR_M = [0.3, 2];
  // the orbit's sea: the waves' slopes spread as the wind's speed (m/s), Cox and Munk's fit for a
  // clean sea (their mean square slope, 0.003 + 0.00512 U), which spreads the sun's glitter; and
  // the sun's half-width in the sky (radians), its disc's edge softened a quarter either way
  var SLOPE2 = [0.003, 0.00512], SUN_RADIUS = 0.0047;
  // the seaway's waves in the orbit's sea (step 8 serves them; its shader reads these from step
  // 3): at most MAX_WAVES; the steps a ray takes from the flat water toward the waves' height; the
  // whitecaps from WHITECAP_MS of wind, full at WHITECAP_FULL_MS, on the crests above
  // WHITECAP_ABOVE of the drawn sea's highest. The pilot's
  var MAX_WAVES = 16, G_MS2 = 9.81;
  var SEA_MARCH = 2, WHITECAP_MS = 5.5, WHITECAP_FULL_MS = 14, WHITECAP_ABOVE = 0.55;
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
    if (f.kind === "top") return ["polygon", "top " + f.part];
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
    if (f.kind === "top") return f.words;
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
   *  as two triangles, on its inboard diagonal. {pts, tris}, or null where the outline seen square from abeam is not a
   *  plain one (a strip carried round the quarter to the middle line), for the ear-clip. */
  function ruledTriangles(pts, round) {
    var n = pts.length;
    if (n > 3 && Math.abs(pts[0][0] - pts[n - 1][0]) + Math.abs(pts[0][1] - pts[n - 1][1]) + Math.abs(pts[0][2] - pts[n - 1][2]) < 1e-9) n -= 1;
    if (n < 3) return null;
    var flat = [], athwart = [];
    for (var i = 0; i < n; i++) flat.push([pts[i][0], pts[i][2]]);
    // the strip carried round: an edge that runs square athwart her is a point from abeam
    if (round) for (i = 0; i < n; i++) {
      var j = (i + 1) % n;
      if (Math.abs(flat[i][0] - flat[j][0]) + Math.abs(flat[i][1] - flat[j][1]) < 1e-6) athwart.push(i);
    }
    if (!simple(flat.filter(function (p, k) { return athwart.indexOf(k) < 0; }))) return null;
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
      if (b[2] < a[2]) b = a, a = pts[(e + 1) % n]; // from its foot up, as its neighbour's is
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
        // where its two stations turn different ways (one tumbling home where the next flares) the
        // piece is twisted, and stands past the rule at its middle on one diagonal and within it
        // on the other: laid on the one whose middle is the nearer inboard, so that her side never
        // stands in front of a port laid on the rule (nudge 295, item 2: the corvette's side at
        // 13.49 m abaft the middle stood 0.07 m past it, and was drawn over her port there)
        var one = [[a0, b0, b1], [a0, b1, a1]], other = [[a0, b0, a1], [b0, b1, a1]];
        var inboard = Math.abs(out[a0][1] + out[b1][1]) <= Math.abs(out[b0][1] + out[a1][1]) ? one : other;
        inboard.forEach(function (t) {
          if (area(t[0], t[1], t[2]) > 1e-16) tris.push(t);
        });
      }
    }
    // and the piece that lies level under each edge that runs athwart, to the outline across from it
    athwart.forEach(function (e) {
      var z = flat[e][1], over = null;
      for (var f = 0; f < n; f++) {
        var a = pts[f], b = pts[(f + 1) % n];
        if (Math.abs(b[2] - a[2]) < 1e-9 || Math.min(a[2], b[2]) > z + 1e-9 || Math.max(a[2], b[2]) < z - 1e-9) continue;
        var t = (z - a[2]) / (b[2] - a[2]), x = a[0] + (b[0] - a[0]) * t, far = Math.abs(x - flat[e][0]);
        if (far > 1e-6 && (!over || far < over.far)) over = { far: far, at: [x, a[1] + (b[1] - a[1]) * t, z] };
      }
      if (over) tris.push([out.push(pts[e]) - 1, out.push(pts[(e + 1) % n]) - 1, out.push(over.at) - 1]);
    });
    return tris.length ? { pts: out, tris: tris } : null;
  }

  /** A strip carried round her quarter to the middle line along the foot of her transom, as
   *  `ruledTriangles` lays any other, where that is no more surface than its ear-clip: the ear-clip had
   *  laid chords across the side's round there, which stood within her and crossed the rooms she has
   *  behind it (up to 0.43 m into the 74's wardroom, right across the 64's stern). Null else. */
  function roundOf(pts) {
    var kept = roundKept && roundKept.get(pts);
    if (kept !== undefined) return kept;
    var laid = ruledTriangles(pts, true);
    if (laid && areaOf(pts, trianglesOf(pts)) - areaOf(laid.pts, laid.tris) < -0.001) laid = null;
    if (laid) laid.clipped = true;
    if (roundKept) roundKept.set(pts, laid);
    return laid;
  }
  var roundKept = typeof WeakMap === "function" ? new WeakMap() : null;

  // a figure laid by `ruledTriangles`: her side's strips, and the wales and bands on them
  function ruled(f) {
    return f.kind === "hull" && (f.part === "side" || f.part === "wale" || f.part === "band") && (f.cls || "").indexOf("strip") >= 0;
  }

  // the family her ruled figures meet in: her side, or the wales and bands on it, on either hand
  function familyOf(f) {
    return (f.part === "side" ? "s" : "b") + (f.side || "");
  }

  /** The ruled triangles of the figures numbered `idx`, by number, each strip given its neighbours'
   *  corners on the seams they share (carried fault 246, item 5). A strip is cut at its own
   *  outline's heights and its neighbour at its own, so that along a seam one had a corner where
   *  the other had a straight edge: rounded to the card's numbers the two missed each other by a
   *  hair, and the sky showed through her side in single pixels. A triangle with another strip's
   *  corner on its edge is cut there to the corner across from it: the same plane, the
   *  same edge, and the very same point on both sides of the seam. A strip whose outline is not a
   *  plain one is ear-clipped, and meets its neighbours alike (`clipped`: lit flat, as it was); or, where
   *  a wardroom lies behind her side (`round`), laid round her quarter as `roundOf` has it. */
  function seamed(figs, idx, round) {
    var out = {}, families = {};
    idx.forEach(function (fi) {
      var f = figs[fi];
      if (!ruled(f) || !f.pts || f.pts.length < 3) return;
      var name = familyOf(f);
      (families[name] = families[name] || []).push(fi);
    });
    Object.keys(families).forEach(function (name) {
      var strips = families[name], first = figs[strips[0]].pts, kept = seamsKept && seamsKept.get(first);
      var same = kept && kept.round === !!round && kept.from.length === strips.length && strips.every(function (fi, k) {
        return kept.from[k] === figs[fi].pts;
      });
      if (!same) {
        var from = strips.map(function (fi) {
          return figs[fi].pts;
        });
        kept = { from: from, round: !!round, plates: seamsOf(from, round) };
        if (seamsKept) seamsKept.set(first, kept);
      }
      strips.forEach(function (fi, k) {
        out[fi] = kept.plates[k];
      });
    });
    return out;
  }
  // a family's plates, kept while its strips are the same, as each strip's own triangles are
  var seamsKept = typeof WeakMap === "function" ? new WeakMap() : null;

  /** The strips of one family, each an outline's points, as triangles that meet (`seamed`);
   *  `round`: those carried round her quarter laid by `roundOf` where they need it. */
  function seamsOf(strips, round) {
    var laidAs = strips.map(function (pts) {
      return ruledOf(pts) || (round && roundOf(pts)) || { pts: pts, tris: trianglesOf(pts), clipped: true };
    });
    var corners = [].concat.apply([], laidAs.map(function (r) {
      return r.pts;
    }));
    corners.sort(function (a, b) {
      return a[0] - b[0];
    });
    var count = corners.length, xs = new Float64Array(count), ys = new Float64Array(count), zs = new Float64Array(count);
    for (var c = 0; c < count; c++) {
      xs[c] = corners[c][0];
      ys[c] = corners[c][1];
      zs[c] = corners[c][2];
    }
    /** A corner lying on the edge from `a` to `b`, between them; or null. */
    function between(a, b) {
      var ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], long = Math.sqrt(ux * ux + uy * uy + uz * uz);
      if (long < 2 * SEAM_M) return null;
      ux /= long, uy /= long, uz /= long;
      // two strips' own reckonings of one station may differ in the last digit: hence the hair
      var from = Math.min(a[0], b[0]) - SEAM_M, to = Math.max(a[0], b[0]) + SEAM_M;
      var foot = Math.min(a[2], b[2]) - SEAM_M, head = Math.max(a[2], b[2]) + SEAM_M;
      var lo = 0, hi = count;
      while (lo < hi) {
        var mid = (lo + hi) >> 1;
        if (xs[mid] < from) lo = mid + 1;
        else hi = mid;
      }
      for (; lo < count && xs[lo] <= to; lo++) {
        if (zs[lo] < foot || zs[lo] > head) continue;
        var wx = xs[lo] - a[0], wy = ys[lo] - a[1], wz = zs[lo] - a[2];
        var s = wx * ux + wy * uy + wz * uz; // how far along it
        if (s < SEAM_M || s > long - SEAM_M) continue;
        if (Math.abs(wx - s * ux) < SEAM_M && Math.abs(wy - s * uy) < SEAM_M && Math.abs(wz - s * uz) < SEAM_M) return corners[lo];
      }
      return null;
    }
    return laidAs.map(function (r) {
      var pts = r.pts.slice(), tris = [];
      // the triangle i, j, k, its edges from i to j, j to k and k to i still to be looked along
      function put(i, j, k, ij, jk, ki) {
        for (var turn = 0; turn < 3; turn++) {
          var p = ij ? between(pts[i], pts[j]) : null;
          if (p) {
            var m = pts.push(p) - 1;
            put(i, m, k, true, false, ki);
            put(m, j, k, true, jk, false);
            return;
          }
          var i0 = i;
          i = j, j = k, k = i0;
          ij = jk, jk = ki, ki = false;
        }
        tris.push([i, j, k]);
      }
      r.tris.forEach(function (t) {
        put(t[0], t[1], t[2], true, true, true);
      });
      return { pts: pts, tris: tris, clipped: !!r.clipped };
    });
  }

  /** The pieces of her side thinner than `THIN_M` between two stations close together, by number, and for
   *  each the points of a broad piece next to it, whose light it takes: by its own, which turns on a
   *  hair, it stood out as a line down her side (the 74's under her main channel). */
  function besideThin(figs, idx) {
    var ends = {}, out = {};
    idx.forEach(function (fi) {
      var f = figs[fi];
      if (!ruled(f) || !f.pts || f.pts.length < 3) return;
      var x = f.pts.map(function (p) { return p[0]; });
      ends[fi] = [Math.min.apply(null, x), Math.max.apply(null, x), f.part + f.side + (f.deck || "")];
    });
    Object.keys(ends).forEach(function (fi) {
      var e = ends[fi], next = null;
      if (e[1] - e[0] >= THIN_M) return;
      Object.keys(ends).forEach(function (k) {
        var q = ends[k];
        if (next === null && q[2] === e[2] && q[1] - q[0] >= THIN_M && Math.min(Math.abs(q[0] - e[1]), Math.abs(e[0] - q[1])) < THIN_M) next = k;
      });
      if (next !== null) out[fi] = figs[next].pts;
    });
    return out;
  }
  var THIN_M = 0.1;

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
  var FILL_FLOATS = 18, SEG_FLOATS = 22, ROD_FLOATS = 24;
  var FILL_LAYOUT = [["aPos", 3], ["aCol", 4], ["aOut", 3], ["aFlags", 4], ["aNrm", 3], ["aHow", 1]];
  var SEG_LAYOUT = [["aA", 3], ["aB", 3], ["aWidth", 1], ["aCol", 4], ["aOut", 3], ["aUp", 2], ["aSea", 1], ["aLayer", 1], ["aNum", 1], ["aDash", 3]];
  var ROD_LAYOUT = SEG_LAYOUT.concat([["aRad", 2]]); // its radius at each end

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
    var N = g.length - 1, a = g[Math.min(i + 1, N)][j], b = g[Math.max(i - 1, 0)][j];
    var c = g[i][Math.min(j + 1, N)], d = g[i][Math.max(j - 1, 0)];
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
  function stickOf(f) {
    return MAST_RUNS[f.cls] ? String(f.id).split(".")[0] + "|" + f.cls : "=" + f.id;
  }

  // how a stick tapers, as Steel has it (The Elements and Practice of Rigging and Seamanship, 1794,
  // vol. 1, "The Practice of Mastmaking"): [how far along it, its diameter there as a share of the
  // given one]. A mast from the partners (a topmast from the lower cap) by quarters to the lower part
  // of its head, taken at 0.85 of it, and to its top; the bowsprit from its bed; the jib boom from
  // the cap, a third of its length from its heel; a yard from its slings to its arms, both ways. The
  // topgallant masts go by the topmast's figures, and the gaff and the booms by the jib boom's
  var HEAD_AT = 0.85, QUARTERS = [0, HEAD_AT / 4, HEAD_AT / 2, (3 * HEAD_AT) / 4, HEAD_AT, 1];
  function tapering(at, shares) { return at.map(function (u, i) { return [u, shares[i]]; }); }
  var TAPER = {
    mast: tapering(QUARTERS, [1, 60 / 61, 14 / 15, 6 / 7, 3 / 4, 5 / 8]),
    topmast: tapering(QUARTERS, [1, 60 / 61, 14 / 15, 6 / 7, 9 / 13, 6 / 11]),
    bowsprit: tapering([0, 0.25, 0.5, 0.75, 1], [1, 60 / 61, 11 / 12, 4 / 5, 5 / 9]),
    boom: tapering([0, 1 / 3, 1 / 2, 2 / 3, 5 / 6, 1], [1, 1, 40 / 41, 11 / 12, 5 / 6, 2 / 3]),
    yard: tapering([0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1], [3 / 7, 7 / 10, 7 / 8, 30 / 31, 1, 30 / 31, 7 / 8, 7 / 10, 3 / 7]),
  };
  function taperFor(cls) {
    if (TAPER[cls]) return TAPER[cls];
    return /yard$/.test(cls) ? TAPER.yard : /mast$/.test(cls) ? TAPER.topmast : TAPER.boom;
  }

  /** Each stick whole, over all the figures it is drawn in, by `stickOf`: {from, way, len}, from
   *  its heel (a yard's from either arm). */
  function sticksOf(skeleton) {
    var out = {};
    skeleton.figures.forEach(function (f) {
      if (f.kind !== "spar" || !f.pts || f.pts.length < 2) return;
      (out[stickOf(f)] = out[stickOf(f)] || { cls: f.cls, pts: [] }).pts.push(f.pts[0], f.pts[1]);
    });
    Object.keys(out).forEach(function (k) {
      var p = out[k].pts, best = [p[0], p[1]], most = -1;
      p.forEach(function (a) {
        p.forEach(function (b) {
          var d = sub(b, a), l = dot(d, d);
          if (l > most + 1e-9) { most = l; best = [a, b]; }
        });
      });
      // a mast stands on its lower end, and what points forward on its after one
      var turned = /mast$/.test(out[k].cls) ? best[0][2] > best[1][2] : /bowsprit|jib_boom/.test(out[k].cls) ? best[0][0] > best[1][0] : false;
      if (turned) best.reverse();
      out[k] = { from: best[0], way: scale3(sub(best[1], best[0]), 1 / Math.max(most, 1e-9)) };
    });
    return out;
  }

  /** A spar figure in the pieces its taper is laid by: each {a, b, k: its share of the radius at
   *  either end}; whole and even where `sticks` is none, or it does not heel with her. */
  function taperedIn(f, sticks) {
    var a = f.pts[0], b = f.pts[1];
    if (!sticks || f.upright) return [{ a: a, b: b, k: [1, 1] }];
    var s = sticks[stickOf(f)], T = taperFor(f.cls), ua = dot(sub(a, s.from), s.way), ub = dot(sub(b, s.from), s.way);
    function share(u) {
      for (var i = 1; i < T.length; i++) if (u <= T[i][0]) return T[i - 1][1] + ((T[i][1] - T[i - 1][1]) * (u - T[i - 1][0])) / (T[i][0] - T[i - 1][0]);
      return T[T.length - 1][1];
    }
    var cuts = [0, 1].concat(T.map(function (q) { return (q[0] - ua) / (ub - ua || 1); })).filter(function (t) { return t >= 0 && t <= 1; }).sort(function (x, y) { return x - y; });
    var out = [];
    for (var i = 1; i < cuts.length; i++) {
      if (cuts[i] - cuts[i - 1] < 1e-4) continue;
      var at = [cuts[i - 1], cuts[i]];
      out.push({ a: mix3(a, b, at[0]), b: mix3(a, b, at[1]), k: at.map(function (t) { return share(Math.min(Math.max(ua + (ub - ua) * t, 0), 1)); }) });
    }
    return out;
  }

  function sparRadii(skeleton) {
    var runs = {}, out = {};
    var key = stickOf;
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
  function ruledNormals(figs, idx, plates) {
    var sums = {};
    function key(f, p) {
      return familyOf(f) + "|" + Math.round(p[0] * 1000) + "|" + Math.round(p[1] * 1000) + "|" + Math.round(p[2] * 1000);
    }
    idx.forEach(function (fi) {
      var f = figs[fi], r = plates[fi];
      if (!r || r.clipped) return;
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
   *  patch folds to a point. `corners`, where held: each of the patch's four corners as filed and
   *  where it is held (step 5), so that a line made fast there is led to it. */
  function sailPatchOf(path, stops) {
    var S = coons(path), ring = sampled(path, GRID), plane = newell(ring), g = null, held = false, corners = null;
    if (S) {
      g = [];
      for (var i = 0; i <= GRID; i++) {
        g.push([]);
        for (var j = 0; j <= GRID; j++) g[i].push(S(i / GRID, j / GRID));
      }
      var filed = [g[0][0], g[GRID][0], g[GRID][GRID], g[0][GRID]].map(function (p) {
        return p.slice();
      });
      held = stops.length > 0 && pressed(g, path, stops, S);
      if (held) {
        ring = rim(g, edgesOf(path).length);
        corners = [g[0][0], g[GRID][0], g[GRID][GRID], g[0][GRID]].map(function (p, k) {
          return [filed[k], p.slice()];
        });
      }
    }
    return { grid: g, ring: ring, plane: plane, held: held, corners: corners };
  }

  // a square sail laid over her own mast's shrouds and backstays (`draped`; judgement): its grid
  // DRAPE_GRID by DRAPE_GRID cells where one of them stands before it; the cloth lies DRAPE_CLEAR_M
  // before a rope; a rope's bulge runs out to nothing in DRAPE_RUN_M each way and DRAPE_RUN times
  // what it stands out; from the head, which is bent to its yard, it grows over
  // DRAPE_HEAD_M, and from the corners, where its gear is fast, over DRAPE_FROM_M; a rope's line is carried DRAPE_PAST_M past its ends;
  // the bulge is made fair along each row DRAPE_FAIR times
  var DRAPE_GRID = 16, DRAPE_FAIR = 4, DRAPE_CLEAR_M = 0.12, DRAPE_RUN_M = 2, DRAPE_RUN = 1.6, DRAPE_FROM_M = 1.2, DRAPE_HEAD_M = 0.5, DRAPE_PAST_M = 2;

  /** A square sail's patch laid over the shrouds and backstays of its own mast (`gangs`, her
   *  standing rigging's: `Rigging.rigged`): the cloth hangs before them, so that braced sharp its
   *  lee half lies out over the lee rigging and does not pass through it. Nothing else moves: its
   *  yard stands as it is braced, its head on it, its corners where they are. `cl` is the patch
   *  (`sailPatchOf`), `S` its surface where her masts do not hold it. Each row of the grid is read as
   *  a line seen from above; each rope that crosses its height before it pushes it forward, square
   *  to the yard, by as much as the rope stands before it, in a smooth bulge. The patch as it was
   *  where none does. */
  function draped(cl, path, gangs) {
    var g = cl.grid, N = DRAPE_GRID;
    if (!g || !gangs.length || edgesOf(path).length !== 4) return cl;
    var S = cl.held ? null : coons(path), a = g[0][0], b = g[GRID][0], d = [b[0] - a[0], b[1] - a[1]], dl = Math.hypot(d[0], d[1]);
    if (!(dl > 0.5)) return cl;
    d = [d[0] / dl, d[1] / dl];
    var n = d[1] >= 0 ? [d[1], -d[0]] : [-d[1], d[0]]; // square to the yard, her way
    function at(u, v) {
      if (S) return S(u, v);
      var x = u * GRID, y = v * GRID, i = Math.min(GRID - 1, Math.floor(x)), j = Math.min(GRID - 1, Math.floor(y));
      var p = [0, 0, 0], fx = x - i, fy = y - j;
      for (var k = 0; k < 3; k++) p[k] = (g[i][j][k] * (1 - fx) + g[i + 1][j][k] * fx) * (1 - fy) + (g[i][j + 1][k] * (1 - fx) + g[i + 1][j + 1][k] * fx) * fy;
      return p;
    }
    function across(p) { return (p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]; }
    function before(p) { return (p[0] - a[0]) * n[0] + (p[1] - a[1]) * n[1]; }
    // a bulge is at its full for a cell either side of its rope, so that the cloth between two points
    // of the grid clears it as they do
    var ropes = [].concat.apply([], gangs.map(function (q) { return q.lines; })), cell = dl / N;
    var out = [], moved = false, i, j, rows = [];
    for (i = 0; i <= N; i++) {
      out.push([]);
      for (j = 0; j <= N; j++) out[i].push(at(i / N, j / N));
    }
    for (j = 0; j <= N; j++) {
      // the ropes that stand before this row: where along it, and by how much
      var hits = [];
      ropes.forEach(function (r) {
        var lo = r[0], hi = r[1], z = out[N >> 1][j][2], t = 0, h = 0, k, q;
        for (var go = 0; go < 3; go++) {
          if (z < lo[2] - (r[2] ? DRAPE_PAST_M : 0) || z > hi[2] + (r[3] ? DRAPE_PAST_M : 0)) return;
          var s = (z - lo[2]) / (hi[2] - lo[2]), o = [lo[0] + (hi[0] - lo[0]) * s, lo[1] + (hi[1] - lo[1]) * s, z];
          t = across(o);
          for (k = 0; k < N - 1 && across(out[k + 1][j]) < t; k++);
          var t0 = across(out[k][j]), t1 = across(out[k + 1][j]);
          if (!(t1 > t0) || t < t0 - 0.5 || t > t1 + 0.5) return;
          q = (t - t0) / (t1 - t0);
          h = before(o) - (before(out[k][j]) * (1 - q) + before(out[k + 1][j]) * q);
          z = out[k][j][2] * (1 - q) + out[k + 1][j][2] * q;
        }
        if (h + DRAPE_CLEAR_M > 0) hits.push([t, h + DRAPE_CLEAR_M]);
      });
      rows.push(hits);
      if (hits.some(function (q) { return q[1] > DRAPE_CLEAR_M; })) moved = true;
    }
    if (!moved) return cl;
    var corners = [[0, 0], [N, 0], [N, N], [0, N]].map(function (c) { return out[c[0]][c[1]].slice(); });
    var by = out.map(function (col, i) {
      return col.map(function (p, j) {
        var t = across(p), sum = 0;
        rows[j].forEach(function (q) {
          var w = 1 - Math.max(0, Math.abs(t - q[0]) - cell) / (DRAPE_RUN_M + DRAPE_RUN * q[1]);
          if (w > 0) sum += Math.pow(q[1] * w * w * (3 - 2 * w), 8);
        });
        var push = Math.pow(sum, 1 / 8);
        corners.forEach(function (c) {
          var far = Math.hypot(p[0] - c[0], p[1] - c[1], p[2] - c[2]);
          push *= smooth(0, DRAPE_FROM_M, far);
        });
        return push * smooth(0, DRAPE_HEAD_M, out[i][0][2] - p[2]);
      });
    });
    // the bulge made fair along each row, never less than it was where it is at its most
    for (var fair = 0; fair < DRAPE_FAIR; fair++) {
      by = by.map(function (col, i) {
        return col.map(function (q, j) {
          var l = by[Math.max(i - 1, 0)][j], r = by[Math.min(i + 1, N)][j];
          return i === 0 || i === N ? q : Math.max(q, (l + 2 * q + r) / 4);
        });
      });
    }
    out.forEach(function (col, i) {
      col.forEach(function (p, j) { out[i][j] = [p[0] + n[0] * by[i][j], p[1] + n[1] * by[i][j], p[2]]; });
    });
    var ring = [];
    for (i = 0; i <= N; i++) ring.push(out[i][0]);
    for (j = 1; j <= N; j++) ring.push(out[N][j]);
    for (i = N - 1; i >= 0; i--) ring.push(out[i][N]);
    for (j = N - 1; j >= 0; j--) ring.push(out[0][j]);
    return { grid: out, ring: ring, plane: cl.plane, held: cl.held, corners: cl.corners };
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

  // -- the guns and the ports' lids as solid things (the owner's V-g51) -------------------------
  //
  // What projection.js gives of them (`gunSolid`, `lidSolid`: triangles in her own axes, each corner
  // with its normal, and the ropes as lines) laid as the rest of her is. All of it is in this block;
  // `laid` calls `solidly`, once.

  // what was laid of a solid, by the triangles it was laid from: a gun has hundreds and seldom
  // moves, so its vertices are kept while it stands, and only its figure's number is written anew
  var solidsLaid = typeof WeakMap === "function" ? new WeakMap() : null;

  /** The triangles `of` ([x, y, z, its normal's three, ...]) in the ink `ink` as fill vertices of the
   *  figure numbered `num`, put on the end of `into`: closed all round, so lit as they stand and seen
   *  from every way; heeled with her; cut at the water where `sea` is 1. */
  function solidInto(into, of, ink, alpha, sea, num) {
    var n = (of.length / 6) * FILL_FLOATS, o = into.n, key = [ink, alpha, sea].join(), kept = solidsLaid && solidsLaid.get(of);
    if (!kept || kept.key !== key) {
      var b = new Float32Array(n); // a fill vertex's layout is FILL_LAYOUT's
      for (var i = 0, k = 0; i < of.length; i += 6, k += FILL_FLOATS) {
        b[k] = of[i];
        b[k + 1] = of[i + 1];
        b[k + 2] = of[i + 2];
        b[k + 3] = ink[0];
        b[k + 4] = ink[1];
        b[k + 5] = ink[2];
        b[k + 6] = alpha;
        b[k + 11] = sea;
        b[k + 14] = of[i + 3];
        b[k + 15] = of[i + 4];
        b[k + 16] = of[i + 5];
        b[k + 17] = SOLID;
      }
      kept = { key: key, laid: b };
      if (solidsLaid) solidsLaid.set(of, kept);
    }
    if (o + n > into.a.length) {
      var a = new Float32Array(Math.max(into.a.length * 2, o + n));
      a.set(into.a.subarray(0, o));
      into.a = a;
    }
    into.a.set(kept.laid, o);
    for (var j = o + 13; j < o + n; j += FILL_FLOATS) into.a[j] = num;
    into.n = o + n;
  }

  /** The figure `f`, drawn by its class as `st` and numbered `num`, laid as the solid it gives: into
   *  `fill` its triangles, the dark of a gun's bore in its muzzle's edge's colour, and where `fine`
   *  (her own ship and one near) into `stroke` its ropes. False where it gives none to lay, and its
   *  plate is laid as any other figure's. */
  function solidly(f, st, sea, num, fine, fill, stroke) {
    var solids = f.solid(fine), ink = f.part === "muzzle" ? st.stroke : st.fill;
    if (!solids) return false;
    if (!ink) return true; // the stylesheet gives it no colour
    solids.forEach(function (of) {
      solidInto(fill, of, ink, ink[3] * st.opacity, sea, num);
    });
    (fine && f.ropes ? f.ropes() : []).forEach(function (rope) {
      var s = styleOf("polyline", "gun rope " + rope.of), c = s.stroke;
      if (!c) return;
      for (var i = 0; i + 1 < rope.pts.length; i++) {
        var a = rope.pts[i], b = rope.pts[i + 1]; // a stroke's layout is SEG_LAYOUT's
        stroke.push([a[0], a[1], a[2], b[0], b[1], b[2], s.width, c[0], c[1], c[2], c[3] * s.opacity, 0, 0, 0, 0, 0, sea, 0, num, 0, 0, 0]);
      }
    });
    return true;
  }

  /** The figures numbered `idx` of `skeleton` as triangles and segments: {fill, stroke, clear,
   *  rods, rodList}, where `clear` holds the strokes drawn through (their opacity under one) and
   *  `rods` each spar as a round thing for the sun. `opts.noLines` leaves the lines out, and
   *  `opts.noFlags` or `opts.cloth` the flags (drawn as cloth: step 5). */
  function laid(skeleton, idx, opts) {
    var figs = skeleton.figures;
    var fill = new Grow(FILL_FLOATS), stroke = new Grow(SEG_FLOATS), clear = new Grow(SEG_FLOATS);
    var rods = new Grow(ROD_FLOATS), rodList = [], radii = sparRadii(skeleton), wholes = [], sticks = skeleton.standing ? sticksOf(skeleton) : null;
    var stops = null; // her masts as the sails meet them (`sparStops`), when a sail is laid
    // her hull's light (step 3; V-g46, nudge 205): each figure flat by its own normal, the
    // pilot's, unless `opts.hull` is "smooth", step 1's light across her stations
    var twoDecks = !!(skeleton.rooms && skeleton.rooms.under), plates = seamed(figs, idx, twoDecks);
    var beside = twoDecks ? besideThin(figs, idx) : {};
    var normalAt = opts.hull === "smooth" ? ruledNormals(figs, idx, plates) : null;
    // the press, on unless `opts.aback` is false (a tester's `&aback=0`): with it off, her sails
    // are laid as step 1 laid them, the backed tint with them, as the pilot's were without it
    var press = opts.aback !== false;
    // each sail's patch, laid once for its cloth and for the lines made fast to it
    var patchPaths = [], patches = [], sailPaths = null;
    function patchOf(path) {
      var k = patchPaths.indexOf(path);
      if (k >= 0) return patches[k];
      stops = stops || (press ? sparStops(skeleton) : []);
      patchPaths.push(path);
      patches.push(sailPatchOf(path, stops));
      return patches[patches.length - 1];
    }
    // a line made fast at a corner of a sail her masts hold (its sheet at its clew), led to that
    // corner where it is held: in this view alone, as the press is (step 5; 1b's open item, the
    // tartane's mizen sheet, which stood 0.276 m off its clew)
    function heldEnds(line) {
      if (!sailPaths) {
        sailPaths = {};
        figs.forEach(function (g) {
          if (g.kind !== "sail" || !g.path) return;
          var list = sailPaths[g.id] || (sailPaths[g.id] = []), whole = g.whole || g.path;
          if (list.indexOf(whole) < 0) list.push(whole);
        });
      }
      var ends = line.pts;
      (sailPaths[line.of] || []).forEach(function (path) {
        var cl = patchOf(path);
        if (!cl.held) return;
        ends = ends.map(function (p) {
          for (var k = 0; k < 4; k++) {
            var d = sub(p, cl.corners[k][0]);
            if (dot(d, d) < HELD_END_M * HELD_END_M) return cl.corners[k][1];
          }
          return p;
        });
      });
      return ends;
    }
    idx.forEach(function (fi) {
      var f = figs[fi];
      var c = classOf(f);
      if (!c || f.undrawn || (f.closes && skeleton.opened) || (opts.noLines && f.kind === "line")) return;
      // her flags as cloth (step 5, the pilot's): laid on the cloth each frame (`clothOf`)
      if ((opts.noFlags || opts.cloth) && f.kind === "flag") return;
      // a sail aback: its shape on her mast and its light show it aback, and it takes the plain
      // canvas (the pilot's, with its sails held)
      var st = styleOf(c[0], press && f.kind === "sail" && f.backed ? c[1].replace(" backed", "") : c[1]);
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
        into.push(extra === undefined ? v : v.concat(extra));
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
        var ends = f.kind === "line" && press ? heldEnds(f) : f.pts;
        var round = f.kind === "spar" && into === stroke && !st.dash && radii[fi] > 0;
        // (where her rigging is drawn whole her spars are round things always, with no flat stroke
        // under them to show through)
        if (!round || !sticks) seg(ends[0], ends[1], 0, 1, st.width || 1, f.kind === "spar" ? SPAR_LAYER : 0, 0, into);
        if (round) {
          // the spar as a round thing, for the sun's shadows: its stroke again with its radius,
          // and its axis for the sun's map
          // (its own taper where her rigging is drawn whole)
          taperedIn(f, sticks).forEach(function (q) {
            seg(q.a, q.b, 0, 1, st.width || 1, SPAR_LAYER + ROD_NUDGE, 0, rods, [radii[fi] * q.k[0], radii[fi] * q.k[1]]);
            rodList.push({ a: q.a, b: q.b, r: (radii[fi] * (q.k[0] + q.k[1])) / 2, ua: uprightAt(f, 0), ub: uprightAt(f, 1), sea: sea, num: num });
          });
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
        var cl = patchOf(path);
        if (skeleton.standing && f.cls === "square") {
          // her own mast's shrouds and backstays under its lee half
          var mast = String(f.id).split(".")[0];
          cl = draped(cl, path, skeleton.standing.gangs.filter(function (q) { return q.mast === mast && (!q.rim || f.id === mast + ".topsail"); }));
        }
        var g = cl.grid, ring = cl.ring, plane = cl.plane;
        if (st.fill && g) {
          var nm = [], cells = g.length - 1;
          for (var i2 = 0; i2 <= cells; i2++) {
            nm.push([]);
            for (var j2 = 0; j2 <= cells; j2++) nm[i2].push(gridNormal(g, i2, j2, plane));
          }
          for (var a = 0; a < cells; a++) {
            for (var b = 0; b < cells; b++) {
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
      if (f.solid && solidly(f, st, sea, num, !opts.noLines && opts.guns !== "far", fill, stroke)) return;
      var pts = f.pts;
      if (!pts || pts.length < 2) return;
      var closed = c[0] === "polygon";
      if (st.fill && closed && pts.length >= 3) {
        var how = f.kind === "flag" ? CLOTH : solid ? SOLID : TWO_SIDED;
        var r = plates[fi] || null;
        if (f.kind === "hull" && f.face) {
          // a port on her side laid on her drawn side's own surface (`face`, nudge 295, item 2),
          // so that it is drawn on her band as the plain view draws it
          var nf = how === SOLID ? out : newell(pts), fc = f.face;
          for (var fa = 0; fa + 1 < fc.length; fa++) {
            for (var fb = 0; fb + 1 < fc[fa].length; fb++) {
              [fc[fa][fb], fc[fa][fb + 1], fc[fa + 1][fb + 1], fc[fa][fb], fc[fa + 1][fb + 1], fc[fa + 1][fb]].forEach(function (p) {
                fv(p, 0, nf, how);
              });
            }
          }
        } else if (r) {
          // her side as form.py lays it, each point lit by the faces about it (smooth) or by its
          // figure's own normal (flat, the pilot's)
          var flat = solid ? out : newell(beside[fi] || pts);
          r.tris.forEach(function (t) {
            t.forEach(function (k) {
              var p = r.pts[k];
              fv(p, 0, (normalAt && !r.clipped && normalAt(f, p)) || flat, how);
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
      // a strip's stroke is its own fill's, there to close SVG's seams, which `seamed` leaves none of
      if ((f.cls || "").indexOf("strip") < 0) outline(pts, closed, layer + (f.kind === "flag" ? FLAG_LAYER / 2 : OUTLINE_LAYER), false);
    });
    // `base`: the first figure's number as laid, so that a part kept for a later skeleton, where
    // its figures stand further on, is drawn under their numbers there (`viewOf`'s `shifts`)
    return { fill: fill, stroke: stroke, clear: clear, rods: rods, rodList: rodList, base: idx.length ? idx[0] : 0 };
  }

  /** Her standing rigging and her tops (`Rigging.rigged`) as a part of her mesh: their faces as
   *  triangles and their ropes as round things of their own thickness (`ropes`), those thick enough
   *  for the sun's map casting their shadows with the spars. */
  function laidStanding(st, room) {
    var fill = new Grow(FILL_FLOATS), ropes = new Grow(ROD_FLOATS), rodList = [], words = [], nums = {};
    // each thing's words under the pointer (`what`), by a number of this part's own from 1
    function numOf(what) {
      what = what || "her rigging";
      if (!nums[what]) nums[what] = words.push(what);
      return nums[what];
    }
    st.faces.forEach(function (f) {
      var c = styleOf("polygon", "rigging " + f.cls).fill || [0, 0, 0, 1], n = f.n;
      // a room's own faces (`Rooms.within`) have the light that reaches each corner of them where the
      // others have the way they are seen from
      for (var i = 1; i + 1 < f.pts.length; i++) {
        [0, i, i + 1].forEach(function (j) {
          var p = f.pts[j], l = room ? f.light[j] : NO_LIGHT;
          fill.push([p[0], p[1], p[2], c[0], c[1], c[2], f.lining ? 0 : c[3], l[0], l[1], l[2], 0, 0, 0, numOf(f.what), n[0], n[1], n[2], SOLID]);
        });
      }
    });
    st.ropes.forEach(function (r) {
      var c = styleOf("line", "rigging " + r.cls).stroke || [0, 0, 0, 1];
      ropes.push([r.a[0], r.a[1], r.a[2], r.b[0], r.b[1], r.b[2], 0, c[0], c[1], c[2], c[3], 0, 0, 0, 0, 0, 0, 0, numOf(r.what), 0, 0, 0, r.r, r.r]);
      if (r.r >= ROPE_SHADOW_M) rodList.push({ a: r.a, b: r.b, r: r.r, ua: 0, ub: 0, sea: 0, num: 0 });
    });
    return { fill: fill, stroke: new Grow(SEG_FLOATS), clear: new Grow(SEG_FLOATS), rods: new Grow(ROD_FLOATS), ropes: ropes, rodList: rodList, base: 0, words: words };
  }

  var NO_LIGHT = [0, 0, 0];

  // what of her side a port is cut out of: her planking, her wales and her bands of colour
  var CUT = { side: 1, band: 1, wale: 1 };

  /** What is left of a flat piece (its points each a vertex of the faces' layout) outside the hole
   *  `quad` (its corners' [x, z], or with `u` 1 their [y, z], or with `w` 1 their [x, y], turning one
   *  way): convex pieces, its points between laid along its own edges. */
  function outOf(piece, quad, u, w) {
    u = u || 0;
    w = w || 2;
    var rest = piece, out = [];
    for (var k = 0; k < quad.length && rest.length; k++) {
      var a = quad[k], b = quad[(k + 1) % quad.length], kept = [], gone = [];
      var on = function (v) { return (b[0] - a[0]) * (v[w] - a[1]) - (b[1] - a[1]) * (v[u] - a[0]); };
      for (var i = 0; i < rest.length; i++) {
        var p = rest[i], q = rest[(i + 1) % rest.length], dp = on(p), dq = on(q);
        (dp >= 0 ? gone : kept).push(p);
        if (dp >= 0 !== dq >= 0) {
          var t = dp / (dp - dq), m = p.map(function (x, n) { return x + (q[n] - x) * t; });
          kept.push(m);
          gone.push(m);
        }
      }
      if (kept.length > 2) out.push(kept);
      rest = gone.length > 2 ? gone : [];
    }
    return out;
  }

  /** Her hull's faces with her open ports cut out of her side (`skeleton.holes`: `Inside.opened`), and
   *  her stern's windows out of her stern (those `across` her), and a skylight out of her deck (`down`, at
   *  the height `z`). */
  function cutOut(fill, figs, holes) {
    if (!holes || !holes.length) return fill;
    var out = new Grow(FILL_FLOATS), F = FILL_FLOATS;
    for (var i = 0; i < fill.n; i += 3 * F) {
      var tri = [0, 1, 2].map(function (k) { return Array.prototype.slice.call(fill.a, i + k * F, i + (k + 1) * F); });
      var f = figs[tri[0][13] - 1], y = tri[0][1] + tri[1][1] + tri[2][1];
      var lo = Math.min(tri[0][0], tri[1][0], tri[2][0]), hi = Math.max(tri[0][0], tri[1][0], tri[2][0]);
      var pieces = [tri];
      if (f && CUT[f.part]) {
        holes.forEach(function (h) {
          if (h.across || h.down || h.sign * y <= 0 || h.quad[1][0] <= lo || h.quad[0][0] >= hi) return;
          pieces = [].concat.apply([], pieces.map(function (p) { return outOf(p, h.quad); }));
        });
      } else if (f && f.part === "transom") {
        var zs = [tri[0][2], tri[1][2], tri[2][2]], low = Math.min.apply(null, zs), top = Math.max.apply(null, zs);
        holes.forEach(function (h) {
          if (!h.across || h.quad[2][1] <= low + 1e-6 || h.quad[0][1] >= top - 1e-6) return;
          pieces = [].concat.apply([], pieces.map(function (p) { return outOf(p, h.quad, 1); }));
        });
      } else if (f && f.part === "deck") {
        holes.forEach(function (h) {
          if (!h.down || h.quad[1][0] <= lo || h.quad[0][0] >= hi || Math.abs((tri[0][2] + tri[1][2] + tri[2][2]) / 3 - h.z) > 0.5) return;
          pieces = [].concat.apply([], pieces.map(function (p) { return outOf(p, h.quad, 0, 1); }));
        });
      }
      pieces.forEach(function (p) {
        for (var k = 1; k + 1 < p.length; k++) [p[0], p[k], p[k + 1]].forEach(function (v) { out.push(v); });
      });
    }
    return out;
  }

  /** The glass of her captain's windows as a part: its corners, which way each pane looks, and the
   *  blinds behind the ports of those rooms that stand open (`light`: 1 for a blind). */
  function laidPanes(rooms) {
    var fill = new Grow(FILL_FLOATS);
    function quad(pts, n, blind) {
      for (var i = 1; i + 1 < pts.length; i++) {
        [0, i, i + 1].forEach(function (j) {
          var p = pts[j];
          fill.push([p[0], p[1], p[2], 1, 1, 1, 1, blind, 0, 0, 0, 0, 0, 0, n[0], n[1], n[2], SOLID]);
        });
      }
    }
    // and her wardroom's under them, in a ship of the line
    [rooms].concat(rooms.under || []).forEach(function (r) {
      r.panes.forEach(function (q) { quad(q.pts, q.n, 0); });
      (r.open || []).forEach(function (h) {
        var side = function (q) { return [q[0], h.sign * (r.shape.side(q[0], q[1]) - 0.3), q[1]]; };
        quad(h.quad.map(side), [0, h.sign, 0], 1);
      });
    });
    return { fill: fill, stroke: new Grow(SEG_FLOATS), clear: new Grow(SEG_FLOATS), rods: new Grow(ROD_FLOATS), rodList: [], base: 0, words: [] };
  }

  /** Each space of hers (`Below.spaces`: her captain's rooms, her gunroom, what is under her
   *  forecastle) that an eye at `eye` (in her own axes) sees into, as a part of `mesh`: {space, part,
   *  lamps}. Made when first it is looked into, and kept with it. From within a space with its doors
   *  shut that one alone. `open`: those open to her deck alone, which are in every view of it. */
  function roomsOf(mesh, eye, open) {
    var seen = !eye ? [] : (mesh.spaces || []).filter(function (s) { return (s.open || !open) && s.sees(eye); });
    var shut = seen.filter(function (s) { return (s.closed || (s.rooms && !s.rooms.cleared)) && s.holds(eye); })[0];
    seen = (shut ? [shut] : seen).map(function (s) {
      var made = s.made();
      made.part = made.part || laidStanding({ faces: made.faces, ropes: [] }, true);
      return { space: s, part: made.part, lamps: made.lamps, spill: made.spill || [] };
    });
    mesh.room = seen.length ? seen.map(function (r) { return r.part; }) : null;
    return seen;
  }

  // the lamp's light in her captain's rooms by night, and how bright the day in them is drawn for the
  // sky's light without (judgement: an eye in a room is used to it, and the white of a window is not
  // so white to it as the sky is on deck)
  var ROOM_LAMP = [1.15, 0.78, 0.42], ROOM_DAY = 2.3, ROOM_NEAR_M = 0.06, FAR_EYE_M = 1e4; // and where the fixed view looks from

  /** The program `c[name]`, made when it is first wanted and not with the view's others, since few
   *  views are of her rooms; drawn by the same vertex arrays as `like` (`c.fill`). False, and told once on the
   *  console, where this card will not make it: her rooms then stay undrawn, and the view goes on. */
  function later(c, name, vs, fs, like) {
    if (c[name] === undefined) {
      var at = {}, gl = c.gl, from = like || c.fill;
      for (var i = gl.getProgramParameter(from, gl.ACTIVE_ATTRIBUTES) - 1; i >= 0; i--) {
        var a = gl.getActiveAttrib(from, i).name;
        if (new RegExp("\\b" + a + "\\b").test(vs)) at[a] = gl.getAttribLocation(from, a);
      }
      try {
        c[name] = compile(c.gl, vs, fs, at);
      } catch (e) {
        c[name] = false;
        if (root.console) root.console.error("Her rooms are not drawn: " + ((e && e.message) || e));
      }
    }
    return c[name];
  }

  /** The program a part of her sails is drawn by for an eye that sees into her rooms: `c[name]` as
   *  it is, but for what of her cloth would hang within them. */
  function roomed(c, name) {
    var vs = { fill: FILL_VS, stroke: STROKE_VS, rod: ROD_VS, rope: ROPE_VS }[name];
    var round = name === "rod" || name === "rope" ? "#define ROD\n" : "";
    return later(c, name + "Roomed", vs, FS.replace("#version 300 es", "#version 300 es\n" + round + "#define ROOMS"), c[name]) || c[name];
  }

  var solidSerial = 0;

  /** A mesh's parts, as they are drawn and let go. */
  function partsOf(mesh) {
    return [mesh.hull, mesh.rest].concat(mesh.standing || [], mesh.inside || [], mesh.panes || [], mesh.room || []);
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
   *  her third snapshot on, and while her hull's light (`opts.hull`) is the same. */
  function meshOf(skeleton, opts, prev) {
    opts = opts || {};
    var figs = skeleton.figures, hullIdx = [], restIdx = [];
    var hullLight = opts.hull === "smooth" ? "smooth" : "flat";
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
      prev.hullLight === hullLight &&
      (prev.holesKey || "") === (skeleton.holesKey || "") &&
      hullIdx.length > 0 &&
      prev.hullIdx.length === hullIdx.length &&
      hullIdx.every(function (i, k) {
        // the same figures in the same order and the same steps apart, wherever they begin
        return prev.hullFigs[k] === figs[i] && i - hullIdx[0] === prev.hullIdx[k] - prev.hullIdx[0];
      });
    var st = skeleton.standing && !opts.noLines ? skeleton.standing : null;
    var hull = same ? prev.hull : laid(skeleton, hullIdx, opts);
    // what of her shades her from the sky (`skyPass`): her hull, what is under her decks, and what
    // of the action stands on them, by where it stands; told apart by number, a new one for each new
    var stands = 0;
    restIdx.forEach(function (i) {
      var f = figs[i], at = (f.pts && f.pts[0]) || [0, 0, 0];
      if (f.kind === "hull") stands += (1 + (stands % 7)) * (at[0] + 3 * at[1] + 9 * at[2]) + 1;
    });
    stands = [skeleton.inside ? skeleton.inside.key : "", Math.round(stands * 100)].join("|");
    var solid = same && prev.stands === stands ? prev.solid : ++solidSerial;
    if (!same) hull.fill = cutOut(hull.fill, figs, skeleton.holes);
    return {
      hull: hull,
      stands: stands,
      solid: solid,
      holesKey: skeleton.holesKey || "",
      rest: laid(skeleton, restIdx, opts),
      // her standing rigging (`Rigging.rigged`), kept from snapshot to snapshot while nothing of it
      // has moved
      standing: !st ? null : prev && prev.standing && prev.standingKey === st.key ? prev.standing : laidStanding(st),
      standingKey: st ? st.key : null,
      // what is under her raised decks (`Inside.opened`), kept as her standing rigging is
      inside: !skeleton.inside ? null : prev && prev.inside && prev.insideKey === skeleton.inside.key ? prev.inside : laidStanding(skeleton.inside),
      insideKey: skeleton.inside ? skeleton.inside.key : null,
      // her captain's rooms (`client/rooms.js`): the glass of their windows, and the rooms themselves
      // once they have been looked into (`roomsOf`)
      panes: !skeleton.rooms ? null : prev && prev.panes && prev.rooms === skeleton.rooms && prev.panesKey === skeleton.holesKey ? prev.panes : laidPanes(skeleton.rooms),
      spaces: skeleton.spaces || null,
      panesKey: skeleton.holesKey || "",
      rooms: skeleton.rooms || null,
      room: null,
      hullIdx: hullIdx,
      hullFigs: hullFigs,
      names: figs,
      noLines: !!opts.noLines,
      hullLight: hullLight,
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
  // A point of her own (metres) to the view, as the pilot placed it (step 3): her heel (none for
  // a point that floats upright), a turn and a place among the things drawn (`uTurn`, `uAt`: none
  // for her, her heave in `uAt` when the seaway serves it) and the earth's curve beyond her
  // (`uCurve`, the coast's), then the view: seen square from afar (`uEye` 0, the fixed view) or in
  // perspective from an eye `uEye` metres from her middle toward the viewer (the orbit, `uOrbit`,
  // with its own up `uUp`, its eye at `uFrom` less `uEye` along `uToShip`, and its near and far
  // planes `uClip`, metres from the eye). Its depth is linear in metres between the near and far
  // planes in the fixed view, as the eye sees it in the orbit (`onEye`), nudged nearer by `layer`.
  var COMMON = [
    "uniform vec3 uRight; uniform vec3 uToShip; uniform vec3 uToViewer; uniform vec2 uHeel;",
    // a part's figures' numbers as laid, shifted to the skeleton's now (`meshOf`'s kept hull)
    "uniform float uNumShift;",
    "uniform vec4 uNdc; uniform vec2 uDepth; uniform float uLayer; uniform vec2 uPx; uniform float uPxRatio;",
    "uniform float uPxPerM;",
    "uniform vec2 uTurn; uniform vec3 uAt; uniform float uEye; uniform float uCurve; uniform vec4 uAfloat;",
    "uniform vec3 uUp; uniform vec3 uFrom; uniform float uOrbit; uniform vec2 uClip; uniform float uInside;",
    "vec3 heelP(vec3 p, float up) { float c = up > 0.5 ? 1.0 : uHeel.x; float s = up > 0.5 ? 0.0 : uHeel.y;",
    "  return vec3(p.x, p.y * c + p.z * s, -p.y * s + p.z * c); }",
    "vec3 turned(vec3 q) { return vec3(q.x * uTurn.x - q.y * uTurn.y, q.x * uTurn.y + q.y * uTurn.x, q.z); }",
    "vec3 world(vec3 p, float up) { vec3 w = turned(heelP(p, up)) + uAt;",
    // a point that floats of itself (a boat in tow) stands on the water's line where she lies and
    // not at the ship's heave (`afloatOf`)
    "  if (up > 0.5 && uAfloat.w > 0.5) w.z = p.z + uAfloat.y + (p.x - uAfloat.x) * uAfloat.z;",
    "  w.z -= dot(w.xy, w.xy) * uCurve; return w; }",
    // the depth of a point `m` metres before the eye, in the orbit or on her deck, times its `w`
    // (m over uEye), nudged `by` metres nearer: a straight line in m through the eye and behind it,
    // so that a face or a stroke that runs past the eye (the deck underfoot) is cut at the near
    // plane and not let go whole (carried fault 284). A point behind the eye is nudged none: a
    // nudge held there would grow along the rest, and a yard would show through a sail before it
    "float onEye(float m, float by) { float n = uClip.x; float f = uClip.y; float k = m - by > n ? by / (m - by) : 0.0;",
    "  return ((f + n) * m - 2.0 * n * f * (1.0 + k)) / ((f - n) * uEye); }",
    "vec4 place(vec3 p, float up, float layer) { vec3 q = world(p, up) - uFrom; float d = dot(q, uToShip);",
    "  float w = uEye > 0.0 ? (d + uEye) / uEye : 1.0;",
    "  if (uOrbit > 0.5) return vec4(dot(q, uRight) * uNdc.x + uNdc.y * w, -dot(q, uUp) * uNdc.z + uNdc.w * w,",
    "    onEye(d + uEye, layer * " + LAYER_M.toFixed(2) + "), w);",
    "  float z = (d - uDepth.x) / (uDepth.y - uDepth.x) * 2.0 - 1.0 - layer * uLayer;",
    "  return vec4(dot(q, uRight) * uNdc.x + uNdc.y * w, -dot(q, uUp) * uNdc.z + uNdc.w * w, z * w, w); }",
    "float culled(vec3 o, float up, vec3 q) { if (dot(o, o) == 0.0) return 0.0;",
    // from her own deck her sides are seen from within, and none of her faces is let go
    "  if (uInside > 0.5) return 0.0;",
    "  vec3 v = uOrbit > 0.5 ? normalize(-uEye * uToShip - q) : uToViewer;",
    "  return dot(normalize(turned(heelP(o, up > 1.5 ? 1.0 : 0.0))), v) <= 1e-9 ? 1.0 : 0.0; }",
  ].join("\n");

  // her shadows: the share of the sun's light that reaches `p` past her faces, from the map of
  // their depths as the sun sees them (`uShadowMap`; `uSh0`, `uSh1` and `uSh2` take a point to
  // the map's two coordinates and its depth there), the point lifted off its face along `n`
  // (turned to the sun, `uSun`) by SHADOW_LIFT texels (`uShStep.x`, metres) over the cosine of
  // the sun's angle from `n`, at most SHADOW_LIFT_MOST, nine samples `uShStep.y` apart; all of it
  // off the map, or with no shadows drawn (`uShadow`)
  var SHADOWED = [
    "uniform float uShadow; uniform highp sampler2DShadow uShadowMap; uniform vec4 uSh0; uniform vec4 uSh1; uniform vec4 uSh2;",
    "uniform vec2 uShStep;",
    "float sunlit(vec3 p, vec3 n) { if (uShadow < 0.5) return 1.0;",
    "  float c = max(dot(n, uSun), " + (SHADOW_LIFT / SHADOW_LIFT_MOST).toFixed(4) + ");",
    "  vec3 q = p + n * uShStep.x * " + SHADOW_LIFT.toFixed(2) + " / c;",
    "  vec3 m = vec3(dot(uSh0.xyz, q) + uSh0.w, dot(uSh1.xyz, q) + uSh1.w, min(dot(uSh2.xyz, q) + uSh2.w, 1.0));",
    "  if (m.x < 0.0 || m.x > 1.0 || m.y < 0.0 || m.y > 1.0) return 1.0;",
    "  float k = 0.0;",
    "  for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++)",
    "    k += texture(uShadowMap, vec3(m.xy + vec2(float(i), float(j)) * uShStep.y, m.z));",
    "  return k / 9.0; }",
  ].join("\n");

  // the sky's light on a face at `p` turned `n` (both as drawn; `uSkyHeel`: her heel's cosine and
  // sine and her heave, to take them back into her own axes), in parts of `uAmb`; 1 with no maps
  var SKYLIT = [
    "uniform float uSkyN; uniform highp sampler2DShadow uSkyMap; uniform vec3 uSkyHeel;",
    "uniform vec4 uSky0[" + SKY_FROM.length + "]; uniform vec4 uSky1[" + SKY_FROM.length + "]; uniform vec4 uSky2[" + SKY_FROM.length + "]; uniform vec4 uSkyD[" + SKY_FROM.length + "]; uniform float uSkyW[" + SKY_FROM.length + "];",
    "float skyLight(vec3 pw, vec3 nw, bool cloth) { if (uSkyN < 0.5) return 1.0;",
    "  float c = uSkyHeel.x; float s = uSkyHeel.y; pw.z -= uSkyHeel.z;",
    "  vec3 p = vec3(pw.x, pw.y * c - pw.z * s, pw.y * s + pw.z * c); vec3 n = vec3(nw.x, nw.y * c - nw.z * s, nw.y * s + nw.z * c);",
    "  vec3 t = normalize(abs(n.z) > 0.7 ? vec3(n.z, 0.0, -n.x) : vec3(n.y, -n.x, 0.0)) * " + SKY_SOFT_M.toFixed(3) + "; vec3 b = cross(n, t);",
    "  p += n * " + SKY_LIFT_M.toFixed(3) + "; float sees = 0.0; float could = 0.0; float takes = 0.0;",
    "  vec4 at = vec4(p, 1.0); vec3 off = t + 0.4 * b;",
    "  for (int i = 0; i < " + SKY_FROM.length + "; i++) { vec3 d = uSkyD[i].xyz; float w = uSkyW[i]; float v = 1.0; float k = dot(n, d);",
    // the samples lie in the face's own plane, so that it never shades itself; a quarter it is
    // turned from is not asked, but for the underside of a deck, which is turned from them all
    "    if (!cloth && k < 0.0 && n.z > -0.5) continue;",
    "    if (!cloth) { vec4 m0 = uSky0[i]; vec4 m1 = uSky1[i]; vec4 m2 = uSky2[i];",
    "      vec3 m = vec3(dot(m0, at), dot(m1, at), dot(m2, at)); vec3 o = vec3(dot(m0.xyz, off), dot(m1.xyz, off), dot(m2.xyz, off));",
    "      vec2 lo = vec2(mod(float(i), 2.0) * 0.5, floor(float(i) / 2.0) / 3.0); vec2 hi = lo + vec2(0.5, 1.0 / 3.0);",
    "      if (m.x > lo.x + 0.006 && m.x < hi.x - 0.006 && m.y > lo.y + 0.006 && m.y < hi.y - 0.006 && m.z > 0.0 && m.z < 1.0)",
    "        v = 0.5 * (texture(uSkyMap, m + o) + texture(uSkyMap, m - o)); }",
    "    float s = cloth ? 0.75 * abs(k) : max(k, 0.0); takes += w * v * uSkyD[i].w * s; s += 0.12; sees += w * v * s; could += w * s; }",
    "  return " + SKY_ABOVE.toFixed(2) + " * takes + " + SKY_BELOW.toFixed(2) + " * mix(" + SKY_LEAST.toFixed(2) + " * (1.0 + " + SKY_INWARD.toFixed(2) + " * (max(n.y * clamp(p.y * 0.5, -1.0, 1.0), 0.0) + 0.5 * abs(n.x) - 0.25)), 1.0 - 0.35 * n.z, sees / could); }",
  ].join("\n");

  // the light of the lamps and the fire in a space of hers that is open to her deck (`Below.spaces`),
  // on a face at `p` turned `n` (both as drawn): her deck's faces and the space's own ask it alike, so
  // that it goes out over the deck and there is no line where the one begins. Each by the rule of
  // `Rooms`' reckoning (`uHearth`: where it is and its strength, less than nothing for one that
  // burns forward alone), dying away by `HEARTH_REACH_M`, and none of it over the deck that is over it
  // (`uOver`: forward and aft, the height over its underside)
  var MAX_HEARTHS = 5, HEARTH_REACH_M = 12, HEARTH = [
    "uniform vec4 uHearth[" + MAX_HEARTHS + "]; uniform int uHearthN; uniform vec3 uHearthCol; uniform vec4 uOver[2]; uniform vec2 uReach;",
    "float hearthLight(vec3 p, vec3 n) { if (p.x < uReach.x || p.x > uReach.y) return 0.0;",
    "  vec4 over = p.x > 0.0 ? uOver[0] : uOver[1]; float h = dot(over.xyz, p) + over.w; if (h > 0.07) return 0.0;",
    "  float sum = 0.0; for (int i = 0; i < " + MAX_HEARTHS + "; i++) { if (i >= uHearthN) break; vec4 a = uHearth[i];",
    "    vec3 L = a.xyz - p; float dd = dot(L, L); float c = dot(n, L) * inversesqrt(max(dd, 1e-4));",
    "    float w = a.w < 0.0 ? -a.w * clamp(0.4 - 2.0 * L.x, 0.0, 1.0) : a.w;",
    "    sum += w * (0.85 * max(c, 0.0) + 0.15 * clamp(2.0 * c + 1.0, 0.0, 1.0)) * max(1.0 - dd / " + (HEARTH_REACH_M * HEARTH_REACH_M).toFixed(1) + ", 0.0) / (1.0 + dd / " + (ROOM_LAMP_HALF_M * ROOM_LAMP_HALF_M).toFixed(2) + "); }",
    "  return h < 0.02 ? sum : sum * (0.07 - h) * 20.0; }",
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
    "void main() { vec3 q = world(aPos, aFlags.x); vW = q;",
    "  gl_Position = place(aPos, aFlags.x, aFlags.z); vCol = aCol; vH = q.z; vZ = dot(q, uToShip);",
    "  vSea = aFlags.y; vCull = culled(aOut, aFlags.x, q - uFrom); vNum = aFlags.w + uNumShift;",
    "  vNrm = turned(heelP(aNrm, aFlags.x)); vHow = aHow; vAlong = 0.0; vDash = vec2(0.0); }",
  ].join("\n");

  // a stroke's segment, one instance of six corners (`aEnd`), laid in the canvas's pixels about
  // its segment as seen, so that its width is the stylesheet's whatever the view's scale (SVG's
  // non-scaling stroke), and in the orbit as the pilot's, narrower with the distance beyond her
  // middle; its dash measured in pixels from its start along its figure. Placed as the pilot's
  // stroke was (step 3), its corners laid on the canvas after the eye's division
  var SEG_IN = "in vec2 aEnd; in vec3 aA; in vec3 aB; in float aWidth; in vec4 aCol; in vec3 aOut; in vec2 aUp; in float aSea; in float aLayer; in float aNum; in vec3 aDash;";
  var SEG_BODY = [
    // in the orbit and from her deck a segment that passes behind the eye is cut at the near plane
    "  vec3 cA = aA; vec3 cB = aB; if (uOrbit > 0.5) { float n = uClip.x * 1.01;",
    "    float da = dot(world(aA, aUp.x) - uFrom, uToShip) + uEye, db = dot(world(aB, aUp.y) - uFrom, uToShip) + uEye;",
    "    if (da < n && db > n) cA = mix(aA, aB, (n - da) / (db - da));",
    "    else if (db < n && da > n) cB = mix(aB, aA, (n - db) / (da - db)); }",
    "  vec4 a = place(cA, aUp.x, aLayer); vec4 b = place(cB, aUp.y, aLayer);",
    "  vec2 sa = a.xy / a.w; vec2 sb = b.xy / b.w;",
    "  vec2 dir = (sb - sa) * uPx; float len = length(dir);",
    "  dir = len > 1e-6 ? dir / len : vec2(1.0, 0.0); vec2 nrm = vec2(-dir.y, dir.x);",
    "  bool atB = aEnd.x > 0.5; vec4 at = atB ? b : a; vec2 s = atB ? sb : sa; float up = atB ? aUp.y : aUp.x;",
    "  float half_w = 0.5 * aWidth * uPxRatio / (uEye > 0.0 ? at.w : 1.0);",
    "  vec2 off = nrm * aEnd.y * half_w + dir * (atB ? half_w : -half_w);",
    "  gl_Position = vec4((s + off / uPx) * at.w, at.z, at.w);",
    "  vec3 q = world(atB ? cB : cA, up); vW = q; vH = q.z; vZ = dot(q, uToShip); vSea = aSea;",
    "  vCol = aCol; vCull = culled(aOut, up, q - uFrom); vNum = aNum + uNumShift;",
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
    "in vec2 aRad;",
    COMMON,
    VARYINGS,
    "out float vAcross; out vec3 vSide; out vec3 vFront; out float vRad;",
    "uniform float uThick;",
    "vec2 onCanvas(vec3 w) { vec3 q = w - uFrom; float d = dot(q, uToShip); float k = uEye > 0.0 ? (d + uEye) / uEye : 1.0;",
    "  return vec2(dot(q, uRight) * uNdc.x + uNdc.y * k, -dot(q, uUp) * uNdc.z + uNdc.w * k) / k * uPx; }",
    "void main() {",
    "  vHow = " + SOLID.toFixed(1) + ";",
    // from her deck a spar near the eye is as thick as it is, and never thinner than its stroke
    SEG_BODY.replace("  vec2 off = nrm", "  float rad = atB ? aRad.y : aRad.x; if (uThick > 0.5) half_w = max(half_w, rad * uNdc.x * uPx.x / at.w);\n  vec2 off = nrm"),
    "  vCull = 0.0;",
    "  vec3 wa = world(aA, aUp.x); vec3 wb = world(aB, aUp.y); vec3 d = wb - wa; float dl = length(d);",
    "  d = dl > 1e-6 ? d / dl : vec3(0.0, 0.0, 1.0); vec3 mid = 0.5 * (wa + wb);",
    "  vec3 tv = uEye > 0.0 ? normalize(uFrom - uEye * uToShip - mid) : uToViewer;",
    "  vec3 f = tv - d * dot(tv, d); float fl = length(f); f = fl > 1e-4 ? f / fl : tv;",
    "  vec3 side = cross(d, f); if (dot(onCanvas(mid + side) - onCanvas(mid), nrm) < 0.0) side = -side;",
    "  vAcross = aEnd.y; vSide = side; vFront = f; vNrm = f; vRad = rad; }",
  ].join("\n");

  // a rope of her standing rigging: a round thing as the spars are, as wide as it is; where that is
  // less than a pixel it is drawn a pixel wide and as much thinner in its colour, so that a far
  // ship's ratlines fade to a veil and neither sparkle nor thicken
  var ROPE_VS = ROD_VS.replace(/ if \(uThick > 0\.5\) half_w = [^;]+;/, " float whole = rad * uNdc.x * uPx.x / at.w; half_w = max(whole, 0.5 * uPxRatio);")
    .replace("  vCull = 0.0;", "  vCull = 0.0; vCol.a *= min(1.0, whole / half_w);");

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
    "in float vAcross; in vec3 vSide; in vec3 vFront; in float vRad;",
    "#endif",
    "uniform int uMode; uniform vec2 uDepth; out vec4 outColour;",
    "uniform float uLight; uniform vec3 uSun; uniform vec3 uAmb; uniform vec3 uSunCol; uniform vec3 uLines;",
    "uniform vec3 uToViewer; uniform vec3 uLamps[" + MAX_LAMPS + "]; uniform int uLampN; uniform vec3 uLampCol;",
    "uniform vec3 uHaze; uniform float uHazeM; uniform float uOrbit; uniform vec3 uEyeW;",
    "uniform vec4 uFlashes[" + MAX_FLASHES + "]; uniform int uFlashN; uniform vec3 uFlashCol;",
    // her wet side (the trial's step 3): how high over the water, her bow wave's height and length,
    // and which side it stands higher on; where her stem is, and the sky her wet side gives back
    "uniform vec4 uWet; uniform vec4 uWetAt; uniform vec3 uWetSky; uniform float uWets;",
    // her captain's rooms, where no cloth and no cordage of hers is (her spanker's foot is drawn
    // down through the quarterdeck over them): their after end and their fore, the height of that deck
    // at x 0 and how it rises with x, and their half breadth at their after end and how it grows, within
    // her side, on which the frames of her ports are drawn with her sails; asked of that part of her
    // alone, and by programs of their own (`roomed`), since it costs every other picture a tenth of its
    // time
    "#ifdef ROOMS",
    "uniform vec4 uNoCloth; uniform vec2 uNoClothUp; uniform vec2 uHeel; uniform vec3 uAt;",
    "#endif",
    SHADOWED,
    SKYLIT,
    HEARTH,
    "void main() { if (vCull > 0.5) discard; if (vSea > 0.5 && vH < 0.0) discard;",
    "#ifdef ROOMS",
    "  if (vHow > " + (CLOTH - 0.5).toFixed(1) + ") { float z = vW.z - uAt.z; vec3 q = vec3(vW.x, vW.y * uHeel.x - z * uHeel.y, vW.y * uHeel.y + z * uHeel.x);",
    "    float top = uNoCloth.z + uNoClothUp.x * q.x; if (q.x > uNoCloth.x && q.x < uNoCloth.y && abs(q.y) < uNoCloth.w + uNoClothUp.y * (q.x - uNoCloth.x) && q.z < top && q.z > top - 1.0) discard; }",
    "#endif",
    "  if (vDash.x > 0.0 && mod(max(vAlong, 0.0), vDash.x + vDash.y) >= vDash.x) discard;",
    "  if (uMode == 1) { float n = vNum; outColour = vec4(mod(n, 256.0), mod(floor(n / 256.0), 256.0),",
    "    floor(n / 65536.0), 255.0) / 255.0; return; }",
    "  if (uMode == 2) { float z = floor(clamp((vZ - uDepth.x) / (uDepth.y - uDepth.x), 0.0, 1.0) * 16777215.0);",
    "    outColour = vec4(mod(z, 256.0), mod(floor(z / 256.0), 256.0), floor(z / 65536.0), 255.0) / 255.0; return; }",
    "  vec3 rgb = vCol.rgb; vec3 flash = vec3(0.0); float wet = 0.0;",
    // the outside of her hull alone is wet: no deck of hers, and not her side as it is seen from within
    // over her gun deck (`uWetAt`'s third, its height)
    "  if (uWets > 0.5 && uWet.x > 0.0 && vHow < " + (CLOTH - 0.5).toFixed(1) + " && vW.z < 4.0 && vNrm.z < 0.8 * length(vNrm) && (vHow > 1.5 || vW.z < uWetAt.z || dot(vNrm.xy, (uOrbit > 0.5 ? uEyeW - vW : uToViewer).xy) > 0.0)) { float a = max(uWetAt.x - vW.x, 0.0);",
    "    float top = uWetAt.y + uWet.x + 1.3 * uWet.y * (1.0 + uWet.w * sign(vW.y)) * exp(-a / max(uWet.z, 1.0));",
    "    top += 0.05 * sin(vW.x * 0.83 + 1.0) + 0.04 * sin(vW.x * 2.17) + 0.02 * sin(vW.x * 5.3);",
    "    wet = 1.0 - smoothstep(top - 0.3, top + 0.12, vW.z); rgb *= 1.0 - 0.4 * wet; }",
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
    "#ifdef ROD",
    "      n = normalize(vAcross * vSide + sqrt(max(1.0 - vAcross * vAcross, 0.0)) * vFront); at = vW + n * vRad;",
    "#endif",
    "      float s = dot(n, uSun); bool cloth = vHow > " + (CLOTH - 0.5).toFixed(1) + ";",
    "      float lit = cloth && s < 0.0 ? -s * " + TRANSMIT.toFixed(2) + " : max(s, 0.0);",
    "      if (lit > 0.0) lit *= sunlit(at, s < 0.0 ? -n : n);",
    "      vec3 lamps = vec3(0.0);",
    "      for (int i = 0; i < " + MAX_LAMPS + "; i++) { if (i >= uLampN) break;",
    "        vec3 L = uLamps[i] - vW; float d = length(L); float c = dot(n, L / max(d, 1e-3));",
    "        float k = cloth && c < 0.0 ? -c * " + TRANSMIT.toFixed(2) + " : max(c, 0.0);",
    "        lamps += uLampCol * k / (1.0 + d * d / " + (LAMP_HALF_M * LAMP_HALF_M).toFixed(1) + "); }",
    "      if (uHearthN > 0 && !cloth) lamps += uHearthCol * hearthLight(at, n);",
    "      rgb *= uAmb * skyLight(at, n, cloth) + uSunCol * lit + lamps + flash;",
    "      if (wet > 0.0) { float g = 1.0 - max(dot(n, tv), 0.0); rgb = mix(rgb, uWetSky, wet * (0.01 + 0.4 * g * g * g * g * g)); } }",
    "    rgb = min(rgb, vec3(1.0)); }",
    "  else if (uFlashN > 0) rgb = min(rgb, vec3(1.0));",
    "  if (uHazeM > 0.0) rgb = mix(rgb, uHaze, 1.0 - exp(-max(vZ, 0.0) / uHazeM));",
    "  outColour = vec4(rgb * vCol.a, vCol.a); }",
  ].join("\n");

  // the sea under the light in the fixed view: a band below the water (`uRect`: its left, right,
  // top and bottom in device coordinates), its colour by the sky's light, and the sun's glint on
  // it, brightest at the water's edge, when the view looks toward a low sun; each lantern's streak
  // down the water below it (`uLampX`, its x in device coordinates); and the haze toward the sea's
  // edge (`uHorizon`). The pilot's, the band laid across the whole panel (step 3, nudge 194)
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

  // the orbit's sea (step 3, the pilot's): a plane at the water out to the horizon, each pixel's
  // ray from the eye taken to where it meets the water; the sky's colour taken into it by
  // Fresnel's law (water's 2% seen from above, all of it at the horizon), the sun's glitter and
  // each lantern's on it, her shadow on it, and the haze toward the horizon; above the horizon the
  // sky, with the sun's disc and its aureole while it is up. Its terms for the waves (step 8) and
  // the guns' flashes (step 4) stand idle until those steps serve them
  // her wave's own figures for the two shaders of the water's maps: `v` her way there, `k0` the wave
  // that keeps pace with her, its length `lam`, `hb` her bow wave's height (client/water.js's)
  var HER_WAVE = [
    "precision highp float;",
    "uniform vec4 uHull; uniform float uTexel; uniform vec2 uBow; out vec4 outHers;",
    "float bowOf(float v) { return min(uBow.x * v * v, uBow.y); }",
    // next to nothing at three knots, clear at eight, strong at eleven (the owner's V-g84)
    "float foamy(float v) { return smoothstep(1.2, 5.0, v); }",
    // a pattern in the plane, each cell its own height, `round` cells to its coming round
    "float cells(vec2 g, int round) { vec2 i = floor(g); vec2 f = g - i; f = f * f * (3.0 - 2.0 * f); float s[4];",
    "  for (int k = 0; k < 4; k++) { ivec2 c = ivec2(i) + ivec2(k & 1, k >> 1); uint h = uint(c.x & (round - 1)) * 374761393u + uint(c.y & 1023) * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; s[k] = float((h ^ (h >> 16)) & 65535u) / 65535.0; }",
    "  return mix(mix(s[0], s[1], f.x), mix(s[2], s[3], f.x), f.y); }",
  ].join("\n");
  // the road: a strip along the way she has come (x, y in her axes; metres astern of her middle,
  // metres to starboard of the road; her way there, the seconds since)
  var ROAD_VS = [
    "#version 300 es",
    "in vec2 aXY; in vec2 aSQ; in vec3 aVA; uniform vec4 uBox; out vec2 vSQ; out vec3 vVA;",
    "void main() { vSQ = aSQ; vVA = aVA; gl_Position = vec4((aXY - uBox.xy) * uBox.zw * 2.0 - 1.0, 0.0, 1.0); }",
  ].join("\n");
  var ROAD_FS = [
    "#version 300 es",
    HER_WAVE,
    "in vec2 vSQ; in vec3 vVA; uniform vec2 uEnd; uniform float uWindMs;",
    // one arm of a wake at `x` metres astern of what raised it, `q` from the road: the crests at its
    // edge, which lie at 54.7 degrees to the road and stand still to her, the wave there two thirds
    // of the one that keeps pace with her
    "float arm(float x, float q, float a, float k0, float lam) { if (x <= 0.0) return 0.0;",
    "  float w = 0.5 + 0.24 * lam * pow(1.0 + x / lam, 0.4); float e = (q - " + ARM.toFixed(5) + " * x - 0.5) / w;",
    "  return a * 0.62 * pow(1.0 + x / lam, -0.33) * exp(-e * e) * smoothstep(0.35 * lam, 1.5 * lam, x) * cos(1.5 * k0 * (0.57735 * q - 0.8165 * x)); }",
    "void main() { float v = max(vVA.x, 0.3); float k0 = 9.81 / (v * v); float lam = 6.28319 / k0; float q = abs(vSQ.y);",
    "  float hb = bowOf(vVA.x); float lean = 1.0 + uHull.w * sign(vSQ.y); float old = exp(-max(vVA.y, 0.0) / 50.0);",
    "  float xb = vSQ.x + uHull.x; float xs = vSQ.x + uHull.y;",
    "  float h = arm(xb, q, hb * lean, k0, lam) + arm(xs, q, 0.6 * hb, k0, lam);",
    // the waves that follow her square across the road, between the arms. They go at her own way, and
    // so stand still to her; but the water goes aft through them, and what breaks them into lengths and
    // makes them swell and sink lies in the water, by the metres she had run there, as the foam does
    // (the owner's V-g94). Five or six are told and no more; in a calm they are long and smooth, and
    // the wind's own sea goes over them, half of them lost to a fresh breeze and nearly all to a gale
    // (judgement, all of it)
    "  if (xs > 0.0) { float p = 0.62 * cells(vec2(vVA.z / 16.0, vSQ.y / 9.0 + 700.0), 32) + 0.38 * cells(vec2(vVA.z / 8.0, vSQ.y / 4.0 + 900.0), 64);",
    "    float lengths = mix(0.55 + 0.45 * p, 1.5 * smoothstep(0.32, 0.72, p), smoothstep(1.0, 5.0, uWindMs)); float lost = 1.0 / (1.0 + uWindMs * uWindMs / 30.0);",
    "    h += 0.3 * hb * lost * lengths * pow(1.0 + xs / lam, -0.6) * (1.0 - smoothstep(3.0, 7.0, xs / lam)) * (1.0 - exp(-xs / 4.0)) * cos(k0 * xs) * (1.0 - smoothstep(0.6, 1.0, q / (uHull.z + " + ARM.toFixed(5) + " * xs))); }",
    // the first crests of her bow's arm break, and no others
    "  float e = (q - " + ARM.toFixed(5) + " * xb - 0.3) / (0.5 + 0.1 * lam); float young = xb > 0.0 ? exp(-e * e) * exp(-xb / (0.45 * lam + 5.0)) * smoothstep(0.3 * lam, lam, xb) : 0.0;",
    "  float crest = 1.25 * foamy(vVA.x) * lean * young * smoothstep(0.1, 0.9, cos(1.5 * k0 * (0.57735 * q - 0.8165 * xb)));",
    "  h *= old * smoothstep(2.5, 6.0, 0.667 * lam / uTexel) * smoothstep(1.4, 5.0, lam);",
    // the road she leaves (the owner's V-g84): a slick, narrow and with no straight side to it,
    // broken and bubbling at her counter and for a while along its edges, and then smooth, with
    // streaks of foam lying along it. The patterns go by the metres she had run, so that they lie
    // still in the water
    "  float c = 0.0; float slick = 0.0; if (xs > 0.0) { float since = max(vVA.y + uHull.y / v, 0.0); float u = vVA.z; float o = vSQ.y;",
    "    float side = sign(o) * 20.0 + 40.0; float bite = cells(vec2(u / 4.0, side), 128) + 0.6 * cells(vec2(u, side + 7.0), 512) - 0.8;",
    "    float w = 0.4 * uHull.z + 0.055 * pow(xs, 0.8); float edge = w * (1.0 + 0.34 * bite); float inn = 1.0 - smoothstep(0.7 * edge, 1.12 * edge, q);",
    "    slick = inn * (1.0 - 0.35 * cells(vec2(u / 8.0, o / 2.5 + 90.0), 64)) * exp(-since / 110.0) * smoothstep(0.5, 2.4, vVA.x);",
    // the boil under her counter
    "    c = 1.15 * inn * exp(-since / 3.4) * smoothstep(0.12, 0.8, cells(vec2(u, o + 300.0), 512));",
    // the bubbling edges, in patches
    "    float r = (q - 0.86 * edge) / (0.34 + 0.05 * w); c += 0.75 * exp(-r * r) * exp(-since / 15.0) * smoothstep(0.2, 0.85, cells(vec2(u / 2.0, side + 30.0), 256));",
    // and the streaks, each a metre or so across and some tens of metres long
    "    float s = cells(vec2(u / 16.0, o * 0.95 + 200.0), 32) * 0.7 + 0.3 * cells(vec2(u / 4.0, o * 1.7 + 500.0), 128);",
    "    c += 0.72 * inn * smoothstep(0.44, 0.78, s) * (1.0 - exp(-since / 2.0)) * exp(-since / 36.0);",
    "    c = min(c, 0.82) * foamy(vVA.x) * smoothstep(0.0, 1.0, xs); }",
    // and where the road is known no farther, it dies away and is not cut off
    "  float fade = 1.0 - smoothstep(uEnd.x, uEnd.y, vSQ.x); outHers = vec4(vec3(h, c + crest, slick) * fade, 1.0); }",
  ].join("\n");
  // the water along her side: her half-breadths where it meets her, from her after end to her fore
  // end, her starboard side's and then her larboard's
  var SIDE_VS = [
    "#version 300 es",
    "in vec2 aC; uniform vec4 uBox; out vec2 vP;",
    "void main() { vP = uBox.xy + aC / uBox.zw; gl_Position = vec4(aC * 2.0 - 1.0, 0.0, 1.0); }",
  ].join("\n");
  var SIDE_FS = [
    "#version 300 es",
    HER_WAVE,
    "in vec2 vP; uniform float uHb[66]; uniform float uWayV;",
    "void main() { float v = max(uWayV, 0.3); float lam = 0.640456 * v * v; float a = uHull.x - vP.x; float y = abs(vP.y);",
    "  float f = clamp((vP.x + uHull.y) / (uHull.x + uHull.y), 0.0, 1.0) * 32.0; int i = int(min(floor(f), 31.0)); f -= float(i); int at = vP.y < 0.0 ? 33 : 0; ivec4 k = clamp(ivec4(i - 1, i, i + 1, i + 2), 0, 32) + at; i += at;",
    "  float hb = mix(uHb[i], uHb[i + 1], f); float turn = mix(uHb[k.z] - uHb[k.x], uHb[k.w] - uHb[k.y], f) * 16.0 / (uHull.x + uHull.y) * (1.0 - smoothstep(0.3, 0.5, a / (uHull.x + uHull.y)));",
    // off her side as it lies there, not straight across, round her bows, which are full (her side's
    // slope taken smoothly from station to station; and not aft, where her run is fine and the crest
    // stands well off her)
    "  float d = max(y - hb, 0.0) * inversesqrt(1.0 + turn * turn);",
    "  float past = max(-a, 0.0) + max(-uHull.y - vP.x, 0.0); d = length(vec2(d, past));",
    "  float H = bowOf(uWayV) * (1.0 + uHull.w * sign(vP.y) * smoothstep(0.0, 0.5, y)); float u = max(a, 0.0) / lam;",
    // the wave she makes along herself: a crest just abaft her stem, a hollow, and so on aft
    "  float h = H * cos(6.28319 * (u - 0.12)) * exp(-1.1 * u) * exp(-d / (0.1 * lam + 0.4));",
    // the crest thrown off her bow, standing farther off her side as it goes aft
    "  float off = 0.2 + max(a - 0.1 * lam, 0.0) * 0.36; float r = (d - off) / (0.45 + 0.085 * max(a, 0.0));",
    "  if (a > 0.0) h += 0.9 * H * smoothstep(0.0, 1.2, a) * exp(-r * r) * exp(-a / (0.9 * lam + 1.0));",
    // and the heap under her counter
    "  float b = -uHull.y - vP.x; h += 0.5 * bowOf(uWayV) * cos(6.28319 * (b / lam - 0.12)) * exp(-abs(b) / (0.6 * lam + 1.0)) * exp(-max(y - 0.5 * uHull.z, 0.0));",
    // the foam: where the crest breaks outward, and the strip it leaves along her
    "  float c = 0.0; if (a > -0.5) { float lean = H / max(bowOf(uWayV), 1e-4); float n = (d - off - 0.45 - 0.06 * max(a, 0.0)) / (0.85 + 0.13 * max(a, 0.0));",
    "    c = 2.0 * lean * exp(-n * n) * exp(-max(a, 0.0) / (0.8 * lam + 11.0)) * (1.0 - smoothstep(0.55, 0.95, a / (uHull.x + uHull.y)));",
    "    if (b < 0.0) c += 1.15 * lean * (1.0 - smoothstep(0.2 + 0.022 * a, 0.9 + 0.055 * a, d)) * smoothstep(-0.3, 2.0, a) * exp(-a / 60.0); }",
    // (waves of a metre or so, when she hardly moves, are ripples and not hers alone)
    "  outHers = vec4(h * smoothstep(1.4, 5.0, lam), c * foamy(uWayV), 0.0, 1.0); }",
  ].join("\n");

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
    // the seaway: each wave's [dx, dy, k, a] in her axes and its phase at her middle, how many,
    // the pixel's angle, the waves' summed heights, the whitecaps' share by the wind, and the
    // water's depth written (uClipS the orbit's near and far) for her waterline
    "uniform vec4 uWave[" + MAX_WAVES + "]; uniform float uWavePh[" + MAX_WAVES + "]; uniform int uWaveN;",
    "uniform float uPxAng; uniform float uWaveHigh; uniform float uFoam; uniform vec2 uClipS;",
    SHADOWED,
    // what she raises and churns (`waterPass`): the map about her hull, or that of her road
    "uniform float uHersOn; uniform highp sampler2D uNear; uniform highp sampler2D uFar; uniform vec4 uNearBox; uniform vec4 uFarBox;",
    "uniform vec4 uStill;",
    "vec3 hers(vec2 p) { vec2 q = (p - uNearBox.xy) * uNearBox.zw; if (all(greaterThan(q, vec2(0.01))) && all(lessThan(q, vec2(0.99)))) return textureLod(uNear, q, 0.0).rgb;",
    "  q = (p - uFarBox.xy) * uFarBox.zw; if (all(greaterThan(q, vec2(0.004))) && all(lessThan(q, vec2(0.996)))) return textureLod(uFar, q, 0.0).rgb; return vec3(0.0); }",
    // a pattern that lies still in the water as she goes by it (`uStill`: her heading's cosine and
    // sine and the metres she has made north and east), in cells of 1 / `per` metres
    "float fleck(vec2 w, float per) { vec2 g = w * per; vec2 i = floor(g); vec2 f = g - i; f = f * f * (3.0 - 2.0 * f); int m = int(64.0 * per) - 1; float s[4];",
    "  for (int k = 0; k < 4; k++) { ivec2 c = (ivec2(i) + ivec2(k & 1, k >> 1)) & m; uint h = uint(c.x) * 374761393u + uint(c.y) * 668265263u; h = (h ^ (h >> 13)) * 1274126177u; s[k] = float((h ^ (h >> 16)) & 65535u) / 65535.0; }",
    "  return mix(mix(s[0], s[1], f.x), mix(s[2], s[3], f.x), f.y); }",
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
    "  float t = -uEyeW.z / dir.z; vec3 at = uEyeW + t * dir; vec3 n = vec3(0.0, 0.0, 1.0); float foam = 0.0; float churned = 0.0; float slick = 0.0;",
    // the seaway: from the flat water, SEA_MARCH steps along the ray toward where it meets the
    // waves' height; the water's normal there, and its whitecaps on the crests
    "  if (uWaveN > 0 || uHersOn > 0.5) { float fp = 0.0;",
    "    for (int j = 0; j < " + SEA_MARCH + "; j++) { fp = t * uPxAng / max(-dir.z, 0.05); vec2 p = (uEyeW + t * dir).xy;",
    "      t = max((uEyeW.z - heightAt(p, fp) - (uHersOn > 0.5 ? hers(p).x : 0.0)) / -dir.z, 0.0); }",
    "    at = uEyeW + t * dir; fp = t * uPxAng / max(-dir.z, 0.05); vec3 hw = waveAt(at.xy, fp);",
    "    if (uWaveN > 0) foam = uFoam * smoothstep(" + WHITECAP_ABOVE.toFixed(2) + " * uWaveHigh, uWaveHigh, hw.x);",
    "    if (uHersOn > 0.5) { vec3 h = hers(at.xy); float e = max(0.16, 0.5 * fp);",
    // (nothing at all outside the maps; within them her wave has its slope where its height passes
    // through nought, too)
    "      if (h != vec3(0.0)) { vec2 up = vec2(hers(at.xy + vec2(e, 0.0)).x - hers(at.xy - vec2(e, 0.0)).x, hers(at.xy + vec2(0.0, e)).x - hers(at.xy - vec2(0.0, e)).x) / (2.0 * e);",
    "        float c = clamp(h.y, 0.0, 0.76); slick = clamp(h.z, 0.0, 1.0);",
    // the small waves are beaten flat where she has gone
    "        hw.yz = hw.yz * (1.0 - 0.62 * max(slick, smoothstep(0.04, 0.3, c))) + up;",
    "        vec2 w = vec2(uStill.x * at.x - uStill.y * at.y, uStill.y * at.x + uStill.x * at.y) + uStill.zw;",
    // the foam: patches some metres across, and in them a lace of lines, the finer the nearer it is
    // seen, closing to white where the water is most churned
    "        float fine = 1.0 - smoothstep(0.1, 0.4, fp); vec2 bent = w + 0.9 * vec2(fleck(w, 0.5), fleck(w.yx + 31.0, 0.5));",
    "        float lace = 0.45 * (1.0 - abs(2.0 * fleck(bent, 1.0) - 1.0)) + 0.35 * (1.0 - abs(2.0 * fleck(bent, 2.0) - 1.0))",
    "          + (fine > 0.0 ? mix(0.1, 0.24 * (1.0 - abs(2.0 * fleck(bent + 0.3 * fleck(w, 2.0), 4.0) - 1.0)) + 0.14 * fleck(w, 8.0) - 0.06, fine) : 0.1);",
    "        float s = 0.35 * fleck(w, 0.25) + 0.65 * lace;",
    "        float cut = 1.0 - c; float by = mix(smoothstep(cut - 0.06, cut + 0.4, s), pow(c, 1.4), smoothstep(0.5, 3.0, fp));",
    "        churned = c; foam = max(foam, by * (0.5 + 0.6 * c)); } }",
    "    n = normalize(vec3(-hw.y, -hw.z, 1.0)); }",
    "  float c = max(dot(-dir, n), 0.0);",
    // in her shadow, the water's own colour lit by less, and no glitter
    "  float sl = uLit > 0.5 && uSun.z > 0.0 ? sunlit(at, n) : 1.0;",
    // the churned water is full of air, and paler and greener for it
    "  vec3 deep = mix(uSea, uSea * vec3(1.08, 1.17, 1.13) + 0.16 * uSky * uSea, max(0.8 * smoothstep(0.05, 0.7, churned), 0.17 * slick));",
    "  vec3 col = mix(deep * (1.0 - " + SEA_SHADE.toFixed(2) + " * (1.0 - sl)), uSky, 0.02 + 0.98 * pow(1.0 - c, 5.0));",
    "  col = mix(col, (uSky * 1.15 + 0.1) * (uHersOn > 0.5 ? 1.0 - 0.17 * (1.0 - sl) : 1.0), foam);",
    // the glitter on a soft shoulder to white, not cut off at it
    "  if (uLit > 0.5) { col += uSunCol * (1.0 - exp(-0.12 * glint(uSun, dir, c, n))) * step(0.0, uSun.z) * sl;",
    "    for (int i = 0; i < " + MAX_LAMPS + "; i++) { if (i >= uLampN) break;",
    "      vec3 L = uLamps[i] - at; col += uLampSea * (1.0 - exp(-240.0 * glint(normalize(L), dir, c, n) / dot(L, L))); } }",
    // the guns' flashes on the water, by day or night
    "  for (int i = 0; i < " + MAX_FLASHES + "; i++) { if (i >= uFlashN) break;",
    "    vec3 L = uFlashes[i].xyz - at; col += uFlashCol * 0.5 * (1.0 - exp(-40.0 * uFlashes[i].w * glint(normalize(L), dir, c, n) / dot(L, L))); }",
    "  col = mix(col, uSky, 1.0 - exp(-t / uHazeM));",
    // the water's depth, as the ship's (`onEye`), so that a crest hides what lies below it
    "  float m = max(dot(at - uEyeW, uF), 1e-4);",
    "  gl_FragDepth = uWaveN > 0 || uHersOn > 0.5 ? 0.5 + 0.5 * (uClipS.y + uClipS.x - 2.0 * uClipS.x * uClipS.y / m) / (uClipS.y - uClipS.x) : gl_FragCoord.z;",
    "  outColour = vec4(min(col, vec3(1.0)), 1.0); }",
  ].join("\n");

  // a lantern's glow (step 3, the pilot's): its flame's core and its halo, a point of `uSize`
  // pixels at its place, its light added to what is behind it and hidden by what is nearer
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

  // her captain's rooms (package 135, the trial's step 4; `client/rooms.js`): each corner with the
  // day and the lamp that reach it (`aOut`, where her other faces have the way they are seen from);
  // the sun's own light by the map of her shadows, in which the windows' bars stand. `uDay`: how
  // bright the day within them is for the sky's light without, as an eye used to the room has it
  var ROOM_VS = [
    "#version 300 es",
    "in vec3 aPos; in vec4 aCol; in vec3 aOut; in vec3 aNrm;",
    COMMON,
    "out vec3 vCol; out vec3 vLit; out vec3 vNrm; out vec3 vW; out float vBack;",
    "void main() { vW = world(aPos, 0.0); gl_Position = place(aPos, 0.0, 0.0); vCol = aCol.rgb; vBack = 1.0 - aCol.a; vLit = aOut; vNrm = turned(heelP(aNrm, 0.0)); }",
  ].join("\n");
  var ROOM_FS = [
    "#version 300 es",
    "precision highp float;",
    "in vec3 vCol; in vec3 vLit; in vec3 vNrm; in vec3 vW; in float vBack; out vec4 outColour;",
    "uniform vec3 uSun; uniform vec3 uAmb; uniform vec3 uSunCol; uniform vec3 uRoomLamp; uniform float uDay;",
    "uniform vec3 uToViewer; uniform float uOrbit; uniform vec3 uEyeW; uniform vec3 uEdge;",
    SHADOWED,
    SKYLIT,
    HEARTH,
    "void main() { vec3 n = normalize(vNrm); float s = max(dot(n, uSun), 0.0); ",
    // the lining of her side (`vBack`) is seen from behind only by a crack in her side, a hair's
    // breadth, where a port is cut from it: it is as dark as she is there, and no light shows through
    "  if (vBack > 0.5 && dot(n, uOrbit > 0.5 ? normalize(uEyeW - vW) : uToViewer) < -0.2) { outColour = vec4(0.02, 0.018, 0.016, 1.0); return; }",
    // close under the deck over, the sun's map is read a little lower: it would leak through a plank
    "  if (s > 0.0) s *= sunlit(vW - vec3(0.0, 0.0, 0.1 * clamp(-4.0 * vLit.z, 0.0, 1.0)), n);",
    "  vec3 day = uAmb * vec3(1.05, 1.0, 0.91) * uDay * vLit.x; vec3 lamps = uRoomLamp * vLit.y; float sun = 1.2;",
    // where the space is open to her deck (`uEdge`: that line's x, which way the space lies from it,
    // and over how many metres) it is lit at the line as her deck is, and from there inward by degrees
    // as it was reckoned
    "  float in_ = uEdge.z > 0.0 ? smoothstep(0.0, uEdge.z, uEdge.y * (vW.x - uEdge.x)) : 1.0;",
    "  if (in_ < 1.0) { day = mix(uAmb * skyLight(vW, n, false), day, in_); lamps = mix(uHearthCol * hearthLight(vW, n), lamps, in_); sun = mix(1.0, sun, in_); }",
    "  vec3 rgb = vCol * (day + uSunCol * s * sun + lamps);",
    "  rgb = mix(rgb, mix(vec3(0.74, 0.7, 0.6), vec3(1.0, 0.9, 0.66), clamp(uRoomLamp.r, 0.0, 1.0)), max(vLit.z, 0.0));",
    "  outColour = vec4(min(rgb, vec3(1.0)), 1.0); }",
  ].join("\n");
  // the glass of their windows, seen from without and from within: it gives back the sky, or the
  // sea, as it is looked along, and the sun and the lamp as points; and what is behind it shows
  // through, darker for the glass. Where no eye sees in (`uShut`) it is closed: as dark as a room is
  // from without by day, and by night the colour of the lamp when she shows lights (`uGlow`)
  var GLASS_FS = [
    "#version 300 es",
    "precision highp float;",
    "in vec3 vCol; in vec3 vLit; in vec3 vNrm; in vec3 vW; out vec4 outColour;",
    "uniform vec3 uEyeW; uniform vec3 uToViewer; uniform float uOrbit; uniform vec3 uGlassSky; uniform vec3 uGlassSea; uniform vec3 uSun; uniform vec3 uSunCol;",
    "uniform float uShut; uniform vec3 uGlow; uniform vec3 uRoomLamp; uniform vec3 uLampAt; uniform float uWithin;",
    "void main() { if (vLit.x > 0.5 && uShut < 0.5) discard;",
    "  vec3 n = normalize(vNrm); vec3 v = uOrbit > 0.5 ? normalize(uEyeW - vW) : uToViewer; if (dot(n, v) < 0.0) n = -n;",
    "  vec3 r = reflect(-v, n); float f = 1.0 - max(dot(n, v), 0.0); f = 0.04 + 0.96 * f * f * f * f * f;",
    "  vec3 back = mix(uGlassSea, uGlassSky, smoothstep(-0.08, 0.12, r.z));",
    "  if (uWithin > 0.5) { vec3 l = normalize(uLampAt - vW); float k = pow(max(dot(r, l), 0.0), 900.0) * min(uRoomLamp.r, 1.0);",
    "    outColour = vec4(uRoomLamp * k * 0.8, 0.05 + k * 0.5); return; }",
    "  vec3 glint = uSunCol * pow(max(dot(r, uSun), 0.0), 700.0);",
    "  float a = uShut > 0.5 ? 1.0 : 0.3 + 0.7 * f; vec3 dark = uShut > 0.5 ? vCol * vec3(0.045, 0.043, 0.042) + uGlow * (1.0 - vLit.x) : vec3(0.0);",
    "  outColour = vec4(min(dark + back * (vLit.x > 0.5 ? 0.0 : 0.1 + 0.75 * f) + glint * 0.8, vec3(1.0)), a); }",
  ].join("\n");

  // the smoke's puffs (step 4, the pilot's): each a quad facing the eye, `aC` its corner, at
  // `aCentre` (her own axes as upright: the smoke is in the air), `aSize` metres in radius,
  // `aAlpha` its opacity at its middle and `aSeed` its lumps; lit as a ball of smoke by the sun,
  // the sky, her lanterns and the guns' flashes, taking her shadow, hazed as the ship is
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

  // the sun's map: her faces' depths as the sun sees them
  var SHADOW_VS = [
    "#version 300 es",
    "in vec3 aPos; in vec4 aFlags; in float aHow;",
    COMMON,
    "uniform vec4 uSh0; uniform vec4 uSh1; uniform vec4 uSh2; uniform float uNoCloth; out float vH; out float vSea;",
    "void main() { vec3 q = world(aPos, aFlags.x); vH = q.z; vSea = aFlags.y;",
    "  gl_Position = vec4(dot(uSh0.xyz, q) + uSh0.w, dot(uSh1.xyz, q) + uSh1.w, dot(uSh2.xyz, q) + uSh2.w, 1.0) * 2.0 - 1.0;",
    // the sky's maps leave her cloth out: a sail lets the sky's light through, and swings
    "  if (uNoCloth > 0.5 && aHow > " + (CLOTH - 0.5).toFixed(1) + ") gl_Position = vec4(2.0, 2.0, 2.0, 1.0); }",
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
          // each piece's dash, and where it starts along its outline (step 1's segment)
          var dash = st.dash || [0, 0], along = 0;
          for (var e = 0; e < g.ab.length; e++) {
            var e0 = g.ab[e], e1 = g.ab[(e + 1) % g.ab.length];
            splitAtCells(e0, e1, da, db, nx, ny).forEach(function (s) {
              segs.push({ i: s.i, j: s.j, a: s.a, b: s.b, col: sc, width: st.width, layer: layer + FLAG_LAYER / 2, num: g.num, clear: see, dash: dash, along: along + Math.hypot(s.a[0] - e0[0], s.a[1] - e0[1]) });
            });
            along += Math.hypot(e1[0] - e0[0], e1[1] - e0[1]);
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

  // The flags' outlines (the see-through ones, or the rest) as step 1's segments, a row a piece
  // (`SEG_LAYOUT`, drawn as one instance of six corners: step 5's rewrite of the pilot's six
  // vertices), all but their ends set once: each piece's flag, and each end's cell's first
  // particle and where it lies in the cell
  function laidStroke(flags, see) {
    var n = 0;
    flags.forEach(function (F) {
      F.segs.forEach(function (sg) {
        if (sg.clear === see) n++;
      });
    });
    var a = new Float32Array(n * SEG_FLOATS), ref = new Int32Array(3 * n), at = new Float32Array(4 * n), g = 0;
    flags.forEach(function (F, fi) {
      F.segs.forEach(function (sg) {
        if (sg.clear !== see) return;
        a.set([0, 0, 0, 0, 0, 0, sg.width, sg.col[0], sg.col[1], sg.col[2], sg.col[3], 0, 0, 0, 0, 0, 0, sg.layer, sg.num, sg.dash[0], sg.dash[1], sg.along], g * SEG_FLOATS);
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
        var F = T.flags[G.ref[3 * g]], S = live[G.ref[3 * g]], o0 = g * SEG_FLOATS;
        onCloth(S.x, F.nx, G.ref[3 * g + 1], G.at[4 * g], G.at[4 * g + 1], G.a, o0);
        onCloth(S.x, F.nx, G.ref[3 * g + 2], G.at[4 * g + 2], G.at[4 * g + 3], G.a, o0 + 3);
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

  var contexts = 0; // each context made a number of its own, so that a mesh knows a new one

  /** A context on `canvas` with its programs, kept on the canvas; null where WebGL2 is not given
   *  or the context is lost. A lost context is let go (the browser may give it back only where
   *  its loss is refused, `preventDefault`) and made anew once it is back: every program and every
   *  mesh's vertices on the card again. A view that fails to start (a program this browser's
   *  card will not compile or link) is null too, from then on: its reason is kept on the canvas
   *  (`failed`) and told on the console, never thrown into the page (the page reader's nudge
   *  279), so that the page draws her as before and says why. */
  function contextOf(canvas, opts) {
    var c = canvas.__shipgl;
    if (c && !c.lost) return c;
    if (canvas.__shipglFailed) return null;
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
    try {
      c = programsOn(gl);
    } catch (e) {
      canvas.__shipglFailed = String((e && e.message) || e) || "a program did not compile";
      if (root.console) root.console.error("The new view of the ship failed to start: " + canvas.__shipglFailed);
      return null;
    }
    canvas.__shipgl = c;
    return c;
  }

  /** The view's programs, buffers and vertex arrays made on `gl`: a context's whole start. */
  function programsOn(gl) {
    var c = { gl: gl, serial: ++contexts, drawn: 0 };
    c.fill = compile(gl, FILL_VS, FS);
    c.stroke = compile(gl, STROKE_VS, FS);
    c.rod = compile(gl, ROD_VS, FS.replace("#version 300 es", "#version 300 es\n#define ROD"));
    c.rope = compile(gl, ROPE_VS, FS.replace("#version 300 es", "#version 300 es\n#define ROD"));
    c.sea = compile(gl, SEA_VS, SEA_FS);
    c.lamp = compile(gl, LAMP_VS, LAMP_FS);
    c.orbitSea = compile(gl, ORBIT_SEA_VS, ORBIT_SEA_FS);
    c.smoke = compile(gl, SMOKE_VS, SMOKE_FS);
    c.road = compile(gl, ROAD_VS, ROAD_FS);
    c.side = compile(gl, SIDE_VS, SIDE_FS);
    // the sun's map: its program drawn from her faces' vertex arrays, and a map of one texel for
    // the shaders while there is none
    c.shadowProg = compile(gl, SHADOW_VS, SHADOW_FS, { aPos: gl.getAttribLocation(c.fill, "aPos"), aFlags: gl.getAttribLocation(c.fill, "aFlags"), aHow: gl.getAttribLocation(c.fill, "aHow") });
    c.noShadow = depthTexture(gl, 1);
    // the spars as the sun sees them: quads in the faces' layout, laid anew for each sun
    c.rodShadow = bind(c, c.fill, FILL_LAYOUT, null, false);
    // a stroke's six corners, and the sea's quad
    c.corners = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, c.corners);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(CORNERS), gl.STATIC_DRAW);
    // her flags as cloth (step 5, the pilot's): their fills, outlines and outlines drawn through,
    // sent anew each frame
    c.clothParts = [bind(c, c.fill, FILL_LAYOUT, null, false), bind(c, c.stroke, SEG_LAYOUT, null, true), bind(c, c.stroke, SEG_LAYOUT, null, true)];
    var quad = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1]), gl.STATIC_DRAW);
    c.seaVao = gl.createVertexArray();
    gl.bindVertexArray(c.seaVao);
    var loc = gl.getAttribLocation(c.sea, "aC");
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 8, 0);
    // the orbit's sea over the same quad, and the lanterns' glows, a point each
    // the water's maps (`waterPass`), where the card can draw into a map of heights
    c.heights = !!(gl.getExtension("EXT_color_buffer_float") || gl.getExtension("EXT_color_buffer_half_float"));
    c.sideVao = gl.createVertexArray();
    gl.bindVertexArray(c.sideVao);
    var sloc = gl.getAttribLocation(c.side, "aC");
    gl.enableVertexAttribArray(sloc);
    gl.vertexAttribPointer(sloc, 2, gl.FLOAT, false, 8, 0);
    c.orbitSeaVao = gl.createVertexArray();
    gl.bindVertexArray(c.orbitSeaVao);
    var oloc = gl.getAttribLocation(c.orbitSea, "aC");
    gl.enableVertexAttribArray(oloc);
    gl.vertexAttribPointer(oloc, 2, gl.FLOAT, false, 8, 0);
    // the smoke's puffs (step 4): the quad's corners for every puff, then each puff's own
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
    return c;
  }

  /** Why the view failed to start on `canvas` (the card's own words), or null: it started, or
   *  was never tried, or the browser gives no WebGL2. */
  function failed(canvas) {
    return (canvas && canvas.__shipglFailed) || null;
  }

  /** `canvas` ready for a picture that has nothing to do with the last one drawn on it: true, its
   *  programs kept and her flags' cloth forgotten (all else a drawing keeps is told apart by what it
   *  was made from), or false where its context is gone and another canvas is wanted. */
  function afresh(canvas) {
    var c = canvas && canvas.__shipgl;
    if (!c || c.lost || c.gl.isContextLost()) return false;
    c.cloths = null;
    c.clothsOf = null;
    return true;
  }

  /** Whether `canvas` holds all that was drawn on it: its context is there yet, and no drawing was
   *  refused for want of memory. Asked by writing a texel and reading it back, since nothing else
   *  tells within the task that drew: with the browser's graphics process gone, `isContextLost()` is
   *  still false, `getError()` still nothing and the event still to come, while every drawing does
   *  nothing and the canvas is read as empty (nudge 626). A context once lost stays so for the task:
   *  one that answers now was there for all that went before. */
  function whole(canvas) {
    var c = canvas && canvas.__shipgl;
    if (!c || c.lost || c.gl.isContextLost()) return false;
    var gl = c.gl, got = new Uint8Array(4), err;
    c.proof = ((c.proof || 0) % 255) + 1; // another each time
    gl.bindFramebuffer(gl.FRAMEBUFFER, target(c, "proofOf", 1, 1).fbo);
    gl.clearColor(c.proof / 255, 0, 0, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, got);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    for (var n = 0; n < 8 && (err = gl.getError()) !== gl.NO_ERROR; n++) {
      if (err === gl.OUT_OF_MEMORY || err === gl.CONTEXT_LOST_WEBGL) return false;
    }
    return got[0] === c.proof && got[3] === 255;
  }

  /** What is drawn on `canvas`, read from its own context: {width, height, data}, four bytes a pixel
   *  from the top row down, as a 2D canvas's are, each pixel the mean of `by` each way, rounded down
   *  as the browser's own scaling is. For a drawing read to be told of, and never through `drawImage`:
   *  a browser may give that the first copy it made of this canvas over and over within a task,
   *  whatever is drawn after it (nudge 626: on a machine whose browser had drawn nothing before, six
   *  drawings were read as one). */
  function pixelsOf(canvas, by) {
    var c = canvas.__shipgl, gl = c.gl, W = gl.drawingBufferWidth, H = gl.drawingBufferHeight;
    var n = W * H * 4, all = c.pixels && c.pixels.length === n ? c.pixels : (c.pixels = new Uint8Array(n));
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, all);
    var w = Math.floor(W / by), h = Math.floor(H / by), wide = 4 * w, many = by * by;
    var out = new Uint8ClampedArray(wide * h), row = new Uint32Array(wide);
    for (var y = 0; y < h; y++) {
      row.fill(0);
      for (var v = 0; v < by; v++) {
        var at = 4 * (H - 1 - y * by - v) * W;
        for (var i = 0; i < wide; i += 4) {
          for (var u = 0; u < by; u++, at += 4) {
            row[i] += all[at];
            row[i + 1] += all[at + 1];
            row[i + 2] += all[at + 2];
            row[i + 3] += all[at + 3];
          }
        }
      }
      for (var j = 0, to = y * wide; j < wide; j++, to++) out[to] = Math.floor(row[j] / many);
    }
    return { width: w, height: h, data: out };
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
      rope: part.ropes ? bind(c, c.rope, ROD_LAYOUT, part.ropes, true) : null,
      rodList: part.rodList,
    };
    on.list = [on.fill, on.stroke, on.clear, on.rod].concat(on.rope || []);
    part.__on = on;
    return on;
  }

  /** Draw her parts (`uploaded`, each with her heel) at `view.facing`: in the fixed view, the view
   *  box `view.box` fitted to the target's pixels as SVG fits it ("xMidYMid meet"); in the orbit
   *  (`view.orbit`, `orbitOf`), in perspective from its eye, as the pilot drew it (step 3).
   *  `view.mode` 0 the look, 1 the figures' numbers, 2 the depth (the last two with no blending,
   *  no strokes drawn through, no sea, no glows and no round spars). A stroke's width is the
   *  stylesheet's in CSS pixels, `view.pxRatio` buffer pixels each. Under her, the sea
   *  (`view.sea`): in the fixed view its band across the whole panel, in the orbit the sea and the
   *  sky to the horizon. With the light, her lanterns (`view.light.lamps`) light her faces and the
   *  water and glow, and the guns' flashes (`view.flashes`, step 4) light her and the water and
   *  glow; the air's haze (`view.haze`) takes what lies beyond her middle. Her solid parts first,
   *  then her strokes drawn through over them and the smoke's puffs (`view.smoke`, step 4), read
   *  against the depth but not written to it, then the glows. `view.fbo`: a framebuffer of
   *  `view.size` to draw into in the canvas's stead. */
  function draw(c, parts, view) {
    var gl = c.gl, facing = view.facing, box = view.box, span = view.span, heel = view.heel || 0;
    var W = view.fbo ? view.size[0] : gl.drawingBufferWidth, H = view.fbo ? view.size[1] : gl.drawingBufferHeight;
    var sh = view.mode ? null : view.shadow, cl = view.cloth, clothUp = false;
    gl.activeTexture(gl.TEXTURE0 + SHADOW_UNIT);
    gl.bindTexture(gl.TEXTURE_2D, null);
    gl.activeTexture(gl.TEXTURE0);
    // the glass of her windows shades nothing, and her rooms only what is in them
    var rooms = view.rooms || [], isRoom = function (p) { return rooms.some(function (r) { return r.on === p; }); };
    var solids = parts.filter(function (p) { return p !== view.panes; });
    if (sh) clothUp = shadowPass(c, solids, view);
    var sky6 = view.opened && view.light && !view.mode ? skyPass(c, solids.filter(function (p) { return !isRoom(p); }), view) : null;
    var water = view.water && view.orbit && view.sea && !view.mode ? waterPass(c, view.water) : null;
    [[NEAR_UNIT, "near"], [FAR_UNIT, "far"]].forEach(function (q) {
      gl.activeTexture(gl.TEXTURE0 + q[0]);
      gl.bindTexture(gl.TEXTURE_2D, water ? water[q[1]].tex : null);
    });
    gl.activeTexture(gl.TEXTURE0 + SKY_UNIT);
    gl.bindTexture(gl.TEXTURE_2D, sky6 ? c.skyTex : c.noShadow);
    gl.activeTexture(gl.TEXTURE0 + SHADOW_UNIT);
    gl.bindTexture(gl.TEXTURE_2D, sh ? c.shadowTex : c.noShadow);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindFramebuffer(gl.FRAMEBUFFER, view.fbo || null);
    gl.viewport(0, 0, W, H);
    // the orbit draws its own sky, the sky's colour behind all; else nothing behind the ship
    var sky = view.orbit && view.sea && !view.mode ? view.sea.sky : null;
    gl.clearColor(sky ? sky[0] : 0, sky ? sky[1] : 0, sky ? sky[2] : 0, sky ? 1 : 0);
    gl.clearDepth(1);
    gl.depthMask(true);
    // a drawing of a part of the frame alone (`opts.only`), the same pixels there as in the whole
    if (view.only && !view.fbo) {
      gl.enable(gl.SCISSOR_TEST);
      gl.scissor(view.only[0], H - view.only[3], view.only[2] - view.only[0], view.only[3] - view.only[1]);
    }
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.disable(gl.CULL_FACE);
    var k = Math.min(W / box[2], H / box[3]);
    var ox = (W - box[2] * k) / 2, oy = (H - box[3] * k) / 2;
    // the view's x and height (metres) to normalised device coordinates
    var ndc = [(2 * k) / W, (2 * (ox - box[0] * k)) / W - 1, (2 * k) / H, 1 - (2 * (oy - box[1] * k)) / H];
    var right = [Math.sin(facing), -Math.cos(facing), 0], toShip = [-Math.cos(facing), -Math.sin(facing), 0];
    var toViewer = [Math.cos(facing), Math.sin(facing), 0], up = [0, 0, 1], from = [0, 0, 0];
    var o = view.orbit;
    var L = view.mode ? null : view.light;
    var hc = Math.cos(heel), hs = Math.sin(heel);
    var lampsLit = L ? L.lamps.slice(0, MAX_LAMPS) : [];
    var lampsAt = [].concat.apply([], lampsLit.map(function (q) { return heeled(q, hc, hs, 0); }));
    var flashes = view.mode ? [] : view.flashes || [];
    // the strongest MAX_FLASHES light the faces and the sea, a rocket's none; every one glows
    // (step 4, the pilot's)
    var flashAt = [].concat.apply([], flashes.filter(function (f) { return !f.glowOnly; }).slice(0, MAX_FLASHES).map(function (f) { return [f.at[0], f.at[1], f.at[2], f.strength]; }));
    if (o) {
      // the orbit's lens: a metre across the view at the eye's distance from her middle
      var fy = 1 / Math.tan(o.fov / 2), fx = (fy * H) / W;
      ndc = [fx / o.dist, 0, fy / o.dist, 0];
      right = o.R;
      toShip = o.F;
      toViewer = scale3(o.F, -1);
      up = o.U;
      from = o.at;
    }
    // `ship`: a ship in sight (step 6, the pilot's), drawn by her own heel, turn and place, and
    // lit by neither her lanterns nor her guns' flashes; none for her own
    function uniforms(prog, ship) {
      gl.useProgram(prog);
      gl.uniform3fv(gl.getUniformLocation(prog, "uRight"), right);
      gl.uniform3fv(gl.getUniformLocation(prog, "uToShip"), toShip);
      gl.uniform3fv(gl.getUniformLocation(prog, "uToViewer"), toViewer);
      gl.uniform3fv(gl.getUniformLocation(prog, "uUp"), up);
      gl.uniform3fv(gl.getUniformLocation(prog, "uFrom"), from);
      gl.uniform1f(gl.getUniformLocation(prog, "uOrbit"), o ? 1 : 0);
      gl.uniform1f(gl.getUniformLocation(prog, "uInside"), o && o.deck && !ship ? 1 : 0);
      // from her deck her spars are as thick as they are, and everywhere on a ship drawn with her
      // standing rigging
      gl.uniform1f(gl.getUniformLocation(prog, "uThick"), (o && o.deck) || (ship ? ship.standing : view.standing) ? 1 : 0);
      gl.uniform2f(gl.getUniformLocation(prog, "uClip"), o ? o.clip[0] : 0, o ? o.clip[1] : 1);
      gl.uniform3fv(gl.getUniformLocation(prog, "uEyeW"), o ? o.eye : [0, 0, 0]);
      if (ship) {
        gl.uniform2f(gl.getUniformLocation(prog, "uHeel"), Math.cos(ship.heel || 0), Math.sin(ship.heel || 0));
        gl.uniform2f(gl.getUniformLocation(prog, "uTurn"), Math.cos(ship.turn || 0), Math.sin(ship.turn || 0));
        gl.uniform3f(gl.getUniformLocation(prog, "uAt"), ship.at[0], ship.at[1], ship.at[2] || 0);
      } else {
        gl.uniform2f(gl.getUniformLocation(prog, "uHeel"), hc, hs);
        // her own turn and place: none, her heave when the seaway serves it (step 8)
        gl.uniform2f(gl.getUniformLocation(prog, "uTurn"), 1, 0);
        gl.uniform3f(gl.getUniformLocation(prog, "uAt"), 0, 0, view.heave || 0);
      }
      // none afloat of itself but her own figures' (`pass`): a lamp's place is laid as upright
      gl.uniform4f(gl.getUniformLocation(prog, "uAfloat"), 0, 0, 0, 0);
      // the orbit's eye, or the scene's in the fixed view with the ships in sight (step 6)
      gl.uniform1f(gl.getUniformLocation(prog, "uEye"), o ? o.dist : view.eye || 0);
      gl.uniform1f(gl.getUniformLocation(prog, "uCurve"), view.curve || 0);
      gl.uniform4f(gl.getUniformLocation(prog, "uNdc"), ndc[0], ndc[1], -ndc[2], ndc[3]);
      gl.uniform2f(gl.getUniformLocation(prog, "uDepth"), span[0], span[1]);
      gl.uniform1f(gl.getUniformLocation(prog, "uLayer"), (2 * LAYER_M) / (span[1] - span[0]));
      gl.uniform2f(gl.getUniformLocation(prog, "uPx"), W / 2, H / 2);
      gl.uniform1f(gl.getUniformLocation(prog, "uPxRatio"), view.pxRatio || 1);
      // a dash's pixels a metre: the view box's scale, and in the orbit at her middle
      gl.uniform1f(gl.getUniformLocation(prog, "uPxPerM"), (ndc[0] * W) / 2);
      gl.uniform1i(gl.getUniformLocation(prog, "uMode"), view.mode || 0);
      gl.uniform1f(gl.getUniformLocation(prog, "uHazeM"), view.haze && !view.mode ? view.haze.metres : 0);
      if (view.haze) gl.uniform3fv(gl.getUniformLocation(prog, "uHaze"), view.haze.colour);
      gl.uniform1f(gl.getUniformLocation(prog, "uLight"), L ? 1 : 0);
      if (L) {
        gl.uniform3fv(gl.getUniformLocation(prog, "uSun"), L.sun);
        gl.uniform3fv(gl.getUniformLocation(prog, "uAmb"), L.amb);
        gl.uniform3fv(gl.getUniformLocation(prog, "uSunCol"), L.sunCol);
        gl.uniform3fv(gl.getUniformLocation(prog, "uLines"), L.lines);
        // her lanterns light her faces
        gl.uniform1i(gl.getUniformLocation(prog, "uLampN"), ship ? 0 : lampsLit.length);
        if (lampsLit.length) {
          gl.uniform3fv(gl.getUniformLocation(prog, "uLamps"), lampsAt);
          gl.uniform3fv(gl.getUniformLocation(prog, "uLampCol"), scale3(LAMP_COLOUR, LAMP_K * L.night));
        }
      }
      shadowUniforms(gl, prog, sh);
      skyUniforms(gl, prog, ship ? null : sky6, L, view);
      // her wet side, where the water about her is drawn
      var wt = ship || view.mode ? null : view.water;
      gl.uniform4f(gl.getUniformLocation(prog, "uWet"), wt ? wt.wet : 0, wt ? wt.bow : 0, wt ? wt.wave : 0, wt ? wt.lean : 0);
      if (wt) {
        gl.uniform4f(gl.getUniformLocation(prog, "uWetAt"), wt.line.fore, 0, ((view.hull && view.hull.deck_height_m) || 1.5) - 0.3 + (view.heave || 0), 0);
        gl.uniform3fv(gl.getUniformLocation(prog, "uWetSky"), view.sky);
      }
      // the guns' flashes light her, as her lanterns do, by day or night (step 4)
      // and the lamps and the fire of her rooms that are open to her deck
      gl.uniform1i(gl.getUniformLocation(prog, "uHearthN"), ship || !hearth ? 0 : hearth.at.length / 4);
      if (hearth && !ship) {
        gl.uniform4fv(gl.getUniformLocation(prog, "uHearth"), hearth.at);
        gl.uniform3fv(gl.getUniformLocation(prog, "uHearthCol"), ROOM_LAMP);
        gl.uniform4fv(gl.getUniformLocation(prog, "uOver"), hearth.over);
        gl.uniform2f(gl.getUniformLocation(prog, "uReach"), hearth.reach[0], hearth.reach[1]);
      }
      gl.uniform1i(gl.getUniformLocation(prog, "uFlashN"), ship ? 0 : flashAt.length / 4);
      if (flashAt.length) {
        gl.uniform4fv(gl.getUniformLocation(prog, "uFlashes"), flashAt);
        gl.uniform3fv(gl.getUniformLocation(prog, "uFlashCol"), FLASH_COLOUR);
      }
    }
    // the day in her captain's rooms, and their lamp, lit by night; seen from without where she
    // shows lights, a ship that shows none having her deadlights shipped (judgement)
    var night = L ? smooth(0.45, 0.8, L.night) : 0;
    var roomLamp = L && (view.inboard || view.shows) ? scale3(ROOM_LAMP, night) : [0, 0, 0];
    /** The lamps of a space of hers as they burn now, by day and by night as it has them. */
    function lampsOf(r) {
      if (r.space.id === "cabin") return roomLamp;
      var by = r.space.lit, aboard = view.aboard || view.shows;
      return L ? scale3(ROOM_LAMP, by[0] * (1 - night) + (aboard ? by[1] * night : 0)) : [0, 0, 0];
    }
    var hearth = L && !view.mode ? hearthOf() : null;
    /** What `HEARTH` is given: the lamps of every space open to her deck, as they burn now. */
    function hearthOf() {
      var at = [], over = [0, 0, 0, 1, 0, 0, 0, 1], reach = [Infinity, -Infinity];
      rooms.forEach(function (r) {
        var e = r.space.edge && r.space.edge(), level = lampsOf(r)[0] / ROOM_LAMP[0];
        if (!e || level <= 0) return;
        r.spill.forEach(function (l) {
          var p = heeled(l, hc, hs, 0);
          reach = [Math.min(reach[0], p[0] - HEARTH_REACH_M), Math.max(reach[1], p[0] + HEARTH_REACH_M)];
          if (at.length < 4 * MAX_HEARTHS) at.push(p[0], p[1], p[2] + (view.heave || 0), l[3] * level);
        });
        // how high over the underside of the deck over it, as drawn: that deck's rise is `over[1]`
        [-e.over[1], hs, hc, -hc * (view.heave || 0) - e.over[0]].forEach(function (v, k) { over[(e.x > 0 ? 0 : 4) + k] = v; });
      });
      return at.length ? { at: at, over: over, reach: reach } : null;
    }
    function roomUniforms(prog, r) {
      uniforms(prog);
      var edge = r.space.edge && r.space.edge();
      gl.uniform3f(gl.getUniformLocation(prog, "uEdge"), edge ? edge.x : 0, edge ? edge.way : 1, edge ? edge.wide : 0);
      if (r.space.closed) gl.uniform3f(gl.getUniformLocation(prog, "uSunCol"), 0, 0, 0); // no sun comes in
      if (!L) {
        gl.uniform3f(gl.getUniformLocation(prog, "uAmb"), 1, 1, 1);
        gl.uniform3f(gl.getUniformLocation(prog, "uSunCol"), 0, 0, 0);
      }
      gl.uniform3fv(gl.getUniformLocation(prog, "uRoomLamp"), lampsOf(r));
      gl.uniform1f(gl.getUniformLocation(prog, "uDay"), L ? ROOM_DAY * (r.space.day || 1) : 1);
    }
    function drawn(b) {
      if (!b || !b.count) return;
      gl.bindVertexArray(b.vao);
      if (b.instanced) gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, b.count);
      else gl.drawArrays(gl.TRIANGLES, 0, b.count);
    }
    // her parts, then (in the look alone: the figures' numbers and depths are hers) each ship in
    // sight's by her own uniforms (step 6)
    function pass(which, name) {
      var prog = null;
      function by(p) {
        if (p === prog) return;
        prog = p;
        uniforms(prog);
        if (view.afloat) gl.uniform4fv(gl.getUniformLocation(prog, "uAfloat"), view.afloat);
      }
      parts.forEach(function (p, k) {
        // the glass and the rooms have programs of their own in the look, and the glass no number
        if (p === view.panes || (!view.mode && isRoom(p)) || !p[which] || !p[which].count) return;
        if (k === 1 && view.noCloth) { // her sails are in the second of her parts (`partsOf`)
          by(roomed(c, name));
          gl.uniform4fv(gl.getUniformLocation(prog, "uNoCloth"), view.noCloth.slice(0, 4));
          gl.uniform2f(gl.getUniformLocation(prog, "uNoClothUp"), view.noCloth[4], view.noCloth[5]);
        } else by(c[name]);
        gl.uniform1f(gl.getUniformLocation(prog, "uNumShift"), (view.shifts && view.shifts[k]) || 0);
        // the sea wets her hull, the first of her parts, and what is set up to her side outboard (her
        // standing rigging, the third), and nothing that stands in her
        gl.uniform1f(gl.getUniformLocation(prog, "uWets"), !k || (k === 2 && view.standing) ? 1 : 0);
        drawn(p[which]);
      });
      prog = c[name];
      if (view.mode) return;
      (view.others || []).forEach(function (ship) {
        uniforms(prog, ship);
        gl.uniform1f(gl.getUniformLocation(prog, "uNumShift"), 0);
        ship.parts.forEach(function (p) {
          if (p !== ship.panes) drawn(p[which]);
        });
      });
    }
    gl.disable(gl.BLEND);
    if (o && view.sea && !view.mode) {
      // the orbit's sea, to the horizon, and its sky, under everything and written to no depth
      var os = c.orbitSea;
      gl.useProgram(os);
      gl.uniform3fv(gl.getUniformLocation(os, "uEyeW"), o.eye);
      gl.uniform3fv(gl.getUniformLocation(os, "uF"), o.F);
      gl.uniform3fv(gl.getUniformLocation(os, "uR"), o.R);
      gl.uniform3fv(gl.getUniformLocation(os, "uU"), o.U);
      gl.uniform2f(gl.getUniformLocation(os, "uTan"), (Math.tan(o.fov / 2) * W) / H, Math.tan(o.fov / 2));
      gl.uniform3fv(gl.getUniformLocation(os, "uSea"), view.sea.colour);
      gl.uniform3fv(gl.getUniformLocation(os, "uSky"), view.sea.sky);
      gl.uniform1f(gl.getUniformLocation(os, "uHazeM"), view.haze ? view.haze.metres : 1e9);
      gl.uniform1f(gl.getUniformLocation(os, "uLit"), L ? 1 : 0);
      gl.uniform1f(gl.getUniformLocation(os, "uSlope2"), view.sea.slope2);
      gl.uniform2f(gl.getUniformLocation(os, "uSunDisc"), Math.cos(SUN_RADIUS * 1.25), Math.cos(SUN_RADIUS * 0.75));
      if (L) {
        gl.uniform3fv(gl.getUniformLocation(os, "uSun"), L.sun);
        gl.uniform3fv(gl.getUniformLocation(os, "uSunCol"), L.sunCol);
      }
      shadowUniforms(gl, os, sh);
      // the seaway's waves (step 8), and the water's depth written for her waterline
      var wv = view.waves;
      // and what she raises and churns of it herself
      gl.uniform1f(gl.getUniformLocation(os, "uHersOn"), water ? 1 : 0);
      gl.uniform1i(gl.getUniformLocation(os, "uNear"), NEAR_UNIT);
      gl.uniform1i(gl.getUniformLocation(os, "uFar"), FAR_UNIT);
      gl.uniform2f(gl.getUniformLocation(os, "uClipS"), o.clip[0], o.clip[1]);
      gl.uniform1f(gl.getUniformLocation(os, "uPxAng"), (2 * Math.tan(o.fov / 2)) / H);
      if (water) {
        gl.uniform4fv(gl.getUniformLocation(os, "uNearBox"), water.near.box);
        gl.uniform4fv(gl.getUniformLocation(os, "uFarBox"), water.far.box);
        gl.uniform4f(gl.getUniformLocation(os, "uStill"), Math.cos(view.water.heading), Math.sin(view.water.heading), view.water.at[0] % 64, view.water.at[1] % 64);
      }
      gl.uniform1i(gl.getUniformLocation(os, "uWaveN"), wv ? wv.n : 0);
      if (wv) {
        gl.uniform4fv(gl.getUniformLocation(os, "uWave"), wv.w);
        gl.uniform1fv(gl.getUniformLocation(os, "uWavePh"), wv.ph);
        gl.uniform1f(gl.getUniformLocation(os, "uWaveHigh"), wv.high);
        gl.uniform1f(gl.getUniformLocation(os, "uFoam"), smooth(WHITECAP_MS, WHITECAP_FULL_MS, view.wind));
      }
      gl.uniform1i(gl.getUniformLocation(os, "uFlashN"), flashAt.length / 4);
      if (flashAt.length) {
        gl.uniform4fv(gl.getUniformLocation(os, "uFlashes"), flashAt);
        gl.uniform3fv(gl.getUniformLocation(os, "uFlashCol"), FLASH_COLOUR);
      }
      gl.uniform1i(gl.getUniformLocation(os, "uLampN"), lampsLit.length);
      if (lampsLit.length) {
        gl.uniform3fv(gl.getUniformLocation(os, "uLamps"), lampsAt);
        gl.uniform3fv(gl.getUniformLocation(os, "uLampSea"), scale3(LAMP_COLOUR, 0.45 * L.night));
      }
      gl.depthMask(false);
      gl.bindVertexArray(c.orbitSeaVao);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
    } else if (view.sea && !view.mode) {
      // the sea's band, under everything and written to no depth, from the water's edge across
      // the whole panel (nudge 194)
      gl.useProgram(c.sea);
      gl.uniform4f(gl.getUniformLocation(c.sea, "uRect"), -1, 1, ndc[3], -1);
      gl.uniform3fv(gl.getUniformLocation(c.sea, "uSea"), view.sea.colour);
      gl.uniform3fv(gl.getUniformLocation(c.sea, "uGlint"), view.sea.glint);
      gl.uniform3fv(gl.getUniformLocation(c.sea, "uHaze"), view.haze ? view.haze.colour : [0, 0, 0]);
      gl.uniform1f(gl.getUniformLocation(c.sea, "uHorizon"), view.haze ? 0.6 : 0);
      // each lantern's streak down the water, below it as the view sees it
      var hl = lampsLit.map(function (q) {
        var h = heeled(q, hc, hs, 0);
        var x = h[0] * Math.sin(facing) - h[1] * Math.cos(facing), d = -h[0] * Math.cos(facing) - h[1] * Math.sin(facing);
        var w = view.eye ? (d + view.eye) / view.eye : 1;
        return (x * ndc[0]) / w + ndc[1];
      });
      gl.uniform1i(gl.getUniformLocation(c.sea, "uLampN"), hl.length);
      if (hl.length) gl.uniform1fv(gl.getUniformLocation(c.sea, "uLampX"), hl);
      gl.uniform3fv(gl.getUniformLocation(c.sea, "uLampSea"), scale3(LAMP_COLOUR, L ? 0.45 * L.night : 0));
      gl.uniform1f(gl.getUniformLocation(c.sea, "uPxW"), W / 2);
      gl.depthMask(false);
      gl.bindVertexArray(c.seaVao);
      gl.drawArrays(gl.TRIANGLES, 0, 6);
    }
    gl.depthMask(true);
    pass("fill", "fill");
    if (rooms.length && !view.mode && later(c, "room", ROOM_VS, ROOM_FS)) {
      rooms.forEach(function (r) {
        roomUniforms(c.room, r);
        drawn(r.on.fill);
      });
    }
    pass("stroke", "stroke");
    if (sh || view.standing) pass("rod", "rod"); // the spars as round things, each over its own stroke
    // her flags as cloth (step 5, the pilot's): their fills sent to the card once a frame
    // (already, where the sun's map took them), their outlines as step 1's segments
    function clothPass(i, prog) {
      var part = c.clothParts[i], data = [cl.fill, cl.stroke, cl.clear][i];
      if (!data.n) return;
      uniforms(prog);
      gl.uniform1f(gl.getUniformLocation(prog, "uNumShift"), 0);
      gl.bindBuffer(gl.ARRAY_BUFFER, part.buf);
      if (i || !clothUp) gl.bufferData(gl.ARRAY_BUFFER, data.a.subarray(0, data.n), gl.DYNAMIC_DRAW);
      gl.bindVertexArray(part.vao);
      if (i) gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, data.n / SEG_FLOATS);
      else gl.drawArrays(gl.TRIANGLES, 0, data.n / FILL_FLOATS);
    }
    if (cl) {
      clothPass(0, c.fill);
      clothPass(1, c.stroke);
    }
    // a ship in sight's flags as cloth (step 6, the pilot's), each on her own
    function otherCloth(i, prog) {
      if (view.mode) return;
      (view.otherCloths || []).forEach(function (oc) {
        var part = c.clothParts[i], data = [oc.cl.fill, oc.cl.stroke, oc.cl.clear][i];
        if (!data.n) return;
        uniforms(prog, view.others[oc.ship]);
        gl.uniform1f(gl.getUniformLocation(prog, "uNumShift"), 0);
        gl.bindBuffer(gl.ARRAY_BUFFER, part.buf);
        gl.bufferData(gl.ARRAY_BUFFER, data.a.subarray(0, data.n), gl.DYNAMIC_DRAW);
        gl.bindVertexArray(part.vao);
        if (i) gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, data.n / SEG_FLOATS);
        else gl.drawArrays(gl.TRIANGLES, 0, data.n / FILL_FLOATS);
      });
    }
    otherCloth(0, c.fill);
    otherCloth(1, c.stroke);
    if (!view.mode && (view.panes || (view.others || []).some(function (s) { return s.panes; })) && later(c, "glass", ROOM_VS, GLASS_FS)) {
      // the glass of her captain's windows, and of any other frigate's, hers shut and dark
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      var glassOf = function (part, ship, open) {
        uniforms(c.glass, ship);
        gl.uniform3fv(gl.getUniformLocation(c.glass, "uGlassSky"), view.sky);
        gl.uniform3fv(gl.getUniformLocation(c.glass, "uGlassSea"), view.sea ? scale3(view.sea.colour, 0.8) : scale3(view.sky, 0.5));
        if (!L) gl.uniform3f(gl.getUniformLocation(c.glass, "uSunCol"), 0, 0, 0);
        gl.uniform1f(gl.getUniformLocation(c.glass, "uShut"), open ? 0 : 1);
        gl.uniform1f(gl.getUniformLocation(c.glass, "uWithin"), open && view.within ? 1 : 0);
        gl.uniform3fv(gl.getUniformLocation(c.glass, "uRoomLamp"), roomLamp);
        gl.uniform3fv(gl.getUniformLocation(c.glass, "uLampAt"), view.lampAt ? heeled(view.lampAt, hc, hs, 0) : [0, 0, 0]);
        gl.uniform3fv(gl.getUniformLocation(c.glass, "uGlow"), ship || !view.shows ? [0, 0, 0] : scale3(roomLamp, 0.42));
        gl.depthMask(!open);
        drawn(part.fill);
      };
      (view.others || []).forEach(function (s) { if (s.panes) glassOf(s.panes, s, false); });
      if (view.panes) glassOf(view.panes, null, view.cabin);
      gl.depthMask(true);
      gl.disable(gl.BLEND);
    }
    if (!view.mode) {
      // the strokes drawn through (the faint lines), left out of the passes
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      gl.depthMask(false);
      pass("rope", "rope");
      pass("clear", "stroke");
      if (cl) clothPass(2, c.stroke);
      otherCloth(2, c.stroke);
      if (view.smoke && view.smoke.n) {
        // the smoke's puffs (step 4), the farthest first, each over those behind it: read against
        // the depth, so that her sails and hull before a puff hide it, and written to none
        uniforms(c.smoke);
        gl.uniform3fv(gl.getUniformLocation(c.smoke, "uSmoke"), view.smoke.colour);
        gl.bindVertexArray(c.smokeVao);
        gl.bindBuffer(gl.ARRAY_BUFFER, c.smokeBuf);
        gl.bufferData(gl.ARRAY_BUFFER, view.smoke.data, gl.DYNAMIC_DRAW);
        gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, view.smoke.n);
      }
      rooms.forEach(function (r) {
        // the lamps' own glow in her rooms
        if (lampsOf(r)[0] < 0.05) return;
        uniforms(c.lamp);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uSizeM"), 0.9);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uCore"), 0.05);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uHalo"), 0.4);
        gl.uniform3fv(gl.getUniformLocation(c.lamp, "uLampCol"), LAMP_COLOUR);
        gl.blendFunc(gl.ONE, gl.ONE);
        gl.bindVertexArray(c.lampVao);
        gl.bindBuffer(gl.ARRAY_BUFFER, c.lampBuf);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([].concat.apply([], r.lamps.map(function (l) { return heeled(l, hc, hs, 0); }))), gl.DYNAMIC_DRAW);
        gl.drawArrays(gl.POINTS, 0, r.lamps.length);
      });
      if (L && L.lamps.length) {
        // her lanterns' glows, 8 + 40 x night pixels across with their core, over all, hidden
        // where a nearer face is
        var pr = view.pxRatio || 1, night = L.night;
        uniforms(c.lamp);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uSize"), (8 + 40 * night) * pr);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uSizeM"), 0);
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uCore"), 4 / (8 + 40 * night));
        gl.uniform1f(gl.getUniformLocation(c.lamp, "uHalo"), 0.15 + 0.6 * night);
        gl.uniform3fv(gl.getUniformLocation(c.lamp, "uLampCol"), LAMP_COLOUR);
        gl.blendFunc(gl.ONE, gl.ONE);
        gl.bindVertexArray(c.lampVao);
        gl.bindBuffer(gl.ARRAY_BUFFER, c.lampBuf);
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([].concat.apply([], L.lamps.map(function (q) { return heeled(q, hc, hs, 0); }))), gl.DYNAMIC_DRAW);
        gl.drawArrays(gl.POINTS, 0, L.lamps.length);
      }
      if (flashes.length) {
        // the flashes' glows (step 4): a core and a halo FLASH_GLOW times the flash across, over
        // all, hidden where a nearer face is
        uniforms(c.lamp);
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
    gl.disable(gl.SCISSOR_TEST);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }

  /** Her shadows: the sun's map drawn anew where `view.shadow.key` differs from the last drawn,
   *  her flags' cloth (`view.cloth`, step 5) casting its own: whether the cloth's fills were sent
   *  to the card for it, so that the frame's own pass need not send them again. */
  function shadowPass(c, parts, view) {
    var gl = c.gl, sh = view.shadow, heel = view.heel || 0, cl = view.cloth, sent = false;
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
    if (c.shadowKey === sh.key) return false;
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
    gl.uniform2f(gl.getUniformLocation(sp, "uTurn"), 1, 0);
    gl.uniform3f(gl.getUniformLocation(sp, "uAt"), 0, 0, view.heave || 0);
    gl.uniform4fv(gl.getUniformLocation(sp, "uAfloat"), view.afloat || [0, 0, 0, 0]);
    gl.uniform1f(gl.getUniformLocation(sp, "uCurve"), view.curve || 0);
    gl.uniform1f(gl.getUniformLocation(sp, "uNoCloth"), 0);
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
    // what follows is laid as upright for being heeled already, and not for floating of itself as her
    // boat does
    gl.uniform4f(gl.getUniformLocation(sp, "uAfloat"), 0, 0, 0, 0);
    if (rq.length) {
      // the spars: each a quad of its true width about its axis, turned to the sun
      gl.bindBuffer(gl.ARRAY_BUFFER, c.rodShadow.buf);
      gl.bufferData(gl.ARRAY_BUFFER, rq, gl.DYNAMIC_DRAW);
      gl.bindVertexArray(c.rodShadow.vao);
      gl.drawArrays(gl.TRIANGLES, 0, rq.length / FILL_FLOATS);
    }
    if (cl && cl.fill.n) {
      // her flags' cloth (step 5, the pilot's)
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

  /** The maps of her own shapes from the six quarters of the sky (SKY_FROM), side by side in one
   *  texture (`c.skyTex`, two across and three up), drawn in her own axes, so that her heel and her
   *  heave draw no new ones: anew only when her mesh is. {rows: [[x], [y], [depth]] for each}. */
  function skyPass(c, parts, view) {
    var gl = c.gl, W = SKY_TILE[0], H = SKY_TILE[1];
    if (!c.skyTex) {
      c.skyTex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, c.skyTex);
      gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, 2 * W, 3 * H);
      [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]].forEach(function (q) {
        gl.texParameteri(gl.TEXTURE_2D, q[0], q[1]);
      });
      c.skyFbo = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, c.skyFbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, c.skyTex, 0);
      gl.bindTexture(gl.TEXTURE_2D, null);
      c.skyKey = null;
    }
    if (c.skyKey === view.skyKey && c.skyRows) return c.skyRows;
    var rail = view.hull.profile.rail_m, high = Math.max.apply(null, rail.map(function (q) { return q[1]; }));
    var box = [[rail[0][0] - SKY_BOX[0], rail[rail.length - 1][0] + SKY_BOX[0]], [-view.hull.beam_m / 2 - SKY_BOX[1], view.hull.beam_m / 2 + SKY_BOX[1]], [-0.5, high + SKY_BOX[2]]];
    var all = SKY_FROM.map(function (q, i) {
      var d = q.slice(0, 3), lx = [1 - d[0] * d[0], -d[0] * d[1], -d[0] * d[2]], l = Math.sqrt(dot(lx, lx));
      lx = scale3(lx, 1 / l);
      var ly = cross(d, lx), lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
      for (var k = 0; k < 8; k++) {
        var p = [box[0][k & 1], box[1][(k >> 1) & 1], box[2][(k >> 2) & 1]], v = [dot(p, lx), dot(p, ly), dot(p, d)];
        for (var j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], v[j]); hi[j] = Math.max(hi[j], v[j]); }
      }
      var top = hi[2] + 60, deep = top - lo[2] + 1, wx = hi[0] - lo[0], wy = hi[1] - lo[1];
      // within its own tile: its place in the whole texture is the reader's
      return { d: d, tile: [i % 2, Math.floor(i / 2)], own: [[lx[0] / wx, lx[1] / wx, lx[2] / wx, -lo[0] / wx], [ly[0] / wy, ly[1] / wy, ly[2] / wy, -lo[1] / wy], [-d[0] / deep, -d[1] / deep, -d[2] / deep, top / deep]] };
    });
    var sp = c.shadowProg;
    gl.bindFramebuffer(gl.FRAMEBUFFER, c.skyFbo);
    gl.depthMask(true);
    gl.clearDepth(1);
    gl.viewport(0, 0, 2 * W, 3 * H);
    gl.clear(gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LESS);
    gl.disable(gl.BLEND);
    gl.disable(gl.CULL_FACE);
    gl.enable(gl.SCISSOR_TEST);
    gl.useProgram(sp);
    gl.uniform2f(gl.getUniformLocation(sp, "uHeel"), 1, 0);
    gl.uniform2f(gl.getUniformLocation(sp, "uTurn"), 1, 0);
    gl.uniform3f(gl.getUniformLocation(sp, "uAt"), 0, 0, 0);
    gl.uniform4f(gl.getUniformLocation(sp, "uAfloat"), 0, 0, 0, 0);
    gl.uniform1f(gl.getUniformLocation(sp, "uCurve"), 0);
    gl.uniform1f(gl.getUniformLocation(sp, "uNoCloth"), 1);
    var spars = [].concat.apply([], parts.slice(0, 2).map(function (p) { return p.rodList; }));
    all.forEach(function (q) {
      gl.viewport(q.tile[0] * W, q.tile[1] * H, W, H);
      gl.scissor(q.tile[0] * W, q.tile[1] * H, W, H);
      ["uSh0", "uSh1", "uSh2"].forEach(function (name, i) { gl.uniform4fv(gl.getUniformLocation(sp, name), q.own[i]); });
      parts.forEach(function (p) {
        if (!p.fill.count) return;
        gl.bindVertexArray(p.fill.vao);
        gl.drawArrays(gl.TRIANGLES, 0, p.fill.count);
      });
      var rq = rodQuads(spars, 0, q.d);
      if (rq.length) {
        gl.bindBuffer(gl.ARRAY_BUFFER, c.rodShadow.buf);
        gl.bufferData(gl.ARRAY_BUFFER, rq, gl.DYNAMIC_DRAW);
        gl.bindVertexArray(c.rodShadow.vao);
        gl.drawArrays(gl.TRIANGLES, 0, rq.length / FILL_FLOATS);
      }
    });
    gl.disable(gl.SCISSOR_TEST);
    gl.bindVertexArray(null);
    gl.depthFunc(gl.LEQUAL);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    c.skyKey = view.skyKey;
    c.skyDrawn = (c.skyDrawn || 0) + 1; // how often, for the tests
    c.skyRows = [0, 1, 2].map(function (r) {
      return [].concat.apply([], all.map(function (q) {
        var own = q.own[r], n = [2, 3, 1][r], at = r < 2 ? q.tile[r] : 0;
        return [own[0] / n, own[1] / n, own[2] / n, (own[3] + at) / n];
      }));
    });
    return c.skyRows;
  }

  /** The maps' uniforms for a program that reads them (`SKYLIT`), or none where `rows` is null. */
  function skyUniforms(gl, prog, rows, light, view) {
    gl.uniform1i(gl.getUniformLocation(prog, "uSkyMap"), SKY_UNIT);
    gl.uniform1f(gl.getUniformLocation(prog, "uSkyN"), rows ? 1 : 0);
    if (!rows) return;
    rows.forEach(function (r, i) { gl.uniform4fv(gl.getUniformLocation(prog, "uSky" + i), r); });
    var h = view.heel || 0, flat = Math.hypot(light.sun[0], light.sun[1]) || 1, day = 1 - light.night;
    gl.uniform3f(gl.getUniformLocation(prog, "uSkyHeel"), Math.cos(h), Math.sin(h), view.heave || 0);
    gl.uniform1fv(gl.getUniformLocation(prog, "uSkyW"), SKY_FROM.map(function (d) { return d[3]; }));
    gl.uniform4fv(gl.getUniformLocation(prog, "uSkyD"), [].concat.apply([], SKY_FROM.map(function (d) {
      return [d[0], d[1], d[2], 1 + (SKY_BRIGHT * day * (d[0] * light.sun[0] + d[1] * light.sun[1])) / flat];
    })));
  }

  /** The road (`Water.road`'s) as a strip for the water's maps: [x, y, astern, off, way, age, run]
   *  a corner, three abreast, ARM_MOST_M to each side of it all along (the card lays what is between
   *  two rows straight, and a strip that widened showed a crease at every row), and no farther in on
   *  the hollow of a turn than where its own spokes would cross. */
  function roadStrip(w) {
    var R = w.road, out = [], rows = R.map(function (p, i) {
      var a = R[Math.max(i - 1, 0)], b = R[Math.min(i + 1, R.length - 1)], tx = a[0] - b[0], ty = a[1] - b[1], l = Math.hypot(tx, ty) || 1;
      var n = [-ty / l, tx / l], wide = ARM_MOST_M;
      // how sharply the road bends here, over thirty metres of it: to starboard more than nought
      var c = R[Math.max(i - 3, 0)], d = R[Math.min(i + 3, R.length - 1)], m = [(c[0] + d[0]) / 2 - p[0], (c[1] + d[1]) / 2 - p[1]], half = Math.hypot(c[0] - d[0], c[1] - d[1]) / 2;
      var sag = m[0] * n[0] + m[1] * n[1], turn = Math.abs(sag) > 1e-3 ? (half * half) / (2 * Math.abs(sag)) : Infinity;
      return [-1, 0, 1].map(function (side) {
        var q = side * (side * sag > 0 ? Math.min(wide, 0.85 * turn) : wide);
        return [p[0] + n[0] * q, p[1] + n[1] * q, p[2], q, p[3], p[4], p[5]];
      });
    });
    for (var i = 0; i + 1 < rows.length; i++) {
      for (var k = 0; k < 2; k++) {
        var A = rows[i], B = rows[i + 1];
        [A[k], A[k + 1], B[k + 1], A[k], B[k + 1], B[k]].forEach(function (v) { out.push.apply(out, v); });
      }
    }
    return { data: new Float32Array(out), rows: rows };
  }

  /** The maps of the water about her (`w`, `Water.about`'s), drawn anew as she goes on: {near, far},
   *  each its texture and its box [x, y, 1 / length, 1 / breadth], or null where the card draws into
   *  no map of heights. */
  function waterPass(c, w) {
    var gl = c.gl;
    if (!c.heights) return null;
    if (c.water && c.water.key === w.key) return c.water;
    function map(px) {
      var t = gl.createTexture(), fbo = gl.createFramebuffer();
      gl.activeTexture(gl.TEXTURE0 + NEAR_UNIT);
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, px[0], px[1]);
      [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]].forEach(function (q) {
        gl.texParameteri(gl.TEXTURE_2D, q[0], q[1]);
      });
      gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
      return { tex: t, fbo: fbo, px: px };
    }
    if (!c.water) {
      c.water = { near: map(NEAR_PX), far: map(FAR_PX), roadBuf: gl.createBuffer(), roadVao: gl.createVertexArray() };
      gl.bindVertexArray(c.water.roadVao);
      gl.bindBuffer(gl.ARRAY_BUFFER, c.water.roadBuf);
      ["aXY", "aSQ", "aVA"].forEach(function (name, i) {
        var loc = gl.getAttribLocation(c.road, name);
        gl.enableVertexAttribArray(loc);
        gl.vertexAttribPointer(loc, i < 2 ? 2 : 3, gl.FLOAT, false, 28, 8 * i);
      });
    }
    var W = c.water, strip = roadStrip(w), line = w.line, lo = [Infinity, Infinity], hi = [-Infinity, -Infinity];
    strip.rows.forEach(function (row) {
      row.forEach(function (p) {
        for (var k = 0; k < 2; k++) { lo[k] = Math.min(lo[k], p[k]); hi[k] = Math.max(hi[k], p[k]); }
      });
    });
    W.key = w.key;
    W.near.box = [line.aft - NEAR_M[0], -line.half - NEAR_M[2], 1 / (line.fore - line.aft + NEAR_M[0] + NEAR_M[1]), 1 / (2 * (line.half + NEAR_M[2]))];
    W.far.box = [lo[0], lo[1], 1 / (hi[0] - lo[0]), 1 / (hi[1] - lo[1])];
    gl.bindBuffer(gl.ARRAY_BUFFER, W.roadBuf);
    gl.bufferData(gl.ARRAY_BUFFER, strip.data, gl.DYNAMIC_DRAW);
    gl.disable(gl.DEPTH_TEST);
    gl.disable(gl.CULL_FACE);
    gl.disable(gl.SCISSOR_TEST);
    gl.depthMask(false);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.ONE, gl.ONE);
    [W.near, W.far].forEach(function (m) {
      gl.bindFramebuffer(gl.FRAMEBUFFER, m.fbo);
      gl.viewport(0, 0, m.px[0], m.px[1]);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      [[c.road, W.roadVao, strip.data.length / 7], [c.side, c.sideVao, 6]].forEach(function (q) {
        gl.useProgram(q[0]);
        gl.uniform4fv(gl.getUniformLocation(q[0], "uBox"), m.box);
        gl.uniform4f(gl.getUniformLocation(q[0], "uHull"), line.fore, line.aft, line.half, w.lean);
        gl.uniform1f(gl.getUniformLocation(q[0], "uTexel"), 1 / (m.box[2] * m.px[0]));
        gl.uniform2f(gl.getUniformLocation(q[0], "uBow"), w.v > 1e-3 ? w.share : 0, w.most);
        // the road's last sixty metres, or half of what there is of it astern of her
        if (q[0] === c.road) {
          gl.uniform2f(gl.getUniformLocation(q[0], "uEnd"), w.end - Math.min(60, 0.5 * (w.end + line.aft)), w.end);
          gl.uniform1f(gl.getUniformLocation(q[0], "uWindMs"), w.wind);
        }
        if (q[0] === c.side) {
          gl.uniform4f(gl.getUniformLocation(q[0], "uHull"), line.fore, -line.aft, line.half, w.lean);
          gl.uniform1fv(gl.getUniformLocation(q[0], "uHb"), w.breadths);
          gl.uniform1f(gl.getUniformLocation(q[0], "uWayV"), w.v);
        }
        gl.bindVertexArray(q[1]);
        gl.drawArrays(gl.TRIANGLES, 0, q[2]);
      });
    });
    gl.bindVertexArray(null);
    gl.disable(gl.BLEND);
    gl.depthMask(true);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    return W;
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
   *  the azimuth that module gives too (`Sun.azimuth_deg`). The page draws the sun the game
   *  serves (`snap.sun`, step 3); this stays for the tests' days. */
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

  // -- her lanterns, and the orbit's eye (step 3, the pilot's) ------------------------------

  /** Her lanterns for the game's words of her lights (`which`: "stern lantern", "top lights" or
   *  "a lantern at her nets"), each a point in her own axes as upright, at the places of
   *  LANTERN_ABOVE_RAIL_M and the rest from her figures: at most SHIP_LAMPS. */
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

  /** Her rig as the night signals place their lights (step 4 reads it): each mast's foot, head,
   *  topmast head, gaff's peak and highest point, the foremost first; her stern lantern's place;
   *  and her half-breadth. Kept on the skeleton. */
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

  // The night signals (step 4, the pilot's; the owner's V-g21), drawn from the words of what is
  // shown or fired (`Entry.show`, `Entry.fire`, the private table's), on the game's clock from
  // the hoist's breaking out; judgement where the books give no times. In the words' order, one
  // after another: a gun every SIGNAL_GUN_S (QUICK_GUN_S quick, SLOW_GUN_S slow), "a minute
  // after" from the last gun before; a rocket ROCKET_GAP_S after what went before; a false fire
  // burning FALSE_FIRE_S; lanterns shown from where their words come until the signal is hauled
  // down; guns "at intervals" or "repeated" every INTERVAL_GUN_S, "every half hour" every
  // 1800 s. The game reads the guns alike and fires them (`world.signals.guns_of`): here the
  // guns set the moments of what follows them in the words, and are drawn as her rounds
  var SIGNAL_GUN_S = 5, QUICK_GUN_S = 2, SLOW_GUN_S = 15, INTERVAL_GUN_S = 120, ROCKET_GAP_S = 4;
  var FALSE_FIRE_S = 60;
  var NUMBER_WORDS = { a: 1, an: 1, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8 };
  var NW = "\\b(a|an|one|two|three|four|five|six|seven|eight)";
  var SIGNAL_PLACES = "(mizen peak|ensign staff|main topmast head|fore topmast head|mizen topmast head|masthead)";
  // how they are drawn (judgement, the books giving no figures): a signal's lanterns SIGNAL_GAP_M
  // apart, hung below their place, or, fore and aft with no place, at her mastheads and her
  // ensign staff; a rocket let go from her lee quarter, rising to ROCKET_ABOVE_M above her
  // highest masthead (far less than a signal rocket rose, so that its burst is seen within the
  // view about her, which frames her with little above her trucks) in ROCKET_RISE_S with
  // ROCKET_TRAIL sparks behind it, then bursting into ROCKET_STARS stars thrown at
  // ROCKET_STAR_MS and slowed by the air in ROCKET_STAR_DRAG_S, sinking as they fade to
  // ROCKET_STAR_SINK_MS (reached in about ROCKET_STAR_SINK_S), burning ROCKET_BURST_S (the
  // owner's V-g31: longer, and falling farther, than the 1.6 s and 5 m first drawn); a false fire
  // held FALSE_FIRE_OUT_M out beyond her quarter and FALSE_FIRE_UP_M above her rail, burning at
  // about FALSE_FIRE_K with a flicker, its smoke let go every FALSE_FIRE_SMOKE_S (those two, and
  // MAX_GLOWS, on step 3's line above)
  var SIGNAL_GAP_M = 1.5, ROCKET_ABOVE_M = 6, ROCKET_RISE_S = 2.5, ROCKET_TRAIL = 4, ROCKET_STARS = 10;
  var ROCKET_STAR_MS = 12, ROCKET_STAR_DRAG_S = 0.8, ROCKET_STAR_SINK_MS = 4.5, ROCKET_STAR_SINK_S = 0.45;
  var ROCKET_BURST_S = 4.0, FALSE_FIRE_OUT_M = 1.0, FALSE_FIRE_UP_M = 1.5;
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

  // -- the seaway (step 8: the pilot's experiment (h), the owner's V-g27, V-g29 and V-g36) ------
  // The sea drawn from the game's own, as served (`snap.seaway`, `freesail/api/viewer_sea.py`):
  // each train a sum of regular deep-water waves, each wave served by its phase at her middle,
  // modulo a turn, with its constants: its frequency over its train's peak (`c`), its bearing off
  // the train's (`d`), and its height for a train a metre high (`a1`). Between snapshots the page
  // carries each train on from the served tick by the server's own rule (`trainsAt`;
  // `viewer_sea.carried`), by her way through the water as served (`way`), so that each snapshot
  // meets the page where it has come to (V-g36): the waves ride the water. Her roll is the waves'
  // slope across her through her natural roll as a driven oscillator (her roll period served,
  // ROLL_DAMPING the engine's), each wave at the frequency she meets it; her heave the water's
  // height under her middle, each wave by the engine's length rule (PITCH_WAVE_LENGTHS); both
  // scaled so that their heavier swings (MOTION_GAIN times their significant) are the engine's
  // served roll and heave. The ships in sight ride the same water at their places. Judgement
  // throughout, the engine holding no more than a height, a period and a bearing a train.
  var SEA_NODES = [-0.906179845938664, -0.5384693101056831, 0, 0.5384693101056831, 0.906179845938664];
  var SEA_WEIGHTS = [0.2369268850561891, 0.4786286704993665, 0.5688888888888889, 0.4786286704993665, 0.2369268850561891];
  var ROLL_DAMPING = 0.2, MOTION_GAIN = 1.27, PITCH_WAVE_LENGTHS = 2.0;
  // a roll named for the guns (V-g29) is a swing past level that goes on to this share of her
  // significant roll (judgement: the shorter sea's wavering about level is no roll to a gun
  // captain)
  var ROLL_NAMED_SHARE = 0.3;
  // A ship rolls at her own pace, as a pendulum does: a wave as long in coming as her own roll or
  // longer she goes with, and a shorter one she cannot follow (her period over the wave's, its own
  // or as she meets it, the quicker: all of it followed under the first figure, none over the
  // second, judgement). What the shorter ones give her goes into swings of her own period, so that
  // her size is the engine's and her pace her own: before this she shook at each wave's pace,
  // scaled up to the engine's size, a roll in 0.7 s in a calm for a frigate of 8.2 (the owner, 31
  // December 2026: "every ship rolls very quickly and constantly, in almost any sea"). Her own
  // swings come in runs that grow and die away, one every ROLL_RUN_S of the game's clock, each of
  // a size and a phase by its number and the ship, so that every page and every view finds the
  // same.
  var ROLL_FOLLOWS = [1.0, 1.3], ROLL_RUN_S = 40;

  /** The seaway for the served sea (`served`, the snapshot's `seaway`) about her on `heading`
   *  (radians true) at `speed` through the water (m/s), or null with no sea to draw: a train is
   *  drawn while its target is above 2 cm or its height, easing away, above 2 mm. */
  function seawayOf(served, heading, speed) {
    if (!served || !served.trains) return null;
    var trains = served.trains;
    var waves = (served.waves || []).filter(function (wv) {
      var tr = trains[wv.train];
      return tr && (tr.m_to > 0.02 || tr.m > 0.002) && tr.period_s > 0;
    });
    if (!waves.length) return null;
    var M = served.motion || {};
    return { served: served, waves: waves, tick: served.tick, heading: heading, speed: speed || 0, way: served.way || [0, 0], motion: M, rollS: M.roll_period_s || 8, lengthM: served.length_m };
  }

  /** Each train of the seaway `sw` carried on from the served tick to game time `t` (s), by the
   *  server's own rule: its height (`m`), period and bearing (`from`) eased toward their targets
   *  by e = exp(-(t - tick) / ease_s); its peak frequency summed over the time (`omega`), in
   *  closed form; and its square summed along her way through the water, along the train's
   *  bearing and across it (`p`, `q`), over the five points; each from nought at the tick. */
  function trainsAt(sw, t) {
    var tau = t - sw.tick, vn = sw.way[0], ve = sw.way[1], out = {};
    Object.keys(sw.served.trains).forEach(function (name) {
      var tr = sw.served.trains[name], E = tr.ease_s || 1, e = Math.exp(-tau / E);
      var T = tr.period_to || tr.period_s, D = tr.period_s - T;
      var turn = Math.atan2(Math.sin(tr.from_to - tr.from), Math.cos(tr.from_to - tr.from));
      var omega = ((2 * Math.PI) / T) * (tau + E * Math.log((T + D * e) / (T + D)));
      var p = 0, q = 0;
      for (var j = 0; j < SEA_NODES.length; j++) {
        var x = (tau * (1 + SEA_NODES[j])) / 2, es = Math.exp(-x / E), wp = (2 * Math.PI) / (T + D * es), f = tr.from + turn * (1 - es);
        var k = ((SEA_WEIGHTS[j] * tau) / 2) * wp * wp;
        p += k * (Math.cos(f) * vn + Math.sin(f) * ve);
        q += k * (Math.cos(f) * ve - Math.sin(f) * vn);
      }
      out[name] = { m: tr.m_to + (tr.m - tr.m_to) * e, period_s: T + D * e, from: tr.from + turn * (1 - e), omega: omega, p: p, q: q };
    });
    return out;
  }

  /** Her motion's served values carried on from the served tick to game time `t`, by the same
   *  rule as the trains. */
  function motionServedAt(sw, t) {
    var M = sw.motion, e = Math.exp(-(t - sw.tick) / (M.ease_s || 1)), out = {};
    ["roll_deg", "heave_m", "roll_period_s"].forEach(function (name) {
      var to = M[name + "_to"] === undefined ? M[name] : M[name + "_to"];
      out[name] = to + ((M[name] || 0) - to) * e;
    });
    return out;
  }

  /** The seaway `sw` at game time `t`: its trains carried on and each wave as they make it: its
   *  height `a`, number `k`, frequency `w`, bearing in her axes (`dh`, against her heading at the
   *  snapshot), and phase at her middle `ph` (the served less its time and its run since); with
   *  her response to them and the scales of her motion. The last asked is kept. */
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
    var her = responseOf(waves, { turn: 0, rollS: rollS, lengthM: sw.lengthM, speed: sw.speed, seed: 0 });
    var sig = sigOf(her, trains), rollRad = (served.roll_deg * Math.PI) / 180;
    sw.state = { t: t, trains: trains, waves: waves, her: her, rollS: rollS, rollRad: rollRad };
    sw.state.rollScale = sig.roll > 1e-9 ? rollRad / (MOTION_GAIN * sig.roll) : 0;
    sw.state.heaveScale = sig.heave > 1e-9 ? served.heave_m / (MOTION_GAIN * sig.heave) : 0;
    return sw.state;
  }

  /** A body's response to each wave (`a1`, `k`, `w`, `dh` in her axes, `train`) at her turn
   *  `body.turn` (its heading less hers), by its roll period, length and speed (m/s): per wave,
   *  its slope across it to its roll (gain and lag), as far as she follows it, and its height to
   *  its heave, for its train a metre high; and each train's share of the roll's and the heave's
   *  variance at that height, and of the roll of her own (`vo`: what she does not follow). */
  function responseOf(waves, body) {
    var wn = (2 * Math.PI) / Math.max(body.rollS || 8, 1), turn = body.turn || 0, out = [], vr = {}, vh = {}, vo = {};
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
      // (a short wave she overtakes slowly is short still, and does not carry her with it)
      var quick = Math.max(r, wv.w / wn), past = Math.min(Math.max((quick - ROLL_FOLLOWS[0]) / (ROLL_FOLLOWS[1] - ROLL_FOLLOWS[0]), 0), 1);
      vo[wv.train] = (vo[wv.train] || 0) + (past * roll * roll) / 2;
      out.push({ roll: roll * Math.sqrt(1 - past), lag: lag, heave: heave });
    });
    return { waves: out, vr: vr, vh: vh, vo: vo, wn: wn, seed: body.seed || 0 };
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

  /** A number of a ship's own from the key she is served by (`viewer_ships`), ours being 0. */
  function seedOf(key) {
    var n = 7;
    for (var i = 0; i < String(key || "").length; i++) n = (n * 31 + String(key).charCodeAt(i)) % 9973;
    return n;
  }

  /** A ship's own swinging at game time `t` (s), at `wn` (radians a second), of variance one:
   *  runs of ROLL_RUN_S that rise and fall across one another, their squares summing to one, the
   *  phase of each told from its own middle, so that a period that changes by a little (her
   *  stores, the water in her) moves it by a little however long the game has run. Each run's size
   *  (from 0.37 of the mean to 1.52) and phase are of sequences that spread evenly, so that a
   *  quarter of an hour has already her engine's size and she is never long without a lull. */
  function ownSwing(t, wn, seed) {
    var n = Math.floor(t / ROLL_RUN_S), x = 0, v = 0, half = Math.PI / (2 * ROLL_RUN_S);
    for (var j = n; j <= n + 1; j++) {
      var u = t - j * ROLL_RUN_S, k = (j % 9973) + seed, big = (k * 0.6180339887) % 1, turn = (k * k * 0.4142135624) % 1;
      var a = 1.482 * (0.35 + 1.1 * big), th = wn * u + 2 * Math.PI * turn, w = half * u;
      x += a * Math.cos(w) * Math.sin(th);
      v += a * (wn * Math.cos(w) * Math.cos(th) - half * Math.sin(w) * Math.sin(th));
    }
    return { x: x, v: v };
  }

  /** A body's roll (radians, to starboard), heave (m) and roll's rate in the seaway `sw` as it is
   *  at `st`, by its response `rs` at its place `at` (metres in her axes); at her scale. */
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
    var own = 0;
    Object.keys(rs.vo).forEach(function (name) {
      own += st.trains[name].m * st.trains[name].m * rs.vo[name];
    });
    if (own > 0) {
      var swing = ownSwing(st.t, rs.wn, rs.seed);
      roll += Math.sqrt(own) * swing.x;
      rate += Math.sqrt(own) * swing.v;
    }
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

  /** How a boat in tow floats on the orbit's sea (`waves`, `seawayAt`'s): [x, height, slope, 1],
   *  the line that lies nearest the water along her, over her stations (her middle, the water
   *  there in metres, its slope), or null with no boat in tow. She is short beside the waves that
   *  lift her, so she rides them all, where the ship's heave is the engine's: at the ship's she
   *  hung over the troughs and went under the crests (nudge 428). One line for all she tows, by
   *  the stations of them all: no committed file tows two. */
  function afloatOf(skeleton, waves) {
    if (skeleton.__boatAt === undefined) {
      var xs = [];
      skeleton.figures.forEach(function (f) {
        if (f.kind === "boat" && f.part === "gunwale" && f.side === "starboard") f.pts.forEach(function (p) { xs.push(p[0]); });
      });
      skeleton.__boatAt = xs;
    }
    var at = skeleton.__boatAt, n = at.length;
    if (!n) return null;
    var hs = at.map(function (x) {
      var h = 0;
      for (var i = 0; i < waves.n; i++) h += waves.w[4 * i + 3] * Math.cos(waves.w[4 * i + 2] * waves.w[4 * i] * x + waves.ph[i]);
      return h;
    });
    var mx = 0, mh = 0, sxx = 0, sxh = 0;
    at.forEach(function (x, i) { mx += x / n; mh += hs[i] / n; });
    at.forEach(function (x, i) { sxx += (x - mx) * (x - mx); sxh += (x - mx) * (hs[i] - mh); });
    return [mx, mh, sxx > 0 ? sxh / sxx : 0, 1];
  }

  /** A ship in sight's roll and heave on the same water at game time `t`: `o` with `at`,
   *  `heading` (hers less the followed ship's), `rollS`, `lengthM`, `speed` and `key` (by which
   *  no two of a squadron swing in step); at her scale. */
  function ridingAt(sw, o, t) {
    var st = stateAt(sw, t);
    var rs = responseOf(st.waves, { turn: o.heading || 0, rollS: o.rollS, lengthM: o.lengthM, speed: o.speed, seed: seedOf(o.key) });
    return motionAt(sw, rs, o.at, st);
  }

  /** The next named roll after `t0` (V-g29): the moment her `side` (1 starboard, -1 larboard)
   *  passes level going down ("down") or up ("up") in a roll, a swing that goes on to
   *  ROLL_NAMED_SHARE of her significant roll at least; within one and a half of her roll periods,
   *  or null. */
  function nextRoll(sw, t0, side, which) {
    var sign = which === "up" ? -1 : 1, step = 0.05, st0 = stateAt(sw, t0), rollS = st0.rollS, end = t0 + 1.5 * rollS;
    var least = (ROLL_NAMED_SHARE * st0.rollRad) / MOTION_GAIN, at = null, most = 0;
    var prev = side * herAt(sw, t0).roll;
    for (var t = t0 + step; t <= end + rollS / 2; t += step) {
      var r = side * herAt(sw, t).roll;
      if (at !== null) {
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

  // -- the coast (step 7: the pilot's coast experiment, served in her frame) -------------------
  // The land's colour (the pilot's, judgement) and the stand-in's, a shade hazier and drawn flat,
  // so that it reads as land without relief (the plan's section 2); the earth's radius and the
  // navigator's refraction, on whose curve every far thing lies (`uCurve`): a ship in sight goes
  // hull down on the open sea as beside a coast (the lead's nudge 292, must 2; the pilot set it
  // only with its coast, the pilot being the floor and not the ceiling).
  var LAND_COLOUR = [0.6, 0.56, 0.44, 1], STAND_IN_COLOUR = [0.66, 0.65, 0.6, 1];
  var EARTH_R_M = 6371000, REFRACTION = 0.13;
  var COAST_KIND = 0x7f, COAST_INSIDE = 0x80, COAST_STAND_IN = 3;

  function bytesOf(b64) {
    var s = atob(b64 || ""), out = new Uint8Array(s.length);
    for (var i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
    return out;
  }

  /** The coast as served (`GET /api/coast`, `freesail/api/viewer_coast.py`: rings of cells in
   *  metres north and east of her where it was read, each cell's kind and height) as a part laid
   *  in those metres, x north and y east, as the pilot's piece was: each square of four cell
   *  centres with land at a corner, its water corners at the datum, each point's normal across
   *  its neighbours; a ring's squares within the finer ring's square left to it; the stand-in
   *  flat and a shade hazier. Every point floats upright, the land heeling with no ship. */
  function coastMeshOf(served) {
    var fill = new Grow(FILL_FLOATS), stroke = new Grow(SEG_FLOATS), clear = new Grow(SEG_FLOATS), rods = new Grow(ROD_FLOATS);
    var top = 0, reach = 0;
    (served.rings || []).forEach(function (ring) {
      var n = ring.n, cell = ring.cell_m, half = ring.half_m;
      // the square's middle from her: her place within a cell of a grid held to the ground, so
      // that the land keeps its shape from one ask to the next (the owner's note 1)
      var mid = ring.mid_m || [0, 0], north = mid[0] - half, east = mid[1] - half;
      var kinds = bytesOf(ring.kinds), raw = bytesOf(ring.heights_dm);
      function at(r, c) {
        return Math.max(0, Math.min(n - 1, r)) * n + Math.max(0, Math.min(n - 1, c));
      }
      function kind(r, c) {
        return r < 0 || c < 0 || r >= n || c >= n ? 0 : kinds[r * n + c] & COAST_KIND;
      }
      function inside(r, c) {
        return (kinds[at(r, c)] & COAST_INSIDE) !== 0;
      }
      function h(r, c) {
        var i = at(r, c);
        return kinds[i] & COAST_KIND ? (raw[2 * i] | (raw[2 * i + 1] << 8)) / 10 : 0;
      }
      function vertex(r, c, flat, colour) {
        var nrm = flat ? [0, 0, 1] : [-(h(r + 1, c) - h(r - 1, c)) / (2 * cell), -(h(r, c + 1) - h(r, c - 1)) / (2 * cell), 1];
        return [(r + 0.5) * cell + north, (c + 0.5) * cell + east, h(r, c)].concat(colour, [0, 0, 0], [2, 0, 0, 0], nrm, [SOLID]);
      }
      for (var r = 0; r + 1 < n; r++) {
        for (var c = 0; c + 1 < n; c++) {
          var ks = [kind(r, c), kind(r, c + 1), kind(r + 1, c + 1), kind(r + 1, c)];
          if (!(ks[0] || ks[1] || ks[2] || ks[3])) continue;
          if (inside(r, c) && inside(r, c + 1) && inside(r + 1, c + 1) && inside(r + 1, c)) continue;
          var stand = ks.every(function (k) { return k === 0 || k === COAST_STAND_IN; });
          var colour = stand ? STAND_IN_COLOUR : LAND_COLOUR;
          var a = vertex(r, c, stand, colour), b = vertex(r, c + 1, stand, colour);
          var cc = vertex(r + 1, c + 1, stand, colour), d = vertex(r + 1, c, stand, colour);
          fill.push(a); fill.push(b); fill.push(cc);
          fill.push(a); fill.push(cc); fill.push(d);
          top = Math.max(top, a[2], b[2], cc[2], d[2]);
        }
      }
      reach = Math.max(reach, half + Math.max(Math.abs(mid[0]), Math.abs(mid[1])));
    });
    // the marks and the dangers in sight, laid with the land they stand on (package 155, marks.js)
    var marked = root.ShipMarks ? root.ShipMarks.lay(served, fill, TWO_SIDED) : null;
    if (marked) top = Math.max(top, marked.top), reach = Math.max(reach, marked.reach);
    var frame = [];
    [-reach, reach].forEach(function (x) {
      [-reach, reach].forEach(function (y) {
        frame.push([x, y, 0], [x, y, top]);
      });
    });
    return { part: { fill: fill, stroke: stroke, clear: clear, rods: rods, rodList: [] }, frame: frame, top: top, reach: reach, tick: served.tick };
  }

  /** The orbit's camera about her (`skeleton` at `heel`): the middle of her frame (`at`); the eye
   *  at the view's bearing `facing`, `o.tilt` above the water (radians; kept between the eye's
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
    return { at: at, dist: dist, tilt: tilt, zoom: zoom, eye: eye, F: F, R: R, U: U, fov: ORBIT_FOV, clip: [near, dist + Math.max(radius, reach) + 10] };
  }

  // The view from where a person stands (package 135, the deck view's places). Judgement: abaft
  // the middle of a top and just within its rim; at a masthead close by the mast on one side; and
  // on deck beside a boom that sweeps the stand at the height of a head, clear of it.
  var IN_TOP = [-0.12, 0.42], BY_MAST_M = [-0.3, 0.6], BOOM_CLEAR_M = 1.3, RAIL_CLEAR_M = 0.6, BOOM_AMIDSHIPS_M = 0.3;
  // the cloth this near the stand is his own mast's; he keeps this far abaft it, holding on by the
  // shrouds abaft the top where it drives him so far, and no farther
  var OWN_SAIL_M = 4, CLOTH_CLEAR_M = 0.5, HOLDS_ON_M = 2;
  var SIDE_BETTER = 0.15; // a side that sees so much more is worth going over to

  /** Where the eye stands in each place of hers (`stand`, as served: {place, `mast` in a top and at
   *  the masthead, and there `eye_m`}; her quarterdeck where none is said): {at [x, y, z] in her own axes, half
   *  (her half breadth there, 0 aloft), side (1 starboard, -1 larboard, 0 on the middle line), and
   *  cloth (the share of the way he looks that lies behind her own sails)}. In a top and at
   *  the masthead he goes to the side that sees more the way he looks (`turn`, clockwise from her
   *  bow); on deck to the side away from a boom. `was` is the side he was on, kept where the other
   *  is little better: so that the page's eye does not go to and fro. */
  function placeEye(graph, skeleton, stand, turn, was) {
    var place = (stand && stand.place) || "quarterdeck", deck = graph.hull.deck_height_m || 1.5;
    var line = function (m) { return function (z) { return (m.x_m || 0) - Math.tan(m.rake || 0) * (z - deck); }; };
    if (place === "tops") {
      var m = graph.spars.filter(function (s) { return s.top && s.id === (stand.mast || "fore.mast"); })[0];
      if (m) {
        var z = deck + m.top.height_m, x = line(m)(z) + IN_TOP[0] * m.top.length_m;
        return clearerSide(skeleton, x, IN_TOP[1] * m.top.breadth_m, z + P().EYE_ABOVE_DECK_M, turn, was);
      }
    }
    if (place === "masthead") {
      var by = graph.spars.filter(function (s) { return s.id === stand.mast; })[0];
      if (by) return clearerSide(skeleton, line(by)(stand.eye_m) + BY_MAST_M[0], BY_MAST_M[1], stand.eye_m, turn, was);
      var aboard = P().deckStand(graph, false); // a boat, or no mast: at the lookout's height where he stands
      return { at: [aboard.at[0], 0, stand.eye_m], half: aboard.half, side: 0 };
    }
    var on = place === "deck" ? P().forecastleStand(graph) : P().deckStand(graph, false);
    if (on.beside) return Object.assign(clearerSide(skeleton, on.at[0], on.beside, on.at[2], turn, was), { half: on.half });
    var clear = clearOfBooms(skeleton, on, was);
    clear.cloth = behindCloth(clothAt(skeleton, clear.at[2]), clear.at, turn);
    return clear;
  }

  /** The nearest boom that sweeps over the point `at` at the height of a head: its y there; null
   *  with none. */
  function boomOver(skeleton, at) {
    var y = null;
    skeleton.figures.forEach(function (f) {
      if (f.kind !== "spar" || f.cls !== "boom" || f.state === "wrecked") return;
      var a = f.pts[0], b = f.pts[1], lo = Math.min(a[0], b[0]), hi = Math.max(a[0], b[0]);
      if (at[0] < lo || at[0] > hi || hi === lo) return;
      var t = (at[0] - a[0]) / (b[0] - a[0]);
      if (Math.abs(a[2] + t * (b[2] - a[2]) - at[2]) < BOOM_CLEAR_M) y = a[1] + t * (b[1] - a[1]);
    });
    return y;
  }

  /** `stand` moved BOOM_CLEAR_M to the side away from a boom that sweeps it, held within her side;
   *  with the boom near amidships he keeps the side he was on. */
  function clearOfBooms(skeleton, stand, was) {
    var y = boomOver(skeleton, stand.at);
    if (y === null) return { at: stand.at, half: stand.half, side: 0 };
    var side = Math.abs(y) < BOOM_AMIDSHIPS_M ? was || (y > 0 ? -1 : 1) : y > 0 ? -1 : 1;
    var out = Math.min(BOOM_CLEAR_M, Math.max(stand.half - RAIL_CLEAR_M, 0));
    return { at: [stand.at[0], side * out, stand.at[2]], half: stand.half, side: side };
  }

  /** Her cloth cut level at the height `z`: each sail's as a line of points in plan, of the surface
   *  it is drawn as. */
  function clothAt(skeleton, z) {
    var out = [];
    skeleton.figures.forEach(function (f) {
      if (f.kind !== "sail" || !f.path) return;
      var ends = f.path.map(function (seg) { return seg[seg.length - 1][2]; });
      if (z > Math.max.apply(null, ends) + 1 || z < Math.min.apply(null, ends) - 3) return;
      var S = coons(f.path), cut = [];
      for (var i = 0; S && i <= GRID; i++) {
        for (var j = 0, a = S(i / GRID, 0), b; j < GRID; j++, a = b) {
          b = S(i / GRID, (j + 1) / GRID);
          if (a[2] > z !== b[2] > z) {
            var t = (z - a[2]) / (b[2] - a[2]);
            cut.push([a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]);
            break;
          }
        }
      }
      if (cut.length > 1) out.push({ square: f.cls === "square", line: cut });
    });
    return out;
  }

  /** Aloft at (x, z), `out` to starboard or to larboard: the side from which less of what lies
   *  40 degrees each way of `turn` is behind her own cloth at that height; and abaft the cloth of
   *  a square sail that is aback on his own mast, which he cannot stand before. */
  function clearerSide(skeleton, x, out, z, turn, was) {
    var cloth = clothAt(skeleton, z);
    function stood(y) {
      var at = x;
      cloth.forEach(function (c) {
        if (!c.square) return;
        for (var i = 1; i < c.line.length; i++) {
          var a = c.line[i - 1], b = c.line[i];
          if (a[1] > y === b[1] > y) continue;
          var over = a[0] + ((y - a[1]) / (b[1] - a[1])) * (b[0] - a[0]);
          if (Math.abs(over - x) < OWN_SAIL_M) at = Math.min(at, Math.max(over - CLOTH_CLEAR_M, x - HOLDS_ON_M));
        }
      });
      return [at, y, z];
    }
    var star = stood(out), lar = stood(-out), side = Math.sin(turn) < 0 ? -1 : 1;
    var s = behindCloth(cloth, star, turn), l = behindCloth(cloth, lar, turn);
    if (Math.abs(s - l) > SIDE_BETTER) side = s < l ? 1 : -1;
    else if (was) side = was;
    return { at: side > 0 ? star : lar, half: 0, side: side, cloth: side > 0 ? s : l };
  }

  /** The share of what lies 40 degrees each way of `turn` from the point `p` that is behind
   *  `cloth` (`clothAt`). */
  function behindCloth(cloth, p, turn) {
    var n = 0;
    for (var deg = -40; deg <= 40; deg += 5) {
      var a = turn + (deg * Math.PI) / 180, d = [Math.cos(a), Math.sin(a)];
      if (cloth.some(function (c) { return c.line.some(function (q, i) { return i > 0 && crosses(p, d, c.line[i - 1], q); }); })) n++;
    }
    return n / 17;
  }

  /** Whether the ray from `p` along `d` meets the segment from `a` to `b`, in plan. */
  function crosses(p, d, a, b) {
    var u = [b[0] - a[0], b[1] - a[1]], w = [a[0] - p[0], a[1] - p[1]], k = d[0] * u[1] - d[1] * u[0];
    if (Math.abs(k) < 1e-9) return false;
    var s = (w[0] * d[1] - w[1] * d[0]) / k, t = (w[0] * u[1] - w[1] * u[0]) / k;
    return s >= 0 && s <= 1 && t > 0;
  }

  /** The camera of the view from her deck (a pilot), in `orbitOf`'s shape: the eye at `o.at` in her
   *  own axes, carried by her heel and her heave; looking `o.turn` clockwise from her bow and
   *  `o.rise` above the level, the horizon held level as an eye holds it; `o.glass` 0 the naked
   *  eye, 1 and 2 the glass's two powers. */
  function deckOf(o, heel, heave, reach) {
    var eye = heeled(o.at, Math.cos(heel || 0), Math.sin(heel || 0), 0);
    eye = [eye[0], eye[1], eye[2] + (heave || 0)];
    var turn = o.turn || 0, rise = Math.min(1.4, Math.max(-1.4, o.rise || 0));
    var power = o.glass ? GLASS_POWERS[o.glass - 1] : 1, dist = DECK_LINES_M * power;
    var F = [Math.cos(turn) * Math.cos(rise), Math.sin(turn) * Math.cos(rise), Math.sin(rise)];
    var R = [-Math.sin(turn), Math.cos(turn), 0];
    var U = [F[1] * R[2] - F[2] * R[1], F[2] * R[0] - F[0] * R[2], F[0] * R[1] - F[1] * R[0]];
    if (U[2] < 0) U = scale3(U, -1);
    var at = [eye[0] + dist * F[0], eye[1] + dist * F[1], eye[2] + dist * F[2]];
    return { at: at, dist: dist, eye: eye, F: F, R: R, U: U, deck: true, power: power, fov: 2 * Math.atan(Math.tan((o.fov || DECK_FOV) / 2) / power), clip: [DECK_NEAR_M[o.glass ? 1 : 0], Math.max(reach, 100) + 100] };
  }

  // -- drawing -------------------------------------------------------------------------------

  var shadowSerial = 0;

  /** A point of a ship in sight drawn with her (`o`: {heel, heading, at}, as `render`'s
   *  `others`), from that ship's own axes into hers as upright, so that her own heel `heel` puts
   *  it back where it is; `dir` a direction, untranslated. The pilot's. */
  function intoHers(p, o, heel, dir) {
    var q = heeled(p, Math.cos(o.heel || 0), Math.sin(o.heel || 0), 0);
    var ct = Math.cos(o.heading || 0), st = Math.sin(o.heading || 0);
    var w = [q[0] * ct - q[1] * st, q[0] * st + q[1] * ct, q[2]];
    if (!dir) w = [w[0] + o.at[0], w[1] + o.at[1], w[2] + (o.at[2] || 0)];
    return heeled(w, Math.cos(heel || 0), -Math.sin(heel || 0), 0);
  }

  /** The depths' span (along the view toward her) of a ship drawn at `at`, turned `turn` and
   *  heeled `heel`, from her skeleton's frame. The pilot's. */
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

  /** The view of her for a draw: her parts on the card, her heel, the facing, the view box and
   *  the depths' span, from `boundsOf` as `project` notes them. */
  function viewOf(c, skeleton, mesh, facing, heel) {
    var bv = boundsOf(skeleton, facing, heel);
    // her hull's numbers moved on by as many as the figures before it have grown by since it was
    // laid (a kept hull), the rest's as laid
    var shifts = [mesh.hullIdx.length ? mesh.hullIdx[0] - mesh.hull.base : 0, 0], words = [];
    // her rigging's numbers and those under her decks follow her figures'
    partsOf(mesh).slice(2).forEach(function (p) {
      shifts.push(skeleton.figures.length + words.length);
      words = words.concat(p.words);
    });
    return { words: words, parts: partsOf(mesh).map(function (p) { return uploaded(c, p); }), standing: !!mesh.standing, shifts: shifts, facing: facing, heel: heel || 0, box: viewBox(bv.bounds), span: [bv.near, bv.far], bounds: bv.bounds };
  }

  /**
   * Draw `skeleton` on `canvas` at `facing` and `heel`. `opts`: `mesh` (this skeleton's, kept
   * between draws while the snapshot is the same), `prev` (the last snapshot's mesh, whose hull
   * is kept: `meshOf`), `hull` ("smooth" for her side lit smooth across her stations, else each
   * figure flat by its own normal, the pilot's), `pxRatio`, `light` (the sun as a unit vector in
   * her own axes, or none for the stylesheet's flat colours) with her shadows unless `shadow` is
   * false, `noLines`, `mode` (1 the figures' numbers, 2 the depths). Step 3, the pilot's:
   * `orbit` ({tilt, zoom}, as `orbitOf` takes them) draws all in perspective from a free eye
   * about her, the sea a plane to the horizon under the sky, its waves' slopes spread by `wind`
   * (the wind's mean speed, m/s); `lanterns` (the game's words for her lights) hangs her
   * lanterns, lit, with the light; `haze`, the metres in which the air takes 63% of a thing's
   * colour toward the sky's, hazes what lies beyond her middle. Step 4, the pilot's: `flashes`
   * ([{at, radius, strength, colour, glowOnly}]: each in her own axes as upright, its strength
   * its charge over 6 lb fading as the square of its time left) light her and the water and
   * glow, a `glowOnly` (a rocket's) glowing alone; `smoke` ({rounds, t, drift}: `smokeOf`'s)
   * draws the rounds' smoke; `signalLamps` (her night signals' lanterns, `signalLampsOf`) glow
   * and light with her own. Step 5, the pilot's: `cloth` ({t, wall, angle, speed}: the game's
   * clock and the page's in seconds, and the apparent wind's angle and speed) draws her flags as
   * cloth in that wind, carried on by the game's time since the last draw (`clothOf`), in place
   * of the flags laid flat, which the mesh then leaves out. `only` ([left, top, right, bottom] in the
   * canvas's pixels) draws that part of the frame alone, to the same pixels as the whole's, and
   * leaves the rest of the canvas as it was. The record of what was drawn:
   * {bounds, box, near, far, mesh, light, shadow, orbit ({tilt, zoom} as kept within their
   * limits), ms (with the cloth's work and steps), flags (the flags drawn as cloth)}; null where
   * the canvas gives no WebGL2 context.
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
      partsOf(c.mesh).forEach(function (p) {
        if (partsOf(mesh).indexOf(p) >= 0 || !p.__on || p.__on.serial !== c.serial) return;
        release(p.__on.list);
        p.__on = null;
      });
    }
    if (!opts.mode) c.mesh = mesh;
    // her rooms, where the eye is in them or sees into them (`opts.rooms` false: those alone that are
    // open to her deck), and that eye in her own axes
    var eyed = null, rooms = [];
    mesh.room = null;
    if (mesh.spaces && !opts.mode) {
      if (opts.deck) eyed = opts.deck.at;
      else if (!opts.orbit) eyed = heeled([FAR_EYE_M * Math.cos(facing), FAR_EYE_M * Math.sin(facing), 0], Math.cos(heel || 0), -Math.sin(heel || 0), 0);
      else {
        var from = orbitOf(skeleton, facing, heel, opts.orbit, 0);
        eyed = from && heeled([from.eye[0], from.eye[1], from.eye[2] - (opts.heave || 0)], Math.cos(heel || 0), -Math.sin(heel || 0), 0);
      }
      rooms = roomsOf(mesh, eyed, opts.rooms === false);
      c.roomParts = c.roomParts || {};
      rooms.forEach(function (r) {
        var old = c.roomParts[r.space.id];
        if (old && old !== r.part && old.__on && old.__on.serial === c.serial) {
          // the room as it was before a port of it was opened or shut
          release(old.__on.list);
          old.__on = null;
        }
        c.roomParts[r.space.id] = r.part;
      });
    }
    var held = rooms.filter(function (r) { return r.space.holds(eyed); })[0];
    // the room with windows that he is in, or the first of those he sees into
    var cabin = held && held.space.rooms ? held : rooms.filter(function (r) { return r.space.rooms; })[0];
    if (held && held.space.closed) {
      // nothing without is seen from it, and so nothing without is drawn
      opts = Object.assign({}, opts, { others: [], coast: null, water: null, waves: null, smoke: null, flashes: null, lanterns: null, signalLamps: null, cloth: null, shadow: false, haze: 0, skyLight: false });
    }
    var v = viewOf(c, skeleton, mesh, facing, heel);
    v.panes = mesh.panes ? uploaded(c, mesh.panes) : null;
    v.rooms = rooms.map(function (r) { return { space: r.space, lamps: r.lamps, spill: r.spill, on: uploaded(c, r.part) }; });
    v.cabin = !!cabin;
    v.lampAt = cabin ? cabin.lamps[0] : null;
    v.close = !!held; // in a room what is near is a wall or a window
    v.within = !!cabin && held === cabin;
    v.aboard = !!opts.deck;
    v.inboard = v.within || (!!cabin && eyed[0] > cabin.space.rooms.shape.fore - 0.1 && Math.abs(eyed[1]) < cabin.space.rooms.shape.gallery.out);
    v.shows = !!opts.lanterns;
    v.noCloth = cabin ? root.Rooms.under(cabin.space.rooms) : null;
    if (held && held.space.closed) {
      var only = v.parts.map(function (p, k) { return k; }).filter(function (k) { return v.parts[k] === v.rooms[0].on; });
      v.shifts = only.map(function (k) { return v.shifts[k]; });
      v.parts = only.map(function (k) { return v.parts[k]; });
      v.panes = null;
    }
    // the ships in sight (step 6, the pilot's: `opts.others`, each {skeleton, mesh, heel,
    // heading, at, lanterns, cloth, key}), each mesh's parts on the card while she is drawn, and
    // let go from it when she is not; her span taken into the depths'
    var others = opts.mode ? [] : opts.others || [];
    var kept = others.map(function (o) {
      return (o.mesh = o.mesh || meshOf(o.skeleton, { hull: opts.hull, noLines: o.noLines, noFlags: o.noFlags, aback: opts.aback }));
    });
    (c.others || []).forEach(function (m) {
      if (kept.indexOf(m) >= 0 || m === mesh) return;
      partsOf(m).forEach(function (p) {
        if (!p.__on || p.__on.serial !== c.serial) return;
        release(p.__on.list);
        p.__on = null;
      });
    });
    if (!opts.mode) c.others = kept;
    v.others = others.map(function (o) {
      var at = [o.at[0], o.at[1], o.at[2] || 0];
      var sp = spanOf(o.skeleton, facing, o.heel, o.heading, at);
      v.span = [Math.min(v.span[0], sp[0] - 1), Math.max(v.span[1], sp[1] + 1)];
      return { parts: partsOf(o.mesh).map(function (p) { return uploaded(c, p); }), panes: o.mesh.panes ? uploaded(c, o.mesh.panes) : null, standing: !!o.mesh.standing, heel: o.heel || 0, turn: o.heading || 0, at: at };
    });
    // the coast (step 7, the pilot's: `opts.coast`, {served, turn, at, mesh}), its part on the
    // card while it is drawn and let go when it is not, its span taken into the depths'; and every
    // far thing on the earth's curve whenever a ship in sight or the coast is drawn (her own
    // length droops a fraction of a millimetre on it, so with her alone it is left out)
    var coast = !opts.mode && opts.coast && opts.coast.served ? (opts.coast.mesh = opts.coast.mesh || coastMeshOf(opts.coast.served)) : null;
    if (c.coast && c.coast !== coast && !opts.mode) {
      var on = c.coast.part.__on;
      if (on && on.serial === c.serial) release(on.list);
      c.coast.part.__on = null;
    }
    if (!opts.mode) c.coast = coast;
    v.curve = !opts.mode && (coast || v.others.length) ? (1 - REFRACTION) / (2 * EARTH_R_M) : 0;
    var coastReach = 0;
    if (coast) {
      var coastAt = [opts.coast.at[0], opts.coast.at[1], 0];
      v.others.push({ parts: [uploaded(c, coast.part)], heel: 0, turn: opts.coast.turn, at: coastAt });
      var csp = spanOf({ frame: coast.frame }, facing, 0, opts.coast.turn, coastAt);
      v.span = [Math.min(v.span[0], csp[0] - 1), Math.max(v.span[1], csp[1] + 1)];
      coastReach = Math.hypot(coastAt[0], coastAt[1]) + coast.reach * Math.SQRT2;
    }
    var reach = Math.max(Math.abs(v.span[0]), Math.abs(v.span[1]), coastReach);
    // the smoke's puffs (step 4), taken into the depth's span and the orbit's reach
    var puffs = opts.smoke && !opts.mode ? smokeOf(opts.smoke.rounds, opts.smoke.t, heel, opts.smoke.drift || [0, 0, 0]) : [];
    var along = [-Math.cos(facing), -Math.sin(facing), 0];
    puffs.forEach(function (p) {
      var d = p[0] * along[0] + p[1] * along[1];
      v.span = [Math.min(v.span[0], d - p[3] - 1), Math.max(v.span[1], d + p[3] + 1)];
      reach = Math.max(reach, Math.sqrt(p[0] * p[0] + p[1] * p[1] + p[2] * p[2]) + p[3]);
    });
    var orbit = opts.deck && !opts.mode ? deckOf(opts.deck, heel, opts.heave, reach) : opts.orbit ? orbitOf(skeleton, facing, heel, opts.orbit, reach) : null;
    // in a room what is close to him is drawn; but his glass put to a window or an open port
    // (`deck.pane`) looks past what is close before it, as on deck: a chain of her rigging, a muzzle
    if (orbit && v.close && !(opts.deck && opts.deck.pane && opts.deck.glass)) orbit.clip[0] = ROOM_NEAR_M;
    // the far plane held where another drawing had it (`opts.far`), whatever is left out of this one
    if (orbit && opts.far) orbit.clip[1] = Math.max(orbit.clip[1], opts.far);
    // the scene's eye in the fixed view (step 6, the pilot's): in perspective from `opts.eye`
    // metres beyond her middle, nothing nearer it drawn
    v.eye = opts.eye && !orbit && !opts.mode ? opts.eye : 0;
    if (v.eye) v.span = [Math.max(v.span[0], 1 - v.eye), v.span[1]];
    var t2 = now();
    var light = opts.light && !opts.mode ? lightOf(opts.light, facing) : null;
    if (light && opts.lanterns) light.lamps = lanternsOf(skeleton, opts.lanterns);
    // her night signals' lanterns (step 4) glow, all of them up to MAX_GLOWS; the first MAX_LAMPS
    // light the faces and the sea
    if (light && opts.signalLamps) light.lamps = light.lamps.concat(opts.signalLamps);
    if (light) {
      // the lanterns of the ships in sight (step 6, the pilot's), in her own axes, after hers
      others.forEach(function (o) {
        if (!o.lanterns) return;
        lanternsOf(o.skeleton, o.lanterns).forEach(function (q) {
          light.lamps.push(intoHers(q, o, heel));
        });
      });
      light.lamps = light.lamps.slice(0, MAX_GLOWS);
    }
    var hc = Math.cos(heel || 0), hs = Math.sin(heel || 0);
    var flashes = opts.mode ? [] : (opts.flashes || [])
      .concat(root.ShipMarks ? root.ShipMarks.glowsOf(opts, heel) : [])
      .sort(function (a, b) { return b.strength - a.strength; })
      .slice(0, MAX_GLOWS)
      .map(function (f) { return { at: heeled(f.at, hc, hs, 0), radius: f.radius, strength: FLASH_K * f.strength, colour: f.colour, glowOnly: !!f.glowOnly }; });
    var plain = function (cls, dflt) {
      return (styleOf("rect", cls).fill || dflt).slice(0, 3);
    };
    var sea = opts.mode ? null : light ? { colour: light.sea, glint: light.glint } : orbit ? { colour: plain("sea", [0.3, 0.45, 0.55]), glint: [0, 0, 0] } : null;
    if (sea && orbit) {
      sea.sky = light ? light.skyRgb : plain("sky", [0.85, 0.9, 0.95]);
      sea.slope2 = SLOPE2[0] + SLOPE2[1] * Math.max(opts.wind || 0, 0);
    }
    var haze = opts.haze && !opts.mode ? { colour: light ? light.skyRgb : plain("sky", [0.85, 0.9, 0.95]), metres: opts.haze } : null;
    var smoke = puffs.length ? packed(puffs, orbit ? orbit.F : along) : null;
    if (smoke) smoke.colour = (styleOf("polygon", "effect plume").fill || [0.86, 0.85, 0.82]).slice(0, 3);
    // her flags as cloth (step 5, the pilot's; `opts.cloth`: {t, the game's clock in seconds;
    // wall, the page's own; angle and speed, the apparent wind's}), none in the passes of the
    // figures' numbers and depths, which draw it as last laid
    var cloth = opts.cloth && !opts.mode ? clothOf(c, skeleton, opts.cloth) : null;
    // a ship in sight's flags as cloth (step 6, the pilot's), her own apparent wind on them, kept
    // by her key
    v.otherCloths = [];
    others.forEach(function (o, i) {
      if (opts.cloth && o.cloth) v.otherCloths.push({ ship: i, cl: clothOf(c, o.skeleton, o.cloth, o.key || "o" + i) });
    });
    var shadow = light && opts.shadow !== false ? shadowOf(skeleton, heel, light.sun, opts.shadowPx) : null;
    if (shadow) {
      // the map kept while her mesh, her heel, the sun and her flags' cloth are as they were: a
      // turn of the view draws no new one
      mesh.__shadowId = mesh.__shadowId || ++shadowSerial;
      shadow.key = [mesh.__shadowId, heel, light.sun.join(","), cloth ? c.clothMoves || 0 : -1, shadow.px, rooms.map(function (r) { return r.space.id; }).join()].join("|");
    }
    // the seaway (step 8): her heave as her height, and the waves in the orbit's sea
    v.heave = opts.mode ? 0 : opts.heave || 0;
    v.waves = orbit && !opts.mode ? opts.waves || null : null;
    v.afloat = v.waves ? afloatOf(skeleton, v.waves) : null;
    v.wind = opts.wind || 0;
    v.mode = opts.mode || 0;
    // the sky's light by what each place sees of it, on a ship drawn open under her decks (the trial's)
    v.opened = !!skeleton.lit && opts.skyLight !== false;
    v.skyKey = mesh.solid;
    // where she meets the water (`Water.about`'s), and the sky her wet side gives back
    v.water = opts.water || null;
    v.sky = light ? light.skyRgb : styleOf("rect", "sky").fill ? styleOf("rect", "sky").fill.slice(0, 3) : [0.85, 0.9, 0.95];
    v.hull = skeleton.hull;
    v.pxRatio = opts.pxRatio || 1;
    v.only = opts.mode ? null : opts.only || null;
    v.light = light;
    v.shadow = shadow;
    v.sea = held && held.space.closed ? null : sea;
    v.orbit = orbit;
    v.haze = haze;
    v.flashes = flashes;
    v.smoke = smoke;
    v.cloth = cloth;
    draw(c, v.parts, v);
    if (opts.finish) c.gl.finish();
    var t3 = now();
    c.last = { skeleton: skeleton, view: v, drawn: ++c.drawn };
    return { bounds: v.bounds, box: v.box, near: v.span[0], far: v.span[1], curve: v.curve, mesh: mesh, light: light, shadow: !!shadow, skyMaps: c.skyDrawn || 0, rooms: !!cabin, spaces: rooms.map(function (r) { return r.space.id; }), orbit: orbit ? { tilt: orbit.tilt, zoom: orbit.zoom } : null, farPlane: orbit ? orbit.clip[1] : null, ms: { mesh: t1 - t0, upload: t2 - t1, draw: t3 - t2, cloth: cloth ? cloth.ms : 0, clothSteps: cloth ? cloth.steps : 0 }, flags: cloth ? cloth.flags : 0 };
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
   *  the canvas's size: the framebuffer, bound for reading. Each figure where that draw had it,
   *  her heave and her boat's float with it, so that the pointer finds what it is on. */
  function lastPass(c, mode) {
    var gl = c.gl, v = c.last.view, w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
    var t = target(c, "pass" + mode, w, h);
    if (t.drawn !== c.last.drawn) {
      draw(c, v.parts, { facing: v.facing, heel: v.heel, box: v.box, span: v.span, shifts: v.shifts, standing: v.standing, mode: mode, pxRatio: v.pxRatio, fbo: t.fbo, size: [w, h], orbit: v.orbit, heave: v.heave, afloat: v.afloat, cloth: v.cloth, panes: v.panes, room: v.room, noCloth: v.noCloth });
      t.drawn = c.last.drawn;
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, t.fbo);
    return t;
  }

  /** The hook a test reads the water by: the map of it about her and astern in the last draw on
   *  `canvas`: {width, height, box ([x, y, 1 / length, 1 / breadth], her axes), data (four to a texel:
   *  how high her waves raise it there in metres, the foam, and the slick)}; null with none drawn. */
  function waterMap(canvas) {
    var c = canvas.__shipgl;
    if (!c || c.lost || !c.water || !c.water.far.box) return null;
    var gl = c.gl, m = c.water.far, data = new Float32Array(4 * m.px[0] * m.px[1]);
    gl.bindFramebuffer(gl.FRAMEBUFFER, m.fbo);
    gl.readPixels(0, 0, m.px[0], m.px[1], gl.RGBA, gl.FLOAT, data);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    return { width: m.px[0], height: m.px[1], box: m.box, data: data };
  }

  /** What draws on `canvas`, in one word and with no name: "card", or "software" where the browser
   *  has none to draw by; "" before the first draw. */
  function drawnBy(canvas) {
    var c = canvas.__shipgl;
    if (!c || c.lost) return "";
    if (!c.by) {
      var told = c.gl.getExtension("WEBGL_debug_renderer_info");
      var name = String(c.gl.getParameter(told ? told.UNMASKED_RENDERER_WEBGL : c.gl.RENDERER));
      c.by = /swiftshader|llvmpipe|softpipe|software|basic render/i.test(name) ? "software" : "card";
    }
    return c.by;
  }

  /** The figure under the point `x`, `y` (CSS pixels from the canvas's top left) in the last draw
   *  on `canvas`, from the pass of the figures' numbers: {figure, words}, or null over none; the
   *  words alone, and no figure, over her rigging and what is under her decks (`laidStanding`). */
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
    var figs = c.last.skeleton.figures, f = num > 0 ? figs[num - 1] : null, what = num > figs.length ? c.last.view.words[num - figs.length - 1] : null;
    if (what) return { figure: null, words: what }; // her rigging, or what is under her decks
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
    drawnBy: drawnBy,
    waterMap: waterMap,
    passes: passes,
    wordsOf: wordsOf,
    boundsOf: boundsOf,
    viewBox: viewBox,
    available: available,
    failed: failed,
    afresh: afresh,
    whole: whole,
    pixelsOf: pixelsOf,
    styleOf: styleOf,
    sunAt: sunAt,
    lightOf: lightOf,
    lanternsOf: lanternsOf,
    intoHers: intoHers,
    coastMeshOf: coastMeshOf,
    seawayOf: seawayOf,
    seawayAt: seawayAt,
    afloatOf: afloatOf,
    ridingAt: ridingAt,
    nextRoll: nextRoll,
    herAt: herAt,
    stateAt: stateAt,
    spanOf: spanOf,
    orbitOf: orbitOf,
    deckOf: deckOf,
    placeEye: placeEye,
    boomOver: boomOver,
    GLASS_POWERS: GLASS_POWERS,
    DECK_FOV: DECK_FOV,
    ORBIT_FOV: ORBIT_FOV,
    ruledTriangles: ruledTriangles,
    nightShow: nightShow,
    ROCKET_S: ROCKET_RISE_S + ROCKET_BURST_S,
    FALSE_FIRE_S: FALSE_FIRE_S,
    signalLampsOf: signalLampsOf,
    signalFlashesOf: signalFlashesOf,
    signalSmokeOf: signalSmokeOf,
    smokeOf: smokeOf,
  };
})(window);
