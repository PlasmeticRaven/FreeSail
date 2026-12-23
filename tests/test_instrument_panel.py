"""The instrument panel by the player's place (package 135, step 1; the owner's note 29 of
2026-12-10): a readout whose row is not to be had where the player's person stands is greyed
and says where it is (package 65, step 4), and nothing the panel writes after it lists the row
again. The work in hand was greyed and then listed in full over the grey in the same frame,
below and asleep (`client/instruments.js` wrote the list after `renderKnowledge`).

The panel is run in Node over the snapshot a real game serves, with a page of stand-in
elements, as `tests/test_map_view.py` runs the chart; where Node is not installed these tests
are skipped.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from freesail.ui.server import Driver
from tests.test_knowledge import world_at

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="Node is not installed")

# A page of stand-in elements: each id an element made when first asked for, with its text,
# its children, its classes and its title, as `instruments.js` uses them.
PAGE = r"""
function El(tag) {
  this.tag = tag; this.children = []; this.own = ""; this.className = ""; this.title = "";
  this.hidden = false;
  var cls = {};
  this.classList = {
    add: function (c) { cls[c] = true; },
    remove: function (c) { delete cls[c]; },
    toggle: function (c, on) { if (on) cls[c] = true; else delete cls[c]; },
    contains: function (c) { return !!cls[c]; },
  };
}
Object.defineProperty(El.prototype, "textContent", {
  get: function () {
    return [this.own].concat(this.children.map(function (c) { return c.textContent; })).join("|");
  },
  set: function (v) { this.own = String(v); this.children = []; },
});
Object.defineProperty(El.prototype, "innerHTML", {
  get: function () { return this.textContent; },
  set: function (v) { this.own = String(v); this.children = []; },
});
El.prototype.appendChild = function (c) { this.children.push(c); return c; };
var els = {};
global.window = global;
global.document = {
  getElementById: function (id) { return els[id] || (els[id] = new El("#" + id)); },
  createElement: function (tag) { return new El(tag); },
  querySelector: function () { return null; },
};
"""


def run_panel(tmp_path: Path, snap: dict) -> dict:
    """The panel rendered once over `snap`: the work in hand's element as it stands after."""
    src = tmp_path / "snap.json"
    src.write_text(json.dumps(snap), encoding="utf-8")
    units = json.dumps(str(ROOT / "client" / "units.js"))
    panel = json.dumps(str(ROOT / "client" / "instruments.js"))
    script = (
        PAGE
        + f"global.Units = require({units});\n"
        + f"require({panel});\n"
        + f"var snap = JSON.parse(require('fs').readFileSync({json.dumps(str(src))}, 'utf8'));\n"
        + "Instruments.render(snap);\n"
        + "var e = document.getElementById('i-evolutions');\n"
        + "process.stdout.write(JSON.stringify({text: e.textContent, items: e.children.length,"
        + " greyed: e.classList.contains('not-here'), title: e.title}));\n"
    )
    res = subprocess.run(
        [NODE, "-e", script], capture_output=True, text=True, encoding="utf-8", timeout=60
    )
    assert res.returncode == 0, res.stderr
    return json.loads(res.stdout)


@needs_node
def test_the_work_in_hand_is_greyed_below_and_never_listed_over_the_grey(tmp_path):
    """The topsails' reef ordered on the quarterdeck and the captain gone below at once: the
    snapshot serves the work in hand still (the engine's part, left for package 99's rule),
    the knowledge hides its row in the cabin, and the panel shows the grey alone, with no
    evolution listed; on deck the same panel lists them."""
    w = world_at()
    d = Driver(w)
    assert d.submit("reef the topsails").kind == "order.accepted"
    on_deck = d.snapshot()
    assert on_deck["knowledge"]["place"] == "on the quarterdeck"
    assert on_deck["evolutions_in_progress"]
    shown = run_panel(tmp_path, on_deck)
    assert not shown["greyed"] and shown["items"] == len(on_deck["evolutions_in_progress"])
    assert "reef square" in shown["text"]

    assert d.submit("go below").kind == "captain.below"
    d.tick(10)
    below = d.snapshot()
    k = below["knowledge"]
    assert k["place"] == "in the cabin"
    assert "work_in_hand" in {h["id"] for h in k["hidden"]}
    assert below["evolutions_in_progress"], "the reef is still in hand below"
    shown = run_panel(tmp_path, below)
    assert shown["greyed"]
    assert shown["items"] == 0
    assert shown["text"].startswith("not to be had in the cabin (")
    assert "reef" not in shown["text"] and "set square" not in shown["text"]
    assert shown["title"]
