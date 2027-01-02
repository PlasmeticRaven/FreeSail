"""The standing rigging and the tops drawn whole (package 135, the frigate's trial;
docs/design/Plan-Package135-Frigate.md, step 1; `client/rigging.js`, `ShipGL.draped`).

- **Her channels**: in the frigate's file, by the generator; the deadeyes on each as many as
  her draught shows; refused in words where a file gives a channel it could not mean; given to a
  ship saved before them.
- **A ship with no channel** is drawn from the very skeleton she was.
- **Her braced sails lie over the lee rigging**: no shroud and no backstay goes through a square
  sail, at any brace, on either tack, drawing or aback; each sail's corners where they were.
- **Hurt**: a gang parted holds nothing and is not rattled; a mast gone takes its rigging with it,
  and leaves her channel on her side.
- **No two headsails on one stay**, in any ship (the owner, V-g81: "Definite yes on the jibs").
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from itertools import pairwise
from types import SimpleNamespace

import pytest
import yaml
from test_ship_gl_depth import CLIENT, SHIPS, VIEW_SCRIPTS, _sails_set, _state

from freesail.core import replay
from freesail.ship.loader import load_ship, load_spec, ship_from_dict
from freesail.ship.parts import SailState
from freesail.ship.schema import CHANNEL_KEYS, ShipFileError

needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
FRIGATE = "frigate-36.yaml"
# deadeyes a side, by mast (docs/design/ships-design/pages-zaz2587.md section 5.7)
DEADEYES = {"fore": 12, "main": 13, "mizzen": 8}
SHROUDS = {"fore": 9, "main": 9, "mizzen": 6}


def _node(tmp_path, data, body):
    """`body`, a function of `d`, run by node with the projection (`P`) and the rigging (`R`)."""
    page, got = tmp_path / "t.js", tmp_path / "d.json"
    got.write_text(json.dumps(data), encoding="utf-8")
    page.write_text(
        f"const P = require({json.dumps(str(CLIENT / 'projection.js'))});\n"
        f"const R = require({json.dumps(str(CLIENT / 'rigging.js'))});\n"
        f"const d = JSON.parse(require('fs').readFileSync({json.dumps(str(got))}, 'utf8'));\n"
        f"console.log(JSON.stringify((() => {{ {body} }})()));\n",
        encoding="utf-8",
    )
    done = subprocess.run(["node", str(page)], capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def _files():
    return sorted(p for p in SHIPS.glob("*.yaml"))


def test_the_frigates_file_gives_channels_and_each_has_her_draughts_deadeyes():
    given = {}
    for path in _files():
        for s in load_spec(path).spars:
            if s.channel is not None:
                given[path.name, s.id] = s.channel
    # another ship whose file gives them gives all three, and has a test of her own
    assert {(name, f"{m}.mast") for name, _ in given for m in DEADEYES} == set(given)
    for mast, n in DEADEYES.items():
        c = given[FRIGATE, f"{mast}.mast"]
        assert (c.shrouds, c.shrouds + c.backstays) == (SHROUDS[mast], n), mast


@pytest.mark.parametrize(
    "mast, change, words",
    [
        ("fore.mast", {"aft_m": 20.0}, "its after end is abaft its fore end"),
        ("fore.mast", {"shrouds": 2}, "give three shrouds or more"),
        ("fore.mast", {"backstays": 2.5}, "use a whole number"),
        ("fore.mast", {"deadeye_in": 0}, "whose deadeye_in is nothing"),
        ("fore.mast", {"length_m": 3.0}, "give its aft_m, fore_m"),
        ("fore.topmast", {}, "only a lower mast with a top has one"),
    ],
)
def test_a_channel_that_could_not_be_is_refused_in_words(mast, change, words):
    doc = yaml.safe_load((SHIPS / FRIGATE).read_text(encoding="utf-8"))
    channel = next(s for s in doc["spars"] if s["id"] == "fore.mast")["channel"]
    assert set(channel) == set(CHANNEL_KEYS)
    next(s for s in doc["spars"] if s["id"] == mast)["channel"] = {**channel, **change}
    with pytest.raises(ShipFileError, match=words):
        ship_from_dict(doc, "bad.yaml")


def test_a_ship_saved_before_her_channels_has_them_from_her_file():
    """A save of the builds that knew her tops and not her channels: the channels alone are read."""
    ship = load_ship(SHIPS / FRIGATE)
    masts = {s.id: s for s in ship.spec.spars if s.cls == "mast"}
    for s in masts.values():
        s.channel = None
    masts["fore.mast"].top.height_m = 15.0  # as it was saved, and not read anew
    replay._tops_now(SimpleNamespace(spec=ship.spec))
    assert all(s.channel is not None for s in masts.values())
    assert masts["fore.mast"].top.height_m == 15.0


@needs_node
@pytest.mark.parametrize("path", [p.name for p in _files()])
def test_a_ship_with_no_channel_is_drawn_from_the_skeleton_she_was(tmp_path, path):
    got = _node(
        tmp_path,
        _state(load_ship(SHIPS / path), 60.0),
        "const s = P.buildSkeleton(d.graph, d.snap), r = R.rigged(d.graph, d.snap, s, true);"
        "return {same: r === s, as_many: r.figures.length === s.figures.length,"
        " order: r.figures.every((f, i) => f.id === s.figures[i].id)};",
    )
    bare = not any(s.channel for s in load_spec(SHIPS / path).spars)
    assert got == {"same": bare, "as_many": True, "order": True}


COUNTED = """
  const s = P.buildSkeleton(d.graph, d.snap), r = R.rigged(d.graph, d.snap, s, d.fine);
  const g = r.standing.gangs.filter(q => !q.rim), n = {};
  g.forEach(q => { const k = q.mast + (q.aloft ? ' aloft ' : ' ') + (q.side > 0 ? 's' : 'l');
    n[k] = (n[k] || 0) + q.lines.filter(l => l[2]).length; });
  const cls = {}; r.standing.ropes.forEach(q => cls[q.cls] = (cls[q.cls] || 0) + 1);
  return {n, ratlines: cls.ratline || 0, lanyards: cls.lanyard || 0,
          channels: r.standing.faces.filter(f => f.cls === 'channel').length,
          again: R.rigged(d.graph, d.snap, s, d.fine).standing === r.standing};
