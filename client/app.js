/* app.js: wires the panels to the server. One websocket carries every log
 * event and the snapshots; orders and driver commands go by POST.
 *
 * Developer switches:
 *   ?facing=DEG   view the ship from a fixed bearing (0 ahead, 90 on the
 *                 starboard beam, 270 on the larboard beam) instead of the
 *                 milestone 2 default, abeam to leeward
 *   [ and ]       rotate the facing by a point (11.25 degrees); \ returns to leeward
 *
 * Package 33d, the browser's shelf: the console's completer under the order line as it
 * is typed (/api/complete; Tab takes the first or the one chosen, the arrows move through
 * them, Escape puts them away, and with none showing the arrows walk the lines given
 * before); the library and the ship's papers in a pane of their own (library.js), opened
 * by the button or a `library` line; the option to ease the clock on a station; the
 * map's centre and fit buttons.
 *
 * Package 37n, the chart's tools: the rose, the line, the ring, the note and the list of
 * marks, by the map's buttons or by a key while the focus is off the order line (a click
 * on the chart gives it the focus): r the rose, l a line, o a ring, n a note, m the list,
 * Escape puts a tool down. The marks are sent to /api/marks and come back on the socket.
 *
 * Package 42, the pictures: a model's `chart` or `ship_view` tool asks the open page, on
 * the socket ({type: "picture", id, view, facing, span, max_px}), for the chart or the
 * ship from the facing asked; the page draws it with its own drawing, scales it to max_px
 * on its longer side and posts it as a PNG to /api/picture/{id}, or says why it could not.
 *
 * Package 45: each picture is drawn on an offscreen canvas of a fixed size that owes
 * nothing to the page's layout or the pane shown (the chart CHART_PX, 1200 by 900, centred
 * on the account at the span asked or the page's view; the ship's view SHIP_PX, 960 by
 * 720, on its own sky), since the page's own canvas was the picture before and the ship's
 * view came out blank: the offscreen <svg> carried the style that hid it (position:
 * absolute; left: -10000px) into the serialised picture, which the SVG image honoured,
 * and the stylesheet's colours were keyed on the page's #ship-view, which the copy had
 * not, so every fill computed to black. The copy now has the class the stylesheet keys on
 * (.ship-view) and is hidden by a holder round it, never by its own style.
 */
