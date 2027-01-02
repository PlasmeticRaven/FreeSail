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
  var ALL_ON = { on: true, flash: true, smoke: true, light: true, cloth: true, aback: true, hull: "flat", sea: true, ships: true, rigging: true, wake: true };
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
  // through the seams of the planking is none.
  //
  // How strong it is to be was found by looking (the lead's nudge 551: whether she stands clear;
  // 140 pictures shuffled and looked at blind at natural size, `docs/design/Report-Package135-Told.md`).
  // One who touches another ship, or has her within APART_PX, is taken for a sail or a spar of hers
  // up to TOUCHING_STRENGTH; one who touches only this ship's own gear is told from it sooner, from
  // OWN_STRENGTH. One who touches nothing is in the picture from MARK_STRENGTH, the hills before half
  // of her or not. And one who is whole too, CLEAR_SHARE or more of the pixels she would have with
  // nothing else about, is from CLEAR_STRENGTH, where she has CLEAR_PX of them: fewer are a speck
  // that nobody tells for a ship.
  var MARK_LEVELS = 8, MARK_STRENGTH = 20000, CLEAR_STRENGTH = 2500, CLEAR_SHARE = 0.8, CLEAR_PX = 20;
  var TOUCHING_STRENGTH = 2000000, OWN_STRENGTH = 500000, APART_PX = 3;
  // what of her alone is hers to be hidden (the glow of a lantern is less), and what beside her is a
  // thing (a shadow on the water is less)
  var HERS_LEVELS = 3, THING_LEVELS = 32;

  function differ(a, b, i) {
    return Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2]));
  }

  /** The mark within `box` of a picture `w` wide, between its pixels `a` and `b`: {strong, d (how
   *  much each pixel of the box differs), px (how many of them do)}. */
  function markOf(a, b, box, w) {
    var x0 = box[0], y0 = box[1], bw = box[2] - x0, bh = box[3] - y0, d = new Uint8Array(bw * bh), sum = 0, px = 0;
    for (var y = 0; y < bh; y++) {
      for (var x = 0, i = 4 * ((y + y0) * w + x0); x < bw; x++, i += 4) {
        d[y * bw + x] = differ(a, b, i);
        if (d[y * bw + x] >= HERS_LEVELS) px++;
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
    return { strong: sum, d: d, px: px };
  }

  /** The share of the pixels of `whole` (a `markOf`) that have anything of the mark `mark`, of the
   *  same box: all of them where she has none alone (a sail of the sky's own colour). */
  function shareOf(mark, whole) {
    var all = 0, too = 0;
    whole.d.forEach(function (v, i) {
      if (v < HERS_LEVELS) return;
      all++;
      if (mark.d[i]) too++;
    });
    return all ? too / all : 1;
  }

  /** Whether the pictures `a` and `b` differ by `levels` anywhere within `box`, or, given her mark
   *  alone (`whole`, of that box), anywhere within APART_PX of a pixel of hers. */
  function anythingBy(a, b, box, w, h, levels, whole) {
    var bw = box[2] - box[0], out = whole ? APART_PX : 0;
    var hers = function (x, y) {
      for (var j = Math.max(box[1], y - out); j <= Math.min(box[3] - 1, y + out); j++) {
        for (var i = Math.max(box[0], x - out); i <= Math.min(box[2] - 1, x + out); i++) {
          if (whole.d[(j - box[1]) * bw + i - box[0]] >= HERS_LEVELS) return true;
        }
      }
      return false;
    };
    for (var y = Math.max(0, box[1] - out); y < Math.min(h, box[3] + out); y++) {
      for (var x = Math.max(0, box[0] - out); x < Math.min(w, box[2] + out); x++) {
        if (differ(a, b, 4 * (y * w + x)) >= levels && (!whole || hers(x, y))) return true;
      }
    }
    return false;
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

  // What a drawing of the telling is reckoned at until two of them are made, as a share of the
  // picture's own, whose canvas is new and its shaders still to be made ready: in 60 pictures, on a
  // quiet machine and a loaded one, the first took from a twentieth to two fifths of it (157 to
  // 1,018 ms after 1,117 to 4,993). The next ones are reckoned at the dearest before them.
  // (Of whole drawings; those about the ships alone take less.)
  var TELL_FIRST = 0.4;

  /** What becomes of each ship who has any of her outline within the frame: {seen, hidden (by the
   *  ship she is looked at from), behind (another ship), against (nothing is before her, and she is
   *  not to be told from another ship or this one's gear, which she touches), land (the land is
   *  before her), far (too faint or small to be made out), outside (she leaves nothing, and her
   *  middle is out of the frame), untold (there was not the time to tell)}, each a list, and how
   *  `strong` the mark of each tried is. `drawnWith(others, bare, noLand)` gives the picture's pixels with these ships in it,
   *  `bare` without the ship whose picture it is, `noLand` without the coast; `left()` whether there
   *  is the time to draw another. */
  function whatIsSeen(others, cam, w, h, drawnWith, left) {
    var out = { seen: [], hidden: [], behind: [], against: [], land: [], far: [], outside: [], untold: [], strong: [] };
    var boxes = others.map(function (o) { return boxOf(o, cam, w, h); });
    var box = function (o) { return boxes[others.indexOf(o)]; };
    var tried = others.filter(box);
    if (!tried.length) return out;
    if (!left()) {
      out.untold = tried;
      return out;
    }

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

    function told(o, as) { out[as].push(o); }
    /** The picture with none of the ships in it, if there is the time. */
    function none(bare, noLand) { return left() ? drawnWith([], bare, noLand) : null; }

    var faint = function (o) { return inFrame(o, cam, w / h) ? "far" : "outside"; };
    /** Whether a mark is enough of one who touches nothing, and is `whole` or not. */
    function enough(mark, whole) {
      return mark.strong >= MARK_STRENGTH || (whole && mark.strong >= CLEAR_STRENGTH && mark.px >= CLEAR_PX);
    }

    // each set as it is drawn: the large ones are in the picture; and by the sea alone (and with the
    // land), drawn once for the first who wants it, one with nothing but the sea about her is told
    var rest = [], sea = null, shore = null, strong = [], asDrawn = drawnWith(others);
    apart(tried).forEach(function (set) {
      var but = left() ? drawnWith(others.filter(function (o) { return set.indexOf(o) < 0; })) : null;
      set.forEach(function (o) {
        if (!but) return told(o, "untold");
        var i = tried.indexOf(o), now = Object.assign(markOf(asDrawn, but, box(o), w), { but: but });
        strong[i] = now.strong;
        if (now.strong >= TOUCHING_STRENGTH) return told(o, "seen");
        sea = sea || none(true, true);
        shore = shore || (sea && none(true));
        if (!shore) told(o, "untold");
        else if (anythingBy(but, sea, box(o), w, h, MARK_LEVELS)) rest.push({ o: o, i: i, now: now });
        else told(o, enough(now, true) ? "seen" : faint(o));
      });
    });
    out.strong = strong.filter(function (s) { return s !== undefined; });
    rest.sort(function (a, b) { return a.i - b.i; }); // the nearest first again

    /** Each still in `rest`, with what `settle` makes of her: the list she goes to, or nothing where
     *  she is still to be told (true: told by `settle`'s own caller). */
    function settled(settle) {
      rest = rest.filter(function (r, i) {
        var as = settle(r, i);
        if (typeof as === "string") told(r.o, as);
        return !as;
      });
    }
    /** The mark of each still in `rest` drawn on the picture `base`, which has none of the ships,
     *  with that picture (`but`); undefined for those there was not the time for. */
    function stage(base, bare, noLand) {
      var got = [], list = rest.map(function (r) { return r.o; });
      apart(base ? list : []).forEach(function (set) {
        var on = left() ? drawnWith(set, bare, noLand) : null;
        if (on) set.forEach(function (o) { got[list.indexOf(o)] = Object.assign(markOf(base, on, box(o), w), { but: base }); });
      });
      return got;
    }
    function whole(r, mark) { return shareOf(mark, r.alone) >= CLEAR_SHARE; }
    /** Whether what stands about her in the picture without her, and not in `than`, touches her. */
    function touched(r, mark, than) {
      return anythingBy(mark.but, than, box(r.o), w, h, THING_LEVELS, r.alone);
    }
    var mine = null; // the ship whose picture it is and the land, none of the others
    /** Whether she is made out by that mark, as far as there is the time to tell. */
    function madeOut(r, mark) {
      if (mark.strong >= TOUCHING_STRENGTH) return true;
      if (!touched(r, mark, shore)) return enough(mark, whole(r, mark));
      if (mark.strong < OWN_STRENGTH) return false;
      mine = mine || none();
      return !!mine && !touched(r, mark, mine);
    }

    // herself alone on the sea: she is held to it; and too faint so, nothing hides her
    var got = stage(sea, true, true);
    settled(function (r, i) {
      if (!got[i]) return "untold";
      r.alone = got[i];
      if (madeOut(r, r.now)) return "seen";
      return enough(got[i], true) ? null : faint(r.o);
    });
    // made out with the other ships away, one of them is before her or beside her; with this one
    // away too, this one is; and with only the land left, that hides her, unless she shows against it
    got = stage((mine = mine || (rest.length ? none() : null)));
    var touching = [];
    settled(function (r, i) {
      if (!got[i]) return "untold";
      if (!madeOut(r, got[i])) return null;
      if (!whole(r, r.now)) return "behind";
      touching.push(r);
      return true;
    });
    // of those who touch one another and are none of them large, the plainest is a ship to anyone
    touching.sort(function (a, b) { return b.now.strong - a.now.strong; }).forEach(function (r) {
      var by = function (q) { return overlap(box(q), box(r.o)); };
      told(r.o, out.seen.some(by) ? "against" : out.untold.some(by) ? "untold" : "seen");
    });
    got = stage(shore, true);
    settled(function (r, i) {
      if (!got[i]) return "untold";
      return !madeOut(r, got[i]) ? (whole(r, got[i]) ? "far" : "land") : whole(r, r.now) ? "against" : "hidden";
    });
    return out;
  }

  /** What of the ships in sight the orbit's picture has: `countsOf`, and {best (the place to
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
    // with ships there was not the time to look for, no word of where more would be in it
    if (best === rad || seen.untold.length) most = here;
    var framed = Object.assign(countsOf(others, seen), { best: deg, best_shown: most });
    return seen.untold.length ? Object.assign(framed, { elsewhere: bearingsOf(others) }) : framed;
  }

  function countsOf(others, seen) {
    return {
      of: others.length,
      shown: seen.seen.length,
      hidden: seen.hidden.length,
      behind: seen.behind.length,
      against: seen.against.length,
      land: seen.land.length,
      far: seen.far.length,
      untold: seen.untold.length,
      strong: seen.strong,
    };
  }

  /** How each of these lies, in whole degrees from her bow. */
  function bearingsOf(ships) {
    return ships.map(function (o) { return Math.round(U.deg(U.wrap2pi(Math.atan2(o.at[1], o.at[0])))) % 360; });
  }

  /** Where the eye aboard her looks (`req.aim`): `ShipGL.deckOf`'s {at, turn, rise, glass}, from
   *  where the asker stands (`aim.stand`, `ShipGL.placeEye`). With a target it looks at half its
   *  height, and on deck goes to her rail on its side (on the quarterdeck up on the poop for one
   *  abaft the beam), unless a boom sweeps it there. */
  function deckLook(aim, drawing, skeleton) {
    var turn = U.rad(aim.turn_deg || 0), rise = 0, t = aim.target;
    var room = (skeleton.spaces || []).filter(function (s) { return aim.stand && s.places.indexOf(aim.stand.place) >= 0; })[0];
    if (room) return roomLook(aim, room, turn);
    var stand = root.ShipGL.placeEye(drawing, skeleton, aim.stand, turn), at = stand.at;
    if (t) {
      if (stand.half) {
        var poop = !aim.stand || aim.stand.place === "quarterdeck" ? P.deckStand(drawing, Math.cos(turn) < 0) : stand;
        var rail = [poop.at[0], Math.sin(turn) * Math.max(poop.half - RAIL_IN_M, 0), poop.at[2]];
        var boom = root.ShipGL.boomOver(skeleton, rail);
        if (boom === null || Math.abs(boom - rail[1]) >= 1) at = rail;
      }
      // it lies so from her middle, and is looked at from where the eye stands
      var x = t.dist_m * Math.cos(turn) - at[0], y = t.dist_m * Math.sin(turn) - at[1];
      turn = Math.atan2(y, x);
      rise = Math.atan2(t.high_m / 2 - at[2], Math.max(Math.hypot(x, y), 1));
    }
    return { at: at, turn: turn, rise: rise, glass: aim.glass || 0, cloth: stand.cloth || 0 };
  }
  // In a room of hers (`Below.spaces`) it stands where a player comes in, and steps back from what it
  // looks at as far as that room lets it, up to BACK_M, and not within DOOR_M of a door behind it, a
  // leaf of which stands open into the room; with the glass, or at a thing in sight, it goes to the
  // window or the open port that looks that way. ROOM_FOV_DEG: a room has the page's wider lens.
  var BACK_M = 3, STEP_M = 0.2, DOOR_M = 0.8, ROOM_FOV_DEG = 64;
  function roomLook(aim, room, turn) {
    var from = room.start(aim.stand.place), t = aim.target, rise = from.rise;
    var at = aim.glass || t ? room.window(turn, aim.stand.place) : null, out = !!at;
    if (!at) {
      var back = function (p, m) { return room.walk(p, -m * Math.cos(turn), -m * Math.sin(turn)); };
      at = from.at;
      for (var m = STEP_M; m <= BACK_M; m += STEP_M) {
        if (room.named(back(at, STEP_M + DOOR_M)) !== room.named(from.at)) break;
        at = back(at, STEP_M);
      }
    }
    if (out) rise = 0;
    if (out && t) {
      var x = t.dist_m * Math.cos(turn) - at[0], y = t.dist_m * Math.sin(turn) - at[1];
      turn = Math.atan2(y, x);
      rise = Math.atan2(t.high_m / 2 - at[2], Math.max(Math.hypot(x, y), 1));
    }
    return { at: at, turn: turn, rise: rise, glass: aim.glass || 0, cloth: 0, fov: out ? 0 : U.rad(ROOM_FOV_DEG), room: room };
  }
  var RAIL_IN_M = 0.6; // an eye at her rail stands this far within her side (judgement)

  // from this share of the way he looks behind her own sails, by their plan, the picture is measured
  // for how much of the horizon they hide (judgement: under it what they hide is not worth a word)
  var CLOTH_ASKED = 0.4, HORIZON_PX = 12;

  /** The share of the horizon in the picture that her own hull, gear and sails hide, held beside the
   *  same with none of her, each drawn with none of the `others`: of the columns `w` wide, those
   *  where most of what is within HORIZON_PX of the level is hers; null where the horizon is out of
   *  the frame. */
  function horizonHidden(drawnWith, others, cam, w, h) {
    var level = Math.round(h / 2 + ((cam.F[2] / Math.hypot(cam.F[0], cam.F[1])) / Math.tan(cam.fov / 2)) * (h / 2));
    if (level < HORIZON_PX || level >= h - HORIZON_PX) return null;
    var strip = [0, level - HORIZON_PX, w, level + HORIZON_PX + 1], hid = 0;
    var a = drawnWith(others.length ? [] : others, false, false, strip), b = drawnWith([], true, false, strip);
    for (var x = 0; x < w; x++) {
      var n = 0;
      for (var y = level - HORIZON_PX; y <= level + HORIZON_PX; y++) if (differ(a, b, 4 * (y * w + x)) >= THING_LEVELS) n++;
      if (n > HORIZON_PX) hid++;
    }
    return hid / w;
  }

  /** What of the ships in sight is in the picture from her deck: `countsOf`, and `elsewhere` (how
   *  each that is not that way lies, the nearest first). */
  function deckShips(others, seen, room) {
    // in a room of hers he is told of those he sees by its windows, and of no others
    if (room) return countsOf(seen.seen, { seen: seen.seen, hidden: [], behind: [], against: [], land: [], far: [], untold: [], strong: seen.strong });
    var there = seen.seen.concat(seen.hidden, seen.behind, seen.against, seen.land, seen.far);
    var away = others.filter(function (o) { return there.indexOf(o) < 0; });
    return Object.assign(countsOf(others, seen), { elsewhere: bearingsOf(away) });
  }

  // A person on deck who has lost a far sail behind a shroud moves their head and has her again; a
  // single picture cannot, and told the model that its own ship's gear was in the way of a ship two
  // miles off standing clear (package 135, the frigate's trial: her shrouds are drawn now). So the
  // eye leans to one side or the other, as far as a step (LEANS_M, the least first), to where the
  // most of the ships in the frame stand clear of every rope of LEAN_ROPE_M or more (its radius), by
  // LEAN_CLEAR of an angle (radians).
  var LEANS_M = [0, 0.15, -0.15, 0.3, -0.3, 0.45, -0.45, 0.6, -0.6], LEAN_ROPE_M = 0.01, LEAN_CLEAR = 0.006;

  /** How far `p` to `q` (a rope's two ends, from the eye) passes from the line of sight `f` (a
   *  unit), as an angle; none where it lies behind the eye. */
  function offTheLine(p, q, f) {
    function on(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
    var d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], pf = on(p, f), df = on(d, f);
    var a = [p[0] - pf * f[0], p[1] - pf * f[1], p[2] - pf * f[2]], b = [d[0] - df * f[0], d[1] - df * f[1], d[2] - df * f[2]];
    var t = Math.min(1, Math.max(0, -on(a, b) / Math.max(on(b, b), 1e-12))), deep = pf + t * df;
    return deep > 0.3 ? Math.hypot(a[0] + t * b[0], a[1] + t * b[1], a[2] + t * b[2]) / deep : Infinity;
  }

  /** Where he stands, leaned (above): `deck.at`, or a little to one side of it. */
  function leaned(deck, skeleton, others, heel, aspect) {
    var ropes = ((skeleton.standing && skeleton.standing.ropes) || []).filter(function (r) { return r.r >= LEAN_ROPE_M; });
    if (!ropes.length) return deck.at;
    var cam = root.ShipGL.deckOf(deck, heel, 0, 0), side = [-Math.sin(deck.turn), Math.cos(deck.turn)];
    var ships = others.filter(function (o) { return inFrame(o, cam, aspect); }).map(function (o) {
      return { at: root.ShipGL.intoHers([0, 0, 10], o, heel), half: ((o.served && o.served.length_m) || 30) / 2 };
    });
    var best = deck.at, most = -1;
    if (ships.length) LEANS_M.forEach(function (m) {
      var eye = [deck.at[0] + m * side[0], deck.at[1] + m * side[1], deck.at[2]];
      var clear = ships.filter(function (s) {
        var v = [s.at[0] - eye[0], s.at[1] - eye[1], s.at[2] - eye[2]], l = Math.hypot(v[0], v[1], v[2]);
        var f = [v[0] / l, v[1] / l, v[2] / l], from = function (p) { return [p[0] - eye[0], p[1] - eye[1], p[2] - eye[2]]; };
        return ropes.every(function (r) {
          var a = from(r.a), b = from(r.b), near = Math.min(Math.hypot(a[0], a[1], a[2]), Math.hypot(b[0], b[1], b[2]));
          return offTheLine(a, b, f) > r.r / Math.max(near, 1) + s.half / l + LEAN_CLEAR;
        });
      }).length;
      if (clear > most) {
        most = clear;
        best = eye;
      }
    });
    return best;
  }

  // the canvas the last picture was drawn on, taken up again for the next, so that the view's
  // programs are made once and not for every picture. None while a picture is being drawn, so that
  // one that fails leaves none behind it. And her mesh, whose parts are kept where she is the same
  var lastCanvas = null, lastMesh = null;
  function pictureCanvas(G) {
    var c = lastCanvas && G.afresh(lastCanvas) ? lastCanvas : document.createElement("canvas");
    lastCanvas = null;
    return c;
  }

  // the drawn ships of the last pictures ({as: how she reads, graph}), the newest first. Each request
  // brings its ships read anew, and all that the drawing keeps of a ship (her hull's shapes, her
  // mesh, her maps of the sky) it keeps by the very object: so it was made again for every picture
  var knownShips = [], KNOWN_SHIPS = 16;

  /** The drawn ship `graph`, or the one of the last pictures that reads the same in every word. */
  function known(graph) {
    if (!graph) return graph;
    var as = JSON.stringify(graph);
    var it = knownShips.find(function (k) { return k.as === as; }) || { as: as, graph: graph };
    knownShips = [it].concat(knownShips.filter(function (k) { return k !== it; })).slice(0, KNOWN_SHIPS);
    return it.graph;
  }

  /** The model's picture by the WebGL (above): a promise of {canvas, span: "", ms, caption, gl},
   *  or null where the browser gives no WebGL2 or the view would not start. */
  function glPicture(req) {
    var G = root.ShipGL, Sc = root.Scene, snap = req.snapshot;
    if (!G || !Sc || !req.ship || !snap || typeof snap.ship.heading !== "number") return null;
    var t0 = now(), t = snap.tick, ss = PICTURE_SS, drawing = known(req.ship), graphs = {};
    Object.keys(req.graphs || {}).forEach(function (k) { graphs[k] = known(req.graphs[k]); });
    var o = req.orbit || null, eye = o ? { tilt: U.rad(o.tilt_deg), zoom: o.zoom } : null;
    // from her deck (`req.aim`: `ship_view`'s own default, and focused_on)
    var aim = req.aim || null, skeleton = root.Inside.opened(drawing, root.Rigging.rigged(drawing, snap, P.buildSkeleton(drawing, snap), true), !!req.cleared);
    var deck = aim && aim.deck ? deckLook(aim, drawing, skeleton) : null;
    var w = (o ? o.px : SHIP_PX)[0], h = (o ? o.px : SHIP_PX)[1], hv = h - CAPTION_BAND_PX;
    var rad = deck ? deck.turn + Math.PI : req.facing === null || req.facing === undefined ? P.leewardFacing(snap.ship.tack) : U.rad(req.facing);
    var scene = Sc.make({
      ship: function () {
        return drawing;
      },
      sw: ALL_ON,
      graphs: graphs,
      wall: function () {
        return 0;
      },
    });
    // a night signal of hers alive: its whole show taken into the frame (ruling 9)
    var lit = scene.nightFrame(snap, skeleton, t);
    if (lit.length) skeleton.frame = (skeleton.frame || []).concat(lit);
    var mesh = (lastMesh = G.meshOf(skeleton, { hull: ALL_ON.hull, aback: true, noFlags: true }, lastMesh));
    var made = scene.compose(snap, skeleton, t, { live: false, heaving: !!o });
    if (deck && !deck.room) deck.at = leaned(deck, skeleton, made.others, made.heel, w / hv);
    var sun = snap.sun && typeof snap.sun.bearing_deg === "number" ? Sc.sunVectorOf({ azimuth: U.rad(snap.sun.bearing_deg), elevation: U.rad(snap.sun.altitude_deg) }, snap.ship.heading) : null;
    var coast = req.coast ? { served: req.coast, turn: -snap.ship.heading, at: [0, 0], mesh: null } : null;
    var gc = pictureCanvas(G);
    gc.width = w * ss;
    gc.height = hv * ss;
    var heel = made.heel;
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
      rooms: !!deck, // her shut rooms are for an eye aboard her: from off her she is drawn as she was
      water: made.water,
      heave: o && made.sea ? made.sea.heave : 0,
      waves: o && made.sea ? made.sea.waves : null,
      hull: ALL_ON.hull,
      aback: true,
      preserve: true,
      finish: true,
    };
    var began = Date.now();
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

    /** Who of the ships in sight is in the picture just drawn. */
    function shipsInIt() {
      var heave = made.sea ? made.sea.heave : 0;
      var cam = deck ? G.deckOf(deck, heel, heave, 0) : G.orbitOf(skeleton, rad, heel, eye, 0);
      var costs = []; // each drawing's milliseconds, the picture's own first, for the owner and the tests
      function read() {
        // the orbit's and the deck's drawing has its own sky and sea, and nothing behind it shows
        var data = G.pixelsOf(gc, ss).data;
        costs.push(Date.now() - began);
        return data;
      }
      // no drawing of the telling is looked at but about the ships, so no more of the frame is drawn:
      // with the frigate's trial a whole one from her deck costs three times what it did, and on a
      // slow machine the time ran out before the last ships were told of
      var about = made.others.reduce(function (all, o) {
        var b = boxOf(o, cam, w, hv);
        if (!b) return all;
        b = [b[0] - APART_PX, b[1] - APART_PX, b[2] + APART_PX, b[3] + APART_PX];
        return all ? [Math.min(all[0], b[0]), Math.min(all[1], b[1]), Math.max(all[2], b[2]), Math.max(all[3], b[3])] : b;
      }, null);
      var asDrawn = read(), shore = null;
      /** The picture's pixels with the ships `others` in it, drawn within `part` of the frame (or
       *  about the ships), and not to be looked at beyond it. */
      function drawnWith(others, bare, noLand, part) {
        if (!bare && others === made.others) return asDrawn;
        var empty = bare && !others.length && !part;
        if (empty && shore && !how.coast) return shore; // the sea with the land and without, in one
        began = Date.now();
        // the far plane held, or what is near would flicker at its edges as the farthest is taken out
        var but = { others: others, far: drawn.farPlane, mesh: bare ? G.meshOf({ figures: [] }, { hull: ALL_ON.hull }) : mesh };
        but.only = (part || about).map(function (v, i) { return ss * Math.max(0, Math.min(v, i % 2 ? hv : w)); });
        if (bare) Object.assign(but, { cloth: null, lanterns: null });
        if (noLand) but.coast = null;
        G.render(gc, skeleton, rad, heel, Object.assign({}, how, but));
        var got = read();
        if (empty) shore = got;
        return got;
      }
      function left() {
        // the telling has its share of the painter's time (`req.tell_by`), and never the picture's
        var next = costs.length > 2 ? Math.max.apply(null, costs.slice(1)) : costs[0] * TELL_FIRST;
        return !req.tell_by || Date.now() + next <= req.tell_by;
      }
      var seen = whatIsSeen(made.others, cam, w, hv, drawnWith, left);
      var says = deck ? deckShips(made.others, seen, deck.room) : framedShips(made.others, seen, skeleton, rad, heel, eye, w / hv);
      // beside the sea with nothing of hers; and with no other ship drawn, that one close aboard is
      // not taken for her own canvas
      if (deck && deck.cloth >= CLOTH_ASKED && left()) says.own = horizonHidden(drawnWith, made.others, cam, w, hv);
      return Object.assign(says, { costs: costs });
    }

    var ms = now() - t0;
    var top = lit.reduce(function (a, p) {
      return Math.max(a, p[2]);
    }, 0);
    lastCanvas = gc;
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
        by: G.drawnBy(gc), // the card or software, in one word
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
        heel: heel, // as she is drawn, her roll in it
        ss: ss,
        shadow_px: PICTURE_SHADOW_PX,
        total_ms: ms,
        sky_maps: drawn.skyMaps, // how often this canvas's were made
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
      // today's is seen from off her: it is no picture from her deck or of a thing in sight, and is
      // given for neither, by whatever road the WebGL's is not to be had (carried fault 427)
      if (!gl && req.aim) return Promise.reject(new Error("no picture from her deck, or of a thing in sight, without the WebGL: " + why));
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
   *  where another as long keeps to its share of the painter's time; else what `paint` gives where
   *  the view would not start. In a task of its own, for the browser to hear of the loss. */
  function afterALoss(req, lost, took) {
    var again = lost < 2 && (!req.tell_by || Date.now() + took <= req.tell_by);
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
    whatIsSeen: whatIsSeen, // for the tests
    setChart: setChart,
    paint: paint,
    start: start,
  };
})(typeof window !== "undefined" ? window : this);