"""


@needs_node
def test_what_is_parted_or_gone_holds_nothing(tmp_path):
    """The gangs as drawn, whole and hurt. Aloft of the main: her three topmast backstays, her
    topgallant's, and the topmast's four shrouds."""
    whole = _node(tmp_path, {**_sails_set(FRIGATE, True), "fine": True}, COUNTED)
    assert whole["n"]["main s"] == whole["n"]["main l"] == 9
    assert whole["n"]["main aloft s"] == 8 and whole["n"]["mizzen s"] == 6
    assert whole["ratlines"] > 1000 and whole["lanyards"] > 200 and whole["again"]

    far = _node(tmp_path, {**_sails_set(FRIGATE, True), "fine": False}, COUNTED)
    assert far["n"] == whole["n"] and far["ratlines"] == far["lanyards"] == 0

    data = {**_sails_set(FRIGATE, True), "fine": True}
    data["snap"]["lines"] = [{"id": "main.shrouds.starboard", "state": "parted"}]
    hurt = _node(tmp_path, data, COUNTED)
    assert "main s" not in hurt["n"] and hurt["n"]["main l"] == 9
    assert hurt["ratlines"] < whole["ratlines"]

    data = {**_sails_set(FRIGATE, True), "fine": True}
    for s in data["snap"]["spars"]:
        if s["id"].startswith("mizzen.") and s["id"].endswith("mast"):
            s["state"] = "cleared"
    gone = _node(tmp_path, data, COUNTED)
    assert not [k for k in gone["n"] if k.startswith("mizzen")]
    assert gone["channels"] >= whole["channels"] - 4  # her channel is on her side still


STAYS = """
  const s = P.buildSkeleton(d.graph, d.snap), out = [];
  d.graph.sails.forEach(q => { const f = s.stays[(q.roles || {}).stay];
    if (f && q.class === 'jibheaded') out.push([q.id, q.roles.stay, f.head, f.foot]); });
  return out;