(function (root) {
  "use strict";
  var U = root.Units;
  var P = root.Projection;

  var state = {
    ship: null,
    // package 109 (the owner's note 6): the hull whose drawing `ship` is, by her id, so that
    // the page takes the followed hull's drawing when the drivers follow another
    shipFor: null,
    shipFetching: null,
    shipUndrawn: false,
    snapshot: null,
    driver: { running: false, compression: 1 },
    facingOverride: null, // radians, or null for abeam to leeward
    history: [],
    historyIndex: -1,
    hint: { items: [], chosen: -1, asked: 0, timer: null },
    // package 81 (Design-ViewerAction.md §6): the rounds fired as the snapshots show them, the
    // guns run out at a tick, when the last snapshot came, and the view the loop draws on
    action: { firings: [], runs: {}, arrived: 0, raf: null, facing: 0, heel: 0 },
  };

  var log, seaMap, svg, library;

  function $(id) {
    return document.getElementById(id);
  }

  // -- drawing ------------------------------------------------------------------

  function facingWords(facing) {
    var d = Math.round(U.deg(U.wrap2pi(facing)));
    var side;
    if (d === 90) side = "the starboard beam";
    else if (d === 270) side = "the larboard beam";
    else if (d === 0) side = "right ahead";
    else if (d === 180) side = "right astern";
    else side = (d < 180 ? "starboard" : "larboard") + ", " + Math.min(d, 360 - d) + "° from the bow";
    return side + (state.facingOverride === null ? " (to leeward)" : "");
  }

  function drawShip(outs) {
    if (!state.ship || !state.snapshot || !svg) return;
    var snap = state.snapshot;
    var facing = state.facingOverride !== null ? state.facingOverride : P.leewardFacing(snap.ship.tack);
    state.action.facing = facing;
    state.action.heel = snap.ship.heel;
    var info = {
      name: state.ship.name,
      facingWords: facingWords(facing),
      heelWords: U.formatSigned(snap.ship.heel, "to starboard", "to larboard"),
    };
    if (glView.on && drawShipGL(snap, facing, outs, info)) return;
    if (glView.canvas) glView.canvas.hidden = true;
    svg.style.background = "";
    svg.style.position = "";
    svg.style.zIndex = "";
    var skeleton = P.buildSkeleton(state.ship, snap, outs ? { outs: outs } : null);
    var scene = P.project(skeleton, facing, snap.ship.heel);
    root.ShipView.render(svg, scene, info);
  }

  // -- the WebGL pilot (package 90, the owner's V-g and V-o) ---------------------------------
  // The ship drawn through WebGL (client/shipgl.js) on a canvas over the SVG view, behind a
  // switch: `?view=webgl` on the page's address, or the key g. Off by default, when the view is
  // today's. On, the SVG draws the sky, the sea, the caption and the effects as before, with no
  // figures, at the view box the canvas is drawn to; a turn of the view rebuilds no mesh.
  // The scene's sketch (`&sketch=RANGE,BEARING[,EYE[,TURN]]`: metres, degrees from her bow to
  // starboard, metres, degrees): a second ship, herself again, at that range and bearing, turned
  // so, the view in perspective from EYE metres off (150 unless said); there for the pilot's
  // measures, since the game serves no second ship's drawing.

  var glView = { on: false, canvas: null, snap: null, skeleton: null, mesh: null, last: null, said: false, sketch: null, light: false, sun: null, lanterns: null, scene: false, coast: false, coastData: null, coastAsked: false, coastOpts: null, orbit: false, cam: null, orbitSaid: false, orbitWorld: false, flash: false, smoke: false, cloth: false, meshCloth: false, clothRaf: null, clothAt: null, aback: false, meshAback: false, shadow: false, ships: false, nightAlive: false, night: null };

  // The orbit (the pilot's branch only): `&orbit=1` or the key O (shift and o: o alone is the
  // chart's ring), with the WebGL view. A free eye in perspective about her: a drag turns it
  // round her and tilts it from the water up to above her trucks, the wheel brings it nearer or
  // takes it farther within limits, and a double-click brings it back to her lee side; [ and ]
  // still turn it a point. The ships in sight and the coast are seen from the same eye. The SVG's
  // sea, its line and its smoke and flashes, drawn for the view from afar, are hidden while it
  // orbits: the WebGL draws the sea to the horizon. By default the eye turns with her heading;
  // `&orbit=world` or the key w holds its bearing to the world, so that she turns under it (the
  // owner's word of 2026-12-06), its distance, its tilt and the controls as before.
  var ORBIT_TILT = U.rad(4), ORBIT_HOME_ZOOM = 0.7, ORBIT_TURN = U.rad(0.4), ORBIT_ZOOM_STEP = 0.0015;

  function orbitHome() {
    glView.cam = { tilt: ORBIT_TILT, zoom: ORBIT_HOME_ZOOM };
  }

  /** The orbit held to the world: her turn between two snapshots taken off the view's bearing,
   *  which is her own, so that the eye keeps its bearing to the world. */
  function holdBearing(prev, snap) {
    if (!glView.on || !glView.orbit || !glView.orbitWorld || !prev || !prev.ship || !snap.ship) return;
    if (prev.ship.name !== snap.ship.name || typeof prev.ship.heading !== "number" || typeof snap.ship.heading !== "number") return;
    var current = state.facingOverride !== null ? state.facingOverride : P.leewardFacing(prev.ship.tack);
    state.facingOverride = U.wrap2pi(current - (snap.ship.heading - prev.ship.heading));
  }

  // The guns' flashes as lights (the pilot's branch only): `&flash=1` or the key f, with the
  // WebGL view. Each flash the action draws (package 81) lights her faces, her sails and the
  // water near it, and glows at the muzzle in the WebGL, the SVG's star left out. The rounds one
  // snapshot shows, which the game stamps with its one tick, are rippled through that tick from
  // forward aft, RIPPLE_S between the first and the last (judgement: the game keeps no time
  // within a tick).
  var RIPPLE_S = 1;

  // Each round keeps its time within the ripple (`within`, s) whatever the page's switches, for
  // the model's picture (experiment (f)); its tick is moved by it only where the WebGL view
  // draws the flashes or the smoke (`shift`), so the default view's rounds are as before.
  function ripple(fresh, guns, shift) {
    var x = {};
    (guns || (state.ship && state.ship.guns) || []).forEach(function (g) {
      x[g.id] = g.x_m;
    });
    var byTick = {};
    fresh.forEach(function (f) {
      (byTick[f.tick] = byTick[f.tick] || []).push(f);
    });
    Object.keys(byTick).forEach(function (k) {
      var fs = byTick[k].sort(function (a, b) {
        return (x[b.gun] || 0) - (x[a.gun] || 0);
      });
      fs.forEach(function (f, i) {
        f.base = f.tick; // the tick it was served at (experiment (h))
        f.mid = fs.length > 1 ? RIPPLE_S / 2 : 0;
        f.within = fs.length > 1 ? (RIPPLE_S * i) / (fs.length - 1) : 0;
        if (shift) f.tick += f.within;
        f.shifted = !!shift;
      });
    });
    return fresh;
  }

  // The sea state and the ship in the seaway (the pilot's branch only, experiment (h), the
  // owner's V-g27 and V-g29): `&sea=1` or the key v, with the WebGL view and the pilot's server,
  // which serves the sea about her and her motion (`own.sea`). The served sea's waves
  // (`ShipGL.wavesOf`) run in the orbit's sea; she and each ship in sight roll and heave on them
  // by each one's response (`ShipGL.seawayAt`, `ridingAt`), her heavier rolls and her heave the
  // engine's, on the game's clock. With the battery's order to fire on the roll in force, each
  // of her rounds is drawn at her next roll of that name on its side, its ripple about it
  // (`rolledTick`); the engine's tick for it is as served. Her pitch is not drawn.
  var seaView = { sw: null, d: null, heading: null, speed: null, log: [] };
  var SEA_LOG_MAX = 4000;

  /** The seaway about her for the snapshot `snap` and the pilot's data `d` (`ShipGL.seawayOf`),
   *  or null without the served sea. */
  function seawayOf(snap, d) {
    var sea = d && d.own && d.own.sea;
    if (!sea || !root.ShipGL || !snap || !snap.ship || typeof snap.ship.heading !== "number") return null;
    return root.ShipGL.seawayOf(sea, d.tick, snap.ship.heading, snap.ship.speed_through_water || 0);
  }

  /** The page's seaway, made anew only as the data, her heading or her speed change. */
  function seawayNow(snap) {
    var d = pilotShips.data, ship = snap && snap.ship;
    if (!ship) return null;
    var speed = ship.speed_through_water || 0;
    if (seaView.d !== d || seaView.heading !== ship.heading || seaView.speed !== speed) {
      var was = seaView.sw;
      seaView.d = d;
      seaView.heading = ship.heading;
      seaView.speed = speed;
      seaView.sw = seawayOf(snap, d);
      // the measure's rounds drawn before this asking were drawn by the seaway before it
      if (was && seaView.sw) {
        seaView.log.forEach(function (e) {
          if (!e.swDrawn && e.drawn < seaView.sw.tick) e.swDrawn = was;
        });
      }
      placeAgain(seaView.sw, gameNow(snap));
    }
    return seaView.sw;
  }

  /** The order to fire on the roll ("up", "down" or null), as served with the sea. */
  function rollOrderOf(sw) {
    return (sw && sw.sea.roll_doctrine) || null;
  }

  /** A gun's side: 1 starboard, -1 larboard (her graph's, else its id's word). */
  function sideOf(gunId) {
    var g = ((state.ship && state.ship.guns) || []).filter(function (x) {
      return x.id === gunId;
    })[0];
    var side = g && g.side ? g.side : String(gunId).indexOf("larboard") >= 0 ? "larboard" : "starboard";
    return side === "larboard" ? -1 : 1;
  }

  /** Her round `f`'s drawn time: its time within the ripple after the tick it was served at, or,
   *  with the order to fire on the `which` roll in force in the seaway `sw`, its ripple's middle
   *  at her next roll of that name on its side (V-g29). */
  function rolledTick(f, sw, which) {
    var base = f.base !== undefined ? f.base : f.tick - (f.shifted ? f.within || 0 : 0);
    var at = base + (f.within || 0);
    if (!sw || !which) return at;
    var r = root.ShipGL.nextRoll(sw, base + (f.mid || 0), sideOf(f.gun), which);
    return r === null ? at : r - (f.mid || 0) + (f.within || 0);
  }

  /** Her rounds placed at the roll whose ripple has not begun by `now`, placed again by the
   *  newer seaway `sw` at its next roll of that name from now, so that each is drawn by the
   *  seaway that draws her rolling then (a seaway asked seconds before carries her run on at
   *  her way then, and drifts from the next as she gathers way or turns). */
  function placeAgain(sw, now) {
    var which = rollOrderOf(sw);
    if (!sw || !which) return;
    state.action.firings.forEach(function (f) {
      if (!f.rolled || f.tick - (f.within || 0) <= now) return;
      var mid = f.mid || 0, r = root.ShipGL.nextRoll(sw, Math.max(f.base + mid, now + mid), sideOf(f.gun), which);
      if (r === null) return;
      f.tick = r - mid + (f.within || 0);
      if (f.logged) {
        f.logged.drawn = f.tick;
        f.logged.sw = sw;
        f.logged.again = (f.logged.again || 0) + 1;
      }
    });
  }

  /** Her fresh rounds drawn at the named roll while the order is in force and the sea is drawn;
   *  each one logged for the measure (`rollShare`). */
  function rolled(fresh, snap) {
    if (!(glView.on && glView.sea) || !fresh.length) return fresh;
    var sw = seawayNow(snap), which = rollOrderOf(sw);
    fresh.forEach(function (f) {
      if (sw && which) {
        f.tick = rolledTick(f, sw, which);
        f.shifted = true;
        f.rolled = which;
      }
      // drawn as the WebGL draws it with the flashes or the smoke: within the ripple
      f.logged = { gun: f.gun, base: f.base, within: f.within || 0, drawn: f.shifted ? f.tick : f.tick + (f.within || 0), which: which, sw: sw };
      seaView.log.push(f.logged);
    });
    if (seaView.log.length > SEA_LOG_MAX) seaView.log.splice(0, seaView.log.length - SEA_LOG_MAX);
    return fresh;
  }

  /** The measure (V-g29): of her rounds logged while the sea was drawn, with the order and
   *  without, the share drawn within a tenth of her roll period of her nearest `which` roll on
   *  its side, by the seaway she was drawn rolling by at the round's time (`drawnBy`; else the
   *  one it was placed by, `placedBy`). */
  function rollShare(which, placedBy) {
    var out = { order: { n: 0, near: 0 }, none: { n: 0, near: 0 } };
    seaView.log.forEach(function (e) {
      var sw = placedBy ? e.sw : e.swDrawn || e.sw;
      if (!sw) return;
      var T = sw.rollS, side = sideOf(e.gun), best = Infinity, t = e.drawn - T;
      for (var i = 0; i < 6; i++) {
        var r = root.ShipGL.nextRoll(sw, t, side, which || e.which || "down");
        if (r === null) break;
        best = Math.min(best, Math.abs(r - e.drawn));
        if (r > e.drawn) break;
        t = r + 0.05;
      }
      var k = e.which ? out.order : out.none;
      k.n++;
      if (best <= T / 10) k.near++;
      k.T = T;
      k.drawnBy = (k.drawnBy || 0) + (e.swDrawn && !placedBy ? 1 : 0);
    });
    [out.order, out.none].forEach(function (k) {
      k.share = k.n ? k.near / k.n : null;
    });
    return out;
  }

  /** The ships in sight riding the seaway `sw` at `t`: copies, each one's roll added to her heel
   *  and, where the water's surface is drawn (`heaving`: the orbit's sea), her heave as her
   *  height. */
  function ridden(sw, others, t, heaving) {
    return others.map(function (o) {
      var r = root.ShipGL.ridingAt(sw, o, t);
      return Object.assign({}, o, { heel: (o.heel || 0) + r.roll, at: [o.at[0], o.at[1], heaving ? r.heave : 0] });
    });
  }

  /** The flashes alive on the clock now: each at its muzzle (ship coordinates), its radius, and
   *  its strength (its charge over 6 lb, fading as the square of its time left). */
  function flashesOf(snap, at) {
    var A = state.action;
    if (!A.firings.length || !state.ship) return [];
    var t = at !== undefined ? at : gameNow(snap);
    var charge = {};
    (state.ship.guns || []).forEach(function (g) {
      charge[g.id] = g.charge_lb;
    });
    return P.effects(state.ship, snap, A.firings, t, A.runs)
      .figures.filter(function (f) {
        return f.cls === "flash";
      })
      .map(function (f) {
        var round = A.firings[Number(f.id.split(".")[1])];
        var left = 1 - (t - round.tick) / P.constants.FLASH_S;
        return { at: f.at, radius: f.radius, strength: left * left * ((charge[round.gun] || 6) / 6) };
      });
  }

  // The light experiment (the pilot's branch only): `&light=1` or the key u, with the WebGL view.
  // The sun by the ship's clock (`ship_time`) at her reckoned latitude, 50° N where the snapshot
  // gives none (the engine's default; a scenario's own latitude on the plane is not served), and
  // on the plane her easting (`ship.x`) as `freesail.core.sun` takes it; on the sphere her run
  // east since the start is not served, and the clock is taken for her own meridian's.
  // `&sun=AZIMUTH,ALTITUDE` (degrees, true) fixes it. Her lanterns as the pilot's server serves
  // them (her locker's `lights`, `own.lights`: experiment (g), the owner's V-g21), the game's
  // snapshot serving none; `&lanterns=none|stern|top|nets` or the key y in turn sets them over
  // the served (the turn: as served, none, stern, top, nets).
  var LANTERN_WORDS = { none: null, stern: "stern lantern", top: "top lights", nets: "a lantern at her nets" };
  var LANTERN_TURN = [undefined, null, "stern lantern", "top lights", "a lantern at her nets"];

  /** Her lanterns' words: the override's (`glView.lanterns`, undefined for none), else her
   *  served lights, else none. */
  function herLanterns() {
    if (glView.lanterns !== undefined) return glView.lanterns;
    var own = pilotShips.data && pilotShips.data.own;
    return own && own.lights && own.lights !== "none" ? own.lights : null;
  }

  function sunOf(text) {
    var n = String(text || "").split(",").map(Number);
    if (n.length < 2 || isNaN(n[0]) || isNaN(n[1])) return null;
    return { azimuth: U.rad(n[0]), elevation: U.rad(n[1]) };
  }

  // The scene experiment (the pilot's branch only): `&scene=1` or the key k, with the WebGL view.
  // Each sail in sight as the snapshot serves her (`strangers`), and no more: at her bearing and
  // the lookout's estimate of her distance, never her position; turned to the course made out of
  // her where the lookout's words give its point, else with her beam to us; unheeled, her heel not
  // served; drawn as herself, the game serving the page no other ship's drawing. The view in
  // perspective from SCENE_EYE_M beyond her middle, the air hazing what lies beyond her by the
  // visibility served (`weather.visibility_miles`, the distance at which the haze leaves 2% of a
  // thing's contrast), SCENE_VISIBILITY_NM where none is.
  var SCENE_EYE_M = 400, SCENE_VISIBILITY_NM = 10, SCENE_SHIPS = 4;

  function strangersOf(snap) {
    var items = (snap.strangers && snap.strangers.items) || [];
    return items
      .filter(function (i) {
        return typeof i.estimate_m === "number" && typeof i.bearing_deg === "number";
      })
      .slice(0, SCENE_SHIPS)
      .map(function (i) {
        var rel = U.rad(i.bearing_deg) - snap.ship.heading;
        var m = /\(([NESW][NESW by]*)\)/.exec(i.known || "");
        var k = m ? U.POINTS.indexOf(m[1].trim()) : -1;
        return { at: [i.estimate_m * Math.cos(rel), i.estimate_m * Math.sin(rel)], heading: k >= 0 ? k * U.POINT - snap.ship.heading : rel + Math.PI / 2 };
      });
  }

  // The coast experiment (the pilot's branch only): `&coast=1` or the key c, with the WebGL view.
  // A piece of real coast (client/coast-cartagena.json, its licence beside it: Cartagena's
  // approaches, the chart's own line lifted by open elevation data), laid at its place from her
  // reckoned position, the snapshot serving the page no other: where the reckoning is out, the
  // land is drawn out with it. In the scene's perspective and haze. Nothing where no reckoning is
  // served (on the plane).
  var COAST_FILE = "/client/coast-cartagena.json";

  function coastOf(snap) {
    if (!glView.coastData) {
      if (!glView.coastAsked) {
        glView.coastAsked = true;
        fetch(COAST_FILE)
          .then(function (r) { return r.ok ? r.json() : null; })
          .then(function (d) {
            glView.coastData = d;
            if (!d) return;
            // the heights' licence asks its notice wherever they are shown
            note("The coast's heights: " + d.attribution + ".");
            drawShip();
          })
          .catch(function () {});
      }
      return null;
    }
    var c = glView.coastOpts || (glView.coastOpts = { data: glView.coastData });
    c.heading = snap.ship.heading;
    // at its true place from her where the pilot's server serves it (V-g17), else by her
    // reckoning
    var served = pilotShips.data && pilotShips.data.coast;
    if (served) {
      c.from = [served.north_m, served.east_m];
      c.here = null;
      return c;
    }
    var rk = snap.reckoning;
    if (!rk || typeof rk.lat_deg !== "number" || typeof rk.lon_deg !== "number") return null;
    c.from = null;
    c.here = { lat: rk.lat_deg, lon: rk.lon_deg };
    return c;
  }

  // The ships in sight as themselves (the pilot's branch only, experiment (e); the owner's V-g16
  // and V-g17): `&ships=1` or the key e, with the WebGL view and a server started with
  // `--pilot-ships` (`freesail.ui.pilot_ships`). Each sail in sight drawn from her own ship's
  // drawing (`/api/pilot/ships/<id>/graph`, asked once) by the skeleton's own code, with what the
  // deck can see of her (`/api/pilot/ships`, asked once a snapshot), at her true place from her
  // at any range; less of her with distance (her lines within SHIPS_LINES_M, her flags within
  // SHIPS_FLAGS_M, her flags as cloth within SHIPS_CLOTH_M: judgement); her own rounds' flashes
  // and smoke; her lanterns by her served lights. The coast at its true place from her where the
  // server serves it. In the scene's perspective and haze; `&scene=1`'s stand-ins when it is off.
  var SHIPS_MAX = 4, SHIPS_LINES_M = 1500, SHIPS_FLAGS_M = 4000, SHIPS_CLOTH_M = 1000;
  var pilotShips = { data: null, asking: false, missing: false, graphs: {}, getting: {}, kept: {}, firings: {}, asked: 0, ms: 0, bytes: 0 };

  /** The ships in sight asked of the server, one asking at a time. */
  function askShips() {
    if (pilotShips.missing && !pilotShips.said && (glView.ships || glView.coast)) {
      pilotShips.said = true;
      note("The server serves no ships in sight (it was started without --pilot-ships): they are not drawn as themselves.");
    }
    if (pilotShips.asking || pilotShips.missing) return;
    pilotShips.asking = true;
    var t0 = root.performance.now();
    fetch("/api/pilot/ships")
      .then(function (r) {
        return r.ok ? r.text() : null;
      })
      .then(function (text) {
        pilotShips.asking = false;
        if (text === null) {
          // said once the ships in sight or the coast are asked for; her lights alone, quietly
          pilotShips.missing = true;
          askShips();
          return;
        }
        pilotShips.ms = root.performance.now() - t0;
        pilotShips.bytes = text.length;
        takeShips(JSON.parse(text));
        drawShip();
        startAction();
        startCloth();
      })
      .catch(function () {
        pilotShips.asking = false;
      });
  }

  /** What the server says of the ships in sight: each one's drawing asked once, and her rounds
   *  fired since the last asking, rippled along her guns as hers are. */
  function takeShips(d) {
    var was = {};
    ((pilotShips.data && pilotShips.data.ships) || []).forEach(function (s) {
      was[s.id] = s;
    });
    d.ships.forEach(function (s) {
      // what is served of her, her snapshot's tick left out, read once an asking
      var served = Object.assign({}, s.snap);
      delete served.tick;
      s.seen = JSON.stringify(served);
      var g = pilotShips.graphs[s.id];
      if (!g && !pilotShips.getting[s.id]) {
        pilotShips.getting[s.id] = true;
        fetch("/api/pilot/ships/" + encodeURIComponent(s.id) + "/graph")
          .then(function (r) {
            return r.ok ? r.json() : null;
          })
          .then(function (graph) {
            pilotShips.graphs[s.id] = graph;
            drawShip();
          })
          .catch(function () {
            pilotShips.getting[s.id] = false;
          });
      }
      var old = was[s.id];
      var fresh = old && old.snap.tick <= s.snap.tick ? P.firingsBetween(old.snap, s.snap) : [];
      if (g && fresh.length) ripple(fresh, g.guns, glView.on && (glView.flash || glView.smoke));
      pilotShips.firings[s.id] = (pilotShips.firings[s.id] || [])
        .filter(function (f) {
          return s.snap.tick - f.tick <= P.constants.PLUME_LIFE_S;
        })
        .concat(fresh);
    });
    pilotShips.data = d;
    pilotShips.asked++;
  }

  /** The ships in sight for the WebGL's `others`, nearest first: each one's skeleton and mesh
   *  made anew as a snapshot of her comes (or the detail asked of her changes). */
  function shipsIn(snap, at) {
    var d = pilotShips.data;
    if (!d) return [];
    var out = [], t = at !== undefined ? at : gameNow(snap);
    d.ships.slice(0, SHIPS_MAX).forEach(function (s) {
      var g = pilotShips.graphs[s.id];
      if (!g || g.undrawn) return;
      var lines = s.range_m <= SHIPS_LINES_M, flags = s.range_m <= SHIPS_FLAGS_M, cloth = glView.cloth && s.range_m <= SHIPS_CLOTH_M;
      // made anew only when what is served of her changes (`takeShips`' `seen`), not at every
      // snapshot: a far ship's copy stands as it was from one snapshot to the next
      var key = [lines, flags, cloth, glView.aback, s.seen].join("|");
      var k = pilotShips.kept[s.id];
      if (!k || k.key !== key) {
        var t0 = root.performance.now();
        var sk = P.buildSkeleton(g, s.snap);
        var t1 = root.performance.now();
        var mesh = root.ShipGL.meshOf(sk, { noLines: !lines, noFlags: !flags || cloth, aback: glView.aback });
        k = pilotShips.kept[s.id] = { key: key, skeleton: sk, mesh: mesh, ms: { skeleton: t1 - t0, mesh: root.performance.now() - t1 }, made: ((k && k.made) || 0) + 1 };
      }
      var o = { key: s.id, skeleton: k.skeleton, mesh: k.mesh, heel: s.heel, heading: s.heading, at: s.at, lanterns: s.lights && s.lights !== "none" ? s.lights : null, served: s };
      // for riding the seaway (experiment (h)): her roll period, length and speed as served
      o.rollS = s.roll_period_s;
      o.lengthM = s.length_m;
      o.speed = (s.snap.ship && s.snap.ship.speed_through_water) || 0;
      if (cloth) o.cloth = { t: t, wall: at !== undefined ? 0 : root.performance.now() / 1000, angle: s.snap.wind.apparent_angle || 0, speed: s.snap.wind.apparent_speed || 0 };
      out.push(o);
    });
    return out;
  }

  /** A ship's flashes alive at `t` from her rounds `fs` (her graph `g`, her snapshot `sn`), in
   *  her own axes, or, for a ship in sight `o`, taken into the followed ship's (her heel `heel`). */
  function flashesFor(o, fs, g, sn, t, heel) {
    if (!fs.length || !g) return [];
    var charge = {};
    (g.guns || []).forEach(function (gg) {
      charge[gg.id] = gg.charge_lb;
    });
    return P.effects(g, sn, fs, t, {})
      .figures.filter(function (f) {
        return f.cls === "flash";
      })
      .map(function (f) {
        var round = fs[Number(f.id.split(".")[1])];
        var left = 1 - (t - round.tick) / P.constants.FLASH_S;
        return { at: o ? root.ShipGL.intoHers(f.at, o, heel) : f.at, radius: f.radius, strength: left * left * ((charge[round.gun] || 6) / 6) };
      });
  }

  /** A ship's rounds whose smoke may be alive, read once from each one's plume (`smokeIn`), in
   *  her own axes, or, for a ship in sight `o`, taken into the followed ship's. */
  function roundsFor(o, fs, g, sn, heel) {
    var out = [];
    if (!fs.length || !g) return out;
    var wind = sn.wind || {};
    var drift = P.windVector(wind.apparent_angle || 0).map(function (v) {
      return v * (wind.apparent_speed || 0);
    });
    var charge = {};
    (g.guns || []).forEach(function (gg) {
      charge[gg.id] = gg.charge_lb;
    });
    fs.forEach(function (f) {
      if (!f.smokeFrom) {
        var plume = P.effects(g, sn, [f], f.tick + 1, {}).figures.filter(function (x) {
          return x.cls === "plume";
        })[0];
        if (!plume) return;
        var go = [plume.centre[0] - drift[0], plume.centre[1] - drift[1], plume.centre[2] - drift[2]];
        var n = Math.sqrt(go[0] * go[0] + go[1] * go[1] + go[2] * go[2]) || 1;
        var seed = 0;
        ((o ? o.key : "") + String(f.gun)).split("").forEach(function (ch) {
          seed = (seed * 31 + ch.charCodeAt(0)) % 9973;
        });
        f.smokeFrom = { muzzle: plume.origin, dir: [go[0] / n, go[1] / n, go[2] / n], scale: Math.pow((charge[f.gun] || 6) / 6, 1 / 3), seed: ((seed + f.tick * 7.31) % 1000) / 10 };
      }
      var k = f.smokeFrom;
      out.push({ tick: f.tick, muzzle: o ? root.ShipGL.intoHers(k.muzzle, o, heel) : k.muzzle, dir: o ? root.ShipGL.intoHers(k.dir, o, heel, true) : k.dir, scale: k.scale, seed: k.seed });
    });
    return out;
  }

  /** The ships in sight's flashes alive now, in her own axes (`ShipGL.intoHers`). */
  function othersFlashes(snap, others, at) {
    var t = at !== undefined ? at : gameNow(snap), out = [];
    others.forEach(function (o) {
      out = out.concat(flashesFor(o, pilotShips.firings[o.key] || [], pilotShips.graphs[o.key], o.served.snap, t, snap.ship.heel));
    });
    return out;
  }

  /** The ships in sight's rounds whose smoke may be alive, in her own axes, read once from each
   *  one's plume as hers are (`smokeIn`). */
  function othersRounds(snap, others) {
    var out = [];
    others.forEach(function (o) {
      out = out.concat(roundsFor(o, pilotShips.firings[o.key] || [], pilotShips.graphs[o.key], o.served.snap, snap.ship.heel));
    });
    return out;
  }

  // The night signals (the pilot's branch only, experiment (g), the owner's V-g21): with the
  // WebGL view, the signals of the night's book, the fog's and the private signal and its reply
  // that she and each ship in sight have made and not hauled down, as the pilot's server serves
  // them (`own.signals`, each ship's `signals`; the 2026-11-11 viewer ruling served no ship's
  // signals but her own, and this serves the others' as V-g16 and V-g21 ask), drawn from their
  // words (`ShipGL.nightShow`) on the game's clock from each one's breaking out: with the light,
  // the lanterns in their figure, the rockets and the false fires; with the flashes, the guns'
  // flashes; with the smoke, the guns' and the fires' smoke. A signal gun is the next of her lee
  // side's guns, fore to aft (judgement: guns fired to leeward); a rocket and a false fire from
  // her lee quarter.
  var nightKept = {};

  /** One ship's night signals at `t`: her lanterns, rockets' and fires' flashes, and the guns
   *  fired, in her own axes (or, for a ship in sight `o`, the followed ship's); `alive` while
   *  any of them is yet to come or still burning. */
  function nightOfShip(o, signals, skeleton, g, sn, t, heel, out) {
    if (!signals || !signals.length || !skeleton) return;
    var drift = P.windVector((sn.wind || {}).apparent_angle || 0);
    var side = drift[1] >= 0 ? 1 : -1;
    var lee = ((g && g.guns) || [])
      .filter(function (gg) {
        return (gg.side === "starboard" ? 1 : gg.side === "larboard" || gg.side === "port" ? -1 : 0) === side;
      })
      .sort(function (a, b) {
        return b.x_m - a.x_m;
      });
    var into = function (p) {
      return o ? root.ShipGL.intoHers(p, o, heel) : p;
    };
    signals.forEach(function (sig) {
      // kept by the hoist's key, its breaking out and its words, as the server serves them
      var id = [o ? o.key : "her", sig.key, sig.breaks_out, sig.shown].join("|");
      var k = nightKept[id];
      if (!k) {
        var num = 0;
        id.split("").forEach(function (ch) {
          num = (num * 31 + ch.charCodeAt(0)) % 9973;
        });
        k = nightKept[id] = { show: root.ShipGL.nightShow(sig.shown), num: num, firings: {} };
      }
      k.seen = t;
      var show = k.show, s = t - sig.breaks_out;
      var G = root.ShipGL, last = Math.max.apply(null, [0].concat(show.guns, show.rockets.map(function (r) { return r + G.ROCKET_S; }), show.fires.map(function (f) { return f.t + G.FALSE_FIRE_S; })));
      if (s < last + P.constants.PLUME_LIFE_S || show.every) out.alive = true;
      out.unread = out.unread.concat(show.unread);
      if (glView.light) {
        root.ShipGL.signalLampsOf(skeleton, show, s).forEach(function (p) {
          out.lamps.push(into(p));
        });
        root.ShipGL.signalFlashesOf(skeleton, show, s, side, k.num).forEach(function (f) {
          out.flashes.push({ at: into(f.at), radius: f.radius, strength: f.strength, colour: f.colour, glowOnly: f.glowOnly });
        });
      }
      if (glView.smoke) {
        root.ShipGL.signalSmokeOf(skeleton, show, side, k.num).forEach(function (r) {
          if (s - r.dt < 0 || s - r.dt > P.constants.PLUME_LIFE_S) return;
          out.rounds.push({ tick: sig.breaks_out + r.dt, muzzle: into(r.muzzle), dir: o ? root.ShipGL.intoHers(r.dir, o, heel, true) : r.dir, scale: r.scale, seed: r.seed });
        });
      }
      if ((glView.flash || glView.smoke) && lee.length && show.guns.length) {
        // the guns of the signal, and of its repeats, whose flash or smoke may be alive now
        var fired = [];
        var from = show.every ? Math.max(0, Math.floor((s - P.constants.PLUME_LIFE_S - last) / show.every)) : 0;
        var to = show.every ? Math.max(0, Math.floor(s / show.every)) : 0;
        for (var rep = from; rep <= to; rep++) {
          show.guns.forEach(function (gt, i) {
            var at = rep * show.every + gt;
            if (s < at || s - at > P.constants.PLUME_LIFE_S) return;
            var fk = rep + ":" + i;
            fired.push(k.firings[fk] || (k.firings[fk] = { gun: lee[(rep * show.guns.length + i) % lee.length].id, tick: sig.breaks_out + at }));
          });
        }
        if (glView.flash) out.flashes = out.flashes.concat(flashesFor(o, fired, g, sn, t, heel));
        if (glView.smoke) out.rounds = out.rounds.concat(roundsFor(o, fired, g, sn, heel));
        out.guns += fired.length;
      }
    });
  }

  /** Her night signals and the ships in sight's, now: {lamps, flashes, rounds, guns, alive,
   *  unread}, in her own axes. */
  function nightIn(snap, skeleton, ships, at) {
    var d = pilotShips.data, t = at !== undefined ? at : gameNow(snap);
    var out = { lamps: [], flashes: [], rounds: [], guns: 0, alive: false, unread: [], signals: 0 };
    if (!d) return out;
    var own = (d.own && d.own.signals) || [];
    out.signals += own.length;
    nightOfShip(null, own, skeleton, state.ship, snap, t, snap.ship.heel, out);
    (ships || []).forEach(function (o) {
      var sigs = o.served && o.served.signals;
      if (!sigs || !sigs.length) return;
      out.signals += sigs.length;
      nightOfShip(o, sigs, o.skeleton, pilotShips.graphs[o.key], o.served.snap, t, snap.ship.heel, out);
    });
    // what was kept of a signal no longer served let go (the live view's alone: a picture
    // drawn at another moment lets nothing go)
    if (at === undefined) {
      Object.keys(nightKept).forEach(function (id) {
        if (nightKept[id].seen !== t) delete nightKept[id];
      });
    }
    return out;
  }

  /** Whether a round of a ship in sight still flashes or smokes at `t`. */
  function othersAlive(t) {
    return Object.keys(pilotShips.firings).some(function (id) {
      return pilotShips.firings[id].some(function (f) {
        return t - f.tick <= P.constants.PLUME_LIFE_S;
      });
    });
  }

  function hazeOf(snap) {
    var w = snap.weather, nm = w && typeof w.visibility_miles === "number" && w.visibility_miles > 0 ? w.visibility_miles : SCENE_VISIBILITY_NM;
    return (nm * 1852) / 3.912;
  }

  /** The sun along a unit vector in her own axes (x ahead, y to starboard, z up), or null. */
  function sunVector(snap) {
    var s = glView.sun;
    if (!s) {
      var rk = snap.reckoning, lat = rk && typeof rk.lat_deg === "number" ? rk.lat_deg : 50;
      var east = typeof snap.ship.x === "number" ? snap.ship.x / (111120 * Math.max(Math.cos(U.rad(lat)), 1e-9)) : 0;
      s = root.ShipGL.sunAt(snap.ship_time, lat, east);
      if (!s) return null;
    }
    var rel = s.azimuth - snap.ship.heading, ce = Math.cos(s.elevation);
    return [Math.cos(rel) * ce, Math.sin(rel) * ce, Math.sin(s.elevation)];
  }

  function sketchOf(text) {
    var n = String(text || "").split(",").map(Number);
    if (n.length < 2 || isNaN(n[0]) || isNaN(n[1])) return null;
    var b = U.rad(n[1]);
    return { at: [n[0] * Math.cos(b), n[0] * Math.sin(b)], eye: n.length > 2 && n[2] > 0 ? n[2] : 150, turn: n.length > 3 ? U.rad(n[3]) || 0 : 0 };
  }

  function drawShipGL(snap, facing, outs, info) {
    if (!root.ShipGL) return false;
    var canvas = glView.canvas || (glView.canvas = $("ship-gl"));
    if (!canvas) return false;
    // laid over the view's own box, within the panel's border
    var holder = canvas.parentNode, panel = holder.getBoundingClientRect(), r = svg.getBoundingClientRect();
    var dpr = root.devicePixelRatio || 1;
    canvas.style.left = r.left - panel.left - holder.clientLeft + "px";
    canvas.style.top = r.top - panel.top - holder.clientTop + "px";
    canvas.style.width = r.width + "px";
    canvas.style.height = r.height + "px";
    // its buffer sized only when the size changes: setting it, even to the same, makes it anew
    var cw = Math.max(1, Math.round(r.width * dpr)), ch = Math.max(1, Math.round(r.height * dpr));
    if (canvas.width !== cw) canvas.width = cw;
    if (canvas.height !== ch) canvas.height = ch;
    var t0 = root.performance.now();
    var same = !outs && glView.snap === snap && glView.skeleton && glView.meshCloth === glView.cloth && glView.meshAback === glView.aback;
    var skeleton = same ? glView.skeleton : P.buildSkeleton(state.ship, snap, outs ? { outs: outs } : null);
    var t1 = root.performance.now();
    var mesh = same ? glView.mesh : root.ShipGL.meshOf(skeleton, { noFlags: glView.cloth, aback: glView.aback });
    var t2 = root.performance.now();
    var k = glView.sketch;
    var others = k ? [{ skeleton: skeleton, mesh: mesh, heel: snap.ship.heel, heading: k.turn, at: k.at }] : null;
    var eye = k ? k.eye : 0, haze = 0;
    var ships = !k && glView.ships ? shipsIn(snap) : null;
    if (!k && (glView.scene || glView.coast || glView.ships)) {
      if (ships) others = ships;
      else if (glView.scene) {
        others = strangersOf(snap).map(function (o) {
          return { skeleton: skeleton, mesh: mesh, heel: 0, heading: o.heading, at: o.at };
        });
      }
      eye = SCENE_EYE_M;
      haze = hazeOf(snap);
    }
    var coast = !k && glView.coast ? coastOf(snap) : null;
    var light = glView.light ? sunVector(snap) : null;
    var orbit = glView.orbit ? glView.cam || (orbitHome(), glView.cam) : null;
    if (orbit) {
      eye = 0;
      haze = hazeOf(snap);
    }
    var flashes = glView.flash ? flashesOf(snap) : null, smoke = glView.smoke ? smokeIn(snap) : null;
    var rounds = [];
    if (ships && ships.length) {
      // the ships in sight's own flashes and smoke, with hers
      if (flashes) flashes = flashes.concat(othersFlashes(snap, ships));
      if (glView.smoke) rounds = othersRounds(snap, ships);
    }
    // the night signals, hers and the ships in sight's (experiment (g))
    var tn = root.performance.now();
    var night = glView.light || glView.flash || glView.smoke ? nightIn(snap, skeleton, ships) : null;
    if (night) {
      if (night.flashes.length) flashes = (flashes || []).concat(night.flashes);
      rounds = rounds.concat(night.rounds);
      night.ms = root.performance.now() - tn;
    }
    glView.night = night;
    glView.nightAlive = !!(night && night.alive);
    if (rounds.length) smoke = smoke ? { rounds: smoke.rounds.concat(rounds), t: smoke.t, drift: smoke.drift } : { rounds: rounds, t: gameNow(snap), drift: airDrift(snap) };
    // the seaway (experiment (h)): her roll on her heel, the ships in sight riding the same
    // water; her heave and theirs and the waves in the orbit's sea alone, whose water is drawn
    // about them (the fixed view's band has no water at her side to heave against)
    var heel = snap.ship.heel, heave = 0, waves = null, sw = glView.sea ? seawayNow(snap) : null;
    glView.seaway = null;
    if (sw) {
      var ts = root.performance.now(), tg = gameNow(snap), m = root.ShipGL.seawayAt(sw, tg);
      heel += m.roll;
      heave = orbit ? m.heave : 0;
      waves = m.waves;
      if (ships && others === ships) others = ridden(sw, ships, tg, !!orbit);
      glView.clothAt = tg;
      glView.seaway = { t: tg, roll: m.roll, heave: m.heave, rate: m.rate, waves: sw.waves.length, ms: root.performance.now() - ts };
    }
    var made = root.ShipGL.render(canvas, skeleton, facing, heel, { mesh: mesh, pxRatio: dpr, others: others, eye: eye, haze: haze, light: light, lanterns: herLanterns(), signalLamps: night ? night.lamps : null, coast: coast, orbit: orbit, wind: snap.wind ? snap.wind.mean_speed : 0, flashes: flashes, smoke: smoke, cloth: glView.cloth ? clothIn(snap) : null, shadow: glView.shadow, lightOthers: !!ships, heave: heave, waves: waves });
    if (!made) {
      if (!glView.said) note("This browser gives no WebGL2; the ship is drawn as before.");
      glView.said = true;
      glView.on = false;
      return false;
    }
    glView.snap = outs ? null : snap;
    glView.clothAt = gameNow(snap); // the game's clock as drawn: a frame draws again only as it moves
    glView.skeleton = outs ? null : skeleton;
    glView.mesh = outs ? null : made.mesh;
    glView.meshCloth = glView.cloth;
    glView.meshAback = glView.aback;
    root.ShipView.render(svg, { figures: [], bounds: made.bounds }, info);
    svg.style.background = made.light ? made.light.sky : "";
    var skyRect = svg.querySelector(".sky");
    if (skyRect && made.light) skyRect.style.fill = made.light.sky;
    // orbiting, the WebGL draws the sky and the sea, and the SVG, with its caption alone, lies
    // over it
    svg.style.position = made.orbit ? "relative" : "";
    svg.style.zIndex = made.orbit ? "1" : "";
    if (made.orbit) {
      // kept within its limits
      glView.cam.tilt = made.orbit.tilt;
      glView.cam.zoom = made.orbit.zoom;
      if (!glView.orbitSaid) note("The view orbits: drag to turn it round her and tilt it, the wheel to come nearer or go farther, a double-click for her lee side again; w holds its bearing to the world as she turns under it, or lets it turn with her again.");
      glView.orbitSaid = true;
      svg.style.background = "transparent";
      Array.prototype.forEach.call(svg.querySelectorAll(".sky, .sea, .sea-line, .effects"), function (e) {
        e.style.display = "none";
      });
    }
    canvas.hidden = false;
    made.ms.skeleton = t1 - t0;
    made.ms.mesh = t2 - t1;
    glView.last = made.ms;
    return true;
  }

  // -- the action between snapshots (package 81, Design-ViewerAction.md §4, §6) -----------

  // The smoke as particles (the pilot's branch only): `&smoke=1` or the key s, with the WebGL
  // view. Each round's smoke a cloud of puffs in the WebGL (`ShipGL.render`'s `smoke`), let go
  // from the muzzle along the barrel, rising, growing, drifting with the served apparent wind and
  // thinning over the action's plume's life; drawn among her sails and hull by their depth, the
  // SVG's plume left out. The rounds of one tick are rippled as the flashes' are, with either
  // switch.

  /** The rounds whose smoke may be alive, for the WebGL: each with its moment, its muzzle (ship
   *  coordinates), its barrel's direction, its charge's scale and a number of its own, read once
   *  from the action's plume (`effects`) a second after it; the clock now; the air's drift. */
  /** The air's drift past her: the served apparent wind, as a way and a speed. */
  function airDrift(snap) {
    var wind = snap.wind || {};
    return P.windVector(wind.apparent_angle || 0).map(function (v) {
      return v * (wind.apparent_speed || 0);
    });
  }

  function smokeIn(snap, at) {
    var A = state.action;
    if (!A.firings.length || !state.ship) return null;
    var t = at !== undefined ? at : gameNow(snap);
    var drift = airDrift(snap);
    var charge = {};
    (state.ship.guns || []).forEach(function (g) {
      charge[g.id] = g.charge_lb;
    });
    var rounds = [];
    A.firings.forEach(function (f) {
      if (!f.smokeFrom) {
        var plume = P.effects(state.ship, snap, [f], f.tick + 1, {}).figures.filter(function (g) {
          return g.cls === "plume";
        })[0];
        if (!plume) return;
        // a second out, the plume's centre is its throw along the barrel and a second's drift
        var go = [plume.centre[0] - drift[0], plume.centre[1] - drift[1], plume.centre[2] - drift[2]];
        var n = Math.sqrt(go[0] * go[0] + go[1] * go[1] + go[2] * go[2]) || 1;
        var seed = 0;
        String(f.gun).split("").forEach(function (ch) {
          seed = (seed * 31 + ch.charCodeAt(0)) % 9973;
        });
        f.smokeFrom = { muzzle: plume.origin, dir: [go[0] / n, go[1] / n, go[2] / n], scale: Math.pow((charge[f.gun] || 6) / 6, 1 / 3), seed: ((seed + f.tick * 7.31) % 1000) / 10 };
      }
      var k = f.smokeFrom;
      rounds.push({ tick: f.tick, muzzle: k.muzzle, dir: k.dir, scale: k.scale, seed: k.seed });
    });
    return { rounds: rounds, t: t, drift: drift };
  }

  // The sails held by her masts (the pilot's branch only): `&aback=1` or the key a, with the
  // WebGL view. A sail whose belly would carry its cloth through a mast (a square sail aback; the
  // bowsprit and jib boom alike) lies against the mast instead, falling away behind it beside it
  // (`ShipGL.meshOf`'s `aback`). Her mesh is made anew when it is turned.

  // The sun's shadows (the pilot's branch only): `&shadow=1` or the key h, with the WebGL view and
  // the light (`&light=1` or u): her faces' shadows on herself, on the smoke and, in the orbit, on
  // the sea (`ShipGL.render`'s `shadow`); nothing without the light.

  // The flags as cloth (the pilot's branch only): `&cloth=1` or the key b, with the WebGL view.
  // Each flag she shows (her colours, her signals' hoists, her flags while she is dressed) at
  // its served place and size, as cloth in the served apparent wind (`ShipGL.render`'s `cloth`),
  // in place of the flat flag; on the game's clock, as the action's flashes and smoke are: still
  // while it is held, and drawn anew each frame while it runs.

  // The page's clock (the owner's V-g36), which the pilot's flashes, smoke, cloth, night signals,
  // sea and guns all draw by: the game's time carried on between snapshots at the rate the
  // snapshots come at and eased toward them, never clamped, so that a snapshot that comes late
  // does not stop it (today's `clockAt` runs at the clock's compression, stops at the next
  // snapshot's tick and waits for it).
  // - Its rate: the game's seconds a real second between the snapshots' arrivals, each new pair
  //   weighed in by CLOCK_RATE_WEIGHT; the compression at first, again after a hold or a change
  //   of compression (a server that cannot keep up runs slower than its compression).
  // - It runs CLOCK_LAG_S of real time behind the newest snapshot's clock, so that a snapshot up
  //   to that late is in hand before its time is drawn, and its rounds are drawn from their
  //   start (judgement).
  // - It gains on that clock, or falls back toward it, by its error over CLOCK_EASE_S of real
  //   time, at between CLOCK_RATE's half and one and a half times the compression, never
  //   backward; it steps, forward or back, only to an error beyond three snapshots' ticks or two
  //   real seconds' (a new game, the clock moved on by hand).
  // - Held, it runs on to the held tick at half the compression and stops there.
  var CLOCK_LAG_S = 0.1, CLOCK_EASE_S = 1, CLOCK_RATE = [0.5, 1.5], CLOCK_RATE_WEIGHT = 0.3;
  var pageClock = { t: null, ms: null, rate: null, comp: null, tick: null, arrived: null };

  /** The game's clock now, in seconds, as the pilot draws it (above). */
  function gameNow(snap) {
    var d = state.driver || {}, C = pageClock, now = performance.now(), arrived = state.action.arrived;
    var comp = d.compression || 1, every = d.snapshot_every || 1, least = CLOCK_RATE[0] * comp, most = CLOCK_RATE[1] * comp;
    if (!d.running || C.comp !== comp) {
      C.rate = comp;
      C.comp = comp;
      C.tick = null;
    }
    if (d.running && arrived !== C.arrived) {
      // a snapshot come since the last frame: the rate the game has run at since the one before
      if (C.tick !== null && snap.tick > C.tick && arrived > C.arrived) {
        var seen = (snap.tick - C.tick) / ((arrived - C.arrived) / 1000);
        C.rate = Math.min(Math.max(C.rate + (seen - C.rate) * CLOCK_RATE_WEIGHT, least), most);
      }
      C.tick = snap.tick;
      C.arrived = arrived;
    }
    var target = d.running ? snap.tick + ((now - arrived) / 1000 - CLOCK_LAG_S) * C.rate : snap.tick;
    if (C.t === null || Math.abs(target - C.t) > Math.max(3 * every, 2 * comp)) {
      C.t = target;
      C.ms = now;
      return C.t;
    }
    var dt = (now - C.ms) / 1000;
    C.ms = now;
    if (!d.running) {
      C.t = C.t < snap.tick ? Math.min(C.t + least * Math.max(dt, 0), snap.tick) : snap.tick;
      return C.t;
    }
    if (dt <= 0) return C.t;
    C.t += Math.min(Math.max(C.rate + (target - C.t) / CLOCK_EASE_S, least), most) * dt;
    return C.t;
  }

  function clothIn(snap) {
    var wind = snap.wind || {};
    var t = gameNow(snap);
    glView.clothAt = t;
    return { t: t, wall: performance.now() / 1000, angle: wind.apparent_angle || 0, speed: wind.apparent_speed || 0 };
  }

  /** A frame of the cloth, or of the night signals while one of them is yet to come or still
   *  burning (experiment (g)), while the game's clock has moved since the last and nothing of
   *  the action is drawing her. */
  function clothFrame() {
    glView.clothRaf = null;
    if (!glView.on || !(glView.cloth || glView.nightAlive || glView.sea)) return;
    var snap = state.snapshot;
    if (state.action.raf === null && snap && gameNow(snap) !== glView.clothAt) drawShip();
    glView.clothRaf = requestAnimationFrame(clothFrame);
  }

  function startCloth() {
    if (glView.clothRaf === null && glView.on && (glView.cloth || glView.nightAlive || glView.sea) && typeof requestAnimationFrame === "function") {
      glView.clothRaf = requestAnimationFrame(clothFrame);
    }
  }

  /** What the new snapshot says happened since the last: the rounds fired, stamped with its
   *  tick, and the guns run out; what has burnt out is let go. */
  function noteAction(prev, snap) {
    var A = state.action;
    A.arrived = performance.now();
    if (!prev || !snap || !snap.guns || prev.tick > snap.tick) {
      A.firings = [];
      A.runs = {};
      return;
    }
    var fresh = P.firingsBetween(prev, snap);
    A.firings = A.firings
      .filter(function (f) {
        return snap.tick - f.tick <= P.constants.PLUME_LIFE_S;
      })
      .concat(rolled(ripple(fresh, null, glView.on && (glView.flash || glView.smoke)), snap));
    var was = {};
    (prev.guns || []).forEach(function (g) {
      was[g.id] = g.state;
    });
    snap.guns.forEach(function (g) {
      if (g.state === "run out" && was[g.id] === "run in") A.runs[g.id] = snap.tick;
    });
    Object.keys(A.runs).forEach(function (id) {
      if (snap.tick - A.runs[id] > P.constants.RUN_OUT_S) delete A.runs[id];
    });
  }

  /** One frame of the action: the clock between snapshots, the guns that move redrawn with the
   *  ship, the flash and the smoke in their layers; it runs only while something is alive. */
  function actionFrame() {
    var A = state.action;
    A.raf = null;
    var snap = state.snapshot;
    if (!state.ship || !snap || !svg) return;
    var d = state.driver || {};
    // the pilot's view on the page's clock (V-g36), today's on `clockAt` as before
    var t = glView.on ? gameNow(snap) : P.clockAt(snap.tick, A.arrived, performance.now(), d.compression, d.running, d.snapshot_every);
    var e = P.effects(state.ship, snap, A.firings, t, A.runs);
    var moving = Object.keys(e.moving).length > 0;
    // the flashes' lights and the smoke's puffs in the WebGL: drawn every frame while one is
    // alive, and once after
    var gl = glView.on && glView.flash, smoky = glView.on && glView.smoke;
    var flashing = gl && e.figures.some(function (f) {
      return f.cls === "flash";
    });
    var smoking = smoky && e.figures.some(function (f) {
      return f.cls === "plume";
    });
    // the pilot's flashes, smoke and cloth are the game's, drawn anew only as its clock moves;
    // the ships in sight's rounds too (experiment (e))
    var ticking = t !== A.lastT;
    A.lastT = t;
    var clothing = glView.on && glView.cloth && t !== glView.clothAt;
    var others = glView.on && glView.ships && (glView.flash || glView.smoke) && othersAlive(t);
    if (moving || A.wasMoving || (ticking && (flashing || A.wasFlashing || smoking || A.wasSmoking || others || A.wasOthers)) || clothing) drawShip(moving ? e.moving : null);
    A.wasMoving = moving;
    A.wasFlashing = flashing;
    A.wasSmoking = smoking;
    A.wasOthers = others;
    var shown = e.figures.filter(function (f) {
      return !(gl && f.cls === "flash") && !(smoky && f.cls === "plume");
    });
    root.ShipView.renderEffects(svg, P.projectEffects(shown, A.facing, A.heel));
    // on the page's clock a round can be in hand before its time: the frames run on to it
    var coming = glView.on && A.firings.some(function (f) {
      return f.tick > t;
    });
    if (e.alive || others || coming) A.raf = requestAnimationFrame(actionFrame);
  }

  function startAction() {
    if (state.action.raf === null && typeof requestAnimationFrame === "function") {
      state.action.raf = requestAnimationFrame(actionFrame);
    }
  }

  function followedId(snap) {
    var f = snap && snap.driver && snap.driver.followed;
    return f && f.id ? String(f.id) : null;
  }

  function shipTitle(graph) {
    return graph.name + (graph.rig ? " (" + graph.rig + ")" : "");
  }

  /** The followed hull's drawing taken from the server when the drivers follow another hull
   *  (package 109): her graph, her name and her rig; or, where she cannot be drawn as she
   *  stands (a hull asleep, a boat, no spars), the words that say so and no drawing. */
  function takeFollowedShip(id) {
    if (state.shipFetching === id) return;
    state.shipFetching = id;
    fetch("/api/ship")
      .then(function (r) {
        return r.ok ? r.json() : null;
      })
      .then(function (graph) {
        state.shipFetching = null;
        if (followedId(state.snapshot) !== id) return; // followed elsewhere since: asked again
        state.shipFor = id;
        state.shipUndrawn = !!(graph && graph.undrawn);
        if (graph && graph.undrawn) {
          state.ship = null;
          if (svg) while (svg.firstChild) svg.removeChild(svg.firstChild);
          $("ship-name").textContent = graph.name + ": " + graph.undrawn;
          document.title = "FreeSail · " + graph.name;
          return;
        }
        if (!graph) return;
        state.ship = graph;
        $("ship-name").textContent = shipTitle(graph);
        document.title = "FreeSail · " + graph.name;
        drawShip();
      })
      .catch(function () {
        state.shipFetching = null;
      });
  }

  function onSnapshot(snap) {
    noteAction(state.snapshot, snap);
    holdBearing(state.snapshot, snap);
    state.snapshot = snap;
    if (snap.driver) state.driver = snap.driver;
    var followed = followedId(snap);
    if (followed && state.shipFor !== null && followed !== state.shipFor) takeFollowedShip(followed);
    if (!state.ship && snap.ship && !state.shipUndrawn) {
      // a world with no ship of the player's (package 82): the name says what is followed
      $("ship-name").textContent = snap.observer ? "no ship followed (the observer's view)" : snap.ship.name;
    }
    root.Instruments.render(snap);
    seaMap.record(snap);
    seaMap.draw(snap);
    drawShip();
    startAction();
    if (glView.on && (glView.ships || glView.coast || glView.light || glView.sea)) askShips(); // the pilot's (e), V-g17, (g), (h)
    updateDriverButtons();
  }

  function updateDriverButtons() {
    var d = state.driver;
    $("btn-go").classList.toggle("active", !!d.running);
    $("btn-hold").classList.toggle("active", !d.running);
    var buttons = document.querySelectorAll("[data-time]");
    Array.prototype.forEach.call(buttons, function (b) {
      b.classList.toggle("active", Number(b.getAttribute("data-time")) === Number(d.compression));
    });
    var ease = $("opt-ease-on-station");
    if (ease && document.activeElement !== ease) ease.checked = !!d.ease_on_station;
  }

  // -- the server ------------------------------------------------------------------

  function connect() {
    var proto = location.protocol === "https:" ? "wss:" : "ws:";
    // the game's mark in the address (package 115): the server opens its socket to its own page alone
    var ws = new WebSocket(proto + "//" + location.host + "/ws?page=" + encodeURIComponent(window.freesailMark || ""));
    ws.onopen = function () {
      $("status").textContent = "connected";
      $("status").className = "ok";
    };
    ws.onclose = function () {
      $("status").textContent = "disconnected; retrying";
      $("status").className = "bad";
      // a server started again has a new mark (package 115): the page's own address gives
      // it, read before the socket is asked again; the old one would be refused for ever
      setTimeout(function () {
        window.freesailFreshMark().then(function () {
          if (window.freesailMarkLost) {
            $("status").textContent =
              "the game was started again: open the address its terminal printed";
          }
          connect();
        }, connect);
      }, 2000);
    };
    ws.onmessage = function (msg) {
      var data = JSON.parse(msg.data);
      if (data.type === "hello") {
        state.ship = data.ship && !data.ship.undrawn ? data.ship : null;
        state.shipFor = followedId(data.snapshot) || "";
        state.shipUndrawn = !!(data.ship && data.ship.undrawn);
        var observer = data.snapshot && data.snapshot.observer; // no ship followed (package 82)
        document.title = "FreeSail · " + (data.ship ? data.ship.name : observer ? "no ship followed" : "point ship");
        $("ship-name").textContent = data.ship
          ? data.ship.undrawn ? data.ship.name + ": " + data.ship.undrawn : shipTitle(data.ship)
          : observer ? "no ship followed (the observer's view)" : "point ship";
        log.clear();
        seaMap.setMarks(data.marks || []); // the player's pencil, kept with the game (37n)
        state.driver = data.snapshot.driver || state.driver;
        // the log as the server shows it now: rolled up at 60x and above (spec M4 §20)
        data.log.forEach(function (e) {
          log.add(e);
        });
        onSnapshot(data.snapshot);
      } else if (data.type === "event") {
        if (data.event.kind === "query.director_log") openDirectorLog(data.event);
        else if (data.event.kind === "query.director_word") channelSaid(data.event);
        else log.add(data.event);
      } else if (data.type === "channel") {
        addChannelLine(data.line);
      } else if (data.type === "rollup") {
        log.addRollup(data.rollup);
      } else if (data.type === "snapshot") {
        onSnapshot(data.snapshot);
      } else if (data.type === "marks") {
        seaMap.setMarks(data.marks);
      } else if (data.type === "picture") {
        paintFor(data);
      } else if (data.type === "restart") {
        // a new game taken up from the harbour (package 59): the page reads it from its start
        location.reload();
      }
    };
  }

  // -- the pictures (package 42; package 45 the fixed canvases and the spans) -----------

  var CHART_PX = [1200, 900];
  var SHIP_PX = [960, 720];
  // the styles written into the ship's picture, which an image does not read from the page
  var STYLED = ["fill", "fill-opacity", "stroke", "stroke-width", "stroke-opacity", "stroke-dasharray", "stroke-linecap", "stroke-linejoin", "vector-effect", "opacity", "font-size", "font-family", "display", "visibility"];
  var lastPaint = { view: "", ms: 0, span: "" }; // the last picture's drawing time, for a measure

  /** A canvas no larger than `maxPx` on its longer side, drawn from `source`. */
  function fitted(source, maxPx) {
    var w = source.width, h = source.height;
    var k = Math.min(1, (maxPx || 1568) / Math.max(w, h, 1));
    if (k >= 1) return source;
    var c = document.createElement("canvas");
    c.width = Math.max(1, Math.round(w * k));
    c.height = Math.max(1, Math.round(h * k));
    c.getContext("2d").drawImage(source, 0, 0, c.width, c.height);
    return c;
  }

  /** The chart as a picture: an offscreen canvas of CHART_PX, the chart drawn on it by
   *  the map's own renderer, centred on the account at the span asked (harbour, coast,
   *  passage, whole) or at the page's view when none is said (package 45). */
  function chartPicture(req) {
    if (!state.snapshot) return Promise.reject(new Error("the chart has no snapshot yet"));
    var c = document.createElement("canvas");
    c.width = CHART_PX[0];
    c.height = CHART_PX[1];
    var t0 = root.performance ? root.performance.now() : 0;
    var span = seaMap.paint(state.snapshot, c, req.span || "");
    lastPaint = { view: "chart", ms: (root.performance ? root.performance.now() : 0) - t0, span: span };
    return Promise.resolve(c);
  }

  // The model captains' picture at the pilot's standard (the pilot's branch only, experiment
  // (f), the owner's V-g20 and V-g28): `&picture=pilot`. The ship's view as a model captain is
  // shown it, drawn by the WebGL with all the pilot's things whatever the page's own switches:
  // the light by the hour, her lanterns and the night signals as served, the coast and the ships
  // in sight at their true places in the scene's perspective and haze, the flashes and the smoke,
  // the flags as cloth, the sails held by her masts, the sun's shadows. It is drawn on request,
  // not at a frame rate, and the same state of the game gives the same picture:
  // - everything is drawn at the snapshot's own tick, not at the page's clock between snapshots;
  // - the ships in sight, her lights and signals and the coast's place are asked of the pilot's
  //   server when the picture is asked, not taken from the page's last asking;
  // - the flags' cloth is made anew for each picture and let settle from rest at the served
  //   wind (CLOTH_SETTLE_S), never carried on from the page's own;
  // - the smoke's puffs are placed by numbers of each round's own (its gun and its tick);
  // - a broadside's rounds are drawn at their times within the ripple whatever the page's own
  //   switches (`rippledOf`).
  // The rounds whose smoke is drawn are those the page has seen fired (the snapshot serves each
  // gun's count of rounds, not their ticks), as the live view's are. `&pss=N` draws it N times
  // as large each way and scales it down (supersampling); `&pshadow=PX` the sun's map's size.
  // Twice each way by default: the rigging's lines smoother for some 80 ms more in this
  // container's software card; three times, or a map of 4096, changed almost no pixel more
  // (measured by day, at dusk and by night: the pilot's report, experiment (f)).
  var PICTURE_SS = 2, PICTURE_SHADOW_PX = 2048;

  /** The pilot's picture of her (`&picture=pilot`): what the server serves now asked first,
   *  then drawn on a canvas of its own at the snapshot's tick; resolves to the drawing's result
   *  (`ShipGL.render`'s, with its canvas, `ss`, and its times). */
  function pilotPictureGL(req) {
    var asked = root.performance.now();
    var ships = fetch("/api/pilot/ships")
      .then(function (r) {
        return r.ok ? r.json() : null;
      })
      .catch(function () {
        return null;
      });
    var coast = glView.coastData
      ? Promise.resolve(glView.coastData)
      : fetch(COAST_FILE)
          .then(function (r) {
            return r.ok ? r.json() : null;
          })
          .catch(function () {
            return null;
          });
    return Promise.all([ships, coast])
      .then(function (got) {
        if (got[1]) glView.coastData = got[1];
        var d = got[0];
        var need = d ? d.ships.slice(0, SHIPS_MAX).filter(function (s) { return !pilotShips.graphs[s.id]; }) : [];
        return Promise.all(
          need.map(function (s) {
            return fetch("/api/pilot/ships/" + encodeURIComponent(s.id) + "/graph")
              .then(function (r) {
                return r.ok ? r.json() : null;
              })
              .then(function (g) {
                pilotShips.graphs[s.id] = g;
              })
              .catch(function () {});
          })
        ).then(function () {
          return d;
        });
      })
      .then(function (d) {
        var ready = root.performance.now();
        var made = pilotPictureDrawn(req, d);
        made.ms.asked = ready - asked;
        made.ms.picture = root.performance.now() - ready;
        return made;
      });
  }

  /** The rounds as the picture draws them: each at its time within the ripple, as the WebGL
   *  view draws them, whatever the page's own switches (copies; the page's own are kept). */
  function rippledOf(rounds, sw, which) {
    return (rounds || []).map(function (f) {
      // her rounds at the named roll where the order is in force (experiment (h)): where the
      // page placed them as they came, which the picture keeps so that the two agree, else by
      // the picture's own seaway; a fresh page knows no rounds already fired (experiment (f))
      var tick = f.rolled ? f.tick : sw && which ? rolledTick(f, sw, which) : f.shifted ? f.tick : f.tick + (f.within || 0);
      if (tick === f.tick) return f;
      var c = Object.assign({}, f, { tick: tick, shifted: true });
      delete c.smokeFrom;
      return c;
    });
  }

  function pilotPictureDrawn(req, d) {
    var snap = state.snapshot, t = snap.tick, ss = glView.pictureSS, w = SHIP_PX[0], h = SHIP_PX[1];
    var facing = req.facing === null || req.facing === undefined ? P.leewardFacing(snap.ship.tack) : U.rad(req.facing);
    var gc = glView.pilotPictureCanvas || (glView.pilotPictureCanvas = document.createElement("canvas"));
    gc.width = w * ss;
    gc.height = h * ss;
    var on = { light: true, flash: true, smoke: true, cloth: true, ships: true, coast: true, aback: true, shadow: true, sea: true };
    var keep = {}, keepData = pilotShips.data, keepFirings = state.action.firings, keepOthers = pilotShips.firings;
    Object.keys(on).forEach(function (k) {
      keep[k] = glView[k];
    });
    // the seaway at the picture's tick from its own asking (experiment (h))
    var sw = d ? seawayOf(snap, d) : null, sea = sw ? root.ShipGL.seawayAt(sw, t) : null;
    try {
      state.action.firings = rippledOf(keepFirings, sw, rollOrderOf(sw));
      pilotShips.firings = {};
      Object.keys(keepOthers).forEach(function (id) {
        pilotShips.firings[id] = rippledOf(keepOthers[id]);
      });
      if (d) {
        d.ships.forEach(function (s) {
          var served = Object.assign({}, s.snap);
          delete served.tick;
          s.seen = JSON.stringify(served);
        });
        pilotShips.data = d;
      }
      Object.assign(glView, on);
      var skeleton = P.buildSkeleton(state.ship, snap);
      var mesh = root.ShipGL.meshOf(skeleton, { noFlags: true, aback: true });
      var ships = d ? shipsIn(snap, t) : [];
      if (sw) ships = ridden(sw, ships, t, false);
      var flashes = flashesOf(snap, t).concat(othersFlashes(snap, ships, t));
      var mine = smokeIn(snap, t), rounds = (mine ? mine.rounds : []).concat(othersRounds(snap, ships));
      var night = nightIn(snap, skeleton, ships, t);
      flashes = flashes.concat(night.flashes);
      rounds = rounds.concat(night.rounds);
      // the cloth made anew, settled from rest (see above)
      var ctx = gc.__shipgl;
      if (ctx) {
        ctx.cloths = {};
        ctx.clothsOf = {};
      }
      var wind = snap.wind || {};
      var made = root.ShipGL.render(gc, skeleton, facing, snap.ship.heel + (sea ? sea.roll : 0), {
        mesh: mesh,
        pxRatio: ss,
        others: ships,
        eye: SCENE_EYE_M,
        haze: hazeOf(snap),
        light: sunVector(snap),
        lanterns: herLanterns(),
        signalLamps: night.lamps,
        coast: d ? coastOf(snap) : null,
        wind: wind.mean_speed || 0,
        flashes: flashes,
        smoke: rounds.length ? { rounds: rounds, t: t, drift: airDrift(snap) } : null,
        cloth: { t: t, wall: 0, angle: wind.apparent_angle || 0, speed: wind.apparent_speed || 0 },
        shadow: true,
        shadowPx: glView.pictureShadowPx,
        lightOthers: true,
        preserve: true,
        finish: true,
      });
      if (!made) throw new Error("this browser gives no WebGL2 for the picture");
      made.canvas = gc;
      made.ss = ss;
      made.pilot = { ships: ships.length, lamps: night.lamps.length, flashes: flashes.length, rounds: rounds.length, coast: !!(d && d.coast), roll: sea ? sea.roll : null };
      return made;
    } finally {
      Object.keys(keep).forEach(function (k) {
        glView[k] = keep[k];
      });
      pilotShips.data = keepData;
      state.action.firings = keepFirings;
      pilotShips.firings = keepOthers;
    }
  }

  /** The ship's view as a picture: the viewer's drawing again at the facing asked, in an
   *  offscreen <svg> of SHIP_PX with the stylesheet's class, its computed styles written
   *  into it, serialised and drawn through an Image onto a canvas filled first with the
   *  view's own sky (package 45: see the head of this file for what was blank before). */
  function shipPicture(req) {
    if (!state.ship || !state.snapshot) return Promise.reject(new Error("the viewer has no ship drawn yet"));
    var t0 = root.performance ? root.performance.now() : 0;
    // the pilot's picture (experiment (f)), drawn first and laid over the caption below
    if (glView.picture && root.ShipGL) {
      return pilotPictureGL(req).then(function (made) {
        return composedPicture(req, made, t0);
      });
    }
    return composedPicture(req, null, t0);
  }

  function composedPicture(req, pilot, t0) {
    var snap = state.snapshot;
    var facing = req.facing === null || req.facing === undefined ? P.leewardFacing(snap.ship.tack) : U.rad(req.facing);
    var w = SHIP_PX[0], h = SHIP_PX[1];
    // the holder hides the copy; the copy's own style carries nothing but the viewer's
    var holder = document.createElement("div");
    holder.style.position = "absolute";
    holder.style.left = "-10000px";
    holder.style.top = "0";
    holder.style.width = w + "px";
    holder.style.height = h + "px";
    var off = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    off.setAttribute("class", "ship-view");
    off.setAttribute("width", w);
    off.setAttribute("height", h);
    holder.appendChild(off);
    document.body.appendChild(holder);
    var sky, gl = pilot;
    try {
      // the WebGL pilot: the ship drawn on a canvas of SHIP_PX laid over the backdrop below
      if (!pilot && glView.on && root.ShipGL) {
        var gc = glView.pictureCanvas || (glView.pictureCanvas = document.createElement("canvas"));
        gc.width = w;
        gc.height = h;
        gl = root.ShipGL.render(gc, P.buildSkeleton(state.ship, snap), facing, snap.ship.heel, { preserve: true, finish: true });
        if (gl) gl.canvas = gc;
      }
      var scene = gl ? { figures: [], bounds: gl.bounds } : P.project(P.buildSkeleton(state.ship, snap), facing, snap.ship.heel);
      root.ShipView.render(off, scene, {
        name: state.ship.name,
        facingWords: req.facing_words || facingWords(facing),
        heelWords: U.formatSigned(snap.ship.heel, "to starboard", "to larboard"),
      });
      if (pilot && pilot.light) {
        // the sky by the hour behind her, as the live view's (the WebGL leaves the sky clear)
        off.style.background = pilot.light.sky;
        var skyRect = off.querySelector(".sky");
        if (skyRect) skyRect.style.fill = pilot.light.sky;
      }
      sky = getComputedStyle(off).backgroundColor;
      // the page's styles written into the picture, which an image does not read
      Array.prototype.forEach.call(off.querySelectorAll("*"), function (node) {
        var cs = getComputedStyle(node);
        var said = STYLED.map(function (k) { return k + ":" + cs.getPropertyValue(k); }).join(";");
        node.setAttribute("style", said);
      });
      var text = new XMLSerializer().serializeToString(off);
    } finally {
      document.body.removeChild(holder);
    }
    return new Promise(function (ok, no) {
      var img = new Image();
      img.onload = function () {
        var c = document.createElement("canvas");
        c.width = w;
        c.height = h;
        var ctx = c.getContext("2d");
        ctx.fillStyle = pilot && pilot.light ? pilot.light.sky : sky && sky !== "rgba(0, 0, 0, 0)" ? sky : "#dfe7ea";
        ctx.fillRect(0, 0, w, h);
        ctx.drawImage(img, 0, 0, w, h);
        if (pilot) ctx.imageSmoothingQuality = "high"; // the supersampled drawing scaled down
        if (gl) ctx.drawImage(gl.canvas, 0, 0, w, h);
        lastPaint = { view: "ship", ms: (root.performance ? root.performance.now() : 0) - t0, span: "" };
        if (pilot) lastPaint.pilot = { asked: pilot.ms.asked, drawn: pilot.ms.picture, ss: pilot.ss, shadowPx: glView.pictureShadowPx, what: pilot.pilot };
        ok(c);
      };
      img.onerror = function () { no(new Error("the ship's view did not draw")); };
      img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(text);
    });
  }

  /** A picture drawn on request, for a measure or a test: `picture('chart', 'whole')` or
   *  `picture('ship', 90)`; resolves to {width, height, ms, span, png} (a data URL). */
  function picture(view, arg) {
    var made = view === "chart" ? chartPicture({ span: arg || "" }) : shipPicture({ facing: arg });
    return made.then(function (c) {
      return { width: c.width, height: c.height, ms: lastPaint.ms, span: lastPaint.span, png: c.toDataURL("image/png"), pilot: lastPaint.pilot };
    });
  }

  function paintFor(req) {
    var made;
    try {
      made = req.view === "chart" ? chartPicture(req) : shipPicture(req);
    } catch (e) {
      made = Promise.reject(e);
    }
    made
      .then(function (canvas) {
        var c = fitted(canvas, req.max_px);
        return new Promise(function (ok, no) {
          c.toBlob(function (blob) {
            if (blob) ok({ blob: blob, w: c.width, h: c.height });
            else no(new Error("the canvas gave no picture"));
          }, "image/png");
        });
      })
      .then(function (p) {
        if (req.max_bytes && p.blob.size > req.max_bytes) throw new Error("the picture is larger than the bound");
        return fetch("/api/picture/" + req.id + "?width=" + p.w + "&height=" + p.h, {
          method: "POST",
          headers: { "Content-Type": "image/png" },
          body: p.blob,
        });
      })
      .catch(function (e) {
        var why = encodeURIComponent(String((e && e.message) || e));
        fetch("/api/picture/" + req.id + "?failed=" + why, { method: "POST" });
      });
  }

  function post(path, body) {
    return fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }).then(function (r) {
      return r.json();
    });
  }

  function driver(action, value) {
    return post("/api/driver", { action: action, value: value });
  }

  // `speed N` and `time N` are the same (spec M4 §20 said 300, now 1000; the server clamps)
  var DRIVER_WORDS = { hold: 1, go: 1, speed: 1, time: 1, tick: 1 };

  function submitLine(text) {
    text = text.trim();
    if (!text) return;
    state.history.push(text);
    state.historyIndex = state.history.length;
    var words = text.split(/\s+/);
    var head = words[0].toLowerCase();
    if (head === LIBRARY_WORD) {
      // the browser's own word, like hold and go: the pane, not an order to the ship
      openLibrary(text.slice(words[0].length).trim());
      return;
    }
    // "go" is the clock's alone or with a number, and an order otherwise: "go below", "go
    // aloft" and "go ashore" are the ship's (package 98, step 2; the owner's play of
    // 2026-11-09, where the page kept them as the clock's and they never reached the game)
    var clockGo = head !== "go" || words.length === 1 || !isNaN(Number(words[1]));
    if (DRIVER_WORDS[head] && words.length <= 2 && clockGo) {
      var value = words[1] !== undefined ? Number(words[1]) : undefined;
      if (words.length === 2 && isNaN(value)) {
        note("Say '" + head + " 30'.");
        return;
      }
      driver(head === "speed" ? "time" : head, value);
      return;
    }
    post("/api/order", { text: text });
  }

  // -- the library pane (package 33d) ------------------------------------------------

  var LIBRARY_WORD = "library";

  /** Open the pane beside the log, in the ship view's place, at what `words` ask for
   * ('library primer 3', 'library find goose-wing', 'library papers'). */
  function openLibrary(words) {
    var panel = $("library-panel");
    if (!library) {
      library = new root.LibraryPane(panel, { onClose: closeLibrary });
    }
    panel.hidden = false;
    document.body.classList.add("library-open");
    library.openWords(words || "");
  }

  function closeLibrary() {
    $("library-panel").hidden = true;
    document.body.classList.remove("library-open");
    drawShip();
    $("command").focus();
  }

  // -- the director's log (spec M7b §6; package 50) --------------------------------------
  // Shut during play; opened by the player's own request at the order line ('the
  // director's log'), which the game records and tells the director of. Shown beside the
  // play log, in the ship view's place, every act with its stamp and its reason.

  function openDirectorLog(e) {
    var lines = (e.data && e.data.lines) || String(e.text || "").split("\n");
    $("director-log").textContent = lines.join("\n");
    $("director-panel").hidden = false;
    document.body.classList.add("director-open");
  }

  function closeDirectorLog() {
    $("director-panel").hidden = true;
    document.body.classList.remove("director-open");
    drawShip();
    $("command").focus();
  }

  // -- the channel between the player and the director (package 67) ---------------------
  // 'director: <words>' at the order line goes to the director's log and its next sample;
  // its answer comes here. Neither is a line of the play log.

  function addChannelLine(line) {
    if (!line || !line.text) return;
    var row = document.createElement("div");
    row.className = "channel-line " + (line.from === "the director" ? "from-director" : "from-player");
    var who = line.from === "the director" ? "The director" : "You";
    row.textContent = (line.stamp ? line.stamp + "  " : "") + who + ": " + line.text;
    $("channel-lines").appendChild(row);
    $("channel-lines").scrollTop = $("channel-lines").scrollHeight;
    $("channel-panel").hidden = false;
  }

  function channelSaid(e) {
    var row = document.createElement("div");
    row.className = "channel-line channel-note";
    row.textContent = String(e.text || "");
    $("channel-lines").appendChild(row);
    $("channel-panel").hidden = false;
  }

  function closeChannel() {
    $("channel-panel").hidden = true;
    $("command").focus();
  }

  // -- completion under the order line (package 33d) ------------------------------------

  // How long the line rests before the completer is asked (ms): one request a pause in
  // the typing, not one a key.
  var HINT_DELAY_MS = 60;

  function askHint(text) {
    var h = state.hint;
    clearTimeout(h.timer);
    if (!text.trim()) {
      showHint([]);
      return;
    }
    h.timer = setTimeout(function () {
      var asked = (h.asked += 1);
      fetch("/api/complete?line=" + encodeURIComponent(text))
        .then(function (r) {
          return r.json();
        })
        .then(function (data) {
          if (asked !== h.asked || $("command").value !== text) return; // the line moved on
          var items = (data.suggestions || []).slice();
          // the browser's own word, which the console has not
          if (LIBRARY_WORD.indexOf(text.trim().toLowerCase()) === 0 && text.trim().toLowerCase() !== LIBRARY_WORD) {
            items.push(LIBRARY_WORD);
          }
          showHint(items);
        })
        .catch(function () {
          showHint([]);
        });
    }, HINT_DELAY_MS);
  }

  function showHint(items) {
    var h = state.hint;
    h.items = items;
    h.chosen = -1;
    drawHint();
  }

  function hideHint() {
    clearTimeout(state.hint.timer);
    state.hint.asked += 1; // an answer on its way is not shown
    showHint([]);
  }

  function drawHint() {
    var h = state.hint;
    var box = $("hint");
    box.innerHTML = "";
    box.hidden = !h.items.length;
    h.items.forEach(function (s, i) {
      var item = document.createElement("span");
      item.className = "hint-item" + (i === h.chosen ? " chosen" : "") + (i === 0 && h.chosen < 0 ? " first" : "");
      item.setAttribute("role", "option");
      item.textContent = s;
      item.addEventListener("mousedown", function (ev) {
        ev.preventDefault(); // keep the order line's focus
        take(s);
      });
      box.appendChild(item);
    });
    var chosen = box.querySelector(".chosen");
    if (chosen && chosen.scrollIntoView) chosen.scrollIntoView({ block: "nearest" });
  }

  /** Put a suggestion in the order line, and ask what may follow it. */
  function take(s) {
    var input = $("command");
    input.value = s;
    input.focus();
    askHint(s);
  }

  // -- the chart's tools (package 37n) ------------------------------------------------
  //
  // The rose and the pencil are the chart's (map.js); here the buttons, the keys, the list
  // of marks and the server's route (/api/marks). A mark goes to the server, which keeps
  // it with the game and sends the list back to every page on the socket; nothing else
  // reads it.

  var MAP_KEYS = { r: "rose", l: "line", o: "ring", n: "note", m: "marks" };

  function markSink() {
    return {
      add: function (mark) {
        if (mark.kind === "note") {
          $("mark-note-text").value = ""; // a note's words are spent on it
          seaMap.noteText = "";
        }
        post("/api/marks", mark).then(function (r) {
          if (r && r.detail) note("The chart: " + r.detail);
        });
      },
      remove: function (id) {
        fetch("/api/marks/" + encodeURIComponent(id), { method: "DELETE" });
      },
      changed: drawMarksPane,
    };
  }

  function mapTool(what) {
    if (what === "rose") seaMap.toggleRose();
    else if (what === "marks") {
      var pane = $("marks-pane");
      pane.hidden = !pane.hidden;
      drawMarksPane();
    } else {
      seaMap.useTool(what);
      if (what === "note" && seaMap.tool === "note" && !$("mark-note-text").value.trim()) {
        $("marks-pane").hidden = false; // the words first, then the place
        drawMarksPane();
        $("mark-note-text").focus();
      }
    }
  }

  function drawMarksPane() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-tool]"), function (b) {
      b.classList.toggle("active", seaMap.tool === b.getAttribute("data-tool"));
    });
    $("btn-map-rose").classList.toggle("active", !!seaMap.rose.shown);
    $("btn-map-marks").classList.toggle("active", !$("marks-pane").hidden);
    var list = $("marks-list");
    if ($("marks-pane").hidden) return;
    list.innerHTML = "";
    var varWest = root.SeaMap.view.variationOf(state.snapshot);
    if (!seaMap.marks.length) {
      var none = document.createElement("li");
      none.className = "none";
      none.textContent = "No lines, rings or notes laid down.";
      list.appendChild(none);
    }
    seaMap.marks.forEach(function (mark) {
      var li = document.createElement("li");
      var words = document.createElement("span");
      words.textContent = root.SeaMap.view.markWords(mark, varWest);
      var rm = document.createElement("button");
      rm.type = "button";
      rm.textContent = "remove";
      rm.title = "rub it out";
      rm.addEventListener("click", function () {
        seaMap.sink.remove(mark.id);
      });
      li.addEventListener("mouseenter", function () {
        seaMap.lit = mark.id;
        seaMap.redraw();
      });
      li.addEventListener("mouseleave", function () {
        seaMap.lit = null;
        seaMap.redraw();
      });
      li.appendChild(words);
      li.appendChild(rm);
      list.appendChild(li);
    });
  }

  function note(text) {
    log.append({ tick: state.snapshot ? state.snapshot.tick : 0, ship_time: state.snapshot ? state.snapshot.ship_time : "T", severity: "routine", kind: "client.note", text: text, stamp: "" });
  }

  // The orbit's drag, wheel and double-click, on the ship's panel; nothing unless it orbits.
  function orbitControls() {
    var holder = svg && svg.parentNode, from = null;
    if (!holder) return;
    function orbiting() {
      return glView.on && glView.orbit && state.snapshot;
    }
    holder.addEventListener("mousedown", function (ev) {
      if (!orbiting() || ev.button !== 0) return;
      from = [ev.clientX, ev.clientY];
      ev.preventDefault();
    });
    window.addEventListener("mousemove", function (ev) {
      if (!from || !orbiting()) return;
      var dx = ev.clientX - from[0], dy = ev.clientY - from[1];
      from = [ev.clientX, ev.clientY];
      if (!glView.cam) orbitHome();
      var current = state.facingOverride !== null ? state.facingOverride : P.leewardFacing(state.snapshot.ship.tack);
      state.facingOverride = U.wrap2pi(current - dx * ORBIT_TURN);
      glView.cam.tilt += dy * ORBIT_TURN;
      drawShip();
    });
    window.addEventListener("mouseup", function () {
      from = null;
    });
    holder.addEventListener(
      "wheel",
      function (ev) {
        if (!orbiting()) return;
        ev.preventDefault();
        if (!glView.cam) orbitHome();
        glView.cam.zoom *= Math.exp(ev.deltaY * ORBIT_ZOOM_STEP);
        drawShip();
      },
      { passive: false }
    );
    holder.addEventListener("dblclick", function () {
      if (!orbiting()) return;
      state.facingOverride = null;
      orbitHome();
      drawShip();
    });
  }

  // -- wiring -----------------------------------------------------------------------

  function init() {
    log = new root.LogPanel($("log-list"));
    seaMap = new root.SeaMap($("map"));
    svg = $("ship-view");

    var params = new URLSearchParams(location.search);
    glView.on = params.get("view") === "webgl";
    glView.sketch = sketchOf(params.get("sketch"));
    glView.light = params.get("light") === "1";
    glView.sun = sunOf(params.get("sun"));
    glView.lanterns = params.has("lanterns") ? LANTERN_WORDS[params.get("lanterns")] || null : undefined;
    glView.picture = params.get("picture") === "pilot"; // experiment (f)
    glView.pictureSS = Math.min(Math.max(Math.round(Number(params.get("pss")) || PICTURE_SS), 1), 4);
    glView.pictureShadowPx = Math.min(Math.max(Math.round(Number(params.get("pshadow")) || PICTURE_SHADOW_PX), 256), 8192);
    glView.scene = params.get("scene") === "1";
    glView.coast = params.get("coast") === "1";
    glView.orbit = params.get("orbit") === "1" || params.get("orbit") === "world";
    glView.orbitWorld = params.get("orbit") === "world";
    glView.flash = params.get("flash") === "1";
    glView.smoke = params.get("smoke") === "1";
    glView.cloth = params.get("cloth") === "1";
    glView.ships = params.get("ships") === "1";
    glView.aback = params.get("aback") === "1";
    glView.shadow = params.get("shadow") === "1";
    glView.sea = params.get("sea") === "1"; // experiment (h)
    if (params.has("facing")) {
      var f = Number(params.get("facing"));
      if (!isNaN(f)) state.facingOverride = U.rad(f);
    }

    Array.prototype.forEach.call(document.querySelectorAll("[data-filter]"), function (b) {
      b.addEventListener("click", function () {
        Array.prototype.forEach.call(document.querySelectorAll("[data-filter]"), function (o) {
          o.classList.remove("active");
        });
        b.classList.add("active");
        log.setFilter(b.getAttribute("data-filter"));
      });
    });
    $("btn-go").addEventListener("click", function () {
      driver("go");
    });
    $("btn-hold").addEventListener("click", function () {
      driver("hold");
    });
    $("btn-tick").addEventListener("click", function () {
      driver("tick", 60);
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-time]"), function (b) {
      b.addEventListener("click", function () {
        driver("time", Number(b.getAttribute("data-time")));
      });
    });

    var input = $("command");
    input.addEventListener("input", function () {
      askHint(input.value);
    });
    input.addEventListener("blur", function () {
      setTimeout(hideHint, 150);
    });
    input.addEventListener("keydown", function (ev) {
      var h = state.hint;
      var showing = h.items.length > 0;
      if (ev.key === "Tab") {
        // Tab takes the first suggestion, or the one the arrows chose
        if (showing) {
          take(h.items[h.chosen >= 0 ? h.chosen : 0]);
          ev.preventDefault();
        } else if (input.value.trim()) {
          ev.preventDefault(); // nothing to take; the focus stays on the line
        }
      } else if (ev.key === "Escape") {
        hideHint();
      } else if (ev.key === "Enter") {
        if (showing && h.chosen >= 0) {
          take(h.items[h.chosen]); // the one chosen goes into the line; Enter again gives it
          ev.preventDefault();
          return;
        }
        hideHint();
        submitLine(input.value);
        input.value = "";
      } else if (ev.key === "ArrowUp" || ev.key === "ArrowDown") {
        ev.preventDefault();
        var down = ev.key === "ArrowDown";
        if (showing) {
          // the arrows move through the suggestions
          var n = h.items.length;
          h.chosen = down ? (h.chosen + 1) % n : h.chosen <= 0 ? n - 1 : h.chosen - 1;
          drawHint();
          return;
        }
        // with none showing, through the lines given before
        if (!down && state.historyIndex > 0) {
          state.historyIndex -= 1;
          input.value = state.history[state.historyIndex];
        } else if (down && state.historyIndex < state.history.length - 1) {
          state.historyIndex += 1;
          input.value = state.history[state.historyIndex];
        } else if (down) {
          state.historyIndex = state.history.length;
          input.value = "";
        }
      }
    });

    $("btn-library").addEventListener("click", function () {
      if (document.body.classList.contains("library-open")) closeLibrary();
      else openLibrary("");
    });
    $("btn-director-close").addEventListener("click", closeDirectorLog);
    $("btn-channel-close").addEventListener("click", closeChannel);
    var ease = $("opt-ease-on-station");
    if (ease) {
      ease.addEventListener("change", function () {
        driver("ease_on_station", ease.checked);
      });
    }
    $("btn-map-centre").addEventListener("click", function () {
      seaMap.centre();
    });
    $("btn-map-fit").addEventListener("click", function () {
      seaMap.fit();
    });
    // the spans as zoom stops (package 45): the ship followed, so many miles across
    Array.prototype.forEach.call(document.querySelectorAll("[data-span]"), function (b) {
      b.addEventListener("click", function () {
        seaMap.showSpan(b.getAttribute("data-span"));
      });
    });
    // the chart's tools (package 37n)
    seaMap.sink = markSink();
    $("btn-map-rose").addEventListener("click", function () {
      mapTool("rose");
    });
    $("btn-map-marks").addEventListener("click", function () {
      mapTool("marks");
    });
    Array.prototype.forEach.call(document.querySelectorAll("[data-tool]"), function (b) {
      b.addEventListener("click", function () {
        mapTool(b.getAttribute("data-tool"));
      });
    });
    $("mark-note-text").addEventListener("input", function () {
      seaMap.noteText = $("mark-note-text").value;
    });
    $("mark-ring-nm").addEventListener("input", function () {
      var nm = Number($("mark-ring-nm").value);
      seaMap.ringNm = isFinite(nm) && nm > 0 ? nm : null;
      seaMap.redraw();
    });
    $("btn-marks-clear").addEventListener("click", function () {
      if (seaMap.marks.length && root.confirm("Rub out every line, ring and note?")) {
        fetch("/api/marks", { method: "DELETE" });
      }
    });
    drawMarksPane();

    document.addEventListener("keydown", function (ev) {
      if (ev.target === input || /^(INPUT|TEXTAREA|SELECT)$/.test(ev.target.tagName || "")) return;
      if (ev.ctrlKey || ev.metaKey || ev.altKey) return;
      if (ev.key === "Escape" && seaMap.cancel()) return;
      if (MAP_KEYS[ev.key]) {
        mapTool(MAP_KEYS[ev.key]);
        return;
      }
      if (ev.key === "g") {
        glView.on = !glView.on; // the WebGL pilot's switch
        drawShip();
        startCloth();
        return;
      }
      if (ev.key === "w") {
        // the orbit's bearing held to the world, or turning with her again
        glView.orbitWorld = !glView.orbitWorld;
        if (glView.on && glView.orbit) note(glView.orbitWorld ? "The orbit holds its bearing to the world: she turns under it." : "The orbit turns with her again.");
        return;
      }
      if (ev.key === "u" || ev.key === "y" || ev.key === "k" || ev.key === "c" || ev.key === "O" || ev.key === "f" || ev.key === "s" || ev.key === "b" || ev.key === "a" || ev.key === "h" || ev.key === "e" || ev.key === "v") {
        // the experiments' switches: the light, her lanterns in turn, the ships in sight's
        // stand-ins, the coast, the orbit (O, shift and o: o alone is the chart's ring), the
        // flashes' lights, the smoke's puffs, the flags as cloth, the sails held by her masts,
        // the sun's shadows (with the light), the ships in sight as themselves, the seaway
        if (ev.key === "u") glView.light = !glView.light;
        else if (ev.key === "f") glView.flash = !glView.flash;
        else if (ev.key === "s") glView.smoke = !glView.smoke;
        else if (ev.key === "b") glView.cloth = !glView.cloth;
        else if (ev.key === "a") glView.aback = !glView.aback;
        else if (ev.key === "h") glView.shadow = !glView.shadow;
        else if (ev.key === "O") glView.orbit = !glView.orbit;
        else if (ev.key === "k") glView.scene = !glView.scene;
        else if (ev.key === "c") glView.coast = !glView.coast;
        else if (ev.key === "e") glView.ships = !glView.ships;
        else if (ev.key === "v") glView.sea = !glView.sea;
        else glView.lanterns = LANTERN_TURN[(LANTERN_TURN.indexOf(glView.lanterns) + 1) % LANTERN_TURN.length];
        // the ships in sight, the coast and her lights asked of the server after any switch
        // (V-g24: the asking had been put between the switches and the lanterns' turn, which
        // then went with any other key while both were off, and never with y while either was
        // on)
        if (glView.on && (glView.ships || glView.coast || glView.light || glView.sea)) askShips();
        drawShip();
        startCloth();
        return;
      }
      var current = state.facingOverride !== null ? state.facingOverride : state.snapshot ? P.leewardFacing(state.snapshot.ship.tack) : Math.PI / 2;
      if (ev.key === "]") state.facingOverride = U.wrap2pi(current + U.POINT);
      else if (ev.key === "[") state.facingOverride = U.wrap2pi(current - U.POINT);
      else if (ev.key === "\\") state.facingOverride = null;
      else return;
      drawShip();
    });

    window.addEventListener("resize", function () {
      if (state.snapshot) seaMap.draw(state.snapshot);
    });
    orbitControls();
    startCloth();

    input.focus();
    connect();
  }

  // V-g24's check (the pilot's branch only): her served flags (`flags`, and the hoists of her
  // signals) drawn in the WebGL view under every combination of its switches, read from the
  // canvas's own pixels, in this browser on its own card. For each combination the view is drawn
  // as it stands, then once with each served flag left out (its place made no place, so that the
  // others keep their names and their cloth its state), and the pixels that differ are counted.
  // A flag that shows in the view of its camera alone (the orbit's; the scene's eye, which the
  // coast and the ships in sight take too; or the fixed view) and in no pixel under a combination
  // is a fault. Run with the clock held, from the page's console: `FreeSailApp.flagsDrawn()`.
  var CHECK_SWITCHES = ["light", "scene", "coast", "orbit", "flash", "smoke", "cloth", "ships", "aback", "shadow"];
  var CHECK_DIFFER = 6; // the four channels' differences, summed, that make a pixel differ

  function flagsDrawn(names) {
    var snap = state.snapshot;
    if (!glView.on || !snap || !state.ship) return null;
    names = names || CHECK_SWITCHES;
    var t0 = root.performance.now(), keep = {}, keepCam = glView.cam;
    CHECK_SWITCHES.forEach(function (k) {
      keep[k] = glView[k];
    });
    var served = [];
    (snap.flags || []).forEach(function (f, i) {
      served.push({ kind: "flags", i: i, name: f.name + " at the " + f.place });
    });
    (snap.hoists || []).forEach(function (h, i) {
      served.push({ kind: "hoists", i: i, name: "the hoist " + (h.words || i) + " at the " + h.place });
    });
    function pixels() {
      var gl = glView.canvas && glView.canvas.__shipgl && glView.canvas.__shipgl.gl;
      if (!gl) return null;
      var a = new Uint8Array(gl.drawingBufferWidth * gl.drawingBufferHeight * 4);
      gl.readPixels(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight, gl.RGBA, gl.UNSIGNED_BYTE, a);
      return a;
    }
    function drawn(s) {
      state.snapshot = s;
      drawShip();
      return pixels();
    }
    function without(s) {
      var copy = Object.assign({}, snap);
      copy[s.kind] = snap[s.kind].map(function (x, j) {
        return j === s.i ? Object.assign({}, x, { place: "nowhere" }) : x;
      });
      return copy;
    }
    function differ(a, b) {
      if (!a || !b || a.length !== b.length) return -1;
      var n = 0;
      for (var i = 0; i < a.length; i += 4) {
        if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) + Math.abs(a[i + 3] - b[i + 3]) > CHECK_DIFFER) n++;
      }
      return n;
    }
    function camera(on) {
      return on.orbit ? "orbit" : on.scene || on.coast || on.ships ? "eye" : "fixed";
    }
    var rows = [];
    try {
      for (var m = 0; m < 1 << names.length; m++) {
        var on = {};
        CHECK_SWITCHES.forEach(function (k) {
          on[k] = false;
        });
        names.forEach(function (k, b) {
          on[k] = !!(m & (1 << b));
        });
        Object.assign(glView, on);
        glView.cam = keepCam;
        var whole = drawn(snap);
        rows.push({
          on: names.filter(function (k) { return on[k]; }),
          camera: camera(on),
          px: served.map(function (s) { return differ(whole, drawn(without(s))); }),
        });
      }
    } finally {
      state.snapshot = snap;
      Object.assign(glView, keep);
      glView.cam = keepCam;
      drawShip();
    }
    // each camera's view alone: the fixed view; the scene's eye (the first of the scene, the
    // coast and the ships in sight checked); the orbit
    var alone = {};
    rows.forEach(function (r) {
      var only = r.on.length === 0 || (r.on.length === 1 && ["orbit", "scene", "coast", "ships"].indexOf(r.on[0]) >= 0);
      if (only && !alone[r.camera]) alone[r.camera] = r.px;
    });
    var faults = [];
    rows.forEach(function (r) {
      var base = alone[r.camera];
      r.px.forEach(function (n, i) {
        if (n <= 0 && base && base[i] > 0) faults.push({ on: r.on, flag: served[i].name, px: n, alone: base[i] });
      });
    });
    var gl = glView.canvas && glView.canvas.__shipgl && glView.canvas.__shipgl.gl, dbg = gl && gl.getExtension("WEBGL_debug_renderer_info");
    var renderer = gl ? String(gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER)) : "";
    return { flags: served.map(function (s) { return s.name; }), combinations: rows.length, alone: alone, faults: faults, rows: rows, ms: root.performance.now() - t0, renderer: renderer, depthBits: gl ? gl.getParameter(gl.DEPTH_BITS) : 0 };
  }

  root.FreeSailApp = { init: init, state: state, drawShip: drawShip, picture: picture, glView: glView, pilotShips: pilotShips, flagsDrawn: flagsDrawn, seaView: seaView, rollShare: rollShare };
  document.addEventListener("DOMContentLoaded", init);
})(window);
