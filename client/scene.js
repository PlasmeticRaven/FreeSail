/* scene.js: what the WebGL view draws besides her, made from what the game serves (package 135,
 * step 9).
 *
 * The page's live view (`app.js`) and the server's painter (`painter.js`, the model's picture)
 * draw with the same code: her rounds as served and their flashes and smoke, her night signals,
 * the ships in sight from their drawings with their rounds and signals, the seaway and each ship
 * riding it, the air's haze, and the cloth's clock. It was the page's own (steps 4 to 8, the
 * pilot's, carried), moved here whole for step 9 so that the picture is drawn as the view is (the
 * plan's step 9: "the nearest is the same drawing code in the painter's page").
 *
 * `Scene.make(env)` gives one scene with its own keeping (each round's smoke read once, each night
 * signal's show, each ship in sight's skeleton and mesh, the seaway): the page keeps one for its
 * life; the painter makes one for each picture, so that the same state gives the same picture.
 * `env`: `ship()`, her drawing; `sw`, the parts' switches (`on`, `flash`, `smoke`, `light`,
 * `cloth`, `aback`, `hull`, `sea`, `ships`, `rigging`), read as they stand at each call; `graphs`, the ships
 * in sight's drawings by their keys; `wall()`, the page's own clock in seconds, for the cloth.
 */