"""


@needs_node
@pytest.mark.parametrize("path", [p.name for p in _files()])
def test_no_two_headsails_are_drawn_on_one_stay(tmp_path, path):
    """Two stays that carry a sail each do not lie on one line (the jib's and the fore topmast
    staysail's did, in seven ships): storm sails bent to another's stay are that stay's."""
    fore = max(s.x_m for s in load_spec(SHIPS / path).spars if s.cls == "mast")
    lines = {}
    for sail, stay, head, foot in _node(tmp_path, _state(load_ship(SHIPS / path), 60.0), STAYS):
        if foot[0] > fore:
            lines.setdefault((tuple(head), tuple(foot)), {})[sail] = stay
    for on in lines.values():
        assert len(set(on.values())) == 1, on


# ---------------------------------------------------------------------------
# Her braced sails, as the page lays them
# ---------------------------------------------------------------------------

THROUGH = r"""(a) => {
  const P = Projection, G = ShipGL, F = 18, sails = {};
  const plain = P.buildSkeleton(a.graph, a.snap);
  const sk = Rigging.rigged(a.graph, a.snap, plain, true);
  const gangs = sk.standing.gangs.filter(g => !g.rim);
  const bare = Object.assign({}, sk, {standing: {...sk.standing, gangs: []}});
  const f = G.meshOf(a.drape ? sk : bare, {noFlags: true}).rest.fill;
  for (let i = 0; i < f.n; i += 3 * F) {
    const s = f.a[i + 17] === 2 && sk.figures[f.a[i + 13] - 1];
    if (!s || s.kind !== 'sail' || s.cls !== 'square') continue;
    const at = k => Array.from(f.a.slice(i + k * F, i + k * F + 3));
    (sails[s.id] = sails[s.id] || []).push([at(0), at(1), at(2)]);
  }
  const sub = (p, q) => p.map((x, i) => x - q[i]);
  const dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2];
  const cr = (p, q) => [p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2],
                        p[0] * q[1] - p[1] * q[0]];
  // whether the rope from `o` along `d` goes through the triangle `t` within its length
  const hits = (o, d, t) => {
    const e = sub(t[1], t[0]), g = sub(t[2], t[0]), p = cr(d, g), det = dot(e, p);
    if (Math.abs(det) < 1e-12) return false;
    const s = sub(o, t[0]), q = cr(s, e);
    const u = dot(s, p) / det, v = dot(d, q) / det, w = dot(g, q) / det;
    return u >= 0 && v >= 0 && u + v <= 1 && w >= 0 && w <= 1;
  };
  const through = [], off = {};
  for (const id in sails) {
    const hers = gangs.filter(g => g.mast === id.split('.')[0]);
    hers.forEach(g => g.lines.forEach(l => {
      if (sails[id].some(t => hits(l[0], sub(l[1], l[0]), t))) through.push([id, g.side]);
    }));
    const path = plain.figures.find(q => q.id === id).path, pts = sails[id].flat();
    off[id] = Math.max(...path.map(e => e[e.length - 1]).map(
      c => Math.min(...pts.map(p => Math.hypot(...sub(p, c))))));
  }
  return {through, off, sails: Object.keys(sails).length};
}"""


def _braced(share: float, tack: str, aback: bool) -> dict:
    """The frigate under every square sail, her yards at `share` of the sharpest her file has."""
    ship, sign = load_ship(SHIPS / FRIGATE), 1.0 if tack == "starboard" else -1.0
    for s in ship.sails.values():
        if s.cls == "square":
            s.state, s.backed = SailState.SET, aback
    for s in ship.spars.values():
        if s.cls == "yard":
            s.brace_angle = sign * share * s.brace_limit
    awa = 20.0 if aback else 66.0 if share > 0.5 else 170.0
    return _state(ship, sign * awa, tack)


@pytest.fixture(scope="module")
def rig_page():
    from test_ship_gl import chromium

    for browser in chromium():
        pg = browser.new_page()
        pg.set_content("<html><body></body></html>")
        pg.add_style_tag(path=str(CLIENT / "style.css"))
        for name in VIEW_SCRIPTS:
            pg.add_script_tag(path=str(CLIENT / name))
        yield pg


@pytest.mark.parametrize("aback", [False, True], ids=["drawing", "aback"])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_no_shroud_goes_through_a_braced_sail_and_her_yards_keep_their_swing(rig_page, tack, aback):
    """From square to the sharpest: none through the cloth, where without the lay (`draped`) many
    are; each sail's corners within a centimetre of where its yard and its gear have them, so that
    nothing of her swing is given up for it (the owner's V-g53)."""
    before = 0
    for share in (0.0, 0.25, 0.5, 0.75, 0.9, 1.0):
        pose = _braced(share, tack, aback)
        got = rig_page.evaluate(THROUGH, {**pose, "drape": True})
        assert got["through"] == [], share
        assert got["sails"] >= 8
        if not aback:  # aback the mast holds the cloth too, corners and all (step 1b)
            assert max(got["off"].values()) < 0.01, (share, got["off"])
        yard = next(s for s in pose["snap"]["spars"] if s["id"] == "main.yard")
        assert abs(yard["brace_angle"]) == pytest.approx(share * math.radians(64.0))
        before += len(rig_page.evaluate(THROUGH, {**pose, "drape": False})["through"])
    assert before > 20


# -- what was left of step 1: the tapers, the top's timbers, the hearts, the words ---------------

SMALL = """
  const R = require(d.rigging), s = P.buildSkeleton(d.graph, d.snap);
  const w = R.rigged(d.graph, d.snap, s, true).standing, by = {};
  w.ropes.concat(w.faces).forEach(r => { const k = (r.what || '') + '|' + r.cls;
    by[k] = (by[k] || 0) + 1; });
  const stay = (what) => w.ropes.filter(r => r.what === what && r.cls === 'standing')
    .map(r => [r.a, r.b]);
  return {by, main: stay('main stay'), mizzen: stay('mizzen stay'),
    nameless: w.ropes.concat(w.faces).filter(r => !r.what || r.what === 'her rigging').length};
"""


@needs_node
def test_the_fore_and_main_stays_are_set_up_with_hearts_and_the_mizzens_is_not(tmp_path):
    """Steel (1794, vol. 1): the fore stay "set up with a laniard, that reeves alternately through
    the heart in the stay and the heart in the fore-stay-collar", its first four turns in scores;
    the main "sets up, as the fore-stay"; the mizen's through a thimble on the main mast."""
    data = {**_sails_set(FRIGATE, True), "rigging": str(CLIENT / "rigging.js")}
    got = _node(tmp_path, data, SMALL)
    for stay in ("fore stay", "main stay"):
        assert got["by"][f"{stay}|lanyard"] == 4, stay
        assert got["by"][f"{stay}|deadeye"] == 2 * 12, "two hearts, each of ten sides and two faces"
    assert "mizzen stay|lanyard" not in got["by"] and len(got["mizzen"]) == 1
    collar, stay = sorted(got["main"], key=lambda r: min(r[0][2], r[1][2]))
    assert max(collar[0][2], collar[1][2]) < min(stay[0][2], stay[1][2]), "the hearts between"
    assert got["nameless"] == 0


@needs_node
def test_each_top_has_the_timbers_of_a_ship_of_war(tmp_path):
    """Four on each side, seven round the fore part, one less on the after side, each of four faces
    (Steel, of the tops of ships of war); with the rim, the hole, the trees, the cheeks and the
    rail it had."""
    data = {**_sails_set(FRIGATE, True), "rigging": str(CLIENT / "rigging.js")}
    by = _node(tmp_path, data, SMALL)["by"]
    for mast in ("fore", "main", "mizzen"):
        assert by[f"{mast} top|timber"] >= 4 * (4 + 4 + 7 + 6) + 30, mast


TAPERS = """(a) => {
  const P = Projection, s = P.buildSkeleton(a.graph, a.snap), out = {};
  const sk = a.rig ? Rigging.rigged(a.graph, a.snap, s, true) : s, m = ShipGL.meshOf(sk, {});
  [m.hull, m.rest].forEach(p => { const F = 24, r = p.rods.a;
    for (let i = 0; i < p.rods.n; i += F) { const f = sk.figures[r[i + 18] - 1];
      (out[f.id] = out[f.id] || []).push([[r[i], r[i + 1], r[i + 2]],
        [r[i + 3], r[i + 4], r[i + 5]], r[i + 22], r[i + 23]]); } });
  return out;
}"""

NAMED = """(a) => {
  const P = Projection, G = ShipGL, cv = document.getElementById('gl') || document.body
    .appendChild(Object.assign(document.createElement('canvas'),
      {id: 'gl', width: 640, height: 480}));
  cv.style.width = '640px'; cv.style.height = '480px';
  const s = P.buildSkeleton(a.graph, a.snap), r = Rigging.rigged(a.graph, a.snap, s, true);
  const sk = Inside.opened(a.graph, r), mesh = G.meshOf(sk, {}), said = {};
  const v = a.look.map((q, i) => q - a.eye[i]);
  const deck = {at: a.eye, turn: Math.atan2(v[1], v[0]),
    rise: Math.atan2(v[2], Math.hypot(v[0], v[1])), glass: 0};
  G.render(cv, sk, 0, 0, {mesh, deck, light: a.sun, finish: true});
  for (let y = 4; y < 480; y += 8) for (let x = 4; x < 640; x += 8) {
    const f = G.figureAt(cv, x, y); if (f) said[f.words] = (said[f.words] || 0) + 1; }
  return said;
}"""


@pytest.fixture(scope="module")
def small_page():
    from test_ship_gl import chromium

    for browser in chromium():
        pg = browser.new_page(viewport={"width": 700, "height": 520})
        pg.set_content("<html><body style='margin:0'></body></html>")
        pg.add_style_tag(path=str(CLIENT / "style.css"))
        for name in VIEW_SCRIPTS:
            pg.add_script_tag(path=str(CLIENT / name))
        yield pg


def test_her_spars_taper_as_steel_has_them_and_no_other_ships_do(small_page):
    """The share of the given diameter at a spar's ends (Steel, 1794, vol. 1, "The Practice of
    Mastmaking"): a yard's arms three sevenths, a lower mast's head five eighths, a topmast's six
    elevenths, the bowsprit's end five ninths, the jib boom's two thirds; full at the slings and the
    partners; and every piece joined to the next at the same thickness."""
    data = _sails_set(FRIGATE, True)
    got = small_page.evaluate(TAPERS, {**data, "rig": True})
    ends = {
        "main.yard": (3 / 7, 3 / 7),
        "fore.topsail.yard": (3 / 7, 3 / 7),
        "main.mast": (1, 5 / 8),
        "main.topmast": (1, 6 / 11),
        "bowsprit": (1, 5 / 9),
        "jib_boom": (1, 2 / 3),
    }
    for spar, (heel, head) in ends.items():
        pieces = got[spar]
        most = max(max(p[2], p[3]) for p in pieces)
        axis = 1 if spar.endswith("yard") else 2 if "mast" in spar else 0
        pieces = [p if p[0][axis] <= p[1][axis] else [p[1], p[0], p[3], p[2]] for p in pieces]
        pieces.sort(key=lambda p: p[0][axis])
        assert pieces[0][2] / most == pytest.approx(heel, abs=0.01), spar
        assert pieces[-1][3] / most == pytest.approx(head, abs=0.01), spar
        for p, q in pairwise(pieces):
            if math.dist(p[1], q[0]) < 1e-3:
                assert p[3] == pytest.approx(q[2], abs=1e-4), spar
    plain = small_page.evaluate(TAPERS, {**_sails_set("brig.yaml", True), "rig": True})
    assert plain and all(p[2] == p[3] for pieces in plain.values() for p in pieces)


def test_the_words_under_the_pointer_know_her_rigging_and_her_gun_deck(small_page):
    """Her channels and shrouds from off her side, and her deck's beams from under it; what the
    pointer knew before, it knows still."""
    from test_ship_gl import DAY_SUN

    data = {**_sails_set(FRIGATE, True), "sun": DAY_SUN}
    off = small_page.evaluate(NAMED, {**data, "eye": [-4, 14, 7], "look": [-4, 4, 6.5]})
    under = small_page.evaluate(NAMED, {**data, "eye": [-3.4, 1, 3.3], "look": [-12, 1.6, 3.4]})
    assert {"main shrouds (starboard side)", "main channel (starboard side)"} <= off.keys()
    assert any(k.startswith("hull side") for k in off) and any("gun" in k for k in off)
    assert {"a deck beam", "the deck over, from beneath", "a bulkhead"} <= under.keys()


def test_a_frigates_game_is_taken_up_again_from_her_checkpoint(tmp_path):
    """Her channels are kept in a checkpoint and come back from it (a checkpoint holds only the
    kinds of thing on `checkpoint_names.ADMITTED`; hers was not among them, and a frigate's was
    refused), with the walls under her raised decks."""
    from test_seaway import _pose

    w = _pose()
    was = w.ship.spec
    _header, again = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "her.checkpoint"))
    now = again.ship.spec
    assert [s.channel for s in now.spars] == [s.channel for s in was.spars]
    assert any(s.channel for s in now.spars)
    assert now.hull.bulkheads_m == was.hull.bulkheads_m is not None
