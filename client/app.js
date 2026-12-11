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
    noticeGL();
    if (glView.on && !glView.lost && !glView.none && drawShipGL(snap, facing, outs, info)) return;
    hideGL();
    var skeleton = P.buildSkeleton(state.ship, snap, outs ? { outs: outs } : null);
    var scene = P.project(skeleton, facing, snap.ship.heel);
    root.ShipView.render(svg, scene, info);
  }

  // -- the WebGL view (package 135, step 1) ---------------------------------------------------
  // The ship drawn through WebGL2 (client/shipgl.js) on a canvas over the SVG view, behind a
  // switch: `?view=webgl` on the page's address, and on a page opened so the key g turns it off
  // and on. Off by default: today's view is the SVG's until the owner's word. The key is not live
  // on a page opened without the switch (step 1b, the lead's nudge 191): until the default is
  // switched nobody falls into the view by a keypress. On, the SVG under the canvas draws the
  // sky, the sea and the action's flashes and smoke at the view box the canvas is drawn to, with
  // no figures; the caption goes to its own band above the view, fitted to its width; the pointer
  // over a figure gives the words the SVG gives in its title (`ShipGL.figureAt`). Where the
  // browser gives no WebGL2, or its context is lost, the SVG draws her as before, and the panel
  // says so in a notice of its own, in plain words (step 1b: the log is the ship's, not the
  // page's); a context the browser gives back is taken up again. A browser that gives none is
  // found once: the view is not tried again on that page (`none`).
  var glView = { on: false, key: false, canvas: null, snap: null, skeleton: null, mesh: null, last: null, none: false, lost: false, hover: null };
  var GL_NONE_WORDS = "This browser cannot draw the new view of the ship, so she is drawn as before.";
  var GL_LOST_WORDS = "The browser has stopped drawing the new view of the ship for now; she is drawn as before until it starts again.";
  // The plane serves no reckoning and no latitude: the engine's default (freesail.core.sun's
  // DEFAULT_LATITUDE_DEG, the Channel), declared, stands in for her latitude there
  var PLANE_LATITUDE_DEG = 50;
  var CAPTION_LEAST_PX = 9; // the caption's smallest size fitted to its band (judgement)

  /**
   * The sun for the WebGL view's light, a STAND-IN until the engine serves the sun (package 135,
   * step 2): worked in the page from her reckoning and the ship's clock (`ship_time`), nothing
   * served for it. Her reckoned latitude (the snapshot's `reckoning`, her account and never her
   * true place); on the plane, which serves no reckoning, the declared PLANE_LATITUDE_DEG; the
   * clock taken for her own meridian's, the meridian it keeps (the start's) not being served. So
   * it is off the true sun by her reckoning's error in latitude (a minute of arc a mile) and by
   * the longitude she has made since the start (a degree of the sun's hour angle a degree). Her
   * place on the plane (`ship.x`, `ship.y`) is never read. A unit vector in her own axes (x
   * ahead, y to starboard, z up), or null.
   */
  function sunStandIn(snap) {
    var rk = snap.reckoning;
    var lat = rk && typeof rk.lat_deg === "number" ? rk.lat_deg : PLANE_LATITUDE_DEG;
    var s = root.ShipGL.sunAt(snap.ship_time, lat, 0);
    if (!s || typeof snap.ship.heading !== "number") return null;
    var rel = s.azimuth - snap.ship.heading, ce = Math.cos(s.elevation);
    return [Math.cos(rel) * ce, Math.sin(rel) * ce, Math.sin(s.elevation)];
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

  function hideGL() {
    if (glView.canvas) glView.canvas.hidden = true;
    var band = $("ship-caption");
    if (band) band.hidden = true;
    svg.style.background = "";
    var sky = svg.querySelector(".sky");
    if (sky) sky.style.fill = "";
  }

  function drawShipGL(snap, facing, outs, info) {
    var canvas = glView.canvas;
    if (!root.ShipGL || !canvas) return false;
    var band = $("ship-caption");
    band.hidden = false;
    captionIn(band, info);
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
    var same = !outs && glView.snap === snap && glView.skeleton;
    var skeleton = same ? glView.skeleton : P.buildSkeleton(state.ship, snap, outs ? { outs: outs } : null);
    var t1 = root.performance.now();
    // a new snapshot's mesh keeps her hull's from the last (`ShipGL.meshOf`)
    var mesh = same ? glView.mesh : root.ShipGL.meshOf(skeleton, {}, glView.mesh);
    var made = root.ShipGL.render(canvas, skeleton, facing, snap.ship.heel, { mesh: mesh, pxRatio: dpr, light: sunStandIn(snap) });
    if (!made) {
      // no WebGL2 here: the SVG from now on, the panel saying so
      glView.none = true;
      band.hidden = true;
      noticeGL();
      return false;
    }
    glView.snap = outs ? null : snap;
    glView.skeleton = outs ? null : skeleton;
    glView.mesh = made.mesh;
    // the SVG under the canvas: the sky, the sea and the action's layers, no figures, no caption
    root.ShipView.render(svg, { figures: [], bounds: made.bounds }, null);
    svg.style.background = made.light ? made.light.sky : "";
    var sky = svg.querySelector(".sky");
    if (sky) sky.style.fill = made.light ? made.light.sky : "";
    canvas.hidden = false;
    made.ms.skeleton = t1 - t0;
    glView.last = made.ms;
    return true;
  }

  /** The panel's notice of the view asked for and not drawn: the browser gives no WebGL2, or
   *  has taken its context back for now; hidden otherwise. */
  function noticeGL() {
    var box = $("ship-notice");
    if (!box) return;
    var words = glView.on ? (glView.none ? GL_NONE_WORDS : glView.lost ? GL_LOST_WORDS : "") : "";
    if (box.textContent !== words) box.textContent = words;
    box.hidden = !words;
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
    var t = P.clockAt(snap.tick, A.arrived, performance.now(), d.compression, d.running, d.snapshot_every);
    var e = P.effects(state.ship, snap, A.firings, t, A.runs);
    var moving = Object.keys(e.moving).length > 0;
    if (moving || A.wasMoving) drawShip(moving ? e.moving : null);
    A.wasMoving = moving;
    root.ShipView.renderEffects(svg, P.projectEffects(e.figures, A.facing, A.heel));
    if (e.alive) A.raf = requestAnimationFrame(actionFrame);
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

  /** The ship's view as a picture: the viewer's drawing again at the facing asked, in an
   *  offscreen <svg> of SHIP_PX with the stylesheet's class, its computed styles written
   *  into it, serialised and drawn through an Image onto a canvas filled first with the
   *  view's own sky (package 45: see the head of this file for what was blank before). */
  function shipPicture(req) {
    if (!state.ship || !state.snapshot) return Promise.reject(new Error("the viewer has no ship drawn yet"));
    var snap = state.snapshot;
    var facing = req.facing === null || req.facing === undefined ? P.leewardFacing(snap.ship.tack) : U.rad(req.facing);
    var w = SHIP_PX[0], h = SHIP_PX[1];
    var t0 = root.performance ? root.performance.now() : 0;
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
    var sky;
    try {
      var scene = P.project(P.buildSkeleton(state.ship, snap), facing, snap.ship.heel);
      root.ShipView.render(off, scene, {
        name: state.ship.name,
        facingWords: req.facing_words || facingWords(facing),
        heelWords: U.formatSigned(snap.ship.heel, "to starboard", "to larboard"),
      });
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
        ctx.fillStyle = sky && sky !== "rgba(0, 0, 0, 0)" ? sky : "#dfe7ea";
        ctx.fillRect(0, 0, w, h);
        ctx.drawImage(img, 0, 0, w, h);
        lastPaint = { view: "ship", ms: (root.performance ? root.performance.now() : 0) - t0, span: "" };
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
      return { width: c.width, height: c.height, ms: lastPaint.ms, span: lastPaint.span, png: c.toDataURL("image/png") };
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
    if ($("ship-gl")) watchGL($("ship-gl"));
    // package 135: the WebGL view, behind its switch; the key g live only where it was given
    glView.on = glView.key = params.get("view") === "webgl";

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
    // Fault 98: the chart's sources in its margin, at the foot of its panel, in the words its
    // licences ask for, as `/api/chart` serves them; set as text, never as markup. No margin
    // without a chart.
    seaMap.onChart = function (chart) {
      var words = chart && chart.attribution ? String(chart.attribution) : "";
      $("map-sources").textContent = words;
      $("map-margin").hidden = !words;
    };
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

  root.FreeSailApp = { init: init, state: state, drawShip: drawShip, picture: picture };
  document.addEventListener("DOMContentLoaded", init);
})(window);