(function (root) {
  "use strict";

  var P = root.Projection;

  // the air's haze where no visibility is served (the pilot's scene's), in sea miles
  var SCENE_VISIBILITY_NM = 10;
  var SHIPS_LINES_M = 1500, SHIPS_CLOTH_M = 1000, SCENE_EYE_M = 400;
  // a ship in sight's ratlines, deadeyes and lanyards drawn within this (judgement: a ratline half
  // an inch thick is a tenth of a pixel there, and her shrouds alone are what is seen)
  var SHIPS_RATLINES_M = 300;
  // within this a ship in sight's guns are drawn as her own are, past it with fewer sides and no
  // tackle (judgement: a gun three metres long is there a dozen pixels to the naked eye)
  var SHIPS_GUNS_M = 300;
  // the step at which a night signal's whole show is read for the picture's frame (judgement: a
  // rocket's stars move a few metres in a quarter of a second)
  var NIGHT_FRAME_S = 0.25;

  function make(env) {
    var S = env.sw;
    // each ship in sight's skeleton and mesh kept while what is served of her is the same, and
    // her rounds kept as served, so that each one's smoke is read once
    var shipsKept = {}, shipsRounds = {};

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
        var sw = S.on && S.sea ? seawayNow(snap) : null, which = rollOrderOf(sw);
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
          if (r.smoke) f.smoke = r.smoke; // another ship's: the size of its smoke, and no charge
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
      var speed = ship.speed_through_water || 0; // metres a second, as served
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
      var g = ((env.ship() && env.ship().guns) || []).filter(function (x) {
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
        var r = root.ShipGL.ridingAt(sw, { at: o.at, heading: o.heading, rollS: s.roll_period_s, lengthM: s.length_m, speed: 0, key: o.key }, t);
        return Object.assign({}, o, { heel: (o.heel || 0) + r.roll, at: [o.at[0], o.at[1], heaving ? r.heave : o.at[2] || 0] });
      });
    }

    /** Whether a round's flash (or, with the smoke, its smoke) is yet to come or alive at `t`. */
    function roundsAliveAt(rounds, t) {
      var life = S.smoke ? P.constants.PLUME_LIFE_S : S.flash ? P.constants.FLASH_S : -1;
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
      var g = env.ship();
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
      var g = env.ship();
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
     *  the view's own draw, which lets go what is no longer served. `heel`: hers as she is drawn,
     *  her roll in it, and `others` as they are drawn, each with her own. */
    function nightIn(snap, skeleton, t, live, others, heel) {
      var out = { lamps: [], flashes: [], rounds: [], alive: false, unread: [], signals: 0 };
      nightOf(null, snap.night_signals || [], skeleton, snap.wind, t, 0, out);
      // each ship in sight's (step 6), as she shows them, into her own axes
      (others || []).forEach(function (o) {
        nightOf(o, o.served.snap.night_signals || [], o.skeleton, o.served.snap.wind, t, heel, out);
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
        if (s < last + (S.smoke && show.fires.length ? P.constants.PLUME_LIFE_S : 0)) out.alive = true;
        out.unread = out.unread.concat(show.unread);
        if (S.light) {
          G.signalLampsOf(skeleton, show, s).forEach(function (p) {
            out.lamps.push(into(p));
          });
          G.signalFlashesOf(skeleton, show, s, side, k.num).forEach(function (f) {
            out.flashes.push(o ? Object.assign({}, f, { at: into(f.at) }) : f);
          });
        }
        if (S.smoke) {
          G.signalSmokeOf(skeleton, show, side, k.num).forEach(function (r) {
            if (s - r.dt < 0 || s - r.dt > P.constants.PLUME_LIFE_S) return;
            out.rounds.push({ tick: sig.breaks_out + r.dt, muzzle: into(r.muzzle), dir: o ? G.intoHers(r.dir, o, heel, true) : r.dir, scale: r.scale, seed: r.seed });
          });
        }
      });
    }

    /** The ships in sight for the WebGL's `others`, nearest first, every one that is served (how
     *  many is the game's to say: `viewer_ships.most_served`): each one's skeleton and mesh
     *  made anew only as what is served of her changes, with her place, heading and heel as
     *  served, her lanterns, and her flags' cloth within SHIPS_CLOTH_M; those no longer served let
     *  go. The pilot's, reading the snapshot. */
    function shipsIn(snap, t) {
      var out = [], served = {};
      (snap.ships || []).forEach(function (s) {
        served[s.key] = true;
        var g = env.graphs[s.key];
        if (!g || g.undrawn) return;
        var lines = s.range_m <= SHIPS_LINES_M, cloth = S.cloth && s.range_m <= SHIPS_CLOTH_M, guns = s.range_m <= SHIPS_GUNS_M ? "fine" : "far";
        if (s.seen === undefined) s.seen = JSON.stringify(s.snap);
        var fine = s.range_m <= SHIPS_RATLINES_M, rigged = S.rigging && lines;
        var key = [lines, cloth, guns, S.aback, S.hull, rigged, rigged && fine, s.seen].join("|");
        var k = shipsKept[s.key];
        if (!k || k.key !== key) {
          var sk = P.buildSkeleton(g, s.snap);
          if (rigged) sk = root.Rigging.rigged(g, s.snap, sk, fine);
          if (lines) sk = root.Inside.opened(g, sk);
          k = shipsKept[s.key] = { key: key, skeleton: sk, mesh: root.ShipGL.meshOf(sk, { hull: S.hull, noLines: !lines, noFlags: cloth, guns: guns, aback: S.aback }) };
        }
        var o = { key: s.key, skeleton: k.skeleton, mesh: k.mesh, heel: s.heel, heading: s.heading, at: s.at, lanterns: s.snap.lights && s.snap.lights !== "none" ? s.snap.lights : null, served: s, graph: g };
        o.rounds = servedRoundsOf(shipsRounds[s.key] || (shipsRounds[s.key] = {}), s.snap.rounds || []);
        if (cloth) o.cloth = clothIn(s.snap, t);
        out.push(o);
      });
      Object.keys(shipsKept).forEach(function (key) {
        if (served[key]) return;
        delete shipsKept[key];
        delete shipsRounds[key];
      });
      return out;
    }

    /** A ship in sight's flashes alive at `t` from her rounds, taken into her own axes (her heel
     *  `heel`). The pilot's. */
    function flashesFor(o, t, heel) {
      var fs = o.rounds, g = o.graph;
      if (!fs.length || !g) return [];
      return P.effects(g, o.served.snap, fs, t, {})
        .figures.filter(function (f) {
          return f.cls === "flash";
        })
        .map(function (f) {
          var round = fs[Number(f.id.split(".")[1])];
          var left = 1 - (t - round.tick) / P.constants.FLASH_S;
          return { at: root.ShipGL.intoHers(f.at, o, heel), radius: f.radius, strength: left * left * Math.pow(round.smoke || 1, 3) };
        });
    }

    /** A ship in sight's rounds whose smoke may be alive, read once from each one's plume as hers
     *  are (`smokeIn`), taken into her own axes. The pilot's. */
    function roundsFor(o, heel) {
      var out = [], fs = o.rounds, g = o.graph, sn = o.served.snap;
      if (!fs.length || !g) return out;
      var drift = airDrift(sn);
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
          f.smokeFrom = { muzzle: plume.origin, dir: [go[0] / n, go[1] / n, go[2] / n], scale: f.smoke || 1, seed: ((seed + f.tick * 7.31) % 1000) / 10 };
        }
        var k = f.smokeFrom;
        out.push({ tick: f.tick, muzzle: root.ShipGL.intoHers(k.muzzle, o, heel), dir: root.ShipGL.intoHers(k.dir, o, heel, true), scale: k.scale, seed: k.seed });
      });
      return out;
    }

    /** The ships in sight's flashes alive at `t`, in her own axes, her heel `heel`. The pilot's. */
    function othersFlashes(others, t, heel) {
      var out = [];
      others.forEach(function (o) {
        out = out.concat(flashesFor(o, t, heel));
      });
      return out;
    }

    /** The ships in sight's rounds whose smoke may be alive, in her own axes, her heel `heel`. The
     *  pilot's. */
    function othersRounds(others, heel) {
      var out = [];
      others.forEach(function (o) {
        out = out.concat(roundsFor(o, heel));
      });
      return out;
    }

    /** Her flags' cloth at the game's clock as drawn, `t`, and the page's own, in the served
     *  apparent wind (step 5, the pilot's). */
    function clothIn(snap, t) {
      var wind = snap.wind || {};
      return { t: t, wall: env.wall(), angle: wind.apparent_angle || 0, speed: wind.apparent_speed || 0 };
    }

    /** All that is drawn besides her at `t`, as the live view draws it (`app.js`, `drawShipGL`)
     *  and the picture (`painter.js`): her rounds, their flashes and smoke, the ships in sight
     *  with theirs, the night signals', and the seaway with each ship in sight riding it
     *  (`heaving`: her heave as her height, in the orbit's sea). `live`: the view's own draw,
     *  which lets go of night signals no longer served. `heel`: hers as she is to be drawn, her
     *  roll in it. The seaway comes first: what another ship makes is put where she is, by her
     *  heel and her roll, and taken into our axes by ours, or it is carried about by our roll
     *  (carried fault 333; the owner, 31 December 2026: "smoke still tracks the roll of the
     *  player, not the ship that fired it"). */
    function compose(snap, skeleton, t, opts) {
      opts = opts || {};
      var rounds = S.flash || S.smoke ? servedRounds(snap) : [];
      var flashes = S.flash ? flashesOf(snap, rounds, t) : [];
      var smoke = S.smoke ? smokeIn(snap, rounds, t) : null;
      var others = S.ships ? shipsIn(snap, t) : [];
      var sw = S.sea ? seawayNow(snap) : null;
      var sea = sw ? root.ShipGL.seawayAt(sw, t) : null, heel = snap.ship.heel + (sea ? sea.roll : 0);
      if (sw && others.length) others = ridden(sw, others, t, !!opts.heaving);
      var theirs = [].concat.apply([], others.map(function (o) { return o.rounds; }));
      if (S.flash && theirs.length) flashes = flashes.concat(othersFlashes(others, t, heel));
      if (S.smoke && theirs.length) smoke = { rounds: (smoke ? smoke.rounds : []).concat(othersRounds(others, heel)), t: t, drift: airDrift(snap) };
      // her oars or her sweeps and each other's as the clock has them, each in the water about her
      // (client/oars.js)
      skeleton.oars = P.oarsDrawn(env.ship(), snap, t, { heel: heel, lift: sea && opts.heaving ? sea.heave : 0, height: waterOver(opts.heaving && sea, null) });
      others.forEach(function (o) {
        o.skeleton.oars = P.oarsDrawn(o.graph, o.served.snap, t, { heel: o.heel || 0, lift: o.at[2] || 0, height: waterOver(opts.heaving && sea, o) }, (root.ShipGL.seedOf(o.key) % 100) / 100);
      });
      var night = nightIn(snap, skeleton, t, !!opts.live, others, heel);
      if (night.flashes.length) flashes = flashes.concat(night.flashes);
      if (night.rounds.length) smoke = { rounds: (smoke ? smoke.rounds : []).concat(night.rounds), t: t, drift: airDrift(snap) };
      return { rounds: rounds, theirs: theirs, flashes: flashes, smoke: smoke, others: others, night: night, seaway: sw, sea: sea, heel: heel, water: waterIn(snap, skeleton, t, sea) };
    }

    /** The height of the seaway `sea` (`ShipGL.seawayAt`'s) at a point about her, or about a ship in sight
     *  `o`, as that ship lies; null with none drawn. */
    function waterOver(sea, o) {
      var w = sea && sea.waves, c = Math.cos((o && o.heading) || 0), s = Math.sin((o && o.heading) || 0);
      return !w ? null : function (x, y) {
        return root.ShipGL.heightOf(w, x * c - y * s + (o ? o.at[0] : 0), x * s + y * c + (o ? o.at[1] : 0));
      };
    }

    // where she meets the water (package 135, the frigate's trial, step 3; client/water.js), all of
    // it from her snapshot: nothing is kept here of an earlier picture
    function waterIn(snap, skeleton, t, sea) {
      var graph = env.ship();
      if (!S.wake || !skeleton.opened || !root.Water || !graph) return null;
      return root.Water.about(graph, snap, t, sea);
    }

    /** Her night signals alive at `t`, each one's whole show (its lanterns, its rockets' stars
     *  and its fires over all their lives, at every NIGHT_FRAME_S): points in her own axes, for
     *  the picture's frame (the lead's ruling 9: a signal still alive is taken into the frame in
     *  one step and held until its last star is out). */
    function nightFrame(snap, skeleton, t) {
      var G = root.ShipGL, out = [];
      var drift = P.windVector((snap.wind || {}).apparent_angle || 0), side = drift[1] >= 0 ? 1 : -1;
      (snap.night_signals || []).forEach(function (sig) {
        var show = G.nightShow(sig.shown), s = t - sig.breaks_out;
        var last = Math.max.apply(null, [0].concat(show.lights.map(function (L) { return L.t; }), show.rockets.map(function (r) { return r + G.ROCKET_S; }), show.fires.map(function (f) { return f.t + G.FALSE_FIRE_S; })));
        if (s < 0 || s > last) return;
        // the signal's own number, as `nightOf` makes it, so that its stars burst where drawn
        var num = 0;
        [sig.key, sig.breaks_out, sig.shown].join("|").split("").forEach(function (ch) {
          num = (num * 31 + ch.charCodeAt(0)) % 9973;
        });
        for (var u = 0; u <= last + 1e-9; u += NIGHT_FRAME_S) {
          G.signalLampsOf(skeleton, show, u).forEach(function (p) {
            out.push(p);
          });
          G.signalFlashesOf(skeleton, show, u, side, num).forEach(function (f) {
            var r = f.radius || 0;
            out.push([f.at[0], f.at[1], f.at[2] + r], [f.at[0], f.at[1] - r, f.at[2] - r], [f.at[0], f.at[1] + r, f.at[2] - r]);
          });
        }
      });
      return out;
    }

    return {
      compose: compose,
      nightFrame: nightFrame,
      hazeOf: hazeOf,
      servedRounds: servedRounds,
      servedRoundsOf: servedRoundsOf,
      seawayNow: seawayNow,
      rollOrderOf: rollOrderOf,
      sideOf: sideOf,
      ridden: ridden,
      roundsAliveAt: roundsAliveAt,
      chargeOf: chargeOf,
      flashesOf: flashesOf,
      airDrift: airDrift,
      smokeIn: smokeIn,
      nightIn: nightIn,
      shipsIn: shipsIn,
      othersFlashes: othersFlashes,
      othersRounds: othersRounds,
      clothIn: clothIn,
      roundsKept: roundsKept,
    };
  }

  /** The sun along a unit vector in her own axes (x ahead, y to starboard, z up) from its
   *  azimuth and elevation in radians (true), turned by her heading. */
  function sunVectorOf(sun, heading) {
    var rel = sun.azimuth - heading, ce = Math.cos(sun.elevation);
    return [Math.cos(rel) * ce, Math.sin(rel) * ce, Math.sin(sun.elevation)];
  }

  root.Scene = {
    make: make,
    sunVectorOf: sunVectorOf,
    SCENE_EYE_M: SCENE_EYE_M,
    SCENE_VISIBILITY_NM: SCENE_VISIBILITY_NM,
  };
})(typeof window !== "undefined" ? window : this);
