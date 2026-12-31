/* shipview.js: draw a projected scene (projection.js) as SVG.
 *
 * Everything here is a figure from the skeleton: hull faces, spars weighted
 * by class, sails filled by state, braces and sheets as faint lines that
 * brighten while their evolution runs. Colours and stroke weights live in
 * style.css under the classes set here, so the palette is one place. */
(function (root) {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  // package 75 (B5.6): the hull's parts named in their titles where the part's word is short
  var HULL_WORDS = { gallery: "quarter gallery", light: "stern light" };

  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    Object.keys(attrs || {}).forEach(function (k) {
      e.setAttribute(k, attrs[k]);
    });
    if (parent) parent.appendChild(e);
    return e;
  }

  function polygonPoints(pts) {
    return pts
      .map(function (p) {
        return p.x.toFixed(2) + "," + p.y.toFixed(2);
      })
      .join(" ");
  }

  function title(node, text) {
    var t = el("title", {}, node);
    t.textContent = text;
  }

  /**
   * Render `scene` (from Projection.project) into the <svg> element.
   * `info` is {name, facingDeg, heelDeg, tack} for the caption.
   */
  function render(svg, scene, info) {
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var b = scene.bounds;
    if (!isFinite(b.minX)) return;
    var width = Math.max(b.maxX - b.minX, 10);
    var height = Math.max(-b.minY, 10);
    var margin = 0.08 * Math.max(width, height);
    var seaDepth = Math.max(0.16 * height, 4);
    var x0 = b.minX - margin;
    var y0 = b.minY - margin;
    var w = width + 2 * margin;
    var h = height + margin + seaDepth;
    svg.setAttribute("viewBox", [x0, y0, w, h].map(function (n) { return n.toFixed(2); }).join(" "));
    svg.setAttribute("preserveAspectRatio", "xMidYMid meet");

    el("rect", { class: "sky", x: x0, y: y0, width: w, height: -y0 }, svg);
    el("rect", { class: "sea", x: x0, y: 0, width: w, height: h + y0 }, svg);

    // package 81: the smoke behind her and before her, filled between snapshots (`renderEffects`)
    el("g", { class: "effects behind" }, svg);
    var rig = el("g", { class: "rig" }, svg);
    scene.figures.forEach(function (f) {
      var node;
      if (f.kind === "hull") {
        // package 75: a hull drawn from her profile comes in strips (class `strip`, their seams
        // not drawn) with an outline, a line stroked along the side's edges with no fill; below
        // the water, drawn faint where the view asks it (class `under`, B5.6)
        var hcls = "hull " + f.part + (f.side ? " " + f.side : "") + (f.cls ? " " + f.cls : "") + (f.under ? " under" : "");
        node = el(f.part === "outline" ? "polyline" : "polygon", { class: hcls, points: polygonPoints(f.pts) }, rig);
        var what = HULL_WORDS[f.part] || f.part;
        if (f.part === "head" && f.cls && f.cls.indexOf("strip") < 0) what = "the " + f.cls + " on the head";
        if (f.part === "wale" && f.cls && f.cls.indexOf("channel") >= 0) what = "channel wale";
        if (f.part === "transom" && f.cls && f.cls.indexOf("tuck") >= 0) what = "tuck";
        // package 81: a port, its lid or a shot hole says itself in the ship's own words
        if (f.words) title(node, f.words + (f.under ? ", below the water" : ""));
        else title(node, "hull " + what + (f.side ? " (" + f.side + " side)" : "") + (f.under ? ", below the water" : ""));
      } else if (f.kind === "boat") {
        // package 90 (V3): a boat in tow astern, her sides in strips, her gunwale and her transom
        var bcls = "boat " + f.part + (f.side ? " " + f.side : "") + (f.cls ? " " + f.cls : "");
        node = el(f.part === "gunwale" ? "polyline" : "polygon", { class: bcls, points: polygonPoints(f.pts) }, rig);
        title(node, f.words || "a boat in tow");
      } else if (f.kind === "gun") {
        // package 81: a gun's barrel (cut at the side, inboard and outboard) and its carriage
        var gcls = "gun " + f.part + " " + f.cls + " " + f.state + (f.piece ? " " + f.piece : "");
        node = el("polygon", { class: gcls, points: polygonPoints(f.pts) }, rig);
        title(node, f.words || f.id);
      } else if (f.kind === "flag") {
        node = el("polygon", { class: "flag " + f.cls, points: polygonPoints(f.pts) }, rig);
        title(node, f.words || "a flag");
      } else if (f.kind === "top") {
        // package 135: a lower mast's top, its platform and the rim round it
        node = el("polygon", { class: "top " + f.part, points: polygonPoints(f.pts) }, rig);
        title(node, f.words);
      } else if (f.kind === "spar") {
        var cls = "spar " + f.cls + " " + f.state + (f.busy ? " busy" : "");
        node = el("line", { class: cls, x1: f.pts[0].x.toFixed(2), y1: f.pts[0].y.toFixed(2), x2: f.pts[1].x.toFixed(2), y2: f.pts[1].y.toFixed(2) }, rig);
        // a yard's hoist (package 37n): lowered on the cap, or between while it is worked
        var hoist = f.hoist === 0 ? ", lowered" : f.hoist > 0 && f.hoist < 1 ? ", hoisting or settling" : "";
        // package 57 (the lead's finding of 18:29): the yard's brace in words beside its drawing
        var deg = f.brace != null ? Math.round((Math.abs(f.brace) * 180) / Math.PI) : null;
        var braced = deg === null ? "" : deg === 0 ? ", square" : ", braced " + deg + "\u00b0 from square";
        title(node, f.id.replace(/\./g, " ") + " (" + f.cls.replace(/_/g, " ") + ", " + f.state.replace(/_/g, " ") + hoist + braced + ")");
      } else if (f.kind === "sail") {
        var scls = "sail " + f.cls + " " + f.state + (f.backed ? " backed" : "") + (f.reefs ? " reefed" : "") + (f.busy ? " busy" : "");
        node = el("path", { class: scls, d: root.Projection.pathData(f.path, true) }, rig);
        var words = f.state.replace(/_/g, " ");
        if (f.reefs) words += ", " + f.reefs + (f.reefs > 1 ? " reefs" : " reef");
        if (f.backed) words += ", aback";
        title(node, f.id.replace(/\./g, " ") + " (" + words + ")");
      } else if (f.kind === "line") {
        var lcls = "line " + f.cls + " " + f.state + (f.busy ? " busy" : "");
        node = el("line", { class: lcls, x1: f.pts[0].x.toFixed(2), y1: f.pts[0].y.toFixed(2), x2: f.pts[1].x.toFixed(2), y2: f.pts[1].y.toFixed(2) }, rig);
        title(node, f.id.replace(/\./g, " ") + " (" + f.state + ")");
      }
    });

    el("g", { class: "effects front" }, svg);
    el("line", { class: "sea-line", x1: x0, y1: 0, x2: x0 + w, y2: 0 }, svg);

    if (info) {
      var cap = el("text", { class: "caption", x: x0 + margin * 0.4, y: y0 + margin * 0.6 }, svg);
      cap.setAttribute("font-size", (0.035 * h).toFixed(2));
      // no heel in degrees where none is given: a man in her boat reads no instrument (nudge 260)
      cap.textContent = info.name + "  ·  viewed from " + info.facingWords + (info.heelWords ? "  ·  heel " + info.heelWords : "");
    }
  }

  /**
   * Package 81 (Design-ViewerAction.md §6): the flash and the smoke, projected
   * (`Projection.projectEffects`), into the two layers `render` made: behind her middle and
   * before it. Only these layers are redrawn between snapshots.
   */
  function renderEffects(svg, figs) {
    var behind = svg.querySelector("g.effects.behind");
    var front = svg.querySelector("g.effects.front");
    if (!behind || !front) return;
    [behind, front].forEach(function (g) {
      while (g.firstChild) g.removeChild(g.firstChild);
    });
    figs
      .slice()
      .sort(function (a, b) {
        return b.depth - a.depth;
      })
      .forEach(function (f) {
        var node = el("polygon", { class: "effect " + f.cls, points: polygonPoints(f.pts) }, f.behind ? behind : front);
        if (f.opacity !== undefined) node.setAttribute("opacity", f.opacity.toFixed(3));
        title(node, f.words || f.cls);
      });
  }

  root.ShipView = { render: render, renderEffects: renderEffects };
})(window);
