/* app.js: wires the panels to the server. One websocket carries every log
 * event and the snapshots; orders and driver commands go by POST.
 *
 * Developer switches:
 *   ?facing=DEG   view the ship from a fixed bearing (0 ahead, 90 on the
 *                 starboard beam, 270 on the larboard beam) instead of the
 *                 milestone 2 default, abeam to leeward
 *   [ and ]       rotate the facing by a point (11.25 degrees); \ returns to leeward
 *   ?view=webgl   the ship drawn through WebGL2 (shipgl.js, package 135); on a page opened
 *                 so, and only there, the key g turns it off and on. Today's SVG view is
 *                 the default
 *
 * Package 33d, the browser's shelf: the console's completer under the order line as it
 * is typed (/api/complete; Tab takes the first or the one chosen, the arrows move through
 * them, Escape puts them away, and with none showing the arrows walk the lines given
 * before); the library and the ship's papers in a pane of their own (library.js), opened
 * by the button or a `library` line; the option to ease the clock on a station; the
 * map's centre and fit buttons.
 *
 * Package 37n, the chart's tools: the rose, the line, the ring, the note and the list of
 * marks, by the map's buttons; Escape puts a tool down. The marks are sent to /api/marks
 * and come back on the socket. Package 135's keys hash (the owner's V-g47, the lead's
 * nudges 206 to 208): the game is typed, so a key pressed outside the order box changes
 * nothing but the keys never typed in an order: Escape, [, ] and \. The chart's letters
 * (r, l, o, n, m) were keys on the whole page outside the boxes, and went.
 *
 * Package 42, the pictures, and package 135, step 2: a model's `chart` or `ship_view` tool
 * asked this page, on the socket, for the chart or the ship, and the page painted the hull it
 * followed, with its zoom and its pencil, whichever ship the station was aboard. The server's
 * own painter draws each station's pictures now, from her own ship (`painter.html`,
 * `painter.js`; `freesail/ui/painter.py`), and the socket carries no request for one. The
 * drawings moved to `painter.js`; `picture()` below is this page's own measure, drawn by
 * them (package 45: on offscreen canvases of a fixed size, the chart 1200 by 900 and the
 * ship's view 960 by 720).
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
    noticeGL();
    if (glView.on && !glView.lost && !glView.none && drawShipGL(snap, facing, outs, info)) return;
    hideGL();
    var skeleton = P.buildSkeleton(state.ship, snap, outs ? { outs: outs } : null);
    var scene = P.project(skeleton, facing, snap.ship.heel);
    root.ShipView.render(svg, scene, info);
  }

  // -- the WebGL view (package 135, steps 1 and 3) ---------------------------------------------
  // The ship drawn through WebGL2 (client/shipgl.js) on a canvas over the SVG view, behind a
  // switch: `?view=webgl` on the page's address, and on a page opened so the key g turns it off
  // and on. Off by default: today's view is the SVG's until the owner's word. The key is not live
  // on a page opened without the switch (step 1b, the lead's nudge 191): until the default is
  // switched nobody falls into the view by a keypress. On, the SVG under the canvas draws the
  // sky and the action's flashes and smoke at the view box the canvas is drawn to, with no
  // figures; the caption goes to its own band above the view, fitted to its width; the pointer
  // over a figure gives the words the SVG gives in its title (`ShipGL.figureAt`). Where the
  // browser gives no WebGL2, or its context is lost, the SVG draws her as before, and the panel
  // says so in a notice of its own, in plain words (step 1b: the log is the ship's, not the
  // page's); a context the browser gives back is taken up again. A browser that gives none is
  // found once: the view is not tried again on that page (`none`).
  //
  // Step 3, the frame and the light (the pilot's, carried):
  // - The view opens in the orbit at home, turning with her (the lead's ruling (B)): a free eye
  //   in perspective about her; a drag turns it round her and tilts it from the water up to
  //   above her trucks, the wheel brings it nearer or takes it farther within limits, and a
  //   double-click brings it back to her lee side; [ and ] still turn it a point. The WebGL draws
  //   the sky and the sea to the horizon, so the SVG's sky, sea, sea line and effects are hidden
  //   while it orbits (the flashes and the smoke are the WebGL's: step 4, below). The orbit's
  //   words are a notice on the panel until the eye is first moved (the log is the world's).
  // - Two controls on the panel's head, seen and clicked, in place of the pilot's keys O and w:
  //   the fixed view and back to the orbit, and the orbit's lock, which holds its bearing to the
  //   world as she turns under it, or lets it turn with her again. No letter typed outside the
  //   order box changes what is drawn (the owner's V-g47, the lead's nudges 206 and 207).
  // - The sun as served (`snap.sun`, once a game minute: below), her lanterns as served
  //   (`snap.lights`), the air's haze in the orbit by the served visibility, her hull lit flat by
  //   figure as the pilot lit it (`&hull=smooth` for step 1's light across her stations), and
  //   her sails held by her masts (step 1b's press).
  // - Each part's address switch, for testers, read in one place (`readSwitches`), under which
  //   step 3b puts each part's setting: `&light=0` no sun's light, `&shadow=0` no shadows,
  //   `&aback=0` no press (her sails as step 1 drew them, the backed tint with them), `&orbit=0`
  //   the fixed view at first, `&orbit=world` the orbit holding its bearing at first,
  //   `&hull=smooth`, `&sun=AZIMUTH,ALTITUDE` (true degrees: a fixed sun in place of the served),
  //   `&lanterns=none|stern|top|nets` (in place of the served).
  //
  // Step 4, the guns' rounds and the night signals (the pilot's, carried):
  // - Her rounds as the game serves them (`snap.rounds`: each gun's round of the last half
  //   minute at its moment within its tick, the battery's ripple from forward aft, a signal's
  //   guns among them; the lead's ruling 4), so that a fresh page draws what was fired before it
  //   opened, and a signal's guns are those the game fired. Each round's flash lights her faces,
  //   her sails and the water near it and glows at the muzzle; its smoke a cloud of puffs let go
  //   along the barrel, rising, growing, drifting with the served apparent wind and thinning over
  //   the plume's life, drawn among her sails and hull by their depth. The SVG's flash and plume
  //   are left out where the WebGL draws them; today's view draws its own as before.
  // - Her night signals as served (`snap.night_signals`), from their words (`ShipGL.nightShow`)
  //   on the game's clock from each one's breaking out: with the light, the lanterns in their
  //   figure, the rockets and the false fires from her lee quarter; with the smoke, the fires'.
  // - Their address switches: `&flash=0` no flashes, `&smoke=0` no smoke (the pilot's keys f and
  //   s are not carried, nudge 206). The ships in sight's rounds and signals are step 6's.
  //
  // Step 5, the flags as cloth (the pilot's, carried): each flag she shows (her colours, her
  // signals' hoists, her flags while she is dressed) at its served place and size, as cloth in the
  // served apparent wind (`ShipGL.render`'s `cloth`), in place of the flat flag; on the game's
  // clock, as the rounds' flashes and smoke are: still while it is held, and drawn anew each frame
  // while it runs. Its address switch: `&cloth=0` the flags laid flat (the pilot's key b is not
  // carried, nudge 206). The page's own check of her flags, the pilot's (V-g24), is
  // `FreeSailApp.flagsDrawn()` (below).
  //
  // Step 6, the ships in sight (the pilot's, carried): each sail in sight as the game serves her
  // (`snap.ships`: the nearest four the lookout has in sight, each where she truly lies from her
  // in her own axes, her heading and heel, under a key of her own and her name only as made out;
  // the lead's rules 1, 3 and 4), drawn from her own drawing (`/api/sail/<key>`, asked once while
  // she is in sight) by the skeleton's own code: her lines within SHIPS_LINES_M, her flags within
  // SHIPS_FLAGS_M and as cloth within SHIPS_CLOTH_M (the pilot's distances, nudge 203); her rounds'
  // flashes and smoke as served; her lanterns and night signals as she shows them (their meaning
  // not served, ruling 8). With them in the fixed view, the scene's eye: in perspective from
  // SCENE_EYE_M beyond her middle, the air hazing what lies beyond her. They cast no shadow (step
  // 12's), nor are they lit by her lanterns. Its address switch: `&ships=0` none drawn (the pilot's
  // key e is not carried, nudge 206).
  var glView = { on: false, key: false, canvas: null, snap: null, skeleton: null, mesh: null, last: null, none: false, lost: false, hover: null, light: true, shadow: true, aback: true, hull: "flat", sun: null, lanterns: undefined, orbit: true, orbitWorld: false, cam: null, orbitTold: false, clothRaf: null, clothAt: null, flash: true, smoke: true, night: null, nightAlive: false, roundsAlive: false, cloth: true, meshCloth: null, meshAback: null, ships: true, failed: false, coast: true, sea: true, filesWords: "" };
  var GL_NONE_WORDS = "This browser cannot draw the new view of the ship, so she is drawn as before.";
  var GL_FAILED_WORDS = "The new view of the ship would not start in this browser, so she is drawn as before.";
  var GL_LOST_WORDS = "The browser has stopped drawing the new view of the ship for now; she is drawn as before until it starts again.";
  var ORBIT_WORDS = "Drag to turn the view round her and tilt it, the wheel to come nearer or go farther, a double-click for her lee side again.";
  var CAPTION_LEAST_PX = 9; // the caption's smallest size fitted to its band (judgement)
  // the orbit's eye at home, the pilot's: 4 degrees above the water, at 0.7 of its widest; a
  // pixel of drag turns or tilts it 0.4 degrees, a step of the wheel by a share of its distance
  var ORBIT_TILT = U.rad(4), ORBIT_HOME_ZOOM = 0.7, ORBIT_TURN = U.rad(0.4), ORBIT_ZOOM_STEP = 0.0015;
  // the air's haze where no visibility is served (the pilot's scene's), in sea miles
  var SCENE_VISIBILITY_NM = 10;
  // her lanterns by the address's word, for testers (the pilot's; the key y is not carried)
  var LANTERN_WORDS = { none: null, stern: "stern lantern", top: "top lights", nets: "a lantern at her nets" };

  /** Each part's address switch, read here and nowhere else (step 3; step 3b puts each part's
   *  setting under it): a part is on unless its switch says `0`. */
  function readSwitches(params) {
    function on(name) {
      return params.get(name) !== "0";
    }
    glView.light = on("light");
    glView.shadow = on("shadow");
    glView.aback = on("aback");
    glView.hull = params.get("hull") === "smooth" ? "smooth" : "flat";
    glView.orbit = params.get("orbit") !== "0";
    glView.orbitWorld = params.get("orbit") === "world";
    glView.sun = sunOf(params.get("sun"));
    glView.lanterns = params.has("lanterns") ? LANTERN_WORDS[params.get("lanterns")] || null : undefined;
    glView.flash = on("flash");
    glView.smoke = on("smoke");
    glView.cloth = on("cloth");
    glView.ships = on("ships");
    glView.coast = on("coast");
    glView.sea = on("sea");
  }

  /** Each part's setting, from the harbour's view table (step 3b), where the address has no
   *  switch for it: an address switch wins over the setting for that page, and with neither a
   *  part is on. The whole table is kept (`glView.parts`): each later step reads its own part
   *  there, and a part not yet built is read and changes nothing. */
  function readSettings(params, view) {
    var parts = (view && view.parts) || {};
    glView.parts = parts;
    if (!params.has("light")) glView.light = parts.light !== false;
    if (!params.has("shadow")) glView.shadow = parts.shadows !== false;
    if (!params.has("aback")) glView.aback = parts.held_sails !== false;
    if (!params.has("hull")) glView.hull = view && view.hull_light === "smooth" ? "smooth" : "flat";
    if (!params.has("lanterns") && parts.lanterns === false) glView.lanterns = null;
    // hash B's parts (steps 4 and 5): the guns' flashes, their smoke, the flags as cloth
    if (!params.has("flash")) glView.flash = parts.flashes !== false;
    if (!params.has("smoke")) glView.smoke = parts.smoke !== false;
    if (!params.has("cloth")) glView.cloth = parts.cloth !== false;
    // hash C's part (step 6): the ships in sight
    if (!params.has("ships")) glView.ships = parts.ships !== false;
    // hash C's second part (step 7): the coast
    if (!params.has("coast")) glView.coast = parts.coast !== false;
    // hash D's part (step 8): the seaway
    if (!params.has("sea")) glView.sea = parts.seaway !== false;
  }

  function sunOf(text) {
    var n = String(text || "").split(",").map(Number);
    if (n.length < 2 || isNaN(n[0]) || isNaN(n[1])) return null;
    return { azimuth: U.rad(n[0]), elevation: U.rad(n[1]) };
  }

  /** Her lanterns' words: the address's (`glView.lanterns`; null for none), else her served
   *  lights (`snap.lights`), else none. */
  function herLanterns(snap) {
    if (glView.lanterns !== undefined) return glView.lanterns;
    return snap.lights && snap.lights !== "none" ? snap.lights : null;
  }

  /** The metres in which the air takes 63% of a thing's colour toward the sky's, by the served
   *  visibility (`weather.visibility_miles`, the distance at which 2% of a thing's contrast is
   *  left), SCENE_VISIBILITY_NM where none is served. */
  function hazeOf(snap) {
    var w = snap.weather, nm = w && typeof w.visibility_miles === "number" && w.visibility_miles > 0 ? w.visibility_miles : SCENE_VISIBILITY_NM;
    return (nm * 1852) / 3.912;
  }

  // -- step 4: her rounds and her night signals in the WebGL view (above) ----------------------

  var roundsKept = {};

  /** Her rounds as served (`snap.rounds`), each {gun, tick (its moment: the served tick and its
   *  moment within it), signal}, kept from one snapshot to the next as served so that its smoke
   *  is read once; those no longer served let go. */
  function servedRounds(snap) {
    return servedRoundsOf(roundsKept, snap.rounds || [], function (f) {
      // step 8: with the order to fire on the roll in force and the sea drawn, a round of her
      // battery's is drawn at her next roll of that name on its side (V-g29; the lead's ruling
      // (A)), worked from the served state alone; a signal's gun is fired when it is fired
      var sw = glView.on && glView.sea ? seawayNow(snap) : null, which = rollOrderOf(sw);
      if (!sw || !which || f.signal) return;
      var r = root.ShipGL.nextRoll(sw, f.tick, sideOf(f.gun), which);
      if (r === null) return;
      f.base = f.tick;
      f.tick = r;
      f.rolled = which;
    });
  }

  /** Rounds as served, kept in `kept` (hers, or a ship in sight's, step 6); each new one placed
   *  by `place` where it is given. */
  function servedRoundsOf(kept, rounds, place) {
    var out = [], seen = {};
    rounds.forEach(function (r) {
      var id = [r.gun, r.tick, r.moment || 0, r.signal ? 1 : 0].join("|");
      var f = kept[id];
      if (!f) {
        f = kept[id] = { gun: r.gun, tick: r.tick + (r.moment || 0), signal: !!r.signal };
        if (place) place(f);
      }
      seen[id] = true;
      out.push(f);
    });
    Object.keys(kept).forEach(function (id) {
      if (!seen[id]) delete kept[id];
    });
    return out;
  }

  // The seaway (step 8, the pilot's experiment (h), the owner's V-g27 and V-g29): the served sea's
  // waves (`snap.seaway`, `ShipGL.seawayOf`) run in the orbit's sea, and she and each ship in
  // sight roll and heave on them by each one's response (`ShipGL.seawayAt`, `ridingAt`), her
  // heavier rolls and her heave the engine's, on the game's clock; her heave is drawn where the
  // water's surface is (the orbit's sea). Her pitch is not drawn. `&sea=` (the key v not
  // carried, nudge 206), and the seaway's part of the harbour's view table.
  var seaView = { sw: null, served: null, heading: null, speed: null };

  /** The page's seaway, made anew only as the served sea, her heading or her speed change. */
  function seawayNow(snap) {
    var ship = snap && snap.ship;
    if (!ship || typeof ship.heading !== "number" || !root.ShipGL) return null;
    var speed = ((ship.speed_through_water || 0) * 1852) / 3600;
    if (seaView.served !== snap.seaway || seaView.heading !== ship.heading || seaView.speed !== speed) {
      seaView.served = snap.seaway;
      seaView.heading = ship.heading;
      seaView.speed = speed;
      seaView.sw = root.ShipGL.seawayOf(snap.seaway, ship.heading, speed);
    }
    return seaView.sw;
  }

  /** The order to fire on the roll ("up", "down" or null), as served with the sea. */
  function rollOrderOf(sw) {
    return (sw && sw.served.roll_doctrine) || null;
  }

  /** A gun's side: 1 starboard, -1 larboard (her graph's, else its id's word). */
  function sideOf(gunId) {
    var g = ((state.ship && state.ship.guns) || []).filter(function (x) {
      return x.id === gunId;
    })[0];
    var side = g && g.side ? g.side : String(gunId).indexOf("larboard") >= 0 ? "larboard" : "starboard";
    return side === "larboard" ? -1 : 1;
  }

  /** The ships in sight riding the seaway `sw` at `t`: copies, each one's roll added to her heel
   *  and, where the water's surface is drawn (`heaving`: the orbit's sea), her heave as her
   *  height. */
  function ridden(sw, others, t, heaving) {
    return others.map(function (o) {
      var s = o.served || {};
      var r = root.ShipGL.ridingAt(sw, { at: o.at, heading: o.heading, rollS: s.roll_period_s, lengthM: s.length_m, speed: 0 }, t);
      return Object.assign({}, o, { heel: (o.heel || 0) + r.roll, at: [o.at[0], o.at[1], heaving ? r.heave : o.at[2] || 0] });
    });
  }

  /** Whether a round's flash (or, with the smoke, its smoke) is yet to come or alive at `t`. */
  function roundsAliveAt(rounds, t) {
    var life = glView.smoke ? P.constants.PLUME_LIFE_S : glView.flash ? P.constants.FLASH_S : -1;
    return rounds.some(function (f) {
      return t - f.tick <= life;
    });
  }

  function chargeOf(graph) {
    var charge = {};
    (graph.guns || []).forEach(function (g) {
      charge[g.id] = g.charge_lb;
    });
    return charge;
  }

  /** Her rounds' flashes alive at `t`, in her own axes: each at its muzzle, its radius, and its
   *  strength (its charge over 6 lb, fading as the square of its time left). The pilot's. */
  function flashesOf(snap, rounds, t) {
    var g = state.ship;
    if (!rounds.length || !g) return [];
    var charge = chargeOf(g);
    return P.effects(g, snap, rounds, t, {})
      .figures.filter(function (f) {
        return f.cls === "flash";
      })
      .map(function (f) {
        var round = rounds[Number(f.id.split(".")[1])];
        var left = 1 - (t - round.tick) / P.constants.FLASH_S;
        return { at: f.at, radius: f.radius, strength: left * left * ((charge[round.gun] || 6) / 6) };
      });
  }

  /** The air's drift past her: the served apparent wind, as a way and a speed. The pilot's. */
  function airDrift(snap) {
    var wind = snap.wind || {};
    return P.windVector(wind.apparent_angle || 0).map(function (v) {
      return v * (wind.apparent_speed || 0);
    });
  }

  /** Her rounds whose smoke may be alive, for `ShipGL.render`'s `smoke`: each with its moment,
   *  its muzzle (her own axes), its barrel's way, its charge's scale and a number of its own,
   *  read once from the action's plume (`effects`) a second after it; the clock `t`; the air's
   *  drift. The pilot's. */
  function smokeIn(snap, rounds, t) {
    var g = state.ship;
    if (!rounds.length || !g) return null;
    var drift = airDrift(snap), charge = chargeOf(g), out = [];
    rounds.forEach(function (f) {
      if (!f.smokeFrom) {
        var plume = P.effects(g, snap, [f], f.tick + 1, {}).figures.filter(function (x) {
          return x.cls === "plume";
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
      out.push({ tick: f.tick, muzzle: k.muzzle, dir: k.dir, scale: k.scale, seed: k.seed });
    });
    return { rounds: out, t: t, drift: drift };
  }

  // Her night signals (the pilot's, V-g21), kept by the hoist's key, its breaking out and its
  // words, as the game serves them; a rocket and a false fire from her lee quarter
  var nightKept = {};

  /** Her night signals at `t`: their lanterns, rockets' and fires' flashes and fires' smoke, in
   *  her own axes; `alive` while any of them is yet to come or still burning or smoking. `live`:
   *  the view's own draw, which lets go what is no longer served. */
  function nightIn(snap, skeleton, t, live, others) {
    var out = { lamps: [], flashes: [], rounds: [], alive: false, unread: [], signals: 0 };
    nightOf(null, snap.night_signals || [], skeleton, snap.wind, t, 0, out);
    // each ship in sight's (step 6), as she shows them, into her own axes
    (others || []).forEach(function (o) {
      nightOf(o, o.served.snap.night_signals || [], o.skeleton, o.served.snap.wind, t, snap.ship.heel, out);
    });
    if (live) {
      Object.keys(nightKept).forEach(function (id) {
        if (nightKept[id].seen !== t) delete nightKept[id];
      });
    }
    return out;
  }

  /** One ship's night signals at `t` into `out`: hers (`o` null), or a ship in sight's taken into
   *  her own axes (`ShipGL.intoHers`, her heel `heel`), kept by her key with the signal's
   *  breaking out and words (a ship in sight's are served with no key of the hoist's). */
  function nightOf(o, signals, skeleton, wind, t, heel, out) {
    var G = root.ShipGL;
    out.signals += signals.length;
    var drift = P.windVector((wind || {}).apparent_angle || 0);
    var side = drift[1] >= 0 ? 1 : -1;
    var into = function (p) {
      return o ? G.intoHers(p, o, heel) : p;
    };
    signals.forEach(function (sig) {
      if (!skeleton) return;
      var id = (o ? [o.key, sig.since, sig.breaks_out, sig.shown] : [sig.key, sig.breaks_out, sig.shown]).join("|");
      var k = nightKept[id];
      if (!k) {
        var num = 0;
        id.split("").forEach(function (ch) {
          num = (num * 31 + ch.charCodeAt(0)) % 9973;
        });
        k = nightKept[id] = { show: G.nightShow(sig.shown), num: num };
      }
      k.seen = t;
      var show = k.show, s = t - sig.breaks_out;
      // what moves of it: its lanterns as they are shown, its rockets and its fires (its guns are
      // her rounds, served)
      var last = Math.max.apply(null, [0].concat(show.lights.map(function (L) { return L.t; }), show.rockets.map(function (r) { return r + G.ROCKET_S; }), show.fires.map(function (f) { return f.t + G.FALSE_FIRE_S; })));
      if (s < last + (glView.smoke && show.fires.length ? P.constants.PLUME_LIFE_S : 0)) out.alive = true;
      out.unread = out.unread.concat(show.unread);
      if (glView.light) {
        G.signalLampsOf(skeleton, show, s).forEach(function (p) {
          out.lamps.push(into(p));
        });
        G.signalFlashesOf(skeleton, show, s, side, k.num).forEach(function (f) {
          out.flashes.push(o ? Object.assign({}, f, { at: into(f.at) }) : f);
        });
      }
      if (glView.smoke) {
        G.signalSmokeOf(skeleton, show, side, k.num).forEach(function (r) {
          if (s - r.dt < 0 || s - r.dt > P.constants.PLUME_LIFE_S) return;
          out.rounds.push({ tick: sig.breaks_out + r.dt, muzzle: into(r.muzzle), dir: o ? G.intoHers(r.dir, o, heel, true) : r.dir, scale: r.scale, seed: r.seed });
        });
      }
    });
  }

  // -- step 6: the ships in sight in the WebGL view (above) ---------------------------------

  var SHIPS_MAX = 4, SHIPS_LINES_M = 1500, SHIPS_FLAGS_M = 4000, SHIPS_CLOTH_M = 1000, SCENE_EYE_M = 400;
  // each one's drawing by her key, asked once; her skeleton and mesh kept while what is served of
  // her is the same; her rounds kept as served, so that each one's smoke is read once
  var shipsSeen = { graphs: {}, getting: {}, kept: {}, rounds: {}, tries: {} };

  // An ask that fails (an answer not ok, or none) is asked again only after a back-off, doubling
  // from ASK_BACK_MS to ASK_BACK_MAX_MS, and at most ASK_TRIES times in all (the lead's nudge
  // 292, must 1: the coast's ask answered 500 was made 78 times in five seconds, and a ship's
  // drawing answered 404 on every frame while she was served, each ask taking the game's lock).
  // Judgement: a game restarting answers within a few seconds; one that has not in a minute and
  // more of asks is not going to by the page asking harder.
  var ASK_BACK_MS = 1000, ASK_BACK_MAX_MS = 16000, ASK_TRIES = 6;

  /** Whether an ask may be made now: never failed, or failed fewer than ASK_TRIES times and its
   *  back-off run out. */
  function askable(tries, now) {
    return !tries.failed || (tries.failed < ASK_TRIES && now >= tries.after);
  }

  /** An ask failed: counted, and the next held back by the doubled wait. */
  function askFailed(tries, now) {
    tries.failed = (tries.failed || 0) + 1;
    tries.after = now + Math.min(ASK_BACK_MAX_MS, ASK_BACK_MS * Math.pow(2, tries.failed - 1));
  }

  /** Each ship in sight's drawing asked of the server once, by her key, while she is served;
   *  a failed ask asked again only as `askable` allows. */
  function askGraphs(snap) {
    var now = Date.now();
    (snap.ships || []).forEach(function (s) {
      if (shipsSeen.graphs[s.key] || shipsSeen.getting[s.key]) return;
      var tries = shipsSeen.tries[s.key] || (shipsSeen.tries[s.key] = {});
      if (!askable(tries, now)) return;
      shipsSeen.getting[s.key] = true;
      fetch("/api/sail/" + encodeURIComponent(s.key))
        .then(function (r) {
          return r.ok ? r.json() : null;
        })
        .then(function (graph) {
          shipsSeen.getting[s.key] = false;
          if (!graph) return askFailed(tries, Date.now());
          shipsSeen.graphs[s.key] = graph;
          if (glView.on) drawShip();
        })
        .catch(function () {
          shipsSeen.getting[s.key] = false;
          askFailed(tries, Date.now());
        });
    });
  }

  // The coast (step 7): asked of the game (`GET /api/coast`) as an unnamed surface in metres north
  // and east of her where it was read, as far as it is in sight, and carried between asks by her
  // own way through the water as served (her heading, leeway and speed: the page's own reckoning,
  // never her run over the ground); asked again once that run passes COAST_ASK_M or the surface
  // is COAST_ASK_S of the game's clock old, when it is drawn at her true place again (judgement:
  // a quarter of the near ring's cells' width is 6 m, and a stream of a knot carries her 15 m in
  // the time).
  var COAST_ASK_M = 150, COAST_ASK_S = 30;
  var coastSeen = { drawn: null, asking: false, none: false, run: [0, 0], runs: {}, tick: null, tries: {} };

  /** Her run through the water since the last snapshot taken, added to the page's sum and kept
   *  by tick, so that a surface read at a tick is carried from that tick. */
  function coastRun(snap) {
    var C = coastSeen, s = snap.ship || {};
    if (C.tick !== null && snap.tick > C.tick && typeof s.heading === "number") {
      var v = ((s.speed_through_water || 0) * 1852) / 3600, dt = snap.tick - C.tick;
      var course = s.heading + U.rad(s.leeway || 0);
      C.run = [C.run[0] + v * dt * Math.cos(course), C.run[1] + v * dt * Math.sin(course)];
    }
    if (C.tick === null || snap.tick !== C.tick) {
      C.runs[snap.tick] = C.run.slice();
      Object.keys(C.runs).forEach(function (t) {
        if (Number(t) < snap.tick - 4 * COAST_ASK_S) delete C.runs[t];
      });
    }
    C.tick = snap.tick;
  }

  /** The coast for the WebGL's `opts.coast`, or null: the surface last served, turned by her
   *  heading and placed where it was read from where she is now by her run since; asked anew as
   *  above. */
  function coastOf(snap) {
    var C = coastSeen;
    coastRun(snap);
    if (C.none || !snap.ship || typeof snap.ship.heading !== "number") return null;
    var d = C.drawn;
    var since = d ? [C.run[0] - d.from[0], C.run[1] - d.from[1]] : null;
    var stale = !d || Math.hypot(since[0], since[1]) > COAST_ASK_M || snap.tick - d.served.tick > COAST_ASK_S;
    if (stale && !C.asking && askable(C.tries, Date.now())) {
      C.asking = true;
      fetch("/api/coast")
        .then(function (r) {
          if (r.status === 404) C.none = true;
          return r.ok ? r.json() : null;
        })
        .then(function (served) {
          C.asking = false;
          if (!served) return C.none ? null : askFailed(C.tries, Date.now());
          C.tries = {};
          // a heights tile the game could not read: the files' fault, said once on the panel in
          // the game's words and not the ship's (nudge 293); its coast comes as the stand-in
          if (served.files && !glView.filesWords) {
            glView.filesWords = String(served.files);
            noticeGL();
          }
          var from = C.runs[served.tick] || C.run;
          C.drawn = { served: served, from: from.slice(), mesh: null, turn: 0, at: [0, 0] };
          if (glView.on) drawShip();
        })
        .catch(function () {
          C.asking = false;
          askFailed(C.tries, Date.now());
        });
    }
    if (!d) return null;
    var h = snap.ship.heading, ch = Math.cos(h), sh = Math.sin(h), n = -since[0], e = -since[1];
    d.turn = -h;
    d.at = [n * ch + e * sh, -n * sh + e * ch];
    return d;
  }

  /** The ships in sight for the WebGL's `others`, nearest first: each one's skeleton and mesh
   *  made anew only as what is served of her changes, with her place, heading and heel as
   *  served, her lanterns, and her flags' cloth within SHIPS_CLOTH_M; those no longer served let
   *  go. The pilot's, reading the snapshot. */
  function shipsIn(snap, t) {
    var out = [], served = {};
    (snap.ships || []).slice(0, SHIPS_MAX).forEach(function (s) {
      served[s.key] = true;
      var g = shipsSeen.graphs[s.key];
      if (!g || g.undrawn) return;
      var lines = s.range_m <= SHIPS_LINES_M, flags = s.range_m <= SHIPS_FLAGS_M, cloth = glView.cloth && s.range_m <= SHIPS_CLOTH_M;
      if (s.seen === undefined) s.seen = JSON.stringify(s.snap);
      var key = [lines, flags, cloth, glView.aback, glView.hull, s.seen].join("|");
      var k = shipsSeen.kept[s.key];
      if (!k || k.key !== key) {
        var sk = P.buildSkeleton(g, s.snap);
        k = shipsSeen.kept[s.key] = { key: key, skeleton: sk, mesh: root.ShipGL.meshOf(sk, { hull: glView.hull, noLines: !lines, noFlags: !flags || cloth, aback: glView.aback }) };
      }
      var o = { key: s.key, skeleton: k.skeleton, mesh: k.mesh, heel: s.heel, heading: s.heading, at: s.at, lanterns: s.snap.lights && s.snap.lights !== "none" ? s.snap.lights : null, served: s, graph: g };
      o.rounds = servedRoundsOf(shipsSeen.rounds[s.key] || (shipsSeen.rounds[s.key] = {}), s.snap.rounds || []);
      if (cloth) o.cloth = clothIn(s.snap, t);
      out.push(o);
    });
    Object.keys(shipsSeen.kept).forEach(function (key) {
      if (served[key]) return;
      delete shipsSeen.kept[key];
      delete shipsSeen.rounds[key];
    });
    return out;
  }

  /** A ship in sight's flashes alive at `t` from her rounds, taken into her own axes (her heel
   *  `heel`). The pilot's. */
  function flashesFor(o, t, heel) {
    var fs = o.rounds, g = o.graph;
    if (!fs.length || !g) return [];
    var charge = chargeOf(g);
    return P.effects(g, o.served.snap, fs, t, {})
      .figures.filter(function (f) {
        return f.cls === "flash";
      })
      .map(function (f) {
        var round = fs[Number(f.id.split(".")[1])];
        var left = 1 - (t - round.tick) / P.constants.FLASH_S;
        return { at: root.ShipGL.intoHers(f.at, o, heel), radius: f.radius, strength: left * left * ((charge[round.gun] || 6) / 6) };
      });
  }

  /** A ship in sight's rounds whose smoke may be alive, read once from each one's plume as hers
   *  are (`smokeIn`), taken into her own axes. The pilot's. */
  function roundsFor(o, heel) {
    var out = [], fs = o.rounds, g = o.graph, sn = o.served.snap;
    if (!fs.length || !g) return out;
    var drift = airDrift(sn), charge = chargeOf(g);
    fs.forEach(function (f) {
      if (!f.smokeFrom) {
        var plume = P.effects(g, sn, [f], f.tick + 1, {}).figures.filter(function (x) {
          return x.cls === "plume";
        })[0];
        if (!plume) return;
        var go = [plume.centre[0] - drift[0], plume.centre[1] - drift[1], plume.centre[2] - drift[2]];
        var n = Math.sqrt(go[0] * go[0] + go[1] * go[1] + go[2] * go[2]) || 1;
        var seed = 0;
        (o.key + String(f.gun)).split("").forEach(function (ch) {
          seed = (seed * 31 + ch.charCodeAt(0)) % 9973;
        });
        f.smokeFrom = { muzzle: plume.origin, dir: [go[0] / n, go[1] / n, go[2] / n], scale: Math.pow((charge[f.gun] || 6) / 6, 1 / 3), seed: ((seed + f.tick * 7.31) % 1000) / 10 };
      }
      var k = f.smokeFrom;
      out.push({ tick: f.tick, muzzle: root.ShipGL.intoHers(k.muzzle, o, heel), dir: root.ShipGL.intoHers(k.dir, o, heel, true), scale: k.scale, seed: k.seed });
    });
    return out;
  }

  /** The ships in sight's flashes alive at `t`, in her own axes. The pilot's. */
  function othersFlashes(snap, others, t) {
    var out = [];
    others.forEach(function (o) {
      out = out.concat(flashesFor(o, t, snap.ship.heel));
    });
    return out;
  }

  /** The ships in sight's rounds whose smoke may be alive, in her own axes. The pilot's. */
  function othersRounds(snap, others) {
    var out = [];
    others.forEach(function (o) {
      out = out.concat(roundsFor(o, snap.ship.heel));
    });
    return out;
  }

  // The sun (step 3; the lead's ruling, nudge 237): the engine serves its true bearing from her
  // to a whole degree and its altitude to a tenth, once a game minute, on the minute (`snap.sun`).
  // The view eases from the sun drawn when a minute's sun comes to the one served, over
  // SUN_EASE_S of the game's clock from the minute it stands for, and never past it, so that
  // the drawn sun runs up to a minute behind the served. Only a sun served the minute after the
  // last is eased to; on a fresh page, or with the clock moved on by more than a minute or back,
  // the served sun is drawn at once. In her own axes it is turned by her served heading.
  var SUN_EASE_S = 60;
  var sunEase = { from: null, to: null, at: null };

  /** The game's tick of the whole minute a snapshot's sun stands for: its tick less the
   *  seconds of the ship's clock (`ship_time`, which keeps the start and the tick together). */
  function sunMinute(snap) {
    var m = /:(\d\d)(?:\.\d+)?$/.exec(String(snap.ship_time || ""));
    return snap.tick - (m ? Number(m[1]) : 0);
  }

  /** The sun drawn at the game's time `t`: {bearing, altitude} in degrees, eased (above). */
  function sunDrawn(t) {
    var E = sunEase;
    if (!E.to) return null;
    var k = Math.min(Math.max((t - E.at) / SUN_EASE_S, 0), 1);
    var turn = ((((E.to.bearing - E.from.bearing) % 360) + 540) % 360) - 180;
    return { bearing: E.from.bearing + turn * k, altitude: E.from.altitude + (E.to.altitude - E.from.altitude) * k };
  }

  /** A snapshot's sun taken: eased to from the sun drawn now where it is the next minute's,
   *  else drawn at once. */
  function takeSun(snap) {
    var s = snap.sun, E = sunEase;
    if (!s || typeof s.bearing_deg !== "number" || typeof s.altitude_deg !== "number") return;
    var at = sunMinute(snap);
    if (E.to && at === E.at) return;
    var to = { bearing: s.bearing_deg, altitude: s.altitude_deg };
    var next = E.to && at - E.at === SUN_EASE_S;
    E.from = next ? sunDrawn(gameNow(snap)) : to;
    E.to = to;
    E.at = at;
  }

  /** Whether the drawn sun is still on its way to the served one. */
  function sunEasing(t) {
    var E = sunEase;
    return !!E.to && (E.from.bearing !== E.to.bearing || E.from.altitude !== E.to.altitude) && t < E.at + SUN_EASE_S;
  }

  /** The sun along a unit vector in her own axes (x ahead, y to starboard, z up), or null: the
   *  address's fixed sun, else the served sun as drawn now, turned by her heading. */
  function sunVector(snap) {
    if (typeof snap.ship.heading !== "number") return null;
    var s = glView.sun;
    if (!s) {
      var d = sunDrawn(gameNow(snap));
      if (!d) return null;
      s = { azimuth: U.rad(d.bearing), elevation: U.rad(d.altitude) };
    }
    var rel = s.azimuth - snap.ship.heading, ce = Math.cos(s.elevation);
    return [Math.cos(rel) * ce, Math.sin(rel) * ce, Math.sin(s.elevation)];
  }

  // The page's clock (the pilot's, the owner's V-g36), which what moves in the view draws by:
  // the game's time carried on between snapshots at the rate the snapshots come at and eased
  // toward them, never clamped, so that a snapshot that comes late does not stop it (today's
  // `clockAt`, which the SVG's action draws by, runs at the clock's compression, stops at the
  // next snapshot's tick and waits for it; the lead's ruling with the nine: it stays so there).
  // - Its rate: the game's seconds a real second between the snapshots' arrivals, each new pair
  //   weighed in by CLOCK_RATE_WEIGHT; the compression at first, again after a hold or a change
  //   of compression (a server that cannot keep up runs slower than its compression).
  // - It runs CLOCK_LAG_S of real time behind the newest snapshot's clock, so that a snapshot up
  //   to that late is in hand before its time is drawn (judgement).
  // - It gains on that clock, or falls back toward it, by its error over CLOCK_EASE_S of real
  //   time, at between CLOCK_RATE's half and one and a half times the compression, never
  //   backward; it steps, forward or back, only to an error beyond three snapshots' ticks or two
  //   real seconds' (a new game, the clock moved on by hand).
  // - Held, it runs on to the held tick at half the compression and stops there.
  var CLOCK_LAG_S = 0.1, CLOCK_EASE_S = 1, CLOCK_RATE = [0.5, 1.5], CLOCK_RATE_WEIGHT = 0.3;
  var pageClock = { t: null, ms: null, rate: null, comp: null, tick: null, arrived: null };

  /** The game's clock now, in seconds, as the view draws it (above). */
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

  /** Her flags' cloth at the game's clock as drawn, `t`, and the page's own, in the served
   *  apparent wind (step 5, the pilot's). */
  function clothIn(snap, t) {
    var wind = snap.wind || {};
    return { t: t, wall: performance.now() / 1000, angle: wind.apparent_angle || 0, speed: wind.apparent_speed || 0 };
  }

  /** A frame of what moves in the view on the game's clock (the pilot's loop; in step 3 the
   *  sun as it eases, in step 4 her rounds and her night signals, in step 5 the cloth), drawn
   *  while the clock has moved since the last and nothing of the action is drawing her; it stops
   *  when nothing moves. */
  function clothFrame() {
    glView.clothRaf = null;
    var snap = state.snapshot;
    if (!glView.on || !snap) return;
    var t = gameNow(snap);
    var easing = !glView.sun && sunEasing(glView.clothAt === null ? t : glView.clothAt);
    if (!easing && !glView.roundsAlive && !glView.nightAlive && !glView.cloth && !glView.seaDrawn) return;
    if (state.action.raf === null && t !== glView.clothAt) drawShip();
    // held, and drawn at the held tick: nothing moves until the next snapshot starts it again
    if (!(state.driver || {}).running && t >= snap.tick && glView.clothAt === t) return;
    glView.clothRaf = requestAnimationFrame(clothFrame);
  }

  function startCloth() {
    if (glView.clothRaf === null && glView.on && typeof requestAnimationFrame === "function") {
      glView.clothRaf = requestAnimationFrame(clothFrame);
    }
  }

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

  /** The caption's words in its band, as the SVG writes them, fitted to the band's width: made
   *  smaller until they fit, to CAPTION_LEAST_PX, and on more lines than one past it. */
  function captionIn(band, info) {
    band.textContent = info.name + "  ·  viewed from " + info.facingWords + "  ·  heel " + info.heelWords;
    band.style.fontSize = "";
    band.style.whiteSpace = "";
    var size = parseFloat(getComputedStyle(band).fontSize) || 13;
    // a few steps, each by the share it is too wide by: a line's width is not quite in
    // proportion to its size
    for (var i = 0; i < 4 && band.scrollWidth > band.clientWidth && size > CAPTION_LEAST_PX; i++) {
      size = Math.max(CAPTION_LEAST_PX, (size * band.clientWidth) / band.scrollWidth - 0.05);
      band.style.fontSize = size.toFixed(2) + "px";
    }
    if (band.scrollWidth > band.clientWidth) band.style.whiteSpace = "normal";
  }

  /** The SVG's own layers under the canvas: each of `hidden` (the layers' classes) hidden, the
   *  rest shown as the SVG view draws them. */
  function svgLayers(hidden) {
    Array.prototype.forEach.call(svg.querySelectorAll(".sky, .sea, .sea-line, .effects"), function (e) {
      var hide = hidden.some(function (k) {
        return e.classList.contains(k);
      });
      e.style.display = hide ? "none" : "";
    });
  }

  function hideGL() {
    if (glView.canvas) glView.canvas.hidden = true;
    var band = $("ship-caption");
    if (band) band.hidden = true;
    svg.style.background = "";
    var sky = svg.querySelector(".sky");
    if (sky) sky.style.fill = "";
    svgLayers([]);
    viewControls();
  }

  function drawShipGL(snap, facing, outs, info) {
    var canvas = glView.canvas;
    if (!root.ShipGL || !canvas) return false;
    var band = $("ship-caption");
    band.hidden = false;
    captionIn(band, info);
    viewControls();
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
    // a new snapshot's mesh keeps her hull's from the last (`ShipGL.meshOf`)
    var meshOpts = { hull: glView.hull, aback: glView.aback, noFlags: glView.cloth };
    var mesh = same ? glView.mesh : root.ShipGL.meshOf(skeleton, meshOpts, glView.mesh);
    var orbit = glView.orbit ? glView.cam || (orbitHome(), glView.cam) : null;
    // step 4: her rounds as served, their flashes and smoke, and her night signals, on the game's
    // clock as drawn
    var t = gameNow(snap);
    var rounds = glView.flash || glView.smoke ? servedRounds(snap) : [];
    var flashes = glView.flash ? flashesOf(snap, rounds, t) : [];
    var smoke = glView.smoke ? smokeIn(snap, rounds, t) : null;
    // step 6: the ships in sight, their rounds' flashes and smoke and their night signals
    if (glView.ships) askGraphs(snap);
    var others = glView.ships ? shipsIn(snap, t) : [];
    // step 7: the coast in sight
    var coast = glView.coast ? coastOf(snap) : null;
    var theirs = [].concat.apply([], others.map(function (o) { return o.rounds; }));
    if (glView.flash && theirs.length) flashes = flashes.concat(othersFlashes(snap, others, t));
    if (glView.smoke && theirs.length) smoke = { rounds: (smoke ? smoke.rounds : []).concat(othersRounds(snap, others)), t: t, drift: airDrift(snap) };
    var night = nightIn(snap, skeleton, t, true, others);
    if (night.flashes.length) flashes = flashes.concat(night.flashes);
    if (night.rounds.length) smoke = { rounds: (smoke ? smoke.rounds : []).concat(night.rounds), t: t, drift: airDrift(snap) };
    glView.night = night;
    glView.nightAlive = night.alive;
    glView.roundsAlive = roundsAliveAt(rounds.concat(theirs), t);
    // step 8: the seaway, her roll on her served heel, and the ships in sight riding it
    var sw = glView.sea ? seawayNow(snap) : null;
    var sea = sw ? root.ShipGL.seawayAt(sw, t) : null;
    if (sw && others.length) others = ridden(sw, others, t, !!orbit);
    glView.seaDrawn = !!sea;
    var made = root.ShipGL.render(canvas, skeleton, facing, snap.ship.heel + (sea ? sea.roll : 0), {
      mesh: mesh,
      pxRatio: dpr,
      light: glView.light ? sunVector(snap) : null,
      shadow: glView.shadow,
      lanterns: herLanterns(snap),
      signalLamps: night.lamps,
      orbit: orbit,
      haze: orbit || others.length || coast ? hazeOf(snap) : 0,
      wind: snap.wind ? snap.wind.mean_speed : 0,
      flashes: flashes,
      smoke: smoke,
      cloth: glView.cloth ? clothIn(snap, t) : null,
      others: others,
      coast: coast,
      eye: !orbit && (others.length || coast) ? SCENE_EYE_M : 0,
      hull: glView.hull,
      aback: glView.aback,
      heave: sea && orbit ? sea.heave : 0,
      waves: sea && orbit ? sea.waves : null,
    });
    glView.othersDrawn = others.map(function (o) {
      return o.key;
    });
    if (!made) {
      // no WebGL2 here, or the view would not start (a program the browser's card will not
      // compile, the page reader's nudge 279): the SVG from now on, the panel saying which
      glView.none = true;
      glView.failed = !!root.ShipGL.failed(canvas);
      band.hidden = true;
      noticeGL();
      viewControls();
      return false;
    }
    glView.snap = outs ? null : snap;
    glView.skeleton = outs ? null : skeleton;
    glView.mesh = made.mesh;
    glView.meshCloth = glView.cloth;
    glView.meshAback = glView.aback;
    glView.clothAt = t; // the game's clock as drawn: a frame draws again only as it moves
    // the SVG under the canvas: the sky and the action's layers, no figures, no caption
    root.ShipView.render(svg, { figures: [], bounds: made.bounds }, null);
    svg.style.background = made.light ? made.light.sky : "";
    var sky = svg.querySelector(".sky");
    if (sky) sky.style.fill = made.light ? made.light.sky : "";
    if (made.orbit) {
      // kept within its limits; the WebGL draws the sky and the sea to the horizon, the SVG's
      // sky, sea, sea line and effects hidden under it
      glView.cam.tilt = made.orbit.tilt;
      glView.cam.zoom = made.orbit.zoom;
      svgLayers(["sky", "sea", "sea-line", "effects"]);
    } else {
      // the fixed view's sea is the WebGL's, the panel's whole width (nudge 194): the SVG's sea
      // and sea line, drawn to her box's width alone, are hidden under it, or they show through
      // the WebGL's horizon, a row it covers only in part, as a dark line within the box
      svgLayers(["sea", "sea-line"]);
    }
    canvas.hidden = false;
    made.ms.skeleton = t1 - t0;
    glView.last = made.ms;
    return true;
  }

  /** The panel's notices: the view asked for and not drawn (the browser gives no WebGL2, or the
   *  view would not start in it, or it has taken its context back for now), and a heights tile the
   *  game could not read (said once, nudge 293); and on a line of its own the orbit's words while
   *  it orbits, until its eye is first moved; each hidden otherwise. */
  function noticeGL() {
    var box = $("ship-notice"), how = $("ship-orbit-words");
    if (!box) return;
    var none = glView.failed ? GL_FAILED_WORDS : GL_NONE_WORDS;
    var words = glView.on ? (glView.none ? none : glView.lost ? GL_LOST_WORDS : "") : "";
    if (glView.on && glView.filesWords) {
      words = words ? words + " " + glView.filesWords : glView.filesWords;
    }
    if (box.textContent !== words) box.textContent = words;
    box.hidden = !words;
    if (!how) return;
    var drawn = glView.on && !glView.none && !glView.lost;
    var orbitWords = drawn && glView.orbit && !glView.orbitTold ? ORBIT_WORDS : "";
    if (how.textContent !== orbitWords) how.textContent = orbitWords;
    how.hidden = !orbitWords;
  }

  /** The panel head's two controls, shown while the WebGL view draws: the fixed view or the
   *  orbit, and in the orbit its lock, each saying what a click does. */
  function viewControls() {
    var eye = $("btn-view-eye"), lock = $("btn-view-lock");
    if (!eye || !lock) return;
    var drawn = glView.on && !glView.none && !glView.lost;
    eye.hidden = !drawn;
    lock.hidden = !drawn || !glView.orbit;
    var eyeWords = glView.orbit ? "fixed view" : "orbit";
    if (eye.textContent !== eyeWords) eye.textContent = eyeWords;
    eye.title = glView.orbit ? "the view from afar, abeam of her" : "a free eye about her, dragged round her and tilted";
    var lockWords = glView.orbitWorld ? "turn with her" : "hold bearing";
    if (lock.textContent !== lockWords) lock.textContent = lockWords;
    lock.setAttribute("aria-pressed", glView.orbitWorld ? "true" : "false");
    lock.title = glView.orbitWorld ? "the orbit turns with her again" : "the orbit holds its bearing to the world as she turns under it";
  }

  /** The orbit's drag, wheel and double-click on the canvas; nothing unless it orbits. The eye
   *  once moved, the orbit's words are put away. */
  function orbitControls(canvas) {
    var from = null;
    function orbiting() {
      return glView.on && glView.orbit && !canvas.hidden && state.snapshot;
    }
    function told() {
      if (glView.orbitTold) return;
      glView.orbitTold = true;
      noticeGL();
    }
    canvas.addEventListener("mousedown", function (ev) {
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
      told();
      drawShip();
    });
    window.addEventListener("mouseup", function () {
      from = null;
    });
    canvas.addEventListener(
      "wheel",
      function (ev) {
        if (!orbiting()) return;
        ev.preventDefault();
        if (!glView.cam) orbitHome();
        glView.cam.zoom *= Math.exp(ev.deltaY * ORBIT_ZOOM_STEP);
        told();
        drawShip();
      },
      { passive: false }
    );
    canvas.addEventListener("dblclick", function () {
      if (!orbiting()) return;
      state.facingOverride = null;
      orbitHome();
      told();
      drawShip();
    });
  }

  /** The words under the pointer over the canvas, as its title, at most once a frame. */
  function hoverGL(ev) {
    glView.hover = [ev.offsetX, ev.offsetY];
    if (glView.hoverRaf) return;
    glView.hoverRaf = requestAnimationFrame(function () {
      glView.hoverRaf = null;
      var at = glView.hover && root.ShipGL ? root.ShipGL.figureAt(glView.canvas, glView.hover[0], glView.hover[1]) : null;
      var words = at ? at.words : "";
      if (glView.canvas.title !== words) glView.canvas.title = words;
    });
  }

  function watchGL(canvas) {
    glView.canvas = canvas;
    canvas.addEventListener("mousemove", hoverGL);
    canvas.addEventListener("mouseleave", function () {
      glView.hover = null;
      canvas.title = "";
    });
    // a context lost: the SVG draws her until the browser gives it back (its loss refused, so
    // that it may), then the canvas again, every program and her vertices on the card anew
    canvas.addEventListener("webglcontextlost", function (ev) {
      ev.preventDefault();
      glView.lost = true;
      drawShip();
    });
    canvas.addEventListener("webglcontextrestored", function () {
      glView.lost = false;
      glView.snap = null;
      glView.skeleton = null;
      glView.mesh = null;
      drawShip();
    });
  }

  // -- the action between snapshots (package 81, Design-ViewerAction.md §4, §6) -----------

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
    A.firings = A.firings
      .filter(function (f) {
        return snap.tick - f.tick <= P.constants.PLUME_LIFE_S;
      })
      .concat(P.firingsBetween(prev, snap));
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
    // the WebGL view's on the page's clock (the pilot's, V-g36), today's on `clockAt` as before
    var gl = glView.on && !glView.none && !glView.lost;
    var t = gl ? gameNow(snap) : P.clockAt(snap.tick, A.arrived, performance.now(), d.compression, d.running, d.snapshot_every);
    var e = P.effects(state.ship, snap, A.firings, t, A.runs);
    var moving = Object.keys(e.moving).length > 0;
    // the WebGL's rounds and night signals (step 4) drawn as the game's clock moves while any is
    // alive, and her flags' cloth (step 5) as it moves (`clothFrame` leaves them to this frame
    // while it runs)
    var glMoving = gl && t !== glView.clothAt && (glView.roundsAlive || glView.nightAlive || glView.cloth || glView.seaDrawn);
    if (moving || A.wasMoving || glMoving) drawShip(moving ? e.moving : null);
    A.wasMoving = moving;
    // where the WebGL draws the flashes or the smoke, the SVG's are left out
    var shown = e.figures.filter(function (f) {
      return !(gl && glView.flash && f.cls === "flash") && !(gl && glView.smoke && f.cls === "plume");
    });
    root.ShipView.renderEffects(svg, P.projectEffects(shown, A.facing, A.heel));
    // a round yet to come at the page's clock keeps the frames going until it is drawn: a held
    // page has no snapshot to start them again, and its clock eases on to the round's tick
    // (the lead's nudge 291, the page's must 1: the round itself waited for)
    var pending = (A.firings || []).some(function (f) {
      return f.tick > t;
    });
    if (e.alive || pending) A.raf = requestAnimationFrame(actionFrame);
    else startCloth();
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
    var prev = state.snapshot;
    noteAction(prev, snap);
    holdBearing(prev, snap);
    state.snapshot = snap;
    if (snap.driver) state.driver = snap.driver;
    takeSun(snap);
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
    startCloth();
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
      } else if (data.type === "restart") {
        // a new game taken up from the harbour (package 59): the page reads it from its start
        location.reload();
      }
    };
  }

  // -- the page's own pictures, for a measure (package 45; package 135, step 2) ----------

  /** A picture drawn on request by the painter's functions (`painter.js`), for a measure
   *  or a test: `picture('chart', 'whole')` (no span: the page's own view) or
   *  `picture('ship', 90)` (degrees from the bow; none: abeam to leeward); resolves to
   *  {width, height, ms, span, png} (a data URL). No station is served this page's. */
  function picture(view, arg) {
    var Pt = root.FreeSailPainter;
    var made;
    try {
      made = view === "chart" ? Promise.resolve(Pt.chartPicture(seaMap, state.snapshot, arg || "")) : Pt.shipPicture(state.ship, state.snapshot, arg);
    } catch (e) {
      made = Promise.reject(e);
    }
    return made.then(function (got) {
      var c = got.canvas;
      return { width: c.width, height: c.height, ms: got.ms, span: got.span, png: c.toDataURL("image/png") };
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
  // The rose and the pencil are the chart's (map.js); here the buttons, the list of marks
  // and the server's route (/api/marks). A mark goes to the server, which keeps
  // it with the game and sends the list back to every page on the socket; nothing else
  // reads it.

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

  // -- wiring -----------------------------------------------------------------------

  function init() {
    log = new root.LogPanel($("log-list"));
    seaMap = new root.SeaMap($("map"));
    svg = $("ship-view");

    var params = new URLSearchParams(location.search);
    if (params.has("facing")) {
      var f = Number(params.get("facing"));
      if (!isNaN(f)) state.facingOverride = U.rad(f);
    }
    if ($("ship-gl")) {
      watchGL($("ship-gl"));
      orbitControls($("ship-gl"));
    }
    // package 135: the WebGL view, behind its switch; the key g live only where it was given
    glView.on = glView.key = params.get("view") === "webgl";
    readSwitches(params);
    // the harbour's view table (step 3b), read when the page opens, under the address switches
    fetch("/api/harbour/view")
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (view) {
        if (!view) return;
        readSettings(params, view);
        drawShip();
      })
      .catch(function () { /* no table: every part on, as before */ });
    // the panel head's controls (step 3): the fixed view and back, and the orbit's lock
    $("btn-view-eye").addEventListener("click", function () {
      glView.orbit = !glView.orbit;
      if (glView.orbit && !glView.cam) orbitHome();
      drawShip();
    });
    $("btn-view-lock").addEventListener("click", function () {
      glView.orbitWorld = !glView.orbitWorld;
      drawShip();
    });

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
    // Escape in the chart's own fields puts its tool down, as it does outside the boxes. The
    // page's keydown leaves a key typed in a field to the field, and the note's button puts
    // the focus in the note's words (package 135's keys hash, the lead's nudge 219).
    ["mark-note-text", "mark-ring-nm"].forEach(function (id) {
      $(id).addEventListener("keydown", function (ev) {
        if (ev.key !== "Escape" || ev.ctrlKey || ev.metaKey || ev.altKey) return;
        if (seaMap.cancel()) ev.preventDefault();
      });
    });
    $("btn-marks-clear").addEventListener("click", function () {
      if (seaMap.marks.length && root.confirm("Rub out every line, ring and note?")) {
        fetch("/api/marks", { method: "DELETE" });
      }
    });
    drawMarksPane();

    // The page's keys outside the boxes (package 135's keys hash: the owner's V-g47, the
    // lead's nudges 206 to 208). The game is typed, and a key pressed outside the order box
    // must not change what the player sees or does: the keys kept are never typed in an
    // order, and the page says them. Escape puts the chart's tool down; [ and ] turn the view
    // a point at a time, and \ brings it back to her lee side (the ship's panel head says
    // so). The chart's tools are its buttons. On a page opened with `?view=webgl` alone, g
    // turns the new view off and on, a tester's key until the default switches (step 1b).
    document.addEventListener("keydown", function (ev) {
      if (ev.target === input || /^(INPUT|TEXTAREA|SELECT)$/.test(ev.target.tagName || "")) return;
      if (ev.ctrlKey || ev.metaKey || ev.altKey) return;
      if (ev.key === "Escape" && seaMap.cancel()) return;
      if (ev.key === "g" && glView.key) {
        // package 135: the WebGL view off or on, on a page opened with `?view=webgl` (step 1b)
        glView.on = !glView.on;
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
      if (glView.on) drawShip(); // the canvas's buffer is the view's size, which the SVG's is not
    });

    input.focus();
    connect();
  }

  // `take`: a snapshot taken as the socket gives it, for the page's tests (step 3)
  // V-g24's check (the pilot's, carried in step 5; tests/test_ship_gl_cloth.py runs it): her
  // served flags (`flags`, and the hoists of her signals) drawn in the WebGL view under every
  // combination of its parts, read from the canvas's own pixels, in this browser on its own card.
  // For each combination the view is drawn as it stands, then once with each served flag left
  // out (its place made no place, so that the others keep their names and their cloth its
  // state), and the pixels that differ are counted. A flag that shows in the view of its camera
  // alone (the orbit's, or the fixed view) and in no pixel under a combination is a fault. Run
  // with the clock held, from the page's console: `FreeSailApp.flagsDrawn()`. The parts are
  // those drawn so far; the ships in sight, the coast and the seaway join with their steps.
  var CHECK_SWITCHES = ["light", "orbit", "flash", "smoke", "cloth", "aback", "shadow"];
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
      return on.orbit ? "orbit" : "fixed";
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
    // each camera's view alone: the fixed view; the orbit
    var alone = {};
    rows.forEach(function (r) {
      var only = r.on.length === 0 || (r.on.length === 1 && r.on[0] === "orbit");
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

  /** The keys of the ships in sight the WebGL view drew last (step 6), nearest first. */
  function shipsDrawn() {
    return (glView.othersDrawn || []).slice();
  }

  // `parts`: the harbour's view table as this page read it (step 3b), null until it has
  root.FreeSailApp = {
    init: init,
    state: state,
    drawShip: drawShip,
    picture: picture,
    take: onSnapshot,
    flagsDrawn: flagsDrawn,
    shipsDrawn: shipsDrawn,
    parts: function () { return glView.parts || null; },
    // each built part on or off as this page holds it, its switch and its setting read
    /** The coast as the page holds it (step 7), for the tests: the tick it was read at, its
     *  rings, and its turn and place as last drawn; null before any is served. */
    coastDrawn: function () {
      var d = coastSeen.drawn;
      return d ? { tick: d.served.tick, rings: d.served.rings.length, turn: d.turn, at: d.at.slice() } : null;
    },
    /** Her rounds as the WebGL view holds them (steps 4 and 8), for the tests: each one's gun,
     *  its drawn tick, its served moment where the named roll moved it, and the roll's name. */
    roundsDrawn: function () {
      return Object.keys(roundsKept).map(function (k) {
        var f = roundsKept[k];
        return { gun: f.gun, tick: f.tick, base: f.base === undefined ? null : f.base, rolled: f.rolled || null };
      });
    },
    /** The asks' back-off and bound (nudge 292, must 1), for the tests. */
    asking: { askable: askable, askFailed: askFailed, tries: ASK_TRIES, firstMs: ASK_BACK_MS },
    drawnParts: function () {
      return {
        light: glView.light,
        shadow: glView.shadow,
        aback: glView.aback,
        flash: glView.flash,
        smoke: glView.smoke,
        cloth: glView.cloth,
        ships: glView.ships,
        coast: glView.coast,
        sea: glView.sea,
      };
    },
  };
  document.addEventListener("DOMContentLoaded", init);
})(window);
