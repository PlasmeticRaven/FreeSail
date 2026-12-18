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
   *  the span in words, and the pencil's marks on it (none: the map is never given any). */
  function paint(req) {
    var snap = req.snapshot;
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
      made = shipPicture(req.ship, snap, req.facing, req.facing_words, req.from_boat);
    }
    return made.then(function (got) {
      var c = fitted(got.canvas, req.max_px);
      var rk = snap.reckoning;
      return {
        png: c.toDataURL("image/png"),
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
        },
      };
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
    setChart: setChart,
    paint: paint,
    start: start,
  };
})(typeof window !== "undefined" ? window : this);
