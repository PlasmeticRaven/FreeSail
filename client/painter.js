/* painter.js: the chart and the ship's view as pictures (package 42, item 4; package 45;
 * package 135, step 2).
 *
 * Each picture is drawn on an offscreen canvas of a fixed size that owes nothing to a page's
 * layout: the chart 1200 by 900, by the map's own renderer (`map.js`, `SeaMap.paint`); the
 * ship's view 960 by 720, the viewer's drawing (`projection.js`, `shipview.js`) in an
 * offscreen <svg> with the stylesheet's class, its computed styles written into it, drawn
 * through an Image onto a canvas filled first with the view's own sky (package 45: the page's
 * own canvas was the picture before, and the ship's copy was blank).
 *
 * Package 135, step 2: these drawings were the player's page's (`app.js`), which painted for
 * every station the hull it followed, with its zoom and its pencil. They are drawn now in a
 * page the game's server keeps for itself (`painter.html`; `freesail/ui/painter.py`), fed
 * each request's data (the asking hull's own snapshot and drawing) and never a socket: the
 * chart with no pencil, fitted to her track when no span is asked. The player's page keeps
 * `FreeSailApp.picture` for a measure of its own, drawn by the same functions here.
 */
(function (root) {
  "use strict";

  var U = root.Units;
  var P = root.Projection;

  var CHART_PX = [1200, 900];
  var SHIP_PX = [960, 720];
  // the styles written into the ship's picture, which an image does not read from the page
  var STYLED = ["fill", "fill-opacity", "stroke", "stroke-width", "stroke-opacity", "stroke-dasharray", "stroke-linecap", "stroke-linejoin", "vector-effect", "opacity", "font-size", "font-family", "display", "visibility"];

  function now() {
    return root.performance ? root.performance.now() : 0;
  }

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

  /** Where the viewer stands, in words, from the facing in radians from the bow. */
  function facingWords(facing) {
    var d = Math.round(U.deg(U.wrap2pi(facing)));
    if (d === 90) return "the starboard beam";
    if (d === 270) return "the larboard beam";
    if (d === 0) return "right ahead";
    if (d === 180) return "right astern";
    return (d < 180 ? "starboard" : "larboard") + ", " + Math.min(d, 360 - d) + "° from the bow";
  }

  /** The chart as a picture: an offscreen canvas of CHART_PX, drawn by `map` (a SeaMap)
   *  from `snap`, centred on the account at the span asked (harbour, coast, passage, whole),
   *  or, with none said, at the map's own view (the player's page) or fitted to the track
   *  (a map that has drawn nothing, as the painter's). {canvas, span, ms}. */
  function chartPicture(map, snap, span) {
    if (!snap) throw new Error("the chart has no snapshot yet");
    var c = document.createElement("canvas");
    c.width = CHART_PX[0];
    c.height = CHART_PX[1];
    var t0 = now();
    var said = map.paint(snap, c, span || "");
    return { canvas: c, span: said, ms: now() - t0 };
  }

  /** The ship's view as a picture: the viewer's drawing of `drawing` in `snap`'s state at
   *  `facing` (degrees from the bow; null or undefined for abeam to leeward), on SHIP_PX.
   *  A promise of {canvas, span: "", ms}. */
  function shipPicture(drawing, snap, facing, words, fromBoat) {
    if (!drawing || !snap) return Promise.reject(new Error("the viewer has no ship drawn yet"));
    var rad = facing === null || facing === undefined ? P.leewardFacing(snap.ship.tack) : U.rad(facing);
    var w = SHIP_PX[0], h = SHIP_PX[1];
    var t0 = now();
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
    var sky, text, caption = "";
    try {
      var scene = P.project(P.buildSkeleton(drawing, snap), rad, snap.ship.heel);
      root.ShipView.render(off, scene, {
        name: drawing.name,
        facingWords: words || facingWords(rad),
        // from a boat, her as a man in her boat sees her, with no instrument's figure (nudge 260)
        heelWords: fromBoat ? "" : U.formatSigned(snap.ship.heel, "to starboard", "to larboard"),
      });
      var cap = off.querySelector("text.caption");
      caption = cap ? cap.textContent : "";
      sky = getComputedStyle(off).backgroundColor;
      // the page's styles written into the picture, which an image does not read
      Array.prototype.forEach.call(off.querySelectorAll("*"), function (node) {
        var cs = getComputedStyle(node);
        var said = STYLED.map(function (k) { return k + ":" + cs.getPropertyValue(k); }).join(";");
        node.setAttribute("style", said);
      });
      text = new XMLSerializer().serializeToString(off);
    } catch (e) {
      return Promise.reject(e);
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
        ctx.fillStyle = sky && sky !== "rgba(0, 0, 0, 0)" ? sky : "#dfe7ea";
        ctx.fillRect(0, 0, w, h);
        ctx.drawImage(img, 0, 0, w, h);
        ok({ canvas: c, span: "", ms: now() - t0, caption: caption });
      };
      img.onerror = function () { no(new Error("the ship's view did not draw")); };
      img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(text);
    });
  }

  // -- the model's picture at the pilot's standard (package 135, step 9) -------------------

  // The ship's view as a model is shown it, drawn by the WebGL view's own code (`shipgl.js`,
  // `scene.js`) with every part on, whatever a page's own switches: the light by the hour and her
  // shadows, her lanterns and night signals, her rounds' flashes and smoke, the ships in sight and
  // the coast at their true places from the scene's eye (SCENE_EYE_M, as the pilot's picture took
  // it), the seaway and the ships riding it, and her flags as cloth. Drawn on request, not at a
  // frame rate, and the same state gives the same picture (the pilot's experiment (f), V-g28):
  // - everything at the snapshot's own tick;
  // - a scene of its own for each picture (`Scene.make`), so that nothing is carried from one
  //   picture to the next: the smoke's puffs placed by each round's own numbers, the cloth made
  //   anew and let settle from rest in the served wind;
  // - the ships in sight's drawings and the coast handed with the request, read under the game's
  //   lock with her snapshot (the painter asks no route: V-g39).
  // Its frame (the lead's ruling 9): a night signal of hers still alive is taken into the frame
  // whole, its show's every point over its life, and so held until its last star is out; a ship
  // between the eye and her is drawn where she is, and the caption says one lies between; the
  // caption has a band of its own above the view, as the live view's has. Twice the pixels each
  // way, scaled down (the pilot's `&pss=2`), and the sun's map of 2,048 (`&pshadow`). Where the
  // browser gives no WebGL2, or the view would not start in it, today's picture is drawn (the
  // lead's ruling 1).
  var PICTURE_SS = 2, PICTURE_SHADOW_PX = 2048;
  var CAPTION_BAND_PX = 30; // the caption's band above the view (judgement: the page's 13 px line)
  var CAPTION_FONT = "15px Georgia, 'Times New Roman', serif";
  var ALL_ON = { on: true, flash: true, smoke: true, light: true, cloth: true, aback: true, hull: "flat", sea: true, ships: true };
  // the caption's words when a ship in sight lies between the eye and her
  var BETWEEN_WORDS = "another ship lies between the eye and her";

  /** Whether a ship in sight (`o`, from `Scene.compose`) lies between the eye and her: nearer the
   *  eye than she is, and standing before some of her as the eye sees them (the angles across the
   *  eye's line that each spans, she `herHalf` metres each way of her middle, the other her own
   *  half length each way of hers, overlap). */
  function lyingBetween(o, facing, herHalf) {
    var E = root.Scene.SCENE_EYE_M, c = Math.cos(facing), s = Math.sin(facing), at = o.at;
    var along = at[0] * c + at[1] * s, across = -at[0] * s + at[1] * c;
    if (!(along > 0 && along < E)) return false;
    var half = ((o.served && o.served.length_m) || 30) / 2, d = E - along;
    return (across - half) / d < herHalf / E && (across + half) / d > -herHalf / E;
  }

  // The pilot of the orbit's picture (`--picture orbit`; the owner, V-g61: "Let's try piloting giving
  // the model the new picture, in orbit ideally, with a fixed height and zoom for now"): the same
  // scene from the orbit's eye, `req.orbit` {tilt_deg, zoom, px: [w, h]}, with the sea to the horizon
  // and its waves. What of the ships in sight is in its frame is counted, and the place to stand
  // which takes in the most of them, both said to the model in words (`Picture.about`).

  /** Whether the middle of a ship in sight `o` (from `Scene.compose`) is within the frame of the
   *  orbit's camera `cam` (`ShipGL.orbitOf`), `aspect` its width over its height. */
  function inFrame(o, cam, aspect) {
    var v = [o.at[0] - cam.eye[0], o.at[1] - cam.eye[1], (o.at[2] || 0) + 10 - cam.eye[2]];
    var on = function (a) {
      return v[0] * a[0] + v[1] * a[1] + v[2] * a[2];
    };
    var f = on(cam.F), k = Math.tan(cam.fov / 2);
    return f > 0 && Math.abs(on(cam.R)) < f * k * aspect && Math.abs(on(cam.U)) < f * k;
  }

  // A ship is in the picture where something of her is drawn there, and not only where she lies
  // within the camera's angle (the view's reader on 89744bb3: a frame full of the ship's own
  // planking was captioned "looking at a frigate"). Her mark is where the picture without her
  // differs by MARK_LEVELS of 255 or more, and is as strong as the sum of those differences squared
  // over what of it is solid, MARK_LEVELS or more in all the nine pixels about: a thread of her
  // through the seams of the planking is none. In it from MARK_STRENGTH (judgement, by the reader's
  // cases on 5660f36b, which looked for each: a small dark speck of a frigate at 1.9 miles is found
  // at once, and one at 7 miles by the strong glass, fourteen levels in 255, only by enlarging).
  var MARK_LEVELS = 8, MARK_STRENGTH = 20000;

  /** How strong a mark is within `box` of a picture `w` wide, between its pixels `a` and `b`. */
  function markOf(a, b, box, w) {
    var x0 = box[0], y0 = box[1], bw = box[2] - x0, bh = box[3] - y0, d = new Uint8Array(bw * bh), sum = 0;
    for (var y = 0; y < bh; y++) {
      for (var x = 0, i = 4 * ((y + y0) * w + x0); x < bw; x++, i += 4) {
        d[y * bw + x] = Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2]));
      }
    }
    // a pixel of a thing two wide and two high, or more; one of a thread is of no such block
    var block = function (at) {
      return d[at] >= MARK_LEVELS && d[at + 1] >= MARK_LEVELS && d[at + bw] >= MARK_LEVELS && d[at + bw + 1] >= MARK_LEVELS;
    };
    for (y = 1; y < bh - 1; y++) {
      for (x = 1; x < bw - 1; x++) {
        var at = y * bw + x;
        if (d[at] < MARK_LEVELS) continue;
        if (block(at) || block(at - 1) || block(at - bw) || block(at - bw - 1)) sum += d[at] * d[at];
      }
    }
    return sum;
  }

  /** The box `o`, a ship in sight, takes of a picture `w` by `h` seen by `cam`: [x0, y0, x1, y1] in
   *  whole pixels, a little room about her; null where none of her is before the eye. */
  function boxOf(o, cam, w, h) {
    var k = Math.tan(cam.fov / 2), c = Math.cos(o.heel || 0), s = Math.sin(o.heel || 0);
    var ct = Math.cos(o.heading || 0), st = Math.sin(o.heading || 0), box = null;
    (o.skeleton.frame || []).forEach(function (p) {
      var y = p[1] * c + p[2] * s, z = p[2] * c - p[1] * s;
      var v = [p[0] * ct - y * st + o.at[0] - cam.eye[0], p[0] * st + y * ct + o.at[1] - cam.eye[1], z + (o.at[2] || 0) - cam.eye[2]];
      var on = function (a) { return v[0] * a[0] + v[1] * a[1] + v[2] * a[2]; };
      var f = on(cam.F);
      if (!(f > 0)) return;
      var x = w / 2 + (on(cam.R) / f / k) * (h / 2), up = h / 2 - (on(cam.U) / f / k) * (h / 2);
      box = box ? [Math.min(box[0], x), Math.min(box[1], up), Math.max(box[2], x), Math.max(box[3], up)] : [x, up, x, up];
    });
    if (!box) return null;
    box = [Math.max(0, Math.floor(box[0]) - 4), Math.max(0, Math.floor(box[1]) - 4), Math.min(w, Math.ceil(box[2]) + 4), Math.min(h, Math.ceil(box[3]) + 4)];
    return box[2] > box[0] && box[3] > box[1] ? box : null;
  }

  function overlap(a, b) {
    return !!a && !!b && a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
  }

  /** What becomes of each ship who has any of her outline within the frame: {seen, hidden (by the
   *  ship she is looked at from), behind (another ship), far (too faint or small to be made out),
   *  outside (she leaves nothing, and her middle is out of the frame)}, each a list, and how
   *  `strong` the mark of each tried is; null where there was not the time to tell. `drawnWith(others,
   *  bare)` gives the picture's pixels with these ships in it, `bare` without the ship whose picture
   *  it is; `left()` whether there is the time to draw another. */
  function whatIsSeen(others, cam, w, h, drawnWith, left) {
    var out = { seen: [], hidden: [], behind: [], far: [], outside: [], strong: [] };
    var boxes = others.map(function (o) { return boxOf(o, cam, w, h); });
    var box = function (o) { return boxes[others.indexOf(o)]; };
    var tried = others.filter(box);
    if (!tried.length) return out;

    /** The ships of `list` in sets, no two of a set lying over one another in the frame: one
     *  drawing tells of every ship in a set. */
    function apart(list) {
      var sets = [];
      list.forEach(function (o) {
        var set = sets.find(function (s) { return !s.some(function (q) { return overlap(box(q), box(o)); }); });
        if (set) set.push(o);
        else sets.push([o]);
      });
      return sets;
    }

    /** Those of `list` who leave a mark between the picture `base` and that of each set (`drawing`);
     *  null where the time ran out. */
    function marking(list, base, drawing, kept) {
      var found = [], sets = apart(list);
      for (var n = 0; n < sets.length; n++) {
        if (!left()) return null;
        var other = drawing(sets[n]);
        sets[n].forEach(function (o) {
          var strong = markOf(base, other, box(o), w);
          if (kept) kept.push(strong);
          if (strong >= MARK_STRENGTH) found.push(o);
        });
      }
      return found;
    }
    function less(list, some) { return list.filter(function (o) { return some.indexOf(o) < 0; }); }

    var all = drawnWith(others);
    out.seen = marking(tried, all, function (set) { return drawnWith(less(others, set)); }, out.strong);
    if (!out.seen) return null;
    var rest = less(tried, out.seen);
    // seen with the other ships away, one of them hides her; and with her own away, she does
    [["behind", false], ["hidden", true]].forEach(function (by) {
      if (!rest || !rest.length) return;
      if (!left()) { rest = null; return; }
      var none = drawnWith([], by[1]);
      out[by[0]] = marking(rest, none, function (set) { return drawnWith(set, by[1]); });
      rest = out[by[0]] && less(rest, out[by[0]]);
    });
    if (!rest) return null;
    rest.forEach(function (o) { out[inFrame(o, cam, w / h) ? "far" : "outside"].push(o); });
    return out;
  }

  /** What of the ships in sight the orbit's picture has: {of, shown, hidden, far, best (the place to
   *  stand, in whole degrees from the bow, that takes in the most of those near enough to be made
   *  out, the nearest to where she is seen from), best_shown}. */
  function framedShips(others, seen, skeleton, rad, heel, eye, aspect) {
    var near = others.filter(function (o) { return seen.far.indexOf(o) < 0; });
    function shown(at) {
      var cam = root.ShipGL.orbitOf(skeleton, at, heel, eye, 0);
      return near.filter(function (o) {
        return inFrame(o, cam, aspect);
      }).length;
    }
    var here = seen.seen.length, best = rad, most = Math.max(here, shown(rad));
    for (var i = 5; i <= 180; i += 5) {
      [i, -i].forEach(function (d) {
        var n = shown(rad + U.rad(d));
        if (n > most) {
          most = n;
          best = rad + U.rad(d);
        }
      });
    }
    var deg = (((Math.round((best * 180) / Math.PI) % 360) + 360) % 360);
    if (best === rad) most = here;
    return Object.assign(countsOf(others, seen), { best: deg, best_shown: most });
  }

  function countsOf(others, seen) {
    return {
      of: others.length,
      shown: seen.seen.length,
      hidden: seen.hidden.length,
      behind: seen.behind.length,
      far: seen.far.length,
      strong: seen.strong,
    };
  }

  /** How each of these lies, in whole degrees from her bow. */
  function bearingsOf(ships) {
    return ships.map(function (o) { return Math.round(U.deg(U.wrap2pi(Math.atan2(o.at[1], o.at[0])))) % 360; });
  }

  /** Where the eye on her deck looks (`req.aim`): `ShipGL.deckOf`'s {at, turn, rise, glass}. With a
   *  target the eye goes to her rail on its side, up on the poop for one abaft the beam, and looks
   *  at half its height. */
  function deckLook(aim, drawing) {
    var turn = U.rad(aim.turn_deg || 0), rise = 0, t = aim.target;
    var stand = P.deckStand(drawing, !!t && Math.cos(turn) < 0), at = stand.at;
    if (t) {
      at = [at[0], Math.sin(turn) * Math.max(stand.half - RAIL_IN_M, 0), at[2]];
      // it lies so from her middle, and is looked at from where the eye stands
      var x = t.dist_m * Math.cos(turn) - at[0], y = t.dist_m * Math.sin(turn) - at[1];
      turn = Math.atan2(y, x);
      rise = Math.atan2(t.high_m / 2 - at[2], Math.max(Math.hypot(x, y), 1));
    }
    return { at: at, turn: turn, rise: rise, glass: aim.glass || 0 };
  }
  var RAIL_IN_M = 0.6; // an eye at her rail stands this far within her side (judgement)

  /** What of the ships in sight is in the picture from her deck: `countsOf`, and `elsewhere` (how
   *  each that is not that way lies, the nearest first). */
  function deckShips(others, seen) {
    var there = seen.seen.concat(seen.hidden, seen.behind, seen.far);
    var away = others.filter(function (o) { return there.indexOf(o) < 0; });
    return Object.assign(countsOf(others, seen), { elsewhere: bearingsOf(away) });
  }

  /** The model's picture by the WebGL (above): a promise of {canvas, span: "", ms, caption, gl},
   *  or null where the browser gives no WebGL2 or the view would not start. */
  function glPicture(req) {
    var G = root.ShipGL, Sc = root.Scene, snap = req.snapshot, drawing = req.ship;
    if (!G || !Sc || !drawing || !snap || typeof snap.ship.heading !== "number") return null;
    var t0 = now(), t = snap.tick, ss = PICTURE_SS;
    var o = req.orbit || null, eye = o ? { tilt: U.rad(o.tilt_deg), zoom: o.zoom } : null;
    // from her deck (`req.aim`, a pilot: `ship_view`'s from_deck and focused_on)
    var aim = req.aim || null, deck = aim && aim.deck ? deckLook(aim, drawing) : null;
    var w = (o ? o.px : SHIP_PX)[0], h = (o ? o.px : SHIP_PX)[1], hv = h - CAPTION_BAND_PX;
    var rad = deck ? deck.turn + Math.PI : req.facing === null || req.facing === undefined ? P.leewardFacing(snap.ship.tack) : U.rad(req.facing);
    var scene = Sc.make({
      ship: function () {
        return drawing;
      },
      sw: ALL_ON,
      graphs: req.graphs || {},
      wall: function () {
        return 0;
      },
    });
    var skeleton = P.buildSkeleton(drawing, snap);
    // a night signal of hers alive: its whole show taken into the frame (ruling 9)
    var lit = scene.nightFrame(snap, skeleton, t);
    if (lit.length) skeleton.frame = (skeleton.frame || []).concat(lit);
    var mesh = G.meshOf(skeleton, { hull: ALL_ON.hull, aback: true, noFlags: true });
    var made = scene.compose(snap, skeleton, t, { live: false, heaving: !!o });
    var sun = snap.sun && typeof snap.sun.bearing_deg === "number" ? Sc.sunVectorOf({ azimuth: U.rad(snap.sun.bearing_deg), elevation: U.rad(snap.sun.altitude_deg) }, snap.ship.heading) : null;
    var coast = req.coast ? { served: req.coast, turn: -snap.ship.heading, at: [0, 0], mesh: null } : null;
    var gc = document.createElement("canvas");
    gc.width = w * ss;
    gc.height = hv * ss;
    var heel = snap.ship.heel + (made.sea ? made.sea.roll : 0);
    var how = {
      mesh: mesh,
      pxRatio: ss,
      light: sun,
      shadow: true,
      shadowPx: PICTURE_SHADOW_PX,
      lanterns: snap.lights && snap.lights !== "none" ? snap.lights : null,
      signalLamps: made.night.lamps,
      haze: scene.hazeOf(snap),
      wind: snap.wind ? snap.wind.mean_speed : 0,
      flashes: made.flashes,
      smoke: made.smoke,
      cloth: scene.clothIn(snap, t),
      others: made.others,
      coast: coast,
      eye: o ? 0 : Sc.SCENE_EYE_M,
      orbit: eye,
      deck: deck,
      heave: o && made.sea ? made.sea.heave : 0,
      waves: o && made.sea ? made.sea.waves : null,
      hull: ALL_ON.hull,
      aback: true,
      preserve: true,
      finish: true,
    };
    var drawn = G.render(gc, skeleton, rad, heel, how);
    if (!drawn) return null;
    var herHalf = Math.max((drawn.bounds.maxX - drawn.bounds.minX) / 2, 10);
    // from the orbit's eye, above her rail and near her, none is said to lie between
    var between = !o && made.others.some(function (s) {
      return lyingBetween(s, rad, herHalf);
    });
    var caption = [
      drawing.name,
      deck ? aim.words : "viewed from " + (req.facing_words || facingWords(rad)),
      req.from_boat ? "" : "heel " + U.formatSigned(snap.ship.heel, "to starboard", "to larboard"),
      between ? BETWEEN_WORDS : "",
    ]
      .filter(Boolean)
      .join("  ·  ");
    var c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    var ctx = c.getContext("2d");
    // the caption's band (ruling 9), in the page's colours
    var cs = getComputedStyle(document.body);
    ctx.fillStyle = cs.getPropertyValue("--paper").trim() || "#f4f1e8";
    ctx.fillRect(0, 0, w, CAPTION_BAND_PX);
    ctx.fillStyle = cs.getPropertyValue("--ink-soft").trim() || "#4a5560";
    var size = 15;
    ctx.font = CAPTION_FONT;
    while (ctx.measureText(caption).width > w - 16 && size > 9) {
      size -= 1;
      ctx.font = size + "px Georgia, 'Times New Roman', serif";
    }
    ctx.textBaseline = "middle";
    ctx.fillText(caption, 8, CAPTION_BAND_PX / 2);
    // the sky by the hour behind her (the WebGL leaves it clear), then the view scaled down
    ctx.fillStyle = drawn.light ? drawn.light.sky : "#dfe7ea";
    ctx.fillRect(0, CAPTION_BAND_PX, w, hv);
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(gc, 0, CAPTION_BAND_PX, w, hv);
    var framed = o ? shipsInIt() : null;

    /** The probe's: each image as it was read, kept and not touched till all are; and, where the
     *  request asks it (`req.card`), what the card holds of her box, read between the drawings. */
    function probed(others, bare, data) {
      var out = { bare: !!bare, others: others.length, at: Math.round(now() - t0), data: data };
      if (req.card) out.card = onCard();
      root.__probed.push(out);
    }
    function herBox() {
      var cam = deck ? G.deckOf(deck, heel, 0, 0) : G.orbitOf(skeleton, rad, heel, eye, 0);
      return made.others[0] ? boxOf(made.others[0], cam, w, hv) : null;
    }
    function said(d, from, wide, many, tall) {
      var s = 0, q = 0, n = 0, low = 255;
      for (var y = 0; y < tall; y++) {
        for (var x = 0; x < many; x++) { var v = d[4 * (from + y * wide + x) + 1]; s += v; q += v * v; n++; if (v < low) low = v; }
      }
      return { mean: Math.round((100 * s) / n) / 100, spread: Math.round(100 * Math.sqrt(Math.max(0, q / n - (s / n) * (s / n)))) / 100, low: low };
    }
    /** Her box and the whole of the drawing, from the WebGL itself, and the errors it keeps. */
    function onCard() {
      var g = gc.getContext("webgl2"), b = herBox(), out = { error: g.getError(), lost: g.isContextLost() };
      var all = new Uint8Array(4 * gc.width * gc.height);
      g.bindFramebuffer(g.READ_FRAMEBUFFER, null);
      g.readPixels(0, 0, gc.width, gc.height, g.RGBA, g.UNSIGNED_BYTE, all);
      out.whole = said(all, 0, gc.width, gc.width, gc.height);
      if (b) out.box = said(all, (hv - b[3]) * ss * gc.width + b[0] * ss, gc.width, (b[2] - b[0]) * ss, (b[3] - b[1]) * ss);
      return out;
    }
    /** All that was kept, told once the telling is done. */
    function probeEnded() {
      var b = herBox(), g = gc.getContext("webgl2"), last = onCard(), o = made.others[0], e = g.getExtension("WEBGL_debug_renderer_info");
      root.__probed.forEach(function (p, i) {
        var k = document.createElement("canvas"), d = p.data;
        k.width = w; k.height = hv;
        k.getContext("2d").putImageData(new ImageData(new Uint8ClampedArray(d), w, hv), 0, 0);
        p.png = k.toDataURL("image/png");
        p.whole = said(d, 0, w, w, hv);
        if (b) p.box = said(d, b[1] * w + b[0], w, b[2] - b[0], b[3] - b[1]);
        if (i) { var n = 0, was = root.__first; for (var j = 0; j < d.length; j++) if (d[j] !== was[j]) n++; p.unlike_first = n; } else root.__first = d;
        delete p.data;
      });
      // her vertices on the card beside what was sent
      var on = o && o.mesh && o.mesh.hull && o.mesh.hull.__on, sent = o && o.mesh && o.mesh.hull && o.mesh.hull.fill, off = null;
      if (on && sent && sent.n) {
        var back = new Float32Array(Math.min(sent.n, 6000));
        g.bindBuffer(g.ARRAY_BUFFER, on.fill.buf); g.getBufferSubData(g.ARRAY_BUFFER, 0, back); g.bindBuffer(g.ARRAY_BUFFER, null);
        off = 0; for (var i = 0; i < back.length; i++) if (back[i] !== Math.fround(sent.a[i])) off++;
      }
      root.__ended = { card_at_end: last, her_box: b, vertices_differ: off, by: e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : "", first_draw_ms: drawn.ms, agent: navigator.userAgent };
    }

    /** Who of the ships in sight is in the picture just drawn. */
    function shipsInIt() {
      root.__probed = [];
      var heave = made.sea ? made.sea.heave : 0;
      var cam = deck ? G.deckOf(deck, heel, heave, 0) : G.orbitOf(skeleton, rad, heel, eye, 0);
      var fresh = true, began = 0, dearest = 0, small = document.createElement("canvas");
      small.width = w;
      small.height = hv;
      var on = small.getContext("2d", { willReadFrequently: true });
      var seen = whatIsSeen(made.others, cam, w, hv, function (others, bare) {
        began = Date.now();
        if (!fresh || bare || others !== made.others) {
          fresh = false;
          var but = { others: others, mesh: bare ? G.meshOf({ figures: [] }, { hull: ALL_ON.hull }) : mesh };
          G.render(gc, skeleton, rad, heel, Object.assign({}, how, but, bare ? { cloth: null, lanterns: null } : {}));
        }
        on.fillStyle = drawn.light ? drawn.light.sky : "#dfe7ea";
        on.fillRect(0, 0, w, hv);
        on.imageSmoothingQuality = "high";
        on.drawImage(gc, 0, 0, w, hv);
        var data = on.getImageData(0, 0, w, hv).data;
        probed(others, bare, data);
        dearest = Math.max(dearest, Date.now() - began);
        return data;
      }, function () {
        // the telling has its share of the painter's time (`req.tell_by`), and never the picture's
        return !req.tell_by || Date.now() + dearest <= req.tell_by;
      });
      probeEnded();
      if (!seen) return { of: made.others.length, untold: true, elsewhere: bearingsOf(made.others) };
      return deck ? deckShips(made.others, seen) : framedShips(made.others, seen, skeleton, rad, heel, eye, w / hv);
    }

    var ms = now() - t0;
    var top = lit.reduce(function (a, p) {
      return Math.max(a, p[2]);
    }, 0);
    return Promise.resolve({
      canvas: c,
      span: "",
      ms: ms,
      caption: caption,
      // asked once the picture is read (`paint`)
      whole: function () {
        return G.whole(gc);
      },
      // what it drew besides her, for the owner and the tests (never handed to a model)
      gl: {
        drawn: true,
        ships: made.others.length,
        between: between,
        orbit: drawn.orbit || null,
        in_frame: framed,
        coast: !!coast,
        flashes: made.flashes.length,
        lamps: made.night.lamps.length,
        framed: lit.length,
        framed_top: top,
        bounds: drawn.bounds,
        band_px: CAPTION_BAND_PX,
        roll: made.sea ? made.sea.roll : null,
        ss: ss,
        shadow_px: PICTURE_SHADOW_PX,
        total_ms: ms,
        ms: drawn.ms,
      },
    });
  }

  // -- the painter's own page (painter.html) --------------------------------------------

  var seaMap = null;
  var tracks = {}; // each hull's track on the plane, from the pictures she asked

  /** The chart's data, once a game (`/api/chart`'s answer, sent by the server). */
  function setChart(chart) {
    seaMap.setChart(chart);
    tracks = {}; // a new game
  }

  /** The picture a request asks, drawn from its data alone: a promise of
   *  {png (a data URL), width, height, span, ms, record}. The record says what was drawn:
   *  the hull's id, the centre (by account on the chart, the plane's metres without one),
   *  the span in words, and the pencil's marks on it (none: the map is never given any).
   *  `before`: what became of it already ({lost, gl}: `afterALoss`), or none. */
  function paint(req, before) {
    var snap = req.snapshot, began = Date.now(), lost = (before && before.lost) || 0;
    var made;
    if (req.view === "chart") {
      // the plane's track is the map's own; each hull keeps hers
      var t = tracks[req.hull] || (tracks[req.hull] = { track: [], lastTick: -1 });
      seaMap.track = t.track;
      seaMap.lastTick = t.lastTick;
      seaMap.record(snap);
      t.track = seaMap.track;
      t.lastTick = seaMap.lastTick;
      try {
        made = Promise.resolve(chartPicture(seaMap, snap, req.span || ""));
      } catch (e) {
        made = Promise.reject(e);
      }
    } else {
      // the model's picture by the WebGL where it is asked and can be drawn (step 9), else today's
      var gl = null, why = "";
      if (before && !before.gl) why = "its context was lost";
      else if (req.gl) {
        try {
          gl = glPicture(req);
          if (!gl) why = "no WebGL2";
        } catch (e) {
          // today's picture, as where the view would not start (ruling 1); why, for the owner
          why = "it failed: " + String((e && e.message) || e).slice(0, 200);
        }
      }
      made = gl || shipPicture(req.ship, snap, req.facing, req.facing_words, req.from_boat);
      if (req.gl && !gl) {
        made = made.then(function (got) {
          got.gl = { drawn: false, why: why };
          return got;
        });
      }
    }
    return made.then(function (got) {
      var c = fitted(got.canvas, req.max_px), png = c.toDataURL("image/png");
      // a picture past the bound the server keeps is drawn smaller, not lost: a rough sea to the
      // horizon packs badly (the orbit's and the deck's pilot)
      for (var px = Math.max(c.width, c.height) * 0.85; req.orbit && req.max_bytes && png.length * 0.75 > req.max_bytes && px > 400; px *= 0.85) {
        c = fitted(got.canvas, px);
        png = c.toDataURL("image/png");
      }
      if (got.whole && !got.whole()) return afterALoss(req, lost + 1, Date.now() - began);
      if (got.gl && lost) got.gl.lost = lost;
      var rk = snap.reckoning;
      return {
        png: png,
        width: c.width,
        height: c.height,
        span: got.span,
        ms: got.ms,
        record: {
          hull: req.hull,
          name: snap.ship && snap.ship.name,
          centre: rk ? { lat: rk.lat_deg, lon: rk.lon_deg } : { x: snap.ship.x, y: snap.ship.y },
          // the map calls its own view "the page's view"; the painter's has none, and is fitted
          span: req.view === "chart" && !req.span ? "fitted to her track" : got.span,
          marks: req.view === "chart" ? seaMap.marks.length : 0,
          caption: got.caption || "",
          // the WebGL picture's own record (step 9): what it drew besides her; none for today's
          gl: got.gl || null,
        },
      };
    });
  }

  /** The picture `req` asks, its WebGL context lost (the browser's graphics process gone, or its
   *  card's) before it was read, for the `lost`th time, after `took` ms: what was drawn is empty in
   *  whole or in part, and what was told of the ships in it is told of nothing (nudge 626: "she
   *  cannot be made out in it", of a brig seven cables off, with an empty sea). Drawn anew once,
   *  where another as long keeps to its share of the painter's time; else today's picture, as where
   *  the view would not start (ruling 1), and for one from her deck or of a thing in sight none,
   *  since today's is neither. In a task of its own, for the browser to hear of the loss. */
  function afterALoss(req, lost, took) {
    var again = lost < 2 && (!req.tell_by || Date.now() + took <= req.tell_by);
    if (!again && req.aim) return Promise.reject(new Error("its WebGL context was lost"));
    return new Promise(function (ok) { setTimeout(ok, 0); }).then(function () {
      return paint(req, { lost: lost, gl: again });
    });
  }

  function start() {
    var c = document.createElement("canvas");
    c.width = CHART_PX[0];
    c.height = CHART_PX[1];
    seaMap = new root.SeaMap(c);
    root.FreeSailPainter.ready = true;
  }

  root.FreeSailPainter = {
    ready: false,
    CHART_PX: CHART_PX,
    SHIP_PX: SHIP_PX,
    fitted: fitted,
    facingWords: facingWords,
    chartPicture: chartPicture,
    shipPicture: shipPicture,
    glPicture: glPicture,
    setChart: setChart,
    paint: paint,
    start: start,
  };
})(typeof window !== "undefined" ? window : this);
